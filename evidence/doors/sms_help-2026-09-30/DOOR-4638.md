*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# DOOR 4638 — independent R-S1.sms-help review

SAFE for the bounded ordinary-functional source change at `4aca85397f849981dc145c7d04ffad0ab2aa355d`, relative to `ac26388c7d8173a6d0942dbbfb351a58ace913b3`. This is an independent non-builder review, not a full oracle, CI, landing, deployment, restricted-writer-role, provider, or new security assessment. No blocking finding within that scope. The capability is not automatically GREEN and no test is self-admitted to E* by this report.

## Identity, authority and scope

DOOR 4638, Codex, assigned as GPT-6 Astra high by the brief; no sub-agents spawned. Report-only. T1, off-cliff fictional intake. I built none of this change and made no source edits, commits, pushes, PRs, merges, new worktrees, migrations, or grant changes. The prepared checkout was `~/.codex/worktrees/percard-sort-door/Libration AI Platform` (called `<review>` below). I switched only that clean checkout between the two existing commits explicitly named in the brief, and restored the final tip. I used `PYTHONDONTWRITEBYTECODE=1` and `SPINE_TEST_WORKER=4638` for all DB tests. Only `spine-intake-test-pg-4638` was used.

Read the entire dispatched brief and maker's ordered report, treating the maker's account as claims. Read START_HERE, Card/E2/E3, Codex adapter, relevant handoff walls/doctrine/door instructions, testing doctrine including its later corrections, capability-ledger header/state rules and the exact two named rows, and ruling 19. No vault, .env, sheets, DOSSIER, private founder/sealed lanes, or crucible answers read. No recursive exchange/evidence search, remote-state operation, session status, or full gate run.

Pin command output (initial clean checkout):

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```

Commands: `rg CARD_SHA256 3_Engineering.md`; `shasum -a 256 1_Vision.md`. The rg additionally prints uses/record references; the declaration above is its matching pin. Initial `git -C <review> status --short` printed nothing and `git -C <review> rev-parse HEAD` printed the final tip above. The laws bind; maker and checker remain separate.

## Source comparison and fixture follow-up

Full diff was read. `git -C <review> diff --numstat <base> <head>`:

```text
2	1	ARCHITECTURE_MAP.md
13	4	packages/spine/api/app.py
160	0	packages/spine/tests/test_sms_help.py
```

That is three paths: 175 additions and 5 deletions. No existing test file was changed. The architecture map change adds the new test filename and regenerates its file/glob counts; its regeneration check passes below. No frontend change is inferred from unrelated page code in app.py.

Existing history and parent relation, observed with `git -C <review> log --format='%H %P %s' <base>..<head>`:

```text
4aca85397f849981dc145c7d04ffad0ab2aa355d df88ac684f6e6de9f862e7069f24577d1b846d5d SMS HELP tests: clean up resources when fixture setup fails
df88ac684f6e6de9f862e7069f24577d1b846d5d 135bb251bb4976bee029180a64b95d7dd4baca6a SMS HELP: retain the keyword as a human intake card
135bb251bb4976bee029180a64b95d7dd4baca6a ac26388c7d8173a6d0942dbbfb351a58ace913b3 SMS HELP: witness reply without intake before the cure
```

The latest commit's entire diff is fixture cleanup only, 4 additions / 7 deletions in the new test module. It registers `stop_db` before startup and environment/client/connection cleanups immediately after acquisition; LIFO closes connection, client, environment, then DB. It removes the superseded tearDownClass. An in-memory AST source-segment comparison over `git show` of all three commits returned:

```text
Test methods byte-equal across red, cure and final: True
Product bytes cure-to-final equal: True
```

The four methods were enumerated from the AST, not a remembered count. No test deletion or assertion weakening occurred. Setup-failure cleanup was inspected, not separately fault-injected; normal cleanup was measured after the combined run.

## Functional judgment

Ruling 19 requires the carrier HELP reply AND a card marked as HELP for human reading. The change satisfies the bounded implementation of that requirement:

- `sms_inbound` retains the existing strip/upper recognition. INFO returns early, unchanged. STOP/START branches and synonyms are unchanged. HELP proceeds through the same `submit_report` as ordinary SMS, retaining the exact raw body. Its server-side provenance adds `sms_keyword: HELP`, retains source `member_sms`, relay chain, timestamp and endpoint-match fact, and keeps verification tier unverified for either match outcome.
- The route's `_conn` is autocommit and `submit_report` owns its transaction. Card/report/staging or overflow storage finishes before the HELP response. The route adds no catch converting errors into a success reply. The outage witness fails before a connection is acquired; post-connect write/commit failure propagation is source-inspected, not separately fault-injected by this door.
- `SMS_HELP_REPLY` bytes are unchanged, including the leading safety line. HELP response disposition changes from `help` to `admitted` or `queued`; this is an explicit API behavior change, using existing `SmsInboundOut` values, with the same three-field shape and false emergency_redirect. INFO remains `help`. A bounded source search in packages/spine and web/src found no product consumer requiring HELP disposition `help`; this is not an external-client compatibility claim.
- `intake_report` copies and persists provenance and raw content, with the same provenance in report.received staging. The normal `/api/console/queue` reader exposes the raw HELP text, which itself identifies the keyword to a human. The explicit provenance marker is durable but is not a new visible badge or queue column. No actual human reading, new priority, response-time guarantee, or provider send is claimed.
- Real structural overflow retains HELP payload/marker/tier/relay fact, answers `queued`, and creates no immediate card. The test reads the backlog through the normal console endpoint, releases only the fixture's admission window using the existing configuration, then invokes real `drain_tick` and reads the eventual card through the normal endpoint. This is a real store/drain/reader witness, not a mocked successful drain. It proves eventual visibility when capacity is released; it does not prove a real elapsed scheduling deadline, permanent-flood progress, or the separate content-burst expiry timing. The unchanged damper branches preserve the same payload for both damping reasons by inspection.
- The normal human queue actually lowers its read to `spine_console_reader` through `_assume_reader`, within a fresh transaction. The writer fixture remains PostgreSQL superuser. Those are distinct claims.

No new substantive functional defect was found. Advisory precision: the pre-existing `sms_inbound` docstring still says STOP/HELP/START run FIRST; HELP now performs durable intake before returning. This is documentation debt, not evidence that the executable branch still short-circuits. No source edit was made to it.

## Independent committed red/green

These are existing-commit tests only; no new sabotage, probes, or rewritten test files.

Red control:

```text
git -C <review> switch --detach 135bb251bb4976bee029180a64b95d7dd4baca6a
HEAD is now at 135bb251 SMS HELP: witness reply without intake before the cure
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4638 python3 -m unittest packages.spine.tests.test_sms_help -v
```

The four methods executed. Immediate matched=True and matched=False subtests each failed with `AssertionError: 0 != 1 : HELP did not file exactly one report`. INFO passed. The injected outage failed with `AssertionError: 200 != 500`. Queued HELP failed because the actual disposition was `help` instead of `queued`, with the identical HELP reply text. The count is four failures across three methods (two immediate subtest failures plus outage plus queue), not four distinct failed methods.

```text
Ran 4 tests in 15.502s
FAILED (failures=4)
```

Process exit 1. Restored the final source before green:

```text
git -C <review> switch --detach 4aca85397f849981dc145c7d04ffad0ab2aa355d
HEAD is now at 4aca8539 SMS HELP tests: clean up resources when fixture setup fails
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4638 python3 -m unittest packages.spine.tests.test_sms_help -v
```

All four methods printed `ok`:

```text
test_HELP_files_a_marked_card_visible_to_human_intake ... ok
test_INFO_remains_reply_only ... ok
test_a_database_failure_is_not_a_successful_HELP_reply ... ok
test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it ... ok
Ran 4 tests in 15.523s
OK
```

Process exit 0. Final-tip interaction run, in one process:

```text
PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4638 python3 -m unittest packages.spine.tests.test_sms_help packages.spine.tests.test_sms_inbound packages.spine.tests.test_intake packages.spine.tests.test_intake_interstitial -v
Ran 37 tests in 60.618s
OK
```

Process exit 0. All methods printed `ok`; this includes the new four, existing consent and malformed-input behaviors, ordinary inbound admission/provenance, tripwire/safety-line witnesses, real intake transaction/storage witnesses, and interstitial/breaker witnesses. No skips reported. These are compatibility results, not a newly commissioned security assessment.

Machine-readable module evidence at source `4aca85397f849981dc145c7d04ffad0ab2aa355d`:

- packages.spine.tests.test_sms_help — GREEN, focused run and combined run.
- packages.spine.tests.test_sms_inbound — GREEN, combined run.
- packages.spine.tests.test_intake — GREEN, combined run.
- packages.spine.tests.test_intake_interstitial — GREEN, combined run.

`python3 --version` printed `Python 3.14.3`. All test processes emitted the existing Starlette/httpx deprecation warning; no dependency was changed. Test runner durations are independent observed harness times, not total agent time.

## Deterministic checks and final state

`PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check`, exit 0:

```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

`PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head 4aca85397f849981dc145c7d04ffad0ab2aa355d`, exit 0:

```text
check_landing: base ac26388c7d81  head 4aca85397f84  3 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
  · 4aca853 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
  · df88ac6 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
  · 135bb25 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 175 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

`git -C <review> diff --check <base> <head>` printed nothing. After the tests, `git -C <review> status --porcelain=v1` printed nothing; `git -C <review> rev-parse HEAD` printed `4aca85397f849981dc145c7d04ffad0ab2aa355d`.

Before testing and after the full combined run, `docker ps -a --filter 'name=^/spine-intake-test-pg-4638$' --format '{{.Names}}'` exited 0 with empty output. The fixture cleaned the assigned container itself; no manual stop helper or other container operation was needed. The first sandboxed Docker query had been permission-denied; an approved escalation allowed the exact assigned-container query and the requested runs. It was a filesystem sandbox boundary, not an automatic approval rejection or test failure.

## Test doctrine judgment and proposed record delta

The new tests are not in the doctrine's named E*. Merely running them green does not admit them. No whole-E* sabotage run was done, and no formal SIGNAL, REDUNDANT, KEEP/FOLD/DELETE disposition is claimed. The historical red proves the original omission and its related observed behaviors, not one sabotage per assertion class or S2. Preserve all existing tests and evidence.

Propose a dated admission for the following exact names, subject to the parent's normal records ceremony:

1. `packages/spine/tests/test_sms_help.py::SmsHelp::test_HELP_files_a_marked_card_visible_to_human_intake` — public POST to durable record, then normal GET queue artifact; matched and unmatched variants with exact raw text and provenance assertions.
2. `packages/spine/tests/test_sms_help.py::SmsHelp::test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it` — public POST to queued artifact and normal backlog reader, real worker drain after fixture headroom release, then the eventual normal GET card artifact. State the configuration and writer-role limits beside admission.
3. `packages/spine/tests/test_sms_help.py::SmsHelp::test_a_database_failure_is_not_a_successful_HELP_reply` — public HTTP entry to refusal at the boundary under an injected connection failure. The mock produces failure only, never a fabricated success artifact. Its admission would cover that bounded failure/refusal, not all possible database failure timings.

For `packages/spine/tests/test_sms_help.py::SmsHelp::test_INFO_remains_reply_only`, retain it as the bounded compatibility regression and do not recommend E* admission on the present evidence. It verifies successful reply bytes plus absence of report/overflow by fixture SQL; it does not read an artifact through the product's own reader or end in the refusal artifact named by §2. This conservative admission judgment does not authorize deletion or allege the witness lacks signal.

Proposed narrow `R-S1.sms-help` delta: retain historical no-card evidence and append this source lineage, the independent red/green record, mechanism `packages.spine.api.app::sms_inbound; route:POST /webhooks/sms/inbound; route:GET /api/console/queue; packages.spine.intake.worker::drain_tick`, and the witnesses above. Explicitly disclose the HELP disposition change, durable keyword/raw-body visibility, normal damping and queued eventual-card limit. At this unlanded point keep RED with a doored-but-not-landed note. If source lands before explicit E* admission/tracked door evidence, AMBER is the appropriate intermediate state with the missing conditions named. Only after the parent's gate/landing/admission/records checks may the bounded row earn GREEN; this report does not set it.

`R-S1.overflow-delete` remains RED, separate and unchanged. Static reinspection confirms migration `0116_the_role_that_rls_binds.sql` grants SELECT/INSERT/UPDATE, not DELETE, on spine tables; DELETE is allowed on intake_meta. `test_access_matrix` still demands DELETE false on spine.*. Damper `_drain_locked` still deletes spine.intake_overflow. The current fixture's superuser writes and the console's reduced reader do not demonstrate safe operation under spine_app. No role-swap run, schema cure, grant change, or claim that reports cannot be lost under that swap was made here.

## Limits, corrections, clocks, and hand-back

Could not verify within this assignment: whole oracle/CI, whole-E* sabotage classification, actual E* admission, setup-failure cleanup by runtime injection, post-connect storage-failure injection, restricted-writer role swap, content-burst expiry/real elapsed worker scheduling, external API consumers, provider delivery, real human reading, production behavior. None is silently promoted to verified.

Minor review-navigation corrections: an initial query of fix_plan found neither row ID, so I asked the parent for exact authorized ledger/doctrine paths and used those; no broad exchange/evidence search followed. Two guessed source filenames (`packages/spine/intake/store.py`, `db/migrations/0116_spine_app_role.sql`) did not exist; I corrected them from the damper import and a narrowly scoped migration filename listing, then inspected the actual files. A console-api search showed the normal queue route is in app.py; I inspected that actual handler and queue reader. These failed lookups made no changes. Some oversized read outputs were truncated; relevant doctrine, ledger rules, code branches and final assertions were re-read in bounded ranges rather than treating truncation as full evidence.

Observed UTC clock readings: `2026-09-27T22:25:00Z` during orientation and `2026-09-27T22:28:07Z` just before final combined-run completion. Neither is an exact total-task boundary. The independent test durations are 15.502s red, 15.523s focused green, and 60.618s combined green. Token usage and monetary cost are unavailable, never zero or estimated.

Explicit stop: independent bounded review complete; checkout restored and clean, assigned DB container absent. Parent owns any further records, E* admission, full gate/CI, and landing decision. No further door action is armed without a new hand-back.


## DOOR 4638 follow-up — docstring advisory closed, 2026-09-27T22:33:58Z observation

SAFE for revised source tip `8ea5a6f808ef42f62c34a4b4e9053f964b1a0c9c` relative to original base `ac26388c7d8173a6d0942dbbfb351a58ace913b3`, within the same bounded ordinary-functional review scope. This append supersedes only the stale-docstring advisory and the reviewed final-tip identity; all earlier evidence remains intact. Every other qualification, proposed admission distinction, and separate R-S1.overflow-delete debt remains as recorded above.

The parent authored the follow-up; I built none of it. Report-only, T1 off-cliff, fictional scope, no agents spawned. I inspected the actual diff in the same assigned checkout, whose initial `git -C <review> rev-parse HEAD` printed the revised tip and whose `git -C <review> status --porcelain=v1` printed nothing. No source edit, checkout switch, remote operation, session status, or database operation was made in this follow-up.

`git -C <review> diff 4aca85397f849981dc145c7d04ffad0ab2aa355d 8ea5a6f808ef42f62c34a4b4e9053f964b1a0c9c` contains only the sms_inbound docstring correction. It replaces STOP/HELP/START with STOP/START in the early-consent sentence and adds that INFO is reply-only and HELP takes the damped path, retaining the keyword, before replying after durable admission or queueing. That now describes the executable behavior reviewed above. No promise, reply constant, handler statement, signature, import, test, or fixture changed in this follow-up.

Follow-up numstat:

```text
5       1       packages/spine/api/app.py
```

Full original-base-to-revised-tip numstat:

```text
2       1       ARCHITECTURE_MAP.md
18      5       packages/spine/api/app.py
160     0       packages/spine/tests/test_sms_help.py
```

The full unit is three paths, 180 additions and 6 deletions (2+18+160 additions, 1+5+0 deletions). The new commit does not change tests or the architecture map.

Independent executable comparison: a `PYTHONDONTWRITEBYTECODE=1 python3` in-memory script obtained app.py from both exact commits using `git -C <review> show <sha>:packages/spine/api/app.py`, parsed each with `ast.parse`, removed only leading string-expression docstrings from Module/ClassDef/FunctionDef/AsyncFunctionDef bodies, and compared `ast.dump(..., include_attributes=False)`. The script asserted equality and exited 0:

```text
Executable AST equal after stripping only docstrings: True
```

This is an independent reproduction, not reliance on the parent's AST claim. Combined with the complete one-file diff, it establishes unchanged executable syntax and unchanged test bytes. No new functional test run was justified or performed: the 4-test focused and 37-test combined green runs above belong to `4aca85397f849981dc145c7d04ffad0ab2aa355d`; their functional evidence carries through this inspected documentation-only delta. This is not a claim those commands were rerun at the revised tip. Full gate/CI remain the parent's work.

`git -C <review> diff --check ac26388c7d8173a6d0942dbbfb351a58ace913b3 8ea5a6f808ef42f62c34a4b4e9053f964b1a0c9c` exited 0 with empty output.

`PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head 8ea5a6f808ef42f62c34a4b4e9053f964b1a0c9c` exited 0:

```text
check_landing: base ac26388c7d81  head 8ea5a6f808ef  4 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 4 commit(s), parsed by `git interpret-trailers --parse`
  · 8ea5a6f declares: unattended · rulings 19 89 99 100 · source preparation; independent fo
  · 4aca853 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
  · df88ac6 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
  · 135bb25 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 180 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

No new blocking or advisory finding. No new security assessment. Actual clock command `date -u '+%Y-%m-%dT%H:%M:%SZ'` printed `2026-09-27T22:33:58Z` during this review; this is an observation, not a measured total duration. Token usage and cost are unavailable, not zero. Explicit stop: bounded follow-up review complete; parent owns the remaining gate/CI, records/admission and landing ceremony. No further door action is armed without a new hand-back.
