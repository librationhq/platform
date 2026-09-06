# HANDOFF LOG — who held the pen, when, and what they left

*Append-only. One entry per pause or resume, newest at the bottom. Written by
`tools/session.py pause`, which appends here and prints the entry; it does not
commit, because every commit in this campaign goes through a ten-minute gate and
a pause that requires a landing is a pause nobody takes. **An uncommitted entry
here is a declared, benign dirty state and rides the next landing.**
`session.py status` says so in one line rather than reporting it as drift.*

**Format.** `## <ISO-8601 local> · <harness> · <pause|resume>` then: the commit,
the tree, what was done, what is next, and what is unfinished. Never edit an
entry; a correction is a new entry pointing back at the one it corrects.

**Every line of an entry is measured at the moment it is written.** An entry may
not describe a landing that has not landed, a tree it has not looked at, or a
state it expects to reach. If you are writing an entry before the thing is done,
you are writing a plan, and a plan does not go in this file.

---

## 2026-09-07T01:13:41+0530 · claude-code · pause

- **commit** `574902c` — `git rev-parse --short HEAD` at the moment this entry
  was written, on `main`.
- **tree** `clean at 574902c when this landing opened; 90 dirty path(s) at the moment this entry was written, all of them this landing's own`
- **what was done** The campaign was made harness-agnostic on the founder's
  rulings 3, 4 and 5 of 2026-09-05. Its evidence moved into `evidence/`; the two
  door files became one mirrored body with a marked harness-specific block each;
  eight per-harness adapters and one canonical door, `START_HERE.md`, were
  written; `tools/session.py` replaced hand-maintained state with a measurement;
  and `exchange/check_handoff.py`, which asserted counts a document carried, was
  deleted rather than repaired, because no document carries a count any more.
- **what is next** The stamp, on his word — `session/STATE.toml`'s docket item
  `stamp`, ruling 2 of 2026-09-03.
- **what is unfinished** Nothing is half-made. Three cures raised by independent
  verifiers are open and named in `fix_plan.md`'s banner rather than here, because
  a banner is read and a log entry is looked up. Two harnesses of the eight were
  observed running; the other six are documented, not driven, and every adapter
  says so in its own text.
