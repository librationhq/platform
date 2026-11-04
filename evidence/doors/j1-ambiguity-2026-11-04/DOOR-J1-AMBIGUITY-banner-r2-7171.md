*Saved verbatim from the report of door 7171 on J1-AMBIGUITY; nothing below this line is added or removed.*

#7171 — DOOR (banner, the signing door): J1-AMBIGUITY's second dry package on main 07d9a787f, tip e28bde6df — SAFE

PACKAGE 8cd502ffed1c9a52

Worker 7171, a door of the banner vantage, in stream L under root 6319. I made no part of the module or of its landing preps and judged no earlier round of it. The final maker's report, which I read whole, is `M-J1-cure-7159-report.md` (23,880 bytes as saved, sha256 16 hex `84546faf87e69c4a`, the DRY-STAMP's `final_maker`). I also read whole makers 7116's and 7129's reports, door 7156's report, the module at the tip, the manifest, land-msg.txt, banner.txt and log-entry.txt, each README's rows and the first 520 characters of its other paragraphs, and the advisories of all 14 door reports. Of my model doors beyond 7156 I read 7162's opening and blocking finding and the blocking headings of 7134, 7123, 7088 and 7083; 7151, 7149 and 7144 hold no `**B` heading by `grep -c`, and I read their last lines only, and none of those doors' briefs. I checked the brief's sha256 with `shasum -a 256` before reading it, and it printed the value I was given. STARTED records 2026-11-04T08:58:46Z, so my mandatory stop is 11:28:46Z. Times are UTC from the system clock.

**Verdict in one line.** The package reproduces byte for byte, the carry is text only by a stripped-tree comparison, the module is green on main merged with the tip, door 7156's two blocking findings are cured at their class, and every generated count, cite, save, pin, guard and screen row I measured holds. Nothing here blocks, and ten advisories follow.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder, `<S>` my scratch folder, W the reviews folder, B the base `7d9185ace`, T the tip `e28bde6df`, R7156 the head door 7156 refused (`e64a43d09`), M the module (M:n is a line of it at T, the same line on the merged tree), man:n a line of the manifest at T. I read `<H>` and `<E>` and wrote in neither. Scripts and captures are beside this report under `scripts/` and `evidence/`.

## 0. The package is root's

| item | command, then result |
|---|---|
| refs on origin | `git ls-remote https://github.com/librationhq/platform.git`, at my start and at finish (section 12): `claude/j1-cure-7159` at `e28bde6dfe4d9b046beaee33d19a9dd3e82ce763`, `main` at `07d9a787f380f4007f0d25b85afd50844d6de334` |
| my clone | `git clone -q --reference <the hand's common store> --branch main --single-branch` from origin: `clone=0`; `rev-parse HEAD` printed `07d9a787f…`; porcelain `0` after the engine runs |
| the base | `git merge-base 07d9a787f e28bde6df` printed `7d9185acef112b0da5b3123350f9de6e9428066c` |
| the manifest copy | `git show` of T's blob, then `cmp` against `<E>/j1-ambiguity.toml`: `cmp manifest=0` |
| my `check`, main's engine | `check=0`: `CHECK: every pre-merge refusal passed for J1-AMBIGUITY on main at 07d9a787f; register entry 44 is next; nothing written`, the line in `<E>/check-console.txt` |
| my `dry`, main's engine | `dry=0`, the PACKAGE above; 91 banner lines plus 1 blank at fix_plan.md line 19; the entry after the log's line 1771; the code PR 106,949 bytes; `The records lane: 17 reports in 2 part(s).` |
| against root's | `cmp -s` of each file under `<E>/out` against mine: twelve `cmp=0` lines (the ten texts, DRY-STAMP.json and `dry/land-msg.txt`) |

**The base I read the hand's sentences against is main 07d9a787f.** Root named one exception to holding it, a distress protection going first. Main did not move in my window (section 12).

## 1. The carry (mandate 1)

- `git diff --name-only 0a14093eb e64a43d09` prints the manifest alone. `git diff --name-only e64a43d09 e28bde6df` prints the module and the manifest. The four cure commits touch, in order: the module; the manifest; the manifest; the module.
- **Stripped trees** (`scripts/ast_7171.py`, my own, `evidence/ast.txt`): `0a14093eb docstrings stripped 8 dump chars 57231 sha16 2eeb950b86536fb6`; `e64a43d09`, the same; `e28bde6df`, the same; `all equal True`. So no executable line moved since the head doors 6988, 6990 and 6991 signed. Their verdicts are SAFE lines in their saves over B; section 2 is why they do not settle this main.
- I read the whole `git diff -U0 e64a43d09 e28bde6df` of M: every hunk is a comment or a docstring.
- **Who reads a docstring.** The stripped trees differ from the run's only in docstring constants. `git grep` for `__doc__` and `get_docstring` over `evals`, `tools` and the test package finds, outside each tool's own help text, `tools/archmap.py:114` and the docstring exclusions of `test_criteria_expand` and `test_tenancy_guard`. The map's check on the merged tree passes; I ran neither of the other two (could not verify).

**Door 7156's findings, each at its class.**

- **B1, a sentence true at the base that a moved main falsified: cured.** The `refusal` sentence is gone. M:55-56 says which declination this module walks and that it does not walk the other cause, and says nothing of whether main can produce one. That holds in any landing order. `contracts.py` at main (its `Abstained` docstring) says the provider now converts the native reason, and `MODEL_DECLINABLE_CAUSES` (:175) is still `low_confidence` alone, so `runs.parse_response` (:443) rejects a self-reported refusal; nothing M now says contradicts either.
- **The rest of that class.** I read every docstring and comment at T myself, and did not rely on 7159's word list. Each sentence naming another file is now past-dated (M:4-8), or names what this file does, or says what the product writes where a pin reads it. Two sentences have no pin: M:445-446 on migration 0131 and M:447 on the chain. I read both at main: `0131_a_staged_event_is_kept.sql`'s head and `0002_sealed_store.sql:136,146` still say so. See A2.
- **B2, line cites: cured.** `grep -nE '\.py:[0-9]|\b[0-9a-f]{9,40}\b'` over M at T prints nothing. For each old cite I ran `scripts/defs_7171.py` at B to name the function or class enclosing its lines (`evidence/defs.txt`): 12 of 13 ranges sit inside the symbol 7159 now names, or inside the function that calls it. The thirteenth, `envelope.py:18-46`, runs from `ensure_envelope` into `content_commitment`, and M:583 names the first while M:586 names the second, so the sentence stands. The three old key numbers and `runs.py:461` are the remaining four of door 7156's 17 cites, read by eye below.
- **Each symbol at main, read by eye:** `verify_export` (the canonical loop that refuses a mismatch), `ratify` (the `supersedes_seq` key only on a later act, :334), `record_step`, `_withhold_and_keep_prose` (called from it, :611), `_prose_commitment` (:663), `parse_response`'s bound (`[:200]`, :461, and the stub's sentence is 57 characters by doors 6956's and 6991's measure), `CallResult` as `_run_step` reads it (pipeline :338-346), `_gated` (:1227), `_seal_pipeline` (:2108) with its three true-only keys (:2145, :2160, :2167), `Abstained.failure_kind` (contracts :151), `ensure_envelope`, `content_commitment`. M:10-11's `ABSTENTION IS A MEMBER` stands at contracts :19. `STEPS_WITHOUT_AN_INPUT` holds `u5` (pipeline :199). The quotation at M:15 stands at `PROMPTS_RATIFICATION.md:603,612`.
- **The past-dated sentence, at B:** B's journey-1 module lists the abstaining U3 step (its :147) under not-walked and B's ledger row :228 says it is not walked. M:7-8 says this file reads neither: `grep` finds both names in M's docstring alone. M's `_beat` (M:187-193) is the form main's journey-1 `_beat` still has (its :516-522).
- **A1 (P-PRIV), A4 (rows and header), A5 (M:6-7, M:10-11): cured.** Section 4 reads the A1 and A4 rows. For A5 the two sentences now say what those files held when M was written, and which cause this stub gives.
- **Neighbours.** None of the cure's sentences made another false that I can find. The nearest is row 6826 A1: A3.
- **7159's For root items.** Item 4's limit stands: a landing that changes the product under a pin turns it red, and one that loosens 0131 or the chain leaves two sentences stale. Item 5 stands: A1.

## 2. The module on the merged tree (mandate 2)

- **The tree** (`scripts/merged.sh`, `evidence/merged.txt`): a worktree of my clone at main; `merge exit=1 conflicted [ARCHITECTURE_MAP.md ] hunks 1`; the hunk taken from main's side and regenerated by the tree's own tool, as the row says; `merged commit 82c8edb16bd4570d577c1ce88d0222e0b6e92cf1 … parents 07d9a787f… e28bde6df…`, never pushed; `merged archmap --check exit=0`; `paths differing from main: [ARCHITECTURE_MAP.md packages/spine/tests/test_journey_1_failure_ambiguity.py tools/landing/manifests/j1-ambiguity.toml ]`; numstat `2 1`, `614 0`, `467 0`. The two branch-side blobs equal T's (`e2021fa9ef54`, `927413ef8295`, by `rev-parse` on each side).
- **The run,** macOS, `SPINE_TEST_WORKER=7171`, Python 3.14.3, oracle `0`, marker absent, no wait (`evidence/tests-test_journey_1_failure_ambiguity.txt`): `Ran 1 test in 123.832s`, `OK`, `09:07:19Z test_journey_1_failure_ambiguity exit=0`, no skip. **M is green over this main.**
- **The lenders** (`scripts/lenders.py`, door 7156's copy, by AST source at B and at main; `evidence/lenders.txt`): `HALL`, `ANNEX`, `DESK`, `NOW`, `SEAT`, `RELEASE`, `EP`, `FakeWire`, `_confident`, `_scripted_prompt`, `LivingLoop._sign_in`, `_authority` and `_skeptic` each `equal True`. `db_util.py`, `worker.py`, `understand/health_store.py`, `understand/runs.py`, `store/envelope.py`, `triage/ratify.py`, `verifier/verify_libration_export.py` and the ledger are each `unchanged True`.
- **What moved under M.** `git diff --stat 7d9185ace 07d9a787f` over the non-test product and the verifier folder lists 10 files, 826 insertions: `console_api`, `holds`, `escalation`, `store/fold`, `triage/handoff`, `triage/release`, `contracts`, `pipeline`, `provider`, and `EXPORT_FORMAT.md`. I read the changed lines of `contracts` and `fold`, and the first 70 changed code lines of `pipeline` (a round collector); none changes what M reads. M's pins read every key of the payloads they name, so a meaning changed under them would turn it red, and it is green. That rests on the pins, not on my reading of all those lines.
- **No other test.** `git diff --stat 7d9185ace e28bde6df` lists three files, 1083 insertions, 1 deletion: M (added), the manifest (added), the map (+2 −1). No product path and no existing test. M binds `test_living_loop` as a module alias and three class attributes, no TestCase class, and the run counts `Ran 1 test`.

## 3. Each generated text against the record and the tree (mandate 3)

- **What changes** (land-msg.txt:15, banner, log entry). `git diff --numstat --no-renames` over B: `2 1`, `614 0`, `467 0`, so +1,083 −1 across 3 files, labelled lines by its command. `git rev-list --count` `13`, `--merges` `0`. Per commit over the 13: `coauth=1 lb=0 session=1 parents=1` thirteen times.
- **The merge** (land-msg.txt:17-22). The two branch-side paths stand at T's blob on the merged tree; the map is the one resolved file, and its diff against main is the two counts and the module's row. The hand's paragraph: `merge note sha16 477a0d64518ea4e4 chars 614 land True dry True banner True joined True` (`evidence/handfed.txt`). Its clauses: `merge.py:101-103` (row lost, by reading only), `merge.py:261` (clean map or other conflict), `statespec_shards.py:262,268-278` (a sorted glob, a fixed deal).
- **The numbers** (land-msg.txt:24). `git ls-files db/migrations | tail -1` is `0133_native_refusal_reaches_triage.sql`, by `029dfb7f1` (#347). `test_migrations.py:1969` holds 112 and `:1975` holds 64. `tools/stranger_sources.json` holds 14 `files` and a `grep -c -F -f` of them over T's paths printed `0`. One `def test_` in M.
- **The law list** (land-msg.txt:26-36). Door 7083's B1 measure (`scripts/b1_7171.py`, `evidence/b1.txt`, and the same with the manifest in `evidence/b1-with-manifest.txt`): `B1 out: own-words rulings-file cites 31, outside the law list 0`; `law-list rulings [13, 99, 123, 241, 278, 279, 287, 290]; rulings the texts name [13, 99, 123, 241, 278, 279, 287, 290]; named outside the list []`; `outside list []`. Each of the ten cited lines opens its ruling's or rule's heading on main (`sed -n`). So the log entry's sentence that the message lists every ruling its own words cite holds.
- **The doors** (land-msg.txt:38-49). Door saves named: 10 lane, 4 held, plus the signing door, 15. Carried: 11. Of the carried, 3 end REFUSED (6956, 6976, 7156), each with its B headings quoted whole, by `carry.report`'s count `b 1`, `b 1`, `b 2`; 8 end SAFE, 7 lane and the signing placeholder. The held door named REFUSED ends in that word (6814), and the other three held doors end SAFE and are given no ending, as the sentence says.
- **The records** (land-msg.txt:51, the log entry, the READMEs). 22 other reports: 17 lane (10 door, 7 maker) plus 5 held. Part 1 is 10 files (6, 4), part 2 is 7 (4, 3), and the names are right. All 18 README rows' bytes and digests equal my own measure of the carried bytes, and the parts' files sum to 359,244 and 289,906 bytes, each under the 400,000 threshold (`scripts/readme_7171.py`: `README rows 18 differing 0`). 6 substitutions: 6944's 5 plus 6822's 1, across 2 records, by `carry.report`'s `subs`.
- **The rows' split** (land-msg.txt:53). `40 rows quote` and `13 rows name their ids only`: lines 67-106 and 54-66, which sum to the manifest's 53 rows.
- **No text implies more was carried.** Each count names its population; every held report is named with a reason; the 13 id-only rows each say the report is held. Every byte figure says bytes.
- **Hand fields.** `hand fields 65 not whole in land-msg []`. Banner against joined wrapped banner: `[('delete', '**', '')]`, the opening marker alone.

## 4. The manifest's typed fields and rows (mandate 4)

- **The basis: `kind = "founder"` on ruling 99.** My reading: it holds. Ruling 99's date and heading are as typed, by `check`. Its completion sentence and its testing rules carry the statement's two clauses, in the statement's own words. The statement says in the same line that the hand chose the walk and that the ruling names no module, so no text says he ordered this landing. The kind unlocks nothing here: only a sealed path needs it (`checks.py:359-360`), and this unit moves none. The engine leaves the statement's truth to the door (its comment at the basis check). `evals/check_landing.py:238-240` glosses the prefix as his live word with its date; main already holds that form on a walk the hand chose (`ac-1-entrance.toml`, statement read), and 9 of main's 10 manifests type `founder`. See A4.
- **Ruling 64 untyped; is a register entry owed?** My reading: no. Ruling 64 and the register's head (`exchange/CHECKER_CHANGES.md:3`) speak of a change to a checker, gate, guard, workflow or `tools/` instrument. This unit edits none: a new witness and a data file. The register's own recorded practice names added coverage as owing no entry (`:668`). Root ruled the same (DECISIONS, 2026-11-03 22:21 IST). The quoted headings of 6956 and 6976 read 64(b) YES on the witness at their heads, 6991's reads NO at the doored head, and each stands in its report. T changes no executable line of what 6991 judged.
- **Every disposition row.** All 67 ids in 53 rows, equal door by door to the `- **A<n>. ` count of each of the 14 reports by `grep -c` (5, 4, 4, 5, 3, 6, 5, 5, 4, 4, 4, 4, 5, 9), no id twice. I read all 67 advisories against their rows and M. By kind:
  - "Answered" (6826 A1, A3; 6827 A1; 6956 A1, A3; 6975 A1, A2; 6976 A1, A2, A3; 7156 A1, A4, A5): each named change stands at T. M:386-392 compares around the 422; 6956's A2 measures 6827's A1; 6991's report has HC1b red; M:379-380 and M:233-236 say base tables and sequences; `_holding` (M:282-291) reads the staged table with no card filter; M:513-520 pins the ratification both ways; M:60-63 is the limits sentence; M:447-449 and the checks read the chain and the export. The 6826 A1 row: A3.
  - "Left" (6826 A2; 6827 A2, A3; 6955 A1, A6; 6956 A4; 6972 A2; 6990 A1-A4; 6991 A1-A5; 7156 A2, A3, A6, A7): each door's point stands in M's text or the does-not-do bullets, or the door calls it optional or root's. M reads `b1["understanding"]["to_a_human"]` only, so 6827 A2's row is true that M does not hold the strengthening. 6990 A1's and A3's sentences (M:477, M:237-240) fall in no hunk of the cure, so that row is true. 6990 A2: A5.
  - "Noted" (6814 A1-A5; 6825 A1-A4; 6826 A4; 6827 A4, A5; 6949 A1-A3; 6955 A2-A5; 6956 A2, A5; 6972 A1, A3, A4, A5; 6975 A3, A4; 6976 A4; 6988 A1-A4; 7156 A8, A9): none hides a request. 6814 A1 asks later doors to confirm a reading, and M:108-110 hold the three bindings. The nearest to a request is 6955 A4's open queue read, a product observation, in A7.
- **6956 A3 and ruling P-PRIV.** The entry (DECISIONS, 2026-10-27T05:26Z) opens on witnesses claiming a privacy property, its example a resident identifier. Door 6956 started after it (its STARTED reads 2026-10-27T12:32Z), so the row's "came before the door" holds. Doors 6956 and 6991 each read from the bytes that M claims no such property, and W/6983/BRIEF.md:106 says 6975 and 6976 did. `W/6983/BRIEF.md:34,106` leaves the ruling's reach root's and has the cure take its form under either reading; M does take it (whole pins, ids compared as text, one raw scan, a scope sentence). So the row as re-worded, "answered in form … under either reading of its reach", is true and claims no more. Door 7156's A1 is cured.
- **Lane and not_carried, against the population.** `grep -n -i 'j1\b\|j1-' W/STREAMS/L/LEDGER.md` gives 7116, 7129, 7156, 7159 and me. 7116's table gives the 19 before it. So 23 reports: lane 17, held 5, final maker 1 (`scripts/saves.py`: `glob matches 21 lane 17 held 5 final M-J1-cure-7159-report.md`), plus this door. The folders of 6815 and 6816 hold no FINAL.md, and those of 6965 and 6968 hold a RETIRED file saying no finding, as man:45-46 says, and their briefs' first lines give the roles it gives. A `grep -l` of the unit's names over W's 7xxx reports adds 7162 and 7166; 7160's report names the module's lines as a control. None is a report on this unit (A9). No refusal is misdescribed: each text gives the word, and quotes B headings only from carried reports.
- **Each held reason, by count** (the table in section 6). 7129's item 4 at this main: shipped NEW 6806 1, 6814 1, 6825 4, 6826 2, 6827 2; under the M-set copy 6806 0, 6814 0, 6825 2, 6826 2, 6827 0. Under the M-set copy those runs class PRIOR and the screen still lists them as failing hits, so each reason's one claim, a match against that corpus, holds under both copies. None says the run is missing from landed text. Root left them held (DECISIONS, 2026-11-04 10:35 IST).
- **The save names.** `M-J1-prep-r2-7129-report.md` and `M-J1-cure-7159-report.md` hold `-J1-`, sit outside this manifest's glob and outside each of main's 10 manifests' globs (`fnmatchcase`: `hits []` eleven times), and each is named by its path. `git ls-files | grep -c -- '-J1-'` printed `0`, so main holds no such name. `carry.report` reads them as maker 7129 round 2 and maker 7159, first. Their row comment is man:21-23. The older record's count in the header checks out: `find` over REC's subfolders gives 13 in `journeys`, 6 door and 7 maker. I hold no finding.
- **Every other hand sentence against 07d9a787f.** I read every comment, field and row and swept for the words main, trunk, other side, since, moved, landed, already, conflict, clean, hunk, today, still, yet, currently, latest, newest and next (`evidence/handfed.txt`). The hits are :5 (REC, not main), :33 (a clean screen), :72-73 and :147 (the row's rule), :133 (the next beat), :161 (no result moved) and :275 (a door's hunk of M). **No hand sentence of the manifest or of M asserts main's state since the base.** M:8 says outright that either file may say otherwise since.

## 5. What the unit says it does not do (mandate 5)

- The ledger: land-msg.txt:9 says the unit edits no line of it, so a row calling this half unwalked is not corrected here and correcting one is a separate change. `:228` still reads so at main. Which later unit corrects it is not established (A7).
- The path: the title names the failure path where the model declines; bullet 2 says "this half"; bullet 3 says the only declination walked is `low_confidence` and the mind is a stub; bullet 4 says API only and nothing approved or sent. No text reads as the path being closed. See A10 on the title's word "model".
- What the instruments witness: I read each sentence of `what_it_is` against an assertion. Report and admission M:306-309; park M:319-324; queue M:363-366; both refusals M:374-392; ratify M:393-399; route and draft M:403-407; verifier M:413; the ordered read M:416-441; pins M:513-520, M:542-552, M:564-571, M:607-610; scans M:473, M:481, M:499. Each limit bullet is named by M's text or a door's measure.

## 6. The saves (mandate 7)

`scripts/saves.py`, main's `carry.report`, `carry.carried_bytes` and `carry.guard`, withholding every guard message (`evidence/saves.txt`): `glob - rows [] rows - glob ['M-J1-prep-r2-7129-report.md']`, the row named by path; `final in glob False final exists True`. All 23 read `head-form True blank True body==FINAL True` against W's FINAL.md. All 17 lane rows read `pin True`, and each lane door's typed `last` equals its save's last line. Every carried form passes `carry.guard`, the 17 lane and the final maker's among the 23 (`guard passes` on each line). W's two FINAL.md files named in my admission match its digests (`7159 True`, `7156 True`).

| save | bytes | sha256 (16) | placed | read as | last | NEW shipped / M-set |
|---|---|---|---|---|---|---|
| `DOOR-J1-AMBIGUITY-banner-7156.md` | 39,200 | `26c4782383378c35` | lane | door 7156, first | REFUSED | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-bypass-6956.md` | 28,637 | `fe3df975073c1991` | lane | door 6956, first | REFUSED | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-bypass-r2-6976.md` | 24,539 | `3fe127e6dee6d357` | lane | door 6976, 2 | REFUSED | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-bypass-r3-6991.md` | 36,026 | `fe01471ba5772fca` | lane | door 6991, 3 | SAFE | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-ordinary-6955.md` | 23,137 | `5e57bc0511a78049` | lane | door 6955, first | SAFE | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-ordinary-r2-6975.md` | 38,229 | `e9705175a4616a62` | lane | door 6975, 2 | SAFE | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-ordinary-r3-6990.md` | 38,571 | `2ae0d6aa54f89f56` | lane | door 6990, 3 | SAFE | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-precheck-6949.md` | 32,292 | `a8b8dbf64bb58a47` | lane | door 6949, first | SAFE | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-precheck-r2-6972.md` | 33,722 | `4bf480e2cb7532ee` | lane | door 6972, 2 | SAFE | 0 / 0 |
| `DOOR-J1-AMBIGUITY-cure-precheck-r3-6988.md` | 58,019 | `97211a39d4907561` | lane | door 6988, 3 | SAFE | 0 / 0 |
| `DOOR-J1-AMBIGUITY-witness-bypass-r2-6827.md` | 21,213 | `7aa2e3d4dd9bea7b` | held | door 6827, 2 | SAFE | 2 / 0 |
| `DOOR-J1-AMBIGUITY-witness-ordinary-r2-6826.md` | 26,619 | `e503c4f33ee57f4a` | held | door 6826, 2 | SAFE | 2 / 2 |
| `DOOR-J1-AMBIGUITY-witness-precheck-6814.md` | 15,762 | `c62ad53792d7ef87` | held | door 6814, first | REFUSED | 1 / 0 |
| `DOOR-J1-AMBIGUITY-witness-precheck-r2-6825.md` | 18,285 | `3ad3ed574cc8e11a` | held | door 6825, 2 | SAFE | 4 / 2 |
| `M-J1-AMBIGUITY-cure-6944-report.md` | 38,419 | `8220a4c956437ea4` | lane | maker 6944, first | other | 0 / 0 |
| `M-J1-AMBIGUITY-cure-r2-6959-report.md` | 43,167 | `d0a6ee14f6cb2d77` | lane | maker 6959, 2 | other | 0 / 0 |
| `M-J1-AMBIGUITY-cure-r3-6983-report.md` | 65,470 | `6a60dcf3ad14a92c` | lane | maker 6983, 3 | other | 0 / 0 |
| `M-J1-AMBIGUITY-cure-r3-6986-report.md` | 60,982 | `2777df7882725e06` | lane | maker 6986, 3 | other | 0 / 0 |
| `M-J1-AMBIGUITY-prep-7116-report.md` | 31,875 | `945d10546fb554b5` | lane | maker 7116, first | COMPLETE | 0 / 0 |
| `M-J1-AMBIGUITY-witness-6806-report.md` | 23,054 | `dc47b2a4f4bdbecb` | held | maker 6806, first | other | 1 / 0 |
| `M-J1-AMBIGUITY-witness-r2-6822-report.md` | 31,343 | `c0fdf227b38998b6` | lane | maker 6822, 2 | other | 0 / 0 |
| `M-J1-prep-r2-7129-report.md` | 25,233 | `ff960c3dc5500c1d` | lane | maker 7129, 2 | COMPLETE | 0 / 0 |
| `M-J1-cure-7159-report.md` | 23,880 | `84546faf87e69c4a` | final | maker 7159, first | COMPLETE | 0 / 0 |

## 7. Private references (mandate 6)

`scripts/privlines.py` over the 18 carried forms, which I read line by line with home masked (`evidence/privlines.txt` holds line numbers). E2-P's pattern matches one line in the 18: 6988's :296 as carried, a sentence about a `grep` over that door's own captures that names two system folders and holds no path into either. That is the generic mention E2-P leaves alone, and man:35-36 describes it truly.

The wider pattern (worktree and reviews folder names, the token) matches 19 lines in 9 of the 17 lane saves, and none in the final maker's:
- `<HOME>/Work/…` token form into the worktrees folder or W: 6822 (:199), 6944 (:12, :53, :337), 6959 (:7), 6972 (:228), 6983 (:27), 6986 (:7, :8), 6988 (:288). E2-P admits this token form, and carry's redaction makes 6944's and 6822's.
- The folder words as search patterns in a command's description: 6822 (:181), 6949 (:241), 6983 (:399), 6986 (:356). No path.
- A relative or elided form: 6949 (:5, :257). Not absolute.
- Door 7156's own account of the above: its :106, :108, :199. The token word, and the same relative forms.

So main receives the names of the worktrees folder and of W's two path segments, in token or relative form. It receives no absolute path, nothing naming the account (`account-name False` in all 18) and nothing walled. That is lawful under E2-P (A6).

## 8. Ruling 241 (mandate 8)

Counts and classes only. `r241_6509.py` printed sha256 `52c7294d196ffd55…` by `shasum` and ran unchanged ("shipped"). I also ran a copy whose one change is its M line set to main ("M-set", sha256 16 hex `828725322cbea3bf`; `diff` shows line 13 alone). Captures: `evidence/screens.txt`.

- **Range mode,** `--frm 7d9185ace…` to T. Shipped: `FAILING HITS: 10 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 9} | T1 1 T2 9 | messages 13`. M-set: `FAILING HITS: 11 | by class: {'BRANCH-MESSAGE': 2, 'PRIOR': 9} | T1 2 T2 9 | messages 13`. No NEW row under either.
- **The BRANCH-MESSAGE row 7116 names:** `message 1 (201a3395c) line 7`, length 27, `M files containing it 5` under the shipped copy, so its underlying class is PRIOR (the instrument's rule). Under the M-set copy the row reads `M files containing it 6`, and a second appears, `message 4 (ca9745622) line 11`, length 24, `M files containing it 9`, because that copy's corpus holds the newest rulings file; each is underlying PRIOR by the same rule. These sit in branch messages, which the landing's squash leaves off main's history.
- **`--textfile`,** each exit 0:

| file | shipped | M-set |
|---|---|---|
| land-msg.txt | PRIOR 9 | PRIOR 9 |
| dry/land-msg.txt | PRIOR 9 | PRIOR 9 |
| banner.txt | PRIOR 3 | PRIOR 3 |
| banner-wrapped.txt | 0 hits | 0 hits |
| banner-wrapped-joined.txt | PRIOR 3 | PRIOR 3 |
| log-entry.txt | PRIOR 3 | PRIOR 3 |
| README-doors.md | PRIOR 1 | PRIOR 1 |
| README-makers.md | PRIOR 1 | PRIOR 1 |
| README-records-1-doors.md | PRIOR 1 | PRIOR 1 |
| README-records-1-makers.md | PRIOR 1 | PRIOR 1 |
| README-records-2-doors.md | PRIOR 1 | PRIOR 1 |
| README-records-2-makers.md | PRIOR 1 | PRIOR 1 |
| DRY-STAMP.json | 0 hits | 0 hits |
| j1-ambiguity.toml | PRIOR 7 | PRIOR 7 |

- **The saves,** in saved form: section 6's table. The two saves that carry redacts, in carried form, read the same under both (`evidence/carried-screens-raw.txt`): 6944 PRIOR 9, 6822 PRIOR 18, NEW 0. No NEW row stands in any text, the manifest, any of the 13 messages or any lane save. The held saves are the only rows with NEW under either copy.

## 9. The person-data guard (mandate 9)

- Main's `carry.guard` over 49 items: every text, the manifest, every raw save and the 13 messages (`scripts/priv_7171.py`, `evidence/priv.txt`). Its refusals on raw bytes are three saves, 6944, 6806 and 6822, by the home path or account name that carry redacts. Carried forms pass (section 6). Pattern totals over the 49: `tilde total 0`, `email total 0` other than the trailer's or an example domain, `phone10 total 0`, `tmp total 1` (6988's line above).
- On the merged tree: `test_pii` `Ran 18 tests in 118.267s` `OK`; `test_fictional_register` `Ran 13 tests in 71.292s` `OK`; each exit 0, no skip.
- M's one address is `wren@example.edu`. No member-facing word is added: M's strings are fictional test inputs to routes.

## 10. KEEP-BRANCH (mandate 10)

- `git ls-remote` (`evidence/ls-remote-1.txt`) holds all eleven: `claude/j1-cure-7159` at T, `claude/j1-prep-7129` at `e64a43d09…`, `claude/j1-prep-7116` at `15eee03c4…`, `claude/j1-r241-6986-b` at `0a14093eb…`, `claude/j1-r241-6986` at `8df754aff…`, `claude/j1-r241-6983-b` at `c28f8932a…`, `claude/j1-r241-6983` at `0898d7e54…`, `claude/j1-r241-6959` at `1755ba410…`, `claude/j1-r241-6944-b` at `ca9745622…`, `claude/j1-r241-6944` at `2090e658e…`, `claude/p-j1-ambiguity-6806` at `df1fa4147…`.
- `scripts/hexids.py` places every commit id that resolves in my clone, across the texts, the manifest and the carried saves (`evidence/hexids.txt`). Two ids read on none of those refs. `c5c9c79c4` (6822's report, naming `claude/landing-engine-cure-6328`) is an ancestor of that origin branch (`anc=0`). `3616c533a` (7116's report) is on no ref I read, and that report says it never reached origin. An id that does not resolve in my clone is not in that list; 7129's report names two trial heads of that kind and says they stayed on its stand-ins.
- In the texts: the ids off main are T, as the branch's head and the merge's argument, and `e64a43d09`, `0a14093eb…`, `1755ba410…` and `ca9745622…`, inside quoted headings with their branches. `7d9185ace` and `07d9a787f` are on main. No text says any unit commit is on main. The manifest's only such id is the base (`grep` over its non-pin lines). M names none.

## 11. Earlier doors' classes, swept here

- A hand sentence about main, true at the base and false on a moved main (7123's B1, 7156's B1): none in the manifest or M, by section 1 and section 4.
- A sentence that claims more than its scan reads (7162's B1). M:477's "one table of the whole store" and `_store`'s "no table … is left out" are door 6990's A1 and door 6991's A2. I hold them as those doors did. The scan's reach is stated beside each (M:219-222, M:278-281, M:459-460), the texts say "among those base tables", and `git grep 'MATERIALIZED VIEW'` over migrations and product found none to hold a copy. Unlike 7162's sentence, no counterexample exists in what the product does, by what I read; both doors' counterexamples are sabotages that add a relation or a write.
- A cite outside the law list (7083's B1): section 3. A clause a later commit outgrows (7134's B1): the rows naming the text cure say what its diff does. A name comment that a later name falsifies (7083's B2): man:6-7 describe the glob's shape, and man:27 sets the short names apart.
- A cite a move has falsified: none left in M. Each cite in the law list is checked at dry against main's line.

## 12. The clock at finish

Read at the finish: `2026-11-04T09:32:59Z`; `git ls-remote` gave `claude/j1-cure-7159` at `e28bde6df`, `claude/j1-prep-7129` at `e64a43d09`, `claude/j1-prep-7116` at `15eee03c4`, `main` at `07d9a787f`; oracle `0`; marker absent; my containers `0`; clone porcelain `0`; merged porcelain `0`. My mandatory stop is 11:28:46Z. Main did not move in my window, so the base above stands. A landing that moves main past 07d9a787f owes a re-dry and a re-read of these findings against it.

## 13. Slips, disclosed

1. **A person-data class in my terminal.** One read-only `git log` of the cure's four commits printed the author's address, the class in A8. It went to my terminal only; a `grep -rl` over this folder for it printed nothing. No later command printed it.
2. **A zsh failure, the one the ledger warns of.** A bare `=====` in one chain of mine stopped it after its first file, so I re-read the READMEs in a later call. A second chain ended on a bad `head -0` after its output had printed.
3. **The errors ledger, read late.** I read exchange/THE_HANDOFF.md §8's first sections after my first command chains, and the rest and its curated index, with rows cut, before writing this report.
4. **Beyond the brief's one module:** `test_pii` and `test_fictional_register` on the merged tree, under mandate 9, as door 7156 did. Each ran once under my worker. `containers after removal []`.
5. **My clone borrows objects by `--reference`** from the common store of the hand's checkout, under the founder's platform checkout. I wrote nothing there. So my clone resolves ids origin may not hold, which is why section 10 reads `ls-remote` as well. My clone and worktree check out whole trees, walled names included; I opened none. My `git grep`s named their paths or carried the exclusions.
6. **What I printed to judge:** the advisories of all 14 door reports, held ones included; the heading and some body of rulings 64 and 99; P-PRIV's entry; the private-reference lines with home masked. None is copied here beyond file names, the texts' and manifest's own words and code identifiers. My scripts are mostly door 7156's with its numbers changed, and a script of mine is a claim: `scripts/saves.py` was changed to walk the one lane row outside the glob, which its parent would have skipped, and I read `defs_7171.py`'s symbols at main by eye.

## 14. This report, screened

Before finishing I screened this file in its saved form with `r241_6509.py --textfile` and the M-set copy, and ran E2-P's pattern, `carry.report` and `carry.guard` over it (`scripts/selfscreen.sh`, `evidence/self-screen.txt`, which holds the result lines of the final form). My first draft screened NEW 4 under each copy, on runs of my own words in four clauses, and a re-wording left one. I located them by clause with `scripts/locate.py`, which prints a clause's first two words and no span, and re-worded those clauses; no span of them is here.

## BLOCKING

**None.**

## Advisory

- **A1. No text says in words that door 7156's two findings were cured.**
  - The banner and land-msg.txt:48 quote its headings in the present tense. They are that door's words about R7156, and land-msg.txt:48's opening names that tip; the banner's line does not. The rows speak only of its advisories, since the engine refuses a B id.
  - That is the engine's form for every carried refusal, 6956's and 6976's included, and this report and the final maker's say what happened. 7159's item 5 names it. I hold it a reader's cost, not a falsehood: the quotation is labelled by door and verdict. A later engine form could point each refused heading at the head it read.
- **A2. Sentences no check reads, true today.**
  - M:445-449 (migration 0131; the chain), and every symbol M names where no pin reads it. A rename or a loosening leaves them stale. 7159's item 4 and its limits name this. This is a smaller class than B1: none says what main lacks.
- **A3. Row 6826 A1 says the sentence "lists none of them"; the sentence still writes `conn` and names the understanding argument.**
  - M:39-40 reads `worker.beat(conn, *, …)`. The door's point was the keyword list, and of that the row is true. I hold it true in the sense its door meant, and loose as bare words; the report it answers is held, so a reader cannot check that sense. A word such as "keyword" would make it exact, should the manifest be touched.
- **A4. The founder form is a reading.**
  - `evals/check_landing.py:238-240` glosses it as his live word with its date; ruling 99 is his word on its date, and it names no module. The statement says so, AC-1 landed in the same form, and root accepted it. `kind = "unattended"` with a gloss, as `web-cure.toml:90`, is the lawful alternative, and root or he can reverse the choice.
- **A5. 6990 A2 asked for one clause if U4's comment were ever touched; the cure touched it and added none.**
  - Its row says "left with the hand" and true things, and the 7156 A4 row says the open points stay with the hand. Neither says the door's condition has now been met. M claims nothing of the salt, so nothing is false. Root may take the clause in any later touch.
- **A6. The worktrees folder's and W's names enter main in token or relative form (section 7).**
  - 19 lines in 9 lane saves. Lawful under E2-P by that rule's own sentence. A reader learns a folder layout and no account. man:35's "One lane report" is about E2-P's class, and it is true there.
- **A7. Product observations in the record with no established owner.** Root's `W/STREAMS/PENDING.md:138` holds the first four and says owner not established.
  - `GET /api/console/queue` takes no session (6955 A4). At main, `api/app.py` still declares `def console_queue() -> QueuePage:` with no dependency.
  - Whether any suite witnesses the envelope salt's randomness (`store/envelope.py`, `ensure_envelope`) is not established.
  - Why a staged row with no card did not reach the export is not established (6975 A2).
  - A per-card failure inside an organ does not reach a beat's `errors` (6827 A2).
  - After this landing the ledger's J-1.ambiguity row (`exchange/CAPABILITY_LEDGER.md:228`) calls this half unwalked while main walks it. Which unit corrects it is not established.
- **A8. Commit-author metadata.**
  - The 13 commits' author field holds an address of the person-data class, not a fictional one. By `grep -c` the same value authors 100 of main's last 200 commits, so it is not new. Root's A3 scan counts message hits; no text and no save holds it. I name the class only, and this is outside what the brief asks of the guard.
- **A9. Units that name the module and are not in the population.**
  - Investigator 7160 read M at R7156 as a control, and 7162 and 7166 name the unit as a model or a census row. None judges this unit. The texts' counts are of reports "the hand saved and this manifest names", so nothing is false. That no other unit judged it is a string match, as 7116 says.
- **A10. Small forms, true as they stand.**
  - The title's "the model declines": the first sentence of `what_it_is` says a stub model, and bullet 3 says so again.
  - The log heading's "product landing", beside "the product behaves as it did before": the engine's one form for a code landing.
  - The banner's "11 carried door reports read it": the lane doors read earlier heads, as their quoted openings say.

## Could not verify

- M on Linux Python 3.12 over this main: I ran macOS Python 3.14 only, as the brief names. Precheck 6988's Linux run was at the doored head over B. The gate and CI judge the rest.
- The whole suite, `test_landing_engine`, `test_suite_integrity`, `test_criteria_expand` and `test_tenancy_guard` on this merged tree: not run; the brief does not name them. 7159's engine run was on its own merge of T, by its report.
- Any assertion of M under sabotage on this main: I re-ran no hunk. The doors' sabotage tables are at earlier heads over B. The stripped trees and the lenders' equality are why I expect them to carry, and that is not a measurement.
- A dry on a stand-in with main moved: I dried on real main only. 7159 reports two dries with hand clauses identical; I did not repeat them.
- The merge note's row-lost refusal in a run: read in `merge.py` only.
- Root's `run`, `gate` and `records`, CI's verdict, and the placeholders the signing report fills.
- Each held report's NEW row being a true quotation: I printed no span.
- That no other unit judged this lineage without naming any of my scan's strings.
- Which later unit corrects the ledger's :228.
- The landing's session link: `[basis].session` equals main's last manifests' value and the cure commits' trailer. My own harness's attribution for this run names another link, and I cannot establish which root's commit should carry. I hold no finding on it.
- Whether any CI review exists on this unit: I made no GitHub query beyond `git ls-remote`.
- Every changed product line since B: section 2 says which I read.

SAFE
