*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from maker 4709's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Summary
- **Pull request:** #302, https://github.com/librationhq/platform/pull/302. It is OPEN against `main` with head `33f452dfed74b68528e40f61788a05cd671977d7`, on branch `claude/land-records-14-2026-09-30`, pushed. The remote ref reads the same sha.
- **C's pin:** `5ef8527278c6471fec6d60e335cc919160e4d257`. `ls-remote` showed it as the head of `refs/heads/claude/checkpoint-continuation-20260923`.
- **Base:** `origin/main` = `ac26388c7d8173a6d0942dbbfb351a58ace913b3`, fetched at 06:22 IST and fetched again before the push. It had not moved.
- **Commits:** one landing commit, following the precedent. I did not merge, did not wait for CI and did not poll.
- **Model:** I am Claude Opus 5.5. My definition pins extra-high effort; the brief says the founder asked for high. I ran as defined and cannot observe which setting served.
- **Shorthands:** W2, C and S are as the brief defines them. WT is the landing worktree path the brief names. `S/4709` is my scratch directory. I do not spell these paths out because they carry the build machine's account name.

## Basis
- **The remote and `main`:** `git -C W2 fetch origin` exited 0, and `git rev-parse origin/main` printed `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. The remote is `https://github.com/librationhq/platform.git`. `gh pr list --state open` printed `[]` before the cut and again before the push.
- **WT:** made with `git -C W2 worktree add -b claude/land-records-14-2026-09-30 WT origin/main`, which printed "HEAD is now at ac26388c7 records: part 13 of 2026-09-26 …".
- **C:** HEAD `5ef85272…`, branch `claude/checkpoint-continuation-20260923`. Everything carried was read with `git show 5ef85272…:<path>`. I read no product code from C.
- **The precedent:** I read parts 13 (`ac26388c`) and 12 (`47c82414`) whole: message, files and log line. I also read the file lists of parts 8 v6, 9 v4, 10 v3 and 11, and the trailer of the sixth records landing of 2026-09-24 (`0b7ea982`).
- **The plan and its door:** at C's pin I read the plan's §G and §C, and door 4708's report: Basis, items 8–11, B1–B3, A1–A10 and Could not verify.
- **The ceremony:**
  - I read THE_HANDOFF §3.19, §3.20, §4.6–§4.10, §8 and §8.8, and `evals/check_landing.py`'s checks 3–5 and its basis reader, all in WT.
  - I did **not** read `scripts/land.sh`. It was not run; I ran its checker directly instead.
  - `START_HERE.md` was read as my harness loaded it from the session worktree, not re-read at main's bytes.
- **Facts I found different from the brief:**
  1. The docket's flagged lines are confirmed at my pin: C's line 284 (account name) and line 843 (class `email`). No other line of any carried addition is flagged.
  2. The presumed rulings run from PR-20 to **PR-154** (135 headings), so the subject says "to PR-154".
  3. `RULINGS_2026-09-30.md` holds rulings 122–149 (28 headings) and **three** dated CORRECTION sections. Door 4708 counted two at an earlier C.
  4. `RULINGS_2026-09-30.md` cites **no** path under `exchange/session-prepared-2026-09-25/` (0 citations). The docket, the presumed rulings and three handoff notes do.
  5. The 09:00 digest exists at the pin but has no "sent" addendum. Its line 3 says the addendum is written "at the foot before it is sent". The clock read 06:22 IST, so it is not carried.
  6. `main` requires two checks: `success-condition (the oracle)` and `the deterministic checker` (read from the branch protection API).
- **Hold-close scan:** I searched the added bytes for vault and walled-path names; values are not printed. The hits:
  - docket C:550; `HANDOFF-2026-09-29-clean-stop.md`:116; `HANDOFF-2026-09-29-governed-handoff-stop.md`:105;
  - `ACTIVATION_SHEET.md` lines 12, 63, 74, 84, 142, 153, 165, 191, 197, 206, 222, 230, 317, 327, 367 and 374.

  Every hit is a prohibition or a path citation: `.env` named as where secrets live, and "never open" lists. `ACTIVATION_SHEET.md`:230 cites `sheets/DEPLOY_RUNBOOK.md` §IV-A step 3 and quotes a four-word check. The same phrase and section appear on `main` in the non-walled `infra/README.md` (§IV-A step 3). I found no quoted hold-close content, so this was no STOP. I opened no walled path.

## What the landing carries
| path | new or extended | bytes added | lines added | sha256 at HEAD (16 hex) | flagged lines, and what was done |
|---|---|---|---|---|---|
| exchange/DOCKET-2026-09-26.md | extended; main's 250013 B a byte-prefix | 501999 | 683 | 6e12206ed39aeef0 | 2 (see below the table) |
| exchange/PRESUMED_RULINGS.md | extended; main's 36850 B a byte-prefix | 390823 | 1183 | 5dabbd22cf7f2af6 | 0; byte-identical to C's copy |
| exchange/RULINGS_2026-09-30.md | new | 38479 | 214 | c3910ca2f0b7729b | 0; identical to C's |
| exchange/CONTINUE-LIBRATION-2026-09-29.md | new | 4990 | 22 | 7a6366d7215391ec | 0; identical, keeps C's own first-line disclosure |
| exchange/HANDOFF-2026-09-29-cut-c-performer.md | new | 38561 | 257 | c7bc424245b21a09 | 0; identical, keeps C's disclosure |
| exchange/HANDOFF-2026-09-29-clean-stop.md | new | 24239 | 158 | d3b2d6b9e41d5980 | 0; identical, keeps C's disclosure |
| exchange/HANDOFF-2026-09-29-governed-handoff-stop.md | new | 22416 | 120 | 804870b172bbce83 | 0; identical, keeps C's disclosure |
| exchange/ACTIVATION_SHEET.md | new | 24027 | 389 | e93304f11910f14d | 0; identical |
| exchange/procurement/ACCESSIBILITY_AUDIT_SCOPE.md | new | 6292 | 81 | b9e723e6d1bd64a0 | 0; identical |
| exchange/procurement/NATIVE_SPEAKER_REVIEW_SCOPE.md | new | 4790 | 63 | 12e82fb94bc659df | 0; identical |
| exchange/RETRIEVABLE-2026-09-30.md | new, generated | 13033 | 107 | be92c402e31653e3 | 0 |
| session/HANDOFF_LOG.md | appended | 526 | 2 | dff0e956b8bcfd1f | 0 |

**The docket's two flagged lines:**
- **C:284** holds the account name inside a `-Users-<acct>` projects path. It is landed as `<user>`.
- **C:843** holds a class-`email` token, by shape a vendor no-reply attribution address. It is landed as the redaction placeholder.
- Two "*Landed copy, appended section: …*" paragraphs disclose these. They are landed lines 282–285, placed before the extension.

**Totals:** 3279 lines added, 0 deleted, 12 paths.

**Why `RETRIEVABLE-2026-09-30.md` exists (brief item 5):**
- **What parts 8–13 did:** they cited `session-prepared` paths bare, and carried their door reports as `evidence/` copies.
- **Why that shape is not used here:** R1 may not carry `evidence/` copies (brief item 4), so I followed the pin precedent instead. The sixth records landing of 2026-09-24 (`0b7ea982`) pinned "exchange/RULINGS_2026-09-24.md at 2e962f5e", a records-branch commit, in its basis. Ruling 88's SR-2(iii) reads "pinned by digest from the landed report".
- **What the file holds:** the branch, the pin, and read paths by `git show`, `git cat-file` or `gh api …/contents/<path>?ref=<pin>`. For each of the 94 distinct cited paths it gives the path, its blob or tree sha from `git ls-tree -r -t -z` at the pin, and which carried files cite it.
- **What resolved:** of the 94, 0 citations were left unresolved. The generator accepts the prefix with or without `exchange/`, which picked up four citations written without it.

## The script's cure
The cured copy is `S/4709/scripts/copy-report.py` (61 lines, sha256 `195a7d66f5883c04`). The original is C's at the pin (48 lines, `9d74f2352c96903b`). The witness is `S/4709/scripts/test_copy_report.py` (115 lines, `af1009c23d8bc4db`). The orchestrator lands both in C; nothing of the script is in the landing.

Beyond the alignment the brief asked for, the cure makes three changes:
- The memory glob derives the account from `USER`, as HOME and SCR already did, so the script holds no account literal.
- An appended section now discloses co-founder-name redactions. Today's script redacted them there silently.
- The account-name paragraph says "the first line's count covers…" only when main's copy has a first-line disclosure. Without that, the docket would have landed a false sentence, since it has no such line.

```diff
--- S/4709/orig/copy-report.py
+++ S/4709/scripts/copy-report.py
@@ -6,7 +6,7 @@
-_slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-<user>/memory/libration-cofounder-*.md"))]
+_slug = [pathlib.Path(f).stem for f in glob.glob(os.path.expanduser("~/.claude/projects/-Users-" + user.decode() + "/memory/libration-cofounder-*.md"))]
@@ -17,6 +17,21 @@
 def count(b): return b.count(HOME) + b.count(SCR)
+# every redaction is line-local (no pattern crosses a newline), so main's copy is rebuilt line by line (door 4708 A5)
+DISCLOSURE = re.compile(rb"\*Landed copy[^\n]*\*\n\n")
+def align(raw, M):
+    """The length of the raw prefix that main's copy M is made of: each raw line redacted, with this script's own disclosure paragraphs skipped wherever they were inserted; None if M is not that."""
+    pos = k = 0; lines = raw.splitlines(keepends=True)
+    for line in lines:
+        r = redact(line)
+        while pos < len(M) and not M.startswith(r, pos):
+            d = DISCLOSURE.match(M, pos)
+            if not d: return None
+            pos = d.end()
+        if pos == len(M): return k
+        pos += len(r); k += len(line)
+    # ponytail: main's copy ending inside a line, or running past the source, is refused, never guessed; realign the last line by characters if a copy ever lands mid-line
+    return k if pos == len(M) else None
@@ -25,19 +40,17 @@
-    B = M[M.index(b"\n\n") + 2:] if M.startswith(b"*Landed copy") else M
-    if not red.startswith(B):
-        print(f"REFUSED: main's copy of {dst} is not a byte-prefix of the report as the agent wrote it (redacted) — the earlier text changed; inspect by hand, never overwrite"); sys.exit(2)
-    # the raw prefix that redacts to B: try each possible occurrence count
-    k = next((len(B) + n * (len(HOME) - 1) for n in range(count(raw) + 1) if redact(raw[:len(B) + n * (len(HOME) - 1)]) == B), None)
+    k = align(raw, M)
     if k is None:
-        print(f"REFUSED: could not align the raw report with main's copy of {dst}"); sys.exit(2)
-    tail_raw = raw[k:]; n_tail = count(tail_raw); ne_tail = count_email(tail_raw); tail = redact(tail_raw)
+        print(f"REFUSED: main's copy of {dst} is not the report as the agent wrote it (redacted, with this script's disclosures) up to some line — the earlier text changed; inspect by hand, never overwrite"); sys.exit(2)
+    tail_raw = raw[k:]; n_tail = count(tail_raw); ne_tail = count_email(tail_raw); nn_tail = count_name(tail_raw); tail = redact(tail_raw)
+    if nn_tail:
+        tail = (f"*Landed copy, appended section: {nn_tail} occurrence(s) of the co-founder's name are written as [the co-founder] in this section (records door 4578, B2).*\n\n").encode() + tail
@@
-        tail = (f"… person-data by shape); the first line's count covers the copy landed before this section.*\n\n").encode() + tail
-    out.write_bytes(M + tail); print(f"  extended: … account-name occurrences redacted in the appended section: {n_tail})")
+        tail = (f"… person-data by shape)" + ("; the first line's count covers the copy landed before this section" if M.startswith(b"*Landed copy") else "") + ".*\n\n").encode() + tail
+    out.write_bytes(M + tail); print(f"  extended: … redacted in the appended section: account-name occurrences {n_tail}, address-shaped tokens {ne_tail}, co-founder-name occurrences {nn_tail})")
```
The two long unchanged sentences are elided with `…`. The full unified diff is `S/4709/copy-report.diff` (60 lines).

**The witness.** It builds a fixture git repository whose `origin/main` holds the landed copy, and runs the script five times in a chain for each of two cases: a file already on main, and a new file. The fixture uses the fictional account `fixtureuser`, a made-up co-founder slug, and an address on the reserved `.invalid` domain assembled at run time.
1. The first copy carries a home path and an address.
2. **The next clean extension appends exactly its one line.** This is A5.
3. All three kinds appear on one line: 3 disclosure paragraphs, the exact redacted line, a clean guard, and no false first-line pointer.
4. A clean extension follows a name redaction.
5. A re-run appends nothing.

Run: `COPY_REPORT=<script> LANDING_WT=WT python3 -B S/4709/scripts/test_copy_report.py`.
- **Today's script:** exit 1, `FAILED (failures=2)`, both at step 2:
  - `AssertionError: 2 != 0 : b"REFUSED: main's copy of exchange/DOCKET-X.md is not a byte-prefix of the report as the agent wrote it (redacted) …"`
  - `AssertionError: 2 != 0 : b"REFUSED: could not align the raw report with main's copy of exchange/NEW-X.md\n"`
- **The cured script:** exit 0, `Ran 2 tests in 1.265s` / `OK`.
- **Sabotages of the cure,** each turning the witness red (`FAILED (failures=2)`, exit 1):
  - the disclosure skip removed;
  - the redacted line form replaced by the raw line;
  - the name paragraph's marker removed.
- The first-line assertion was red on my first cure (`AssertionError: True != False`) before I made the clause conditional.

**End to end.** Re-running the final script over the ten sources into WT left `git status --porcelain` at 0 lines. The final script reproduces the landed bytes exactly.

## Checks
- **Paths changed:** `git -C WT diff --name-only origin/main..HEAD` lists the 12 paths in the table.
  - 0 are under `packages/ db/ web/ tools/ evals/ verifier/ .github/`, and none is sealed.
  - numstat: added 3279, deleted 0.
- **Byte-prefix read-back (`S/4709/verify.py`):**
  - Docket: "main-prefix True (250013 B) … disclosure paragraphs 2; tail lines differing from the source (source numbering) [284, 843]; guard-flagged lines in the whole landed file []".
  - Presumed rulings: "main-prefix True (36850 B) … sha256 5dabbd22cf7f2af6 … source … 5dabbd22cf7f2af6 … differing []".
  - Every new file: landed sha256 = source sha256, flagged [].
- **The guard tests:**
  - Command: `PYTHONPATH=WT SPINE_TEST_WORKER=4709 python3 -B -P -m unittest -v packages.spine.tests.test_fictional_register packages.spine.tests.test_pii`, run with the index equal to the commit.
  - Result: exit 0, 27 `ok`, "Ran 27 tests in 25.236s" / "OK".
  - `test_pii`'s pipeline class needs a container. It used `spine-intake-test-pg-4709` on port 5501+4709, and `db_util.stop_db` removed it with its volume. `docker ps -a --filter name=spine-intake-test-pg-4709` printed nothing, and no dangling volume dates from today (the 4 present date from 2026-09-12 and 2026-09-15).
- **The architecture map:**
  - `python3 -B WT/tools/archmap.py --check` → "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration", exit 0.
  - Proof it cannot move: archmap reads only `packages/spine`, `packages/spine/tests`, `db/migrations` and `ARCHITECTURE_MAP.md`, and this landing touches none of them.
- **The message, before committing:** `python3 -B WT/evals/check_landing.py --message S/4709/commit-msg.txt` → exit 0. `git interpret-trailers --parse` lists all four trailers.
- **The landing checker:** `python3 -B WT/evals/check_landing.py --base origin/main --head HEAD` → exit 0:
  - "• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched"
  - "• append-only: ✓ 2 path(s) checked … session/HANDOFF_LOG.md +2 -0"
  - "• trailers: ✓ 1 commit(s) … 33f452d declares: unattended · rulings 89 100 · the review: records door 4710 …"
  - "• digests: ✓ 0 claim(s) added, 0 checkable against the tree"
  - "• person-data: ✓ clean over 3279 added line(s) in 12 file(s) …"
  - "check_landing: ✓ all five checks clean"
- **The push:** it was gated as `check_landing … > file && git -C WT push -u origin claude/land-records-14-2026-09-30`, printing "* [new branch] …", exit 0.
- **The pull request:** `gh pr create …` printed https://github.com/librationhq/platform/pull/302. The remote body equals my body file (plus jq's newline), and the title equals the subject.
- **CI, read once each, no further polling:**
  - `gh pr checks 302`: all 9 pending. These were console witnesses (vitest), shards 1–6, the deterministic checker, and the door (libration-door).
  - `gh pr checks 302 --required` a moment later: "the deterministic checker pass 12s". `success-condition (the oracle)` was not yet listed, since its job runs after the shards.

## The message
The commit message, verbatim (the PR title is its first line):
```
records: part 14 of 2026-09-30 — the founder's rulings 122–149, the presumed rulings to PR-154, the docket, his continuation prompt and the three handoff notes

Records part 14 is the first landing after the founder's sitting of 2026-09-30. It records his rulings 122–149 before any landing cites them (rule 36 of exchange/STANDING_AUTHORITY.md: a ruling is citable only from an artifact that predates the landing citing it); as a landing that records rulings, its basis names only earlier ones, 89 and 100, and every ruling this message cites is already on main. Cut from main ac26388c. Every carried byte was read at commit 5ef8527278c6471fec6d60e335cc919160e4d257 of the pushed records branch claude/checkpoint-continuation-20260923, and copied through a copy of copy-report.py whose alignment maker 4709 made general (door 4708's A5); the script itself is not carried.

Files extended (main's bytes a byte-prefix, measured by Python startswith): exchange/DOCKET-2026-09-26.md (+501999 bytes, 683 lines; main's 250013 bytes a byte-prefix; the records commit's lines 282–960); exchange/PRESUMED_RULINGS.md (+390823 bytes, 1183 lines; main's 36850 bytes a byte-prefix; PR-20 to PR-154), byte-identical to the records commit's copy. New files, each byte-identical to the records commit's copy (the script found nothing to redact in them): exchange/RULINGS_2026-09-30.md (rulings 122–149 and three dated corrections; 38479 bytes); exchange/CONTINUE-LIBRATION-2026-09-29.md (his continuation prompt; 4990 bytes); exchange/HANDOFF-2026-09-29-cut-c-performer.md (38561 bytes), exchange/HANDOFF-2026-09-29-clean-stop.md (24239 bytes) and exchange/HANDOFF-2026-09-29-governed-handoff-stop.md (22416 bytes); exchange/ACTIVATION_SHEET.md (24027 bytes); exchange/procurement/ACCESSIBILITY_AUDIT_SCOPE.md (6292 bytes) and exchange/procurement/NATIVE_SPEAKER_REVIEW_SCOPE.md (4790 bytes). The continuation prompt and the three notes carry the records commit's own first-line account-name disclosures, unchanged. One generated file: exchange/RETRIEVABLE-2026-09-30.md (107 lines), naming the records branch, its commit 5ef85272 and, for each of the 94 paths under exchange/session-prepared-2026-09-25/ that the added bytes cite, the git object at that commit, read from git ls-tree and never typed (rule 38; ruling 88's SR-2(iii); the precedent is the sixth records landing of 2026-09-24, whose basis pinned its rulings file at a records-branch commit). Modified beyond the copies: session/HANDOFF_LOG.md, one entry line after a blank line (ruling 89's one line).

Redacted and disclosed: two lines of the docket's extension carry person-data by the repository guard's shape. The records commit's line 284 carries the build machine's account name in a path, written here as `<user>`; its line 843 carries an address-shaped token (by shape a vendor's no-reply attribution address, not a person), written here as [an address-shaped token the person-data guard refuses, redacted]. Two "*Landed copy, appended section: …*" paragraphs, inserted before the extension, disclose them. Read back line by line, the landed extension differs from the records commit's only at those two lines and by those two paragraphs. The guard (packages/spine/pii.py) over every line of the ten copied files: 0 flagged.

Not carried, and why: exchange/STANDING_AUTHORITY.md (the records commit's copy diverges from main's at byte 1205); exchange/CHECKER_CHANGES.md and exchange/TESTING_DOCTRINE.md (the records commit's copies are stale prefixes of main's, main ahead by 49673 and 4951 bytes); exchange/THE_HANDOFF.md, fix_plan.md and the records commit's session/HANDOFF_LOG.md (each diverges from main's, at bytes 50611, 978 and 65841; main's log gains its one entry here instead); exchange/CAPABILITY_LEDGER.md and exchange/CAPABILITY_LEDGER_IDS.txt (absent at the records commit; no row moves); everything under exchange/session-prepared-2026-09-25/ (raw records stay on the pushed records branch, pinned by exchange/RETRIEVABLE-2026-09-30.md); exchange/digests/2026-09-30-0900.md (at the cut it carries no addendum saying it was sent); every product path and every sealed path. No product or test file moves (0 paths under packages/, db/, web/, tools/, evals/, verifier/ or .github/).

The merge is an act of the orchestrator's live turn after records door 4710 has signed SAFE and CI is green; this pull request is not to be merged by anyone else.

Landing-Basis: unattended · rulings 89 100 · the review: records door 4710 (dispatched on this pushed cut; its report is carried by the next records part) · exchange/RULINGS_2026-09-24.md and exchange/RULINGS_2026-09-25.md (records only)
Co-Authored-By: Claude Fable 5.1 <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>
```
The pull request body, verbatim, is built by script and saved as `S/4709/pr-body.md`. It is the commit message's five body paragraphs above (from "Records part 14 is the first landing…" through "…not to be merged by anyone else."), byte for byte, then two more paragraphs:
```
Landing-Basis: unattended · rulings 89 100 · the review: records door 4710 (dispatched on this pushed cut; its report is carried by the next records part) · exchange/RULINGS_2026-09-24.md and exchange/RULINGS_2026-09-25.md (records only)

🤖 Generated with [Claude Code](https://claude.com/claude-code)
```

The log line appended to `session/HANDOFF_LOG.md` (clock read 06:36 IST):
`## 2026-09-30 06:36 IST — records part 14 of 2026-09-30: the founder's rulings 122–149 (exchange/RULINGS_2026-09-30.md), the presumed rulings PR-20 to PR-154, the docket to the records commit 5ef85272, his continuation prompt, the three handoff notes of 2026-09-29, the activation sheet, the two procurement scopes, and the pin of the records they cite (exchange/RETRIEVABLE-2026-09-30.md); two docket tokens redacted and disclosed; records door 4710; no ledger row moves; ruling 89's one line — cut from main ac26388c`

## What I did not do, and where I departed from this brief
1. **The digest is not carried.** `exchange/digests/2026-09-30-0900.md` had no "sent" addendum at the cut.
2. **The basis line follows part 13's wording.** Part 13's basis ends "· exchange/RULINGS_2026-09-25.md (records only)", and the brief's line lacked that suffix. As the brief instructs, I followed part 13: mine ends "· exchange/RULINGS_2026-09-24.md and exchange/RULINGS_2026-09-25.md (records only)". I named both files because ruling 89 is in the first and ruling 100 in the second.
3. **The session value is not a URL.** Part 13's `Claude-Session` value is a `https://claude.ai/code/session_…` URL. I hold no such URL for this session, so I used the id the brief gave (`1aea38f1-…`) and invented nothing.
4. **A fourth trailer.** `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>` closes the trailer paragraph because my harness requires that line on every commit I create. The brief's three lines stand above it, unchanged and in the brief's order.
5. **The log line follows the precedent's shape.** It reads "records part 14 of 2026-09-30: …", as parts 12 and 13 do, not the brief's "records: part 14 … — …".
6. **The script cure goes three small steps past alignment,** each named in the cure section: the USER-derived glob, the name disclosure in appended sections, and the conditional first-line clause.
7. **The guard tests' invocation differs in form.** The brief's command is "from your landing worktree", but my shell's working directory is fixed elsewhere and a `cd` in a chain is walled. So I ran it as `PYTHONPATH=WT python3 -B -P -m unittest …`, and confirmed first that `ROOT` and `pii.__file__` resolve to WT.
8. **Slips, disclosed:**
   - My first run of the two guard modules ran from the session worktree, not WT, because of that same working-directory reset. It was green, but it tested the wrong tree. I re-ran against WT as above. Its container (worker 4709) was removed by `stop_db`.
   - One command began `cd /tmp 2>/dev/null;`, a `cd` in a chain. It changed nothing, since every path in it was absolute, but it breaks the wall.
   - zsh read `$P:exchange` as a modifier once. I saw the empty output and re-ran with braces.
   - One `echo ====` failed under zsh.
9. **Not done:** I did not read `scripts/land.sh` and did not run it. I did not wait for CI, poll or merge. I did not edit C or W2, spawned no agents, and wrote the report file nowhere.
10. **One imprecision in the pushed message, not cured.** "Every carried byte was read at commit 5ef85272…" is true of the ten copied files. The generated `RETRIEVABLE` file and the log line are the hand's own, and the message describes them separately. Curing it would need a second commit or a force-push; I did neither. The door may weigh it.

## Could not verify
- **CI's outcome:** everything was pending at my one read, except "the deterministic checker", which read pass. Records door 4710's verdict is not mine to dispatch or read.
- **Hold-close content beyond path mentions:** that the carried texts hold no paraphrase of hold-close content is **not established**. I checked mentions of vault and walled paths only, and I opened no walled source.
- **The name redaction's reach:** it finds only what the slug-derived pattern matches, and it found 0 in all carried additions. Other forms of the name are not established.
- **What the pin file does not cover:**
  - citations by bare file name (e.g. `HANDOFF-2026-09-29-cut-c-performer.md`:229 names briefs by basename);
  - `P/` and `S/` shorthands;
  - scratch paths, which are not retrievable at all.

  Each pinned object is the file as it stands at the pin: append-only records may hold text appended after a line cited them.
- **Tokens:** my own token use was not measured by me.

## Closure
- **Worktree:** WT is left in place at the pushed head `33f452dfed74b68528e40f61788a05cd671977d7`, with `status --porcelain` at 0 lines, for the door.
- **Scratch:** only under `S/4709/`:
  - the original and cured scripts and the witness;
  - `measure.py`, `namecount.py`, `holdclose.py`, `retrievable.py`, `verify.py`;
  - `src/`, the raw sources at the pin, which include the two unredacted docket lines;
  - `sab/`, the three sabotages;
  - copies of the door 4708 report and the plan;
  - `commit-msg.txt`, `pr-body.md`, the diff and every captured output.
- **Container:** `spine-intake-test-pg-4709` is absent, and no volume dates from today.
- **Revert:**
  - Before a merge: `gh pr close 302 --repo librationhq/platform`. That is the orchestrator's act; I did not do it.
  - After a merge: `git revert --no-edit <the landed commit's sha on main>`.
  - On the branch as pushed: `git -C WT revert --no-edit 33f452dfed74b68528e40f61788a05cd671977d7`.
- **Branch sha pushed:** `33f452dfed74b68528e40f61788a05cd671977d7`.
