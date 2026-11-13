*Saved verbatim from the report of door 8275 on BARE-HELP-DANGER; nothing below this line is added or removed.*

#8275 door (banner, the signing door) of BARE-HELP-DANGER on main 2b3a7d4f9

PACKAGE b404fcb1b335a22e

Worker 8275, stream L, under root 6319. I built none of this unit and judged no earlier round of it. Brief `W/8275/BRIEF.md`, `shasum -a 256` = `a2bd11b8fd51218b52b8291d79228977e69ef37a543a797faf480b68bc488625` (the pin) before I read it. W = the campaign folder; my folder `~/Work/libration-worktrees/door-8275` holds C (my clone, origin set to GitHub, main and TIP fetched from origin), K (a fresh clone of C checked out on main 2b3a7d4f9, tracking origin/main), SH (a stand-in hand: a `cp -Rp` of the hand's REC folder, `diff -rq` rc=0, walled names 0), MH (the merged tree) and SB (the sabotage tree). Programs and captures are under W/8275 (`scripts/`, `runs/`, `records.txt`, `screen-texts.txt`, `screen-range.raw`, `mh-build.txt`).

- **Began:** `W/8275/STARTED` = 2026-11-13T08:36:13Z. Main at begin (`git ls-remote https://github.com/librationhq/platform.git`, 08:36:35Z): `2b3a7d4f92d64c311796fa0e4f9bb913c04d8dc4 refs/heads/main`; `73b591f388b9ccf58466e780aa4110e36e1baa6d refs/heads/claude/bare-help-danger-record-7421` (= TIP).
- **Closed:** 2026-11-13T08:47:41Z (`date -u`, before the screens of this file). Main at close (ls-remote, same moment): `2b3a7d4f92d64c311796fa0e4f9bb913c04d8dc4 refs/heads/main`, TIP unmoved. Main did not move during my clock.
- GATE-ACTIVE absent at each check; the oracle count printed `0` before the heavy steps.

The final maker's report, named by its file in the hand's record folder: **`M-BARE-HELP-DANGER-record-7421-report.md`**. What I checked of it: its save is header line + one empty line + `W/7421/FINAL.md` bytes (`records8275.py`: `header+blank+source True`), its sha256 is the dry's pin `e02bdc4bb3989be3`, its last line `COMPLETE`; I read "For root" and item 7a whole, and its item 3 (the refusals) against the texts my own dry wrote (item 4 below); person terms over it `0 line(s)`; the person-data guard returns `[]` for it.

## 1. Main's move against the unit

- `git merge-base 2b3a7d4f9 TIP` = `645ff234817c9727cf4f17340fcbe53f467df12e` (= the manifest's `base`). Two name lists: `git diff --name-only MB 2b3a7d4f9` 68 paths, `git diff --name-only MB TIP` 8 paths; `LC_ALL=C comm -12`: `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`. Each has its `[[merge.file]]` row (manifest lines 29-32 `register-append`, 34-37 `regenerate-map`, `clean_ok = true`). **No both-sides path without a row.**
- `git log e203fb2da..2b3a7d4f9`: one commit, `2b3a7d4f9 land: … ENGINE-ADMITS-CODEX (rulings 64 278 286) (#390)`; its 13 paths are the engine (`tools/landing/__main__.py`, `manifest.py`, `texts.py`, `CATALOGUE_MAP.md`, `manifests/engine-admits-codex.toml`), `packages/spine/tests/test_landing_engine.py`, the register, `fix_plan.md`, `session/HANDOFF_LOG.md` and four evidence files.
- Blob equality e203fb2da vs 2b3a7d4f9 (`git diff --quiet`, rc=0 each): `packages/spine/api/app.py`, `packages/spine/intake/damper.py`, `packages/spine/intake/tripwire.py`, `packages/spine/tests/test_sms_help.py`, `packages/spine/tests/test_sms_inbound.py`, `ARCHITECTURE_MAP.md`, `db`, `web`, `evals/check_landing.py`, `tools/session.py`, `tools/archmap.py`. (`packages` as a whole rc=1, by `test_landing_engine.py` alone.) Root's expectation holds: #390 moved no path the unit's product or tests touch, so door 7416's and check 7412's product readings carry by blob equality. TIP differs from the doored head 1da6e962b by the manifest only (`git diff --stat 1da6e962b TIP`: 1 file, +5 −2: the branch, the final maker, three `not_carried` rows); the manifest copy in E is byte-equal to TIP's (`cmp` rc=0).
- **The merged tree, rebuilt.** `build_t.py` (copied from W/7421 with its source digest in line 1, no other change) over main's engine from K: `entry (facts.register_number on MAIN): 58`; the two rows' sentences; `unmerged after the engine's merge: []`; tree `f5aeced6630b42753925f91a6c8d61ef97b396ac`, scratch commit `1880f3460…` (parent 2b3a7d4f9, never pushed). Register by append, re-derived by my own program: `main prefix True` (729,242 bytes of 732,984), the suffix starts with the unit's 11 added lines over 645ff2348 (`True`), then one empty line and one generated landing note that ends `lands as entry 58.` Map: `python3 -I tools/archmap.py --check` in MH: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc=0. Every other path of `diff --name-only 2b3a7d4f9 MH` equals TIP's blob (rc=0 each, six paths).

## 2. My own dry

Main's engine (K at 2b3a7d4f9, the engine #390 landed), local date `2026-11-13 14:07:55 IST`, `--clone K --hand SH --tip 73b591f388b9…`, the manifest a byte copy named `bare-help-danger.toml`:
- `check` rc=0: `CHECK: every pre-merge refusal passed for BARE-HELP-DANGER on main at 2b3a7d4f9; register entry 58 is next; nothing written`.
- `dry` rc=0: the same FINAL MAKER and TIP lines as root's console, the same two merge sentences, the same summary (88 banner lines at `fix_plan.md` line 19; code PR 159,784 bytes; records lane 11 reports in 3 parts), and `PACKAGE b404fcb1b335a22e`. `git -C K status --porcelain`: 0 lines.
- Against root's package: `diff -r out E/out` rc=0; the sorted `shasum -a 256` lists of all 13 files (DRY-STAMP.json included) `cmp` rc=0. **Every file byte-equal.**

## 3. Runs on the merged tree

MH, one module at a time, `SPINE_TEST_WORKER=8275`, `PYTHONDONTWRITEBYTECODE=1` (nothing written into the venv), driver `scripts/run8275.sh` (GATE-ACTIVE checked before each module; never present):

| row | interpreter | module or test | start (UTC) | Ran | last line |
|---|---|---|---|---|---|
| r1 | 3.12.14 (W/6406/venv312) | test_sms_inbound | 08:39:26 | Ran 25 tests in 77.832s | OK |
| r2 | 3.12.14 | test_sms_help | 08:40:47 | Ran 4 tests in 53.992s | OK |
| r3 | 3.12.14 | `LandingEngine.test_every_generated_text_copies_no_ruling_in_its_own_words` | 08:41:44 | Ran 1 test in 13.157s | OK |
| r4 | 3.14.3 | test_sms_inbound | 08:41:58 | Ran 25 tests in 102.958s | OK |
| r5 | 3.14.3 | test_sms_help | 08:43:44 | Ran 4 tests in 53.434s | OK |
| r6 | 3.14.3 | the wording test | 08:44:41 | Ran 1 test in 10.428s | OK |
| s1 | 3.12.14 | test_sms_inbound, SB sabotaged | 08:45:00 | Ran 25 tests in 61.984s | FAILED (failures=9) |
| s2 | 3.12.14 | test_sms_help, SB sabotaged | 08:46:05 | Ran 4 tests in 33.118s | FAILED (failures=3) |
| s3 | 3.12.14 | test_sms_inbound, SB restored | 08:46:46 | Ran 25 tests in 45.523s | OK |

The wording test runs at MH against main's `test_landing_engine.py` (the module #390 changed) and its corpus on MH's disk.

**My sabotage** (own, not door 7416's line removal): in SB (a worktree at MH's scratch commit) `_BARE_HELP = frozenset({"help"})` became `frozenset()`, so the third disjunct is false for every non-empty body and a bare HELP is again not held, main's old behaviour; probe in SB: `reserved_word_hit('HELP')` `False`, `reserved_word_hit('EMERGENCY')` `True`. Under it, s1 went red: W4a (`test_the_TOKEN_RULE_holds_the_word_in_every_dress_and_never_inside_another_word`) at its seven all-HELP subtests (`text='HELP'`, `' help '`, `'Help!'`, `'help.'`, `'HELP HELP'`, full-width, `'help_'`), the quarantine witness, and the unit's witness `test_the_HELP_KEYWORD_keeps_its_REPLY_and_a_TEXT_that_is_ONLY_HELP_is_HELD_LANED_SEALED_and_PAGED` (`AssertionError: 'none' != 'engaged'`); s2 went red in `test_HELP_files_a_marked_card_visible_to_human_intake` (two failures) and `test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it`. Restored by `git checkout`: `git hash-object` `b3b43e115a63ff8ead668ed698cc150d991f0f01` (MH's blob, as door 7416 read it), tracked porcelain 0; s3 green. No red on the unmodified merged tree, so nothing needed classing or a re-run.

## 4. The record

`scripts/records8275.py` (own) over the manifest, SH and W (`records.txt`): for each of the 11 `lane` rows and the final maker, `header+blank+source True`; each `lane` sha256 equals its row (`sha row True`, 11 of 11); each `last` equals the save's and the source's last line (`eq True`, 12 of 12; the three maker rows carry no `last`); the glob `exchange/session-2026-10-11-claude/*-BARE-HELP-DANGER-*` finds 20 files in REC and the rows plus `not_carried` name 20: `glob - rows []`, `rows - glob []`.

**Maker 7421's item 7a.** My own count of leading-tilde paths (`~/` not after a word character or a slash) in the carried saves: 6772 4, 6773 6, 7350 6, 7354 9, 7362 2, 7375 2, 7395 5, 7401 6, 7402 3; 6760 0 (it holds one absolute home path instead, which the engine writes `<HOME>`: README-records-1-doors gives the hand's sha `e70affc6b46fd8dd` beside the carried `9e72c64a812c5694`), 7090 0, 7421 0. So nine carried rows hold the class for which three rows (7408, 7416, and 7412 in part) are placed `not_carried`; maker 7421's count is right.
- **Main's engine accepts each row as it stands:** my dry on 2b3a7d4f9 exits 0 with all 11 in the records lane (3 parts: 6, 4, 1, as the README tables list them). Main's engine sets no rule on tilde paths; its one substitution is the home directory (ruling 287), as the texts say.
- **No landed sentence becomes false by it.** The texts say each carried file is the hand's bytes but for the redaction its header line discloses, and that 1 carried record had the home directory written `<HOME>`: both true (6760). No text says a carried report holds no tilde path or no private path. Main already carries the class: `git grep -l '~/Work/' 2b3a7d4f9 -- evidence` (walls excluded) lists 210 files. Neither a home path nor the private folder name `<P>` is in any carried save (my counts: absolute home 0 in the 11 but 6760's one, which is substituted; the folder's two name parts 0 each). The two `why` sentences that call the class "a private path" are the hand's stated reason for its own choice, true as such; the inconsistency is a wording and records matter: **LEDGER L1** below.
- **The refusals of doors 7362 and 7401.** Neither hidden nor misstated: `land-msg.txt:44-52` counts "2 ending REFUSED" among the 9 carried and quotes each door's B1 heading whole at `:49` and `:51`; the banner names both with REFUSED and their B1 headings; `log-entry.txt` names both as carried refusals quoted in the landing message; `README-records-2-doors.md` gives REFUSED in each one's verdict cell; each carried save ends `REFUSED` (`records.txt`). Why they refused (7362: two sentences said the whole class keeps the HELP reply; 7401: a frozen test header made false by a moved row) is given by those quoted headings, both stated there as words only. Door 6755 (not carried) is said to end REFUSED and its last line is `REFUSED`; 6766, 7412, 7416 (not carried) end `SAFE`, and the texts give a held report's ending only where it is REFUSED, as they say.
- **Check 7412's save does not land.** Main's guard (`packages/spine/pii.py` `non_fictional_pii`, from K) returns `['phone']` for it and `[]` for every other BARE-HELP save but 7350's `['email']`, whose one hit (line 804) is the vendor's no-reply trailer address, the address main's engine sets aside (`tools/landing/CATALOGUE_MAP.md:181`, `carry.py:396-399`), and the dry admitted it. 7412 is a `not_carried` row, absent from every README table and from the records parts; the texts name it only as not carried, with the guard's refusal in its reason.

## 5. The texts

I read every hand sentence in E/out (byte-equal to my own `out`) and the manifest once.
- **Carried on equal bytes:** the substance (`what_it_is`, `what_it_does_not_do`, `checker_moves`, `merge_note`, `revert`) and the title are byte-equal at 1da6e962b and TIP (the manifest diff touches only the branch, the final maker and `not_carried`), and the product they describe is blob-equal (item 1); door 7416 read them true at 1da6e962b and door 7402's bypass reading stands on the same product blobs. Spot checks of my own at MH's bytes: `RESERVED_WORD_VERSION = "v1.15"` and the third disjunct `all(w in _BARE_HELP for w in words)` in `tripwire.py`; the HELP branch of `sms_inbound` returns `SMS_HELP_REPLY` with `emergency_redirect=engages(body.body, SMS_CHANNEL)` (`app.py`, the `keyword == "HELP"` branch); no route, migration or settings row in the diff (`--name-status`: 7 M, 1 A, the manifest).
- **New bytes, checked afresh:** "8 commits over 645ff2348, none a merge" (`git log`: 8, each with one parent); "8 carry a Co-Authored-By trailer naming Claude Opus 5.5" (`git interpret-trailers --parse` per commit: 8 commits with 1 each); "8 files (1 added and 7 modified), +453 −14" and each file's figures (`--numstat` equal); "lands as entry 58" (item 1); the door counts (13 named door reports = 8 lane + 4 `not_carried` + the signing door; 9 carried = 8 + signing; 1 PENDING, 2 REFUSED, 6 SAFE with signing) and the records counts (19 others = 20 saves less the final maker; 11 carried, 8 door and 3 maker; parts 6/4/1) all by the manifest and REC. The `not_carried` reasons for 7408, 7412 and 7416: each report does write leading-tilde paths (my counts 3 each by maker 7421's reading; I counted 7412's guard result above).
- No false sentence about what the system does, what data it handles or a safety property.

## 6. Ruling 241

`W/6319/tools/r241_screen.py <C> 2b3a7d4f9 --textfile <file>` with the two pin flags, over the 12 files of E/out, `E/out/dry/land-msg.txt` and `E/bare-help-danger.toml` (`screen-texts.txt`): 14 runs, each `rc=0`, each holding the line `pin: manifest sha256 6f530ed8832e90cc987a2f78a21d7a96047d09c318f47f9ff10adfdea97da652 founder files 35` (`grep -c` 14). Failing rows: 0 NEW in all; PRIOR only (banner.txt 1, banner-wrapped 0, DRY-STAMP 0, land-msg 3 and its dry copy 3, log-entry 2, each README 1, the manifest 2: lines 8 and 44, matching root's two PRIOR rows).
Over the range (`<C> TIP --frm 645ff2348`, same pins, `screen-range.raw`): `rc=0`, the pin line present, `FAILING HITS: 3 | by class: {'PRIOR': 3}` (manifest lines 8, 44, 46), `messages 8`.
Two counts from `git -c core.quotePath=false diff -U0 645ff2348 TIP` by hunk position (own program): `added lines 453 | beginning with a plus sign 0 | quoted paths 0`, equal to root's.

## 7. A real person's matters

- `person_terms.py <C> 645ff2348 TIP`: `person terms: NEW 0, INHERITED 0, over 55 new object(s) of 645ff2348..73b591f38`, rc=0.
- `--file` over the 12 files of E/out, its dry copy and the manifest: `person terms: NEW 0 in 14 file(s)`, rc=0; over all 20 BARE-HELP saves in REC (the 12 that would land among them): `person terms: NEW 0 in 20 file(s)`, rc=0.
- Over this FINAL.md, run on its final bytes: `person terms: NEW 0 in 1 file(s)`, rc=0 (re-run after this line was written; the same line). The same file through `r241_screen.py --textfile` with the two pins: see the last item of Slips.

## 8. KEEP-BRANCH, the gate, the date

- Every commit the texts name, by `git merge-base --is-ancestor` against main and against each `claude/*bare-help*` head on origin (ls-remote today): `73b591f38` on `bare-help-danger-record-7421`; `645ff2348` and `2b3a7d4f9` ancestors of main; `265ec54a4` on `c-bare-help-danger-6748`; `c299282a8`, `85a920e68`, `1da6e962b`, `694ccb0e8` on `bare-help-danger-record-7421` (and others). None only local.
- `git diff --name-only MB TIP -- .github evals/run_evals.py evals/statespec_shards.py tools/landing/delegate.py`: 0 lines. `--name-status`: the only added path is the manifest; no test module added, so the shard deal does not move.
- Dried 2026-11-13 IST (root's DRY-STAMP `date` `2026-11-13`; mine the same, equal bytes). Root's run and gate must fall on that local date.

## BLOCKING

**None.**

## LEDGER

- **L1.** `tools/landing/manifests/bare-help-danger.toml:113-115` (the `not_carried` rows for 7408, 7412, 7416), class: one class placed two ways. Their reasons call a leading-tilde path "a private path" and hold three reports back for it, while nine `lane` rows (6772, 6773, 7350, 7354, 7362, 7375, 7395, 7401, 7402) carry the same class; main's engine accepts both placements and main already holds 210 evidence files with the class; no landed sentence is false by it.

## Advisory

- **A1. The two placements in L1 are root's to settle, not this door's.**
  - Carrying the three would need their bytes screened afresh (7412's would still fail the person-data guard); moving the nine would change the records lane and the package. Either is a manifest change and a new dry.
- **A2. The tests that remain CI's.**
  - The web suite and the tree-walking modules were not run here, as the brief assigns them to CI on the landing's pull request.

## Could not verify

- What CI's Linux runners report for this merged tree: not established; my rows ran on this Mac under 3.12.14 and 3.14.3.
- The real engine's `run` and `gate` against GitHub: not run, by the brief; my dry used a stand-in copy of REC as the hand (byte-equal by `diff -rq`).

## Slips

1. A first `check` call named a placeholder manifest path with its error output discarded; under `-I` the module was not found and nothing ran. Redone with the manifest copy named as the engine requires (its first refusal: the copy must carry the committed manifest's name), then rc=0.
2. A foreground `sleep 45` chained to two reads was blocked by the harness; I waited by until-loops on my own progress file instead.
3. My driver's progress line read `Ran N tests` and so printed no `Ran` for the one-test rows r3 and r6; their `Ran 1 test` lines were read from the logs (table above).
4. My first register program dropped the unit's empty added lines (`unit lines contained in suffix False`); corrected and re-run (`True`, item 1).
5. The probe of the sabotage imported the module in SB without `PYTHONDONTWRITEBYTECODE`, so it may have written a `__pycache__` in SB, my own worktree; nothing tracked moved (porcelain 0 after the restore).
6. No container named for 8275 existed at clean-up (`docker ps -a --filter name=8275`: 0 lines), so none was removed.

7. The ruling 241 screen over this file (before this item was written; `screen-final.raw`): `rc=0`, the pin line present, `FAILING HITS: 5 | by class: {'PRIOR': 5}`, no NEW row. I wrote nothing in E, H, root's folder or another worker's folder, pushed nothing, and ran no `run`, `gate`, `records` or `scripts/land.sh`.

SAFE
