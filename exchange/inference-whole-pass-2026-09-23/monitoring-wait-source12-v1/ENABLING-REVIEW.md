# ENABLING REVIEW — monitoring-wait-source12-v1 (the enabling-only successor)

*Independent enabling door. Report-only. This file is the only thing in the
repository that changes because of this review. A previous door with this brief
died before creating its file; this one starts fresh and inherits nothing from it.*

## 0. Who, when, where

- **Door:** Claude Fable 5.1, worker id 4413, spawned as a delegated sub-agent,
  therefore report-only under THE LAWS and ruling 5 of 2026-09-05. I made none
  of what I review: not the source12 product change, its tests, the worker
  adapter, its enabling successor, the launcher, the probe, the dispatch11 run
  or its audit.
- **Date:** 2026-09-24.
- **Repository:** the worktree at
  `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/new-session-10d07a`,
  branch `claude/checkpoint-continuation-20260923`.
- **Tip gate (pasted, not asserted):**

```
$ git rev-parse --short HEAD
d4cc1e36
$ git log --oneline -1
d4cc1e36 exchange: the enabling-only successor of the source12 worker adapter, bound to the audited dispatch11 PASS, with a recorded latency-state launch control
```

  The brief required d4cc1e36. It matches. `git status --short` at start showed
  three untracked paths, none under the subject directory:
  `evidence/maps/integration-order-2026-09-24.md`,
  `exchange/inference-whole-pass-2026-09-23/precheck/precheck-monitoring-wait-source12-v1-20260923T203730Z.txt`,
  `exchange/journey2-wiring-2026-09-24/`. Every file in W is tracked at HEAD and
  `git status --short -- W` prints nothing: the bytes I hash are the bytes
  d4cc1e36 committed.

## 1. Walls held

Never opened, listed or hashed: `sheets/`, `exchange/founder-lane/`,
`exchange/sealed-lane/`, anything named `*DOSSIER*`, `crucible/ANSWERS*`, any
`.env`, `~/Work/Libration Docs`, `~/Work/libration-campaign/build/`, `~/.codex`.
No key and no person-data is printed in this file. Nothing in the sealed set or
anywhere else is edited.

## 2. Method

Static only. Read, `shasum -a 256`, Python stdlib (`json`, `ast`, `difflib`,
`hashlib`), `bash -n`. I did NOT execute the runner, the launcher (not even
`DRY_RUN`), the probe, the pre-check, any product or selected module, docker,
psql, or the network. Where a claim can only be settled by execution, it is
listed under "could not verify" in the Accounting section, not asserted.

Every count in this file carries its definition. Severity: P0 = an enabling
that could produce a false PASS or a person-risk · P1 = a required condition not
established, or a defect that would consume the one run for nothing · P2 =
weakens the evidence · P3 = polish. Below the challenge bar (specific claim +
evidence + falsifiable consequence) I record noise as noise, myself.

Finding ids are `F-n`; each names its severity. Findings are appended as they
are established; nothing above is rewritten after the fact (append-only spirit).

## 3. Digests (established from the bytes, §1 of the brief)

The subject directory `W = exchange/inference-whole-pass-2026-09-23/monitoring-wait-source12-v1/`
holds fourteen tracked files at d4cc1e36. The eight the brief names, hashed by me:

| file | sha256 (mine) | bytes | matches brief |
|---|---|---|---|
| `SELECTION-enabled.json` | `bd68aa8c5f1864df7e237e3303a9142ce8ad391b7e3c2b1fa48e24f3ed140778` | 76050 | yes |
| `run_db-enabled.py` | `833c050edcaed9c4e336d71770b14562b99de6ae1fe14c1ebf0571a86d5281bf` | 35632 | yes |
| `enabling.patch` | `28446bcfd423a4a9bbad3ca18a79dcd9a9cbf581d376b49e0672258ed595d642` | 968 | yes |
| `launch-enabled.sh` | `b493a67ea6bf6ba306b0d861edf43ceb901f4a8a61256f2e77ca549efbd54fc1` | 4394 | yes |
| `latency_probe.py` | `71511a803914d5d4c80404adbc6fcd8028d0ed653825bd6142a2fcbfaf8810af` | 5058 | yes |
| `ENABLING.md` | `d672ac7810a7a7b3745339b1b32d50f497f4f18859dc241943bfd4b8af70be03` | 4169 | yes |
| `run_db.py` (disabled predecessor) | `cf94dda5758cf6692443cd5fda64357dd0bdf18c57d68747593a6b032a45b984` | 35577 | yes |
| `SELECTION.json` (disabled predecessor) | `d7df3d80b8e8411861a0584d921850f731c63829bb7d2f7b3f308663b97f0b27` | 75264 | yes |

Count: 8 of 8 brief digests match (definition: the sha256 I computed equals the
sha256 the brief gave, for each of the 8 named files). The disabled pair is
untouched. The launcher's two required digests —
`833c050edcaed9c4e336d71770b14562b99de6ae1fe14c1ebf0571a86d5281bf` (the enabled
runner) and `bd68aa8c5f1864df7e237e3303a9142ce8ad391b7e3c2b1fa48e24f3ed140778`
(the enabled selection) — are named here in full, as the launcher requires.

The six other tracked files in W (not named in the brief's digest list):
`BINDINGS.json`, `INSTRUMENT-REVIEW.md`, `PREPARATION.json`, `README.md`,
`STATIC.json`, `launcher.patch`. The last is a predecessor artefact I will read
because the brief did not mention it and an unmentioned patch beside a launcher
is exactly the kind of thing a door should not walk past.

## 4. Established, item by item (each from the bytes; "the brief" = the ten numbered items I was given)

### 4.1 Digests — see §3. 8 of 8 match; the disabled pair `run_db.py` `cf94dda5…` / `SELECTION.json` `d7df3d80…` is untouched; nothing in W is modified against d4cc1e36.

### 4.2 `SELECTION-enabled.json` against `SELECTION.json`

Measured with stdlib `json` (parse both, compare top-level values), `hashlib`, and a
format probe that re-serialises each parsed document with every `json.dumps`
indent/ascii/sort combination and compares to the raw bytes.

- **Top-level keys: 71 in the disabled selection, 72 in the enabled.** Exactly **6
  keys differ**, under this definition: 5 keys whose value differs
  (`execution_enabled` false→true; `required_reviews` []→three entries;
  `unmet_prerequisites` four strings→[]; `scope` "DISABLED …; component qualification
  pending"→"ENABLED …; bound to the independently audited source12 dispatch11 PASS";
  `component_prerequisite` status MISSING→ESTABLISHED, `actual_outcome` null→the
  audit `{path, bytes 32084, sha256 06f70c71…}`, `current_pass_established`
  false→true, `next_step` reworded) **plus 1 key that exists only in the enabled
  file** (`enabling_boundary`, a string). ENABLING.md's "six keys, and only those"
  is true under that definition (5 changed + 1 added). The other **66 keys are
  equal** as parsed values and as `json.dumps` text; 66 + 5 + 1 = 72.
- **Key order:** the 71 pre-existing keys are in the identical order;
  `enabling_boundary` is appended last (index 71, after `historical_outcomes_scope`).
  The runner reads the selection with `json.loads`, so order is immaterial to it.
- **Serialization:** both files are exactly `json.dumps(obj, indent=2,
  ensure_ascii=True, sort_keys=False)` + one trailing newline. The format is the
  predecessor's.
- **References:** every `{path, sha256}` dict reachable in the enabled selection —
  **333 occurrences** (329 in the disabled; the 4 new ones are the three
  `required_reviews` and `component_prerequisite.actual_outcome`) — resolves and
  hashes, and all 333 carry a `bytes` field that matches. Together with
  `PREPARATION.json` (293 occurrences; its own sha `b5ffdcfc…` and 130359 bytes equal
  the selection's `preparation` entry): **626 occurrences over 336 unique resolved
  paths, 0 missing, 0 sha mismatch, 0 byte-count mismatch, 0 same-path/different-sha
  conflicts** — the same walk `bindings()` performs (`run_db-enabled.py:44-65`,
  including its `known` conflict check). Two references are absolute paths outside
  the tree (`/opt/homebrew/etc/ca-certificates/cert.pem`, the venv interpreter); both
  present and matching. The adapter door measured 622/333 for the disabled pair; +4
  occurrences and +3 unique paths (the audit, `INSTRUMENT-REVIEW.md`,
  `WHOLE-REVIEW-v2.md`; `SOURCE-REVIEW.md` was already bound as
  `source12_source_review`) reconcile exactly. The maker's pre-check report says
  "626 items present and exact" — consistent with my count, which is independent
  of it.
- `enabling_boundary` reads: *"Enabling candidate only: root must read a separate
  exact-byte enabling approval before invocation; immediately before it, the
  out-of-instrument latency probe must record a median loopback round trip of at
  most 1.5 ms and the pre-check must be CLEAN."* The three conditions correspond to
  launcher gates 1, 2 and 3 and to `THRESHOLD_MS = 1.5` in the probe (§4.7, §4.8).

### 4.3 `run_db-enabled.py` against `run_db.py`

- `difflib.unified_diff` at context 3 reproduces `enabling.patch` **hunk for hunk**
  (all lines after the two file headers equal). The diff is **3 lines removed, 3
  added**: the module docstring, `SELECTION = HERE / 'SELECTION-enabled.json'`,
  `SELECTION_SHA = 'bd68aa8c…'`.
- `SELECTION_SHA` in the enabled runner **equals** the sha256 I computed for
  `SELECTION-enabled.json` (`bd68aa8c5f1864df7e237e3303a9142ce8ad391b7e3c2b1fa48e24f3ed140778`).
- AST: **18 function/class definitions** (definition: every `FunctionDef`,
  `AsyncFunctionDef`, `ClassDef` node in `ast.walk`, nested ones included — the six
  top-level functions `snapshot`, `bindings`, `public_ca_observation`,
  `subject_modules`, `child`, `main` plus their inner functions and classes) —
  **all 18 AST-identical**. Of **36 top-level statements**, exactly 3 differ (indices
  0, 18, 19: the docstring `Expr` and the two `Assign`s). After substituting the
  disabled docstring and the two constants back into the enabled tree, the whole
  module AST is equal. Nothing else changed.

### 4.4 `required_reviews` — the three bound reviews, and the F-4 departure

All three exist, and their bytes and sha256 match the selection's entries
(`49dbe0fb…` 2894 B; `c46bb8c7…` 3800 B; `7b671beb…` 25548 B). What each is:

1. `candidate12/SOURCE-REVIEW.md` — an independent review of the source12
   composition ("Root did not author this composition change"), **APPROVED** "as
   disabled source preparation, not runtime qualification", of binding
   `cd476105…` and composition `4745a9ec…` — which are exactly the worker
   selection's `source12_product_binding` (`candidate12/BINDINGS.json` `cd476105…`)
   and `module_inventory.inference_dispatch_composition`
   (`candidate12/composition.py` `4745a9ec…`, 38048 B). Its stated precondition
   ("add the two identified meaningful missing seam discriminators … then qualify
   the unchanged worker with its original clocks") is what the dispatch11 run did:
   its 11 ids are 9 original plus the two added methods
   (`…authorization_epoch_change_refuses_both_live_phases`,
   `…provider_health_wait_rechecks_actual_qualification_expiry`), each `ok` in its
   `tests.txt`.
2. `tests/WHOLE-REVIEW-v2.md` — an independent review, **APPROVED**, of
   `tests/test_whole_pass_v2.py` (`0210a69a…`, 118799 B). **That is not the selected
   test file.** The worker selects `inference_whole_pass_contracts` →
   `monitoring-worker-v2/test_worker.py` (`477b9c1f…`, 116589 B), byte-identical to
   what source11's enabled selection selected. I traced the lineage with `difflib`
   and `ast`: `test_whole_pass_v2.py` →(`worker-cpu-diagnostic-v4/fixture-guard.patch`,
   bound as `identity_guard_fixture_patch`, reproduced exactly, +2/−1 lines)→
   `tests/test_worker_identity_guard_v1.py` (`ad667e0f…`) →(`monitoring-worker-v1/fixture.patch`,
   81 diff lines at context 0: the one-method adapter — `METHODS` narrowed to the
   selected method, `SelectiveMonitor` in place of the profile guard, shutdown
   refused)→ `monitoring-worker-v1/test_worker.py` (`974ccb2d…`)
   →(`monitoring-worker-v2/fixture.patch`, bound as `monitoring_fixture_patch`,
   reproduced exactly, +2/−1)→ the selected file. **The selected method
   `test_worker_commits_capture_before_provider_and_drafts_exactly_once` is
   AST-identical across all four files**, and each file carries the same 45 class
   methods / 22 `test_` methods. So the bound "test review" is a review of the
   selected method's reviewed ancestor; the fixture-level deltas between are the
   monitoring-worker adapters' own reviewed changes. This is **exactly source11's
   precedent**, whose enabling door bound the same file with the caveat "its stated
   citation-only/predecessor scope is preserved; it is not represented as source11
   runtime evidence" — filed below as F-6 (P3), not as a new gap.
3. `monitoring-wait-source12-v1/INSTRUMENT-REVIEW.md` — the adapter's independent
   door, last line **APPROVED**, "as the exact DISABLED instrument only", covering
   the six runner functions (AST-identical to source11's disabled and enabled
   runners, and — per §4.3 — to this enabled runner), the parent span, the
   selector/import gate, guards, network scope, sampler, SQL order, cleanup and the
   480/600 bounds; it explicitly defers enabling to "a separately reviewed enabling
   successor" — this review.

**Does the set satisfy `main()`'s refusal text?** `run_db-enabled.py:535-538` refuses
unless `execution_enabled is True` and `len(required_reviews) == 3`, then snapshots
each. The text names three kinds — "independent source, test and launcher reviews" —
and the three bound are of those three kinds: source (1), test (2, with the lineage
above), launcher = the adapter instrument (3), which is how source11's precedent read
"launcher" (`candidate11/SOURCE-REVIEW.md`, `tests/WHOLE-REVIEW-v2.md`,
`monitoring-wait-source11-v1/INSTRUMENT-REVIEW.md`). **Yes**, and in the same kinds
as the precedent.

**The F-4 departure.** The adapter door's F-4 (P3) suggested binding the dispatch11
saved-outcome audit as one of the three `required_reviews`. The maker instead binds it
at `component_prerequisite.actual_outcome`. Verified in `bindings()`: line 65
`references(selection)` walks **every** `{path, sha256}` dict in the selection
recursively (line 55-63), calling `bind()` (line 44-52), which `snapshot()`s the bytes
(raising `Bound file changed` on any sha difference), enforces the declared byte
count, and records the path in `known`; line 162 adds every `known` entry to `items`;
line 169 refuses on `helper.drift(items)`; and the parent (`parent-480.py:138`) and
child (`run_db-enabled.py:508`) recompute `drift(items)` in their `finally` blocks,
where any drift sets `passed` false. So the audit's bytes gate the run at start and
are re-verified at the end **either way**. What differs: a review in `required_reviews`
is also snapshotted in `main()` *before* `parent()` creates `run01`, whereas the
`component_prerequisite` binding is checked *inside* `parent()` after `run01` exists
(§4.9) — a changed audit would then consume the slot with an honest refusal rather
than refuse early. The pre-check walks the same references before launch and would
catch that first. And F-4's literal cure would have displaced one of the three kinds
`main()` names (the runner requires exactly three). **The departure is sound**: the
audit is hash-bound by the same mechanism, the three named kinds are preserved, and
the only residue (early vs late refusal on a changed audit) is covered by gate 3.
Neither `main()` nor `bindings()` reads `component_prerequisite`'s *meaning* — that
the bound bytes are an approving audit is established by this door, in §4.5.

### 4.5 The dispatch11 PASS supports this selection — what is shared, what is not

- The bound audit `candidate12/phase-rehearsal-v2/INDEPENDENT-OUTCOME-run01.md`
  (`06f70c71…`, 32084 B — matches the selection entry): an independent door
  (claude-fable-5-1, delegated, report-only, made none of the run), subject "the
  saved outputs of ONE finished run, committed at c99b29a under
  `…/phase-rehearsal-v2/run01/`", "None at P0", last line **`PASS CONFIRMED`**. Its
  §2.8 bounds the PASS to "these 11 method identities passed once, on these bytes —
  41 aliases … 154-file SQL schema … this host-bound runtime … under real clocks",
  and lists as **not established** "source12 worker behaviour (`packages.spine.worker`
  is not among the 41 and is refused by the import gate)", AC-5, integration,
  provider qualification, Q5, platform completion.
- The run's own records (read by me): `parent-results.json` `passed: true`,
  `error: null`, `child_exit_code 0`, `owned_container_absent true`,
  `input_drift []`, 154 `applied_sql`, 62.53 s; `child-results.json` `passed true`,
  `tests_run 11`; `tests.txt` 11 × `ok`, `Ran 11 tests in 36.002s`, `OK`;
  `launch-terminal.txt` shows the CLEAN 26/26 pre-check, the three warm timings
  (21 22 21 ms) and the invocation with `--preflight-result-sha e308fe85…`.
- **Shared with the worker selection (by path AND sha):** 208 of the worker
  selection's 329 unique `(path, sha256)` pairs are also in the dispatch11 run's
  `SELECTION.json` (241 pairs); **0 pairs share a path with a different sha**. The
  shared set includes the composition bytes the dispatch11 run exercised
  (`candidate12/composition.py` `4745a9ec…` — the same entry under
  `module_inventory.inference_dispatch_composition` in both), the product binding
  (`candidate12/BINDINGS.json` `cd476105…`), `SOURCE-REVIEW.md`,
  `phase-regression-preparation/SOURCE-TEST-REVIEW.md` and `PREPARATION.json`, the
  runtime helper/manifest/interpreter and the run04 prerequisites, the docker binary
  and the image id.
- **Not shared:** the test module (`phase-regression-preparation/test_phase_regression_draft.py`
  `5ff8d0f4…` with `wire_fixture_draft.py`, 11 `CompositionContracts` methods, vs
  `monitoring-worker-v2/test_worker.py` `477b9c1f…`, one `WholePassContracts`
  method); the module set (41 aliases — 34 `exchange/` + 7 `packages/`, with
  `packages.spine.worker` refused — vs 82 aliases including the worker, pipeline,
  monitor and sampler); the SQL set (154 vs 160); the lifecycle
  (`rehearsal/parent-300.py` `aa5d458e…`, 300/420, vs `whole-rehearsal-v1/parent-480.py`
  `710499be…`, 480/600); the selective monitor and wait sampler (worker only).
- **Therefore:** the PASS establishes that the exact composition bytes this worker
  selection selects passed their component contracts once, on this host and
  runtime. It is the "actual current component PASS and independent outcome audit"
  the disabled README required before enabling, and it is honestly bound. It says
  nothing about the worker path or the 10 s barrier — which the audit, ENABLING.md
  and the selection's `historical_outcomes_scope` all say in their own words.

### 4.6 Nothing else changed

Runner: §4.3. Selection: the 66 unchanged keys include `module_inventory` (82
aliases; the only alias whose binding differs from source11's enabled selection is
`inference_dispatch_composition`, as the disabled adapter's `launcher.patch` and
STATIC.json already recorded), `sql_inventory` (160, equal to source11's),
`expected_sql_count` 160, `test_ids`/`diagnostic_test_ids` (the one method),
`test_module`, `port` 9878 / `http_port` 9890 / `relay_port` 9891, `budgets`
480/600, `wait_observer` (every sampler constant), `instrument_source`
(`parent-480.py` `710499be…`, 9830 B — re-hashed, equal) and `parent_function`
(lines 1–167, span sha `710499be…`, verified by `main()` at run time), the public CA
pins, the runtime pins — each equal to source11's enabled selection value. The
clocks, assertions and observations live in the test bytes and the parent span,
both unchanged and hash-bound. The child's guards (`run_db-enabled.py:237-257`
audit hook; forbidden inventories at 280-294, 396-413) are inside functions that are
AST-identical. The handoff's rule "retain the original one worker method, clocks,
assertions, observations and child480/parent600 bounds" holds.

### 4.7 The launcher `launch-enabled.sh`, gate by gate (`bash -n` clean)

Preamble: `set -u` (no `-e`, no `pipefail` — each gate tests its own status
explicitly); `W` = physical path of the launcher's directory (`pwd -P`); `cd
"$W/../../.."` = repository root, `|| exit 2`. Every `$W` use is double-quoted,
which matters: the path contains spaces.

1. **Bytes and slot** (lines 19-25): refuse if `$W/run01` exists; refuse unless
   `run_db-enabled.py` hashes to `833c050e…` and `SELECTION-enabled.json` to
   `bd68aa8c…`; refuse unless `tail -1 ENABLING-REVIEW.md` is exactly
   `SAFE TO ENABLE` (`grep -qx`: "NOT SAFE TO ENABLE" does not match); refuse unless
   the review contains both 64-hex digests; print the review's sha256. This file
   satisfies the last two by construction (§3 and the final line).
2. **Probe** (28-32, skipped when `DRY_RUN=1`): `"$PY" -I -B "$W/latency_probe.py"
   4412 9899`; refuse unless exit 0 (the message names 3 = slower than the gate).
   `PY` is the pinned venv interpreter, the same path `bindings()` and the parent
   demand; `-I` (no `-S`) so the venv's `site-packages` supply `psycopg`, as the
   probe's docstring says. A missing interpreter exits 127 → refuse.
3. **Pre-check** (35-40): `"$BREW" -I -B precheck_instrument.py
   exchange/…/monitoring-wait-source12-v1 run_db-enabled.py $RUNNER_SHA
   SELECTION-enabled.json $SELECTION_SHA` — five positional arguments, exactly the
   signature `precheck_instrument.py:87-89` requires (`len(sys.argv) != 6` →
   usage), with the instrument directory relative to the root the launcher `cd`'d
   to (the pre-check resolves it against its own `ROOT`, so cwd is immaterial);
   `PRE_RC` is the command substitution's status (bash sets `$?` from the
   substitution on a plain assignment); refuse unless 0 — and the pre-check returns
   0 only if all its checks pass (line 163). It writes its report by exclusive
   create and prints `report: <absolute path>`, which the launcher echoes.
   `BREW` is the Homebrew CPython 3.12.14 the pre-check's docstring names (so its
   `ssl` default-CA observation matches the runner's); if that path is gone, the
   pre-check cannot run → refuse (before anything is consumed).
4. **Pre-warm, measured** (44-58): a stdlib harness under `$BREW` times, three
   times, `[$PY, -I, -S, -B, -X, pycache_prefix=<absent scratch path>, -c,
   "import hashlib,sys; sys.stdin.buffer.read()"]` with `stdin=DEVNULL`,
   `check=True`; refuse if the harness fails; refuse if the scratch prefix now
   exists; print the command as an equivalent shell line (with `< /dev/null`) and
   the three timings; refuse unless the **last** (warm) timing is `< 150` ms. The
   flags are the child's exact flags (`parent-480.py:98-99`), the `-c` program is
   the child bootstrap's first two statements (`:93`: `import hashlib,sys;
   source=sys.stdin.buffer.read(); …`), and the measured interval spans
   process start to exit — a superset of start-to-first-read, so conservative.
   This is what the lens's cure note condition 1 asked ("time the exact child
   invocation … reading stdin from `/dev/null` … record the wall time"), and
   printing the command verbatim is the dispatch11 audit's P3-1 cure. On the gate
   value, see F-8.
5. **Invocation** (61-65): prints the UTC time, `$W`, and the exact command; under
   `DRY_RUN=1` exits 0 here; otherwise `exec "$PY" -I -S -B -X
   "pycache_prefix=$W/parent-pycache-absent" "$W/run_db-enabled.py" --runner-sha
   833c050e… --preflight-result-sha e308fe85…`.

**The exec line against what the run demands:** `main()` (`run_db-enabled.py:530-533`)
requires exactly `--runner-sha <64 hex> --preflight-result-sha <64 hex>` and
`snapshot(__file__, args[1])` — `833c050e…` is the enabled runner's real digest
(§3). `helper.require_flags(HERE / 'parent-pycache-absent')` (`preflight-v5.py:103-107`,
called at `parent-480.py:58`) requires `sys.flags.isolated`, `sys.flags.no_site`,
`sys.dont_write_bytecode` — `-I -S -B` — and `sys.pycache_prefix == str(HERE /
'parent-pycache-absent')` with that path absent: `HERE = Path(__file__).resolve().parent`
is the physical path, and `$W` is `pwd -P`, also physical, so the strings agree; the
pre-check has just asserted the path is absent and `-B` never creates it. The
parent's interpreter check (`parent-480.py:61`, `Path(sys.executable).absolute() !=
PYTHON`) is met by invoking the identical path string. The preflight pin
`e308fe85…` equals `PREPARATION.json` `runtime_reference.prerequisites[0].sha256`
(what `bindings()` line 142 compares) and the selection's `runtime.prerequisites[0]`
— the same pin the dispatch11 launch used. Every element matches.

**Refusal inventory:** 10 `refuse` conditions (lines 19, 20, 21, 22, 23-24, 31, 40,
54, 55, 58) plus the `exit 2` on a failed `cd`; none can be bypassed by an
environment variable other than `DRY_RUN`, which removes the probe and the launch
together (comment line 6 says so; the only inaccuracy is the "every gate passed"
message in DRY_RUN, which skipped the probe — noise).

**Paths to a launch without a CLEAN pre-check:** none — line 40 tests the pre-check's
own exit status, which is 0 only on all-PASS; any crash of the pre-check (missing
`lsof`, docker down, report-name collision) is a non-zero status → refuse. **Without
a passing probe:** none outside `DRY_RUN`, which does not launch. **Twice:** a
sequential second invocation refuses at line 19 (`run01` exists, whether the first
run finished or refused inside the instrument — correct: the slot is consumed and a
rerun needs a new reviewed successor). Two *concurrent* invocations could both pass
line 19 (a window of the probe + pre-check + pre-warm duration); the second's probe
then refuses because the probe's container name is fixed (`latency_probe.py:79-80`),
and if the timing evaded even that, `parent-480.py:2` `OUTPUT.mkdir(exist_ok=False)`
raises for the loser before it does anything else. One run at most. Filed as noise.

### 4.8 The probe `latency_probe.py`

- **Discipline.** Name `libration-latency-probe-<worker id>`; before creating
  anything it refuses if a container of that exact name exists (`ps -aq --filter
  name=^/…$`, lines 79-80) — so it never removes a container it did not create;
  `docker run -d --pull=never --name … --label libration.latency-probe.owner=<uuid>
  --memory=1g --cpus=2 --pids-limit=256 -e POSTGRES_PASSWORD=<the image's fictional test password, elided here> -p 127.0.0.1:<port>:5432
  IMAGE` — the instrument's pinned image id (`sha256:2ba9ca5f…`, identical to the
  runner's `IMAGE`), the instrument's resource limits, loopback only, no pull;
  `cid` is taken from `docker run`'s stdout before the return code is tested, so a
  container that Docker created but failed to start (it prints the id and exits
  non-zero) is still removed; the **only** destructive call is `docker rm -f -v
  <cid>` on that id, in `finally`, on every path including errors (lines 92-94);
  `container_absent` is then re-measured by exact name (95-96); `passed` requires
  no error, container absent and `round_trip_ms.p50 <= 1.5`; exit is 1 on error or
  a still-present container, 3 if slower, 0 only if passed (97-102). Docker config
  is a temporary directory; env is `PATH=/usr/bin:/bin` only.
- **No collision with the instrument.** Name prefix `libration-latency-probe-` vs
  the parent's `libration-source-fence-<uuid hex>` (`parent-480.py:6`), and the
  parent's exact-name filter cannot match it; label key `libration.latency-probe.owner`
  vs `libration.source-fence.owner`; port **9899** vs the selection's 9878 / 9890 /
  9891 and the child's audit-hook allow-lists `{9878, 9890, 9891}`. The pre-check's
  "no oracle or rehearsal container" prefixes do not include the probe's name — but
  the probe has already exited 0 with its container gone, or the launcher has
  already refused, before the pre-check runs.
- **Measurement.** Waits up to 60 s for a stable TCP accept (the image's init
  restarts the server once), then 20 connection opens, then on one autocommit
  connection 20 warm-up + 300 `SELECT 1` round trips, `p50/p90/max` in ms for both;
  prints one JSON line with `started_utc`, the name, port, image, threshold, counts,
  the two distributions, `removed`, `container_absent`, `passed`. Autocommit means
  one round trip per statement: this is a pure client↔container round-trip floor.
- **Honesty of the gate — my judgment.** The analysis (`evidence/maps/worker-latency-analysis-2026-09-24.md`
  §3c) establishes from three saved sampler records on one day that the per-round-trip
  latency to the Docker PostgreSQL moved 0.7 → 5.8 → 7.8 ms within 100 minutes and
  that this, not the source change, decides the unchanged 10 s barrier; §4c says
  outright "whether the next run passes or fails will be decided by which latency
  state the host is in, not by source12 … unless the run also records its latency
  state (§5, H3)". H3's smallest form is *record*, not *gate*. Gating on a fast
  state is therefore a **selection of experimental conditions**, and it is honest
  only because it is disclosed in five places (ENABLING.md, `enabling_boundary`,
  the launcher's printed probe command and JSON line, and the run's own sampler
  `query_wall_seconds` per sample, `wait_sampler.py:137`) and because the question it
  answers is narrowed accordingly: *does the one worker method pass on these bytes
  when the host is in a recorded fast state?* It becomes a bias in exactly two ways,
  both procedural: if refused attempts are not preserved (F-3), or if a PASS is
  later cited without its latency qualifier or as evidence that source12 cleared the
  barrier (F-9). ENABLING.md's "what a PASS would and would not establish" is
  accurate as far as it goes — one run, these bytes, recorded state, no AC-5 floor,
  no slow-state behaviour, no integration, no platform claim — and incomplete by one
  clause the analysis makes explicit: a PASS would **not** show that source12 helped,
  since the model has source11 clearing the same barrier in the same fast state
  (§4c: source11 healthy ≤ 2.3 ms, source12 ≤ 2.6 ms; source08 measured 4.41 s at
  0.7 ms). On the threshold's relation to the model, see F-2.

### 4.9 "Runtime purge (early refusal, no run consumed)" — refuted

`parent-480.py` line 2 is `OUTPUT.mkdir(exist_ok=False)` and line 3 creates
`docker-config` inside it; `bindings()` is first called at line 57, inside the `try`
that begins at line 56. A purged runtime is detected in `bindings()` →
`helper.load_manifest` (`preflight-v5.py:98-99`, "A selected installed file or wheel
changed."), i.e. **after** `run01` exists; the exception is caught at line 135,
recorded as `error`, and the `finally` (137-166) writes `parent-results.json` into
`run01` with `passed: false`. `run01` then exists, and both the launcher (line 19)
and the pre-check ("run01 absent") refuse forever after. **The adapter door's
sentence is wrong on that point, and ENABLING.md's correction is right.** The
precise boundary: what `main()` checks before calling `parent()` — argument shape,
the runner's own sha, the selection's sha, `execution_enabled`, the count and hashes
of `required_reviews`, and the parent span — refuses **without** creating `run01`;
everything `bindings()` checks (every walked reference including the audit,
`PREPARATION.json`'s structural equalities, the runtime closure, the docker binary,
the run04 prerequisites) refuses **with** `run01` created. Consequence for the
launch order: the out-of-instrument pre-check is the only thing standing between a
`bindings()`-class refusal and a consumed slot, so it must be CLEAN *immediately*
before `exec` — which is the launcher's order (probe → pre-check → pre-warm of
about a second → exec), with the mutating step (the probe's container) placed
before the read-only verification. The lens's cure note §4 said the same of
`parent-300.py`; this parent inherits it byte for byte in those lines.

### 4.10 The pre-check's coverage (read, not run)

`precheck_instrument.py` (`02e655df…`) re-derives, read-only: the runner and
selection shas; `run01` and `parent-pycache-absent` absent; `execution_enabled` with
exactly three reviews (the same predicate as `main()`); no tracked file differs from
`HEAD`; every `{path, sha256}` reference in selection + preparation with byte
counts; helper, manifest and interpreter shas; the RUNTIME-v2 closure (files +
wheels + installation and host evidence); `pyvenv.cfg` and the natives; macOS
version file, product and kernel identity; the two cache-backed images absent as
files; both JSON prerequisites `passed`; the docker CLI sha; the exact image cached
arm64/linux; the public default CA under the pinned base interpreter; no oracle or
rehearsal container; no oracle process; ports 9878/9890/9891 free. That is every
environmental demand of `bindings()`, `load_manifest` and the parent's pre-container
checks, plus the adapter door's F-2 (occupied fixture ports). The maker's report
`precheck-monitoring-wait-source12-v1-20260923T203730Z.txt` (untracked; run by the
maker) reads CLEAN 24/24 — a claim about the host at 20:37:30Z, not evidence for
launch time; the launcher re-runs it.

## 5. Findings (most severe first; each: claim, evidence, consequence, smallest cure)

**None at P0.** No path to a false PASS: every `passed` conjunction in the parent and
child is unchanged (AST-identical functions, hash-bound span), every input that
feeds an assertion is unchanged (§4.6), and the enabling adds only bindings that can
narrow (a changed audit or review refuses) and never widen.

**None at P1.** Every path that could consume the one slot for nothing — purged
runtime, occupied fixture port, absent image, stale `run01`/pycache, wrong flags,
wrong interpreter, dirty tree, changed reference — is refused by a gate that runs
before `exec` (§4.7, §4.9, §4.10); the exec line is exactly what the runner, helper
and parent demand; the stdin-retry hazard has its measured control.

### F-1 — P2 — ENABLING.md "Probe witness" (line 40) and the commit message: the witness is prose, not a record
- **Claim.** "The probe was exercised once at 2026-09-23T20:33:29Z … median round
  trip 0.368 ms, `passed` true, container removed" has no artefact.
- **Evidence.** The probe prints exactly one JSON line; no file in W, under
  `evidence/`, `exchange/inference-whole-pass-2026-09-23/` or `session/` contains
  it (`grep` for `latency-probe`, `latency_probe`, `0.368` finds only ENABLING.md;
  the six other `0.368…` hits are unrelated `thread_cpu` fields in older records).
  The commit d4cc1e36 added six files and no probe output.
- **Consequence.** The one execution that shows the probe *works* — starts,
  measures, removes, exits 0 — cannot be checked by anyone; "container removed" is
  the maker's word. Not a launch risk: a leaked container of that name would make
  the launcher's own probe refuse ("already exists"), and the probe's later launch
  line will be the first recorded execution.
- **Smallest cure.** Preserve the launch-time probe line (F-3 makes that
  systematic); if the 20:33:29Z JSON line still exists in a terminal, commit it
  under `evidence/makers/` as a maker's claim with its timestamp.

### F-2 — P2 — `latency_probe.py` `THRESHOLD_MS = 1.5` / ENABLING.md line 31: the probe measures a floor of the model's L, so the stated margin is overstated
- **Claim.** ENABLING.md equates the probe's `SELECT 1` p50 with the analysis's
  per-round-trip latency L ("a healthy source12 pass at 1.5 ms is about 6.2 s …
  clear up to about 2.6 ms"). The arithmetic is right *for L* (§4b model: 1.6 s +
  2,674 × L + 56 × (5 L + 3 ms) = 6.2 s at L = 1.5 ms; 9.45 s at 2.6 ms) — but L was
  measured on real work: 5-command fence entries ÷ 5 (p50 6.7 ms), the sampler's
  `pg_stat_activity`/`pg_blocking_pids` query (7.8 ms), unit holds ÷ static counts
  (6.8–7.9 ms), connection opens (36 ms) (§3b). A bare `SELECT 1` on an autocommit
  connection includes no lock, no catalog scan and no transaction bracket; it is the
  minimum round trip.
- **Evidence.** The only two fast-state numbers in the record are the sampler's
  query p50 of 0.7 ms (12:38 UTC, §3c) and the maker's probe witness of 0.368 ms
  (20:33 UTC, F-1) — different hours, but the ratio they suggest is ≈1.9×. If the
  ratio holds at the gate, a probe p50 of 1.5 ms corresponds to L ≈ 2.9 ms, above the
  ≈2.6 ms edge at which the model has source12 just clearing 9.5 s; the model's wall
  at L = 2.9 ms is ≈10.3 s, a miss.
- **Consequence.** No false PASS (the barrier is in the test). The gate can admit a
  state the model itself scores as marginal-to-failing; a FAIL there would be a
  modelled outcome, not a source12 verdict — interpretable only because the sampler
  records the in-run state. The "≈3.3 s margin" ENABLING.md implies is not
  established. **Falsifiable:** if the run's sampler `query_wall_seconds` p50
  exceeds ≈2.6 ms while the probe passed at ≤ 1.5 ms, this finding is confirmed; if
  the two measures agree, it is refuted and the margin stands.
- **Smallest cure (no byte change needed for safety).** The OUTCOME must print the
  probe's p50 and the sampler's in-run p50 side by side, so the relationship is
  calibrated by this run. If the founder wants the margin ENABLING.md states, the
  probe's threshold would be ≈0.8 ms — a byte change to the probe, i.e. a successor,
  not this door.

### F-3 — P2 — `launch-enabled.sh` line 4 (`| tee launch-terminal.txt`) / ENABLING.md line 32: refused attempts are not preserved
- **Claim.** The launch protocol invites repetition ("A slower state means no
  launch, and nothing is consumed" — true, and the launcher may lawfully be re-run
  while `run01` is absent), but the suggested `tee launch-terminal.txt` **overwrites**
  on each invocation, so every refused attempt's probe line (its `started_utc`,
  p50, exit 3) is erased by the next attempt.
- **Evidence.** `tee` without `-a` truncates; the launcher writes no file of its
  own; the pre-check report is written only after the probe passes, so a
  probe-refused attempt leaves **no** artefact anywhere.
- **Consequence.** This is the one path by which the disclosed control of §4.8
  becomes an undisclosed selection: N attempts until the host is fast would look
  like one. It does not touch the run's validity, the record's honesty about *its*
  state, or the verdict's bounds — it touches whether the reader can count how the
  state was chosen.
- **Smallest cure.** Operator condition, no byte change: invoke with `tee -a` (or a
  fresh timestamped file per attempt), keep every attempt's output, and state in
  the OUTCOME the number of probe attempts with each recorded p50 — including any
  attempts before this review was in place. Carried as condition C-2 below.

### F-4 — P3 — `launch-enabled.sh` header / ENABLING.md step 5: "at least 700 s" is below the launcher's worst case, and below no Bash-tool ceiling of 600 s
- **Claim.** The supervisor figure covers the parent (600 s + up to ≈80 s of
  post-deadline cleanup, per the adapter door's arithmetic) but not the pre-exec
  gates that run under the same supervisor: the probe alone may spend up to 60 s
  waiting for a stable accept, plus the pre-check's hashing of ≈1,200 items.
- **Evidence.** `exec` replaces the shell, so one timer spans probe + pre-check +
  pre-warm + parent; worst case ≈ 60 + ~10 + 1 + 600 + 80 ≈ 750 s. A supervisor that
  kills at 700 s during the parent's cleanup would leave the record unwritten
  (`parent-results.json` is written in `finally`; SIGKILL skips it) and possibly the
  container present.
- **Consequence.** Only in a hang or deadline scenario (the dispatch11 run took
  62.5 s; a healthy or barrier-failing worker run is one to two minutes). Real, but
  reachable only when something else already went wrong.
- **Smallest cure.** Run it with no timeout (a terminal, or a detached background
  process), or state "≥ 800 s". Carried as condition C-3.

### F-5 — P3 — `launch-enabled.sh` lines 20-21: the launcher hash-checks the runner and the selection, not the probe or itself
- **Claim.** `latency_probe.py` (`71511a80…`) and `launch-enabled.sh` (`b493a67e…`)
  are bound to this review only by §3, not by any gate.
- **Evidence.** No `shasum` of either in the launcher; the selection does not
  reference them. The pre-check's "no tracked file differs from HEAD" (gate 3, after
  the probe) catches an *uncommitted* edit to either, since both are tracked; a
  *committed* edit would pass.
- **Consequence.** The `enabling_boundary`'s probe condition is bound to these probe
  bytes procedurally. A raised threshold would still be visible in the printed JSON
  line (`threshold_ms`), so it could not be silent.
- **Smallest cure.** The accountable hand re-hashes both files against §3 immediately
  before invoking and notes it in the launch note. Carried as condition C-1.

### F-6 — P3 — `required_reviews[1]` reviews the selected test's ancestor (precedent-consistent)
- As §4.4 item 2: `WHOLE-REVIEW-v2.md` approves `test_whole_pass_v2.py`
  (`0210a69a…`), not the selected `monitoring-worker-v2/test_worker.py`
  (`477b9c1f…`); the selected method is AST-identical across the four-file lineage
  and two of the three intervening patches are bound in the selection and reproduce
  exactly. Same file, same caveat, as source11's enabling door accepted. Consequence:
  none for the run; a reader must not cite `WHOLE-REVIEW-v2.md` as a review of the
  selected file. Cure: the next chain's test review should name the selected bytes.

### F-7 — P3 — ENABLING.md line 3 / the adapter door's F-3: the Docker daemon remains the one unrecorded component
- The adapter door asked the enabling operator to record the Docker Desktop version
  in the OUTCOME; nothing in the enabling does (the probe records the image id, not
  the daemon). Cure: `docker version --format '{{json .}}'` captured into the launch
  note before invocation. Carried as condition C-4.

### F-8 — P3 — `launch-enabled.sh` line 58: the pre-warm gate sits at the lens's inadequacy line, not its adequacy line
- The lens's cure note condition 1: "under ~100 ms the window has ≥2.5× margin and
  the control holds; ≥150 ms … inadequate". The launcher refuses at ≥ 150 and launches
  in the 100–149 ms band (≈1.7–2.5× against the 250 ms `communicate` window). The
  dispatch11 launch measured 21–22 ms, so the band is unlikely to be met in practice,
  and all three timings are printed. Cure: none needed; the OUTCOME should quote the
  three numbers, and a warm reading above 100 ms deserves a sentence.

### F-9 — P3 — ENABLING.md "What a result would mean": add the non-attribution clause
- As §4.8: a PASS would not show that source12 (rather than the host state) cleared
  the barrier; the analysis models source11 clearing it in the same fast state.
  Cure: the OUTCOME says so in one sentence.

### F-10 — P3 — the launch record's location and the review's commit state
- `tee launch-terminal.txt` lands in the operator's cwd (the comment does not say
  from where to invoke); the dispatch11 precedent keeps it in the instrument
  directory. The printed enabling-review sha resolves to a blob only if this file is
  committed unedited before launch. Cure: invoke from W (or `tee -a
  "$W/launch-terminal.txt"`), commit this review, the launch record, the probe line
  and the pre-check report with the run — as the dispatch11 chain did (its audit
  found 8 files in one commit).

### Noise (recorded, below the bar)
- The printed invocation (line 62) is not shell-quoted although `$W` contains
  spaces; it is a record, not a command to paste — the dispatch11 launch record has
  the same form.
- `DRY_RUN=1` prints "every gate passed" having skipped the probe, and it still
  writes a pre-check report (harmless, untracked).
- `PROBE_WORKER=4412` is only a name suffix; it carries no meaning to the run.
- If `docker rm` inside the probe's `finally` itself timed out (60 s), the
  `TimeoutExpired` would escape uncaught: exit 1 with no JSON line, launcher
  refuses; the container could remain under the probe's own name and port and
  cannot touch the run.
- `unmet_prerequisites: []` empties a list whose fourth entry was the worker run
  and its audit — i.e. the thing now being enabled; source11's precedent emptied
  the same entry in the same way. The claim "enabled" is not the claim "run".
- The `scope` change puts "ENABLED …" into both run records via `parent-480.py:59`
  and `run_db-enabled.py:228` — the dispatch11 audit's P3-A cured, as claimed.
- `component_prerequisite.actual_outcome` is walked but its *meaning* is read by no
  code; this door read it (§4.5). That residue is inherent to the runner's contract
  and is what an enabling door is for.

## 6. Conditions carried with the verdict (operator conditions; none needs a byte change)

- **C-1.** Immediately before invocation, re-hash `launch-enabled.sh` = `b493a67e…`,
  `latency_probe.py` = `71511a80…`, `run_db-enabled.py` = `833c050e…`,
  `SELECTION-enabled.json` = `bd68aa8c…`, `parent-480.py` = `710499be…`; record
  the five lines in the launch note. Tip may have moved; bytes may not.
- **C-2.** Invoke with `tee -a` (or one file per attempt) and preserve every attempt,
  refused or not; the OUTCOME states the number of probe attempts and each p50
  (F-3).
- **C-3.** No supervisor timeout below 800 s — preferably none (F-4).
- **C-4.** Capture `docker version` into the launch note before invoking (F-7).
- **C-5.** The OUTCOME prints, side by side, the probe's `round_trip_ms.p50`, the
  three pre-warm timings, and the sampler's in-run `query_wall_seconds` p50, and
  carries the sentence "a PASS does not show that source12 cleared the barrier"
  (F-2, F-8, F-9).
- **C-6.** This file is committed unedited before launch, and the launch record,
  the pre-check report and the probe line are committed with the run (F-10).
- **C-7.** Exactly as ENABLING.md says: a FAIL gets a diagnosis against the recorded
  state — no retry, no relaxed deadline, no second `run01`.

## 7. Accounting

**Could not verify (static method; nothing executed).**
- Any behaviour of the probe, the launcher, the pre-check or the pre-warm when
  run: my reading of `docker run -d` printing a created-but-unstarted container's
  id on failure is CPython/Docker semantics as I know them, not measured here.
- The maker's probe witness (F-1) and the maker's pre-check report (a claim about
  20:37:30Z); the daemon, image and runtime state now.
- That `$PY` and `$BREW` exist and run on this host; that the venv interpreter
  under `-I` (site enabled) imports `psycopg` — reasoned from isolated-mode
  semantics (`-I` implies `-E -P -s`, not `-S`), not executed.
- The relation between `SELECT 1` p50 and the model's L (F-2) — the run will
  measure it.
- The dispatch11 run's output hashes against its audit's table: I read the records'
  gating fields and the audit's verdict; I did not re-hash `run01/*` — the audit is
  the door for those bytes, and what this enabling binds is the audit's bytes, which
  I did hash.
- Semantic correctness of the source12 composition beyond what the bound reviews
  say — outside this door's question.

**Got wrong and corrected.**
- I first counted the selection diff as "5 keys" from a keys-in-both comparison;
  the sixth is an addition, not a change. §4.2 states the definition under which
  ENABLING.md's "six" is right. No downstream effect.
- I looked for `selection['imports']` and `selection['sql']` as top-level keys before
  reading that `bindings()` adds them (`run_db-enabled.py:171`). Withdrawn before it
  became a finding.
- One read of the persisted audit text used a line range past its end and returned
  nothing; I re-read the file directly. No effect.

**Numbers, with definitions.** 8/8 brief digests match (my sha256 = the brief's, per
file). 14 = tracked files in W at d4cc1e36; 0 modified. 71 → 72 top-level selection
keys; 6 = 5 changed + 1 added; 66 unchanged (equal as parsed and as `json.dumps`).
333 / 293 / 626 = `{path, sha256}` occurrences in the enabled selection / PREPARATION
/ both; 336 unique resolved paths; 0 bad, 0 conflicts; 329 = occurrences in the
disabled selection. 3/3 = removed/added lines in the runner diff; 18 = function and
class definitions (all nodes, nested included), 18 identical; 36 top-level
statements, 3 differ. 4 = files in the test lineage; 2 = bound patches that
reproduce by `difflib`; 81 = context-0 diff lines of the unbound middle step; 45/22
= class methods / `test_` methods in each. 208 = `(path, sha256)` pairs shared
between the worker selection (329 pairs) and the dispatch11 selection (241 pairs);
0 same-path-different-sha. 10 = `refuse` conditions in the launcher, + 1 `exit 2`.
11 = dispatch11 test ids (9 + 2); 154 / 41 / 300-420 = its SQL / aliases / bounds vs
160 / 82 / 480-600 here. 24/24 = the maker's pre-check report (a claim). 3 P2, 7 P3,
7 noise, 0 P1, 0 P0 — definition: findings F-1…F-10 by their stated severity, and
the bulleted noise list.

**Walls held; one file written.** See §1 and §2. `git status --short` after this
file: one untracked addition under W and nothing else attributable to this door (the
three untracked paths present at start are other hands').

**Two edits made before delivery, pointing back (this file was not yet committed or consumed).** (1) §4.8 first quoted the probe's `docker run` line with its literal container password; the literal is now elided — it is the image's fictional test password as committed in `latency_probe.py:84` and `parent-480.py:71`, not a key, but the wall says never print one and I would rather not argue the edge. (2) The walls paragraph above said the untracked paths were "the three present at start"; `git status --short` measured after writing lists **9** untracked paths: this file (the only one under W), the three present at start, and five further `evidence/maps/*-2026-09-24.md` files from other hands that appeared during this review (`authority-inventory`, `integration-gap`, `personas`, `skeleton-critical-path`, `two-hands`). None of the nine besides this file is attributable to this door. Tip re-measured at the same moment: `d4cc1e36`, unmoved.

## 8. Verdict

The enabling is enabling-only and mechanically derived: the runner differs from the
approved disabled runner in its docstring and two constants, every function
AST-identical; the selection differs in the six keys ENABLING.md names and in nothing
else, in the predecessor's format, every reference resolving and hashing; the three
bound reviews are of the three kinds the runner's own refusal names and are the same
kinds source11's precedent bound; the dispatch11 audit is `PASS CONFIRMED` on the same
composition bytes this selection selects, bound by the same hash walk that binds
everything else, and its limits are stated where they must be; the one method, its
bytes, clocks, assertions, observations, SQL set, ports, guards and 480/600 bounds are
untouched; the launcher's five gates run in the right order, refuse on every condition
I could find, compose the exec line exactly as the runner, the helper and the parent
demand, and put the CLEAN pre-check immediately before the one call that consumes the
slot — which `parent-480.py:2` shows is needed, the adapter door's sentence to the
contrary being wrong; the probe can create, measure and remove only its own container,
on a port and under a name the instrument cannot see, from the pinned image without a
pull, exiting 0 only on a passing median with the container gone. The latency gate is
a disclosed selection of conditions whose honesty rests on the conditions in §6 —
above all that every attempt is preserved (F-3) and that a PASS is never read as
source12's doing (F-9) — and its margin is smaller than ENABLING.md states (F-2). No
P0, no P1.

This verdict means only that these exact bytes — `run_db-enabled.py`
`833c050edcaed9c4e336d71770b14562b99de6ae1fe14c1ebf0571a86d5281bf`,
`SELECTION-enabled.json`
`bd68aa8c5f1864df7e237e3303a9142ce8ad391b7e3c2b1fa48e24f3ed140778`, with
`launch-enabled.sh` `b493a67e…` and `latency_probe.py` `71511a80…` as the launch
instrument and `parent-480.py` `710499be…` as the lifecycle — may be invoked once,
by the accountable hand under the founder's live word, through `launch-enabled.sh`
with every gate passing at that moment and conditions C-1…C-7 held. It is not
readiness, not a run, not a PASS, and not a statement about source12's speed.

SAFE TO ENABLE
