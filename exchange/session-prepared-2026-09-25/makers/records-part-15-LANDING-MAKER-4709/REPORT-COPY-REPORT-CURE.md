*Saved by the orchestrator from maker 4709 (the cure of the records tool's phone marking)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

## Summary
**The cure is made and green, in `S/4709/cure/` only. C and W2 were not edited, and pull request #316 was not touched.**
- **The phone marking now refuses by default.** A phone-shaped run the guard refuses makes the script exit 2 and write nothing. It prints only the source path and line numbers, never the digits.
- **The only exception is an explicit list.** `--machine-numbers <file.tsv>` names a run by source path, line and sha256; a run matching on all three is marked exactly as before.
- **The disclosure** now gives each marked run's source line and kind from the list. The hard-coded "here machine numbers such as a GitHub review id" is gone.
- **Hashes:**

| file | C's current bytes (unchanged at C HEAD `6f5db3c3`) | cured |
|---|---|---|
| `copy-report.py` | `c145ee4a3d03e5fb…` | `41203bad03da2d8494d44d18b9cc9c3f9ec9177351a68932f2ab80d46fd63517` |
| `test_copy_report.py` | `4e823876d9347d7b…` | `7071d1554a3dc37ade3d8d9a76b58d6a05237b4a27e76ea3849246ff329d63f0` |

- **Replay:** 38 of the 40 files are byte-identical to head `e68edeae`. The other two differ only in their one disclosure line, which item 3 requires to change. Your item 5 ("byte for byte") cannot hold alongside item 3; details under "The replay".
- **Clock:** `date` printed `Wed Sep 30 18:17:29 IST 2026` (Asia/Kolkata, the machine's clock) when the final files were measured.

**Inputs.**
- I read door 4710's report from C's working tree. It is untracked at `exchange/session-prepared-2026-09-25/doors/records-part-15-DOOR-4710/REPORT.md` (sha256 `e79df0175feaf7a8…`) and is not in any C commit, so I copied it to `S/4709/cure/` and read it there: finding 3 and A1.
- C's committed script and witness are byte-identical to my part-15 files (`c145ee4a`, `4e823876`).

## The diffs against C's current bytes
**`copy-report.py`.** The exact 97-line diff is in `S/4709/cure/copy-report.diff`. It is reproduced here with the three long unchanged sentences shortened by `…`:
```diff
--- C:scripts/copy-report.py (c145ee4a)
+++ cure/copy-report.py
@@ -1,7 +1,15 @@
 #!/usr/bin/env python3
-"""Copy one agent report into a landing worktree. … (a landed disclosure line is never rewritten)."""
-import sys, os, pathlib, subprocess
-src, dst, W = sys.argv[1:4]; user = os.environ["USER"].encode()
+"""Copy one agent report into a landing worktree. … (a landed disclosure line is never rewritten).
+
+    copy-report.py <src> <dst> <landing worktree> [--machine-numbers <file.tsv>]
+
+A phone-shaped run the person-data guard refuses is REFUSED (exit 2, nothing written, the source path and line numbers printed, never the digits) unless the --machine-numbers list names it: one row per run, tab-separated — source path, line number, sha256 of the run as it stands in the source line, and a kind word (e.g. github-review-id) — which the hand writes after verifying each run at its origin; this script checks only the match (records door 4710, A1 on part 15)."""
+import sys, os, pathlib, subprocess, hashlib
+src, dst, W = sys.argv[1:4]; user = os.environ["USER"].encode(); opt = sys.argv[4:]
+if opt and (len(opt) != 2 or opt[0] != "--machine-numbers"): sys.exit("usage: copy-report.py <src> <dst> <landing worktree> [--machine-numbers <file.tsv>]")
+# (line, sha256) -> kind, for the rows of the list that name this source file
+# ponytail: the digest pins a run, it hides nothing (a ten-digit run's sha256 is reversible by enumeration), so the list holds only runs verified as machine numbers; key it with an HMAC if a list must ever name anything else
+LISTED = {(int(n), h): kind for p, n, h, kind in (r.split("\t") for r in (open(opt[1]).read().splitlines() if opt else []) if r.strip()) if os.path.realpath(p) == os.path.realpath(src)}
 HOME = b"/Users/" + user; SCR = b"-Users-" + user
 raw = pathlib.Path(src).read_bytes()
 import glob, re
@@ -12,19 +20,30 @@
 sys.path.insert(0, W)
 from packages.spine import pii as _pii
 def _refused(m): return not _pii.registered_email(m.group(0))
-def redact(b):
+def _pre(b):
     b = b.replace(HOME, b"~").replace(SCR, b"-Users-<user>")
     b = _NAME.sub(b"[the co-founder]", b) if _NAME else b
-    b = _pii.EMAIL.sub(lambda m: b"[an address-shaped token the person-data guard refuses, redacted]" if _refused(m) else m.group(0), b)
-    return _pii.PHONE.sub(_mark, b)
-# a phone-shaped run the guard refuses (in these records a GitHub review id) keeps every digit, with a middle dot after its fifth: the precedent's marked redaction (evidence/doors/banner-door-evidence3.md)
+    return _pii.EMAIL.sub(lambda m: b"[an address-shaped token the person-data guard refuses, redacted]" if _refused(m) else m.group(0), b)
+# every refused run is marked here; only gate() decides which may be WRITTEN, so align() can still read a mark main already carries
+def redact(b): return _pii.PHONE.sub(_mark, _pre(b))
+# a listed phone-shaped run keeps every digit, with a middle dot after its fifth: the precedent's marked redaction (evidence/doors/banner-door-evidence3.md)
 def _phone(t): return not _pii.ALLOWED_PHONE.search(t)
 def _mark(m):
     t = m.group(0)
     if not _phone(t): return t
     i = [j for j, c in enumerate(t) if 48 <= c <= 57][4] + 1
     return t[:i] + "·".encode() + t[i:]
-def count_phone(b): return sum(1 for m in _pii.PHONE.finditer(b) if _phone(m.group(0)))
+def gate(b, first):
+    """The kinds of the refused phone-shaped runs in b (the source bytes this copy writes, from source line `first`), each as "source line N: kind"; exit 2, writing nothing, if any is not on the list."""
+    kinds, bad = [], []
+    for n, line in enumerate(b.split(b"\n"), first):
+        for m in _pii.PHONE.finditer(_pre(line)):
+            if not _phone(m.group(0)): continue
+            kind = LISTED.get((n, hashlib.sha256(m.group(0)).hexdigest()))
+            kinds.append(f"source line {n}: {kind}") if kind else bad.append(n)
+    if bad:
+        print(f"REFUSED: {src}: a phone-shaped run the person-data guard refuses, not on the --machine-numbers list, at source line(s) {', '.join(map(str, sorted(set(bad))))}; nothing written"); sys.exit(2)
+    return kinds
 def count(b): return b.count(HOME) + b.count(SCR)
@@ -43,7 +62,7 @@
-out = pathlib.Path(W) / dst; out.parent.mkdir(parents=True, exist_ok=True)
+out = pathlib.Path(W) / dst
@@ -52,22 +71,24 @@
-    tail_raw = raw[k:]; n_tail = count(tail_raw); ne_tail = count_email(tail_raw); nn_tail = count_name(tail_raw); np_tail = count_phone(tail_raw); tail = redact(tail_raw)
+    tail_raw = raw[k:]; kinds = gate(tail_raw, raw[:k].count(b"\n") + 1); np_tail = len(kinds)
+    n_tail = count(tail_raw); ne_tail = count_email(tail_raw); nn_tail = count_name(tail_raw); tail = redact(tail_raw)
     if np_tail:
-        tail = (f"*Landed copy, appended section: {np_tail} phone-shaped token(s) the person-data guard refuses are written with a middle dot after their fifth digit in this section, every digit kept (a marked redaction).*\n\n").encode() + tail
+        tail = (f"*Landed copy, appended section: {np_tail} phone-shaped token(s) the person-data guard refuses are written with a middle dot after their fifth digit in this section, every digit kept (a marked redaction), each named by the landing's --machine-numbers list ({'; '.join(kinds)}).*\n\n").encode() + tail
@@
-    out.write_bytes(M + tail); print(f"  extended: …")
+    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(M + tail); print(f"  extended: …")
 else:
-    n = count(raw); nn = count_name(raw); ne = count_email(raw); np_ = count_phone(raw)
+    kinds = gate(raw, 1); np_ = len(kinds)
+    n = count(raw); nn = count_name(raw); ne = count_email(raw)
@@
-    if np_: parts.append(f"{np_} phone-shaped token(s) the person-data guard refuses (by shape only; here machine numbers such as a GitHub review id) are written with a middle dot after their fifth digit, every digit kept (a marked redaction)")
+    if np_: parts.append(f"{np_} phone-shaped token(s) the person-data guard refuses are written with a middle dot after their fifth digit, every digit kept (a marked redaction), each named by the landing's --machine-numbers list ({'; '.join(kinds)})")
@@
-    out.write_bytes(head + red); print(f"  new: …")
+    out.parent.mkdir(parents=True, exist_ok=True); out.write_bytes(head + red); print(f"  new: …")
```
**How the cure is built:**
- `gate()` runs only over the bytes a copy will write: the tail past the alignment, or the whole of a new file.
- `align()` still marks every refused run when it compares against main, because nothing is written from that comparison. So a later extension reads a mark main already carries without re-listing it. Checked: with `origin/main` set to `e68edeae` in the scratch clone, both the docket and `DOOR-4710.md` return rc=0 with 0 bytes appended and no list given.
- The directory is now created only after the gate passes.

**`test_copy_report.py`.** The exact 163-line diff is in `S/4709/cure/test_copy_report.diff`. One removed line is shown masked here: C's current witness holds a ten-digit literal (`-REVIEW = str(<ten-digit literal, masked>).encode()`) that the guard refuses. It was my own part-15 slip, and the cure removes it; the guard over the cured file is `[]`. The changes:
- The docstring says what the phone witnesses check. `import hashlib` is added.
- `REVIEW = b"%d" % (31415 * 10**5 + 92653)`: the value is built at run time, and no digit run sits in the file.
- `Fixture.copy(…, listed=())` writes a `--machine-numbers` TSV from `(line, run, kind[, path])` rows and passes the flag.
- Every assertion message is value-free: `assertIn` and `assertNotIn` on content became `assertTrue(… in/not in …, "<words>")`.
- Chain step 3 lists its run and asserts that the phone paragraph names `line N: github-review-id`. The review-id test lists its run and asserts that the first line names the kind.
- A new class, `MachineNumbersOnly`, uses five non-fictional shapes built at run time (`_shapes()`: dash, parenthesised, dotted, `+1` spaced, bare ten digits):
  - **(a)** each shape with no list: rc 2, no output file, the run absent from the log, and `source line(s) 2;` named;
  - **(b)** one row naming another line, another digest, or another path: rc 2 and no file each time;
  - **(c)** a listed run: rc 0, guard clean, the marked line exact (every digit kept, a dot after the fifth), the first line naming `line 2: fixture-machine-number`, and no "GitHub review id" text;
  - **(d)** the fictional `…-555-0142` shape: rc 0, the copy identical to the source, no disclosure.

## Red and green
All runs use `LANDING_WT=<the part-15 landing worktree> python3 -B S/4709/cure/test_copy_report.py`.
- **Red, against C's current script** (`COPY_REPORT=` a copy of `c145ee4a`):
  - Summary: `Ran 7 tests in 2.501s` / `FAILED (failures=12)`.
  - (a) fails on all five shapes: `AssertionError: 0 != 2 : the script did not refuse`.
  - (b) fails on `line`, `digest` and `path` with the same message.
  - (c) fails: `AssertionError: False is not true : the disclosure names the run's kind`.
  - The three existing tests fail on the kind assertion.
  - (d) passes, as its control should.
- **Green, the cure:** `Ran 7 tests in 3.167s` / `OK`, all 7 `ok`.
- **Sabotages of the cure,** each run against the witness:

| sabotage | result |
|---|---|
| gate never refuses | `FAILED (failures=8)`, all of (a) and (b) |
| no digest match | `FAILED (failures=1)`, (b) digest |
| no line match | `FAILED (failures=1)`, (b) line |
| no path match | `FAILED (failures=1)`, (b) path |
| kinds dropped from the disclosure | `FAILED (failures=4)` |

## The replay
**Setup.**
- A local scratch clone at `S/4709/cure/replay` (`git clone --shared --no-checkout` of W2, with no network), with `refs/remotes/origin/main` set to `aec4670b` and HEAD detached there. Head `e68edeae` resolves in it.
- The sources are the part-15 extracts. The two phone-bearing sources equal their blobs at C's pin `9062cac4` (`git hash-object` against `rev-parse`).

**Without a list:**
- `REFUSED: <S>/4709/p15/src/exchange/DOCKET-2026-09-26.md: a phone-shaped run the person-data guard refuses, not on the --machine-numbers list, at source line(s) 1014; nothing written`, rc=2.
- The same for door 4710's part-14 report at line 110, rc=2.
- `status --porcelain` stayed at 0 lines.

**With the two-row list, over all 40 map rows:** 40 copied, 0 refused. The result is `byte-identical to e68edeae: 38 of 40`. The two that differ each differ at exactly one line, their disclosure; the marked lines themselves are identical:
- **Docket, landed line 965** (+89 bytes). It now ends "… every digit kept (a marked redaction), each named by the landing's --machine-numbers list (source line 1014: github-review-id).*". As landed it ended "… every digit kept (a marked redaction).*".
- **`DOOR-4710.md`, line 1** (+23 bytes). "(by shape only; here machine numbers such as a GitHub review id)" is gone, and "… each named by the landing's --machine-numbers list (source line 110: github-review-id)" is added.

So items 3 and 5 cannot both hold byte for byte. Item 3 changes the disclosure text of exactly the two files that carry a marked run. What I can show is that byte-identity holds everywhere else. The landed copies stay as they are: a landed disclosure line is never rewritten. The clone's working tree was reset and cleaned afterwards (0 status lines).

**How the two runs were verified as review ids, without printing them.**
- A script took the one guard-refused run on each source line.
- It fetched `gh api --paginate repos/librationhq/platform/pulls/<n>/reviews` (read-only GET) and compared the run with each review's `id`, printing only the match:
  - docket line 1014: 1 match of 1 review on #313, user `libration-door[bot]`, state `APPROVED`, commit `d5a06693`;
  - door 4710's report line 110: 1 match of 1 review on #302, user `libration-door[bot]`, state `COMMENTED`, commit `33f452df`.

**The list used.** It is `S/4709/cure/machine-numbers-part15.tsv`, file sha256 `cc8474a8efab984d…`. Each row's path is its absolute source path under `S/4709/p15/src/`.

| source | line | sha256 of the run | kind |
|---|---|---|---|
| `…/exchange/DOCKET-2026-09-26.md` | 1014 | `72716a4eb2a9dfbdc5dfbe47fee92b1e85c27f6a6bdf459e094a12e7566bc1ac` | `github-review-id` |
| `…/exchange/session-prepared-2026-09-25/doors/records-part-14-DOOR-4710/REPORT.md` | 110 | `f2a258fad28060a92b0d0f65ecbd92e6577553f4f93c6049bd71e84febc21d3c` | `github-review-id` |

## Could not verify, and what I did not do
- **The two digests do not hide the ids.** A ten-digit run's sha256 can be reversed by enumeration, so these digests effectively disclose the numbers, which are public GitHub review ids. This is why the list may only ever hold runs verified as machine numbers; a `ponytail:` comment in the script records it and names the HMAC upgrade.
- **The allowlist path check:** a row matches when the realpath of its path equals the realpath of `src`. A row written with a different path spelling still matches if it resolves to the same file; a copy of the source at another path does not match. The witness drives only a wholly different path.
- **The kind word is not validated.** The script cannot know whether the hand really verified a run; it checks only the match, as the brief says.
- **The register question** is not mine to settle: whether this guard-passing transform needs ruling 64's bypass door and a register entry (door 4710's A1, last bullet).
- **Not done:** I did not edit C, W2 or #316, and I did not land the script or the witness. The only network call was the read-only `gh api` GET above. No containers were used.
- **Slip:** one command began `cd /dev/null 2>/dev/null;`, a `cd` in a chain, when I wrote the diffs. `/dev/null` is not a directory, so the working directory did not change and every path was absolute; nothing changed, but it breaks the wall.
- **Files:** the scratch clone `S/4709/cure/replay`, the sabotage copies in `S/4709/cure/sab/`, and every run's output are all under `S/4709/cure/`.
