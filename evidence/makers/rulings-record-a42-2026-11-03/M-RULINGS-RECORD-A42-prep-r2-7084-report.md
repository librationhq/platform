*Saved verbatim from the report of maker 7084 on RULINGS-RECORD-A42; nothing below this line is added or removed.*

#7084 — MAKER, landing prep round 2 of rulings-record-a42 (id `RULINGS-RECORD-A42`): one manifest-only commit curing banner door 7083's B1 and B2, at `a15b2f02930b852aef1be6500a19baca6d91ed4e`

Worker 7084 (Opus 5.5), stream L, under root 6319. I checked the brief's sha256 with `shasum -a 256` before reading it: `41c7b7121c7659fa82619988715db0dd308e94f163bc401f7f994256a5a78070`, the value I was given. STARTED records `2026-11-03T06:00:22.426938+00:00`, so the mandatory stop is 08:00:22Z. Every time below is UTC from `date -u` or a script's UTC clock. I made no part of the rulings file or of any earlier round of this unit.

Notation: W is the reviews folder, H the hand's checkout, `<T>` my worktree (made by the brief's own `worktree add` command), `<F>` my fresh GitHub clone of main, `<S>` my scratch folder, `<S>/i/origin.git` my stand-in origin, `<S>/hand` a stand-in of H's REC holding the saves (H's REC is never written), `<S>/merged` the scratch merged tree. Paths such as `scripts/…`, `evidence/…`, `msgs/…` and `saves/…` are relative to this report's folder.

## Status first

- **Built on:** `83f946e027dcbccb4a6db4288ea9c4bd9b398cfb`, the head of `claude/rra42-prep-7077`. That branch is checked out in prep-7077's worktree, so, as the brief allows, I ran `worktree add --detach … 83f946e02` (it printed `HEAD is now at 83f946e02 landing: add tools/landing/manifests/rulings-record-a42.toml for this unit`) and then `git switch -c claude/rra42-prep-7084`.
- **Main for every measurement:** `39432d8cf3698e2c5c53c455cf8a6389da70b460` in `<F>` (`git clone --branch main --single-branch` from GitHub; `clone exit=0`; `rev-parse HEAD` printed it; porcelain `0`).
- **The commit:** `a15b2f02930b852aef1be6500a19baca6d91ed4e`, parent `83f946e027dcbccb4a6db4288ea9c4bd9b398cfb`, message `msgs/m1.txt` (the raw commit body is byte-equal to it: `raw commit body equals m1.txt: True`), ending with the brief's two trailers.
- **Scope:** `git diff --stat 83f946e02 HEAD` printed `tools/landing/manifests/rulings-record-a42.toml | 113 ++++++++++++++++++++----` and `1 file changed, 94 insertions(+), 19 deletions(-)`. `git diff --name-only` lists that file alone. Worktree porcelain `0`.
- **Branch sha pushed:** none to origin. The head was pushed only to my stand-in, as `refs/heads/claude/rra42-prep-7077`.
- **For root, the branch name.** My commit fast-forwards `claude/rra42-prep-7077`, and `[unit].branch` still names that branch, because the engine checks `--tip` against that branch's head on origin. Root's push is `a15b2f029:refs/heads/claude/rra42-prep-7077` (a fast-forward from `83f946e02`). If root pushes it under `claude/rra42-prep-7084` instead, `[unit].branch` must change in a new commit, or `check` refuses.
- **Status:** COMPLETE (last line).

## The findings and their cures

| finding | cure | old line(s) at `83f946e02` | new line(s) at `a15b2f029` |
|---|---|---|---|
| B1, `[substance].what_it_is`, last sentence | The sentence now names the overruled earlier ruling with no number and no file and line. It says two of the ten overrule it narrowly, each for a single purpose, and that the ruling otherwise stands. The record's lines 19, 29 and 111 say the same: one purpose for each of the two rulings, and the ruling stands outside them. | 110 | 119 |
| B1, `[basis].statement`, second clause | The clause now dates the standing process in words ("a later choice of his, of the sixteenth of October"), with no number and no file and line. The date is spelled because the field rule refuses a digit run outside a quotation or a `path:line`. The first clause, the cite of ruling 275 and the basis line's date are unchanged. | 66 | 73 |
| B2, the name comment | The parenthesis is gone. In its place is a clause that names no family: the glob matches no saved name of any earlier unit whose tag begins with RULINGS, whether that name sits at the top level or in a folder below it. | 7-10 | 7-10 |
| A9 (optional; taken) | The second does-not-do bullet no longer lists a delegation among the things that come from the file. | 114 | 123 |

**Meaning kept (B1).** The record still overrules one earlier ruling for two purposes. The road a rulings file takes is still the one set on 2026-10-13 (the basis line's own date and cite, ruling 275) and made standing on 2026-10-16 (the spelled date). Per the brief, the header comment keeps both lines, `exchange/RULINGS_2026-10-16.md:21` at line 34. The ruling-10 line is named in the comment by description only, as it was before.

**The B1 proof** (`scripts/proof_b1_7084.py`, written anew because door 7083 saved no script under W/7083/; `evidence/proof-b1.txt`). The script works on each text of a dry's output folder, plus the wrapped banner with its line prefixes stripped and its lines joined. It takes the engine's own words as main's engine takes them for its law list: `texts.unquoted` removes every carried report's verbatim heading and B headings, then the `manifest.QUOTED` spans are removed. From those words it collects every `manifest.PATH_LINE` cite into `exchange/RULINGS_*.md` or `exchange/STANDING_AUTHORITY.md`, and compares them with the `path:line` set on land-msg.txt's law-list rows. One kind of cite is set aside and printed: a cite into a file that main at the base does not hold, which here is only the unit's own new record (line 1, its title, and in the wrapped banner two lines of door 7024's quoted B headings that the wrap split).
- Red, on the refused package's texts (maker 7077's witness-6 dry, `"package": "a446a7ea487bea00"`): `outside law list not in it [('banner-wrapped, prefixes stripped and joined', 1, 'exchange/RULINGS_2026-09-08.md:380'), ('banner-wrapped.txt', 18, 'exchange/RULINGS_2026-09-08.md:380'), ('banner.txt', 1, 'exchange/RULINGS_2026-09-08.md:380'), ('land-msg.txt', 4, 'exchange/RULINGS_2026-09-08.md:380'), ('land-msg.txt', 85, 'exchange/RULINGS_2026-10-16.md:21'), ('log-entry.txt', 4, 'exchange/RULINGS_2026-09-08.md:380'), ('log-entry.txt', 6, 'exchange/RULINGS_2026-10-16.md:21')]`. These are door 7083's two cites. The proof also finds the ruling-10 cite in the banner, which the door's B1 did not list.
- Green, on this commit's dry (PACKAGE `2c198106b4937b59`, placeholder final maker): `outside law list not in it []`. The same `[]` on witness 6's dry, run with this report's saved form, is in COMPLETION.json (`proof_b1_w6`).

**Door 7083's B1 and B2 as decision rows: not made.** The brief asks for a `[[decisions]]` disposition for B1 and B2. Main's engine refuses any decision id that is not a capital A or R and a number (tools/landing/texts.py:363-365, `ADVISORY_ID`, and the refusal at texts.py:387, whose comment says a B id would print a blocking finding under a head that calls each row an advisory). A B1 or B2 row would therefore make `check` refuse. The engine prints both B headings anyway: land-msg.txt line 38 quotes door 7083's report with its two B headings, and the log entry names it among the carried refusals quoted in their writers' own words. This commit is the cure for both. I did not test a B row by committing one.

**Door 7083's A1 to A11, each with a row** (new lines 342-406; the engine pastes each heading because the report is in the lane):
- A1 **taken**: the statement now dates the standing process in words.
- A9 **taken**: see the table.
- A2 left with the hand: rule 36 bars naming 315 to 324 until the record is in history. It is a candidate for an engine follow-up.
- A3 noted: the log heading is the engine's fixed label.
- A4 noted: the PR byte figure is in no text, and its cause is not established.
- A5 noted: the ledger measure asks nothing of the unit, and the manifest places 7052.
- A6 left with the hand: the gate's route before the next dry.
- A7 left with the hand: the numbering re-check at landing.
- A8 noted: convention.
- A10 noted: both glosses are true.
- A11 noted: the engine's label.
- **Why the others are left:** each asks for an engine change (A2, A3), for a step only root can take at landing (A6, A7), or for nothing the manifest can cure (A4, A5, A8, A10, A11). The brief limits the optional cures to A9.

## The sweep (every sentence my commit could make false), each with its line at `a15b2f029`

| line(s) | what was false or incomplete after the change | cure |
|---|---|---|
| 12-15 | The signing-door paragraph did not account for a banner door report sitting in the lane. | It adds that the banner door that read the earlier prep's package is not this package's signing door, and that its report is in the lane like any other door's. |
| 17-24 | "the landing-prep maker whose commit adds this manifest": my commit changes the manifest, it does not add it. The vantage list had no banner door. "the prep maker's name says prep" had only one maker. | The final maker is now the prep maker whose commit is the unit's tip, the latest to change this manifest. The vantages are precheck, ordinary, bypass or banner. The prep's later round is the prep's own cure. The prep makers' names say prep. |
| 26-30 | It did not say where the earlier final maker's report now goes. | It adds that the earlier prep maker's report, whose commit added this manifest, is in the lane. |
| 32-40 | "the statement names it by its file and line instead": no longer true. | The statement names it by its date alone, with neither its number nor its file and line, so that every ruling the texts cite by file and line is in the law list. The comment keeps the line. |
| 42-48 | It said nothing of how the hand's paragraph now names the overruled ruling. | It adds that the hand's paragraph names it with neither its number nor its file and line. |
| 50-51 | "The prep that wrote this file added this one file … and changed nothing else": there are now two preps. | The first prep added the file, and the second changed this file alone. Neither changed anything else in the tree. |
| 98 | `final_maker` named 7077's report. | It now names `M-RULINGS-RECORD-A42-prep-r2-7084-report.md`, with sha256 `at-dry`. |
| 106-107 | The population gained 7077's report (no longer the final maker) and 7083's. | Both are lane rows, pinned with full sha256, 7083 with `last = "REFUSED"` (E2 placement below). |
| 342-406 | Door 7083's advisories had no rows. | Eleven rows (above). |

**Checked and still true:** the header lines 1-5; `[unit]`, including `branch` (see Status) and `rulings`; `[deps]`; the three `[[basis.cites]]`; the four `not_carried` reasons (the E2 table re-measures each); `what_does_not_change`, `merge_note` and `revert` (the unit still adds the same two files); and every earlier `[[decisions]]` row. The rows of 7052 A5 and 7060 A7 say "this prep's check and dry read the moved trunk", which is true of mine: main is `39432d8cf`, past the base `029dfb7f1`. The rows of 7020 A2, 7037 A2 and 7052 A2 say "as its header comment says", which still holds at lines 42-48. The manifest states no count of saves or reports. The texts' counts are generated, and I checked them against the population: 6 door reports carried of 9 the hand saved (7024, 7025, 7060, 7061, 7083 plus the signing placeholder; seven earlier door saves, 7083 and the placeholder), 2 ending REFUSED (7024, 7083) and 4 SAFE; 8 lane reports, 5 door and 3 maker (7028, 7032, 7077), of 12 other reports (8 lane plus 4 held).

## The saves and their placement (rule E2 with E2-P)

`scripts/saves_7084.py` (`evidence/saves-check.txt`) wrote door 7083's save in decision H's form: the header line, one empty line, then W/7083/FINAL.md byte for byte. `equal True`. Its report body is 32,570 bytes with sha256 `ef74bef5441ef646c15517ab81b3c7c2eab22f51baad05e65744def0cf6f69ac`, the value in my admission record. The script also copied W/7077/saves' eleven saves into `<S>/hand`. Each one is byte-equal to H's REC copy of the same name (`REC copy equal True` eleven times).

`scripts/e2_7084.py` (a copy of 7077's with its first line changed) runs main's `carry.report`, `carried_bytes` and `guard` from `<F>`, then `r241_6509.py --textfile` on the carried bytes, then counts E2-P's private-reference lines (`evidence/e2-main-engine.txt`):

| save | bytes | sha256 (16) | read as (kind, agent, round) | NEW | PRIOR | E2-P | guard | last | placed |
|---|---|---|---|---|---|---|---|---|---|
| `DOOR-RULINGS-RECORD-A42-banner-7083.md` (new, `saves/`) | 32,685 | `08d5b2e7d80f1272` | door, 7083, None (first) | 0 | 9 | 0 | passes | REFUSED | lane |
| `M-RULINGS-RECORD-A42-prep-7077-report.md` | 38,435 | `678e0f6a0acc95de` | maker, 7077, None (first) | 0 | 7 | 0 | passes | other | lane |
| `M-RULINGS-RECORD-A42-prep-r2-7084-report.md` (this report, `saves/`) | at-dry | in COMPLETION.json | maker, 7084, 2 (COMPLETION.json `save_guard_main_engine`) | COMPLETION.json | | | | | final maker |

The other ten re-measure exactly as maker 7077 and door 7083 measured them: 7024, 7025, 7028, 7032, 7060 and 7061 go to the lane, and 7017 (NEW 2), 7020, 7037 and 7052 (E2-P 3, 18 and 22) are held. Full sha256 values:
- 7083: `08d5b2e7d80f12727cbcd94d0122fa0cfa34ccd545de6dfb534f6876fac42f35`
- 7077: `678e0f6a0acc95de48ee86318e88dfd0fef3e007a4f6ca90e8d63965fd07cdb4`

`check` passed, and it refuses a pin that differs from its file.

**The names.** `carry.door_of` gives the round from the name's `-r(\d+[a-z]?)-` (carry.py:64). `prep-r2-7084` therefore reads as round 2, and `banner-7083` and `prep-7077` read as first reads. The heading of this report names no `DOOR`, `MAKER` or `WORKER` followed by another worker's number, so the agent comes from the name. Witness 5 (`scripts/globs_7084.py`, `evidence/w5-globs.txt`):
- `my names 13; matched by my glob 13; unmatched []`
- In H's REC top folder today the glob matches root's eleven saves only. Root must add 7083's save and this report's save before its dry.
- Every glob on main and on the four other local prep branches reports `my names matched []`.

**The RULINGS families, measured by file name only** (`ls -1 | grep RULINGS` at REC's top level and `find . -mindepth 2 -name '*RULINGS*'`). The top level holds RULINGS1, RULINGS1-LAND and RULINGS2. `founder-sitting/` holds RULINGS, RULINGS-PREPARATION and RULINGS-RECORDS saves and two candidate rulings files. These are the six families door 7083 named. The new clause names none of them, and the glob matches none (above).

**Decisions coverage** (`scripts/coverage_7084.py`, a copy of 7077's; `evidence/decisions-coverage.txt`): `reports 8; ids in the reports 51; ids in the rows 51; rows 46`, `missing []`, `extra []`, `duplicates []`. 7083's B headings by carry's form: `['B1', 'B2']`.

## Witnesses, each with its verbatim result line

**R1 checks.** `git diff --name-only 83f946e02 a15b2f029` printed only the manifest. `archmap --check` at my head printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap exit=0`.

**check and dry**, in `<F>` with main's own tools/landing on PYTHONPATH and the stand-in hand (`scripts/standin_7084.sh` and `scripts/w2_7084.sh`, copies of 7077's; `evidence/standin.txt`, `evidence/w2-i-r3-check.txt`, `evidence/w2-i-r3-dry.txt`):
- stand-in: `i standin main 39432d8cf3698e2c5c53c455cf8a6389da70b460 clone HEAD 39432d8cf3698e2c5c53c455cf8a6389da70b460 origin-url <S>/i/origin.git ls-remote 39432d8cf369 porcelain 0`
- `i r3 check exit=0: CHECK: every pre-merge refusal passed for RULINGS-RECORD-A42 on main at 39432d8cf; register entry 41 is next; nothing written`
- `i r3 dry exit=0: PACKAGE 2c198106b4937b59 — the texts are in <S>/i/w2-i-r3-out; the signing door's report must quote this line.`
- This run used a placeholder of this report in the stand-in hand: a header, a heading and one line, never saved in W or REC. Its digest stands for that run only. Witness 6's `check` and `dry` with this report's saved form are in COMPLETION.json (`witness_6_check_dry_with_saved_report`, `witness_6_package`).
- Console: `Would insert 70 banner lines + 1 blank at fix_plan.md line 19, directly under the Now anchor (longest line 78); would append the six-line entry after the log's line 1723.` The code PR is 49,197 bytes as the CI door measures it, under the 400,000-byte threshold. `The records lane: 8 reports in 1 part(s).`

**Ruling 241, the re-dried texts and the manifest** (`r241_6509.py`, sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, head `a15b2f029`). Corpus line: `corpus: rulings blobs 18 founder files 15 normalized chars 1390940 distinct windows 1315717`. Results, from `scripts/texts_7084.sh` and `evidence/w4-texts-r3.txt`:
- `land-msg.txt exit=0: FAILING HITS: 8 | by class: {'PRIOR': 8} | T1 0 T2 8 | messages 0 | private-reference lines 0`
- `banner.txt`, `banner-wrapped.txt`, `banner-wrapped-joined.txt`, `log-entry.txt`, `README-doors.md`, `README-makers.md`, `README-records-1-doors.md`, `README-records-1-makers.md`: each `exit=0: FAILING HITS: 1 | by class: {'PRIOR': 1} | T1 0 T2 1 | messages 0 | private-reference lines 0`
- `manifest at a15b2f029 exit=0: FAILING HITS: 10 | by class: {'PRIOR': 10} | T1 0 T2 10 | messages 0`
- `message m1.txt exit=0: FAILING HITS: 0 | by class: {} | T1 0 T2 0 | messages 0`
- Range mode `--frm 029dfb7f1` to `a15b2f029`: `FAILING HITS: 15 | by class: {'NEW': 5, 'PRIOR': 10} | T1 0 T2 15 | messages 3`. The five NEW rows are the rulings file's lines 7, 9, 13, 15 and 43 (lengths 31, 51, 301, 206 and 27), the doored set that door 7083 also measured. The ten PRIOR rows are in the manifest. No message row fails.

**The lead** (`W/STREAMS/tools/r241_lead.py`, sha256 `48d8afe66d6d886f8cfb45a78ed1445b39c7065779a8d708a684d294c68311eb`, copied to `scripts/r241_lead_7084.py` with M set to `83f946e027dcbccb4a6db4288ea9c4bd9b398cfb`; `diff` shows line 9 alone). Over `a15b2f029` (`evidence/r241-lead.txt`): `T1 lines 18 T2 added non-empty lines 83`, `rulings files 19 founder files 15`, `FAILING HITS: 0`. The co_author PRIOR row did not show, because that line is not among my added lines. On my earlier head `08051f917` the lead printed `RUN FAIL text=T2 at tools/landing/manifests/rulings-record-a42.toml:382 len 25`. That was a common four-word run in 7083 A7's disposition which the unit's own rulings file (in the lead's 19 files at M) also holds. I re-worded that disposition alone (Slips 1).

**Module tests on the scratch merged tree** (`<S>/merged`: a shared clone of `<F>`; `git merge --no-ff --no-commit a15b2f029` printed `Automatic merge went well; stopped before committing as requested`; staged `exchange/RULINGS_2026-10-29.md` and the manifest; scratch commit `ff4213ab5db7d2f702f77193c169ac657e874cdc`, parents `39432d8cf` and `a15b2f029`, never pushed). The runner is `scripts/w3_7084.sh`, cut to the brief's two modules, with SPINE_TEST_WORKER=7084 and macOS Python 3.14. GATE-ACTIVE was absent and the oracle count read `0` at each start. Log at `evidence/w3-log.txt`:
- `06:23:25Z mac314-test_landing_engine: Python 3.14.3 Ran 117 tests in 354.359s OK  skip-lines 0 mac314-test_landing_engine exit=0`
- `06:23:48Z mac314-test_fictional_register: Python 3.14.3 Ran 13 tests in 22.589s OK  skip-lines 0 mac314-test_fictional_register exit=0`
- `my containers before removal: []`, then `my containers after: [] merged porcelain 0`
- The commit adds and edits no SQL, so the tenancy guard is not owed.

**Field rule, before `check`** (`scripts/fieldpre_7084.py`, main's own regexes): `fields 66 with a finding 1`. The one finding is the `path:line` `exchange/RULINGS_2026-10-29.md:1` in the first sentence of `what_it_is`. The field rule admits it, and it cites the unit's own record's title line, not a ruling. `check` passed.

## Files changed (the whole commit over `83f946e02`)

| path | change | lines | bytes | sha256 (16) | blob |
|---|---|---|---|---|---|
| `tools/landing/manifests/rulings-record-a42.toml` | +94 −19 (`git diff --numstat`) | 406 | 18,621 | `1badb2b98658ee6b` | `a4d43b26eba00146deedf9447c7776351a76c082` |

Outside the tree I wrote:
- in W/7084: `saves/DOOR-RULINGS-RECORD-A42-banner-7083.md` and, after this report, `saves/M-RULINGS-RECORD-A42-prep-r2-7084-report.md`, plus `scripts/`, `evidence/`, `msgs/m1.txt`, COMPLETION.json and INDEX.json;
- in `<S>`: the stand-in, the hand, the merged tree and captures;
- one new worktree (prep-7084), one new branch in H's repository made by the brief's `worktree add`, and one fresh clone, `fresh-main-7084`.

## What the brief asked that I did not do

- `[[decisions]]` rows for door 7083's B1 and B2: main's engine refuses a B id (above). The B headings are quoted in the texts by the engine.
- Advisories other than A9 (and A1, which B1's cure answers): left, each with its reason above.
- Pushing to origin: the brief forbids it. Root pushes after its scan; I ran no A3 scan of my own.
- A Linux 3.12 run: the brief names macOS for the two modules, so none was run.

## Slips, disclosed

1. **Two amends before any push to origin.** I amended my commit twice, each time over the same parent `83f946e02`:
   - `c72f69038`: I then changed one comment sentence, so that the earlier banner door is "not this package's signing door" (its own heading calls it the signing door of the earlier package), and 7083 A11's disposition, to drop a claim about root's practice.
   - `08051f917`: the lead's one RUN FAIL above; I changed one disposition.

   Each earlier head went only to my stand-in, where it was replaced by a forced update of the stand-in ref. Each gave a passing `check`: `PACKAGE d4b6c1d63753e9f4` and `PACKAGE 84bdf701c7d2ca47`. Neither reached origin.
2. A first test run on the merged tree of `08051f917` began at 06:12:11Z. I stopped it with `kill` on its own four process ids at 06:16:36Z, because that head was about to be replaced. It had made no container. The run above is on the final head.
3. One command expanded `$HEADSHA:tools/…` under zsh, whose `:t` modifier mangled the revision. The `git show` failed, and the B1 proof on the empty copy exited 1. I re-ran it with `${HEADSHA}`. The proof above comes from the re-run.
4. My first `archmap --check` piped into `tail`, so its printed exit was tail's. I re-ran it without the pipe: `archmap exit=0`.
5. The lead writes `fails.pkl` into its working folder, and I had run it from `<T>`. The file was untracked and never committed (`git show --stat` of the commit lists the manifest alone). I moved it to `<S>`, and porcelain is `0` again.
6. One `sed` with `\|` (unsupported by BSD sed) made no change to `scripts/texts_7084.sh`. A second `sed` set its head, and `grep` shows the head is `a15b2f029` on its screen line.

## Revert

Nothing is on origin. Locally: `git -C <T> switch --detach && git -C "<H>" worktree remove <T> && git -C "<H>" branch -D claude/rra42-prep-7084`. On origin, `claude/rra42-prep-7077` stays at `83f946e02`. If root has pushed `a15b2f029` there, the way back is a reviewed reversal commit on that branch, never a force-push.

COMPLETE
