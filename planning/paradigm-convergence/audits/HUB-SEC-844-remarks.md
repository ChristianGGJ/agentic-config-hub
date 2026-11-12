Parent remarks (not ground truth; verify each against the files before relying on it):

1. Spec HUB-ARC-846 risk R2: `checks/snap.py` and `checks/verify_return.py` are themselves in a writing child's reach. They are flagged as outside scope, but by the tools in question. The parent records their sha256 together with the snapshot hash in its own context at the snapshot and compares them on return, by hand. Rule on whether that is enough for this engagement.
2. `run()` leaves one empty temporary directory per command (spec risk R3).
3. `checks/HUB-ARC-843.py` needed no change: its A3 cases already agree with the exact-name rule (its own report exempt, everything else flagged).
4. The brief, attachment and remarks of an item are no longer exempt: they exist before the snapshot, so only an edit to them shows, and such an edit is now flagged.
