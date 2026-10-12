*Saved verbatim by the orchestrating hand from worker 4933's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:12 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4933: disclosure door over the R-3 payload

**Who and when.** I am worker 4933, a read-only door, and I built none of this payload. I finished at 11:10 IST on 2026-10-11 (`date` read 11:09:58 IST). The worktree's `git status --short` matches the session-start snapshot. I wrote only under `<scratchpad>/4933/`: derive.py, headers.py, residue.py, ten.py, and main's `pii.py`, copied with `git show main:` at `a2eed0dfb`. I fetched nothing, pushed nothing and did not open `r2/` (see Could not verify).

In the cites below, P is `<scratchpad>/r3/payload/evidence/` and O is `exchange/session-2026-10-11-claude/`. "orig :N" is line N of the original; the copy's line is N+3.

## Evidence, by mandate item

**1. Proof, re-run.**
- `python3 -I r3/tools/verify.py` exits **1** and prints "126 copies checked, 121 cmp exit 0, 7 failures; 131 payload files, 2104341 bytes".
  - `DOOR-R2-restore-point-disclosure` and `DOOR-R2b-banner` fail `cmp` and also print "HEADER DOES NOT NAME THE ORIGINAL".
  - `land-msg-r2.txt`, `banner-r2.txt` and `log-entry-landing-r2.txt` fail `cmp`.
  - So the maker's claim "All 126 copies return `cmp` exit 0" does not hold on re-run.
- `scan.py` exits 0.
- My own code (derive.py) uses its own regexes and does not read `applied.json`. It covers all 121 copies whose originals are outside `r2/`:
  - 106 are byte-equal after the two substitutions alone. M-LED3 is among them, under my truncated-tail rule.
  - 13 differ only at the named cures, the withheld spans and the 12 bare-token lines.
  - 2 differ at tails the hand appended after the build (B1).
- **Ten copies, re-derived with my own cures (ten.py), then `cmp`:** DOOR-S4-a, DOOR-QG1r-a, DOOR-FD1-b, DOOR-R1b, M-S5, M-S3, M-LED3, INV-A, INV-L, INV-C. **`cmp` exit 0 for all ten.**
  - The ten are 4 doors, 3 makers and 3 investigations, not two per subfolder: the capture and landing originals sit in `r2/`, which this brief walls.

**2. Cures: every named cure is present.**
- M-S3 orig :89 and :109, and DOOR-S4-a :135 → `<private-capture>`.
- M-S5:
  - :39 and :128 → `<binding-port>`;
  - :40 → `<run-prefix>`, twice;
  - :22–30 collapsed to door 4927's exact line. Its sha prefix `9d4bbc518b7f` is in orig :32.
- DOOR-R2-restore :378 and DOOR-QG1r-a :136 → `<account>`.
- M-LED3 :62, both fragments.
- **The 22 withheld spans sit exactly on door 4930 A3's lines:**
  - DOOR-R1b :30, :93, :112 (×2), :170, :174, :221;
  - ARRIVAL :29;
  - DOOR-R1 :235 (×2);
  - INV-A :108, :114, :118, :119, :121, :122, :189;
  - INV-C :210, :211 (×2);
  - INV-I :121;
  - INV-G :16.
- 21 spans run from quote mark to quote mark. DOOR-R1b :30 is the trailer text after the key. Outside each label, every byte equals the original (a structural regex in ten.py).
- **Beyond the doors' lists:** only the 12 bare tokens (A1), and the landing copies carried without headers (B1).

**3. Headers.** I checked all 121 headers whose originals are outside `r2/`:
- Line 1's path exists. Its sha256 and byte count equal the current original's for 119 of them.
- Line 1 states the offset of 3; M-S5's split offset is stated. Line 3 is blank.
- **Line 2's counts equal my own independent counts in all 121.** The classes counted: home path, slash prefix, truncated fragment, bare token, withheld spans, attribution lines, and each placeholder.
- **Who wrote each body:**
  - The four self-written files match cost-ledger rows 4841 (:11), 4856 (:26), 4859 (:29) and 4878 (:51).
  - "Line 1 sits above the hand's note" is confirmed by reading line 1 of DOOR-ACT0-b, M-FD1-3, -4, -5 and -6, M-QG1r-cure and -recut, and INV-I, -K and -L.
  - Each header's "note is the original's line 1/3" matches its original.

**4. READMEs.** These claims are true of the payload as built:
- The counts 66 (top 5, act0 4, fd1 20, fd1c 7, led 15, qg 9, store 6), 39 and 16, which I re-derived from the copies' line 1.
- 16 door copies end REFUSED: the 4 paired ones plus the 12 listed (doors README :106–140).
- The restore cites :301, :307–330, :336–364 and :433.
- DOOR-S1: REFUSED at :249, SAFE at :400.
- Main's `test_fictional_register.py:221` is `_COMMIT_TRAILER = {("evidence/", b"noreply@anthropic.com")}`.
- The captures: RED and GREEN, `db27b2d02`, `pull/324`, the Python 3.14.3 warning, and one carriage return in each.
- The stay-local lists match the payload.

These are false now: doors README :152, and the "`cmp` exited 0" sentences (B1).

**5. Residue, over all 131 files.**
- `grep -ci deepanker` is nonzero only at M-QG1r-recut copy :14 (orig :11) and DOOR-R2-records-pr324 copy :22 (orig :19). Both are the commit-author name.
- `claude-501`: 0 files. Session UUID, its head or its tail: 0 files.
- The cured capture, binding and run-prefix values, the M-S5 :22–30 lines and the withheld spans: 0 verbatim lines.
- The `/private/tmp` hits are generic or placeholders: LED3-e copy :51, LED4-b copy :48, and restore copy :164 and :295 (`<random>`).
- **Main's `non_fictional_pii`:**
  - Whole files: `['email']` in 28, `[]` in 103.
  - By line: 33 hits, all `noreply@anthropic.com`, and 0 elsewhere. All of them are under `evidence/`.

**6. Captures.**
- The clone capture reads `<scratchpad>/r2/clone` at copy :5 and :39. The first run reads `/Users/<account>/…` at the same lines.
- No `/var/folders`, `/tmp/` path, loopback port, container, DSN or credential appears.
- The failure lines at copy :586–590 name repository-relative `.claude/worktrees/<name>/…` paths. They do not name the account (A4).

## BLOCKING

**B1. Five copies no longer equal their sources, and the payload's own proof fails on re-run.** After the 10:10 build, the sources changed:
- The hand appended scan 5 (SAFE) to O/`DOOR-R2-restore-point-disclosure.md` at 10:18 (orig :437–486).
- It appended round 3 (REFUSED) to O/`DOOR-R2b-banner.md` at 10:22 (orig :133–210).
- The three `r2/` drafts were rewritten at 10:23:25 (mtimes).

The two door copies are faithful prefixes: the sha256 of the first 26,664 and 15,888 bytes of the current originals equals each header's sha. But:
- Each header names a sha that the local original no longer has.
- Doors README :152 says "The copy here is of the whole original", which is now false.
- The restore copy ends at scan 3's REFUSED, while its original now ends at scan 5's SAFE (:486).
- The R2b copy ends SAFE, while its original now ends REFUSED.

The three landing copies carry no header and no pin, so nothing ties them to a draft state. They are now superseded drafts of R-2, whose banner door refused at 10:22.

Cure:
- Freeze the sources, then re-run build.py and verify.py; expect 126 of 126.
- Update the doors README: :45, :152, the restore's verdict entry, and R2b added to the REFUSED list.
- Either drop `landings/…/r2/` until R-2 lands, or re-copy it at the freeze and pin each file by sha.
- Re-door only that delta.

## Advisory

- **A1. The 12 bare `claude-501` → `<scratchpad>` substitutions are a cure no door named, and they make some door sentences read false.**
  - They are disclosed in each header and in doors README :65–67 (pr324 ×3, restore ×5, R2b ×3, ACT0-banner ×1). Door 4927 A3 asked only for a count of 0.
  - Restore orig :238 now says main carries "183 with `<scratchpad>`", and R2b orig :24 says the same.
  - Restore orig :378 now says "No `<account>` or `<scratchpad>` string is left", in a copy that carries `<scratchpad>`.
  - Cure: use a distinct placeholder (for example `<harness-temp-name>`), recounted in the four headers; or add a README sentence saying what `<scratchpad>` stands for on those lines.
- **A2. The label says "the founder's words" over spans that door 4930 A3 classes otherwise.**
  - A Codex-drafted prompt: DOOR-R1 :235 (×2) and INV-A :189.
  - Packet option texts: INV-A :114 and :118–122, INV-C :210–211, INV-I :121, INV-G :16.
  - Root's summary of his request: INV-A :108.
  - The READMEs describe them correctly (investigations README :59–67; doors README :75). The brief prescribed the label, so changing it is the hand's call.
- **A3. The founder's words outside the withheld spans, for batch item 14.** I matched every 4-word run of the 22 spans against all 131 files, then read each hit.
  - **Section 8:**
    - DOOR-R1b orig :171 (the trailer's paraphrase);
    - DOOR-R1b orig :188 (a two-word grep string);
    - both captures, orig :3 (copy :6);
    - `land-msg-r2.txt` :3 and :25.
  - **His command, not section 8:** DOOR-R1b orig :94 quotes his four-word qualifier. The maker's list does not have this one.
  - **The hand's description, not his words:** INV-ACT0-landing-draft orig :90.
  - **Hits that pass:** the remaining matches are the FOUNDER-RELEASES file name, at DOOR-R1 :29 and :209, ARRIVAL :22, INV-A :124, INV-C :190, INV-G :16 and :201, and M-LED1 :103.
  - This method cannot find words of his that were never withheld anywhere.
- **A4. Two worktree names in the first run's capture are new to main:** `upbeat-austin-0897b0` and `new-session-707c6d` (copy :587–590). `git grep` on main finds 0 and `git log main` finds 0. They are repository-relative harness labels and carry no account. They pass under door 4841's reading.
- **A5. `Claude-Session: local_a946506c-…` lands** at `land-msg-r2.txt` :26, INV-ACT0 orig :91, DOOR-R1b orig :31 and elsewhere.
  - No `local_` value is on main.
  - It is the session-label class that door 4920 counted (restore orig :138) and door 4930 passed. It is not the scratchpad UUID.
  - It passes.
- **A6. My own slips.**
  - Running verify.py, as the brief directed, rewrote `r3/PROOF.tsv`: the maker's `623a0e8e…` is now `88d645de…`, which records the five failures.
  - `SCAN.tsv` (`d5f6a458…`) and `PAYLOAD-SHAS.txt` (`a88e2ac2…`) were rewritten with identical bytes.
  - Two read-only commands began with a `cd` into my scratch directories (the §8 E-3 class).
  - I `stat`ed three top-level files in `r2/` for size and mtime only, reading no content.
  - My tool output, not this report, showed 4-word fragments of the withheld spans while I judged the overlaps.

## Could not verify

- **The capture and landing originals.** They sit in `<scratchpad>/r2/`, which this brief walls. For them I rely on verify.py:
  - both captures: `cmp` 0, and header sha and byte count match;
  - the three landings: `cmp` 1.
  - I did not see what changed in the drafts at 10:23:25.
- **Commit `db27b2d02` and PR #324.** The commit is not in the local object store, and I fetched nothing.
- **Whether each body equals its agent's hand-back.** I had no transcripts. Nor could I tell who wrote the markdown headings that sit above the hand's note at line 3.
- **Main's `test_fictional_register` over a tree holding the payload.** I did not run it. The email result rests on `non_fictional_pii` and on reading :221.
- **Whether a push reviewer would accept these files.**

REFUSED
