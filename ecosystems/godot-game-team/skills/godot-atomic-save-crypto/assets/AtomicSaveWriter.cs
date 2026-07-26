// AtomicSaveWriter - the seven-step atomic save protocol with an integrity digest.
//
// TEMPLATE: copy to scripts/csharp/Persistence/AtomicSaveWriter.cs.
// Passes atomic_save_auditor.py with zero findings.
//
// Protocol (context/save-format-spec.md):
//   1. Serialize in memory. On failure, nothing on disk changed.
//   2. Compute the SHA-256 digest over the serialized payload.
//   3. Write header + payload to slot_<n>.sav.tmp
//   4. Flush and release the handle.
//   5. Read the temp file back and verify the digest. On mismatch, delete and abort.
//   6. Rotate: delete .bak -> rename current to .bak -> rename .tmp to current.
//   7. Report the result.
//
// Decision (2026-07-25): v1 ships digest-only. No encryption: the key would ship
// inside the client, so AES buys tamper inconvenience, not confidentiality. If it
// is adopted later, the key is injected at build time and NEVER a literal here.

using System;
using System.Text;
using Godot;

public partial class AtomicSaveWriter : GodotObject
{
    private const string SaveDirectory = "user://saves";
    private const string FormatId = "godot-game-team.save";

    /// <summary>Result of a write attempt: success plus a machine-readable reason.</summary>
    public readonly struct WriteResult
    {
        public WriteResult(bool success, string reason)
        {
            Success = success;
            Reason = reason;
        }

        public bool Success { get; }
        public string Reason { get; }
    }

    /// <summary>
    /// Write one slot atomically. Returns without touching the existing slot if any
    /// step before the rotation fails.
    /// </summary>
    public WriteResult WriteSlot(int slot, Godot.Collections.Dictionary payload, int schemaVersion)
    {
        if (payload == null)
        {
            return new WriteResult(false, "empty_payload");
        }

        EnsureDirectory();

        string finalPath = SlotPath(slot);
        string tempPath = finalPath + ".tmp";
        string backupPath = finalPath + ".bak";

        // STEP 1: serialize in memory first - a serialization failure must not touch disk.
        string payloadJson;
        try
        {
            payloadJson = Json.Stringify(payload, "", true, true);
        }
        catch (Exception e)
        {
            GD.PushError($"save: serialization failed: {e.Message}");
            return new WriteResult(false, "serialize_failed");
        }

        // STEP 2: digest over the exact bytes that will be written.
        string digest = Sha256Of(payloadJson);

        var envelope = new Godot.Collections.Dictionary
        {
            { "format", FormatId },
            { "schema_version", schemaVersion },
            { "engine_version", Engine.GetVersionInfo()["string"] },
            { "saved_utc", (int)Time.GetUnixTimeFromSystem() },
            { "integrity", digest },
            { "payload", payload },
        };

        // STEP 3: write to the staging file only.
        using (FileAccess file = FileAccess.Open(tempPath, FileAccess.ModeFlags.Write))
        {
            if (file == null)
            {
                GD.PushError($"save: cannot open {tempPath} (error {FileAccess.GetOpenError()})");
                return new WriteResult(false, "open_failed");
            }

            file.StoreString(Json.Stringify(envelope, "", true, true));
            // STEP 4: flush before the handle is released by the using block.
            file.Flush();
        }

        // STEP 5: read back and verify before anything irreversible happens.
        if (!VerifyTemp(tempPath, digest))
        {
            DirAccess.RemoveAbsolute(ProjectSettings.GlobalizePath(tempPath));
            return new WriteResult(false, "verify_failed");
        }

        // STEP 6: rotation. Ordered so no step relies on overwrite semantics
        // (rename-over-existing is not portable - see the VERIFY note in the pack).
        using (DirAccess dir = DirAccess.Open(SaveDirectory))
        {
            if (dir == null)
            {
                GD.PushError($"save: cannot open {SaveDirectory}");
                return new WriteResult(false, "dir_failed");
            }

            string finalName = FileName(slot);
            if (dir.FileExists(finalName + ".bak"))
            {
                dir.Remove(finalName + ".bak");
            }

            if (dir.FileExists(finalName))
            {
                Error renameBackup = dir.Rename(finalName, finalName + ".bak");
                if (renameBackup != Error.Ok)
                {
                    GD.PushError($"save: cannot rotate to backup ({renameBackup})");
                    return new WriteResult(false, "rotate_failed");
                }
            }

            Error promote = dir.Rename(finalName + ".tmp", finalName);
            if (promote != Error.Ok)
            {
                GD.PushError($"save: cannot promote temp file ({promote})");
                return new WriteResult(false, "promote_failed");
            }
        }

        // STEP 7: report. The caller emits save_completed on the bus.
        return new WriteResult(true, "ok");
    }

    /// <summary>Delete an interrupted staging file found at startup. Never promote it.</summary>
    public void DiscardStaleTemp(int slot)
    {
        string tempPath = SlotPath(slot) + ".tmp";
        if (FileAccess.FileExists(tempPath))
        {
            DirAccess.RemoveAbsolute(ProjectSettings.GlobalizePath(tempPath));
        }
    }

    private bool VerifyTemp(string tempPath, string expectedDigest)
    {
        using FileAccess check = FileAccess.Open(tempPath, FileAccess.ModeFlags.Read);
        if (check == null)
        {
            GD.PushError($"save: cannot re-open {tempPath} for verification");
            return false;
        }

        string text = check.GetAsText();
        Variant parsed = Json.ParseString(text);
        if (parsed.VariantType != Variant.Type.Dictionary)
        {
            return false;
        }

        var envelope = parsed.AsGodotDictionary();
        if (!envelope.ContainsKey("integrity") || !envelope.ContainsKey("payload"))
        {
            return false;
        }

        string writtenDigest = envelope["integrity"].AsString();
        string payloadJson = Json.Stringify(envelope["payload"], "", true, true);
        return writtenDigest == expectedDigest && Sha256Of(payloadJson) == expectedDigest;
    }

    private static string Sha256Of(string content)
    {
        var context = new HashingContext();
        context.Start(HashingContext.HashType.Sha256);
        context.Update(Encoding.UTF8.GetBytes(content));
        return Convert.ToHexString(context.Finish()).ToLowerInvariant();
    }

    private static void EnsureDirectory()
    {
        if (!DirAccess.DirExistsAbsolute(SaveDirectory))
        {
            DirAccess.MakeDirRecursiveAbsolute(SaveDirectory);
        }
    }

    private static string FileName(int slot) => $"slot_{slot}.sav";

    private static string SlotPath(int slot) => $"{SaveDirectory}/{FileName(slot)}";
}
