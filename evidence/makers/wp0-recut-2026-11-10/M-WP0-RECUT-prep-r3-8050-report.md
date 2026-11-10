*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 2 times; the original's sha256 is `3ba5338dbaff82a6`, as this directory's README records.*

*Saved verbatim from the report of maker 8050 on WP0-RECUT; nothing below this line is added or removed.*

#8050 — maker, WP0-RECUT cut 2: one cut-only commit on `claude/wp0-prep-7238` over `7cc10d9cc`, head `fa213860c263cb84516985fb9d1a49f6126a82a6`

Worker 8050 (Opus 5.5, high), stream L, root 6319. Before reading the brief I ran `shasum -a 256` on it, and it printed `a564f18f433a59b6688fab27132124e4ae6066a9e96e677c6ccbce77e015bc0d`, the value I was given. STARTED records `2026-11-10T04:58:36.740171+00:00`. That puts the mandatory stop at 09:58:36Z, before any extension for gate waits. Every time below is UTC, read from `date -u`.

Notation:
- W is the reviews folder; H is the hand's checkout, which I read only (its REC files and nothing else).
- `<F>` is `<HOME>/Work/libration-worktrees/wp0-cut2-8050`. Under it: `<F>/clone` (my fresh clone, which holds the branch), `<F>/fresh` (a clone of main), `<F>/fresh-ii` (the stand-in's clone), `<F>/origin-i.git` and `<F>/origin-ii.git` (local stand-in origins), `<F>/merged` (the engine's merged tree) and `<F>/s` (scratch, holding the stand-in hand).
- `scripts/…`, `evidence/…`, `msgs/…`, `words/…` and `saves/…` are relative to `W/8050`.
- TIP is `7cc10d9cc20efdf33ec22002d78174c96f80ca1f`, B is `5d5786a19` (the merge base), M is main `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`, and HD is my head.

**Nothing is pushed to origin and nothing is landed.**

## Main, at start and at finish

- Start, 04:59Z: `git ls-remote origin refs/heads/main refs/heads/claude/wp0-prep-7238` printed `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657 refs/heads/main` and `7cc10d9cc20efdf33ec22002d78174c96f80ca1f refs/heads/claude/wp0-prep-7238`. Main had not moved since door 8045 read it. `git merge-base origin/main HEAD` printed `5d5786a19a56aee17a53020eef65f7562d97033e`.
- Finish, 05:53:54Z: the same read printed `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657 refs/heads/main` and `7cc10d9cc20efdf33ec22002d78174c96f80ca1f refs/heads/claude/wp0-prep-7238`, so main had not moved. Every dry below is on that main, `d8cb12a7d`, and on its stand-in. A further read, taken after this file's last byte, is in COMPLETION.json.

## The commit

| commit | parent | tree | message |
|---|---|---|---|
| `fa213860c263cb84516985fb9d1a49f6126a82a6` | `7cc10d9cc20efdf33ec22002d78174c96f80ca1f` | `58e1655baf99` | `msgs/m1.txt`: one plain line, an empty line, the two trailers |

The branch is in `<F>/clone`: `claude/wp0-prep-7238`, checked out at TIP exactly. It holds one commit over TIP, with no rebase and no merge. **Branch sha pushed: none.**

| path | over TIP (+ −) | lines at HD | sha256 (16) at HD | sha256 (16) at TIP | blob (12) at HD |
|---|---|---|---|---|---|
| `exchange/CAPABILITY_LEDGER.md` | +2 −2 | 340 | `80fcf7703f537080` | `d7e3979384510921` | `f28ef2f4a334` |
| `tools/landing/manifests/wp0-recut.toml` | +2 −1 | 267 | `012d8452a0764a36` | `5a3e1acbaf358789` | `14f14fe2d5ee` |

The register is not a path of this commit. I re-read its sentences on these rows and none says more than the ledger (item 4).

## (1)–(3) The cuts and the swept class

`scripts/cut_8050.py` applies each cut only if its old string stands exactly once in the file, inside the named row's line. It writes through a temp file and `os.replace`. Its output: `| G-A14-d |: 181 -> 0 chars`, `| J-1.distress |: 51 -> 40 chars`, `| J-1.distress |: 121 -> 56 chars`.

- **(1) B1, G-A14-d.** I deleted the span the door wrote out: from "the tripwire lexicon holds two stem lists" through "drives, so ". The line now reads, after its dated opener: "since GS1-EM2 (pull request 368) the sentence above on what fires reads as of its own date. The state does not move". That is the wording door 8045's B1 gives.
- **(2) B2, J-1.distress.** I deleted " and a page", so the line speaks of the hold and the reply.
- **(3) A3, J-1.distress.** The line's opening clause read "GS1-EM2 (pull request 368) changes the passage dated 2026-11-03". Pull request 368 changed no ledger byte, so the clause is true only in the dated-correction sense: that is, on one of its two readings. By the brief's rule it is cut by its own words. I deleted the clause and its colon, and the line now opens "Corrected on 2026-11-10 (the hand's, ruling 199): a text made only of reserved words now opens with the hold …".

The two lines as they stand at HD are in `words/line-j1.txt` and `words/line-ga14d.txt`, and AC-7's unchanged line is in `words/line-ac7.txt`.

**The sweep.** Every clause left in the three dated lines was re-measured on M as I read it. The measures come from `scripts/measure_8050.py <clone> d8cb12a7d 5d5786a19` (`evidence/measure.txt`, rc 0), `scripts/rwproof_8050.py` (`evidence/rwproof.txt`) and `scripts/still_8050.py` (`evidence/still.txt`). None of them prints a reserved word, a stem or row G-A14-d's quoted sentence.

| row | clause, in my words | command → result | act |
|---|---|---|---|
| all three | "Corrected on 2026-11-10 (the hand's, ruling 199)" | measure: `GS1-EM2 landing: 477305100 2026-11-10T03:07:57+05:30 \| subject ends (#368): True \| first parent of M: True`; the ledger form's +05:30 date | kept |
| AC-7 | the receipt's route named in the passage dated 2026-10-25 | measure: `AC-7: passages dated 2026-10-25: 1 \| that passage cites app.py:566 for True` | kept |
| AC-7 | moved to `app.py:569` | measure: `app.py:566 at 2f2f1ef9f is the GET receipt route: True \| app.py:569 at 477305100 and at M: True True \| GET receipt routes at M: 1` | kept |
| AC-7 | when GS1-EM2 (#368) changed that file | measure: `#368 changed app.py: True` | kept |
| AC-7 | the state does not move | measure: `AC-7: state at B AMBER \| now AMBER` | kept |
| J-1.distress | #368 "changes the passage dated 2026-11-03" (8045's A3) | `git rev-parse <rev>:exchange/CAPABILITY_LEDGER.md` at B, `2f2f1ef9f`, `477305100` and M: `7fc935f90d6d` each time, so #368 changed no byte of the passage and the clause is true on one reading only | **cut** (3) |
| J-1.distress | a reserved-only text now opens with the hold (`intake.py:147`) | measure: `intake.py:147 at M is the hold: True \| :146 True`; both card-opening calls in the damper go through `intake_report` (`intake_report calls in the damper (admitted, drained): 2`); the SMS handler's early returns (`[994, 997, 999, 1050]`) answer only keywords, `any a whole reserved-only text: False`, `HELP reserved-only: False` | kept |
| J-1.distress | "and a page" | door 8045's B2: the page comes at the worker's beat, and only where an on-call contact exists (`handoff.py`'s `_page_owed`) | **cut** (2) |
| J-1.distress | its reply reads `engages` (`app.py:1061`) | measure: `app.py:1061 at M: True`; for such a text no return comes before :1061 (the row above) | kept |
| J-1.distress | as W-RW-END (:863) drives | `evidence/measure.txt`, its J-1 test line (all three fields True); each named test file resolves to one path on M (`git ls-tree -r --name-only` piped to `grep -c`: `1`, `1`) | kept |
| J-1.distress | the tripwire still does not hit it | `rwproof`: `d8cb12a7d terms 222 (exact 1) reserved 4 \| feasible on a reserved-only text: 0 at []`; control `feasible 8 of 8`. "still": `still`: `2f2f1ef9f keywords 4 forms 12 tripwire hits 0` | kept |
| J-1.distress | the state does not move | measure: `J-1.distress: state at B AMBER \| now AMBER` | kept |
| G-A14-d | the lexicon holds two stem lists … drives, so | door 8045's B1: M's lexicon holds three stem lists | **cut** (1) |
| G-A14-d | since #368 the sentence above on what fires reads as of its own date | measure: `sentences above on what fires: 1 \| the quoted sentence's tripwire verdict at 2f2f1ef9f, 477305100, M: [False, True, True]`; `the dated line cites a path:line: False` | kept |
| G-A14-d | the state does not move | measure: `G-A14-d: state at B RED \| now RED` | kept |

`rwproof_8050.py` is a structural proof, not a sample. It splits every one of the 222 tripwire terms into the reserved rule's own tokens. It then asks whether the term could match inside a text whose every token is reserved. It honours each pattern's boundary rule: no leading `\b` for the exact terms and no trailing `\b` for the stems. It assumes that any separator is available, which can only overcount, so its 0 is a bound. Its ceiling is marked in the script with a `ponytail:` comment: tokens are compared by casefold or by their decimal digits, and characters whose casefold differs from their lower form are not enumerated. The control treats each reserved word as a stem, and each word's tail as an exact term; all 8 come back feasible, so the test can turn red.

One competing reading I name and do not take: "since GS1-EM2" in the G-A14-d line might be read as also saying the sentence was current until #368. Under that reading only the verdict on the quoted sentence is measured here (False at `2f2f1ef9f`). The door's B1 gives this wording, and the brief says not to shorten it another way.

## (4) The engine fields

- `[records].final_maker` now names `exchange/session-2026-10-11-claude/M-WP0-RECUT-prep-r3-8050-report.md`, with `sha256 = "at-dry"`.
- Maker 8032's report goes to `lane`, in the maker-row form 7238's row uses, sha256 `13f1f144a4b031224f1aeb91a66a4caccb971b051c41f3647044ddbdeb1915ae`. I re-read that digest from H's REC (113,225 bytes), and it equals `W/8032/saves/`.
- The lane test ran under main's engine (`<F>/fresh`) and placed it in `lane`:
  - `scripts/e2fast_8050.py`: `maker 8032, first | True | 0 | 0 [] | passes | COMPLETE`;
  - `scripts/guardclass_8050.py`: `receipt-shaped 0 digest-claim lines [] account name False`;
  - the installed screen over its carried bytes: `rc=0 FAILING HITS: 33 | by class: {'PRIOR': 33}`, NEW 0 (`evidence/e2-lane.txt`, `evidence/guardclass.txt`, `evidence/lane-screen.txt`).
- Decision coverage, `scripts/coverage_8050.py`: `reports 8 ids in reports 22 ids on rows 22 rows 16 doors with rows 5`; 8032's report has `ids 0`.
- I re-read the manifest's and the register's sentences on these rows after the cuts:
  - The manifest's "Row `G-A14-d` is corrected by one dated passage." and "row J-1.distress stays AMBER" stay true.
  - The register's list of rows with dated passages stays true, and so does "AC-1's and J-1.distress's newest passages answer what landings since made false".
  - None says more than the ledger does, so the register is not touched.

## Witnesses

- **W-1, scope and cut-only.** `git diff --stat TIP HEAD`: `exchange/CAPABILITY_LEDGER.md | 4 ++--`, `tools/landing/manifests/wp0-recut.toml | 3 ++-`, `2 files changed, 4 insertions(+), 3 deletions(-)`.
  - `scripts/cutproof_8050.py <clone> TIP HEAD` (8032's program, extended to the ledger) gives `exchange/CAPABILITY_LEDGER.md: WORDS NEW 0`, `tools/landing/manifests/wp0-recut.toml: WORDS NEW 0`, `TOTAL WORDS NEW 0`, `rc=0`. The two engine-field rows are listed apart as `RECORDS ROWS replace` and `RECORDS ROWS insert`.
  - Its red control inserts one word in a ledger copy: `WORDS NEW 1`, `rc=1`.
  - `scripts/rowcheck_8050.py` (3.12 venv): `rows differing from P: {'J-1.distress': ['capability'], 'G-A14-d': ['capability']}`, each `head's cell a character subsequence of P's (deletions only): True`, `counts block byte-equal to P's: True | equal to regeneration: True`, `states equal: True`, `ALL ROW CHECKS HOLD`, `rc=0`.
  - Its control (one word inserted in the working file, then `git checkout`): `ROW CHECK FAILS`, `rc=1`, porcelain `0` after.
- **W-2.**
  - The merged tree is the engine's own `merge.merge` (main's `tools/landing`), built in `<F>/merged` by `scripts/merged_8050.py`: `register entry by facts.register_number: 47`; contract `lines differing from main's: [16] | each a moved key's line: True`; `merged register: main's file a byte prefix: True | then the unit's addition whole: True`; `on the merged tree: 0 check_source returned; bound files 14`. The ledger, ids, test and manifest there equal HD's blobs (`evidence/merged-blobs.txt`).
  - `test_capability_ledger` there, SPINE_TEST_WORKER=8050, after the marker cleared, oracle count `0`:
    - macOS 3.14 at 05:32:53Z: `Ran 3 tests in 5.298s`, `OK`;
    - macOS 3.12 venv at 05:33:10Z: `Ran 3 tests in 8.216s`, `OK`;
    - control (G-A14-b2's state set to `DEFERRED→phase-2`, restored from a copy and blob-equal after): `Ran 3 tests in 18.528s`, `FAILED (failures=1)`.
  - The engine's `check` and `dry` ran under main's engine (`<F>/fresh`'s `tools/landing`), with the manifest taken from HD's tree and the stand-in hand `<F>/s/hand` holding the eight REC saves and mine. `scripts/w2_8050.sh` drives them, and `scripts/finalize_8050.sh` runs every step below in one order.
  - (i) is origin's main, `d8cb12a7d`. (ii) is a local stand-in, `6ca4f29d19c3694e31d3ada90247d029d8d2b196`: main plus one fictional register entry in the engine's `land:` form (`evidence/standin2.txt`).
  - The rehearsal (`finalize_8050.sh draft`) used a draft standing in for this report's save:
    - `draft-i check exit=0: CHECK: every pre-merge refusal passed for WP0-RECUT on main at d8cb12a7d; register entry 47 is next; nothing written`;
    - `draft-i dry exit=0: PACKAGE d028b2bdeee0fe16`;
    - `draft-ii check exit=0: CHECK: every pre-merge refusal passed for WP0-RECUT on main at 6ca4f29d1; register entry 48 is next; nothing written`;
    - `draft-ii dry exit=0: PACKAGE 2c275ce59059d9ad`.

    These are not the lines of record.
  - The two-dry witness, `scripts/handfed_8050.py`: `hand-typed fields read 44; absent from a text []` for each dry. The five READMEs are byte-identical. The lines that differ are the entry number (47, 48), the base's sha, the banner's list of landings (which gains the stand-in's entry), and the stamp's digests.
  - B1, `scripts/b1_8050.py`: `i outside list []`, `ii outside list []`.
  - **The CHECK and PACKAGE lines of record** come from `finalize_8050.sh final`. That run takes this file's real save and is made after this file's last byte, so its lines stand in COMPLETION.json and not here.
- **W-3, screens, by the installed screen** (sha256 `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, checked).
  - Commit message: `rc=0`, `FAILING HITS: 0`.
  - The three dated lines: `rc=0`, `FAILING HITS: 0` each.
  - The manifest: `rc=0`, `FAILING HITS: 8 | by class: {'PRIOR': 8}`.
  - The range `<clone> HEAD --frm 5d5786a19`: `FAILING HITS: 46 | by class: {'BRANCH-MESSAGE': 6, 'PRIOR': 40} | T1 6 T2 40 | messages 23`, `rc=0`, NEW 0.
  - `--frm TIP`: 5 PRIOR, each on ledger :229 or :334, which are whole-row lines, in words those rows already held.
  - The rehearsal's dry texts, by `scripts/screens_8050.sh`, came to 26 files, each with `rc=0` and no NEW row:
    - the save and its carried bytes: `FAILING HITS: 0` each;
    - the manifest: 8 PRIOR; the commit message: 0;
    - each dry's `banner-wrapped.txt` 3 / 4 PRIOR, `banner.txt` 5, `land-msg.txt` 11, `dry/land-msg.txt` 11, `log-entry.txt` 3, `README-doors.md` 5, and the four records READMEs 2 each;
    - the landing message with the bridge paragraph joined (`scripts/bridge_msg_8050.py`, `W/6319/tools/bridge_a44.py`'s own expression from its line 160): 11 PRIOR for each dry.

    Summary line: `done 05:52:35Z files 26 nonzero-rc 0 NEW-rows 0`. The same screens over the final pair's texts stand in COMPLETION.json.
- **W-4**, `scripts/stopgap_8050.py` (a hunk parser): `over git diff -U0 5d5786a19 head: added lines 416; whose text begins with a plus sign 0; quoted paths 0`; over TIP, `added lines 4; … 0; … 0`.
- **W-5**, `push_scan.py <clone> d8cb12a7d fa213860c <clone> d8cb12a7d`: `push set d8cb12a7d..fa213860c: 122 objects …; commits 23`, `walled paths: 0`, `hits by class: {'person-data:email': 23}`. The same counts come back with main's engine tree.
  - `scripts/a3class_8050.py`: 21 messages `email hits 1; without its Co-Authored-By lines 0`, and 2 messages with three Co-Authored-By lines. Every address is in the engine's trailer set, so every hit is a trailer.
- **W-6.** `scripts/save_8050.py` writes `saves/M-WP0-RECUT-prep-r3-8050-report.md` from this file's final bytes: the line `*Saved verbatim from the report of maker 8050 on WP0-RECUT; nothing below this line is added or removed.*`, one empty line, then FINAL.md unchanged. The finalize script copies it into the stand-in hand and `cmp`s the copy. Its bytes, its sha256 and the `cmp` of its body against FINAL.md stand in COMPLETION.json, since a file's digest cannot stand in itself.

## For root

1. **The PACKAGE lines of record are in COMPLETION.json**, from `finalize_8050.sh final` over this report's real save, on main `d8cb12a7d` and on its stand-in. If main moves before signing, root re-dries.
2. **A3 is cut**, not left, by the brief's rule (true on one reading only).
3. The engine reads my save name `…-prep-r3-8050-…` as maker 8050, round 3. The header comment's naming sentence (man:11-12) speaks of `-rN-` for a door's vantage and of `prep` for the prep. I judged it not falsified (prep stands in the vantage slot) and left it.
4. No member words added or changed.
5. Main has not moved: `d8cb12a7d` at 05:53:54Z.
6. The saves root copies into REC, each under `exchange/session-2026-10-11-claude/`, are the eight already there plus `M-WP0-RECUT-prep-r3-8050-report.md` (this report's save, `W/8050/saves/`).

## Gate waits

- From 05:14:10Z to 05:32:45Z: 18 min 35 s, marker `t3-trail-ledger gate`. The w2 loop also held from 05:17:00Z to 05:32:01Z.
- No test ran while the marker stood. Total wait: 18 min 35 s.

## What I did not do

- CI's Linux 3.12 and the emulated image: not run. The ledger test ran on macOS 3.14 and in the macOS 3.12 venv, and inside each dry's own copy.
- I ran no module but `test_capability_ledger`. The brief allows only that one, and the dry runs the engine's own checks over the merged tree.

## Revert

`rm -rf <HOME>/Work/libration-worktrees/wp0-cut2-8050`. Nothing was pushed, and TIP on origin is untouched.

## Slips, disclosed

1. I read THE_HANDOFF §8 after my first commands (the clone among them).
2. My terminal printed row G-A14-d's quoted sentence once (my mask covered double quotes only). Once more it printed the reserved word set and the exact term while I grepped `tripwire.py`. None of it is copied into any kept file or this report.
3. Five commands opened with a `cd` inside a chain, into `/tmp` or my own folders.
4. `measure_8050.py`'s first run raised `KeyError` and `rwproof`'s first run failed on `2f2f1ef9f`. Both were re-run, and only the re-runs are quoted.
5. The first range screen ran under `nohup … &` without its exit status, so I re-ran it with the status recorded. The rehearsal ran under `nohup … &` too.
6. The rehearsal was launched while the marker stood. Its save, screen and lane steps ran then, which are not tests. Its dry held on the marker.
7. A blanket `8032→8050` replacement also rewrote lineage numbers in the copied scripts' docstrings (SOURCES.txt says so).
8. I handed back once early, with an INCOMPLETE version of this file, while my rehearsal was still running. Root sent me back to finish. My foreground wait for that rehearsal ran past one command's limit and the harness moved it into the background. I waited for it to finish (05:53:06Z) before going on.
9. Screened before its save, this file held one NEW row: 28 characters in one row of the sweep table, matched in a ruling-record file. I reworded that cell, and the file then screened with no NEW row. That re-screen ran before this item was added.

COMPLETE
