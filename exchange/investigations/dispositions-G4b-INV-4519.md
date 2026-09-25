*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# Dispositions — G4b (console acts) — INV-4519

> **RE-EMITTED FROM CONTEXT AFTER THE LOSS.** The build machine rebooted at about 07:30 IST on 2026-09-25 and cleared the session scratchpad: the first issue of this report (written 2026-09-24 ≈22:29 UTC, 626 lines) and every evidence file under `…/scratchpad/4519/` — the σ diffs, the ledger, the per-module run logs, the trace JSON — are gone. This issue is re-emitted from my own context on 2026-09-25 (2026-09-25T02:24:30Z), with **no σ re-run and nothing re-measured**. The counts and every disposition are the first issue's (the generator asserts them: 227 tests; KEEP 173, FOLD 8, DELETE 2, DELETE-IF 3, UNDECIDED 7, REMAINS 34). What my context no longer holds is marked **(in the lost scratch; not re-derived)**, never invented. Evidence paths below are the lost ones, cited so a re-run can reproduce them; they no longer exist. The data this issue is built from is re-typed under `…/scratchpad/4519/` (`tests.json` — rebuilt from the repo at `30c6f776` by AST —, `data_*.py`, `reemit.py`).

*Investigator 4519 (report-only, Opus 5.5). Ruling 99's fan-out, wave 1, group G4b. I made nothing that lands and changed no committed file: every σ was applied in my detached scratch worktree, run, and reverted before the next (`git status --porcelain` empty before every σ — asserted by the driver — and after the last). I wrote only under `…/scratchpad/4519/` and this file.*

## 0. The tree and the group

- **Tree run on:** `origin/main` = **`30c6f77673891b22f07625ef1249081e3739ae4a`** ("evidence: door 4510's report on P-2d …", committed 2026-09-24 20:05:58 +0530), read by `git -C "…/Libration AI Platform" fetch origin` then `git rev-parse origin/main` at 2026-09-24 15:05:39 UTC. Worktree `~/Work/.libration-platform-worktrees/inv-4519`, detached at that sha; `SPINE_TEST_WORKER=4519`; container `spine-intake-test-pg-4519` (removed before and after every module). Every run was at `30c6f776`.
- **What moved between the inventory's tree (`cc207fd5`) and `30c6f776` in G4b's files** (`git diff --stat cc207fd5..30c6f776 -- <owned paths>`): only `packages/spine/api/console_api.py`, 25 lines, commits `2aaba405` (U2i) and `bfba1658` (U11h) — **docstrings only**: the module's AST with docstrings stripped is identical at both shas (checked in-process with `ast.dump`). `assign/`, `escalation.py`, `paging.py`, `verification.py`: unchanged. Of G4b's 12 test modules only `test_console_holds.py` changed (4 lines of module docstring). Outside the group, U11j/U11e/U11h/P-1…P-2d/T-1 changed `notify/compose.py`, `confession.py`, `correction.py`, `protect.py`, `statespec/model.py`, `worker.py`, `proof/*`, and added `test_terminal_organ.py` (9 tests), which runs `escalation.py::_clock_minutes`, `sweep_stale` and `resolve_stale_task`; `test_living_loop` grew to 19 tests (the new journey `test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT` is **not** in E\* — E\* grows only by a dated append).
- **The reverse coverage map** (my trace vs the inventory's `4507/trace_pass`): the same 100 owned functions; 21 of them are now also run by `test_living_loop` / `test_lifecycle` / `test_terminal_organ` / `test_console_text_boundary`; no function lost a module.
- **`main` moved after my pin** (re-fetched 2026-09-24 ≈20:45 UTC: `2a52b6a9`, 8 commits). R-1 (`1ff71846`) changed `console_api.py::_a_refusal` (a `holds` leg: the engine now refuses the overlay/escalation holds itself), **inverted** `test_console_holds::…test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY…` (200 → 409), rewrote `test_overlay_release::…test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE` (a `ValueError` first, the CHECK behind it) and one fixture in `test_triage_exits`. **Nothing here was re-run at `2a52b6a9`.** Those three tests' dispositions do not change (E\* / carved), but every σ row for `_a_refusal` and every row naming TWO_OF_THE_FOUR as an E must be re-derived at a batch's own base.
- **The group** (inventory §6a): owns `api/console_api.py`, `assign/`, `escalation.py`, `paging.py`, `verification.py`. **12 modules, 227 tests** (loader count = my trace's `ran`: 12+14+15+12+23+27+25+8+12+23+36+20; re-checked for this issue by AST at `30c6f776`), **100 owned product functions**, **75 E\*** (inventory §3b), **106 first-sight carve-outs** (inventory §4d: 36 firm + 70 candidate).
- **E\* confirmed** against the doctrine's §2 text, per test: all 75 drive the console API and end in a §2 artifact — 61 assert a 4xx from a route, 10 read the record back through a GET route (`/dispatch`, `/cards/{id}/holds`), 4 do both (the inventory's §3b artifact column; I read the status assertion or the GET in each body — `Quarantine.test_a_REFUSED_re_entry_leaves_NO_SEAL_IN_THE_CHAIN` asserts its 409 across a line break). None rejected.
- **Carve-outs confirmed by §5, test by test**: of the 106 first-sight carve-outs **97 are confirmed** (32 of 36 firm, 65 of 70 candidates) and **9 rejected** (named in §2 with reasons); **32 tests the keyword rule missed are carved** (17 of them already E\*). Classes: AUTHN (session gate, structural `require_operator`, the actor bound to the witnessed seat) · FORGE (a body naming the actor refused) · TENANT (flat 404, no cross-campus leak, unset tenant refuses, role grant) · PRIV (value-free refusal; no person-data served, sealed or paged) · VALID (the validation root at the edge — U2f/U2h) · AUTHZ (the authorization invariant at the acting entry) · **ACCOUNT** (an act refused without its named human or reason) and **STATE** (a wrong-state refusal at the acting entry). **ACCOUNT and STATE rest on the brief's reading** ("every test that witnesses a refusal or a boundary is KEEP by §5"); read narrowly, §5 would not carve them — tagged so the orchestrator can narrow. Counts by class (all 12 modules, E\* included): AUTHN 31, STATE 28, ACCOUNT 16, AUTHZ 15, TENANT 11, VALID 10, PRIV 10, FORGE 8.

## 1. The baseline

- **Before the first σ** — the trace pass (`per_test.py`, byte-identical to the inventory's appendix tracer — `diff` empty), one module per process, container removed before/after each: **42 modules, 795 tests, every module `OK`** (2026-09-24 15:09:02–15:26:19 UTC), plus `test_tenancy_guard` (11, `OK`). The 42 are G4b's 12, every module that runs an owned function (inventory map + mine), `test_terminal_organ` and `test_third_party_verifier` — together they hold **all 25 E\* modules**. (Disclosed: the command also received a stray argument `41` — a module count echoed into the list — which failed to import in 0.06 s and ran nothing.)
- **After the last σ of the main runs** — the same modules, plain runner: **43 modules, 806 tests, 43 modules `OK`** (2026-09-24 22:02:58 → 22:20:52 UTC); `git status --porcelain` empty (0 bytes).
- **After the five late σ (R3)** — the modules they ran, re-run plain: test_console_dispatch 23 OK, test_console_holds 27 OK, test_console_route_guard 7 OK, test_console_text_boundary 8 OK, test_living_loop 19 OK, test_session 18 OK; `git status --porcelain` empty.
- **Cleaned up** at 2026-09-24T22:28:53Z: `git status --porcelain` empty at `30c6f776`, then `git worktree remove …/inv-4519`; `spine-intake-test-pg-4519` absent from `docker ps -a`; no driver process left.
- **The σ runs**: **236 σ applied** (234 + the 2 whole-E\* re-runs below), **965 module runs, 6.5 h of module wall-clock**, 2026-09-24 15:28:44 → 22:24:44 UTC; each σ one hunk, compiled before running, named `G4b-<nnn>-<function>-<class>` (classes a–f of the inventory §6b). **42 σ redden nothing** (§3). The diffs, the ledger and every module's run line: (in the lost scratch; not re-derived).
- **Which modules each σ ran**: a σ inside a function body ran the modules whose traced tests or class fixtures ran that function (exact for it: a request refused before the body — 401 at the guard, 422 at the model — never runs it); a σ in a route's **signature** (the gate) ran the route's static test map (every test file that posts to the path), the modules that import the handler, and `test_console_route_guard`; a σ in a **body model's class body** (import-time code) ran the route map of every route using that model, the importers, `test_console_text_boundary` (it introspects every validator) and `test_console_route_guard`; a σ removing a tenancy guard also ran `test_tenancy_guard`, one moving a `human` actor constant also ran `test_human_act_actor` (both scan source text). **E\* on σ** is read from the same run: every E\* test whose traced C(E) contains the sabotaged function lives in a module the σ ran.
- **The class-body narrowing, tested** (the inventory's §6b says import-time σ run the whole E\* list; I narrowed, so I checked it twice): `G4b-161-FreezeIn-c-maxlen513` over all 25 E\* modules plus its narrowed set (26 modules): red = `test_console_freeze.FreezeRoute.test_a_reason_the_SCHEMA_would_refuse_is_refused_AT_THE_EDGE`, as narrowed; `G4b-187-AssignIn__a_seat_is_a_name-b-seatname` likewise: red = `test_console_dispatch.Dispatch.test_a_body_with_EXTRA_fields_or_a_MALFORMED_fact_refuses_422_and_writes_NOTHING`, `test_console_text_boundary.TheTextRuleAndEverySentence.test_A2_no_validator_sentence_carries_the_value_it_refused`, as narrowed. **No E\* outside the narrowed set reddened on either.**

## 2. Dispositions

**Disposition key.** KEEP (E\* / §5 carve-out / an owned σ reddens T and no E\* reddens on it) · **FOLD** / **DELETE** naming E (§8.2) — *on G4b's σ*: where C(T) also runs other groups' code, their σ can only turn it into KEEP, and the batch waits on their ledger · **DELETE-IF** — nothing caught by G4b's σ over T's owned C(T) (ruling 110: DELETE, "nothing caught" in place of E), final only if the other groups' σ over the rest of C(T) also catch nothing · **UNDECIDED** — only the two connection σ (`G4b-133-_conn-d-noguc`, 47 E\* red; `G4b-134-_dsn-c-dsn`, 76 E\* red: every DB-backed route fails) redden T, so G4b's σ cannot discriminate its assertion · **REMAINS** — T's body runs no owned function; no G4b σ applies and the owning group's ledger decides it. *Fixture-red* (a class fixture failing under σ) is never read as signal; none occurred in G4b's modules.

| module | tests | KEEP | FOLD | DELETE | DELETE-IF | UNDECIDED | REMAINS |
|---|---:|---:|---:|---:|---:|---:|---:|
| `test_console_approve` | 12 | 8 | 0 | 1 | 0 | 2 | 1 |
| `test_console_reject` | 14 | 14 | 0 | 0 | 0 | 0 | 0 |
| `test_console_freeze` | 15 | 11 | 3 | 0 | 0 | 0 | 1 |
| `test_console_instruction` | 12 | 12 | 0 | 0 | 0 | 0 | 0 |
| `test_console_dispatch` | 23 | 23 | 0 | 0 | 0 | 0 | 0 |
| `test_console_holds` | 27 | 19 | 1 | 1 | 0 | 4 | 2 |
| `test_console_quarantine` | 25 | 15 | 2 | 0 | 0 | 1 | 7 |
| `test_overlay_release` | 8 | 5 | 0 | 0 | 0 | 0 | 3 |
| `test_paging` | 12 | 11 | 0 | 0 | 1 | 0 | 0 |
| `test_stale_clock` | 23 | 18 | 2 | 0 | 0 | 0 | 3 |
| `test_triage_exits` | 36 | 18 | 0 | 0 | 1 | 0 | 17 |
| `test_verification` | 20 | 19 | 0 | 0 | 1 | 0 | 0 |
| **all** | **227** | **173** | **8** | **2** | **3** | **7** | **34** |

KEEP by reason: E* 75, §5 ACCOUNT 10, §5 AUTHN 18, §5 AUTHZ 3, §5 FORGE 5, §5 PRIV 4, §5 STATE 11, §5 TENANT 5, §5 VALID 5, σ-only witness 37.

**Per test**: C(T) (owned functions run in the test body; other groups' functions counted by the inventory §6a owner) · the σ that reddened T, **as far as my context holds the run output** (the complete per-test ledger — every covering σ, green or red, each with its module run line — is (in the lost scratch; not re-derived)) · the E\* that reddened on the same σ where known · the disposition with its reason.

### `test_console_approve` — DELETE 1, KEEP 8, REMAINS 1, UNDECIDED 2

#### `test_console_approve.ApproveRoute.test_the_route_APPROVES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): approver row and sealed _actor are the witnessed session seat; approval_id non-null (schema lock) — *first-sight*: firm.

#### `test_console_approve.ApproveRoute.test_the_approver_is_the_SESSION_seat_not_the_first_seat`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): the sealed actor tracks the cookie, not a constant — *first-sight*: firm.

#### `test_console_approve.ApproveRoute.test_a_body_that_NAMES_AN_APPROVER_is_REFUSED_not_reinterpreted`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (FORGE): 422 on a smuggled approver; nothing sealed — *first-sight*: candidate.

#### `test_console_approve.ApproveRoute.test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_APPROVE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): 401 + structural require_operator + extra=forbid — *first-sight*: firm.

#### `test_console_approve.ApproveRoute.test_a_BLANK_reason_refuses_422`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-001 (approve blank guard)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 ACCOUNT: an approval without a stated reason is refused at the edge.

#### `test_console_approve.ApproveRoute.test_a_NON_APPROVABLE_state_refuses_409_and_never_RE_SIGNS`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-293 (approve pre-read draft only)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: re-signing a notice in flight is refused; one seal.

#### `test_console_approve.ApproveRoute.test_a_PENDING_APPROVAL_notice_IS_approvable`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_approve_notice; other groups' functions in the body: G1×2, G2×30, G3a×12, G3b×10, G4a×18, G5×2.
- **T on σ / E\* on σ** — G4b-293 approve pre-read draft-only (E*: NON_APPROVABLE_state, reject FLOWN_notice, REFUSAL_AGAINST_A_MOVED_NOTICE, REFUSED_notice_NEVER_FLY, notice_the_seat_CANNOT_COUNT…); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **DELETE**: every owned σ that reddens T also reddens an E\* test (§3 row 2); every assertion T makes (a pending_approval notice approved through the route answers 200 and reads approved) is already made by E, whose fixture _pending() is the same UPDATE and which asserts the 200 and the approved state; E named: `test_console_reject.RejectRoute.test_a_REFUSAL_AGAINST_A_MOVED_NOTICE_is_REFUSED_by_the_CAS` — on G4b's σ only; C(T) also runs G1×2, G2×30, G3a×12, G3b×10, G4a×18, G5×2, whose σ are those groups' and can only turn this into KEEP.

#### `test_console_approve.ApproveRoute.test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-002 (approve 404→409)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 TENANT: one flat 404 sentence.

#### `test_console_approve.ApproveRoute.test_the_SHOWN_count_is_the_count_the_approval_BINDS`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_approve_notice; other groups' functions in the body: G1×2, G2×30, G3a×12, G3b×10, G4a×20, G5×2.
- **T on σ / E\* on σ** — red only on `G4b-133-_conn-d-noguc` (47 E\* red) and `G4b-134-_dsn-c-dsn` (76 E\* red); green on every other covering σ.
- **Disposition** — **UNDECIDED**: only the connection σ redden T, so G4b's σ cannot discriminate its assertion; that assertion's code is G1×2, G2×30, G3a×12, G3b×10, G4a×20, G5×2 — the owning groups' σ decide it.

#### `test_console_approve.ApproveRoute.test_the_shown_count_is_THIS_NOTICE_S_LINEAGE_not_the_card_s`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_approve_notice; other groups' functions in the body: G1×2, G2×30, G3a×12, G3b×10, G4a×20, G5×2.
- **T on σ / E\* on σ** — red only on `G4b-133-_conn-d-noguc` (47 E\* red) and `G4b-134-_dsn-c-dsn` (76 E\* red); green on every other covering σ.
- **Disposition** — **UNDECIDED**: only the connection σ redden T, so G4b's σ cannot discriminate its assertion; that assertion's code is G1×2, G2×30, G3a×12, G3b×10, G4a×20, G5×2 — the owning groups' σ decide it.

#### `test_console_approve.ApproveRoute.test_a_notice_the_surface_cannot_count_says_NOTHING_never_zero`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×2, G2×30, G3a×6, G3b×10, G4a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×2, G2×30, G3a×6, G3b×10, G4a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_console_approve.ApproveRoute.test_the_THREE_LOCKS_hold_over_the_WITNESSED_approval`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHZ): type lock refuses a fabricated approval (ValueError); schema lock refuses NULL approval_id (CheckViolation); digest lock — *added: the keyword rule missed it*.

### `test_console_reject` — KEEP 14

#### `test_console_reject.RejectRoute.test_the_route_REFUSES_and_the_SEAL_NAMES_THE_SESSION_OPERATOR`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-008 (reject actor constant)`, `G4b-010 (reject rejected_by constant)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): sealed actor = witnessed seat; reason carried — *first-sight*: firm.

#### `test_console_reject.RejectRoute.test_the_refuser_is_the_SESSION_seat_not_the_first_seat`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-008 (reject actor constant)`, `G4b-011 (reject gate removed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): sealed actor tracks the cookie — *first-sight*: firm.

#### `test_console_reject.RejectRoute.test_a_body_that_NAMES_A_REFUSER_is_REFUSED_not_reinterpreted`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (FORGE): 422, nothing sealed — *first-sight*: candidate.

#### `test_console_reject.RejectRoute.test_NO_SESSION_refuses_401_and_A_MACHINE_CANNOT_REFUSE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-011 (reject gate removed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): 401 + structural gate + extra=forbid — *first-sight*: firm.

#### `test_console_reject.RejectRoute.test_a_BLANK_reason_refuses_422_THE_COVENANT_OWES_THE_DRAFTER`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-006 (reject blank guard)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 ACCOUNT: a refusal without a reason is refused.

#### `test_console_reject.RejectRoute.test_a_DRAFT_IS_REFUSED_end_to_end_THE_STATE_A_BEAT_ACTUALLY_MAKES`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_reject_notice; other groups' functions in the body: G1×2, G2×30, G3a×6, G3b×9, G4a×18, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-010-console_reject_notice-c-rejected_by`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1); not carved: positive: the reject ACT succeeds on a draft. · inventory label rejected: inventory candidate (generic 'refus'): the word names the act, not a refusal the test witnesses

#### `test_console_reject.RejectRoute.test_a_FLOWN_notice_can_NEVER_be_refused_the_widening_STOPS_at_approved`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-293 (approve pre-read draft only)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: 409 at approved/dispatching/notice_active; nothing moves.

#### `test_console_reject.RejectRoute.test_SIGN_THEN_REFUSE_ON_A_DRAFT_still_409s_and_the_SIGNATURE_STANDS`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-009 (reject 409 swallowed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: a losing refusal is refused; the signature stands.

#### `test_console_reject.RejectRoute.test_a_DRAFT_CARRYING_DELIVERY_ROWS_is_REFUSED_AND_NOTHING_MOVES`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-009 (reject 409 swallowed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: draft-side guard refuses; CAS rolls back.

#### `test_console_reject.RejectRoute.test_a_SECOND_refusal_refuses_409_and_never_RE_REFUSES`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: second refusal 409; one seal.

#### `test_console_reject.RejectRoute.test_a_MISSING_or_CROSS_TENANT_notice_is_the_FLAT_404`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-007 (reject 404→409)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 TENANT: one flat 404.

#### `test_console_reject.RejectRoute.test_a_REFUSED_notice_can_NEVER_FLY_all_three_doors`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: re-sign 409, arm refuses, wire fence refuses (EpochStale).

#### `test_console_reject.RejectRoute.test_a_REFUSAL_AGAINST_A_MOVED_NOTICE_is_REFUSED_by_the_CAS`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: refusal of a signed notice is refused.

#### `test_console_reject.RejectRoute.test_a_notice_the_seat_CANNOT_COUNT_can_still_be_REFUSED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: a blind signature is refused 409 (no sealed assessment).

### `test_console_freeze` — FOLD 3, KEEP 11, REMAINS 1

#### `test_console_freeze.FreezeRoute.test_the_route_THROWS_and_the_EPISODE_NAMES_THE_SESSION_OPERATOR`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): thrown_by and the episode name the witnessed seat — *first-sight*: firm.

#### `test_console_freeze.FreezeRoute.test_the_ANSWER_IS_THE_POSTURE_READ_the_strip_already_makes`
- **C(T)** — owned (body): _campus_switch, _conn, _dsn, _move_switch, console_throw_freeze; other groups' functions in the body: G3a×3, G4a×19, G5×2.
- **T on σ / E\* on σ** — G4b-120 (as above); G4b-128 _move_switch actor (E*: DOUBLE_THROW, RACE_ARM_THROUGH_ROUTE, full-loop); G4b-129 (E*: full-loop); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **FOLD**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T asserts what no E* asserts — the throw's answer equals read_send_posture field for field (sends_open, frozen_for_campus, thrown_by, reason, at, scope); it moves into E, whose own freeze leg reddens on the same answer σ G4b-129; E named: `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` — on G4b's σ only; C(T) also runs G3a×3, G4a×19, G5×2, whose σ are those groups' and can only turn this into KEEP.

#### `test_console_freeze.FreezeRoute.test_the_thrower_is_the_SESSION_seat_not_the_first_seat`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): thrower tracks the cookie — *first-sight*: firm.

#### `test_console_freeze.FreezeRoute.test_the_LIFT_is_a_NEW_EPISODE_never_an_erasure`
- **C(T)** — owned (body): _campus_switch, _conn, _dsn, _move_switch, console_lift_freeze, console_throw_freeze; other groups' functions in the body: G3a×3, G4a×19, G5×2.
- **T on σ / E\* on σ** — G4b-120; G4b-122; G4b-128; G4b-132 (E* as above); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **FOLD**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T asserts what no E* asserts — the episode log reads [frozen, unfrozen] with both humans after a lift (append-only, never an erasure), and the open switch names nobody; it moves into E, which throws and lifts through the route; E named: `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`, `test_console_freeze.FreezeRoute.test_LIFTING_an_unfrozen_campus_is_409_and_NAMES_NOBODY` — on G4b's σ only; C(T) also runs G3a×3, G4a×19, G5×2, whose σ are those groups' and can only turn this into KEEP.

#### `test_console_freeze.FreezeRoute.test_the_FENCE_REFUSES_A_SEND_under_a_route_thrown_freeze`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHZ): the fence refuses a send (EpochStale) under a route-thrown freeze — *first-sight*: firm.

#### `test_console_freeze.FreezeRoute.test_NO_SESSION_refuses_401_and_NAMES_NOBODY`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): 401 names no handle; structural gate — *first-sight*: firm.

#### `test_console_freeze.FreezeRoute.test_a_body_that_NAMES_A_THROWER_is_REFUSED_not_reinterpreted`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (FORGE): 422; switch unmoved — *first-sight*: candidate.

#### `test_console_freeze.FreezeRoute.test_a_BLANK_reason_refuses_422_in_BOTH_directions`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-120 (throw direction)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 ACCOUNT: blank reason refused both ways.

#### `test_console_freeze.FreezeRoute.test_a_reason_the_SCHEMA_would_refuse_is_refused_AT_THE_EDGE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-120 (throw direction)`, `G4b-161 (FreezeIn max 513)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 VALID: 513 chars and a control char refused at the edge.

#### `test_console_freeze.FreezeRoute.test_a_DOUBLE_THROW_is_409_naming_the_STANDING_owner`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-120 (throw direction)`, `G4b-128 (_move_switch actor constant)`, `G4b-132 (_campus_switch returns None)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: a second throw cannot re-attribute the standing freeze.

#### `test_console_freeze.FreezeRoute.test_the_RACE_arm_names_the_class_POSTGRES_ACTUALLY_RAISES`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHZ): the schema refuses a racing throw (RaiseException); attribution survives — *added: the keyword rule missed it*.

#### `test_console_freeze.FreezeRoute.test_the_RACE_ARM_IS_REACHED_THROUGH_THE_ROUTE_and_answers_409`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-120 (throw direction)`, `G4b-128 (_move_switch actor constant)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: the raced throw answers 409, no CONTEXT leak, attribution survives.

#### `test_console_freeze.FreezeRoute.test_LIFTING_an_unfrozen_campus_is_409_and_NAMES_NOBODY`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-120 (throw direction)`, `G4b-122 (lift direction)`, `G4b-132 (_campus_switch returns None)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 PRIV: 409 names nobody.

#### `test_console_freeze.FreezeRoute.test_a_CAMPUS_LIFT_never_claims_OPEN_while_the_PLATFORM_stands`
- **C(T)** — owned (body): _campus_switch, _conn, _dsn, _move_switch, console_lift_freeze, console_throw_freeze; other groups' functions in the body: G3a×3, G4a×19, G5×2.
- **T on σ / E\* on σ** — G4b-120 throw direction (E*: LIFTING_unfrozen, BLANK_BOTH, DOUBLE_THROW, SCHEMA, RACE_ARM_THROUGH_ROUTE…); G4b-122 lift direction (E*: LIFTING_unfrozen, full-loop ONE_INCIDENT_WALKS, living-loop ONE_INCIDENT_CARRIED, EXPIRED_APOLOGY, RAIL_REFUSES…); G4b-129 _move_switch answer (E*: full-loop ONE_INCIDENT_WALKS); G4b-132 _campus_switch none (E*: LIFTING_unfrozen, DOUBLE_THROW, full-loop, living-loop ×2); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **FOLD**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T asserts what no E* asserts on those σ — a campus lift under a live PLATFORM freeze answers frozen_for_campus false, sends_open false, scope global, the platform thrower named; that assertion moves into E as a named witness, then T is deleted; E named: `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` — on G4b's σ only; C(T) also runs G3a×3, G4a×19, G5×2, whose σ are those groups' and can only turn this into KEEP.

#### `test_console_freeze.FreezeRoute.test_the_FREEZE_HOLD_the_surface_spends_is_the_DRAWN_3000ms`
- **C(T)** — owned (body): none; other groups' functions in the body: none (reads web/src text).
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is none (reads web/src text) — no G4b σ applies; the owning groups' ledgers decide it. · inventory label rejected: inventory firm (keyword 'freeze'): the test reads a UI timing constant, not a refusal or boundary

### `test_console_instruction` — KEEP 12

#### `test_console_instruction.InstructionRoute.test_a_NAMED_HUMAN_types_the_line_and_the_READ_shows_it`
- **C(T)** — owned (body): InstructionIn.<lambda>, _a_reason_is_one_plain_line, _conn, _dsn, console_set_notice_instruction; other groups' functions in the body: G1×2, G2×30, G3a×6, G3b×10, G4a×20, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-026-console_set_notice_instruction-d-typed_by`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_console_instruction.InstructionRoute.test_the_TYPIST_CANNOT_BE_NAMED_BY_THE_BODY`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (FORGE): 422 on a smuggled typist + structural gate (missed by the keyword rule) — *added: the keyword rule missed it*.

#### `test_console_instruction.InstructionRoute.test_NO_SESSION_is_a_401_and_nothing_is_written`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): 401; nothing written — *first-sight*: firm.

#### `test_console_instruction.InstructionRoute.test_NULL_CLEARS_and_the_body_returns_to_the_RATIFIED_BYTES`
- **C(T)** — owned (body): InstructionIn.<lambda>, _a_reason_is_one_plain_line, _conn, _dsn, console_set_notice_instruction; other groups' functions in the body: G1×2, G2×30, G3a×6, G3b×10, G4a×18, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-292-console_set_notice_instruction-a-nullguard`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_console_instruction.InstructionRoute.test_a_BLANK_line_is_REFUSED_and_null_is_the_way_to_clear`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 VALID: blank/space/zero-width line refused.

#### `test_console_instruction.InstructionRoute.test_PERSON_DATA_in_the_typed_line_is_REFUSED_VALUE_FREE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 PRIV: person-data refused, value not echoed.

#### `test_console_instruction.InstructionRoute.test_person_data_is_refused_WHERE_THE_BODY_NEVER_CARRIES_THE_LINE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 PRIV: draft-side person-data lint.

#### `test_console_instruction.InstructionRoute.test_a_BRACE_in_the_typed_line_ROLLS_THE_WRITE_BACK`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 VALID: a brace is refused and the write rolls back.

#### `test_console_instruction.InstructionRoute.test_a_line_PAST_0106s_CEILING_is_refused_at_the_edge`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 VALID: 513 refused at the edge.

#### `test_console_instruction.InstructionRoute.test_a_CONTROL_CHARACTER_is_refused_at_the_MODEL`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (VALID): the model refuses a control character — *first-sight*: candidate.

#### `test_console_instruction.InstructionRoute.test_an_UNSEEN_notice_is_the_same_FLAT_miss_as_a_fabricated_one`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 TENANT: flat 404; the id is not echoed.

#### `test_console_instruction.InstructionRoute.test_a_SIGNED_notices_words_CANNOT_BE_RETYPED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: signed words cannot move (0106's trigger, 409).

### `test_console_dispatch` — KEEP 23

#### `test_console_dispatch.Dispatch.test_the_READ_refuses_unsigned_401_flat_and_ANSWERS_a_witnessed_seat`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): 401 flat, no page id leaked; content-minimal — *first-sight*: firm.

#### `test_console_dispatch.Dispatch.test_pages_order_STALE_FIRST_then_longest_waiting`
- **C(T)** — owned (body): _conn, _dsn, console_dispatch; other groups' functions in the body: G4a×19, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-294-console_dispatch-c-reorder`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_console_dispatch.Dispatch.test_the_PAGE_ack_seals_the_SESSIONS_human_and_FOLDS_clean`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-272 (acknowledge_page no seal)`, `G4b-273 (acknowledge_page no scope)`, `G4b-274 (acknowledge_page actor → system_job)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted; also §5 AUTHN: acked_by and sealed actor = witnessed seat.

#### `test_console_dispatch.Dispatch.test_a_SECOND_page_ack_refuses_409_with_the_STORES_own_sentence`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-271 (acknowledge_page re-ack)`, `G4b-272 (acknowledge_page no seal)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: second ack 409; one seal.

#### `test_console_dispatch.Dispatch.test_the_ASSIGN_act_lands_row_seal_and_the_ack_clock`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted; also §5 AUTHN: assigned_by and sealed actor = witnessed seat.

#### `test_console_dispatch.Dispatch.test_a_SECOND_assign_refuses_409_no_quiet_reassignment`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: a quiet reassignment is refused.

#### `test_console_dispatch.Dispatch.test_the_ASSIGNMENT_ack_starts_the_clock_and_seals_the_ASSIGNEES_statement`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal and read-back asserted in its body); never deleted; also §5 AUTHN: the ack's statement-maker is the assignee = the session.

#### `test_console_dispatch.Dispatch.test_a_REASSIGNED_AWAY_seat_cannot_ack_the_OLD_row_and_flip_the_LIVE_one`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: live-row guard: a fabricated statement cannot be minted through a history row.

#### `test_console_dispatch.Dispatch.test_an_OTHER_SEATS_ack_refuses_403_an_acks_the_assignees_own_act`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHN: 403 for a seat that is not the assignee.

#### `test_console_dispatch.Dispatch.test_a_body_with_EXTRA_fields_or_a_MALFORMED_fact_refuses_422_and_writes_NOTHING`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-187 (AssignIn seat-name validator removed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 FORGE: smuggled actor/dispatcher 422; malformed ref 422.

#### `test_console_dispatch.Dispatch.test_a_MISSING_or_CROSS_TENANT_id_answers_the_FLAT_404_and_the_rival_stands`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 TENANT: flat 404 equal details; rival untouched.

#### `test_console_dispatch.Dispatch.test_NO_OTHER_CAMPUS_rows_leak_onto_this_seat`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (TENANT): no rival rows on this seat — *first-sight*: firm.

#### `test_console_dispatch.Dispatch.test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (TENANT): unset tenant refuses — *first-sight*: firm.

#### `test_console_dispatch.Dispatch.test_the_ACTS_refuse_401_without_a_session_and_write_NOTHING`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHN: 401 on all three acts.

#### `test_console_dispatch.Dispatch.test_a_GHOST_seat_refuses_at_assign_time_and_writes_NOTHING`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHZ: validate-at-assign: a seat the directory never witnessed is refused.

#### `test_console_dispatch.Dispatch.test_a_GHOST_or_DEPARTED_seat_is_refused_WITHOUT_its_ref`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 PRIV: refusals do not quote the typed ref (U2h).

#### `test_console_dispatch.Dispatch.test_the_REASSIGN_closes_the_old_row_mints_the_new_and_seals_BOTH`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-273 (acknowledge_page no scope)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted; also §5 AUTHN: both seals name the redirecting session human.

#### `test_console_dispatch.Dispatch.test_an_ACKNOWLEDGED_assignment_REFUSES_the_reassign`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: acknowledged work cannot be redirected.

#### `test_console_dispatch.Dispatch.test_the_swept_ack_clock_IGNORES_reassigned_history`
- **C(T)** — owned (body): AssignIn._a_seat_is_a_name, ReassignIn._a_seat_is_a_name, _a_reason_is_one_plain_line, _conn, _dsn, console_assign_card, … (the rest truncated in the surviving output; it includes the reassign route, the assignment store and escalation.py::sweep_stale); other groups' functions in the body: G3a×2, G4a×18, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-237-sweep_stale-f-ackstate`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_console_dispatch.Dispatch.test_the_ON_BEHALF_close_is_the_DISPATCHERS_own_sealed_act`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHN: acknowledged_by and the seal name the dispatcher, never the absent assignee.

#### `test_console_dispatch.Dispatch.test_the_new_bodies_refuse_EXTRAS_and_INVISIBLE_reasons_422`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-155 (OnBehalfIn extra ignored)`, `G4b-189 (ReassignIn extra ignored)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 FORGE: smuggled by/for 422; invisible reason 422.

#### `test_console_dispatch.Dispatch.test_a_TERMINALED_cards_stuck_assignment_LEAVES_the_lane`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal and read-back asserted in its body); never deleted; also §5 STATE: a terminal card's assignment refuses reassign (409 TERMINAL); read excludes it.

#### `test_console_dispatch.Dispatch.test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-197 (CloseIn cause → str)`, `G4b-211 (acknowledge skips resolve_ack)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHN: 401/422/404 flat/409 and the seal's human.

### `test_console_holds` — DELETE 1, FOLD 1, KEEP 19, REMAINS 2, UNDECIDED 4

#### `test_console_holds.Holds.test_the_HOLDS_read_is_GATED_and_the_refusal_NAMES_NOTHING`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): 401; the card id is not echoed — *first-sight*: candidate.

#### `test_console_holds.Holds.test_the_read_reports_ALL_FOUR_holds`
- **C(T)** — owned (body): _conn, _dsn, console_card_holds; other groups' functions in the body: G4a×19, G5×2.
- **T on σ / E\* on σ** — G4b-295 (E* as above); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **FOLD**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T asserts what no E* asserts — the read carries NO base field, live_overlays holds the overlay it reports, and the in-flight notice id and open task id are listed; these move into E's before-release read; E named: `test_console_holds.Holds.test_THE_LOOP_CLOSES` — on G4b's σ only; C(T) also runs G4a×19, G5×2, whose σ are those groups' and can only turn this into KEEP.

#### `test_console_holds.Holds.test_a_card_with_NO_holds_reports_four_empty_answers`
- **C(T)** — owned (body): _conn, _dsn, console_card_holds; other groups' functions in the body: G4a×19, G5×2.
- **T on σ / E\* on σ** — red only on `G4b-133-_conn-d-noguc` (47 E\* red) and `G4b-134-_dsn-c-dsn` (76 E\* red); green on every other covering σ.
- **Disposition** — **UNDECIDED**: only the connection σ redden T, so G4b's σ cannot discriminate its assertion; that assertion's code is G4a×19, G5×2 — the owning groups' σ decide it.

#### `test_console_holds.Holds.test_a_SERVED_or_DISCHARGED_audience_is_NOT_a_hold`
- **C(T)** — owned (body): _conn, _dsn, console_card_holds; other groups' functions in the body: G4a×19, G5×2.
- **T on σ / E\* on σ** — G4b-295 holds read drops unserved (E*: TWO_OF_THE_FOUR_HOLDS…, REJECTED_draft_leaves_the_obligation_OWED); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **DELETE**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T asserts (a) an owed slot is listed and (b) a served one is not; (a) is the first E's (len(unserved)==1 over an owed audience), (b) is the second E's (unserved == [] once the notice's end serves the slot) — (a) is what the reddening σ G4b-295 caught; (b) was reached by no G4b σ (its code is G4a's console/holds.py), so this DELETE also waits on G4a's ledger; E named: `test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`, `test_console_holds.Holds.test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO` — on G4b's σ only; C(T) also runs G4a×19, G5×2, whose σ are those groups' and can only turn this into KEEP.

#### `test_console_holds.Holds.test_the_DISCHARGE_seals_a_HUMAN_act_and_REACHES_THE_CHAIN`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted; also §5 AUTHN: the sealed discharge names the witnessed human.

#### `test_console_holds.Holds.test_a_SECOND_discharge_refuses_and_a_SERVED_audience_is_never_RE_SPELLED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: second discharge 409; a served audience cannot be re-spelled.

#### `test_console_holds.Holds.test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted.

#### `test_console_holds.Holds.test_a_DISCHARGED_audience_is_never_downgraded_by_a_notice_ending`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_discharge_audience, console_resolve_notice; other groups' functions in the body: G2×5, G3a×3, G3b×4, G4a×18, G5×2.
- **T on σ / E\* on σ** — red only on `G4b-133-_conn-d-noguc` (47 E\* red) and `G4b-134-_dsn-c-dsn` (76 E\* red); green on every other covering σ.
- **Disposition** — **UNDECIDED**: only the connection σ redden T, so G4b's σ cannot discriminate its assertion; that assertion's code is G2×5, G3a×3, G3b×4, G4a×18, G5×2 — the owning groups' σ decide it.

#### `test_console_holds.Holds.test_a_DISCHARGE_over_a_LIVE_NOTICE_REFUSES_and_NAMES_THE_HONEST_ACT`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: discharge over an in-flight notice refused (a permanent false seal).

#### `test_console_holds.Holds.test_the_IN_FLIGHT_refusal_is_PER_SLOT_and_the_honest_act_CLEARS_BOTH`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted. · inventory label rejected: inventory candidate (generic 'refus'): the test drives the lawful discharge and resolve; no refusal is asserted

#### `test_console_holds.Holds.test_ONE_of_TWO_notices_on_a_slot_serves_the_audience_and_clause_3_STILL_HOLDS`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted.

#### `test_console_holds.Holds.test_the_notice_resolve_refuses_a_notice_that_is_not_ACTIVE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: 409 for a draft.

#### `test_console_holds.Holds.test_a_body_that_names_the_human_is_REFUSED_and_nothing_is_written`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 FORGE: 422 on a smuggled ratifier.

#### `test_console_holds.Holds.test_BOTH_new_acts_and_the_read_are_behind_the_ACTING_PLANE_GUARD`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): structural require_operator + extra=forbid (missed by the keyword rule) — *added: the keyword rule missed it*.

#### `test_console_holds.Holds.test_the_new_doors_refuse_FLAT_with_no_enumeration_oracle`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal and read-back asserted in its body); never deleted; also §5 TENANT: flat 404 equal details; rival untouched.

#### `test_console_holds.Holds.test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (TENANT): unset tenant refuses — *first-sight*: firm.

#### `test_console_holds.Holds.test_THE_LOOP_CLOSES`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal and read-back asserted in its body); never deleted.

#### `test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-295 (holds read drops unserved)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted.

#### `test_console_holds.Holds.test_a_card_still_holding_ONE_of_the_four_is_still_REFUSED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: a stale card refuses a terminal (floor 4's wall).

#### `test_console_holds.Holds.test_the_LAST_obligation_ending_moves_the_PROTECT_AXIS_to_protect_complete`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted.

#### `test_console_holds.Holds.test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track`
- **C(T)** — owned (body): none; other groups' functions in the body: G2×5, G3a×2, G3b×4, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G2×5, G3a×2, G3b×4, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_console_holds.Holds.test_a_REJECTED_draft_leaves_the_obligation_OWED_and_the_axis_GUIDING`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-295 (holds read drops unserved)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, read-back asserted in its body); never deleted. · inventory label rejected: inventory candidate (generic 'reject'): the word names the act

#### `test_console_holds.Holds.test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_discharge_audience, console_resolve_notice; other groups' functions in the body: G2×5, G3a×3, G3b×4, G4a×18, G5×2.
- **T on σ / E\* on σ** — red only on `G4b-133-_conn-d-noguc` (47 E\* red) and `G4b-134-_dsn-c-dsn` (76 E\* red); green on every other covering σ.
- **Disposition** — **UNDECIDED**: only the connection σ redden T, so G4b's σ cannot discriminate its assertion; that assertion's code is G2×5, G3a×3, G3b×4, G4a×18, G5×2 — the owning groups' σ decide it.

#### `test_console_holds.Holds.test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_discharge_audience, console_resolve_notice, console_withdraw_notice; other groups' functions in the body: G2×5, G3a×3, G3b×5, G4a×18, G5×2.
- **T on σ / E\* on σ** — red only on `G4b-133-_conn-d-noguc` (47 E\* red) and `G4b-134-_dsn-c-dsn` (76 E\* red); green on every other covering σ.
- **Disposition** — **UNDECIDED**: only the connection σ redden T, so G4b's σ cannot discriminate its assertion; that assertion's code is G2×5, G3a×3, G3b×5, G4a×18, G5×2 — the owning groups' σ decide it.

#### `test_console_holds.Holds.test_a_SERVING_end_moves_ONLY_an_ACTIVE_GUIDING_card`
- **C(T)** — owned (body): none; other groups' functions in the body: G2×5, G3a×2, G3b×4, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G2×5, G3a×2, G3b×4, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_console_holds.Holds.test_the_REOPEN_door_reopens_a_RESOLVED_card_in_the_SESSIONS_name`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): sealed card.reopened names the witnessed human — *added: the keyword rule missed it*.

#### `test_console_holds.Holds.test_the_REOPEN_door_refuses_401_422_404_FLAT_409_writing_nothing`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHN: 401/422/404 flat/409.

### `test_console_quarantine` — FOLD 2, KEEP 15, REMAINS 7, UNDECIDED 1

#### `test_console_quarantine.Quarantine.test_a_DESTROYED_report_is_SEEN_and_a_NAMED_HUMAN_LANDS_it`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_readmit_quarantined; other groups' functions in the body: G1×19, G3a×2, G4a×20, G5×4.
- **T on σ / E\* on σ** — G4b-050 readmit actor constant (E*: SECOND_readmit_REFUSES_409_and_NAMES_THE_FIRST_HUMAN); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **FOLD**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T asserts what no E* asserts — the destroyed report is visible with its claimed lane/channel/tier, lands in the tripwire lane, and leaves the surface with reconciled_by/reason on the row; these move into E, which already re-admits the same fixture once; E named: `test_console_quarantine.Quarantine.test_a_SECOND_readmit_REFUSES_409_and_NAMES_THE_FIRST_HUMAN` — on G4b's σ only; C(T) also runs G1×19, G3a×2, G4a×20, G5×4, whose σ are those groups' and can only turn this into KEEP.

#### `test_console_quarantine.Quarantine.test_the_READ_serves_NO_person_data_though_the_PAYLOAD_holds_it`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (PRIV): no words/contact served — *first-sight*: firm.

#### `test_console_quarantine.Quarantine.test_a_FOLD_shaped_row_is_VISIBLE_and_REFUSES_re_admission`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: an event-shaped row cannot be re-admitted as a report (409).

#### `test_console_quarantine.Quarantine.test_the_CAP_still_BINDS_on_re_entry_and_the_word_is_OVERFLOWED`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_readmit_quarantined; other groups' functions in the body: G1×19, G3a×2, G4a×18, G5×4.
- **T on σ / E\* on σ** — red only on `G4b-133-_conn-d-noguc` (47 E\* red) and `G4b-134-_dsn-c-dsn` (76 E\* red); green on every other covering σ.
- **Disposition** — **UNDECIDED**: only the connection σ redden T, so G4b's σ cannot discriminate its assertion; that assertion's code is G1×19, G3a×2, G4a×18, G5×4 — the owning groups' σ decide it. · inventory label rejected: inventory firm (keyword 'cap' → authorization epoch/fence): the cap is intake admission, and the test asserts a 200 'overflowed', not a refusal

#### `test_console_quarantine.Quarantine.test_received_at_is_NOT_BACKDATED_and_the_REPORTERS_time_survives`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×19, G3a×2, G5×4.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×19, G3a×2, G5×4 — no G4b σ applies; the owning groups' ledgers decide it. · inventory label rejected: inventory firm (keyword 'reporter' → non-disclosure): the test is about clocks, not disclosure

#### `test_console_quarantine.Quarantine.test_the_REPORTERS_OWN_provenance_time_is_NEVER_OVERWRITTEN`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×19, G3a×2, G5×4.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×19, G3a×2, G5×4 — no G4b σ applies; the owning groups' ledgers decide it. · inventory label rejected: inventory firm (keyword 'reporter'): not a disclosure test

#### `test_console_quarantine.Quarantine.test_the_LEXICON_decides_AGAIN_and_FLOORS_the_lane_UPWARD`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×19, G3a×2, G4a×2, G5×4.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×19, G3a×2, G4a×2, G5×4 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_console_quarantine.Quarantine.test_the_ROUTES_REFUSE_without_a_session_and_NAME_NOTHING`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): 401 on read and act; nothing leaked — *first-sight*: firm.

#### `test_console_quarantine.Quarantine.test_a_body_that_NAMES_AN_OPERATOR_is_REFUSED_not_reinterpreted`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (FORGE): 422; model refuses too — *first-sight*: candidate.

#### `test_console_quarantine.Quarantine.test_a_BLANK_reason_refuses_422_and_the_row_STAYS_ON_THE_SURFACE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 ACCOUNT: blank reason 422; store refuses too.

#### `test_console_quarantine.Quarantine.test_a_SECOND_readmit_REFUSES_409_and_NAMES_THE_FIRST_HUMAN`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-050 (readmit actor constant)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 PRIV: 409 names the operator, never the person's words/contact.

#### `test_console_quarantine.Quarantine.test_a_CROSS_TENANT_row_is_the_FLAT_404_and_the_RIVAL_row_STANDS`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 TENANT: flat 404; rival untouched.

#### `test_console_quarantine.Quarantine.test_a_payload_the_ARRIVAL_PATH_REFUSES_LEAVES_THE_ROW_OPEN`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: 409 and the row stays open.

#### `test_console_quarantine.Quarantine.test_the_SCHEMA_refuses_a_RECONCILE_with_NO_HUMAN_behind_it`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): 0101's CHECK refuses an anonymous reconciliation — *first-sight*: candidate.

#### `test_console_quarantine.Quarantine.test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×19, G3a×2, G4a×2, G5×4.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×19, G3a×2, G4a×2, G5×4 — no G4b σ applies; the owning groups' ledgers decide it. · inventory label rejected: inventory candidate (generic 'refus'): a transaction-shape refusal, not a security refusal or privacy boundary

#### `test_console_quarantine.Quarantine.test_an_UNSET_session_tenant_REFUSES_rather_than_reading_EMPTY`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (TENANT): read and act refuse an unset tenant — *first-sight*: firm.

#### `test_console_quarantine.Quarantine.test_spine_console_reader_is_DENIED_on_the_quarantine_table`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (TENANT): role privilege measured (no SELECT grant) — *first-sight*: candidate.

#### `test_console_quarantine.Quarantine.test_a_SIGNED_IN_seat_SEES_the_dead_letter`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (PRIV): the route serves no words/contact (missed by the keyword rule) — *added: the keyword rule missed it*.

#### `test_console_quarantine.Quarantine.test_the_read_is_NEWEST_FIRST_and_an_EMPTY_read_is_NOT_a_miss`
- **C(T)** — owned (body): none; other groups' functions in the body: G4a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G4a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_console_quarantine.Quarantine.test_the_MINTED_WORD_exists_and_carries_HIS_RULING`
- **C(T)** — owned (body): none; other groups' functions in the body: none (SQL only).
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is none (SQL only) — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_console_quarantine.Quarantine.test_the_REVERSAL_SEALS_and_the_chain_shows_the_HUMAN_beside_the_REPORTER`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (PRIV): no person-data in the sealed payload; actor = operator — *first-sight*: firm.

#### `test_console_quarantine.Quarantine.test_a_SECOND_readmit_SEALS_NOTHING`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: second readmit 409; one seal.

#### `test_console_quarantine.Quarantine.test_a_REFUSED_re_entry_leaves_NO_SEAL_IN_THE_CHAIN`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: refused re-entry seals nothing.

#### `test_console_quarantine.Quarantine.test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×19, G3a×2, G4a×2, G5×4.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×19, G3a×2, G4a×2, G5×4 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_console_quarantine.Quarantine.test_an_OVERFLOWED_re_entry_SEALS_NOTHING_and_the_LIMIT_IS_DECLARED`
- **C(T)** — owned (body): _a_reason_is_one_plain_line, _conn, _dsn, console_readmit_quarantined; other groups' functions in the body: G1×19, G3a×2, G4a×18, G5×4.
- **T on σ / E\* on σ** — G4b-050 (E* as above); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **FOLD**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T is a GAP PIN (inventory §7c: a declared limit — the overflowed branch seals nothing, pending his ruling); its declared-limit assertion must MOVE into E as a named witness, never vanish with T, or the recorded debt is erased; E named: `test_console_quarantine.Quarantine.test_a_SECOND_readmit_REFUSES_409_and_NAMES_THE_FIRST_HUMAN` — on G4b's σ only; C(T) also runs G1×19, G3a×2, G4a×18, G5×4, whose σ are those groups' and can only turn this into KEEP.

### `test_overlay_release` — KEEP 5, REMAINS 3

#### `test_overlay_release.OverlayRelease.test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): the store refuses a terminal under a live emergency overlay (CheckViolation at 30c6f776) — a safety refusal — *added: the keyword rule missed it*.

#### `test_overlay_release.OverlayRelease.test_the_handoff_needs_a_NAME_and_a_REASON`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): unnamed or unreasoned handoff refused — *added: the keyword rule missed it*.

#### `test_overlay_release.OverlayRelease.test_the_handoff_refuses_every_WRONG_state_with_the_state_NAMED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): wrong-state handoff refused — *first-sight*: candidate.

#### `test_overlay_release.OverlayRelease.test_the_handoff_RELEASES_and_seals_the_operators_own_name`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×1, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×1, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_overlay_release.OverlayRelease.test_a_SECOND_confirmation_is_refused_not_resealed`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): second confirmation refused; one seal — *first-sight*: candidate.

#### `test_overlay_release.OverlayRelease.test_the_handoff_seal_REACHES_THE_PERMANENT_CHAIN`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×1, G3a×2, G5×5.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×1, G3a×2, G5×5 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_overlay_release.OverlayRelease.test_a_blank_reason_dies_at_the_MODEL_edge`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (VALID): HandoffIn refuses '' and 513 chars — *added: the keyword rule missed it*.

#### `test_overlay_release.OverlayRelease.test_the_FIRST_emergency_card_EVER_to_TERMINATE`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×4, G2×14, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×4, G2×14, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

### `test_paging` — DELETE-IF 1, KEEP 11

#### `test_paging.PageLane.test_a_after_hours_a_breach_pages_the_oncall`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale, _ack_minutes, _page, sweep_pages; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-256-sweep_pages-a-window`, `G4b-267-_page-d-noseal`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_b_one_page_per_subject_never_a_second`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale, _ack_minutes, _page, sweep_pages; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-256-sweep_pages-a-window`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_c_business_hours_send_nothing_and_say_why`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale, _ack_minutes, sweep_pages; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-256-sweep_pages-a-window`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_d_unconfigured_oncall_reports_itself`
- **C(T)** — owned (body): _ack_minutes, sweep_pages; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-261-sweep_pages-b-unconfigured`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_e_acknowledgment_is_a_named_humans_act`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-245 (_open dedupe removed)`, `G4b-271 (acknowledge_page re-ack)`, `G4b-272 (acknowledge_page no seal)`, `G4b-274 (acknowledge_page actor → system_job)`, `G4b-270 (acknowledge_page blank actor)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): an unnamed ack and a double ack are refused (ValueError) — *added: the keyword rule missed it*.

#### `test_paging.PageLane.test_f_the_stale_arm_is_window_blind_and_seals_once`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale, _ack_minutes, _page, sweep_pages; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-256-sweep_pages-a-window`, `G4b-260-sweep_pages-c-cascade`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_g_a_fold_quarantined_row_pages_and_fills_the_reserved_seam`
- **C(T)** — owned (body): _ack_minutes, _page, sweep_pages; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-256-sweep_pages-a-window`, `G4b-266-_page-d-nomark`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_h_the_fold_accepts_all_three_ratified_words`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale, _ack_minutes, _page, acknowledge_page, sweep_pages; other groups' functions in the body: G3a×2, G5×4.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-256-sweep_pages-a-window`, `G4b-267-_page-d-noseal`, `G4b-268-_page-c-noscope`, `G4b-270-acknowledge_page-b-blankactor`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_i_a_rebreached_subject_pages_anew`
- **C(T)** — owned (body): _clock_minutes, _open, resolve_stale_task, sweep_stale, _ack_minutes, _page, sweep_pages; other groups' functions in the body: G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-256-sweep_pages-a-window`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_k_an_unreached_high_need_member_pages_the_oncall`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-267 (_page no seal)`, `G4b-269 (_page carries member_ref)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (PRIV): the page payload carries no member_ref (content-minimal) — *added: the keyword rule missed it*.

#### `test_paging.PageLane.test_l_only_the_open_high_need_class_pages`
- **C(T)** — owned (body): _ack_minutes, _page, sweep_pages; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-256-sweep_pages-a-window`, `G4b-262-sweep_pages-c-highneed-any`, `G4b-263-sweep_pages-c-highneed-resolved`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_paging.PageLane.test_j_the_beat_carries_the_page_organ`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale, _ack_minutes, sweep_pages; other groups' functions in the body: G2×1, G3b×4, G5×15.
- **T on σ / E\* on σ** — every covering σ green; nothing caught.
- **Disposition** — **DELETE-IF**: nothing caught — no owned σ over C(T) reddens T (§3 row 3; ruling 110: DELETE with "nothing caught" in place of E); final only if the σ of G2×1, G3b×4, G5×15 (the rest of C(T)) also catch nothing.

### `test_stale_clock` — FOLD 2, KEEP 18, REMAINS 3

#### `test_stale_clock.StaleClock.test_a_draft_older_than_its_clock_FORCES_a_visible_escalation`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-233-sweep_stale-c-swapclocks`, `G4b-244-_open-c-actorhuman`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_an_UNCLASSIFIED_draft_gets_the_URGENT_clock`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-233-sweep_stale-c-swapclocks`, `G4b-235-sweep_stale-c-nullroutine`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_a_PENDING_APPROVAL_notice_is_the_SAME_clock`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-233-sweep_stale-c-swapclocks`, `G4b-234-sweep_stale-c-nopending`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_a_ROUTINE_draft_inside_its_clock_is_NOT_escalated`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-233-sweep_stale-c-swapclocks`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_the_sweep_is_IDEMPOTENT_across_beats`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-233-sweep_stale-c-swapclocks`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_a_WAITING_card_nobody_moves_is_escalated`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-298-sweep_stale-c-cardliteral`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_a_STRANDED_card_is_PICKED_by_the_beats_queue`
- **C(T)** — owned (body): none; other groups' functions in the body: G5×3.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G5×3 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_stale_clock.StaleClock.test_a_STRANDED_card_past_the_clock_ESCALATES`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-304-module:_CARD_WAITING_BASES-c-drop-understanding`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_R1s_LIMBO_a_stuck_triaged_card_ESCALATES`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-303-module:_CARD_WAITING_BASES-c-drop-triaged`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_the_SEAL_ADVANCE_gap_takes_the_RULED_narrow_path`
- **C(T)** — owned (body): none; other groups' functions in the body: G2×7, G5×3.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G2×7, G5×3 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_stale_clock.StaleClock.test_a_PRE_SEAL_strand_is_NOT_narrow_recovered`
- **C(T)** — owned (body): none; other groups' functions in the body: G5×3.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G5×3 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_stale_clock.StaleClock.test_an_UNACKED_assignment_past_its_deadline_ESCALATES`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, assign_card, _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-300-sweep_stale-c-ackliteral`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_an_ACKED_assignment_is_NOT_swept`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, _clock_minutes, _open, sweep_stale (as far as the surviving output shows); other groups' functions in the body: G2×9, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-299-sweep_stale-f-ackstate-acked`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_a_ROUTED_card_nobody_ASSIGNS_escalates_on_its_SEALED_ack_deadline`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-244-_open-c-actorhuman`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_an_OVERRIDE_routed_card_falls_to_the_RATIFIED_240_minute_row`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G2×10, G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-301-sweep_stale-c-rowlabel`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_a_FUTURE_sealed_deadline_keeps_an_OLD_card_off_the_row`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-240-sweep_stale-c-routed-or`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_an_ASSIGNED_card_is_the_ACK_arms_and_never_the_routed_clocks`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, _clock_minutes, _open, sweep_stale (as far as the surviving output shows); other groups' functions in the body: G2×9, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-296-sweep_stale-f-routed-notexists-2`, `G4b-299-sweep_stale-f-ackstate-acked`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_the_routed_clock_is_IDEMPOTENT_across_beats`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G5×2.
- **T on σ / E\* on σ** — G4b-243 _open no-seal (E*: living-loop ONE_INCIDENT_CARRIED); G4b-245; G4b-302; also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **FOLD**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T asserts what no E* asserts — a second sweep opens no second routed task (routed_tasks 1 then 0) and seals no second report.stale_escalated; it moves into E, which sweeps across beats; E named: `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` — on G4b's σ only; C(T) also runs G5×2, whose σ are those groups' and can only turn this into KEEP.

#### `test_stale_clock.StaleClock.test_an_OPEN_escalation_BLOCKS_closing_the_card_as_a_409`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-242 (_open skips stale_pending)`, `G4b-245 (_open dedupe removed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: a stale card refuses a terminal (409).

#### `test_stale_clock.StaleClock.test_resolution_is_NAMED_and_REASONED_and_clears_on_the_LAST_task`
- **C(T)** — owned (body): _clock_minutes, _open, resolve_stale_task, sweep_stale; other groups' functions in the body: G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-249-resolve_stale_task-c-clearall`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_stale_clock.StaleClock.test_an_answer_with_no_NAME_or_no_REASON_or_no_TASK_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-245 (_open dedupe removed)`, `G4b-246/247/248 (resolve_stale_task blank actor / blank reason / re-resolve)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): unnamed/unreasoned/double answer refused — *first-sight*: candidate.

#### `test_stale_clock.StaleClock.test_the_stale_read_is_GATED_and_lists_the_open_clocks`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-245 (_open dedupe removed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): 401 without a session (missed by the keyword rule) — *added: the keyword rule missed it*.

#### `test_stale_clock.StaleClock.test_the_beat_carries_the_clock`
- **C(T)** — owned (body): _clock_minutes, _open, sweep_stale; other groups' functions in the body: G2×14, G3a×2, G3b×4, G5×14.
- **T on σ / E\* on σ** — G4b-245 _open no-dedupe (E*: living-loop ONE_INCIDENT_CARRIED, EXPIRED_APOLOGY, stale OPEN_escalation_BLOCKS); G4b-302 sweep return keys (E*: living-loop ONE_INCIDENT_CARRIED); also `G4b-133`/`G4b-134` (connection).
- **Disposition** — **FOLD**: every owned σ that reddens T also reddens an E\* test (§3 row 2); T asserts what no E* asserts — the bare beat's `stale` result carries notice_tasks and routed_tasks with no error, and organ 9 (`workorder`) rides the same bare beat without raising; these move into E, the one E* driven by the worker's own beats; E named: `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` — on G4b's σ only; C(T) also runs G2×14, G3a×2, G3b×4, G5×14, whose σ are those groups' and can only turn this into KEEP.

### `test_triage_exits` — DELETE-IF 1, KEEP 18, REMAINS 17

#### `test_triage_exits.TriageExits.test_a_LANDED_card_LEAVES_triage_when_a_named_human_ratifies`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_claim_ratified_is_a_HUMAN_ACT_LITERAL_now_that_it_has_a_writer`
- **C(T)** — owned (body): none; other groups' functions in the body: none (repo text / SQL).
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is none (repo text / SQL) — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_a_RATIFIED_card_ALWAYS_KEEPS_A_DOOR`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×4, G2×14, G3a×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×4, G2×14, G3a×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_NOT_CAMPUS_is_the_honest_second_exit`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×14, G3a×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×14, G3a×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_a_ratification_with_no_REASON_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): an act without its named human or reason is refused — *first-sight*: candidate.

#### `test_triage_exits.TriageExits.test_a_ratification_with_no_NAME_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): an act without its named human or reason is refused — *first-sight*: candidate.

#### `test_triage_exits.TriageExits.test_an_urgency_outside_U4s_FOUR_BANDS_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (VALID): the claim's shape refused at the store/edge — *first-sight*: candidate.

#### `test_triage_exits.TriageExits.test_an_UNNAMED_ENTITY_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (VALID): the claim's shape refused at the store/edge — *first-sight*: candidate.

#### `test_triage_exits.TriageExits.test_a_DISPOSITION_with_no_reason_or_no_name_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): an act without its named human or reason is refused — *first-sight*: candidate.

#### `test_triage_exits.TriageExits.test_a_ratification_from_the_WRONG_STATE_is_refused_by_NAME`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): wrong-state act refused by name — *first-sight*: candidate.

#### `test_triage_exits.TriageExits.test_the_LIMBO_card_HAS_A_LEVER_a_named_human_can_pull`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_the_claim_NAMESPACE_holds_EXACTLY_ITS_TWO_RATIFIED_WORDS`
- **C(T)** — owned (body): none; other groups' functions in the body: none (repo text / SQL).
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is none (repo text / SQL) — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_the_SECOND_ratification_seals_RERATIFIED_and_POINTS_BACK`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_BOTH_ratifications_survive_and_the_SUPERSEDED_one_RESOLVES`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_the_SAFETY_FLAG_being_turned_off_says_WHO_and_WHY`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_a_SUPERSESSION_with_no_VISIBLE_reason_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): an act without its named human or reason is refused — *first-sight*: candidate.

#### `test_triage_exits.TriageExits.test_the_supersession_reason_is_sealed_EXACTLY_AS_TYPED`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_the_FIRST_ratification_path_is_UNCHANGED`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_TWO_ratifications_INSIDE_ONE_BEAT_still_name_the_second`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_a_THIRD_act_NEVER_points_at_an_act_it_did_NOT_supersede`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_TWO_CONCURRENT_ratifications_cannot_BOTH_be_the_FIRST`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×2.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×2 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_the_organ_routes_with_the_SUPERSEDING_claims_NEWEST_WINS`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×3.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×3 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_a_DISPOSITION_past_its_lawful_bases_is_refused_by_NAME`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): wrong-state act refused by name — *first-sight*: candidate.

#### `test_triage_exits.TriageExits.test_an_ENGAGED_OVERLAY_refuses_not_campus_as_a_409_NOT_a_crash`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: wrong-state act refused by name.

#### `test_triage_exits.TriageExits.test_the_ratify_route_REFUSES_without_a_witnessed_session`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHN: 401.

#### `test_triage_exits.TriageExits.test_a_MISSING_safety_adjacent_is_REFUSED_never_defaulted`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 VALID: the claim's shape refused at the store/edge.

#### `test_triage_exits.TriageExits.test_the_route_RATIFIES_and_seals_the_SIGNED_IN_SEAT`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): the sealed actor is the signed-in seat (missed by the keyword rule) — *added: the keyword rule missed it*.

#### `test_triage_exits.TriageExits.test_a_wrong_state_ratify_is_a_409_not_a_500`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: wrong-state act refused by name.

#### `test_triage_exits.TriageExits.test_the_MANUAL_ROUTE_door_places_a_card_a_HUMAN_NAMES`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (AUTHN): the sealed actor is the witnessed human, never system_job — *added: the keyword rule missed it*.

#### `test_triage_exits.TriageExits.test_manual_route_REFUSES_without_a_witnessed_session`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHN: 401.

#### `test_triage_exits.TriageExits.test_manual_route_with_a_BLANK_REASON_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 ACCOUNT: an act without its named human or reason is refused.

#### `test_triage_exits.TriageExits.test_manual_route_with_a_BLANK_OWNER_is_refused`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 ACCOUNT: an act without its named human or reason is refused.

#### `test_triage_exits.TriageExits.test_manual_route_from_the_WRONG_STATE_is_a_409`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 STATE: wrong-state act refused by name.

#### `test_triage_exits.TriageExits.test_the_organ_reads_the_ratified_claims_OFF_THE_CHAIN`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×8, G3a×2, G5×3.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×8, G3a×2, G5×3 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_an_UNRATIFIED_triaged_card_NEVER_OCCUPIES_the_window`
- **C(T)** — owned (body): none; other groups' functions in the body: G1×3, G2×11, G3a×2, G5×4.
- **T on σ / E\* on σ** — no owned function in the body; no G4b σ applies.
- **Disposition** — **REMAINS**: C(T) holds no G4b-owned function in the test body; its code is G1×3, G2×11, G3a×2, G5×4 — no G4b σ applies; the owning groups' ledgers decide it.

#### `test_triage_exits.TriageExits.test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO`
- **C(T)** — owned (body): _clock_minutes, sweep_stale; other groups' functions in the body: G2×14, G3b×4, G5×13.
- **T on σ / E\* on σ** — every covering σ green; nothing caught.
- **Disposition** — **DELETE-IF**: nothing caught — no owned σ over C(T) reddens T (§3 row 3; ruling 110: DELETE with "nothing caught" in place of E); final only if the σ of G2×14, G3b×4, G5×13 (the rest of C(T)) also catch nothing.

### `test_verification` — DELETE-IF 1, KEEP 19

#### `test_verification.Attestation.test_a_card_at_WORK_DONE_reaches_VERIFIED_RESOLVED_by_attestation`
- **C(T)** — owned (body): attest_verification; other groups' functions in the body: G2×10, G3a×2, G5×4.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-275-attest_verification-b-blankactor`, `G4b-287-attest_verification-d-noclassseal`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_verification.Attestation.test_the_ROUTE_seals_the_SESSIONS_human_and_refuses_like_its_siblings`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 AUTHN: 401/422/404/409 and the seal's human.

#### `test_verification.Attestation.test_a_reason_code_OUTSIDE_the_ratified_six_is_REFUSED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-278 (attest code check removed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): the attestation refuses by its own sentence; nothing written — *first-sight*: candidate.

#### `test_verification.Attestation.test_an_UNKNOWN_code_is_refused_naming_the_SET_never_the_callers_word`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-278 (attest code check removed)`, `G4b-279 (attest echoes the code)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: E\* — the primary verdict (inventory §3b; confirmed: API entry, refusal asserted in its body); never deleted; also §5 PRIV: the 409 never quotes the caller's code (U2h).

#### `test_verification.Attestation.test_BLANK_or_INVISIBLE_evidence_is_REFUSED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (VALID): invisible evidence refused — *first-sight*: candidate.

#### `test_verification.Attestation.test_a_BLANK_actor_is_REFUSED_at_the_store`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): an attestation with no named human refused — *first-sight*: candidate.

#### `test_verification.Attestation.test_a_CMMS_closed_ALONE_stops_at_work_done_and_the_act_FINISHES_it`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, attest_verification; other groups' functions in the body: G1×3, G2×40, G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-287-attest_verification-d-noclassseal`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_verification.Attestation.test_UNKNOWN_cannot_inherit_a_class_and_neither_can_a_card_with_NO_LEAF`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): the attestation refuses by its own sentence; nothing written — *added: the keyword rule missed it*.

#### `test_verification.Attestation.test_a_WEAKENING_to_the_floor_records_its_five_fields_or_is_REFUSED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (ACCOUNT): a silent weakening (no override reason) refused; override where none applies refused — *first-sight*: candidate.

#### `test_verification.Attestation.test_a_card_NOT_at_work_done_is_REFUSED_in_the_stores_own_sentence`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-277 (attest state check removed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): the attestation refuses by its own sentence; nothing written — *first-sight*: candidate.

#### `test_verification.Attestation.test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge`
- **C(T)** — owned (body): attest_verification; other groups' functions in the body: G2×10, G3a×2, G5×2.
- **T on σ / E\* on σ** — green on all 17 attest_verification σ; nothing caught.
- **Disposition** — **DELETE-IF**: nothing caught — no owned σ over C(T) reddens T (§3 row 3; ruling 110: DELETE with "nothing caught" in place of E); final only if the σ of G2×10, G3a×2, G5×2 (the rest of C(T)) also catch nothing.

#### `test_verification.Attestation.test_a_MACHINE_ROUTED_card_attests_on_the_leaf_it_was_ROUTED_ON`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, attest_verification; other groups' functions in the body: G2×40, G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-287-attest_verification-d-noclassseal`, `G4b-289-attest_verification-c-leafsource`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_verification.Attestation.test_a_RATIFICATION_ALWAYS_WINS_over_a_ROUTED_leaf_BOTH_ORDERS`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, attest_verification; other groups' functions in the body: G1×3, G2×40, G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-287-attest_verification-d-noclassseal`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_verification.Attestation.test_a_PRE_ARC_routing_seal_carries_NO_leaf_and_is_still_REFUSED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): the attestation refuses by its own sentence; nothing written — *first-sight*: candidate.

#### `test_verification.Attestation.test_an_EXCEPTED_then_OVERRIDDEN_card_reads_the_EXCEPTION_leaf`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, attest_verification; other groups' functions in the body: G2×36, G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-287-attest_verification-d-noclassseal`, `G4b-289-attest_verification-c-leafsource`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_verification.Attestation.test_a_LEAFLESS_ratification_is_REFUSED_never_SKIPPED`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-281 (leafless ratification skipped)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): the attestation refuses by its own sentence; nothing written — *first-sight*: candidate.

#### `test_verification.Attestation.test_a_ROUTED_leaf_whose_seal_names_NO_RUN_is_REFUSED_not_MACHINE`
- **C(T)** — (in the lost scratch; not re-derived) (E\* and carved tests are KEEP whatever C(T) holds).
- **T on σ / E\* on σ** — red on (from the surviving run output): `G4b-282 (no-run check removed)`; the rest (in the lost scratch; not re-derived).
- **Disposition** — **KEEP**: §5 carve-out, confirmed (STATE): the attestation refuses by its own sentence; nothing written — *first-sight*: candidate.

#### `test_verification.Attestation.test_an_ELEVATED_refusal_then_OVERRIDE_attests_on_the_REFUSED_leaf`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, attest_verification; other groups' functions in the body: G2×40, G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-287-attest_verification-d-noclassseal`, `G4b-289-attest_verification-c-leafsource`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1); not carved: positive: attests on the refused leaf. · inventory label rejected: inventory candidate (generic 'refus'): the word names the mind's elevated refusal, which the test does not witness as a boundary

#### `test_verification.Attestation.test_a_RE_ROUTED_card_attests_on_its_NEWEST_routed_leaf`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, attest_verification; other groups' functions in the body: G2×40, G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-284-attest_verification-c-routed-oldest`, `G4b-287-attest_verification-d-noclassseal`, `G4b-289-attest_verification-c-leafsource`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

#### `test_verification.Attestation.test_a_JSON_NULL_leaf_in_a_routing_seal_is_ABSENT_not_a_leaf`
- **C(T)** — owned (body): _refuse_a_terminal_card, _require_an_instant, _require_operator_exists, _stage, acknowledge, assign_card, attest_verification; other groups' functions in the body: G2×40, G3a×2, G5×2.
- **T on σ / E\* on σ** — reddened with **no** E\* red: `G4b-283-attest_verification-c-jsonnull`, `G4b-287-attest_verification-d-noclassseal`, `G4b-289-attest_verification-c-leafsource`.
- **Disposition** — **KEEP**: an owned σ reddens T and no E\* test reddens on it (§3 row 1).

## 3. Unwitnessed functions

**Definition.** An owned function is *unwitnessed* when no σ run over it reddened any test in any module the σ ran; *partly witnessed* when some of its σ reddened nothing. A σ that reddens nothing is a finding (§6b rule 5), recorded with what it tells about the witness. (Per-σ module counts: (in the lost scratch; not re-derived).)

| σ (one-hunk diff; in the lost scratch; not re-derived) | function | what it tells |
|---|---|---|
| `G4b-018-console_resolve_notice-c-404to409` | `api/console_api.py::console_resolve_notice` | no test resolves a notice the seat cannot see |
| `G4b-019-console_resolve_notice-d-actor` | `api/console_api.py::console_resolve_notice` | the resolve seal's actor ref is never asserted (only `actor_type = human`) |
| `G4b-053-console_handoff_confirmed-e-swallow409` | `api/console_api.py::console_handoff_confirmed` | no test drives a wrong-state handoff THROUGH THE ROUTE (the store's refusals are driven directly in `test_overlay_release`) |
| `G4b-054-console_handoff_confirmed-d-actor` | `api/console_api.py::console_handoff_confirmed` | the handoff route's actor is never asserted through the route (`THE_LOOP_CLOSES` reads only the overlay word; the seal's human is asserted in `test_overlay_release` on the store call, which this σ does not touch) |
| `G4b-055-console_ratify_card-e-integrity` | `api/console_api.py::console_ratify_card` | no fixture drives the ratify route into a CHECK, so its IntegrityError arm has no witness (the not-campus route's twin arm is witnessed through `_a_refusal`) |
| `G4b-059-console_route_card_manually-e-integrity` | `api/console_api.py::console_route_card_manually` | no fixture drives the manual-route door into a CHECK, so its IntegrityError arm has no witness |
| `G4b-065-console_resolve_stale-c-409to500` | `api/console_api.py::console_resolve_stale` | no test drives a refused stale answer through the route |
| `G4b-066-console_resolve_stale-d-actor` | `api/console_api.py::console_resolve_stale` | the stale answer's `resolved_by` is never asserted through the route (only on direct `resolve_stale_task` calls) |
| `G4b-084-console_send_posture-c-tenant` | `api/console_api.py::console_send_posture` | value-equivalent on the one fixture that reads the route: `test_session`'s tenant IS the constant swapped in (G4b-305 inverts the answer instead) |
| `G4b-305-console_send_posture-c-invert` | `api/console_api.py::console_send_posture` | the one test that reads the route (`test_session::…reads_stay_open…`) asserts its status, not its answer; every freeze test reads `read_send_posture` directly — the rail's own route has no witness of what it says |
| `G4b-101-console_reassign_assignment-c-404to409` | `api/console_api.py::console_reassign_assignment` | no test reassigns an absent or cross-campus assignment id |
| `G4b-156-OnBehalfIn-b-plain` | `api/console_api.py::OnBehalfIn` | no test sends a control character to the on-behalf route: `test_console_text_boundary`'s SWEEP names ten fields and neither of these; its A2 walk only visits validators that exist |
| `G4b-190-ReassignIn-b-plain` | `api/console_api.py::ReassignIn` | same for the reassign route |
| `G4b-159-ApproveIn-c-minlen0` | `api/console_api.py::ApproveIn` | the handler's own `has_visible_character` guard refuses `""` with the same 422 — the model's bound is a belt with no witness of its own |
| `G4b-163-FreezeIn-c-minlen0` | `api/console_api.py::FreezeIn` | same for the freeze routes (`_move_switch`'s guard) |
| `G4b-168-RatifyIn-c-urgency` | `api/console_api.py::RatifyIn` | no test sends a fifth urgency band through the route; the store's own refusal is driven directly (`test_an_urgency_outside_U4s_FOUR_BANDS_is_refused`) |
| `G4b-182-CorrectionIn___annotate__-c-itembounds` | `api/console_api.py::CorrectionIn.__annotate__` | the per-item bounds are shadowed by `_each_ref_is_a_member_ref` (≤ 64, printable) — the annotation's `max_length=200` is unreachable |
| `G4b-188-AssignIn___annotate__-c-minutes-float` | `api/console_api.py::AssignIn.__annotate__` | no test sends a fractional minute count (a Python 3.14 annotation code object; absent on CI's 3.12) |
| `G4b-192-ReassignIn___annotate__-c-minutes-float` | `api/console_api.py::ReassignIn.__annotate__` | same |
| `G4b-205-_refuse_a_terminal_card-f-nolock` | `assign/store.py::_refuse_a_terminal_card` | no concurrency witness for the assignment store's card lock |
| `G4b-213-acknowledge-c-ackedby` | `assign/store.py::acknowledge` | every fixture assigns to the seat that assigns (`assigned_by == assignee_ref`), so writing the dispatcher into `acknowledged_by` instead of the assignee is indistinguishable — the plain ack's recorded closer has no discriminating witness |
| `G4b-219-assign_card-b-already` | `assign/store.py::assign_card` | 0122's partial unique `assignment_one_open_per_card` refuses the INSERT and the `UniqueViolation` arm raises the same sentence — the explicit pre-check is a belt with no witness of its own |
| `G4b-223-reassign-f-ackednull` | `assign/store.py::reassign` | the docstring says so itself: the clause is REDUNDANT with 0049's only-the-ack-state CHECK, kept as the ruling's condition; by construction no test can redden it |
| `G4b-225-reassign-b-blankreason` | `assign/store.py::reassign` | the route refuses an invisible reason first (422); no test calls `reassign` directly with a blank reason |
| `G4b-230-_clock_minutes-b-noraise` | `escalation.py::_clock_minutes` | value-equivalent on every fixture: 0115/0118 seed both rows, so the missing-row branch is never reached; the LOUD refusal has no witness (G4b-297, which changes the value read, reddens 18 tests) |
| `G4b-231-_clock_minutes-c-oldest` | `escalation.py::_clock_minutes` | value-equivalent: 0118's version-2 rows carry the same numbers as version 1, so ASC and DESC read alike |
| `G4b-232-sweep_stale-b-tenantguard` | `escalation.py::sweep_stale` | `test_tenancy_guard`'s static tooth checks the guard's text per MODULE, and `escalation.py` keeps two other calls — removing this one leaves the module green; no behavioural test drives the sweep with an unset or foreign tenant |
| `G4b-236-sweep_stale-c-anybase` | `escalation.py::sweep_stale` | no fixture drafts a notice on a non-`active` card old enough to breach, so the `c.base = 'active'` leg of the approval clock has no witness |
| `G4b-238-sweep_stale-c-ackterminal` | `escalation.py::sweep_stale` | no fixture leaves an unacked assignment on a terminal card past its deadline; the ack arm's terminal exclusion has no witness (the dispatch read's own exclusion is witnessed by `test_a_TERMINALED_cards_stuck_assignment_LEAVES_the_lane`, a different query) |
| `G4b-239-sweep_stale-f-routed-notexists` | `escalation.py::sweep_stale` | **my error, not a finding**: as written (`NOT EXISTS (… WHERE false) AND NOT EXISTS (…)`) it keeps the original clause — an equivalent mutant by construction; its intended σ is G4b-296, which reddens `test_an_ASSIGNED_card_is_the_ACK_arms_and_never_the_routed_clocks` |
| `G4b-250-resolve_stale_task-b-tenantguard` | `escalation.py::resolve_stale_task` | see G4b-232 (the tenancy tooth checks the module's text, and `escalation.py` keeps two other calls) |
| `G4b-251-read_stale_tasks-c-includeresolved` | `escalation.py::read_stale_tasks` | `test_the_stale_read_is_GATED…` asserts only that an open kind is listed; nothing asserts a resolved task is NOT listed |
| `G4b-252-read_stale_tasks-b-tenantguard` | `escalation.py::read_stale_tasks` | see G4b-232 |
| `G4b-253-_ack_minutes-b-noraise` | `paging.py::_ack_minutes` | 0120 seeds the row; the missing-row refusal has no witness |
| `G4b-254-_ack_minutes-c-minutes` | `paging.py::_ack_minutes` | no test reads a page's `ack_deadline` value (only its presence in the seal) |
| `G4b-255-sweep_pages-b-tenantguard` | `paging.py::sweep_pages` | see G4b-232 (`paging.py` keeps the call in `acknowledge_page`) |
| `G4b-257-sweep_pages-f-stale-select` | `paging.py::sweep_pages` | the CAS in the UPDATE (`stale_sealed_at IS NULL`) re-guards what the SELECT dropped — a belt, witnessed only in combination (G4b-258 drops the CAS leg: also green, because the SELECT still guards); neither leg alone is witnessed |
| `G4b-258-sweep_pages-f-stale-cas` | `paging.py::sweep_pages` | see G4b-257 |
| `G4b-259-sweep_pages-f-stale-acked` | `paging.py::sweep_pages` | no fixture acks a page and then lets its deadline pass; an acked page being stale-sealed has no witness |
| `G4b-264-sweep_pages-c-arm1-resolved` | `paging.py::sweep_pages` | no fixture resolves an escalation task before the page sweep's arm 1 runs after hours; `test_i_a_rebreached…` resolves, then re-sweeps, and the unique on (tenant, subject) hides the difference |
| `G4b-265-sweep_pages-f-arm2-reconciled` | `paging.py::sweep_pages` | no fixture reconciles a quarantine row before the page sweep |
| `G4b-288-attest_verification-f-nolock` | `verification.py::attest_verification` | no concurrency witness for the attestation's card lock |

**Unwitnessed owned functions** (every σ run over them reddened nothing; 8): `api/console_api.py::AssignIn.__annotate__`, `api/console_api.py::CorrectionIn.__annotate__`, `api/console_api.py::ReassignIn.__annotate__`, `api/console_api.py::console_handoff_confirmed`, `api/console_api.py::console_resolve_stale`, `api/console_api.py::console_send_posture`, `escalation.py::read_stale_tasks`, `paging.py::_ack_minutes`.

**Partly witnessed** (some σ reddened nothing — the class that σ models has no witness; 18): `api/console_api.py::ApproveIn`, `api/console_api.py::FreezeIn`, `api/console_api.py::OnBehalfIn`, `api/console_api.py::RatifyIn`, `api/console_api.py::ReassignIn`, `api/console_api.py::console_ratify_card`, `api/console_api.py::console_reassign_assignment`, `api/console_api.py::console_resolve_notice`, `api/console_api.py::console_route_card_manually`, `assign/store.py::_refuse_a_terminal_card`, `assign/store.py::acknowledge`, `assign/store.py::assign_card`, `assign/store.py::reassign`, `escalation.py::_clock_minutes`, `escalation.py::resolve_stale_task`, `escalation.py::sweep_stale`, `paging.py::sweep_pages`, `verification.py::attest_verification`.

**No σ possible:** `api/console_api.py::__annotate__` — a Python 3.14 compiler-generated annotation code object the tracer saw run; the module declares no module-level annotation (`ast` finds no module-level `AnnAssign`) and `console_api.__annotate__` is `None` at run time, so there are no product bytes to sabotage. It does not exist on CI's 3.12. (The three class `__annotate__` entries were sabotaged through the class's field annotations — G4b-182/188/192.) Every other owned function had at least one σ run.

## 4. UNDECIDED

Everything not finally disposed, with the reason and what decides it. **REMAINS** and **UNDECIDED** are the modules' unfinished tests; **DELETE-IF** and the conditional FOLD/DELETE of §5 are finished on G4b's σ and wait only on another group's ledger.

**REMAINS — no owned function in the test body; the owning group's σ decide** (34):

- `test_console_approve.ApproveRoute.test_a_notice_the_surface_cannot_count_says_NOTHING_never_zero` — G1: `non_fictional_pii`, `graph_release_in_force`, G2: `expand`, `expand.<locals>.<genexpr>`, `expand.<locals>.<lambda>`, `expansion_rules` (+26), G3a: `compose_notice`, `_assess`, `_estimate_and_guide`, `assess_and_draft` (+2), G3b: `_campus`, `_place`, `_slot_map`, `_slot_map.<locals>.<genexpr>` (+6), G4a: `_words`, `read_notices`, G5: `_canonical`, `assert_session_tenant`
- `test_console_freeze.FreezeRoute.test_the_FREEZE_HOLD_the_surface_spends_is_the_DRAWN_3000ms` — no traced product function (it reads `web/src` text — G8's)
- `test_console_holds.Holds.test_a_SERVING_end_moves_ONLY_an_ACTIVE_GUIDING_card` — G2: `_set`, `actions`, `actions.<locals>.<lambda>`, `actions.<locals>._has` (+1), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G3b: `_end_notice`, `complete_protect`, `complete_protect.<locals>.<genexpr>`, `resolve_notice`, G5: `_canonical`, `assert_session_tenant`
- `test_console_holds.Holds.test_the_LAST_TWO_obligations_ending_AT_ONCE_still_complete_the_track` — G2: `_set`, `actions`, `actions.<locals>.<lambda>`, `actions.<locals>._has` (+1), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G3b: `_end_notice`, `complete_protect`, `complete_protect.<locals>.<genexpr>`, `resolve_notice`, G5: `_canonical`, `assert_session_tenant`
- `test_console_quarantine.Quarantine.test_a_FAILING_SEAL_ROLLS_THE_WHOLE_REVERSAL_BACK` — G1: `_drain_locked`, `_ignorable`, `_looks_lep_or_low_confidence`, `_looks_lep_or_low_confidence.<locals>.<genexpr>` (+15), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G4a: `_row`, `read_quarantine`, G5: `content_commitment`, `ensure_envelope`, `_canonical`, `assert_session_tenant`
- `test_console_quarantine.Quarantine.test_received_at_is_NOT_BACKDATED_and_the_REPORTERS_time_survives` — G1: `_drain_locked`, `_ignorable`, `_looks_lep_or_low_confidence`, `_looks_lep_or_low_confidence.<locals>.<genexpr>` (+15), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `content_commitment`, `ensure_envelope`, `_canonical`, `assert_session_tenant`
- `test_console_quarantine.Quarantine.test_the_LEXICON_decides_AGAIN_and_FLOORS_the_lane_UPWARD` — G1: `_drain_locked`, `_ignorable`, `_looks_lep_or_low_confidence`, `_looks_lep_or_low_confidence.<locals>.<genexpr>` (+15), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G4a: `_row`, `read_quarantine`, G5: `content_commitment`, `ensure_envelope`, `_canonical`, `assert_session_tenant`
- `test_console_quarantine.Quarantine.test_the_MINTED_WORD_exists_and_carries_HIS_RULING` — no traced product function (SQL — G6's)
- `test_console_quarantine.Quarantine.test_the_REPORTERS_OWN_provenance_time_is_NEVER_OVERWRITTEN` — G1: `_drain_locked`, `_ignorable`, `_looks_lep_or_low_confidence`, `_looks_lep_or_low_confidence.<locals>.<genexpr>` (+15), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `content_commitment`, `ensure_envelope`, `_canonical`, `assert_session_tenant`
- `test_console_quarantine.Quarantine.test_the_act_REFUSES_a_CALLER_OWNED_TRANSACTION` — G1: `_drain_locked`, `_ignorable`, `_looks_lep_or_low_confidence`, `_looks_lep_or_low_confidence.<locals>.<genexpr>` (+15), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G4a: `_row`, `read_quarantine`, G5: `content_commitment`, `ensure_envelope`, `_canonical`, `assert_session_tenant`
- `test_console_quarantine.Quarantine.test_the_read_is_NEWEST_FIRST_and_an_EMPTY_read_is_NOT_a_miss` — G4a: `_row`, `read_quarantine`, G5: `_canonical`, `assert_session_tenant`
- `test_overlay_release.OverlayRelease.test_the_FIRST_emergency_card_EVER_to_TERMINATE` — G1: `_named`, `_reasoned`, `dispose_not_campus`, `confirm_handoff`, G2: `_action`, `_guard_and_effect`, `_literal`, `commit_action` (+10), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `assert_session_tenant`
- `test_overlay_release.OverlayRelease.test_the_handoff_RELEASES_and_seals_the_operators_own_name` — G1: `confirm_handoff`, G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `assert_session_tenant`
- `test_overlay_release.OverlayRelease.test_the_handoff_seal_REACHES_THE_PERMANENT_CHAIN` — G1: `confirm_handoff`, G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_Refused`, `_canonical`, `fold_staging`, `_canonical` (+1)
- `test_stale_clock.StaleClock.test_a_PRE_SEAL_strand_is_NOT_narrow_recovered` — G5: `_canonical`, `assert_session_tenant`, `_recover_sealed_strand`
- `test_stale_clock.StaleClock.test_a_STRANDED_card_is_PICKED_by_the_beats_queue` — G5: `_canonical`, `assert_session_tenant`, `_pending_cards`
- `test_stale_clock.StaleClock.test_the_SEAL_ADVANCE_gap_takes_the_RULED_narrow_path` — G2: `_set`, `actions`, `actions.<locals>.<lambda>`, `actions.<locals>._has` (+3), G5: `_canonical`, `assert_session_tenant`, `_recover_sealed_strand`
- `test_triage_exits.TriageExits.test_BOTH_ratifications_survive_and_the_SUPERSEDED_one_RESOLVES` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`
- `test_triage_exits.TriageExits.test_NOT_CAMPUS_is_the_honest_second_exit` — G1: `_named`, `_reasoned`, `dispose_not_campus`, G2: `_action`, `_guard_and_effect`, `_literal`, `commit_action` (+10), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`
- `test_triage_exits.TriageExits.test_TWO_CONCURRENT_ratifications_cannot_BOTH_be_the_FIRST` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`
- `test_triage_exits.TriageExits.test_TWO_ratifications_INSIDE_ONE_BEAT_still_name_the_second` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`
- `test_triage_exits.TriageExits.test_a_LANDED_card_LEAVES_triage_when_a_named_human_ratifies` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`
- `test_triage_exits.TriageExits.test_a_RATIFIED_card_ALWAYS_KEEPS_A_DOOR` — G1: `_named`, `_reasoned`, `dispose_not_campus`, `ratify`, G2: `_action`, `_guard_and_effect`, `_literal`, `commit_action` (+10), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`
- `test_triage_exits.TriageExits.test_a_THIRD_act_NEVER_points_at_an_act_it_did_NOT_supersede` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`
- `test_triage_exits.TriageExits.test_an_UNRATIFIED_triaged_card_NEVER_OCCUPIES_the_window` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `route_card` (+7), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`, `_ratified_claims`, `_route_ratified`
- `test_triage_exits.TriageExits.test_claim_ratified_is_a_HUMAN_ACT_LITERAL_now_that_it_has_a_writer` — no traced product function (repo text / SQL)
- `test_triage_exits.TriageExits.test_the_FIRST_ratification_path_is_UNCHANGED` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`
- `test_triage_exits.TriageExits.test_the_LIMBO_card_HAS_A_LEVER_a_named_human_can_pull` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`
- `test_triage_exits.TriageExits.test_the_SAFETY_FLAG_being_turned_off_says_WHO_and_WHY` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`
- `test_triage_exits.TriageExits.test_the_SECOND_ratification_seals_RERATIFIED_and_POINTS_BACK` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`
- `test_triage_exits.TriageExits.test_the_claim_NAMESPACE_holds_EXACTLY_ITS_TWO_RATIFIED_WORDS` — no traced product function (repo text / SQL)
- `test_triage_exits.TriageExits.test_the_organ_reads_the_ratified_claims_OFF_THE_CHAIN` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`, `_ratified_claims`
- `test_triage_exits.TriageExits.test_the_organ_routes_with_the_SUPERSEDING_claims_NEWEST_WINS` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`, `_ratified_claims`
- `test_triage_exits.TriageExits.test_the_supersession_reason_is_sealed_EXACTLY_AS_TYPED` — G1: `_named`, `_reasoned`, `ratify`, G2: `_action`, `_guard_and_effect`, `commit_action`, `_set` (+4), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `fold_staging`

**UNDECIDED — only the connection σ redden it** (7):

- `test_console_approve.ApproveRoute.test_the_SHOWN_count_is_the_count_the_approval_BINDS` — G1: `non_fictional_pii`, `graph_release_in_force`, G2: `expand` … (+29), G3a: `artifact_hash`, `compose_notice`, `record_approval`, `rendering_artifact` (+8), G3b: `_campus`, `_place`, `_slot_map` … (+7), G4a: `ct_eq`, `provider`, `required`, `_b64d` (+16), G5: `_canonical`, `assert_session_tenant`
- `test_console_approve.ApproveRoute.test_the_shown_count_is_THIS_NOTICE_S_LINEAGE_not_the_card_s` — as the sibling above (G3a `record_approval`, G4a `read_notices` carry its assertion)
- `test_console_holds.Holds.test_a_DISCHARGED_audience_is_never_downgraded_by_a_notice_ending` — G2: `_set`, `actions` … (+3), G3a: `discharge_audience`, `has_visible_character` (+1), G3b: `_end_notice`, `complete_protect`, `complete_protect.<locals>.<genexpr>`, `resolve_notice`, G4a: `ct_eq`, `provider`, `required`, `_b64d` (+14), G5: `_canonical`, `assert_session_tenant`
- `test_console_holds.Holds.test_a_RECALL_that_lands_the_LAST_notice_out_of_flight_completes_the_track` — as the sibling above, plus G3b's withdraw leg (+1)
- `test_console_holds.Holds.test_a_card_with_NO_holds_reports_four_empty_answers` — G4a: `ct_eq`, `provider`, `required`, `_b64d` (+15, incl. `console/holds.py::read_holds`), G5: `_canonical`, `assert_session_tenant`
- `test_console_holds.Holds.test_the_DISCHARGE_that_ends_the_LAST_obligation_completes_the_track` — as `…DISCHARGED_audience_is_never_downgraded…`
- `test_console_quarantine.Quarantine.test_the_CAP_still_BINDS_on_re_entry_and_the_word_is_OVERFLOWED` — G1: `_drain_locked`, `_ignorable`, `_looks_lep_or_low_confidence` … (+16), G3a: `has_visible_character` (+1), G4a: `ct_eq`, `provider`, `required`, `_b64d` (+14), G5: `content_commitment`, `ensure_envelope`, `_canonical`, `assert_session_tenant`

**DELETE-IF — nothing caught by G4b's σ; final only if the rest of C(T) also catches nothing** (3):

- `test_paging.PageLane.test_j_the_beat_carries_the_page_organ` — G2: `OwnStore.__init__`, G3b: `expire_due_notices`, `_policy`, `derive_unreached`, `open_restore_reach_tasks`, G5: `_canonical`, `fold_staging`, `_canonical`, `assert_session_tenant` (+11)
- `test_triage_exits.TriageExits.test_the_organ_says_UNCONFIGURED_rather_than_a_QUIET_ZERO` — G2: `_actor`, `_card_is_elevated`, `RedactedPacketView.__post_init__`, `_every_string` (+10), G3b: `expire_due_notices`, `_policy`, `derive_unreached`, `open_restore_reach_tasks`, G5: `fold_staging`, `_canonical`, `assert_session_tenant`, `_draft_work_orders` (+9)
- `test_verification.Attestation.test_an_IN_FLIGHT_notice_does_NOT_block_the_resolve_edge` — G2: `_action`, `_guard_and_effect`, `_literal`, `commit_action` (+6), G3a: `has_visible_character`, `has_visible_character.<locals>.<genexpr>`, G5: `_canonical`, `assert_session_tenant`

**Carved on the brief's broader reading only** (21 non-E\* tests, ACCOUNT 10 + STATE 11; KEEP here; read narrowly, §5 would not carve them and they fall to the §3 table, undecided until σ'd): `Quarantine.test_the_SCHEMA_refuses_a_RECONCILE_with_NO_HUMAN_behind_it`, `OverlayRelease.test_a_LIVE_overlay_still_blocks_the_terminal_at_the_STORE`, `OverlayRelease.test_a_SECOND_confirmation_is_refused_not_resealed`, `OverlayRelease.test_the_handoff_needs_a_NAME_and_a_REASON`, `OverlayRelease.test_the_handoff_refuses_every_WRONG_state_with_the_state_NAMED`, `PageLane.test_e_acknowledgment_is_a_named_humans_act`, `StaleClock.test_an_answer_with_no_NAME_or_no_REASON_or_no_TASK_is_refused`, `TriageExits.test_a_DISPOSITION_past_its_lawful_bases_is_refused_by_NAME`, `TriageExits.test_a_DISPOSITION_with_no_reason_or_no_name_is_refused`, `TriageExits.test_a_SUPERSESSION_with_no_VISIBLE_reason_is_refused`, `TriageExits.test_a_ratification_from_the_WRONG_STATE_is_refused_by_NAME`, `TriageExits.test_a_ratification_with_no_NAME_is_refused`, `TriageExits.test_a_ratification_with_no_REASON_is_refused`, `Attestation.test_UNKNOWN_cannot_inherit_a_class_and_neither_can_a_card_with_NO_LEAF`, `Attestation.test_a_BLANK_actor_is_REFUSED_at_the_store`, `Attestation.test_a_LEAFLESS_ratification_is_REFUSED_never_SKIPPED`, `Attestation.test_a_PRE_ARC_routing_seal_carries_NO_leaf_and_is_still_REFUSED`, `Attestation.test_a_ROUTED_leaf_whose_seal_names_NO_RUN_is_REFUSED_not_MACHINE`, `Attestation.test_a_WEAKENING_to_the_floor_records_its_five_fields_or_is_REFUSED`, `Attestation.test_a_card_NOT_at_work_done_is_REFUSED_in_the_stores_own_sentence`, `Attestation.test_a_reason_code_OUTSIDE_the_ratified_six_is_REFUSED`. Across all 12 modules, E\* included, 44 carved tests rest on this reading.

## 5. What a batch would remove

Only tests whose disposition is FOLD or DELETE; each names its E. **Every one is conditional**: C(T) also runs other groups' functions, whose σ can only turn the verdict into KEEP — the batch waits on those ledgers (named per test in §2) and is re-derived at its own base (R-1 moved `_a_refusal` and TWO_OF_THE_FOUR after my pin).

| test | disposition | E named | what moves (FOLD) / why nothing moves (DELETE) |
|---|---|---|---|
| `test_console_approve.ApproveRoute.test_a_PENDING_APPROVAL_notice_IS_approvable` | DELETE | `test_console_reject.RejectRoute.test_a_REFUSAL_AGAINST_A_MOVED_NOTICE_is_REFUSED_by_the_CAS` | every assertion T makes (a pending_approval notice approved through the route answers 200 and reads approved) is already made by E, whose fixture _pending() is the same UPDATE and which asserts the 200 and the approved state |
| `test_console_freeze.FreezeRoute.test_a_CAMPUS_LIFT_never_claims_OPEN_while_the_PLATFORM_stands` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | T asserts what no E* asserts on those σ — a campus lift under a live PLATFORM freeze answers frozen_for_campus false, sends_open false, scope global, the platform thrower named; that assertion moves into E as a named witness, then T is deleted |
| `test_console_freeze.FreezeRoute.test_the_ANSWER_IS_THE_POSTURE_READ_the_strip_already_makes` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE` | T asserts what no E* asserts — the throw's answer equals read_send_posture field for field (sends_open, frozen_for_campus, thrown_by, reason, at, scope); it moves into E, whose own freeze leg reddens on the same answer σ G4b-129 |
| `test_console_freeze.FreezeRoute.test_the_LIFT_is_a_NEW_EPISODE_never_an_erasure` | FOLD | `test_full_loop_rehearsal.FullLoopRehearsal.test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE`, `test_console_freeze.FreezeRoute.test_LIFTING_an_unfrozen_campus_is_409_and_NAMES_NOBODY` | T asserts what no E* asserts — the episode log reads [frozen, unfrozen] with both humans after a lift (append-only, never an erasure), and the open switch names nobody; it moves into E, which throws and lifts through the route |
| `test_console_holds.Holds.test_a_SERVED_or_DISCHARGED_audience_is_NOT_a_hold` | DELETE | `test_console_holds.Holds.test_TWO_OF_THE_FOUR_HOLDS_ARE_ADVISORY_AND_THE_STORE_LETS_A_CARD_PAST_THEM`, `test_console_holds.Holds.test_resolving_a_notice_ENDS_ITS_AUDIENCE_TOO` | T asserts (a) an owed slot is listed and (b) a served one is not; (a) is the first E's (len(unserved)==1 over an owed audience), (b) is the second E's (unserved == [] once the notice's end serves the slot) — (a) is what the reddening σ G4b-295 caught; (b) was reached by no G4b σ (its code is G4a's console/holds.py), so this DELETE also waits on G4a's ledger |
| `test_console_holds.Holds.test_the_read_reports_ALL_FOUR_holds` | FOLD | `test_console_holds.Holds.test_THE_LOOP_CLOSES` | T asserts what no E* asserts — the read carries NO base field, live_overlays holds the overlay it reports, and the in-flight notice id and open task id are listed; these move into E's before-release read |
| `test_console_quarantine.Quarantine.test_a_DESTROYED_report_is_SEEN_and_a_NAMED_HUMAN_LANDS_it` | FOLD | `test_console_quarantine.Quarantine.test_a_SECOND_readmit_REFUSES_409_and_NAMES_THE_FIRST_HUMAN` | T asserts what no E* asserts — the destroyed report is visible with its claimed lane/channel/tier, lands in the tripwire lane, and leaves the surface with reconciled_by/reason on the row; these move into E, which already re-admits the same fixture once |
| `test_console_quarantine.Quarantine.test_an_OVERFLOWED_re_entry_SEALS_NOTHING_and_the_LIMIT_IS_DECLARED` | FOLD | `test_console_quarantine.Quarantine.test_a_SECOND_readmit_REFUSES_409_and_NAMES_THE_FIRST_HUMAN` | T is a GAP PIN (inventory §7c: a declared limit — the overflowed branch seals nothing, pending his ruling); its declared-limit assertion must MOVE into E as a named witness, never vanish with T, or the recorded debt is erased |
| `test_stale_clock.StaleClock.test_the_beat_carries_the_clock` | FOLD | `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` | T asserts what no E* asserts — the bare beat's `stale` result carries notice_tasks and routed_tasks with no error, and organ 9 (`workorder`) rides the same bare beat without raising; these move into E, the one E* driven by the worker's own beats |
| `test_stale_clock.StaleClock.test_the_routed_clock_is_IDEMPOTENT_across_beats` | FOLD | `test_living_loop.LivingLoop.test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS` | T asserts what no E* asserts — a second sweep opens no second routed task (routed_tasks 1 then 0) and seals no second report.stale_escalated; it moves into E, which sweeps across beats |

**A batch would remove 10 of 227 tests** (8 FOLD — each assertion moving into its named E first — and 2 DELETE), all conditional as above, plus the 3 DELETE-IF tests of §4 if the other groups' σ also catch nothing. No module is emptied, so no sealed edit is needed (inventory §6b rule 7). One FOLD is a gap pin (`test_an_OVERFLOWED_re_entry_SEALS_NOTHING_and_the_LIMIT_IS_DECLARED`, inventory §7c): its declared-limit assertion must move, not vanish.

## Could not measure

- **The evidence itself, since the reboot.** The σ diffs, the ledger (236 rows), every module run line, the traces (`ct.json`, `rev.json`) and the first issue of this report were lost with the scratchpad on 2026-09-25 ≈07:30 IST. This issue carries the dispositions and counts from my context; the per-test σ lists are complete only where my context held the run output (marked (in the lost scratch; not re-derived) elsewhere). **Nothing was re-run.** A stranger re-deriving any row needs a fresh σ run at the batch's base.
- **The other groups' σ.** 34 tests REMAIN (no owned function in the body), 7 are UNDECIDED (only the connection σ reach them) and every FOLD/DELETE/DELETE-IF is conditional, because their C(T) is mostly G1 (`triage/`, `intake/damper.py`), G2, G3a/G3b (`notify/`, `protect.py`), G4a (`console/`) and G5 (`worker.py`, `tenancy.py`) code. By the partition (inventory §6a) those σ are the owning groups', run once; I read no other group's ledger and σ'd nothing outside G4b's files.
- **The carve-out reading.** 44 carved tests rest on the brief's broader reading (ACCOUNT, STATE); the narrow reading is the orchestrator's to rule (§4 lists the 21 non-E\* ones).
- **Not run: 71 σ of the written list** (20 `c-extra`, 15 `b-gate`, 6 `c-404to409`, 30 others: `d-actor`/`e-swallow409` over routes and a few store σ). By the run order a σ was run first when its function is run by a G4b test that is neither E\* nor carved; every σ left unrun is over a function whose covering tests in G4b's modules are all E\* or carved (or live in other groups' modules), so **no disposition here depends on them** — they are ledger evidence for other tests, and they are why some functions read *partly witnessed* rather than witnessed. Their names: (in the lost scratch; not re-derived).
- **FOLD vs DELETE** is a reading of T's and E's assertions (§8.2), done by me per test; no tool derives it.
- **At `2a52b6a9`** (main after R-1) nothing was re-run (§0).
- **Local, not CI:** Python 3.14.3 (CI 3.12); the class `__annotate__` rows exist only on 3.14.

Cost: this worker only, about 0.75 M tokens (≈720 k at the first issue, by the context counter, plus this re-emission); no agents spawned; local compute ≈ 6.5 h of serial module runs under σ plus ≈ 0.6 h of baselines and trace (all on 2026-09-24; none for this issue).
