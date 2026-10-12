*Saved verbatim by the orchestrating hand from worker 4994's structured hand-back through the Workflow runner (DOOR-STORE56-a, the ordinary door; run wf_0970af78-53a, agent afa7ee50d20953ac9; the harness refuses sub-agent report writes); extracted from the run's journal by scratchpad/wfreport.py at 16:41 IST, 2026-10-11. Disclosure: the text below is the agent's own 'report' field; nothing added or removed. Served model per its transcript: claude-opus-5-5.*

# DOOR 4994: ordinary door over the STORE native56 evidence-run unit (ruling 239)

**Subject:** branch `claude/store-native56-4965` at `1c34936715d22d018d9937da0cbc490209aa2df0`, five commits over `830c3c157`, in the subject worktree the brief names (`.libration-platform-worktrees/store-native56-4965`, called `<wt>` below). **Checker:** worker 4994 (Claude Opus 5.5). I built none of this and I edited nothing in `<wt>`. **Clock (`date`, IST):** started Sun Oct 11 16:14:33 2026, ended Sun Oct 11 16:34:11 2026.

## What I read, what I ran, and the state before and after

**Read:**
- the maker's report, `exchange/session-2026-10-11-claude/store/M-STORE-56-report.md` in the hand's worktree, treated as a claim;
- ruling 239, `exchange/RULINGS_2026-10-11.md:21`, and the hand's reading at `:23`;
- THE_HANDOFF §8.8;
- the diff `830c3c157..1c3493671` in full;
- the authority record, `RUN-4965.json`, `STAGE-A-INTENT.json` and register entry 32;
- main's four L12 records;
- the base Stage-A producer at `f23254d03`, through `git show` from the local object store. It is not in the branch;
- `evals/check_landing.py:843-918`, `packages/spine/pii.py`, and the controller's create path at `native/operate.py:476-486`.

**Ran:** commands and verbatim results are given under each mandate item.
- Tests ran through a small runner. It executes `python3 -P -m unittest packages.spine.tests.<module>` with `cwd=<wt>`, `PYTHONPATH=<wt>`, `PYTHONDONTWRITEBYTECODE=1` and `SPINE_TEST_WORKER=4994`, one module per call. The cwd is passed to the subprocess, not set with a shell `cd`.
- Every sabotage ran in an export, never in `<wt>`. The export was `git archive 1c3493671` with the walled pathspecs (`sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `**/*DOSSIER*`, `crucible/ANSWERS*`, `**/.env`) excluded at archive time, so no walled path was ever written. Counts:
  - `git ls-tree -r --name-only 1c3493671 | wc -l` → 1899;
  - walled paths at the tip (count only, names not printed) → 43;
  - files in the export → 1856;
  - `find` for walled names in the export → 0.

**State before and after:**

| check | before (16:14) | after (16:34) |
|---|---|---|
| `git -C <wt> status --porcelain \| wc -l` | `0` | `0` (and `--ignored`: no lines) |
| `git -C <wt> rev-parse HEAD` | `1c34936715d22d018d9937da0cbc490209aa2df0` | `1c34936715d22d018d9937da0cbc490209aa2df0` |
| `docker ps -a --filter name=4994 --format '{{.Names}}' \| wc -l` | `0` | `0` |
| scratch `/private/tmp/claude-501/4994` | created | deleted: `ls: /private/tmp/claude-501/4994: No such file or directory` |

**Disclosures:**
1. **One slip, disclosed under §3.20.** I ran one read-only measurement as `cd <wt> && for f in …; do wc -c …; shasum -a 256 …; done`. That is a `cd` inside a command chain, against the brief. It ran in the right directory and only read files. Its twelve numbers are duplicated by the git-blob script under (2), and the two agree.
2. **I read the maker's private scratch.** That is `<session scratchpad>/4965/`, read-only, to hash files and summarise JSON. I wrote nothing there, and I quote no path or body from it.
3. **Walled paths.** I opened none. No search printed a line from a walled path.

### (1) The diff, whole

`git diff --stat 830c3c157..1c3493671` → `10 files changed, 2038 insertions(+), 877 deletions(-)`.

**Commits:**
- `df23c2d5c`: Stage-A re-acquisition and its re-pins.
- `ad1460fbf`: the authority.py re-pin.
- `f3d60c832`: `RUN-4965.json`.
- `db5adbcda`: the authority record.
- `1c3493671`: the gate entry and register entry 32.

**Controller literals.** I compared them with an AST diff of top-level assignments, `830c3c157` → `1c3493671`.
- `native/operate.py`, 61484 → 61484 B: exactly seven literals changed, and nothing else (14 changed lines, 7 out and 7 in):
  - `A_INTENT_PIN` 2dac5df4… → 9e9fa9b9…;
  - `A_PRODUCER['operate']` 01aca2bd… → a4abc7cf…;
  - `A_RECEIPT_PIN` [174090, 506e230a…] → [174098, ad71b7bf…];
  - `CALLER_PIN` efa83184… → f4ee8dd6…;
  - `INPUTS['authority']` and `MANIFEST['packages/spine/activation/authority.py']` [16942, 150ba9b0…] → [17671, c2edd67d…];
  - `NORMAL_SUPPORT_PIN` cdac95a1… → c4d88fab….
- `native/case_caller.py`, 46925 → 46925 B: the same two authority rows, plus the `acquired.json` pin at line 189 (174090/506e230a → 174098/ad71b7bf).

**The authority.py re-pin is grounded:**
- `git show 861a8117a^:…/authority.py | shasum` → `150ba9b0dee1547a`;
- at `861a8117a` → `c2edd67dc8a5c970`, and at `830c3c157` → `c2edd67dc8a5c970`;
- at `830c3c157`, the controller's and the caller's `MANIFEST rows 161 mismatch at 830c3c157 ['packages/spine/activation/authority.py']`, and `INPUT authority … MISMATCH`;
- at the tip, `mismatch at 1c3493671 []` and all five INPUTS `match`.

The maker's "161 manifest rows with 1 mismatch" is confirmed.

**Support module.** One line changes, `notification_activation_store_support.py:537`: the profile pin goes from 175945/dfdcb97c to 176054/88759cb8.

**Witness module:**
- `DATA_PINS` at `:105` and the profile pin at `:1040` move to 176054/88759cb8;
- the two wrapper witnesses are replaced by `_drift_root` (`:429`) and four drift witnesses (`:440`, `:451`, `:466`, `:474`).

**Entry.** `test_notification_activation_store.py`:
- `RECORD_PIN` at `:21`, `NAMED` at `:23`, `native56_drift` at `:36-54`;
- the record-pin check at `:39`;
- the named-input check at `:42`, the pins loop at `:43`, the verdicts check at `:47`;
- the test at `:56-57`.

**Profile (`cached-local-profile.json`), field-level diff.** Only these fields differ:
- `installed_site_identity`: 1153 → 1153 rows, the same path set; **416 rows differ: `{'RECORD': 8, 'direct_url.json': 7, 'pyc': 401}`**, exactly as the intent states;
- `intent_pin`, `producer.operate`, `receipt_pin` and `source`.

`wheels` is unchanged and equals the controller's `WHEELS`, both before and after.

**Register.** Twelve lines are appended at the tail of `exchange/CHECKER_CHANGES.md`. No other line is touched.

**Maker's file table.** Line counts and 16-hex sha256 at the tip match all ten rows of the maker's table, for example `5856 88759cb8d4e893c4 cached-local-profile.json` and `58 b943efb4c989d878 test_notification_activation_store.py`.

### (2) The authority record against the L12 shape, and its eleven pins

**The brief's premise does not hold.**
- `git ls-tree main exchange/ | grep AUTHORITY` returns one line: `100644 blob a2a047d3… exchange/STANDING_AUTHORITY.md`.
- Recursively (`ls-tree -r --name-only main -- exchange/ | grep -i AUTHORITY`, walled excluded): `exchange/STANDING_AUTHORITY.md` and `exchange/wording-enactment-2026-09-14/authority-addendum.md`.
- Across every local ref, `git log --all --name-only -- 'exchange/AUTHORITY-*'` → only `db5adbcda exchange/AUTHORITY-2026-10-11-STORE-NATIVE56.md`.

So main carries **no** `AUTHORITY-2026-10-11-*.md` record. The L12 records on main are `exchange/RETRIEVABLE-2026-10-03-L12-{A1,A2,B1,B2}.md`, landed by `71fde761e`, `e961009ea` and `2ba82fec9`. I compared against those, by their headings and fences (`grep -n -e '^#' -e '^```'`):

| section | L12-B1 / L12-B2 (main) | L12-A1 / L12-A2 (main) | new record |
|---|---|---|---|
| landing-transform line | line 1 `*Landed copy: … machine-number run(s) marked …*` (a copy-report artefact) | A2 line 1 same; A1 none | none (not a copied report; must not gain one, see A3) |
| H1 title | `# L12-B1 ordinary record-copy provenance` | `# L12-A1 ordinary record copies` | `# STORE native56 authority record (ruling 239)` (line 1) |
| prose: what binds / what does not follow | 2 paragraphs | 1–3 paragraphs | 2 paragraphs (lines 3, 5), the second opening "What does not follow" |
| `## Bound identities…` | `## Bound identities` | `## Bound identities and immutable-history boundaries` / `…and actual outputs` | `## Bound identities` (line 7) |
| one ```json block | yes, sorted keys, indent 2 | yes | yes (lines 9-175); **`json.dumps(bound, indent=2, sort_keys=True)` is byte-equal to the block → True**; 0 non-ASCII bytes |
| trailing sections | none | A1 `## Exact JSON disclosure`; A2 a dated addendum | none |

The skeleton matches B1/B2. Field style differs, legitimately: digests are `[size, sha256]` pairs, and `basis_commit`/`basis_tree` stand where L12 has `source_commit`/`source_tree`.

**Record pin and eleven pins, recomputed by me.** Two independent reads agree: a script over `git show 1c3493671:<path>` blobs, and `wc -c` plus `shasum -a 256` over the worktree files. Script output:

```
record 9331 68086eb593f4b53dc5376552973df50f0447af788406e60e86433c6ba3586f32
MATCH [56040, '93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330'] db/migrations/0129_notification_activation_store.sql
MATCH [46925, 'f4ee8dd6638e06af8e41cd45b0acd20dc923655e7017a46cfe673e76d51ee942'] exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/case_caller.py
MATCH [18880, 'a9bfa93371e8c051291ad0e5cfb4810e3e0801a51291e47e893941b2245058ce'] exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/fixture.py
MATCH [61484, '276b288a2be764582a1123c5c022665e50c869ea5377921e75d6b8a2c413165e'] exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/operate.py
MATCH [131778, '4a59a428fc0220a5fa1df3a16a2ef16756bbaaccd0d8b48ce46367ac28a68bba'] exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/test_notification_activation_store.py
MATCH [18181, 'b768d6efd468ab98427919271154c1ff9eb09ffe9df59e60c625526f65672ad1'] exchange/store-native56-2026-10-11/RUN-4965.json
MATCH [9760, '8b87396fa79517fbcacd15d0d1b00f16c2ea8eb5a39c6866dd9bde5e7dbd1e21'] exchange/store-native56-2026-10-11/STAGE-A-INTENT.json
MATCH [81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'] packages/spine/activation/__init__.py
MATCH [17671, 'c2edd67dc8a5c97030a7c814629d3c89a72db343bab67baf8bbf62555335730e'] packages/spine/activation/authority.py
MATCH [176054, '88759cb8d4e893c453820ca39f019e0b6274d983f016c586a1e4c6778ac9afc0'] packages/spine/tests/notification_activation_store_data/cached-local-profile.json
MATCH [42683, 'c4d88fabc9ec115cb0a6346212ba28e8f352a979267f9d0c1dfe7c74e77138a7'] packages/spine/tests/notification_activation_store_support.py
pins 11 match 11
```

**Other record fields checked against the bytes:**
- `basis_tree`: `git rev-parse 'ad1460fbf^{tree}'` → `8676a2cc4daabfc0569f1f2500b10999867d1bcb`, which matches.
- `duration_seconds` 1160: 15:14:13 → 15:33:33 is `1160.0` s.
- `case_seconds`, recomputed from `RUN-4965.json`'s 56 rows: `n 56 min 17.7 median 20.4 max 27.9 sum 1154.9`, which matches.
- Every RUN row has child `pass`, effective `pass` and retired `True`.
- The verdict names equal the approved 56, and all are `pass`.
- Receipt, intent and producer identities agree across six branch files: controller, caller, profile, record, RUN and intent (`receipt pins all equal: True`, `intent pins all equal: True`, `producer digests all equal: True`).
- On this machine (16:31 IST): `sw_vers` → `26.6.2` / `25G83`; `hw.memsize` 17179869184 (16 GiB); `Apple M1 Pro`, `10` CPUs; the pinned interpreter is `52448` B, `cbf84109626aa101`, `Python 3.14.3`. All match the record's `machine` block. Docker does not match; see Could not verify.

### (3) native56_drift() driven red, in the export

**Baseline in the export.** Entry: `Ran 1 test in 0.004s` / `OK`.

**Stub.** I inserted `return []` as the first statement of `native56_drift`, after its docstring.
- Witness module: `Ran 46 tests in 1.279s` / `FAILED (failures=18)`. The failures:
  - `test_a_changed_or_missing_record_is_refused`: 1;
  - `test_a_drifted_or_missing_pinned_input_is_refused_by_name`: 11 subtests, one per pin, for example `AssertionError: Lists differ: [] != ['db/migrations/0129_notification_activation_store.sql']`;
  - `test_a_repinned_record_still_needs_56_passes_and_the_three_named_inputs`: 6 subtests, three verdict shapes and three unpinned named inputs.
- The launch-nothing witness held, as the maker says.
- Entry under the stub: `Ran 1 test in 0.000s` / `OK`.
- Restored from a saved copy: `cmp <export>/…/test_notification_activation_store.py <wt>/…/test_notification_activation_store.py` → `cmp exit 0`.

**One byte appended to 0129.** I ran `printf '\n' >>` on the export's copy, which then measured `56041` B. The entry:

```
FAIL: test_native56_evidence_binds (…NotificationActivationStoreNormal.test_native56_evidence_binds)
AssertionError: Lists differ: ['db/migrations/0129_notification_activation_store.sql'] != []
Ran 1 test in 0.003s
FAILED (failures=1)
```

I restored it from the tip blob (`git show 1c3493671:db/migrations/0129_…sql >`). Then `cmp <export>/db/migrations/0129_… <wt>/db/migrations/0129_…` → `cmp exit 0`. The entry re-run gave `Ran 1 test in 0.003s` / `OK`.

**The maker's five sabotages, reproduced.** Each was applied to the export's entry, both modules were run, and the file was restored (`restored True`):

| sabotage | witness module | entry |
|---|---|---|
| no record-pin check (`:39` → `if False`) | `Ran 46` / `FAILED (failures=1)`, `test_a_changed_or_missing_record_is_refused` | `OK` |
| no named-input check (`:42` → `drift = []`) | `FAILED (failures=3)`, re-pinned-record witness | `OK` |
| no verdict check (`:47` → `pass`) | `FAILED (failures=3)`, re-pinned-record witness | `OK` |
| no pins loop (`:43` removed) | `FAILED (failures=11)`, drift witness | `OK` |
| entry launches `/usr/bin/true` | `FAILED (failures=1)`, launch-nothing witness | `OK` |

**The revert claim.** I applied `git diff --binary 1c3493671 830c3c157` to the export with `git apply`, which was clean.
- The entry gave `AssertionError: notification activation store: PRECONDITION`, `FAILED (failures=1)`.
- The witness module gave `Ran 44 tests` / `OK`.
- So the "44 → 46" count is confirmed, and so is "refuses PRECONDITION again".

### (4) The Stage-A receipt: what verifies offline, and what does not

**From the branch's bytes alone, with no network:**
- `STAGE-A-INTENT.json`'s seven `pinned` rows (name, size, sha256, URL) equal the controller's `WHEELS` literal, which is at **`native/operate.py:34-77`**. The AST reports `controller WHEELS at lines 34 - 77`; `intent pinned == controller WHEELS: True`.
- The profile's `wheels` equal the same list, and so do `RUN-4965.json`'s `acquisition.wheels`.
- There are 7 wheels, totalling `7366858` B; every URL is `https` on host `['files.pythonhosted.org']`.
- The receipt pin `174098 ad71b7bfb46e1f62…` is identical in all six places that carry it.

**From the local object store (not the branch):**
- The base producer `f23254d03:…/act1-two-case-native-2026-10-04/operate.py` measures `48596 01aca2bd52e482427d6061d0c52b294945c90efe9bb0350ab520802e8ef529b9`.
- Its own `WHEELS` (lines 40-83) equal the controller's, which gives `True`.
- Applying the recorded `delta_U0` to lines 18-19 reconstructs **`48553 a4abc7cf4f8c6318252474ea19275cf624d40841bd8d37b997f5b76b810e9ba9`**. That equals `A_PRODUCER['operate']` and the intent's `producer.result`.

**What cannot be verified offline from the branch:**
- The wheel bytes themselves.
- The receipt `acquired.json`: 174098 B, private.
- The private intent: 286 B.
- The 1153 installed files.

So the branch's `fetched` column and `"match": true` are the maker's statements. Note also that the producer **writes the receipt's `wheels` field from the pin list** (`f23254d03 …/operate.py:431`: `"wheels": [[r[0], r[1], r[2]] for r in WHEELS]`). The receipt's wheel digests therefore equal the pins by construction. The measurement is `checked(target, [size, digest])` at `:387` and `:421`, plus pip `--require-hashes` at `:428`. A complete receipt therefore implies those checks passed, but the branch does not carry the bytes they measured.

**Beyond the branch: private, this machine, read at about 16:2x IST.**
- The seven wheel files in `<session scratchpad>/4965/stage-a/A-root/wheels/` all match their pinned size and sha256, measured directly: `names == pinned names: True`, and `True` for each of the 7.
- The receipt is `174098 ad71b7bf…`, which matches its pin. Its `wheels` field equals the pins, `intent_sha256` equals the intent pin, and its 1153 `site` rows equal the profile's `installed_site_identity`, which gives `True`.
- The private intent is `286 9e9fa9b9…` and the producer copy is `48553 a4abc7cf…`; both match.

### (5) Egress: asserted, not established

"Only files.pythonhosted.org was reached" appears as a sentence in two places: the record's `egress` field (line 31) and the intent's `egress` field (line 34). **No egress capture is in the branch**: no packet, DNS or proxy log. It is the maker's assertion. It is consistent with the code:
- the producer fetches only the literal `WHEELS` URLs, with `ProxyHandler({})` and a `NoRedirect` handler (`f23254d03 …/operate.py:367-374`), and a URL/status check;
- the install is `--no-index` (`:427-428`);
- the controller verifies the image id (`native/operate.py:476`) and creates with `--pull never` (`:480`).

Code is not observation, though. Of the private raw child outputs `raw-1..9.{stdout,stderr}`, 17 files are 0 B and `raw-9.stdout` is 2236 B. They are not an egress log.

### (6) Private evidence: what depends on bytes outside the branch

**The gate depends on none.** `native56_drift` reads the record plus its 11 pinned files (all tracked, all verified above). It also reads `native-source.json`, through `approved_selectors()` (`notification_activation_store_support.py:35-43`, which pins it at 29548/c987d227). All of these are tracked.

**The record's truth depends on private bytes not in the branch, named plainly:**
1. the run result, `result_private` 22646503 B `b806848a…`, which is the only evidence of the 56 verdicts;
2. the Stage-A receipt, 174098 B `ad71b7bf…`;
3. the private intent, 286 B `9e9fa9b9…`;
4. the acquisition root (seven wheels and a venv of 1153 files);
5. the run binding, 2513 B `735dd4e2…`, named in `RUN-4965.json`;
6. the six authority originals, which RUN says came from `claude/checkpoint-continuation-20260923` at `e884b36e9`;
7. the local image `sha256:d3e1620b…`.

**What is present on this machine now, and matches:**
- `RESULT.private.json` is `22646503 b806848a0558c937…` and matches. Its `overall` is `all_56_pass`, `unrun` is `[]`, and `dispositions: Counter({'pass': 56})` with child return codes `{0: 56}`.
- Its selectors equal the record's verdict names, and its order equals RUN's.
- `retired {True: 56}`, `removed {True: 56}`, 0 cleanup errors, and 56 unique `act1-store-i56-4965-` names.
- `BINDING.json` is `2513 735dd4e2…` and matches.

**The image is NOT present now:**
- `docker image inspect sha256:d3e1620b…` → `Error response from daemon: No such image: sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2`.
- The only local image is `pgvector/pgvector:pg18`.

See A3.

### (7) Register entry 32, line by line (`exchange/CHECKER_CHANGES.md:727-737`)

- **Heading:** the number 32 is next on main, whose last numbered entry is `## 31 · 2026-10-01`. It is marked provisional, so the hand settles it. Holds.
- **Authorship line:** holds. Maker 4965, ruling 235, no door yet.
- **What changed:**
  - "1 test → 1 test": holds.
  - The old test's PRECONDITION: driven, holds.
  - The DEADLINE-with-binding half: not driven (see Could not verify).
  - `RECORD_PIN` 9331/68086eb5: holds (`:21`).
  - `NAMED` holds the three inputs: holds (`:23-25`).
  - The eleven pins: hold. Missing files are named, through `_read` returning `b""`.
  - `verdicts` unless `all_56_pass` and the approved 56 all pass: holds (`:44-47`).
  - "starts no process": holds by reading, and the launch witness bites.
  - Four witnesses replace two, "44 → 46": holds, driven.
  - The profile pins move 175945/dfdcb97c → 176054/88759cb8: holds.
  - "the before and after digests of every re-pinned file are in STAGE-A-INTENT.json": holds for `df23c2d5c`'s re-pins. I checked against `df23c2d5c^` and `df23c2d5c` and got `True True` for all five. Three of those files moved again later (see A6).
- **Why:**
  - It cites ruling 239: holds.
  - It cites `exchange/session-2026-10-11-claude/store/INV-H-deadline-producer.md`: absent at the tip and on main (see A5).
  - "RUN-4965.json: 56 of 56 pass, 1160 s": holds.
- **Red first:**
  - Stub → entry `OK`, witnesses `Ran 46` / `FAILED (failures=18)`, "three of the four…; the fourth … holds": reproduced exactly.
  - Real check on 3.14.3 and 3.12.14: reproduced on both (see 8).
  - The 0129 byte: reproduced, with the exact line above.
  - Five sabotages with the counts 1/3/3/11/1: all reproduced.
- **Doors owed:** holds.
- **Disclosed ceilings:**
  - (i) "159 incumbent manifest rows" is **158** by count (see A2).
  - (ii) The leak witness is dropped: holds.
  - (iii) `run_installed56` and `validate_native56_result` have no gate caller: `git grep` over `packages evals tools scripts .github` finds only the support module and its witnesses. Holds.
  - (iv) One machine: holds.
  - (v) `native-source.json` names `150ba9b0dee1547a`, and the contrasts controller and caller pin `506e230a…`, with the contrasts controller also pinning `cdac95a1…`: holds. More files also carry the old digests (see A6).
- **Revert:** holds, driven in the export.
- **Digest:** next after landing. Nothing to check.

### (8) Modules and the archmap

All on `<wt>`, with `SPINE_TEST_WORKER=4994`, Python 3.14.3 (`/opt/homebrew/bin/python3`):

| module | result |
|---|---|
| `test_notification_activation_store` | `Ran 1 test in 0.004s` / `OK`, exit 0 |
| `test_notification_activation_store_support` | `Ran 46 tests in 1.260s` / `OK`, exit 0 |
| `test_migrations` | `Ran 10 tests in 0.577s` / `OK`, exit 0 |
| `test_suite_integrity` | `Ran 6 tests in 41.939s` / `OK`, exit 0 |
| `python3 -B tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |

Python 3.12.14 (`/opt/homebrew/bin/python3.12`):
- entry: `Ran 1 test in 0.004s` / `OK`;
- witnesses: `Ran 46 tests in 1.433s` / `OK`.

### (9) Person-data and credentials

- **Added lines.** `pii.non_fictional_pii` was loaded from the tip's own `packages/spine/pii.py` and run per path over the `+` lines of `git diff --text -U0 830c3c157 1c3493671`, the same per-path method as `check_landing.py:887-903`. No exemption applies; no path is under `evidence/`. Every one of the 10 files → `[]`, over `added lines 2038 files 10`.
- **Commit messages.** Over the five messages, the only hit is `['email']`. With the `Co-Authored-By:` attribution line removed, every message → `[]`.
- **Credential and account-path shapes.** I searched for `/Users/`, the account name, `/private/`, `/home/`, `/tmp/`, `password`, `secret`, `token=`, `api_key`, `bearer`, `PRIVATE KEY` and email shapes, counting matching added lines per file:
  - record 0, `RUN-4965.json` 0, register 0;
  - `STAGE-A-INTENT.json` 1. That one line is the producer delta's old root, a system-temp path with no account name in it.
- **Paths in the record and RUN.** These carry only `/opt/homebrew/…` and `/Applications/Docker.app/…` paths and the placeholders `<worktree>` and `<scratch>`.
- **Database credentials.** The controller mints them at run time with `secrets.token_hex(32)` (`native/operate.py:477`). None is stored.

## BLOCKING

**None.**

## Advisory

- **A1. The entry does not re-check 158 of the 161 rows the controller pinned for the run. A product change can leave it green while the 56-case evidence no longer covers the tree.**
  - **Driven in the export.**
    - I appended one byte to `packages/spine/notify/send.py`. The entry still gave `Ran 1 test` / `OK`.
    - The controller's own manifest check over the same tree gave `controller MANIFEST rows 161 mismatched ['packages/spine/notify/send.py']`.
    - I restored the file; `cmp` exit 0.
  - **Uncovered rows:** 129 migration rows are in the manifest. Of the 32 package rows, 30 are not pinned by the record: `packages/spine/notify/{send,dispatch,compose,token,templates,cascade,locking,freeze,sms,provider}.py`, `tenancy.py`, `pii.py`, `criteria/*`, `understand/*`, `workorder/*`, `store/envelope.py`, `statespec/model.py` and the package `__init__`s.
  - **Why it matters now.** Several of these modules are the files the SENDER half of ACT-1 (ruling 243) is likely to change.
  - **Why it does not block.**
    - Ruling 239's option text names three pins, "0129's sha, the support module's sha and the controller's sha". The record pins all three and eight more.
    - The ceiling is disclosed in four places: record `:5`, entry `:48-51` (`ponytail:`), register `:735`, and the maker's report.
    - This is the very question owed to the ruling-64(b) bypass door.
  - **Recommendation.** Have `native56_drift` also verify the controller's `MANIFEST` rows against the tree. That is about five lines, the same cheap deterministic check. The other choice is to have the hand record, as a fork under ruling 236, that the narrower reading is chosen. Either way it is a checker change, judged by the 64(b) door.
- **A2. The "159 incumbent manifest rows" count is 158 by the definition the text itself gives.**
  - **Measured:** `MANIFEST rows also pinned by the record: 3 ['db/migrations/0129_notification_activation_store.sql', 'packages/spine/activation/__init__.py', 'packages/spine/activation/authority.py']` and `MANIFEST rows NOT pinned by the record: 158`.
  - All three of those files are new with the STORE: `git cat-file -e main:<path>` gives `not on main` for each. So `activation/__init__.py` is neither incumbent nor un-rechecked. 128 migration rows plus 30 package rows makes 158.
  - **Where the 159 appears:** record line 5 (pinned, so a correction means re-pinning `RECORD_PIN`), entry `:48`, register `:735`, and the maker's report line 72.
  - This is wording, not behaviour.
- **A3. Preserve the private evidence before it is pruned. The pinned image has already left this machine.**
  - **The verdicts rest on one private file.** The 56 verdicts rest on a 22,646,503 B private result, which sits with the receipt, intent, wheels and venv in the session scratchpad under system temp. They are present and match at 16:2x IST (see 6). The maker reports this area "has already been pruned once".
  - **The image is gone.** The controller (`native/operate.py:30`, checked at `:476`, `--pull never` at `:480`) and the record pin `sha256:d3e1620b…`. At 16:31 IST the daemon answers `No such image`.
  - **The entry's named cure is blocked here.** That cure is "a new by-hand run and a new record". It cannot run on this machine without first re-acquiring that exact image. That is a Docker Hub pull, a network act ruling 239 did not authorise (it named the PyPI Stage-A act only). A tag pulled today may also not carry the pinned id.
  - **Recommendation.** Copy the result, the receipt and the intent, or at least the result, into durable private custody, and record where in the record's next revision. Bring the image re-acquisition to the founder as its own question before it is needed.
  - **On landing.** The record must land byte-identical. Any landing transform, such as `copy-report.py`'s machine-number marking seen on main's L12 copies, would turn the entry red, because the record is pinned. That is fail-closed, but worth knowing.
- **A4. Commit `db5adbcda`'s message says the verdicts are "in the approved inventory's order". They are in sorted order.**
  - **Measured:** `record verdict key order == approved order: False | == sorted: True`. `RUN-4965.json` keeps the approved order (`True`).
  - History is immutable, so this is noted, not cured. The record's JSON is canonical by `sort_keys`, and that is correct.
- **A5. Two cited records are not in the branch or on main.**
  - The record's `ruling` field cites `exchange/RULINGS_2026-10-11.md`.
  - The register's "Why" cites `exchange/session-2026-10-11-claude/store/INV-H-deadline-producer.md`.
  - `git cat-file -e` → `absent at 1c3493671` and `absent at main` for both. They exist only untracked in the hand's worktree.
  - **Recommendation.** Land them before, or with, STORE, or the citations dangle on main.
- **A6. Old digests remain in more files than the disclosure names. The STAGE-A-INTENT "after" values are intermediate ones.**
  - **Old authority.py digest.** `git grep -l 150ba9b0dee1547a 1c3493671` names, beyond the disclosed `native-source.json` and the contrasts pair:
    - `notification_activation_store_data/authority/{product_door,product_handback,witness_handback}.json`;
    - in the source package: `MANIFEST.json`, `SOURCE-GRAPH.json`, `SOURCE-CROSSWALK.json`, `STATIC-CHECKS.json`, `AUTHORING-INVENTORY.json` and `HANDOFF.md`;
    - the `deltas/*.diff` files.
  - These are historical records of the source package; I did not trace whether any run reads them.
  - **Intermediate "after" values.** The intent's "after" values for `case_caller.py` (`0aa2b6d0…`), `operate.py` (`d4bad416…`) and the witness module (`76cfa91b…`) are `df23c2d5c`'s, not the tip's: `True True False` against the tip. The authority.py re-pin's before→after exists only in `ad1460fbf`'s message.
  - Both points are wording.
- **A7. The brief's two pointers do not match the bytes.**
  - (a) Main has no `AUTHORITY-2026-10-11-*.md` records; the L12 records are `RETRIEVABLE-2026-10-03-L12-*.md`.
  - (b) `operate.py:34-77` is the **controller's** `WHEELS` (`native/operate.py`, in the branch). The Stage-A **producer's** `WHEELS` sit at lines 40-83 of `f23254d03`'s `act1-two-case-native-2026-10-04/operate.py`, which is not in the branch. The two lists are equal (`True`).
  - Noted for the hand's next brief. No effect on this unit.

## Could not verify

- **Egress.** I could not establish that only `files.pythonhosted.org` was reached. No capture exists. The code is consistent with the claim (see 5).
- **The 56 cases themselves.** I did not re-run them. The mandate does not name it, and the pinned image is absent here. The verdicts are established only as far as the maker's private result says (present, matching its pin, 56 `pass`). That result is the maker's controller output, not my observation.
- **Docker at run time.** The record says `Docker Desktop 29.8.1 (client and server)`. At 16:31 IST, `docker version --format '{{.Client.Version}} {{.Server.Version}}'` → `29.8.2 29.8.2`, and `docker info` reports MemTotal `16482107392`. Whether the version was 29.8.1 at 15:14 IST is not established. The user reports raising Docker Desktop's memory to 15.8 GiB in this window. I did not establish whether a Docker Desktop restart or update caused the version change or the image's disappearance.
- **Machine items.** psql 18.6 (`psql` is not on PATH here), the server version strings, and "four other workers' test containers were running" were not verified. OS, memory, CPU and interpreter identity were verified (see 2).
- **Clocks and the guard refusal.** The Stage-A clock (15:08:33–15:08:38 IST) and the run clock come from the maker. The maker's verbatim guard-refusal text is not observable by me.
- **The old entry's DEADLINE path.** Its "DEADLINE with [a binding]" half was not driven; only PRECONDITION was.
- **CI's Linux 3.12.** Not run. Local macOS 3.14.3 and 3.12.14 only.
- **Stale digests in A6.** Whether any of those files is read by the 56-case run or the contrasts was not traced.

SAFE