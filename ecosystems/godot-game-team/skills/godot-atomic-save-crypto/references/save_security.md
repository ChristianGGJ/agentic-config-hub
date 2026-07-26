## Save Security: what is actually achievable on the client

An honest threat model for a local save file, what each mechanism buys, and where the boundary of
client-side protection is. The point of this reference is to prevent a team from spending a week on
encryption that protects nothing, and to prevent a design that assumes it does.

---

## 1. Threat model

| Actor | Capability | Realistic defense |
|-------|-----------|-------------------|
| The disk | Corrupts bytes; interrupted writes | Digest + atomic protocol + `.bak` |
| A curious player | Opens the file in a text editor, edits a number | Digest (detects), AES (inconveniences) |
| A determined player | Extracts the key from the binary, re-signs the file | **None on the client** |
| A cheat tool | Patches memory at runtime | None on the client |
| Another process | Reads the save file | OS file permissions, not the game |
| A support case | Needs to inspect a broken save | Readable header, kept files |

The line is between rows 2 and 3, and it does not move by trying harder. Everything the client can verify,
the client can be made to verify differently.

---

## 2. What each mechanism buys

| Mechanism | Real benefit | Cost | Verdict for a single-player 2D game |
|-----------|--------------|------|-------------------------------------|
| SHA-256 digest over the payload | Detects corruption and casual edits; enables `.bak` fallback | Negligible | **Always** |
| HMAC-SHA256 with a build key | Detects edits by someone who re-hashed naively | Key handling in CI | Optional |
| AES (`open_encrypted_with_pass`) | The file is not human-readable or text-editable | Key handling, no readable header for support | Optional; v1 says no |
| Server-side validation | Actual authority | Requires online, backend, privacy work | Only if the value is authoritative |
| Obfuscated field names | Slows a curious player by minutes | Makes support and debugging worse | No |

**Decision recorded for this project (2026-07-25): digest only in v1.** The reasoning is in
`context/save-format-spec.md`, and adopting more is a spec change through the gated workflow.

---

## 3. Key handling, if a key is ever used

Rules, in order of importance:

1. **Never a literal in source** (auditor rule A5). Not in a constant, not in a resource, not
   base64-encoded "so it is not obvious".
2. Injected at build time from a CI secret into an environment variable or a generated file that is
   `.gitignore`d.
3. Rotating the key **invalidates every existing save** - so a rotation is a save-format migration with a
   gate, not an ops task.
4. The same key in debug and release means a debug build can read release saves; that is usually convenient
   and occasionally a leak. Decide deliberately.
5. Losing the key means losing every player's save. There is no recovery path, which is itself an argument
   against encryption for a single-player game.

---

## 4. Integrity is not encryption (and vice versa)

```
plaintext + digest      -> corruption detected, edits detected, support can read the file
ciphertext, no digest   -> edits produce garbage that may still parse; corruption undetected
ciphertext + digest     -> both, at the cost of readability
```

The middle row is the trap: encryption without a digest can make a corrupted file *look* like a valid
decrypt failure, and the game cannot tell which happened. So: **digest always, encryption maybe.**

---

## 5. The authority boundary

| Value | Where it must live |
|-------|--------------------|
| Position, health, inventory in a single-player run | The client save; cheating harms only the cheater |
| Achievements shown only locally | The client save |
| Leaderboard scores | Server-validated, or accepted as untrusted with the leaderboard labeled accordingly |
| Purchased content / entitlements | The platform's entitlement API, never the save |
| Currency in a game with real-money purchases | Server, or the design accepts client trust explicitly |

The design question is never "how do we stop save editing?" but **"what breaks if a player edits their
save?"** In a single-player game the honest answer is usually "nothing that matters", and that answer saves
a week of work.

---

## 6. Privacy and support

- The save file may contain a player name or free text. That is personal data: do not upload it anywhere
  without consent, and do not log it.
- Keep the **header readable** even if the payload is encrypted, so support can ask for `schema_version`
  and the build version without asking for the whole file.
- When a save fails to load, keep the file (rename it aside) rather than deleting it. A player who can send
  a broken file is a bug you can fix.
- Crash logs must never contain the payload.

---

## 7. Anti-patterns

| Anti-pattern | Why it is worse than doing nothing |
|--------------|-----------------------------------|
| Key literal in source | Creates the illusion of protection; leaks on first decompile |
| Encryption without a digest | Corruption becomes indistinguishable from tampering |
| Deleting a save that fails to load | Destroys the evidence and the player's progress |
| "Anti-cheat" checks in a single-player game | Development cost, false positives, angry players |
| Obfuscated field names | Support and debugging pay the price forever |
| Uploading saves for "diagnostics" without consent | A privacy incident |
| Assuming client-side AES protects currency | A design built on a false guarantee |

---

## 8. Checklist before handoff

- [ ] A digest is computed and verified on every load.
- [ ] No key material in the repository (auditor A5 clean).
- [ ] The crypto decision for this version is recorded in `context/save-format-spec.md`.
- [ ] Nothing authoritative depends on client-side protection, or the trust is stated explicitly.
- [ ] Header stays readable for support; failed saves are kept, not deleted.
- [ ] No payload in logs; no upload without consent.
