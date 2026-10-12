*Saved verbatim by the orchestrating hand from worker 4942's sixth SubagentHandback message, round 6 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:47 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed. The entry the hand writes, when item 2 clears, carries these five corrections.*

# DOOR 4942, round 6: 4941's round-5 register draft, line by line

The draft is true in substance. Five lines need correcting or adding before the hand writes it. Tip `725724341`; porcelain 0 before and after. I ran nothing new this round. Container count for 4942: `0`.

## Verdict on the draft
- **Title:** true.
- **What changed:** true. The setUp is new and the legacy test's AST equals base. `_admitting` calls go from 8 to 0. "By maker 4937" comes from the reports, not the bytes.
- **Counts:** true, but the entry should carry both definitions. The tip has 226 `self.assert*` calls and 1 `self.fail` call, so 4941's 226 and my 227 agree.
  - Corrected: "assertions 226 → 226 (`self.assert*` only, door 4941); 227 → 227 counting `self.fail` as well (door 4942); removed 0, added 0."
- **"Three base methods patch inline, unchanged":** true. They are one helper and two tests.
- **Why, "every report the module lands":** false as worded, because the window is per channel.
  - Corrected: "every unverified `member_web` report".
- **"Eight unpatched, the last at 18 of 20":** true at `e6606a2b3`. The window of 22 is true; I measured it too.
- **The control:** S9 is true (I drove it). Default order OK is true. Reversed and eight-last are not established by me.
- **Ceiling:** the first sentence is true; 0 landings ran at cap 20. The second is false as worded: `_queue_web_reports` sets 0, it does not observe the real cap.
  - Corrected: "A test that needs another cap patches it inside itself, as `_queue_web_reports` does with 0. The nesting restores 1000, then 20 (door 4942 measured)."
- **Doors:** out of date.
  - Corrected: "bypass door 4942 (rounds 5 and 6), SAFE."
- **Revert:** true, not by a revert run. The commit touches only the test module, so the revert reproduces `e6606a2b3`'s test file, which I ran green in round 4 (`Ran 25`, `OK`).
  - Add: "the revert also brings back the eight unpatched landing tests."
- **Digest:** fine.

SAFE
