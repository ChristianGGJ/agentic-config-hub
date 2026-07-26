// MigrationChain - the save migration runner plus two worked migrations.
//
// TEMPLATE: copy to scripts/csharp/Persistence/MigrationChain.cs and add one class
// per version step under Migrations/.
//
// Rules honored here (context/save-format-spec.md M1-M8):
//   - One step per version: N -> N+1, never a skip.
//   - Each migration is a PURE function: payload in, payload out. No disk access,
//     no SceneTree, no globals - which is what makes it unit-testable and what
//     makes a fixture test meaningful.
//   - The chain runs in memory at load; the file on disk is only rewritten by the
//     next normal save (through AtomicSaveWriter).
//   - A payload newer than the build is REFUSED, never guessed at.

using System;
using System.Collections.Generic;
using Godot;

/// <summary>One version step. Pure: no disk, no nodes, no globals.</summary>
public interface ISaveMigration
{
    int FromVersion { get; }

    /// <summary>Transform a payload of FromVersion into FromVersion + 1.</summary>
    Godot.Collections.Dictionary Apply(Godot.Collections.Dictionary payload);
}

/// <summary>v1 -> v2: adds checkpoint tracking with explicit defaults.</summary>
public sealed class V1ToV2 : ISaveMigration
{
    public int FromVersion => 1;

    public Godot.Collections.Dictionary Apply(Godot.Collections.Dictionary payload)
    {
        var next = payload.Duplicate();
        if (!next.ContainsKey("checkpoint_id"))
        {
            next["checkpoint_id"] = "room_start";
        }

        if (!next.ContainsKey("elapsed_seconds"))
        {
            next["elapsed_seconds"] = 0;
        }

        return next;
    }
}

/// <summary>v2 -> v3: renames room -> room_id (as StringName) and adds unlocks.</summary>
public sealed class V2ToV3 : ISaveMigration
{
    public int FromVersion => 2;

    public Godot.Collections.Dictionary Apply(Godot.Collections.Dictionary payload)
    {
        var next = payload.Duplicate();

        if (next.ContainsKey("room"))
        {
            // rename + convert, both declared in the schema spec's changes array
            next["room_id"] = new StringName(next["room"].AsString());
            next.Remove("room");
        }
        else if (!next.ContainsKey("room_id"))
        {
            next["room_id"] = new StringName("room_01");
        }

        if (!next.ContainsKey("unlocks"))
        {
            next["unlocks"] = new Godot.Collections.Dictionary();
        }

        return next;
    }
}

public sealed class MigrationChain
{
    public const int CurrentVersion = 3;
    public const int OldestSupported = 1;

    private readonly Dictionary<int, ISaveMigration> _steps = new();

    public MigrationChain()
    {
        Register(new V1ToV2());
        Register(new V2ToV3());
        AssertComplete();
    }

    public void Register(ISaveMigration migration)
    {
        _steps[migration.FromVersion] = migration;
    }

    /// <summary>
    /// Outcome of a migration attempt. Refusal is a first-class result: a payload
    /// from a newer build is never guessed at.
    /// </summary>
    public readonly struct MigrationResult
    {
        public MigrationResult(bool ok, Godot.Collections.Dictionary payload, string reason)
        {
            Ok = ok;
            Payload = payload;
            Reason = reason;
        }

        public bool Ok { get; }
        public Godot.Collections.Dictionary Payload { get; }
        public string Reason { get; }
    }

    /// <summary>Run the chain from <paramref name="fromVersion"/> up to CurrentVersion.</summary>
    public MigrationResult Migrate(Godot.Collections.Dictionary payload, int fromVersion)
    {
        if (payload == null)
        {
            return new MigrationResult(false, null, "empty_payload");
        }

        if (fromVersion > CurrentVersion)
        {
            // Spec rule M6: a newer save is refused with a clear reason.
            return new MigrationResult(false, null, "save_from_newer_build");
        }

        if (fromVersion < OldestSupported)
        {
            return new MigrationResult(false, null, "save_too_old");
        }

        var current = payload;
        for (int version = fromVersion; version < CurrentVersion; version++)
        {
            if (!_steps.TryGetValue(version, out ISaveMigration step))
            {
                // Should be impossible: AssertComplete runs at construction.
                return new MigrationResult(false, null, $"missing_migration_v{version}");
            }

            try
            {
                current = step.Apply(current);
            }
            catch (Exception e)
            {
                GD.PushError($"migration v{version} -> v{version + 1} failed: {e.Message}");
                return new MigrationResult(false, null, $"migration_failed_v{version}");
            }
        }

        return new MigrationResult(true, current, "ok");
    }

    /// <summary>
    /// Fails loudly at construction if the chain has a gap. A missing step must never
    /// be discovered while loading a player's save.
    /// </summary>
    private void AssertComplete()
    {
        for (int version = OldestSupported; version < CurrentVersion; version++)
        {
            if (!_steps.ContainsKey(version))
            {
                throw new InvalidOperationException(
                    $"save migration chain is incomplete: no step for v{version} -> v{version + 1}");
            }
        }
    }
}
