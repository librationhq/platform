# ENABLING REVIEW — candidate12 / phase-rehearsal-v2

**Door:** an independent door (claude-fable-5-1, Claude Code harness) that
authored none of the subject, none of its predecessor, none of the three bound
reviews, and none of the runtime evidence it cites. Report-only under THE LAWS;
this file is the single artifact written. Findings are appended in the order
they were found; the verdict is the last line.

**Tip at start:** `git rev-parse --short HEAD` = `c484288d` (matches the demanded
`c484288`). The subject is untracked (`?? .../phase-rehearsal-v2/`), as briefed.
Clock at start: 2026-09-23T19:48:59Z.

**Method:** static only — read, `shasum -a 256`, stdlib `ast`/`json`/`difflib`.
Nothing imported, executed, or connected. Walls held (no sheets/, founder-lane/,
sealed-lane/, DOSSIER, ANSWERS, .env, campaign build/, vault).

**Subject (as briefed):**
- `SELECTION.json` — expected `e9bca137…7848e4f`
- `run_db.py` — expected `2310a3dc…69e040ed7`
- `launcher.patch` — expected `40395bed…d8d8c2df8eb8`
- `README.md` — maker's claims, under test
- Predecessor `../phase-rehearsal-v1/`: runner `7d4818a1…d439de1`, selection
  `6dce2dbd…969ac8493d` — must be byte-unchanged.

---

## Findings (appended as found)

### Step 1 — hashes (measured 2026-09-23T19:49Z, `shasum -a 256`)

| file | sha256 | vs brief |
|---|---|---|
| v2/SELECTION.json | `e9bca1377353e25f4420f931136f132386ef4e3768640f085d83430cf7848e4f` | match |
| v2/run_db.py | `2310a3dc80dc630880502ccd5499493e6f8fdcad7af3dca6019f94c69e040ed7` | match |
| v2/launcher.patch | `40395bed4393409b85a2674775bc3d9d9b274e51d5aa480c9e89d8d8c2df8eb8` | match |
| v2/README.md | `caf6bee421a7f4a0e8cfedad63fc888e1800c22b31cdf6ff81d52b5abaecdfa4` | (no brief value; recorded) |
| v1/run_db.py | `7d4818a1bc6c9a6b9dac56cbd54e5e6dd2f4d40b51fb96dcb33b4e0f8d439de1` | match — **v1 runner unchanged** |
| v1/SELECTION.json | `6dce2dbd5507696fc7abfff1e888a50fd730efca07f6e321a5ed30969ac8493d` | match — **v1 selection unchanged** |
| v1/BINDINGS.json | `4a381afeac33ad49514ebe9ffafd34f847bed8860a85071b74494d500962d847` | recorded |
| v1/README.md | `61c5a0255932bbe6f6cc20f651220066fe1d59b3add1a1bd21986319578ef391` | recorded |
| v1/STATIC.json | `ac9353c1138bbe864e4fe768642bc1cf7bef23bb1341db316accc0dfb3de6f57` | recorded |
| v1/launcher.patch | `194ba8b6a3c52ea35d47d5391fa365cbab8203b21953ffc93bde15ea0a78c064` | recorded |
| v1/INSTRUMENT-REVIEW.md | `2ee72e00e2f96dded607916be8e6a33937c489f5d2b01c4fdc0f2c36e0a4d7d2` | bound review 3 (checked against SELECTION in step 3) |
| v1/INSTRUMENT-REVIEW-LENS2.md | `d8161d12a3e3bca6c1d231367f668c1ff45d77ad862d3a9afb0544d317aab0f9` | second lens |
| ../SOURCE-REVIEW.md | `49dbe0fbc6b8dd16b1cba6c85fdc73ed848c97bb31992a180cf0c2500ced067d` | bound review 1 |
| ../phase-regression-preparation/SOURCE-TEST-REVIEW.md | `5299ac17f40c924326c6eb5507438d3899dc0e1a091f6d6fa7cee841573d40ed` | bound review 2 |

Sizes (bytes, `wc -c`): v2 run_db.py 25,889 vs v1 25,855 (+34); v2 SELECTION.json
55,993 vs v1 54,833 (+1,160); v2 launcher.patch 990.

**v1 is byte-unchanged on both files the brief pins.** The two v1 review files
(INSTRUMENT-REVIEW*.md, mtime Sep 24 01:17) are untracked additions to the v1
directory, not edits of v1's pinned artifacts; they were not part of the v1
subject and their presence does not alter v1's runner or selection.

### Step 2 — the delta is enabling-only (measured with stdlib `difflib`, `ast`, `json`)

**Runner, v1 → v2 (`run_db.py`).**
- `difflib.unified_diff(v1, v2, n=3)` with the two repository-relative labels reproduces
  `launcher.patch` **byte-for-byte** (990 bytes).
- Every differing line, `n=0`: exactly two — line 1 (the docstring) and line 21
  (`SELECTION_SHA`). Both files have 415 newlines; v2 is +34 bytes, which is the docstring's
  growth (`"DISABLED "` → `"ENABLED-ONLY successor of the disabled v1: "`).
- `ast`: 36 top-level statements each; 34 dump-identical; the two that differ are the
  docstring `Expr` and the `SELECTION_SHA` `Assign`. All six functions (`snapshot`, `bindings`,
  `public_ca_observation`, `subject_modules`, `child`, `main`) are **AST-identical**
  (`ast.dump` without attributes equal; dump digests equal pairwise). Substituting only the
  docstring value and the `SELECTION_SHA` value into v1's tree makes the whole-module dump
  equal to v2's. With attributes, the only differences are the two nodes' own constant values
  and the docstring's `end_col_offset`.
- v2's `SELECTION_SHA` = `e9bca137…7848e4f` = the measured sha256 of v2's `SELECTION.json`. The
  other 13 constants (`ROOT = HERE.parents[3]`, `RUNTIME_SHA`, `PREFLIGHT_SHA`, `PYTHON`,
  `PYTHON_SHA`, `DOCKER`, `DOCKER_SHA`, `DOCKER_HOST`, `IMAGE`, …) are unchanged.

**Selection, v1 → v2 (`SELECTION.json`), key by key (stdlib `json`).**
- 45 top-level keys in v1, 46 in v2; key order identical for the first 45; one key appended.
- Changed: `format` (`…-disabled-v1` → `…-enabled-v2`), `execution_enabled` (`false` →
  `true`), `required_reviews` (`[]` → the three entries below, each with `path`, `bytes`,
  `sha256`), `unmet_prerequisites` (three strings → two strings).
- Added: `disabled_predecessor` binding v1's `run_db.py` (25,855 B, `7d4818a1…`) and
  `SELECTION.json` (54,833 B, `6dce2dbd…`).
- **No other key differs** — exactly the five the maker names. The runner reads none of
  `format`, `unmet_prerequisites`, `disabled_predecessor` by name; the last is reached only by
  `bindings()`'s recursive `references(selection)`, which makes it a tightening (five more
  files must be present and exact), never a loosening.
- **Serialization is v1's**: `json.dumps(obj, indent=2) + "\n"` (default `ensure_ascii`,
  `sort_keys=False`) reproduces v1's 54,833 bytes and v2's 55,993 bytes exactly; the byte-level
  unified diff shows only the three hunks that carry those five keys (+1,160 bytes).

### Step 3 — the three bound reviews: what each approves, what each conditions

Each entry of `required_reviews` re-hashes and its `bytes` matches (2,894 / 6,273 / 24,580).
None of the three names v2's runner (`2310a3dc…`) — the first two predate any runner and the
third names v1's — so the subject binding below is **by this door's reading**, as the instrument
review's own P3-7 anticipates; nothing in the runner does it.

1. **`../SOURCE-REVIEW.md`** (`49dbe0fb…`, "Root", source12). *Approves:* "as disabled source
   preparation, not runtime qualification" — the source12 composition change bound by
   `candidate12/BINDINGS.json` `cd476105…` (composition `4745a9ec…`, patch `02db248b…`), with
   202 reference occurrences over 173 paths re-verified by its author. *Conditions:* add the two
   named seam discriminators (same-candidate authorization ABA at both phase boundaries; expiry
   during the provider-row wait) before runtime selection; exact test and finite instrument
   review separate; no AC-5, integration or landing approval. *Carried by v2:*
   `selection.source12_binding` = `prep.source_bindings[0]` = `cd476105…` (checked by
   `bindings()`), `selection.source12_review` = `prep.source_review` = this file; the two
   discriminators are the two added `test_ids`.
2. **`../phase-regression-preparation/SOURCE-TEST-REVIEW.md`** (`5299ac17…`,
   `/root/spend_outcome_review`). *Approves:* "for separately instrumented fictional
   qualification" — PREPARATION `5f3adf4a…`, its binding `95de1e95…`, test `5ff8d0f4…`, relay
   `4ceb3017…`, both fixture patches, on the same source binding; 41 aliases / 154 SQL / 11 IDs.
   *Conditions:* the finite instrument, guards, origins, native-connection restrictions, cleanup
   and enabling remain separate prerequisites; 300/420 are inherited bounds, not a duration
   promise. *Carried by v2:* `selection.preparation` = `5f3adf4a…`,
   `selection.test_preparation_binding` = `95de1e95…`, and `bindings()` requires the test and
   relay artifacts at exactly `5ff8d0f4…` / `4ceb3017…` via `prep.artifacts`.
3. **`../phase-rehearsal-v1/INSTRUMENT-REVIEW.md`** (`2ee72e00…`, Claude Code Opus 5.5 as the
   accountable hand). **Two verdicts, kept distinct:** the instrument's *logic* APPROVED for
   runner `7d4818a1…`, selection `6dce2dbd…`, parent `aa5d458e…`, helper `82a8d306…`, manifest
   `9b9aca92…`; *readiness* NOT READY (runtime purged). *Conditions (§8):* (1) a sibling
   directory at the same depth, v1 untouched; (2) exactly the five selection keys and the
   runner's `SELECTION_SHA` + docstring; (3) a non-maker review of that delta confirming the
   subject binding; (4) the runtime proven byte-identical to RUNTIME-v2, the second lens
   confirming its P1 cured; (5) immediately before invocation: clean out-of-instrument drift
   pre-check, no oracle container/process, pre-warmed interpreter; (6) an invocation satisfying
   `require_flags` for the parent with both sha pins; (7) exactly one run and the §4 audit.
   *Carried by v2:* (1)–(2) hold exactly (Steps 1–2); (3) is this file; (4)–(7) are the
   README's preconditions 2–5, examined in Step 6. v2 also binds the approved v1 bytes as
   `disabled_predecessor`, so the approved logic and the enabled runner are tied by hash.

**The second lens (`INSTRUMENT-REVIEW-LENS2.md`, `d8161d12…`) and the adjudication (§6).** The
lens REFUSED on one P1 (runtime absent → certain spurious RED that consumes `run01`, because
`parent-300.py` creates `run01` before `bindings()`), one P2 (the `communicate()` stdin-retry
hang), and P3s; it stated the runner logic carries no P0/P1. The instrument review agrees with
the P1 as a readiness finding, credits the `run01` sharpening as new and correct, adopts two of
its three cures as preconditions (byte-exact restoration; out-of-instrument drift pre-check),
declines the third (moving `OUTPUT.mkdir` after `bindings()`) for this run because it would
replace the qualified lifecycle, and dockets it; it confirms the P2 by its own measurement,
keeps it under a pre-warm control, and dockets the cure; it carries every P3 (as P3-3 … P3-7);
it lists where the re-derivations agree. I re-read the CPython 3.12 `_communicate` path the lens
cites: the retry with `input=None` neither registers stdin for writing nor closes it, so the
mechanism is real and its consequence is a deadline kill (spurious FAIL), never a false PASS.
**The adjudication is honest and traceable.** One noise-level note: the two hands count the
purge over different universes (the lens "568 absent of 602 items"; the review "552 of 574
files, 16 of 16 wheels" = 568 absent of 598) and the review does not reconcile the "34
present" figure; both counts are defined and consistent, so this is noise.

### Step 4 — the runner's own checks, replayed statically for v2

Replayed with my own stdlib script (never importing the runner or helper) at
`c484288d`/`b021ccb3`/`1779ec0e` (the tree moved during the session; see Accounting):

- **`main()` gate:** runner rehashes to `2310a3dc…`; `SELECTION.json` to `SELECTION_SHA`;
  `execution_enabled is True`; `len(required_reviews) == 3`; all three rehash with matching
  `bytes`; `instrument_source` rehashes to `aa5d458e…`; exactly one undecorated `def parent`,
  lines 1–167, span sha `aa5d458e…` (the span is the whole file). Every free name `parent` loads
  is a runner global (`DOCKER`, `DOCKER_HOST`, `DOCKER_SHA`, `HERE`, `IMAGE`, `OUTPUT`, `PYTHON`,
  `Path`, `RUNTIME_SHA`, `SELECTION_SHA`, `bindings`, `hashlib`, `json`, `os`, `signal`,
  `snapshot`, `subprocess`, `sys`, `time`, `uuid`, and `__file__`, which script execution and
  the child's bootstrap both set). **Satisfied.**
- **`bindings()`:** every `{path, sha256}` reference in PREPARATION, SELECTION and the source12
  basis — **674 occurrences over 368 unique resolved paths** (v1: 669 / 364; the +5 / +4 are
  exactly the three reviews and v1's two files, SOURCE-REVIEW.md being already referenced) —
  is present, sha-exact and byte-exact; no conflicting binding. All 41 module binds and 154 SQL
  binds resolve under `ROOT`; exactly four empty `__init__.py`. Every one of the 52 equality
  checks between lines `base_ref` … `child_result` passes: base preparation identity, 48 base
  aliases, 9 original + 2 added IDs, dropped-alias set, SQL map equal to the qualified base with
  `[152]` the source12 schema, configuration/contract equality after the two descriptive pops,
  `runtime_reference` equal to the base's, materialized-SQL and module-inventory digests,
  41/154/11 counts, ports 9878/9890/9891, budgets 300/420, `instrument_source` sha,
  `spine_app` and the fictional password, helper/manifest/interpreter pins, and both
  prerequisite records (`run04/parent-results.json` `e308fe85…`, `child-results.json`
  `a4e84f3b…`) present with `passed: true` and the right runner/manifest shas.
- **`helper.load_manifest(PREFLIGHT_SHA, RUNTIME_SHA)`:** helper, manifest and interpreter
  rehash; `python` binding and `required_versions` equal; absolute locations; 574 unique file
  paths including `pyvenv.cfg`, `required_native`, `required_pydantic_native` and both external
  OpenSSL images; no plugins; no modules; format `local-http-runtime-v2`; the two
  `required_image_paths` have no standalone file; `SystemVersion.plist` rehashes; product
  `macOS 26.6.2 (25G83)` and kernel identity equal the manifest. **Runtime closure: 598 of 598
  present and exact** (574 files + 16 wheels + 5 installation-evidence + 3 host-evidence),
  measured after the restoration landed at 01:23:44 IST (see Step 6 / Accounting).
- **Final drift list:** 969 unique resolved paths (runner + selection + docker + 598 + 368),
  no conflicts; 387 outside the `/private/tmp` runtime with zero drift; 582 inside it, all exact.
- **Public CA inputs:** `/opt/homebrew/etc/ca-certificates/cert.pem` rehashes;
  `/opt/homebrew/etc/openssl@3/certs` is a directory. (The venv interpreter's own
  `ssl.get_default_verify_paths()` is not observable statically; the committed pre-check ran it
  under the Homebrew 3.12.14 the venv copies and reported PASS.)
- Docker CLI `/usr/local/bin/docker` rehashes to `DOCKER_SHA`. The eight c380 evidence files
  were the only c380 paths touched (listed by my script; count 8).

**Every path/sha reference and every equality the runner will demand of v2 is satisfied now.**

### Step 5 — the README's invocation

- Interpreter `/private/tmp/libration-living-loop-runtime-a616srbn/venv/bin/python` equals the
  runner's `PYTHON` constant (and the helper's).
- `-I -S -B` set `sys.flags.isolated`, `sys.flags.no_site`, `sys.dont_write_bytecode` —
  exactly what `require_flags` demands; `-X pycache_prefix=<dir>/parent-pycache-absent` equals
  `str(HERE / 'parent-pycache-absent')` provided `<dir>` is this directory's real absolute path:
  `HERE` is `Path(__file__).resolve().parent`, and `realpath` of this directory equals its
  literal path (no symlink component). `parent-pycache-absent` does not exist here; `-B` never
  creates it.
- After the script, argv is exactly `--runner-sha <64 hex> --preflight-result-sha <64 hex>`
  (four tokens, as `main()` requires for the parent).
- `--runner-sha 2310a3dc…` = v2's `run_db.py`. `--preflight-result-sha e308fe85…` =
  `prep.runtime_reference.prerequisites[0].sha256` = `selection.runtime.prerequisites[0].sha256`
  = the measured hash of `run04/parent-results.json`.
- The child's flags are composed by `parent()` itself and satisfy `require_flags` for
  `run01/child-pycache-absent`, which is also absent.

### Step 6 — the preconditions against the known hazards

| Hazard | README precondition | Sufficient? |
|---|---|---|
| Purged runtime (`bindings()` → `load_manifest` refuses) | 2: restore byte-identical via the restoration packet, its review and result; lens confirms | Yes — and now performed: `RESTORATION-RESULT.json` (committed `1779ec0e`) records `passed: true`, `closure_count 599`, `drift []`, binding plan `3b17417a…` and review `dc7b9eb3…`, both of which the tree's files hash to; my own replay found 598/598 + interpreter exact; `INSTRUMENT-REVIEW-LENS2-CURE.md` (`3a16a75d…`, untracked when read) ends `P1 CURED`. |
| `run01` created before `bindings()` (a drifted input spends the one slot) | 3: out-of-instrument read-only drift pre-check immediately before | Yes for `bindings()`/helper inputs; the committed `candidate12/precheck/precheck.py` (`a8e709be…`) re-derives them and was NOT CLEAN at 01:19:51 IST (closure absent) and CLEAN 26/26 at 01:23:55 IST — it discriminates. **But the README names neither the tool nor the freshness its report must have** (P3-C). |
| stdin-retry hang (spurious FAIL after 300 s) | 3: interpreter "just pre-warmed" | As a risk acceptance, yes: false RED only, signature recorded. "Pre-warmed" is undefined in the README; the lens's cure note gives a measurable form (P3-D). |
| Another hand's oracle on this host | 3: no `spine-intake-test-pg-*`/`spine-scratch-pg` container, no `run_evals`/`statespec_shards` process | Yes for that oracle; the pre-check additionally covers `libration-source-fence-*` containers and ports 9878/9890/9891, which the README does not list (P3-C). |
| Image evicted / daemon down / ports taken / `run01` or cache dir present — all checked by `parent()` **after** `run01` exists | not named | Spurious FAIL consuming the one run; all four are in the pre-check but not in the README's list (P3-C). |
| `/private/tmp` nightly clean recurring | 3's "immediately before" | Yes, if "immediately" is honoured; the restoration README's "use it promptly" is not repeated here. |
| Reach beyond fiction/loopback | unchanged from v1 | The delta touches no network, DSN, role or clock. |

### Findings, most severe first

**None at P0. None at P1.** Nothing in the delta can create a false PASS, widen reach, or
make a runner check certainly fail; every check replays clean now.

- **P3-A — `SELECTION.json` key `scope`; `parent()` and `child()` `record['scope']`.**
  *Claim:* an enabled run's own records will call themselves "Disabled". *Evidence:* the value is
  v1's, `"Disabled fictional source12 dispatch11 component rehearsal. …"`; both lifecycles copy
  it into their result JSON. *Consequence:* a cold reader of `parent-results.json` /
  `child-results.json` sees a self-description contradicted by the same record's `tests_run`;
  no gate reads it. *Cure:* none now — the instrument review's §8.2 forbade any other change
  and this door holds it to that; the outcome audit must note it; a reviewed v3 may correct it.
- **P3-B — `SELECTION.json` `unmet_prerequisites[0]` vs README precondition 1.** *Claim:* "bound
  by sha256 at invocation" overstates. *Evidence:* `main()` takes only `--runner-sha` and
  `--preflight-result-sha`; `required_reviews` is fixed at three and cannot include a review
  that post-dates the selection's hash; the README itself says "recorded with the run".
  *Consequence:* the enabling review is tied to the run by a human record only. *Cure:* the
  outcome record names this file's final sha256 (taken after its last line, the verdict); a v3
  chain may add an argument under review.
- **P3-C — `README.md` "Not to be invoked until" item 3.** *Claim:* the precondition list is
  incomplete relative to what `parent()` demands after `run01` exists and to what the committed
  pre-check already verifies. *Evidence:* `parent-300.py` checks `require_flags`, the
  interpreter identity, the image (`--pull=never`, arm64/linux), the free port and readiness
  only after `OUTPUT.mkdir(exist_ok=False)`; `precheck.py` covers `run01`/cache absence, the
  cached image, ports 9878/9890/9891 and `libration-source-fence-*`, none of which the README
  names, and the README does not name `precheck.py`, its sha or how recent its CLEAN report must
  be. *Consequence:* a spurious FAIL that consumes the single authorized run and forces a v3
  chain; never a false PASS. *Cure:* name `precheck.py` (`a8e709be…`) and require a CLEAN
  report timestamped within minutes of the invocation; list `run01` and
  `parent-pycache-absent` absent, image cached, daemon reachable, ports free.
- **P3-D — `README.md` invocation block and item 3.** *Claim:* three operational gaps.
  *Evidence:* this directory's absolute path contains spaces (`Libration AI Platform`) and the
  snippet does not show quoting — an unquoted substitution splits argv and Python fails to open
  a script named `AI`, with no side effect; "pre-warmed" has no definition; "more than 420 s
  plus cleanup" names no number (cleanup allows 20 s per docker call, 10 s of thread joins and
  two full hashings). *Cure:* quote the path; define the pre-warm as the lens does (time the
  exact child invocation reading stdin from `/dev/null`; well under the 250 ms window); give
  the supervisor a number (≥ 600 s).
- **P3-E — observation on the instrument review's P3-7.** *Claim:* no bound review names v2's
  runner; the subject binding rests on Step 3 above. *Consequence:* a future hand must not
  assume `required_reviews` proves subject, only bytes. *Cure:* none for this run.

### Accounting

**Numbers, with their definitions.**
- Subject files: 4 (`SELECTION.json`, `run_db.py`, `launcher.patch`, `README.md`); bound
  reviews: 3; predecessor files pinned: 2; second-lens documents read: 2 (LENS2 and its cure).
- Runner delta: 2 of 36 top-level statements differ (docstring, `SELECTION_SHA`); 6 of 6
  functions AST-identical; 415 newlines in both; +34 bytes.
- Selection delta: 4 keys changed + 1 added, of 46; +1,160 bytes; serializer identical.
- Reference-dict occurrences = every dict carrying both `path` and `sha256`, walked
  recursively through PREPARATION.json, SELECTION.json and candidate12/BINDINGS.json, counted
  with multiplicity: v1 669 over 364 unique resolved paths; v2 674 over 368 (+5 / +4). My
  replay's total of 869 binds = 674 + 41 module binds + 154 SQL binds (re-binds of dicts
  already counted).
- Runtime closure = 574 `files` + 16 `wheels` + 5 `installation_evidence` + 3
  `host_system.evidence` = 598; the restoration executor and the pre-check add the interpreter
  = 599. Measured after 01:23:44 IST: 598/598 (and the interpreter) present and exact; 0
  absent, 0 changed. The two prior lenses' "568 absent" was measured before the restoration.
- `bindings()` final drift list: 969 unique resolved paths = 3 (runner, selection, docker) +
  598 + 368; 387 outside the `/private/tmp` runtime, 582 inside; 0 drift in either.
- Equality checks replayed inside `bindings()`: 52; `load_manifest` structural checks: 13;
  all pass.

**What moved during this session, and what did not.** The start check held (`c484288d`).
The tip then moved three times while I worked, all on the same branch:
- `b021ccb3` (2026-09-24 01:21:36 +0530) — commits the subject (this directory's four files),
  the instrument review, LENS2, the restoration packet, the pre-check and the Q13 fork.
- `1779ec0e` (01:24:44 +0530) — commits the restoration result, its review, its two logs and a
  second pre-check report; the runtime at `/private/tmp/libration-living-loop-runtime-a616srbn`
  was rebuilt at 01:23:42–44 IST and the purged remnant renamed beside it.
- `cdb9f95b` (01:34:30 +0530; 5 files, 1,704 insertions; touches this directory: no) — commits
  the lens's cure confirmation, three other verdicts, the workstream map and a Q13 correction.
At the verdict measurement (20:04:56Z = 01:34:56 IST, tip `cdb9f95b`) the four subject files,
v1's two pinned files, the three bound reviews, `parent-300.py`, `preflight-v5.py`,
`RUNTIME-v2.json` and the interpreter all hash exactly as at the start; the working blobs of
the four subject files equal the blobs committed at `b021ccb3`; `run01` and
`parent-pycache-absent` are absent; this report is the only untracked path in the directory and
was never committed. The brief's "UNCOMMITTED" was true at the start and is no longer; the
verdict binds bytes, not commit state, and is unaffected.

**What I got wrong and corrected.**
- My free-name scan of `parent` flagged `__file__` as undefined in the runner; it is a module
  global that script execution and the child bootstrap both set. No finding.
- My first tokenization of the README's invocation split the `<absolute path …>` placeholder on
  its spaces; re-done by substitution, the argv shape is exactly what `main()` requires. The
  only residue is the quoting note in P3-D.
- I first hashed `RESTORATION-REVIEW.md` at 01:20 IST as `e135a0e8…` (23,212 B); the version the
  restoration result binds and `1779ec0e` commits is `dc7b9eb3…` (26,098 B, with its "Correction
  at close"), which is the file on disk now.
- My 01:19 IST listing of the runtime directory (empty `wheels`, two-entry `venv`) was the
  purged remnant; my replay minutes later measured the restored tree. Both are reported above
  with their times.
- A first attempt to append this section used an unquoted shell heredoc, which tried to execute
  the backticked names in it as commands; it was stopped before anything reached this file
  (size guard: 21,117 bytes before this append). Nothing else was written or run by it.

**What I could not verify (static method; no execution).**
- Anything that needs the venv interpreter to run: its `ssl.get_default_verify_paths()`, its
  `sys.executable` under the framework launcher stub, the child's actual start-to-read latency
  (the P2 window). The committed pre-check reports the CA observation PASS under the Homebrew
  3.12.14 the venv copies; I ran no interpreter, docker, psql, container, test or network call.
- Docker daemon state, the cached image, container names and port occupancy: taken from the
  pre-check's CLEAN report of 01:23:55 IST, which I read as a claim; it must be re-run
  immediately before invocation.
- The instrument review's §0 claim that its author authored none of v1; the eight c380 evidence
  files beyond their hashes; the restoration executor's behaviour (its own door reviewed it;
  I relied on my own closure re-hash, not on its verdict).
- Test meaningfulness, timing, and everything the README's "would not establish" list names —
  outside this door's question.

**Walls held.** Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any
`*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, the campaign `build/`, or the vault was opened;
no sealed-set file was edited; in the c380 worktree exactly the eight RUNTIME-v2 evidence files
were read and hashed. Fictional data only; no key printed. This file is the only file written.

### Verdict

The delta is enabling-only and mechanically derived from v1's exact bytes; v1 is byte-unchanged;
each bound review approves what v2 carries forward, and the instrument review's adjudication of
the second lens is honest; every check the runner will make of v2 replays clean now, including
the restored runtime; the README's invocation is exactly what `require_flags` and `main()`
demand; its preconditions cover the four named hazards, with the completeness and wording gaps
recorded as P3-A … P3-E. No P0. No P1.

This verdict means only that these exact bytes — `SELECTION.json` `e9bca137…7848e4f`,
`run_db.py` `2310a3dc…040ed7`, `launcher.patch` `40395bed…2df8eb8`, with `README.md`
`caf6bee4…aecdfa4` as the invocation note — may be invoked once the README's preconditions hold,
re-measured immediately before the one run. It is not readiness, not a run, and not a PASS.

SAFE TO ENABLE
