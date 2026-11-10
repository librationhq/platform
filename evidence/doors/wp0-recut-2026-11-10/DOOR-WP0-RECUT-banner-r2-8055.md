*Saved verbatim from the report of door 8055 on WP0-RECUT; nothing below this line is added or removed.*

#8055 — DOOR (banner, the signing door, second reading): WP0-RECUT's dry package on main d8cb12a7d, tip `claude/wp0-prep-7238` at fa213860c — SAFE: both word grounds of the first reading are cut, and no ground stands

PACKAGE c5068e6569d567d0

Worker 8055 (Opus 5.5, high), stream L, root 6319. The brief's sha256 printed `274fe255998898a6f8ec1b25dfdb2bca198366e4d62e0a2fac07aa8d1aa024a4` before I read it. STARTED records `2026-11-10T06:32:20.297927+00:00`. Every time below is UTC from `date -u`. I built none of this unit. In this session I was worker 8045, whose report (W/8045/FINAL.md) was a working read on main `d8cb12a7d` at head `7cc10d9cc`. It refused on two word grounds and signs nothing. This report stands alone. Each finding is marked "re-run" (measured again under this brief) or "carried, inputs unmoved" (with the command that shows its inputs unmoved).

Notation: W the reviews folder; E root's ceremony folder (read only); `<S>` my scratch folder `8055/` under the session scratchpad; `<S>/clone` my fresh clone of origin (borrowing objects from my first reading's clone), on `main`; `<S>/merged` a throwaway clone holding the engine's merged tree; `<S>/hand` a stand-in hand holding byte copies of the nine REC saves. Scripts are in W/8055/scripts, evidence in W/8055/evidence. The scripts I copied from my first reading are listed with their sources' sha256 in `evidence/script-sources.txt`. TIP = `fa213860c263cb84516985fb9d1a49f6126a82a6`, PREV = `7cc10d9cc` (the head I read first), B = `5d5786a19` (merge base), X = `e296ff0e3` (the doored head), M = main `d8cb12a7d`.

## Main and the tip

- `git ls-remote https://github.com/librationhq/platform.git` at 06:32Z (re-run): `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657 refs/heads/main`, `fa213860c263cb84516985fb9d1a49f6126a82a6 refs/heads/claude/wp0-prep-7238`, `e296ff0e33715107f2d6d398264c7c0042d74776 refs/heads/claude/wp0-recut-7122`, `dc0c02f5b4a66b76d0f90825549e66b797e43444 refs/heads/claude/wp0-r241-6945`. A second read at 07:08:57Z, after my last run: main `d8cb12a7d76a47a5f94ee14ed3082e9d806d3657`, `claude/wp0-prep-7238` `fa213860c263cb84516985fb9d1a49f6126a82a6`. Neither moved..
- `git merge-base origin/main TIP` prints `5d5786a19a56aee17a53020eef65f7562d97033e`. TIP's one commit over PREV has PREV as its parent (`git log -1 --format='%H %P'`).

## Mandate, item by item

### 8 (first). The cures of the first reading's B1 and B2

`git diff --stat PREV TIP` (re-run): `exchange/CAPABILITY_LEDGER.md | 4 ++--`, `tools/landing/manifests/wp0-recut.toml | 3 ++-`, `2 files changed, 4 insertions(+), 3 deletions(-)`. The commit touches the ledger and the manifest alone. `git diff --quiet PREV TIP -- packages/ tools/stranger_sources.json exchange/CHECKER_CHANGES.md exchange/CAPABILITY_LEDGER_IDS.txt` exits 0.

- **Ledger, deletions only.** `scripts/ledcmp.py <clone> PREV TIP`: `lines 341 341`; two lines differ, each in the `capability` cell alone: `line 229 id 'J-1.distress'`, `line 334 id 'G-A14-d'`. `scripts/suffix2.py` (word-level opcodes of each cell, PREV → TIP; `evidence/cured-cells.txt`):
  - J-1.distress: `other cells equal old: True`; `word ops: [('delete', 'GS1-EM2 (pull request 368) changes the passage dated 2026-11-03:', ''), ('delete', 'and a page', '')]`.
  - G-A14-d: `other cells equal old: True`; `word ops: [('delete', "tripwire lexicon holds two stem lists (`packages/spine/intake/tripwire.py:103`, :198), which `test_intake.py`'s `test_the_RATIFIED_v0_stems_are_SEATED_byte_for_byte` drives, so the", '')]`. That is the span the first reading named, with one "the" kept, so the cut ends where the first reading's cut ends.
  - AC-7: `word ops: []`.
- **Manifest, the two engine fields alone.** `scripts/cutproof.py <clone> PREV TIP` (8032's cut-only proof, copied unchanged in my first reading): `paths differing: 1 ['tools/landing/manifests/wp0-recut.toml']`, `RECORDS ROWS replace … final_maker = { path = "exchange/session-2026-10-11-claude/M-WP0-RECUT-prep-r3-8050-report.md", sha256 = "at-dry" }`, `RECORDS ROWS insert … M-WP0-RECUT-prep-8032-report.md, sha256 = <64 hex>`, `TOTAL WORDS NEW 0`, rc 0.
- **The lines as they read at TIP** (each after its cell's earlier words):
  - G-A14-d: "Corrected on 2026-11-10 (the hand's, ruling 199): since GS1-EM2 (pull request 368) the sentence above on what fires reads as of its own date. The state does not move". That is the first reading's cut, word for word.
  - J-1.distress: "Corrected on 2026-11-10 (the hand's, ruling 199): a text made only of reserved words now opens with the hold (`packages/spine/intake/intake.py:147`), and its reply reads `engages` (`packages/spine/api/app.py:1061`), as `test_overlay_release.py`'s `test_a_TEXT_of_RESERVED_WORDS_ALONE_reaches_the_SAME_LAWFUL_END_and_a_STRANGER_VERIFIES_IT` (W-RW-END, :863) drives. The tripwire still does not hit it. The state does not move". That is the first reading's B2 cut, plus the cut of the clause the first reading's A3 said reads two ways.

**Re-derived on M, each clause my verdict rests on** (re-run; I read maker 8050's table, W/8050/FINAL.md:45-61, as claims):

| row | clause | command → result | verdict |
|---|---|---|---|
| G-A14-d | since #368 the sentence above on what fires reads as of its own date | `scripts/verd.py` (verdicts only, the quoted sentence read from TIP's ledger, never printed): `quoted sentences in G-A14-d's cell: 1`; `2f2f1ef9f quoted sentence tripwire_hit [False]`, `477305100 … [True]`, `d8cb12a7d … [True]` | true. The count clause of the first reading's B1 is gone. |
| J-1.distress | opens with the hold (`intake.py:147`) | `git show d8cb12a7d:packages/spine/intake/intake.py \| sed -n 147p` → `    overlay = "engaged" if held else "none"`; `held = hit or rw` from `_verdicts`, whose second verdict is `reserved_word_hit` on `RESERVED_WORD_CHANNEL = "member_sms"` (`intake.py:38`), the value of `app.py`'s `SMS_CHANNEL` (`:282`). 8050's measure (both damper card openings go through `intake_report`; the SMS handler's early returns answer keywords only, none a reserved-only text) I read and did not re-run. | true |
| J-1.distress | its reply reads `engages` (`app.py:1061`) | `sed -n 1061p` at M → `    redirect = engages(body.body, SMS_CHANNEL)` | true |
| J-1.distress | as W-RW-END (:863) drives | `sed -n 863p` of `packages/spine/tests/test_overlay_release.py` at M opens `    def test_a_TEXT_of_RESERVED_WORDS_ALONE_reaches_the_SAME`; its legs 2 and 3 assert the reply's redirect and `engaged` (read in my first reading; the file is unmoved, since M is unmoved) | true |
| J-1.distress | the tripwire still does not hit it | `scripts/verd.py`: `d8cb12a7d texts of reserved words only, tested 10880 tripwire hits 0` (and the same at `477305100`). 8050's `rwproof_8050.py` claims a structural bound (`feasible on a reserved-only text: 0`, control `feasible 8 of 8`). I read its table and did not re-run it. | true, as far as my sample and its stated bound reach |
| J-1.distress | the page | cut | the first reading's B2 no longer holds |
| AC-7 | the 2026-10-25 passage's route moved to `app.py:569` when #368 changed that file | carried, inputs unmoved: the line's bytes are PREV's (`word ops: []`), and M is the same commit. In my first reading: `app.py:566` held `@app.get("/r/{receipt}", …)` at B and `2f2f1ef9f`; at `477305100` and M that route is at :569; `git diff --stat 2f2f1ef9f 477305100 -- packages/spine/api/app.py` `22 insertions(+), 13 deletions(-)` | true |

`test_capability_ledger` on the new merged tree (re-run, since the ledger's bytes moved): item 5.

### 1. What moved

`git diff --stat d8cb12a7d d8cb12a7d` prints nothing (`| wc -l` → `0`), and `git log -1 origin/main` is `d8cb12a7d…`. No landing touched any path: none of this unit's paths, none of the engine (`tools/landing`, `evals/check_landing.py`), and no input of any row I ran or carry.

### 2. The texts

- **My own check and dry on M** (re-run, 06:33-06:35Z): my clone on `main` at `d8cb12a7d` (porcelain 0); the manifest copy `E/wp0-recut.toml`, which `cmp` finds equal to TIP's manifest (sha256 `012d8452a0764a36…`); my hand `<S>/hand`. Check: `CHECK: every pre-merge refusal passed for WP0-RECUT on main at d8cb12a7d; register entry 47 is next; nothing written`, rc 0. Dry: rc 0, the PACKAGE line above. `diff -r <S>/out E/out` prints nothing (`IDENTICAL`), `DRY-STAMP.json` included. My clone's porcelain after: `0`.
- **Against the package I read first.** `E/prev-47c139c35ea2c783/out` is byte-equal to my first reading's own dry (`diff -r` empty), and its manifest equals PREV's (`cmp`). `scripts/textdiff.py` (word-level opcodes, every text; `evidence/textdiff.txt`). Every differing word is generated:
  - the tip's sha (`7cc10d9cc…` → `fa213860c…`), and `22` → `23` commits and trailers;
  - `+415` → `+416`, and the manifest's `+266` → `+267`;
  - the final maker's name (`…prep-8032-report.md` → `…prep-r3-8050-report.md`);
  - the records lane's `7` → `8` reports, `2` → `3` maker reports, part 2 `1 file` → `2 files`, with 8032's report named there;
  - the `<HOME>` count: `1` record with `1 substitution` → `2` records with `3 substitutions`;
  - the manifest digest in two READMEs (`0d820a0d…` → `7cc08e58…`);
  - the makers README's one row (8050's: `maker 8050`, `3`, `19,681` bytes, its digests), and the records-2 makers README gaining 8032's row with `2 reports`.
  - `README-records-1-doors.md` and `README-records-1-makers.md`: `0 word-level change(s)`.
  No hand-typed word differs. The manifest's hand fields are byte-equal to PREV's (the cut-only proof above, `WORDS NEW 0`, the only changes in `[records]`), and the register is byte-equal (`git diff --quiet` above).
- **The generated figures that changed, re-measured:**
  - `git rev-list --count B..TIP` `23`, `--merges` `0`; 23 of 23 messages carry `Co-Authored-By: Claude Opus 5.5`.
  - `git diff --numstat --no-renames B TIP` gives `267 0 tools/landing/manifests/wp0-recut.toml` and the other five rows unchanged.
  - The `<HOME>` substitutions: `scripts/guard2.py`, the engine's own `carry.report` per save, reads `subs 1` for `M-WP0-RECUT-7122-report.md`, `subs 2` for `M-WP0-RECUT-prep-r3-8050-report.md`, and `0` for the other seven. So 2 records and 3 in all.
  - The records lane holds 8 reports: the five doors, 7122, 7238 and 8032.
- **Hand sentences that speak of main, a base or a number.** Main is the same commit and every hand byte is unchanged, so each reads as it read in my first reading. Carried, inputs unmoved, by the two commands above. The ones my first reading re-derived: the pin is empty and the test refuses the state on every row; an existing row changes only its `capability` cell (re-run: `scripts/rows.py B TIP` lists the same 15 rows, each `cells [2]`, a prefix extension); the 15 rows equal the register's list; eleven `LIES` entries and no test definition; G-A14-b2 RED and its id last in the ids file; no product code, route, migration, setting or sealed path; the law list (`298`, `308` outside it, `241` inside, ruling 76 only in AC-1's own words among the rows the unit changes); the engine's id rule and the glob's top-level read; the basis statement against `exchange/RULINGS_2026-10-14.md:21`, read and not quoted. Each is true.
- **The manifest and register on the two cured rows.** "Row `G-A14-d` is corrected by one dated passage" stays true (one dated line, now shorter). "row J-1.distress stays AMBER" is true (state cell `AMBER`). The register's "AC-1's and J-1.distress's newest passages answer what landings since made false" stays true: J-1.distress's newest passage still corrects what #368 changed, though it no longer names that landing.

### 3. The merged tree (re-run)

Built by the engine's own `merge.merge` (M's `tools/landing`, through 8032's `merged_8032.py` copied unchanged; `evidence/merged.txt`):
- `register entry by facts.register_number: 47`;
- `merged contract lines 28 main's 28 | lines differing from main's: [16] | each a moved key's line: True`;
- `merged register: main's file a byte prefix: True | then the unit's addition whole: True | bytes after the addition: 164 | a generated note among them: True`;
- `on the merged tree: 0 check_source returned; bound files 14`.

The contract rows (re-run):

| key | base | main's | unit's | merged |
|---|---|---|---|---|
| `packages/spine/tests/test_capability_ledger.py` | ae3e9fed63a07074 | ae3e9fed63a07074 | 1e1be74f54a73753 | 1e1be74f54a73753 |
| `packages/spine/tests/test_journey_1_member_reports.py` | 242f9825a3b384fc | e798f7120fa1ebb2 | 242f9825a3b384fc | e798f7120fa1ebb2 |

The unit's paths, by `git hash-object` in the new merged tree against the first reading's merged tree:
- the ids file `7349cf54284c`, the register `8218d112e59c`, the test `ac5042a56d54` and the contract `ca6dec007e5b` are each equal to the first reading's;
- the ledger `f28ef2f4a334` and the manifest `14f14fe2d5ee` differ, and each equals TIP's blob.

No landing touched any of these paths, so the two merge rows' results stand as they were. The ledger and manifest moved only by the unit's own commit.

### 4. Ruling 241 (re-run)

The installed screen: `shasum -a 256 W/6319/tools/r241_screen.py` prints `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf`, the digest the brief names (signed by door 8042, whose W/8042/FINAL.md ends `SAFE`). The pin file's sha256 prints `20307180d4ef83c83190db33f9e48b38eff706639d9f41dca64dd17432911b4b`. `scripts/screen_8055.sh` ran `python3 -I W/6319/tools/r241_screen.py <S>/clone d8cb12a7d… --textfile <file> --pin-manifest W/6319/pins/wp0-d8cb12a7d-c5068e6569d567d0.pin-20307180d4ef83c8.json --pin-sha256 20307180…` over each text, and the range once. Every run exited 0, and every output holds the pin line (`pinline=1`, counted by `grep -c` of the exact line the brief gives). Summary lines (`evidence/screens/summary.txt`):

| text | result |
|---|---|
| `out/banner-wrapped.txt` | `FAILING HITS: 3 \| by class: {'PRIOR': 3} \| T1 0 T2 3` |
| `out/banner.txt` | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5` |
| `out/land-msg.txt` | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11` |
| `out/dry/land-msg.txt` | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11` |
| `out/log-entry.txt` | `FAILING HITS: 3 \| by class: {'PRIOR': 3} \| T1 0 T2 3` |
| `out/README-doors.md` | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5` |
| `out/README-makers.md` | `FAILING HITS: 2 \| by class: {'PRIOR': 2} \| T1 0 T2 2` |
| `out/README-records-1-doors.md` | `FAILING HITS: 2 \| by class: {'PRIOR': 2} \| T1 0 T2 2` |
| `out/README-records-1-makers.md` | `FAILING HITS: 2 \| by class: {'PRIOR': 2} \| T1 0 T2 2` |
| `out/README-records-2-makers.md` | `FAILING HITS: 2 \| by class: {'PRIOR': 2} \| T1 0 T2 2` |
| `wp0-recut.toml` | `FAILING HITS: 8 \| by class: {'PRIOR': 8} \| T1 0 T2 8` |
| range `<S>/clone TIP --frm 5d5786a19…` | `FAILING HITS: 46 \| by class: {'BRANCH-MESSAGE': 6, 'PRIOR': 40} \| T1 6 T2 40 \| messages 23` |

No NEW row anywhere (`grep -c 'NEW '` over the range output: `0`). The six BRANCH-MESSAGE rows are in the branch's commit messages, which the landing does not carry: the land message says the gate's commit is one commit on main, and its message is the engine's text, screened above.

**The two counts** (re-run, `scripts/plus.py`, a hunk parser over `git -c core.quotePath=false diff -U0 B TIP`): `files 6 added lines 416; whose text begins with a plus sign 0; paths git would quote (core.quotePath default) 0`. That equals root's 0 of 416 and 0 quoted. Over PREV → TIP: `added lines 4; … 0; … 0`.

### 5. Runs

On macOS, worker 8055, `PYTHONDONTWRITEBYTECODE=1`, in `<S>/merged`. Before each run `GATE-ACTIVE` was absent and the oracle count printed `0`. Load (`uptime`, one-minute): 261.93 at 06:34Z, 254.36 at 06:38Z, 244.66 at 06:39Z, 255.70 at 06:46Z, 273.28 at 07:08Z.

| module | why | interpreter | `Ran` | result | start |
|---|---|---|---|---|---|
| `test_capability_ledger` | re-run: the ledger moved | 3.14 | `Ran 3 tests in 8.493s` | `OK` | 06:38:10Z |
| `test_capability_ledger` | re-run | 3.12.14 (W/6406's venv) | `Ran 3 tests in 5.435s` | `OK` | 06:38:33Z |
| control: G-A14-b2's state set to `DEFERRED→phase-2`, restored from a copy and blob-equal to TIP's after | | 3.14 | `Ran 3 tests in 7.639s` | `FAILED (failures=1)` | 06:39Z |
| `test_landing_engine`, whole (`LandingEngine` holds every test; it loads `tools/landing/manifests/`, and the manifest moved) | re-run | 3.12.14 | `Ran 127 tests in 1735.933s` | `OK` (driver: `07:08:42Z end rc=0`) | 06:39:34Z |
| `test_stranger` | carried, inputs unmoved. The suite's inputs are the contract and the 14 files it binds. The merged contract blob is `ca6dec007e5b` in both merged trees, and PREV → TIP moves nothing under `packages/` and not the contract (the quiet diff in item 8 exits 0) | 3.12.14 / 3.14 | run on main d8cb12a7d at 04:25:26Z: `Ran 34 tests in 53.184s` / at 04:26:20Z: `Ran 34 tests in 36.878s` | `OK` / `OK` | carried |

The engine's own dry (above) ran the ledger test in its copy of the merged tree (`tools/landing/merged.py:88-89`, `:153-165` at M) and packaged. That bears on the second half of the first reading's item 1: the ledger form landed as #369 and is the dry's own path. No other module was run, by the brief's rule: no other input moved.

### 6. The bridge paragraph, the saves, KEEP-BRANCH

- **Bridge** (re-run): `shasum -a 256 W/6319/tools/bridge_a44.py` prints `27b94fe59ce5eeda60b54622f03ec8246908efbcfba6e46b9fc92449d6b3468c`, as before. Its disclosure paragraph (:163-170) is unchanged. Its sources are unmoved on M: `evals/run_evals.py:267` `timeout=1800`; `ai-code-gates.yml`'s six shards and `python-version: "3.12"`; `git diff --quiet 029dfb7f1 origin/main -- evals/run_evals.py evals/statespec_shards.py` exits 0. These are carried from the first reading, with M unmoved. For this unit no sentence of it would be false. Its last sentence reads two ways (A4).
- **The saves** (re-run, `scripts/saves.py` against `E/wp0-recut.toml`): `REC top-level files matching glob: 9`, `rows: 9 glob set == row set: True`. Each of the nine is its header line, one empty line, then `W/<n>/FINAL.md` byte for byte (`True` each). Each sha256 equals its row: eight `True`, and 8050's `at-dry`, measured at `3ba5338dbaff82a6`, the FINAL MAKER line of the check and the dry. `carry.guard` at M's engine on each save's carried bytes (`scripts/guard2.py`): `passes`, nine of nine.
- **The two record checks, by program** (`scripts/records_8055.py`, `evidence/records.txt`):
  - every `[[decisions]]` door has a `DOOR-` save the engine reads as that agent: `decisions door 7137: ['DOOR-WP0-RECUT-precheck-7137.md']`, `7176: ['DOOR-WP0-RECUT-precheck-r2-7176.md']`, `7193: ['DOOR-WP0-RECUT-precheck-r3-7193.md']`, `7223: ['DOOR-WP0-RECUT-ordinary-7223.md']`, `7224: ['DOOR-WP0-RECUT-bypass-7224.md']`, `decision doors without a DOOR- save: []`;
  - the opening lines: the manifest's lane and `final_maker` rows state no opening line (`row keys besides path/sha256/last: []`), so `opening-line mismatches: 0`. Every one of the nine saves opens with a save header (`True`).
  No mismatch.
- **Person data, fictional data, the revert line** (re-run where moved): `carry.guard` passes over each save as above. The texts' hand words are byte-equal to the first reading's, where every text and the manifest passed the guard (carried). The unit's only new words are deletions. The revert line keeps the reviewed-reversal form: the manifest's `revert` field and the register's bullet are unchanged bytes, and the land message's "Reversal: Open a reviewed reversal PR for WP0-RECUT, …" paragraph is in no word diff.
- **KEEP-BRANCH** (re-run): every 7-to-40-hex token in `E/out`, the manifest and the unit's added lines over B (32 tokens), resolved after a fresh `git fetch`:
  - `09d7fd5a2`, `1de4e4b80`, `5d5786a19`, `78f86039e`, `7d9185ace`, `86b09e261`, `9a6a6dafa`, `9a85cec81`, `a2eed0dfb`, `ccebbdf52` and `d8cb12a7d` are on main;
  - `fa213860c` is held by `origin/claude/wp0-prep-7238`;
  - `e296ff0e3` is held by `origin/claude/wp0-recut-7122`;
  - `35ffbfaad` is held by `origin/claude/libration-phase-1-784211`, besides the remote branch the register entry names;
  - `claude/wp0-r241-6945` stands on origin at `dc0c02f5b`.
  Every named commit is on main or on origin.

### 7. What the landing(s) made false

None landed (item 1), so no sentence true on `d8cb12a7d` turned false. Where I looked: the `git diff` and `git log` above; every text's word diff against the first package (item 2); every path:line cite the cured lines keep (`intake.py:147`, `app.py:1061`, `test_overlay_release.py:863`, `app.py:569`), each re-read at M.

## BLOCKING

**None.**

## Advisory

- **A1. The first reading's B1 and B2 no longer hold; its A3 is cut too** (re-run, item 8). G-A14-d's count clause and J-1.distress's page are deleted, and so is the J-1.distress clause "GS1-EM2 (pull request 368) changes the passage dated 2026-11-03", which read two ways. The J-1.distress line now names no landing. It still reads true where it stands, after the passage it corrects.
- **A2. The cut maker's brief orders the manifest's sentence on G-A14-d, which the signing brief's list of additions omitted in the first reading** (carried, inputs unmoved: the manifest's hand fields are byte-equal to PREV's). W/8032/BRIEF.md:52 names it. The sentence "Row `G-A14-d` is corrected by one dated passage." is true at TIP. No ground.
- **A3. The banner's "6 carried door reports read it" is the engine's line** (re-run: the banner holds it). Five of those reports read X, not TIP, as their own headings, quoted in the land message, say. The sixth will be this report. Not this unit's to cure.
- **A4. The bridge's last sentence reads two ways** (carried). "A known gap: nothing runs the statespec suite on Python 3.14 before merge (CI runs 3.12)." As far as I know it is true for this unit. DECISIONS 2026-11-10 06:15 IST records it on PENDING.
- **A5. This landing moves the ledger lines that three docstring cites on main point at** (re-run). `packages/spine/tests/test_ac1_entrance_opener.py:12`, `:13` and `:142` cite `exchange/CAPABILITY_LEDGER.md:154`, `:137` and `:153`, which on M hold G-LS-2, AC-1 and G-LS-1 and at TIP hold AC-16, L-S7b and AC-15. This is main's text, outside the unit's paths, and no test reads it in code. The manifest records it as door 7223's A4, "left with the hand".
- **A6. The test's comment that the pin "grows or shrinks only by an edit a door reads" is a process rule no test holds** (carried, inputs unmoved: the test file's blob is `ac5042a56d54`, the one doors 7223 and 7224 signed).
- **A7. The final maker's save is named `…-prep-r3-8050-…`, and the engine files it as round 3** (re-run: `guard2.py` reads `agent 8050 round 3`; `README-makers.md`'s row reads `maker 8050 | 3`). The manifest's header comment (man:11-12) gives `-rN-` for a door's later read and `prep` for the prep. It does not say a prep cannot take `-rN-`, and this is the third prep save after 7238's and 8032's. Not false; the maker raised it (W/8050/FINAL.md:128).
- **A8. Engine wording:** "door 7223's round-1" for a report the engine also files as "its first read". This is consistent with the manifest's `round = 1` rows. No ground.
- **A9. One test file is named by basename alone in the J-1.distress line** (`test_overlay_release.py`). It resolves to one path on M: my first reading counted one match in main's file list, and M is unmoved (carried). The basename cite in G-A14-d's line is gone with B1's cut.

## Could not verify

- CI's oracle: Linux Python 3.12 and the emulated image did not run. My 3.12 runs are macOS's 3.12.14 venv.
- "The tripwire still does not hit it": my check is a sample of 10,880 constructed texts. 8050's structural proof is its claim; I read its table and did not re-run it.
- 8050's measure that every card opening for a reserved-only SMS goes through `intake_report` (the damper's two calls, the handler's early returns): read, not re-run. My own reading covers `intake.py:147` and `_verdicts`.
- Doors 7223 and 7224's code verdicts are carried by blob equality (the test file is X's blob). I did not re-derive their bypass answers.
- `LIES holds 107 entries before and 118 after` (the register, doored text): I counted only the eleven added `D` entries.
- My hex-token scan for KEEP-BRANCH would miss a commit named in any other form.

## Slips, disclosed

1. My clone borrows objects (`--reference`) from my first reading's clone in the same scratchpad, which also holds one dangling control commit from that reading under a fictional author. Nothing was pushed from either.
2. The two script folders: my first reading's scripts lived in the session scratchpad, not in W/8045. I copied them from there into W/8055/scripts and recorded each source's sha256 (`evidence/script-sources.txt`). `suffix2.py`, `textdiff.py`, `records_8055.py`, `screen_8055.sh` and `engine_run_8055.sh` are new.
3. The screens and the engine module ran under `nohup … &`, the brief's form for long runs. The engine driver checks the marker every 60 seconds before it starts and every 15 seconds while it runs, and stops its own run if the marker appears (`evidence/engine-312-events.txt`).

Gate waits: `GATE-ACTIVE` was absent at each of my checks: 06:32Z, 06:34Z, 06:38Z and 06:39Z. The engine driver's start check was at 06:39:34Z, it re-checked every 15 seconds until 07:08:42Z, and it logged no wait and no stop. I also checked at 06:55Z and 07:03Z. Total wait: 0 seconds.

SAFE
