*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4602: the hedge lift rebased onto main with the doors' points (the maker's report)

*Maker 4602 (Opus 5.5) wrote this at 2026-09-26 05:52 IST (00:22 UTC), with the time read from `date`. It is a checker change under ruling 64. I made one commit and pushed it to `claude/hedge-lift-4602`. I landed nothing, opened no pull request and spawned no agents. I opened no walled path, and none of my searches printed a line from one. Scratch files are under `<this session's scratchpad>/4602/`. The unit's first maker was 4585, whose branch `claude/hedge-lift-4585` (`491ae2d9`) is untouched.*

## Summary

- **The pushed branch:** `claude/hedge-lift-4602` at `62749fcc6aa7fceaec5db73265c5c9ff05e5bc02`. It is one commit on main `df55890c`.
- **The conflict** was the G-J4-d row. I kept main's text whole and applied 4585's change to it.
- **The rows changed:** fifteen rows now carry the new sentence. I-11 and L-S8 also say "AMBER because".
- **The instrument:** ceiling (e) is dated, and the module comment says "three tests" where it said "two".
- **The header correction** carries the reconciling clause, copied from the hand's 05:41 IST docket line.
- **The checks:** the module is green (GREEN 59, AMBER 55), and main's instrument on these rows is red on the five moved rows. The pin (212, `d32f7bb4…`) matches the id file's 212 lines. archmap and check_landing both exited 0.

## The tip and the base

- **The fetch.** `git -C <repo> fetch origin` exited 0. `origin/main` = **`df55890c781f5954432f26716b53dc9af962d1c4`** ("fix: a stop during the worker's reconnect backoff is honoured; journey 4's heading"). `origin/claude/hedge-lift-4585` = `491ae2d990ea5fca4bb198e42f6230bb5a20b7ad`.
- **The worktree.** `git worktree add -b claude/hedge-lift-4602 ~/Work/.libration-platform-worktrees/hedge-lift-4602 origin/main` printed "HEAD is now at df55890c". Then `git branch --unset-upstream` exited 0.
- **Carrying the unit.** `git cherry-pick 491ae2d9 --no-commit` printed `CONFLICT (content): Merge conflict in exchange/CAPABILITY_LEDGER.md`. The instrument applied cleanly.
  - After I resolved the conflict and made the edits, `git cherry-pick --quit` exited 0 and `CHERRY_PICK_HEAD` was gone. That way the commit carries my message and authorship and not a half-finished cherry-pick.
- **The commit** is `62749fcc6aa7fceaec5db73265c5c9ff05e5bc02`, and its parent is `df55890c`.
- **Main did not move** during the work. At 05:51 IST, `git ls-remote origin refs/heads/main` still printed `df55890c781f5954432f26716b53dc9af962d1c4`.

## The conflict and its resolution (door 4590's A1)

There was one conflict hunk, and it was the G-J4-d row. Main (`bd2a1ddb`, `df55890c`) had added the stop sentence and the third witness. The unit had changed "its module is HEDGED".

**Counting the witnesses.** `git show df55890c:packages/spine/tests/test_worker_seams.py` gives:
- 16 `def test_` in total;
- `class StandingWorkerReconnects` at line 511, with 3 `def test_` from there to the end of the file.

At door 4579's tree `e04556f5` the module has 13 `def test_` and 0 mentions of `StandingWorkerReconnects`. So all three reconnect tests landed after `e04556f5`, and 16 − 13 = 3. The row's witness column names the same three.

**How I resolved it.** `4602/resolve.py` asserts one conflict block and one occurrence of each target before it writes.

The G-J4-d capability cell, **before** (main `df55890c`):
> … AMBER: the witnesses are real worker processes whose mark, exit code and log are read back (no §2 artifact) (no §2 artifact), its module is HEDGED, and a half-open socket is not detected (the ponytail ceiling). A stop during the reconnect backoff is honoured (door 4564 A1; maker 4583, door 4588): the backoff sleeps in one-second slices and checks the stop between them and before reconnecting, witnessed by StandingWorkerReconnects's third test (SIGTERM with the database down; exit 0 within 10 s)

The G-J4-d capability cell, **before** (the unit, `491ae2d9`, built on the older main):
> … AMBER: the witness is a real worker process whose mark is read back by SQL (no §2 artifact), its two tests were not in door 4579's recorded run (they landed after its tree `e04556f5`), and a half-open socket is not detected (the ponytail ceiling)

The G-J4-d capability cell, **after** (`62749fcc`):
> … AMBER: the witnesses are real worker processes whose mark, exit code and log are read back (no §2 artifact), its three tests were not in door 4579's recorded run (they landed after its tree `e04556f5`), and a half-open socket is not detected (the ponytail ceiling). A stop during the reconnect backoff is honoured (door 4564 A1; maker 4583, door 4588): the backoff sleeps in one-second slices and checks the stop between them and before reconnecting, witnessed by StandingWorkerReconnects's third test (SIGTERM with the database down; exit 0 within 10 s)

- **Main's text is kept whole.** Its three witnesses and its evidence (DOOR-4564; DOOR-4588) are unchanged.
- **Evidence.** `evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md` is appended to the evidence cell. This is 4585's change applied as written: 4585 added it to all sixteen rows. It is my reading of "apply 4585's change to it", and I disclose it here.
- **Main's doubling, disclosed.** Main's own "(no §2 artifact) (no §2 artifact)" is now written once. That doubling is the hand's ledger step of #264, on main at `df55890c` and not made by this unit.
- **The module's comment.** Line 283 of the instrument now reads "`test_worker_seams` has gained three tests since (G-J4-d's), which that run did not include". It said "two".

## Every row changed, by id (the sentence before → after)

`4602/edit.py` changed exactly the rows that carried the old sentence. Each change was asserted to occur once, and the script asserts that no old occurrence remains. It printed `sentence rows: 15 L-S1 L-S3 L-S4 L-S5 L-S8 J-1 J-2 J-3 J-4 J-5 I-5 I-11 R-S8.tamper R-S8.truncation R-S8.egress`.

At HEAD:
- `git grep -c -e "Witnessed at CI's" -e "CI's OpenSSL 3.0.13"` over both files exits 1 (no match).
- The new sentence is counted 13 times with a capital "The" and 2 times with a lowercase "the" (J-3 and J-4): 13 + 2 = 15.

**Point 2: the moved rows' sentence (4589 A3, A4; 4590 A2).**

Before (`491ae2d9`, in each of the 15 rows): "Witnessed at CI's OpenSSL 3.0.13 on ubuntu 24.04 by door 4579's recorded run (under amd64 emulation on an arm64 host; a native run needs the sealed workflow to print the version)"

After, in 13 rows (L-S1, L-S3, L-S4, L-S5, L-S8, J-1, J-2, J-5, I-5, I-11, R-S8.tamper, R-S8.truncation, R-S8.egress): "The published verifier's OpenSSL path was witnessed at OpenSSL 3.0.13-0ubuntu3.15 — the runner image readme's package; no CI process prints it — on ubuntu 24.04 by door 4579's recorded run, under amd64 emulation on an arm64 host (a native run needs the sealed workflow to print the version)"
- The text around the sentence in each row is unchanged, whether it ends the cell or is followed by ". That run did not include …", "; the `test_worker_seams` witness is also isolated …" (I-5) or I-11's reason.

J-3 and J-4 are joined:
- **Before:** "Every witness drives the published verifier's OpenSSL path. Witnessed at CI's OpenSSL 3.0.13 … to print the version). That run did not include …"
- **After:** "Its witnesses drive the published verifier's OpenSSL path; the published verifier's OpenSSL path was witnessed at OpenSSL 3.0.13-0ubuntu3.15 — the runner image readme's package; no CI process prints it — on ubuntu 24.04 by door 4579's recorded run, under amd64 emulation on an arm64 host (a native run needs the sealed workflow to print the version). That run did not include …"
- "That run did not include …" stands as it was in both rows. J-3's reads `test_notice_page` or `test_journey_3_recipient_guided`. J-4's reads `test_the_PROCESS_ENTRY_runs_a_beat_and_says_what_is_UNCONFIGURED` or `test_journey_4_maintainer_recovers`.

**Point 3: "AMBER because" (4589 A6).** Nothing else in the two rows moved.
- **I-11.** Before: "… (a native run needs the sealed workflow to print the version). The public mirror's sync is G-J5-c". After: "… (a native run needs the sealed workflow to print the version). AMBER because the public mirror's sync is not established (G-J5-c; the map's 'mirror sync NOT ESTABLISHED')".
  - I checked the map's words at `exchange/investigations/capability-map-INV-4526.md:403`, which reads "mirror sync **NOT ESTABLISHED**". Its line 255 reads "the mirror's sync is **NOT ESTABLISHED**".
- **L-S8.** Before: "… (the production signer is G-I-6g). Doors could not verify a real TSA. Witnessed at …". After: "… (the production signer is G-I-6g). AMBER because no door could verify a real TSA (the production signer is G-I-6g). The published verifier's OpenSSL path was witnessed at …".
  - The row now carries "(the production signer is G-I-6g)" twice. The brief prescribed these exact words and said nothing else moves, so I left the earlier sentence alone (see "Not done, or done differently").

**G-J4-d** is the sixteenth changed row, covered in the conflict section above.

**The ledger against main** (`4602` row-diff script over `origin/main` and the worktree): `rows changed: 16`, namely L-S1, L-S3, L-S4, L-S5, L-S8, J-1, J-2, J-3, J-4, J-5, I-5, I-11, R-S8.tamper, R-S8.truncation, R-S8.egress and G-J4-d. That is the same sixteen as 4585's, split as 5 + 10 + 1.

## The instrument's two edits beyond `491ae2d9`

1. **Ceiling (e) (4590 A6).** Lines 152–157 now read: "… upgrade by deriving it from the witnesses' imports of the openssl-calling symbols once a second hedge class exists (2026-09-26: `HEDGED` is empty since door 4579's record; the mechanism stays for the next hedge class);".
2. **Two becomes three.** The `HEDGED` comment says "has gained three tests since" where it said "two" (the conflict section).

Everything else in the instrument is `491ae2d9`'s diff unchanged:
- the `mock` import;
- the pin's two comments and `IDS_PINNED`;
- `_OPENSSL` removed;
- the `HEDGED` comment and `HEDGED: dict[str, str] = {}`;
- `_PLANT_HEDGE`;
- the one decorator.

## The header's correction paragraph (point 5, 4590 A3)

I appended this to the dated paragraph 4585 added (ledger line 41), before its closing `*`. The part after the colon is copied from item (vi) of the hand's line `(05:41 IST) **The hand's readings on the doors' advisories …**`. That line is `exchange/DOCKET-2026-09-26.md:84` on the evidence branch `claude/checkpoint-continuation-20260923` at `79c971ac`, which is also its origin tip. It is not on main at `df55890c`: main's docket has 56 lines. I copied it without the bold markers.

> The reconciling clause (4590 A3), the hand's reading under SR-7, reversible by the founder, as the hand recorded it at 2026-09-26 05:41 IST in `exchange/DOCKET-2026-09-26.md`: the law "a door's could-not-verify keeps a row AMBER" governs a could-not-verify of the witnessed behaviour; door 4579 verified the behaviour the hedge waited on (the published verifier's OpenSSL path at 3.0.13) and could not verify the reproduction's provenance (emulation, the readme's version string, the Python build, pip's resolution, CI's per-module lines) — those are residues named in every moved row, not a hedge on the witnesses; the founder may read it the other way and the digest puts it before him in the doors' words (4589 A4).

The line carries no `|`, no fence and no colon-dash run. The module (rule 24) passed it.

## The module's counts and the red first (point 7)

**The module.** `SPINE_TEST_WORKER=4602 PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger` exited 0 and printed `Ran 3 tests in 0.608s` / `OK`. I re-ran it at HEAD after the commit: exit 0, `Ran 3 tests in 0.607s`, `OK`. Python was 3.14.3 (local).

**The counts block.** `PYTHONPATH=<wt> python3 -m packages.spine.tests.test_capability_ledger` exited 0 and printed the block below. `diff` of the ledger's lines 104–118 against that output exited 0, so the counts are the unit's: this commit moves no state beyond `491ae2d9`'s five.
```
rows: 212
class loop: 16
class ac: 72
class journey: 25
class integration: 19
class refusal: 63
class scope: 17
state GREEN: 59
state AMBER: 55
state RED: 68
state WAITS-FOUNDER: 12
state SCOPE-PHASE-2: 12
state SCOPE-PHASE-4: 2
state SCOPE-PHASE-5: 3
state SUPERSEDED: 1
```

**The red first.** This is `4602/03-battery.log`, from `bash 4602/battery.sh`, which exited 0.
- Each variant was written into the worktree and run.
- The worktree was then restored from the index with `git checkout --`, and each restore was verified by `hash-object` against the staged blobs. A failed restore exits 9, and none did.
- The final bytes match the committed blobs (`27121bfc…` for the ledger, `ae3e9fed…` for the instrument).

```
== a-main-instrument-this-ledger
exit=1
AssertionError: Lists differ: ["L-S1: GREEN resting only on witnesses a [659 chars]t`)"] != []
  L-S1: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
  L-S3: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
  L-S4: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
  I-5: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
  R-S8.egress: GREEN resting only on witnesses a door could not verify: doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x (`ubuntu-latest`)
Ran 3 tests in 0.592s
FAILED (failures=1)
== b-this-instrument-this-ledger
exit=0
Ran 3 tests in 0.518s
OK
== c-no-plant
exit=1
AssertionError: False is not true : GREEN resting only on a witness a door could not verify: not refused — got []
AssertionError: False is not true : A14 GREEN resting only on a third party's witness: not refused — got []
Ran 3 tests in 0.591s
FAILED (failures=2)
== d-main-instrument-main-ledger
exit=0
Ran 3 tests in 0.571s
OK
== e-this-instrument-main-ledger
exit=0
Ran 3 tests in 0.527s
OK
final ledger 27121bfca2a71ad0 instrument ae3e9fed63a07074
status lines: 2
```

| variant | what it ran | result |
|---|---|---|
| (a) | Main's instrument bytes (`df55890c`) on this ledger | Red: rule 14 refuses the five moved rows, and nothing else |
| (b) | This commit's bytes | Green |
| (c) | This instrument with the plant's decorator removed | Red: rule 14's two self-check lies go unrefused |
| (d) | Main's instrument on main's ledger | Green: the base is clean, so (a)'s red comes from these rows |
| (e) | This instrument on main's ledger | Green |

The `status lines: 2` in the log are the two staged files, before the commit. After the commit, `git status --porcelain | wc -l` printed `0`.

## The pin

- **At my tip,** `exchange/CAPABILITY_LEDGER_IDS.txt` has 212 lines (`wc -l` = `212`, and the file ends in `0a`).
- **Main's sidecar has not moved since 212.** Its last change on main is `7bd83e50` (`git log --oneline -3 origin/main -- exchange/CAPABILITY_LEDGER_IDS.txt`: `7bd83e50`, `e04556f5`, `717d6605`).
- **The hash, computed by hand.** `head -n 212 … | perl -pe 'chomp if eof' | shasum -a 256` gives `d32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4`, and so does the whole file.
- **By the module's own `_pin`.** `_pin(ids)` printed `(212, 'd32f7bb4d2efb0062f62e213ef049fc209bc3b00779599c5311bb213d2801ed4')`, and `IDS_PINNED == _pin(ids): True`.
- **So `IDS_PINNED` = (212, `d32f7bb4…1ed4`)** equals the sidecar's length and the sha256 of its pinned prefix at `62749fcc`.

## The register entry text (for `exchange/CHECKER_CHANGES.md`, appended by the landing)

Main's register at `df55890c` has `## 1` to `## 4`, so this is `## 5`. I wrote it from 4585's text with the rebase, the doors' points and the two dispositions the brief names. The bracketed fields are the hand's.

```
## 5 · 2026-09-26 — the OpenSSL hedge lifted on door 4579's record: `HEDGED` emptied, rule 14's self-check planted, the ids pin advanced (rulings 64, 89, 99)

- **What changed:** `packages/spine/tests/test_capability_ledger.py` — `HEDGED` is empty (its mechanism, `_hedge` and rule 14, kept; a new hedge is one entry), its comment naming door 4579's record and, as a `ponytail:` ceiling, its residue; ceiling (e) carries a dated clause ("2026-09-26: `HEDGED` is empty since door 4579's record; the mechanism stays for the next hedge class"); `_OPENSSL` removed (nothing else read it); rule 14's self-check plants the lifted hedge's two shapes (one test by name, one module-wide key) in memory with `mock.patch.dict` on the one self-check method, so its two lies are still refused; `IDS_PINNED` advances from (204, `091c08d2…`) to (212, `d32f7bb4…`), the id file unchanged since `7bd83e50`. `exchange/CAPABILITY_LEDGER.md` — sixteen rows that named the hedge: five AMBER → GREEN (L-S1, L-S3, L-S4, I-5, R-S8.egress); ten keep AMBER for their own reasons (L-S8, I-11, J-1, J-2, J-3, J-4, J-5, G-J4-d, R-S8.tamper, R-S8.truncation), I-11 and L-S8 saying "AMBER because"; L-S5 stays GREEN; in fifteen rows the hedge words become "The published verifier's OpenSSL path was witnessed at OpenSSL 3.0.13-0ubuntu3.15 — the runner image readme's package; no CI process prints it — on ubuntu 24.04 by door 4579's recorded run, under amd64 emulation on an arm64 host (a native run needs the sealed workflow to print the version)", and G-J4-d says its three tests were not in that run; door 4579's report added to each row's evidence; the witnesses that run did not include named; a dated correction under the header's hedge paragraph, carrying the hand's reconciling clause under SR-7 (reversible by the founder); the counts regenerated (GREEN 54 → 59, AMBER 60 → 55).
- **Why:** door 4579's record (`evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md`, landed in records part 9) — the five `HEDGED` witnesses green at OpenSSL 3.0.13 (`3.0.13-0ubuntu3.15`) on ubuntu 24.04 with Python 3.12.14 at its tree `e04556f5`, each alone and together (`Ran 58 tests in 285.381s`, `OK`), and the published CLI by hand GREEN: the record the header said the hedge waited for.
- **Red first (the makers' reports, 4585 and 4602):** main's instrument on the new ledger refuses L-S1, L-S3, L-S4, I-5 and R-S8.egress by rule 14; `HEDGED` emptied without the plant leaves rule 14's two self-check lies unrefused; σ1 (rule 14 off) and σ2 (a module-wide key no longer covering its tests) each red the self-check; a moved row back to AMBER is green; a moved row's witness deleted is red.
- **Commits:** `62749fcc` (maker 4602, Opus 5.5; branch `claude/hedge-lift-4602`, on main `df55890c`), carrying `491ae2d9` (maker 4585; branch `claude/hedge-lift-4585`) with the G-J4-d conflict resolved and doors 4589's A3, A4, A6 and 4590's A1, A2, A3, A6 applied.
- **The doors:** door 4589 (ordinary) SAFE and bypass door 4590 SAFE on `491ae2d9`; [the hand fills: their re-check of `62749fcc`].
- **Disclosed ceilings:**
  - the run was the amd64 userland under emulation on an arm64 host (door 4579's A2: "I did not measure it"), and no CI log prints CI's own OpenSSL; a native x64 run needs the sealed workflow to print `openssl version` (the founder's act) — the module's `ponytail:` line names it.
  - `HEDGED` stays hand-kept (ceiling (e)): a witness on the same path that no door ran at CI's OpenSSL is not refused by rule 14 (the journey rehearsals never were in it; the rows say which witnesses that run did not include).
  - Rule 13 does not read DOOR-4579 as a green run of any module; the five GREEN rows meet rule 13 through their earlier doors (4470, 4522, 4454, 4510).
  - (4590 A4) Eight rows rule 14 alone guarded — I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7, L-S8: their GREEN flip was refused by rule 14 alone; from this landing only a door's reading guards them.
  - (4589 A2) A GREEN resting only on `test_worker_seams`'s non-E\* tests, G-J4-d's three `StandingWorkerReconnects` tests among them, is no longer machine-refused; no row at the tip rests on that path alone.
- **Disposition:** the HEDGED-pin unit (docket 2026-09-25 16:57 IST item 1; brief 4560) is withdrawn, superseded by this landing (4590 A5, 4589 A7): journey 5 was never run at CI's OpenSSL by any door, and its rows say so.
- **Revert:** `git revert 62749fcc` (on a re-cut, the landed sha).
- **Digest:** [the hand fills].
```

Two things differ from 4585's text. The heading's rulings are "64, 89, 99", to match the brief's Landing-Basis; 4585 wrote "64, 89, 99, 110". And I added the (4589 A2) bullet to the disclosed ceilings; the brief did not name it, and it is one line to remove.

## Checks: archmap and check_landing

| command | exit | verbatim result line |
|---|---|---|
| `SPINE_TEST_WORKER=4602 PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger` (before the commit) | 0 | `Ran 3 tests in 0.608s` / `OK` |
| the same, at HEAD `62749fcc` | 0 | `Ran 3 tests in 0.607s` / `OK` |
| `PYTHONPATH=<wt> python3 -m packages.spine.tests.test_capability_ledger` | 0 | the counts block above; `diff` against the ledger's block exited 0 |
| `bash 4602/battery.sh` | 0 | the battery above |
| `SPINE_TEST_WORKER=4602 PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_archmap` | 0 | `Ran 13 tests in 4.243s` / `OK` |
| `python3 <wt>/tools/archmap.py --check` (before the commit, and again at HEAD) | 0 / 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `git -C <wt> commit -q -F 4602/commit-msg.txt` | 0 | HEAD = `62749fcc6aa7fceaec5db73265c5c9ff05e5bc02` |
| `python3 <wt>/evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD > 4602/07-check-landing.log 2>&1` | **0** | `check_landing: ✓ all five checks clean` |
| `git -C <wt> push origin claude/hedge-lift-4602:claude/hedge-lift-4602` (its own command, run after the checker's exit was read) | 0 | ` * [new branch]        claude/hedge-lift-4602 -> claude/hedge-lift-4602` |
| `git -C <wt> ls-remote origin refs/heads/claude/hedge-lift-4602` | 0 | `62749fcc6aa7fceaec5db73265c5c9ff05e5bc02	refs/heads/claude/hedge-lift-4602` |
| `git -C <wt> status --porcelain \| wc -l` | 0 | `0` |

The whole check_landing output:
```
check_landing: base df55890c781f  head HEAD  1 commit(s)  2 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 62749fc declares: unattended · rulings 64 89 99 · exchange/RULINGS_2026-09-25.md at df55
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 50 added line(s) in 2 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

**The trailers**, as printed by `git show -s --format='%(trailers)' HEAD`:
```
Landing-Basis: unattended · rulings 64 89 99 · exchange/RULINGS_2026-09-25.md at df55890c
Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
```

**Files changed** (`git diff --numstat df55890c HEAD`; the line counts are `git show HEAD:<f> | wc -l`; the sha256 is of the committed blob, first 16 hex):

| file | lines | numstat vs `df55890c` | sha256 |
|---|---|---|---|
| `exchange/CAPABILITY_LEDGER.md` | 336 | +20 −18 | `27121bfca2a71ad0` |
| `packages/spine/tests/test_capability_ledger.py` | 1272 | +30 −16 | `ae3e9fed63a07074` |

- **What ran.** No container was used, and none exists under my worker id: `docker ps -a --filter name=4602` printed nothing. No test module ran beyond the ledger's and `test_archmap`. The change edits no SQL.
- **Walls.** Neither path is in the `SEALED` list, and check_landing's check 1 is clean.

**The branch pushed:** `claude/hedge-lift-4602` at **`62749fcc6aa7fceaec5db73265c5c9ff05e5bc02`**.

**Revert:** `git revert 62749fcc6aa7fceaec5db73265c5c9ff05e5bc02`. On a re-cut, revert the landed sha instead.

## Not done, or done differently, and why

1. **"Nothing else in them moves" versus a clean sentence in L-S8.** L-S8 reads "(the production signer is G-I-6g). AMBER because no door could verify a real TSA (the production signer is G-I-6g)". The parenthesis appears twice because I took the brief's words literally and left the preceding sentence alone. Dropping either copy is a one-hunk edit, for the doors to weigh.
2. **J-3 and J-4 repeat themselves.** They read "Its witnesses drive the published verifier's OpenSSL path; the published verifier's OpenSSL path was witnessed at …". This is the brief's literal join: after the semicolon I only lowercased "The". "…; that path was witnessed at …" would read cleaner, but I did not change the brief's words.
3. **The reconciling clause, copied verbatim, says "those are residues named in every moved row".**
   - The moved rows name two of the five residues it lists: emulation, and the readme's version string (with "no CI process prints it").
   - They do not name the Python build, pip's resolution or CI's per-module lines. The header's correction names "no CI log prints CI's own OpenSSL" and emulation.
   - The brief said to copy, not paraphrase, so the clause stands as the hand wrote it. This is §3.17-shaped, and the doors should read it.
4. **The docket line's home.** The header cites the hand's 05:41 IST line in `exchange/DOCKET-2026-09-26.md`. That line is on the evidence branch (`79c971ac`), not on main. Until a records landing carries it, a reader of main finds the file but not the line. Rule 12 reads only the evidence column, so the module does not refuse it.
5. **G-J4-d's evidence gains DOOR-4579**, as 4585 did for every row that names that run. The brief said to keep main's text whole and apply 4585's change. I read the evidence addition as part of 4585's change.
6. **The register entry** adds a bullet for 4589's A2 and names rulings 64, 89, 99 (not 110). Both are said above.
7. **The trailer.** I used the brief's `Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>`. The harness's attribution reminder gives the form without "(1M context)", and 4585 used that form. Both parse, and check 3 is clean.
8. **Observed and not touched, because they are outside the brief:**
   - 4585's header correction says "CI's Python 3.12.14". Door 4579 lists "Byte-equality of my Python 3.12.14 with CI's tool-cache copy" under could-not-verify (`DOOR-4579.md:164`). The reconciling clause's "the Python build" covers it, but the earlier phrase compresses it.
   - Main's J-4 still says "A database restart under a standing worker is not recovered", while G-J4-d says it is built (`f3051bc2`) and AMBER. That is main's text and not this unit's.
9. **Not established:**
   - whether emulation changes any OpenSSL result (door 4579 did not measure it, and neither did I);
   - CI's own OpenSSL at test time;
   - the module under CI's Python 3.12 (every run here was the local Python 3.14.3);
   - whether G-J4-d's three tests drive OpenSSL. Door 4590 read that they do not; I did not run them.
10. **The worktree stays** at `~/Work/.libration-platform-worktrees/hedge-lift-4602`, clean. The brief did not ask for its removal.

## Slips, disclosed

- **Two `cd`s at the head of a command chain.** They were `cd /dev/null 2>/dev/null;` (it failed silently) and `cd "$W" 2>/dev/null;`. §8 and §3.20 warn against this. Both commands were read-only (a `git cat-file`/`branch` listing, and a Python read of `_pin`). Every write and every record command used absolute paths and `git -C`.
- **A mis-built comparison.** My first `_pin` comparison compared `IDS_PINNED` with `(n, _pin(...))` and printed `pin_matches False`. `_pin` already returns the tuple. The corrected comparison printed `True`. The unit was not at fault.
- **A regex that did not match.** My first counts comparison looked for a bare ``` fence, but the block opens with ```` ```text ````, so it raised `AttributeError`. I replaced it with `sed -n '104,118p'` and `diff`, which exited 0.
- **An illegal `head -0`.** Two harmless `head -0` calls printed "illegal line count" on macOS.

## Cost

- **Agents.** One: this maker, Opus 5.5. No sub-agents.
- **Tokens.** About 150k, read from this session's context counter (14,961,805 at the first reading, about 14,812,000 while writing this). That is a counter reading, not the cost ledger.
- **Tool uses.** About 60 (my count of calls, not measured by an instrument).
- **Wall time.** From 05:44 IST (the first `date`) to 05:52 IST at this report's writing, plus the writing.
- **Docker.** None.
- **Deliberately not done.** No other test module, no oracle, no gate, no landing and no pull request.

## Appended 2026-09-26 05:56 IST (00:26 UTC): the second commit, on the coordinator's message

**What this commit is.** It is `97bd762288ce63c2c7adaae087b0b242c8a3330f` on `claude/hedge-lift-4602`, and its parent is `62749fcc`. It changes the ledger's text only: `git diff --numstat 62749fcc HEAD` prints `4 4 exchange/CAPABILITY_LEDGER.md` and names no other path. No row changed state and no instrument line changed.

**The script.** `4602/edit2.py` asserts each replacement's count before it writes. It printed `four text points applied`, and `grep -c "CI's Python"` over the ledger now prints `0`.

**The four text points.** Each was taken from the word diff and read back from the file.
1. **L-S8.** "AMBER because no door could verify a real TSA (the production signer is G-I-6g)." becomes "AMBER because no door could verify a real TSA." The row now reads "All of this runs under the local test authority only (the production signer is G-I-6g). AMBER because no door could verify a real TSA. The published verifier's OpenSSL path was witnessed at …".
2. **J-3 and J-4.** "…; the published verifier's OpenSSL path was witnessed at" becomes "…; that path was witnessed at", once in each row. `grep -c "that path was witnessed at OpenSSL 3.0.13-0ubuntu3.15"` prints `2`.
3. **The reconciling clause.** "those are residues named in every moved row, not a hedge on the witnesses" becomes "the emulation and the readme's version string are named in every moved row, the Python build, pip's resolution and CI's per-module lines in door 4579's report and the header's correction — residues, not a hedge on the witnesses".
   - I checked that the cited docket line carries the same words: `git show origin/claude/checkpoint-continuation-20260923:exchange/DOCKET-2026-09-26.md | grep -c "the emulation and the readme's version string are named in every moved row"` prints `1`.
   - What each source names:
     - Door 4579's report names all three residues under Could not verify, at lines 162, 164 and 165 ("CI's per-module result lines", "Byte-equality of my Python 3.12.14 with CI's tool-cache copy", "Whether the transitive pip resolution matches CI's").
     - The header's correction names only the Python build, after point 4.
   - So "in door 4579's report and the header's correction" holds for the two sources taken together, not for each one on its own.
4. **The header's correction.** "and CI's Python 3.12.14, each alone" becomes "and Python 3.12.14 (the door's own build; its byte-equality with CI's tool-cache copy is in door 4579's could-not-verify), each alone".

**The runs:**

| command | exit | verbatim result line |
|---|---|---|
| `SPINE_TEST_WORKER=4602 PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger` | 0 | `Ran 3 tests in 0.591s` / `OK` |
| `PYTHONPATH=<wt> python3 -m packages.spine.tests.test_capability_ledger`, then `diff` against the ledger's lines 104–118 | 0 / 0 | the counts are unchanged, including `state GREEN: 59`, `state AMBER: 55` and `state RED: 68` |
| `python3 <wt>/tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `git -C <wt> commit -q -F 4602/commit-msg-2.txt` | 0 | HEAD = `97bd762288ce63c2c7adaae087b0b242c8a3330f` |
| `python3 <wt>/evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD > 4602/14-check-landing-c2.log 2>&1` | **0** | `check_landing: base df55890c781f  head HEAD  2 commit(s)  2 path(s)` … `check_landing: ✓ all five checks clean`. The trailers of both commits were parsed, there were 0 digest claims, and person-data was clean over 50 added lines. |
| `git -C <wt> push origin claude/hedge-lift-4602:claude/hedge-lift-4602` (its own command, run after the checker's exit was read) | 0 | `   62749fcc..97bd7622  claude/hedge-lift-4602 -> claude/hedge-lift-4602` |
| `git -C <wt> ls-remote origin refs/heads/claude/hedge-lift-4602` | 0 | `97bd762288ce63c2c7adaae087b0b242c8a3330f	refs/heads/claude/hedge-lift-4602` |
| `git -C <wt> status --porcelain \| wc -l` | 0 | `0` |

- **Main.** `origin/main` was still `df55890c781f5954432f26716b53dc9af962d1c4` at the push.
- **Trailers.** They are the same as the first commit's. The subject is "ledger: the hedge lift's second commit on the doors' points - four text points (maker 4602)".

**The files at the new tip** (`git diff --numstat df55890c HEAD`; the sha256 is of the committed blob, first 16 hex):

| file | lines | numstat vs `df55890c` | sha256 |
|---|---|---|---|
| `exchange/CAPABILITY_LEDGER.md` | 336 | +20 −18 | `3bc994ba33d65f29` |
| `packages/spine/tests/test_capability_ledger.py` | 1272 | +30 −16 | `ae3e9fed63a07074` (unchanged) |

**What this commit makes stale.** Items 1–3 under "Not done, or done differently", and the part of item 8 about "CI's Python 3.12.14", are cured by this commit. Items 4–7, 9 and 10 stand.

**The register entry.**
- Its "Commits:" line should read `62749fcc` and `97bd7622` (maker 4602).
- Its "Revert:" line should read `git revert 97bd7622 62749fcc`, newest first; on a re-cut, the landed shas.
- The hand fills both at the landing.

**The branch pushed:** `claude/hedge-lift-4602` at **`97bd762288ce63c2c7adaae087b0b242c8a3330f`**.

**Revert this commit alone:** `git revert 97bd762288ce63c2c7adaae087b0b242c8a3330f`.

**Slips:** none new. Every command used absolute paths and `git -C`, with no `cd`.

**Cost of this commit:** about 10 tool uses and about 20k tokens by the context counter (14,800,848 before and about 14,793,000 after). The wall time was from 05:55 to 05:56 IST.

## Appended 2026-09-26 06:07 IST (00:37 UTC): the third commit, on the re-checks' A8, A9, A10

**What this commit is.** It is `0f9182a5b9a9e8d7282f667a0d9314c9c0f568be` on `claude/hedge-lift-4602`, and its parent is `97bd7622`. Before writing it, I read both doors' "Re-check at 97bd7622" sections; both end SAFE.
- **Text only.** `git diff --numstat 97bd7622 HEAD` prints `1 1 exchange/CAPABILITY_LEDGER.md`, and the line changed is the header's correction paragraph (line 41). No row changed state and no instrument line changed.
- **The script.** `4602/edit3.py` asserted each replacement's count before it wrote, and printed `A8 and A10 applied`.

**The three points:**
1. **(4589 A8).** "as the hand recorded it at 2026-09-26 05:41 IST in `exchange/DOCKET-2026-09-26.md`" becomes "as the hand recorded it at 05:41 IST and corrected at 05:55 IST in `exchange/DOCKET-2026-09-26.md`".
   - I checked the evidence branch at `origin/claude/checkpoint-continuation-20260923` = `2df2262d`. Its line 93, `(05:55 IST)`, records the correction: "the hand's 05:41 IST reading was wrong on that count and is corrected in place above (unlanded)".
2. **(4589 A9; 4590's re-check A8).** The ledger's header states no count of these rows. `sed -n '1,100p'` over the ledger, searched for `eight|nine`, finds only line 48's "the loop's eight steps". So there is nothing to change in the tree, and the count is corrected in the register entry text below.
3. **(4589 A10).** "Python 3.12.14 (the door's own build; its byte-equality …" becomes "Python 3.12.14 (in door 4579's words "CI's own interpreter build": the `actions/python-versions` 3.12.14 tarball setup-python installs; its byte-equality with CI's tool-cache copy is in door 4579's could-not-verify)".
   - The source is `DOOR-4579.md:34`: "**CI's own interpreter build.** The image carries `python-3.12.14-linux-24.04-x64.tar.gz` from `actions/python-versions` release `3.12.14-31661455385`, which is the tarball setup-python installs".

**The runs:**

| command | exit | verbatim result line |
|---|---|---|
| `SPINE_TEST_WORKER=4602 PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger` | 0 | `Ran 3 tests in 0.619s` / `OK` |
| `PYTHONPATH=<wt> python3 -m packages.spine.tests.test_capability_ledger`, then `diff` against the ledger's lines 104–118 | 0 / 0 | the counts are unchanged, including `state GREEN: 59`, `state AMBER: 55` and `state RED: 68` |
| `python3 <wt>/tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `git -C <wt> commit -q -F 4602/commit-msg-3.txt` | 0 | HEAD = `0f9182a5b9a9e8d7282f667a0d9314c9c0f568be` |
| `python3 <wt>/evals/check_landing.py --base df55890c781f5954432f26716b53dc9af962d1c4 --head HEAD > 4602/19-check-landing-c3.log 2>&1` | **0** | `check_landing: base df55890c781f  head HEAD  3 commit(s)  2 path(s)` … `trailers: ✓ 3 commit(s)` … `check_landing: ✓ all five checks clean` |
| `git -C <wt> push origin claude/hedge-lift-4602:claude/hedge-lift-4602` (its own command, run after the checker's exit was read) | 0 | `   97bd7622..0f9182a5  claude/hedge-lift-4602 -> claude/hedge-lift-4602` |
| `git -C <wt> ls-remote origin refs/heads/claude/hedge-lift-4602` | 0 | `0f9182a5b9a9e8d7282f667a0d9314c9c0f568be	refs/heads/claude/hedge-lift-4602` |
| `git -C <wt> status --porcelain \| wc -l` | 0 | `0` |

- **Main.** `origin/main` was still `df55890c781f5954432f26716b53dc9af962d1c4` at the push.
- **Trailers.** They are the same as before. The subject is "ledger: the hedge lift's third commit, on the re-checks' A8, A9, A10 (maker 4602)".

**The files at the new tip** (`git diff --numstat df55890c HEAD`; the sha256 is of the committed blob, first 16 hex):

| file | lines | numstat vs `df55890c` | sha256 |
|---|---|---|---|
| `exchange/CAPABILITY_LEDGER.md` | 336 | +20 −18 | `11cbd9a5400c9771` |
| `packages/spine/tests/test_capability_ledger.py` | 1272 | +30 −16 | `ae3e9fed63a07074` (unchanged) |

**The register entry text, corrected.** This replaces the text in the section above; everything not listed below is as written there.
- **The rows.** The "(4590 A4)" bullet names nine rows, G-J4-d among them (4589 A9; 4590's re-check A8).
- **One sentence of mine was false.** The "(4589 A2)" bullet said "no row at the tip rests on that path alone". G-J4-d's three witnesses are all `StandingWorkerReconnects` tests, so that is untrue (4590's re-check A8). It now says "no GREEN row".
- **The reading.** The bullet also says that G-J4-d's tests not taking the OpenSSL path is "read, not driven" (4590's re-check A9).
- **The shas.** The commit, door and revert lines name the three shas.
- **Not established:** the nine-row count is the doors' measurement (4589's row scan, and 4590's `r2/05-compare.log`). I did not re-drive it.

```
## 5 · 2026-09-26 — the OpenSSL hedge lifted on door 4579's record: `HEDGED` emptied, rule 14's self-check planted, the ids pin advanced (rulings 64, 89, 99)

- **What changed:** `packages/spine/tests/test_capability_ledger.py` — `HEDGED` is empty (its mechanism, `_hedge` and rule 14, kept; a new hedge is one entry), its comment naming door 4579's record and, as a `ponytail:` ceiling, its residue; ceiling (e) carries a dated clause ("2026-09-26: `HEDGED` is empty since door 4579's record; the mechanism stays for the next hedge class"); `_OPENSSL` removed (nothing else read it); rule 14's self-check plants the lifted hedge's two shapes (one test by name, one module-wide key) in memory with `mock.patch.dict` on the one self-check method, so its two lies are still refused; `IDS_PINNED` advances from (204, `091c08d2…`) to (212, `d32f7bb4…`), the id file unchanged since `7bd83e50`. `exchange/CAPABILITY_LEDGER.md` — sixteen rows that named the hedge: five AMBER → GREEN (L-S1, L-S3, L-S4, I-5, R-S8.egress); ten keep AMBER for their own reasons (L-S8, I-11, J-1, J-2, J-3, J-4, J-5, G-J4-d, R-S8.tamper, R-S8.truncation), I-11 and L-S8 saying "AMBER because"; L-S5 stays GREEN; in fifteen rows the hedge words become "The published verifier's OpenSSL path was witnessed at OpenSSL 3.0.13-0ubuntu3.15 — the runner image readme's package; no CI process prints it — on ubuntu 24.04 by door 4579's recorded run, under amd64 emulation on an arm64 host (a native run needs the sealed workflow to print the version)" (J-3 and J-4: "Its witnesses drive the published verifier's OpenSSL path; that path was witnessed at …"), and G-J4-d says its three tests were not in that run; door 4579's report added to each row's evidence; the witnesses that run did not include named; a dated correction under the header's hedge paragraph, carrying the hand's reconciling clause under SR-7 (reversible by the founder; recorded at 05:41 IST and corrected at 05:55 IST in the day's docket); the counts regenerated (GREEN 54 → 59, AMBER 60 → 55).
- **Why:** door 4579's record (`evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md`, landed in records part 9) — the five `HEDGED` witnesses green at OpenSSL 3.0.13 (`3.0.13-0ubuntu3.15`) on ubuntu 24.04 with Python 3.12.14 (in its words "CI's own interpreter build"; its byte-equality with CI's tool-cache copy is in its could-not-verify) at its tree `e04556f5`, each alone and together (`Ran 58 tests in 285.381s`, `OK`), and the published CLI by hand GREEN: the record the header said the hedge waited for.
- **Red first (the makers' reports, 4585 and 4602):** main's instrument on the new ledger refuses L-S1, L-S3, L-S4, I-5 and R-S8.egress by rule 14; `HEDGED` emptied without the plant leaves rule 14's two self-check lies unrefused; σ1 (rule 14 off) and σ2 (a module-wide key no longer covering its tests) each red the self-check; a moved row back to AMBER is green; a moved row's witness deleted is red.
- **Commits:** `62749fcc`, `97bd7622` and `0f9182a5` (maker 4602, Opus 5.5; branch `claude/hedge-lift-4602`, on main `df55890c`), carrying `491ae2d9` (maker 4585; branch `claude/hedge-lift-4585`) with the G-J4-d conflict resolved and doors 4589's A3, A4, A6, A8, A10 and 4590's A1, A2, A3, A6 applied.
- **The doors:** door 4589 (ordinary) and bypass door 4590, SAFE on `491ae2d9` and SAFE on their re-check of `97bd7622`; [the hand fills: any reading of `0f9182a5`].
- **Disclosed ceilings:**
  - the run was the amd64 userland under emulation on an arm64 host (door 4579's A2: "I did not measure it"), and no CI log prints CI's own OpenSSL; a native x64 run needs the sealed workflow to print `openssl version` (the founder's act) — the module's `ponytail:` line names it.
  - `HEDGED` stays hand-kept (ceiling (e)): a witness on the same path that no door ran at CI's OpenSSL is not refused by rule 14 (the journey rehearsals never were in it; the rows say which witnesses that run did not include).
  - Rule 13 does not read DOOR-4579 as a green run of any module; the five GREEN rows meet rule 13 through their earlier doors (4470, 4522, 4454, 4510).
  - (4590 A4; 4589 A9; 4590 re-check A8) Nine rows rule 14 alone guarded at `df55890c` — G-J4-d, I-1, I-3, I-6, I-11, L-S2, L-S6, L-S7, L-S8: their GREEN flip was refused by rule 14 alone; from this landing only a door's reading guards them. G-J4-d joins the first check's eight because main's `evidence/doors/worker-stop-2026-09-26/DOOR-4588.md` meets rule 13 for `test_worker_seams`.
  - (4589 A2; 4590 re-check A9) A GREEN resting only on `test_worker_seams`'s non-E\* tests, G-J4-d's three `StandingWorkerReconnects` tests among them, is no longer machine-refused; no GREEN row at the tip rests on that path alone. That those three tests do not take the OpenSSL path is read, not driven (their worker starts with `PATH`, `SPINE_DATABASE_URL` and `SPINE_TENANT_ID` only; the third calls `worker.beat` in process), and door 4579's run did not include them.
- **Disposition:** the HEDGED-pin unit (docket 2026-09-25 16:57 IST item 1; brief 4560) is withdrawn, superseded by this landing (4590 A5, 4589 A7): journey 5 was never run at CI's OpenSSL by any door, and its rows say so.
- **Revert:** `git revert 0f9182a5 97bd7622 62749fcc` (newest first; on a re-cut, the landed shas).
- **Digest:** [the hand fills].
```

**The branch pushed:** `claude/hedge-lift-4602` at **`0f9182a5b9a9e8d7282f667a0d9314c9c0f568be`**.

**Revert this commit alone:** `git revert 0f9182a5b9a9e8d7282f667a0d9314c9c0f568be`.

**Still standing from the doors' re-checks and not owed by this commit:**
- Door 4590's re-check A10 and my item 4: the docket line is on the evidence branch, not on main, until a records landing carries it.
- Door 4589's A11: A1, A2 and A7 unchanged in substance.

**Slips.**
- One slip, disclosed: a `grep -o -E` with long `{0,160}` repetitions was refused by ugrep ("exceeds complexity limits", exit 2). I re-ran the read in Python. It was read-only, and nothing was written.
- Every command used absolute paths and `git -C`, with no `cd`.

**Cost of this commit:** about 13 tool uses and about 22k tokens by the context counter (14,789,734 before, about 14,767,000 after). The wall time was from 06:03 to 06:07 IST.

## Appended 2026-09-26 06:37 IST (01:07 UTC): re-carried onto main `ce2ecb52` as `claude/hedge-lift-4602-r2`

**The base.** `git -C <wt> fetch origin` exited 0, and `origin/main` = **`ce2ecb52b3f73c8b036d821fa17c5795c1004e01`** (#267, "records: part 10 v3 of 2026-09-26 …").
- **What main changed since `df55890c`.** `git diff --stat df55890c origin/main` names 7 files. The ledger is the only one this unit touches, at `2 +-`: one line, the G-A14-f row. **Main's counts block did not change** (the coordinator's message said it did; the diff shows one `-` and one `+` line, both on G-A14-f).
- **What main left alone.** `git diff --quiet df55890c origin/main --` over `exchange/RULINGS_2026-09-25.md`, the instrument and the ids file exited 0, so all three are unchanged.

**The branch.** `git -C <wt> switch --no-track -c claude/hedge-lift-4602-r2 ce2ecb52…` exited 0, in the same worktree (`~/Work/.libration-platform-worktrees/hedge-lift-4602`, clean before). The old branch `claude/hedge-lift-4602` is untouched: locally and on origin it is still `0f9182a5`.

**The cherry-picks, in order, with `-x`:**

| command | exit | verbatim | new sha |
|---|---|---|---|
| `git cherry-pick -x 62749fcc…` | 0 | `Auto-merging exchange/CAPABILITY_LEDGER.md` / `2 files changed, 50 insertions(+), 34 deletions(-)` | `be539caf7ba44b7b0689f9cdf15a716a927deabb` |
| `git cherry-pick -x 97bd7622…` | 0 | `Auto-merging exchange/CAPABILITY_LEDGER.md` / `1 file changed, 4 insertions(+), 4 deletions(-)` | `d146bf0799840165ea928bd863c08862f419b4ca` |
| `git cherry-pick -x 0f9182a5…` | 0 | `Auto-merging exchange/CAPABILITY_LEDGER.md` / `1 file changed, 1 insertion(+), 1 deletion(-)` | `410055cfed442876e08e877c7a953349bb8298d1` |

- **No conflict arose in my cherry-picks.** Git's three-way merge applied each one cleanly. My G-J4-d hunk (line 329) and main's G-A14-f line (333) are four lines apart, outside each other's context.
- **So I resolved nothing by hand, and the counts block was never in conflict.**
- **Not established:** why the landing's cherry-pick conflicted where mine did not. I did not see that cut. It may have carried other commits beside these three.

**The checks the coordinator asked for:**

- **Main's G-A14-f row is kept.** Its sha256 (first 16 hex) is `05e1f0654474b964` at both `ce2ecb52` and HEAD. `git diff ce2ecb52 HEAD -- exchange/CAPABILITY_LEDGER.md | grep -c '^[-+]| G-A14-f'` prints `0`.
- **The instrument is byte-identical to `0f9182a5`'s.** `git diff --quiet 0f9182a5 HEAD -- packages/spine/tests/test_capability_ledger.py` exited **0**.
- **The ledger's diff equals the old one.** The two stat lines are identical:
  - `git diff --stat ce2ecb52 HEAD -- exchange/CAPABILITY_LEDGER.md`: ` 1 file changed, 20 insertions(+), 18 deletions(-)`
  - `git diff --stat df55890c 0f9182a5 -- exchange/CAPABILITY_LEDGER.md`: ` 1 file changed, 20 insertions(+), 18 deletions(-)`
- **The one-line differences.** `diff` of the two full patches (`4602/21-diff-old.txt` against `4602/21-diff-new.txt`) exited 1 with exactly one difference, the `index` line, i.e. the blob ids:
  ```
  2c2
  < index 13c2b164..d87ceb72 100644
  ---
  > index 6f3e88a3..19e6a5c0 100644
  ```
  Every hunk header, context line, `-` line and `+` line is identical, the counts block included. No hunk shifted.

**The runs at HEAD `410055cf`:**

| command | exit | verbatim result line |
|---|---|---|
| `SPINE_TEST_WORKER=4602 PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.test_capability_ledger` | 0 | `Ran 3 tests in 0.624s` / `OK` |
| `PYTHONPATH=<wt> python3 -m packages.spine.tests.test_capability_ledger` (the module regenerating the counts) | 0 | `state GREEN: 59`, `state AMBER: 55`, `state RED: 68`, and the other lines as before |
| `diff` of the ledger's lines 104–118 against that output | 0 | the committed block is the module's block |
| `diff` of that output against the output at `0f9182a5` (`4602/17-counts-c3.txt`) | 0 | identical |
| `python3 <wt>/tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `python3 <wt>/evals/check_landing.py --base ce2ecb52b3f73c8b036d821fa17c5795c1004e01 --head HEAD > 4602/25-check-landing-r2.log 2>&1` | **0** | `check_landing: base ce2ecb52b3f7  head HEAD  3 commit(s)  2 path(s)` … `trailers: ✓ 3 commit(s), parsed by git interpret-trailers --parse` … `person-data: ✓ clean over 50 added line(s) in 2 file(s)` … `check_landing: ✓ all five checks clean` |
| `git -C <wt> push origin claude/hedge-lift-4602-r2:claude/hedge-lift-4602-r2` (its own command, run after the checker's exit was read) | 0 | ` * [new branch]        claude/hedge-lift-4602-r2 -> claude/hedge-lift-4602-r2` |
| `git -C <wt> ls-remote origin refs/heads/claude/hedge-lift-4602-r2` | 0 | `410055cfed442876e08e877c7a953349bb8298d1	refs/heads/claude/hedge-lift-4602-r2` |
| `git -C <wt> status --porcelain \| wc -l` | 0 | `0` |

- **#267 did not move the counts.** Main's own block at `ce2ecb52` reads `state GREEN: 54`, `state AMBER: 60`, `state RED: 68`, the same as at `df55890c`. At HEAD they are 59, 55 and 68.
- **Main at the push.** `origin/main` was still `ce2ecb52b3f73c8b036d821fa17c5795c1004e01`.

**The trailers.** Each r2 commit keeps its original message; `-x` appended `(cherry picked from commit <sha>)` inside the trailer block. `git show -s --format='%(trailers)'` parses, for each commit:
```
Landing-Basis: unattended · rulings 64 89 99 · exchange/RULINGS_2026-09-25.md at df55890c
Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>
Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
(cherry picked from commit <62749fcc… | 97bd7622… | 0f9182a5…>)
```
- **The Landing-Basis still names `df55890c`, as before.** The rulings file it cites is unchanged between `df55890c` and `ce2ecb52` (the `diff --quiet` above), and `df55890c` is an ancestor of `ce2ecb52`.
- **I did not rewrite it to `ce2ecb52`.** That would need an amend or a re-commit, and the coordinator asked for the trailers as before.

**The files at the r2 tip** (`git diff --numstat ce2ecb52 HEAD`; the sha256 is of the committed blob, first 16 hex):

| file | lines | numstat vs `ce2ecb52` | sha256 |
|---|---|---|---|
| `exchange/CAPABILITY_LEDGER.md` | 336 | +20 −18 | `4da10d975bd3513a` (differs from `0f9182a5`'s `11cbd9a5…` only by main's G-A14-f line) |
| `packages/spine/tests/test_capability_ledger.py` | 1272 | +30 −16 | `ae3e9fed63a07074` (byte-identical to `0f9182a5`'s) |

**The three new shas, oldest first:**
- `be539caf7ba44b7b0689f9cdf15a716a927deabb` (from `62749fcc`)
- `d146bf0799840165ea928bd863c08862f419b4ca` (from `97bd7622`)
- `410055cfed442876e08e877c7a953349bb8298d1` (from `0f9182a5`)

**The branch pushed:** `claude/hedge-lift-4602-r2` at **`410055cfed442876e08e877c7a953349bb8298d1`**.

**The register entry text.** Its "Commits:" line should read `be539caf`, `d146bf07` and `410055cf` (maker 4602; branch `claude/hedge-lift-4602-r2`, on main `ce2ecb52`), carried by `-x` from `62749fcc`, `97bd7622` and `0f9182a5`. Its "Revert:" line should read `git revert 410055cf d146bf07 be539caf`, newest first; on a re-cut, the landed shas. Everything else in the corrected entry above stands.

**Revert the r2 branch's three commits:** `git revert 410055cfed442876e08e877c7a953349bb8298d1 d146bf0799840165ea928bd863c08862f419b4ca be539caf7ba44b7b0689f9cdf15a716a927deabb`.

**Slips:** none. Every command used absolute paths and `git -C`, with no `cd`. I spawned no agents and used no container.

**Cost of this re-carry:** about 11 tool uses and about 10k tokens by the context counter (14,758,911 before, about 14,748,000 after). The wall time was from 06:36 to 06:38 IST.
