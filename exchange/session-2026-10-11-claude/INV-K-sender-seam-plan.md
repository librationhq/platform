I did not save the report. I have no Write tool, and the harness tells sub-agents not to write report files, so I did not route around that through Bash (ruling 142). Please save the text below verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/INV-K-sender-seam-plan.md`.

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

----

# INV-K — the sender's caller seam, planned (worker 4882, report-only, 2026-10-11)

**Basis.**
- main: `a2eed0dfb` (`git log --oneline -1`).
- STORE composition: `d1f0cba2d`.
- ACT-0 product: `a9294a148`.
- FD1c branch: now at `3cc18d0e4`. It has moved since INV-I's `4f1e60bf9`.

I made nothing, ran no test, started no container and fetched nothing. Every behaviour below comes from reading source. None of it has been run.

**Short names.**
- **M** = this worktree.
- **S** = `…/store-composition-4859`.
- **P** = `…/claude-continuation-20260923/exchange/session-prepared-2026-09-25`.
- **K** = the sender contract (`P/investigations/CODEX-ACT1-SENDER-INTEGRATION-CONTRACT-2026-10-04.md`).
- `st:` = a staged file under `P/source/act1-sender-2026-10-04/`.

**Disclosed slip.** One read-only command began `cd "$W" 2>/dev/null;`. That is the same class as row E-3 in the errors index. It wrote nothing. No walled path was printed.

## 0. Headline: three breakages INV-I's four miss, plus one widening

5. **The principal wall.**
   - The sender admits only a connection that meets both conditions:
     - its `current_user` is `spine_app`;
     - its `session_user` is not superuser, not BYPASSRLS and not the owner (`st:entry.py:71-91`; `:72` reads "SET ROLE by an owner does not qualify a caller").
   - Nothing that runs today meets them:
     - Every test connects as superuser `postgres` (`M:packages/spine/tests/db_util.py:27`). That is 110 test files: `git grep -l -E "psycopg\.connect\(db_util\.DSN" a2eed0dfb -- 'packages/spine/tests/test_*.py' | wc -l` → 110.
     - The shipped worker connects as superuser (`worker.py:381-383`).
     - `spine_app` is NOLOGIN until Gate A (`0116:23-26`).
   - So no beat can send until a non-owner login exists.
6. **The consent-writer wall.**
   - The sender SQL attaches ENABLE ALWAYS before/after triggers to `member_contacts`, `channel_suppressions`, `declared_dependencies` and `memberships` (`st:01NN:313-375`, `:386-409`).
   - Those triggers raise 42501 unless all of these hold: the effective role is `spine_app`, the session is not an owner, the tenant setting matches, and the isolation is READ COMMITTED.
   - Once that SQL is applied:
     - The living campus's own roster seeding is refused. It writes as `postgres` (`test_living_loop.py:453-493`).
     - The API's STOP route is refused. It runs on the superuser `_conn` (`api/app.py:150-151`, `:936-983`).
     - 51 test files write those four tables in SQL text: `git grep -l -i -E "INSERT INTO spine\.(memberships|member_contacts|channel_suppressions|declared_dependencies)|UPDATE spine\.(…same four…)" a2eed0dfb -- packages/spine/tests | wc -l` → 51. This counts text matches only; writes made through helpers are not counted.
     - A notice outbox's pending→claimed move also demands `spine_app` (`st:01NN:169-173`).
7. **The fates wall.**
   - `LocalSmsReceiptV1.send` always returns `'fixture:'+client_ref` (`st:entry.py:387-407`). K:46 forbids any "outcome mode".
   - So journey 3's leg ② cannot be produced. In it, Wren's send is refused and Tam's becomes `outcome_ambiguous` (`journey3:181-192`, `:295`).
   - Journey 4's refused number cannot be produced either (`journey4:428-436`).
   - The sender's `SendRefused`/`SendAmbiguous` branches (`st:send.py:930-935`) can never run under the fixed transport.
- **The widening: every beat that is given any wire breaks, not just the ones that send.**
  - The staged `release_deferred` refuses at operation level, on context, transport and connection pair, before it scans anything (`st:send.py:1080-1082`).
  - So every beat given any wire puts an error in the dispatch organ, even with nothing due.
  - All five journeys pass a FakeWire: j1:353, j2:321, j3:295, j4:396, j5:153.
  - So all five journeys and the living loop go red. This is wider than INV-I's "the sending legs".

## A. The seam, caller by caller

| Caller | What the staged code requires | Change |
|---|---|---|
| `worker._dispatch` → `run_send` (`worker.py:847-874`) | `witnessed_tenant` (`st:send.py:660` → `st:entry.py:54-63`); an idle, autocommit **data** connection logged in as spine_app (`st:entry.py:66-97`); a distinct **guard** connection validated by `validate_pair` (`:130-161`); the adapter must be exactly `LocalSmsReceiptV1`, with `email_adapter` None (`:410-414`) | **New args:** `send_conn`, `guard_conn`, `witnessed_tenant`. Widen the `except` at `:865`/`:871` so ActivationRefusal and EntryRefusal land in `refused` with their code, not as an "error" string. |
| `worker._dispatch` → `release_deferred` (`:883`) | Same | Same args. It is unwrapped, so an operation-level refusal now also skips `ride_back.send_due` (`:888`). Wrap it, or run the ride-back first. |
| `beat` (`:1694`), the dispatch organ (`:1778-1781`) | — | **New kwargs**, passed through. The organ's seam gate keys on `LocalSmsReceiptV1`. |
| `run_forever` (`:2297`) | The pair must open, close and reconnect with `conn` on a world failure | **One new helper**, `_connect_pair`. |
| `main` (`:2361`) | Passes no adapter; prints "wires unconfigured" (`:2464-2467`) | **Nothing** for now. |
| `resume_send` | No production caller (`worker.py:196`) | **Nothing**; tests only. |
| Public `claim_for_send` / `proceed_to_wire` | `witnessed_tenant` (`st:dispatch.py:716-743`). Their only production caller is `run_send`; journey 4 calls them directly (`:412`, `:424`). | **Nothing** in product code; journey 4 changes. |
| The ride-back ask (`ride_back.send_due`, `ride_back.py:576`, `:636`) | `LocalSmsReceiptV1.send` demands `entry` (`st:entry.py:387-388`) | **Its own seam** (see C). If left as it is, a TypeError fires after the first transaction has committed `sending` (`:624`). `_recover` then relabels the ask `outcome_ambiguous` and seals `ride_back_sent` (`:721-738`). That is a false record of a send that never left. |
| `record_endpoint_suppression` callers (`api/app.py:978`; `:1412` → `send.py:1400`; `send.py:1643`) | An open transaction under READ COMMITTED (`st:send.py:1203-1209`), plus the lock function, which demands spine_app (`st:01NN:299-311`). The transactions already exist; the superuser principal is what fails. | **The API needs a spine_app login DSN.** That is Gate A, so it goes to H. |

**Where each input comes from on the fictional campus.**
- **WitnessedTenantV1.** Built as `WitnessedTenantV1(tenant_id=UUID(SPINE_TENANT_ID))` (`S:…/activation/authority.py:90-95`). The worker's tenant is already its trusted boot configuration (`worker.py:2394`). K:29 forbids deriving it from a request body or from an adapter.
- **Connections.** A login role created inside the test container: non-owner, `IN ROLE spine_app`, connecting with `role=spine_app`. That passes both `st:entry.py:81` and the triggers' session-user test. Data and guard are two connections on the same login. Do not use `ALTER ROLE spine_app LOGIN`; that is his Gate A act.
- **Transport.** `LocalSmsReceiptV1()`, built by the composition owner (the test, or the worker).
- **Origin stamp.** The caller supplies nothing. A trigger derives it at claim (`st:01NN:147-192`) and copies it at mint (`:194-244`).
- **Authority.** A `FixtureDecisionV1` (`authority.py:179`), returned by `require_notice_authority` (`:388-415`). It needs four things:
  - A synthetic tenant (`0129:441`). Meridian Ridge is synthetic (`0001:61-64`).
  - An `activation.campus_control` row. Only the owner of the activation schema can insert it (`0129:228-233`).
  - A bundle, from `record_fixture_bundle` (`:326`).
  - A ratify act and then an authorize act, from `apply_fixture_act` (`:354`). Each needs a connection whose `current_user` is the registrar, and an active operator as actor. Only `current_user` is checked (`:269-274`), so `SET ROLE` from the owner works; the role is NOLOGIN (`0129:6`).
  - The Codex fixture does exactly this (`P/source/act1-sender-consent-completion-native-2026-10-04/fixture.py:169-185`, `:386-388`).

**The unit, recommended.** Land it after the STORE (and FD1c) land, as one PR built by two makers:
1. **A product repair first**, by its own maker and door (`D1-DISPOSITION:82`):
   - the email transport, B(1);
   - fixed fictional fates on the transport.
2. **One integration maker**, who installs:
   - the six staged files and migration 0131;
   - the worker seam above;
   - the ride-back seam, C2;
   - the D3 constants (D);
   - the corpus entries (G);
   - the architecture map regeneration (`entry.py` is new);
   - the bound-file edits and the helper (E);
   - the J-3 end-to-end witness (F).

## B. The email leg

Main mints email rows only when an email seam is declared (`worker.py:119-127`; `test_cascade_wire.py:381`). The staged sender refuses any `email_adapter` (`st:entry.py:412`; K:57).

1. **A product-owned inert `LocalEmailReceiptV1`, declared the same way as the SMS one.**
   - It keeps ruling 71's email row, AC-1 (ledger `:137`) and J-3's leg ⑥: Okafor's apology by email, carrying ruling 116's opt-out link.
   - Cost: it changes the staged `entry.py` and `send.py`, so it amends K:57 and needs a product door.
   - **Ordinary engineering.**
2. **Email stays on the incumbent path, beside the sender.**
   - That means two engines.
   - Email would reach the fake wire with no campus authority, so the B2 defect stays true for email (INV-I §A).
   - Email rows that carry an origin would be driven outside the sender, while the origin trigger demands spine_app on any update to them (`st:01NN:200-205`).
   - It contradicts K:7 ("one actual sender engine"). That is a contract-level decision, so the orchestrator's.
   - The ledger's authority claim would be half-true.
3. **Email refused until a later unit.**
   - No email rows are minted.
   - AC-1, J-3 (`:224`, leg ⑥) and the export lose the email leg.
   - **It collides with ruling 71** (`RULINGS_2026-09-24.md:399-401`): *"Phase 1 demonstrates both on the ruled fake wires (an SMS row reaching gateway_accepted, an email row dispatched: honest states of a fake, present in the export)."* So it goes to the founder.

Whether R-S7.webhook and R-S7.ceiling (`:289-290`) move is not established. Their tests in `test_cascade_cancel` call only `send_mod._…` helpers.

**Recommendation:** (1). Take (2) only if (1) is refused, and then only with a ledger line saying email is sent without authority.

## C. The ride-back ask's send

- **C1 — route it through the sender.** The STORE's authority is shaped around a notice: the bundle references `notice_id`, and the reader takes a notice (`0129:423`). An ask has no notice. This needs a new STORE authority kind and its own migration, so it is not this unit.
- **C2 — a declared exemption.**
  - `send_due` gets a separate `ride_back_adapter` seam (an ordinary fake).
  - It is enclosed by ACT-0's `require_enclosure` under a new declared capability, checked with FOR SHARE inside `_send_one`'s first transaction. ACT-0's `enclosure.py:38-43` currently declares only `ride_back.terminal`.
  - Ride-back already refuses campuses that are not synthetic (`ride_back.py:37-40`, `:178-183`).
  - Cost: the worker carries two SMS seams, and the sender's closed dispatch covers notices only. Both facts get declared in the capability list and on the ACT-1 activation-sheet line that ruling 195 makes owed.
  - It needs ACT-0 to land first, because both touch `worker.py` and `ride_back.py`.
- **C3 — `LocalSmsReceiptV1` gains a fixed ask method**, with no entry object, gated by `require_enclosure`. One seam, the same authority posture as C2, but it amends K:48-55 (the single entry interface).
- **C4 — refuse ride-back sends until an ask authority exists.**
  - G-LS-1 (`:153`) regresses, and so does AC-1's ride-back.
  - It collides with rulings 134–137 (`ride_back.py:3-7`), so it goes to the founder.

**Recommendation:** C2, after ACT-0 lands. Under every option, the false-ambiguity path needs a witness of its own.

## D. The STORE gate's D3 constants

The sender's grants are at `st:01NN:411-431`. Line `:432` falls outside D3's universe, and `0129:643` already grants it.
- **`STORE_RELATION_GRANTS`** (`S/db/apply_harness.py:506-558`; the spine_app block is `:507-514`) gains two entries:
  - `("spine_app","SELECT","activation.notice_delivery_admissions"): None`
  - `("spine_app","INSERT","activation.notice_delivery_admissions"): ("tenant_id","delivery_id")`
- **`STORE_EXECUTE_GRANTS["spine_app"]`** (`:560-563`) gains nine functions in `activation`:
  - `notice_outbox_origin_v1()`
  - `notice_delivery_origin_v1()`
  - `notice_delivery_admission_v1()`
  - `notice_delivery_admission_immutable_v1()`
  - `notice_origin_truncate_v1()`
  - `lock_notice_consent_tenant_v1(uuid)`
  - `notice_consent_source_before_v1()`
  - `notice_consent_source_after_v1()`
  - `notice_consent_source_no_truncate_v1()`
- `check_d3_privileges` (`:828-862`) refuses on any difference in either direction, so without these entries it refuses the sender.
- The comment "D3 (0129:640–666)" (`:493`) must also cite the sender's lines.
- **No change needed elsewhere, by reading:**
  - D1 (`:758-787`): the sender adds no definer function.
  - D4 guards (`:947-955`) and D5 (`:958-964`): it attaches no trigger to the two counters, the four guards or the hook.
- **This is a checker change, so rulings 64 and 123 apply.**

## E. The journeys and the living loop: minting authority

**Bound files affected.**
- `test_living_loop.py`: `prepare_living_campus` (`:404-500`) and `_beat` (`:558-566`).
- Journeys 1 to 5.
- `db_util.py`, if the login role is created there.

That is up to seven digests in `tools/stranger_sources.json` (`:11-24`).

**What must be minted.** One `campus_control` row for T1. Then, for every notice a beat dispatches, a bundle plus ratify plus authorize, after the approval route and before the dispatching beat.

**Options.**
- **(a) Edit the bound files** under ruling 123's five conditions (`RULINGS_2026-09-30.md:446`):
  - the refusal recorded first;
  - an ordinary door;
  - a second door's NO;
  - one digest per file;
  - a register entry and a joint revert.

  Re-bind them by ruling 194's road (`:444`). Put the logic in a new helper that is not bound, e.g. `tests/activation_fixture.py`, covering the login role, the pair, `campus_control` and the grants. The living loop's `_beat` can grant every approved, ungranted notice before each beat. Journeys 1, 2 and 5 would then change only how they build the wire.
  Cost: six or seven re-bindings. It collides with SMS-1's pending four-file re-binding and with the LED branches (INV-I §E).
- **(b) A seed migration.** It can only insert `campus_control` for tenant 0001; the owner's insert passes `0129:228-233`. It cannot mint per-notice grants, because no notice exists when migrations run. Cheap, and only partial.
- **(c) `db_util`.** It is bound too. It could create the login role, but the grants still need (a).
- **(d) The app's own route.** If the approve route minted authority automatically, every approved synthetic notice would be authorized. S1's no-grant refusal would then be unreachable through the product, and the B2 cure would become ceremony. A separate route would still need bound-file edits to call it.
- **(e) The worker acting as registrar.** This collapses the split between registrar and sender (K:99). Reject it.

**Recommendation:** (a) with the helper; add (b) if wanted.

## F. Witness list for the maker, red-first

**End to end (needs the STORE on main).**
- **W-J3.** On the living campus:
  1. A report comes in and the beat drafts a notice.
  2. The seat approves it, and the helper grants authority.
  3. The beat runs with `LocalSmsReceiptV1`, the pair and the witnessed tenant.
  4. Okafor's row reaches `gateway_accepted` with a complete origin and exactly one `LocalSmsCallV1`.
  5. The export verifies under the published CLI, in its own process.

  The refusal arm: a revoke act gives zero calls and the refusal REVOKED, and a dressed export (`failed` rewritten as `gateway_accepted`) is RED.

**Can be written against main's fixture today** (red now, green afterwards):
- **W-B2.** An approved notice with no campus authority never leaves pending, and none of its rows reaches an accept-class state. The assertion does not depend on which adapter is used.
- **W-RB.** An ask whose send raised before any byte left is never sealed `outcome_ambiguous` (`ride_back.py:624-660`, `:721-738`).

**The breakages' own witnesses (need the STORE and the sender).**
- BK-1, the seam: a missing guard or context gives a coded refusal, and the outbox is untouched.
- BK-2, email: per B.
- BK-3, the ride-back seam.
- BK-4, D3: it admits exactly the new closure and refuses one extra grant.
- BK-5, the principal: superuser and SET ROLE connections refused; a login admitted.
- BK-6, consent writes: a STOP through the API on a login is serialized; on superuser it gets 42501.
- BK-7, the fates: per the chosen cure.

**S1–S12** (K:176-187):
- S1, initial absence: no grant gives UNAUTHORIZED with nothing mutated; a non-synthetic notice gives MISSING_BINDING.
- S2, the claim race: a revoke between preflight and claim refuses.
- S3, origin SQL: forged or rewritten origins and duplicate admissions refuse.
- S4, drift: an unrelated act keeps the origin; a changed grant refuses old work.
- S5, durable phases: committed phases survive a caller's rollback.
- S6, ordered interruption: revoke-first gives zero entries; entry-first gives one, and the revoke blocks row two.
- S7, freeze and time: a freeze, or a fresh expiry clock, interrupts row two.
- S8, resume and deferred: head and every-row checks.
- S9, transport: ordinary fakes are refused before the claim.
- S10, loss: no false receipt and no resend.
- S11, the native pair and context: bad pair, context or isolation refuses.
- S12, locks and errors: the guard is held through the data commit; 40P01 stays native, with no retry.

**D1-A–I** (K:323-331):
- A, an absent suppression: a first-row STOP.
- B, a live replacement.
- C, a contact opt-out with a fixed endpoint.
- D, a declaration-only withdrawal.
- E, institutional semantics.
- F, the class control (emergency override and harm-correction veto).
- G, raw DML and context.
- H, contention scope (same tenant waits, other tenant proceeds).
- I, rollback and loss.

## G. Migration

**Slot order.** STORE 0129, then FD1c 0130, then the sender 0131. If the sender is ready first, it takes 0130 and FD1c moves to 0131; FD1c's own `test_migrations` comment already anticipates renaming. One migration-bearing unit is in flight at a time (`SETTLEMENT:124`), and no number is reserved (`D1-DISPOSITION:68`, `:88`).

**What the corpus laws demand of the sender's SQL.**
- **L3:** add `INSERT INTO spine.schema_migrations … ('0131', …)` before COMMIT. Its line 1 says no such write exists today (`test_migrations.py:1487-1494`). Numbering must stay gapless (`:1481-1485`).
- **L1/L2:** already met. The admissions table has `tenant_id`, ENABLE and FORCE row-level security, and a policy (`st:01NN:131-146`).
- **L6:** add an `ALLOWED_WEAKENINGS` entry listing the exact shapes in file order; the check is exact list equality (`:1568-1601`). By raw grep that is one `CREATE OR REPLACE FUNCTION`, then 12 `GRANT`. Its comment must cite live probes that re-witness 0089's law:
  - `named="no such edge"` (`M:db/apply_harness.py:1742`, `:1772`);
  - `"not a second accept"` (`:1799`);
  - `"fills once and never moves"` (`:1101`).

  Those citations are themselves checked (`:1496-1540`).
- **The anchors** (`:1731`, `:1737`) read 106 ALWAYS and 64 ENABLE RLS on main.
  - By raw grep, the STORE adds 20 and 3, FD1c adds 1 and 1 (its own measure), and the sender adds 19 and 1. That gives 146 and 69 if all three land.
  - Command for the raw counts: `grep -v '^\s*--' FILE | grep -o -i -E "ENABLE\s+ALWAYS\s+TRIGGER|ENABLE\s+ROW\s+LEVEL\s+SECURITY|CREATE\s+OR\s+REPLACE\s+FUNCTION|ALTER\s+FUNCTION|CREATE\s+ROLE|GRANT\s" | sort | uniq -c`.
  - The lint's own `strip_comments` reading governs; the maker re-measures with it.
- **L4/L5:** grepping the sender SQL for `example.edu` or `555-` finds nothing.

**Finding for the STORE.** At `d1f0cba2d`, `test_migrations.py` is unchanged from main: `git log a2eed0dfb..d1f0cba2d -- packages/spine/tests/test_migrations.py` prints nothing. By reading, 0129 trips three laws:
- L1: `activation.global_source_epoch` has no `tenant_id` and is not in `GLOBAL_TABLES`.
- L6: 26 `GRANT`, 2 `CREATE ROLE` and 1 `ALTER FUNCTION` are not enumerated.
- Both anchors.

Not run.

## H. What goes to the founder, and what the orchestrator settles

**To him:**
1. **B(3)**, which collides with ruling 71 (quoted in B). Only if B(1) is refused.
2. **C4**, which collides with rulings 134–137. Only if C2 and C3 are refused.
3. **Gate A.**
   - The day the sender SQL applies, every STOP or roster write on the shipped superuser role becomes a 42501 (`st:01NN:313-321`; `api/app.py:150-151`). The worker cannot send until the connection swaps.
   - `0116:13-14`: *"The app connects as a NOBYPASSRLS role… The first thing that ever ships is the clean thing."*
   - `0116:23-25`: *"the deployment grants LOGIN + password at Gate A (`ALTER ROLE spine_app LOGIN PASSWORD …` in the §II hands-list's own act)"*.
   - Options:
     - he brings the Gate A swap forward;
     - he accepts that the running process cannot record a STOP until Gate A;
     - D1 is amended to admit the owner path, against K:271 ("owner maintenance is separately held").
   - **Recommendation:** tests use a test-container login (ordinary engineering). Ask him whether the running process may lose STOP until Gate A.
4. **The ACT-1 card** (`SETTLEMENT:161`): *"one enclosure function and its flip inventory; activation refuses while a campus's values, seat names, numbers or seats are unset"*, lane M, rulings 209 and 215. The sender is lane S with a migration and meets none of it. Re-scoping or splitting the card is his.

**The orchestrator settles:**
- the worker seam;
- B(1) and the fixed-fates amendment, each as a product repair with its own door;
- C2;
- the D3 constants (rulings 64 and 123);
- the bound-file edits (rulings 123 and 194);
- the slot order;
- the architecture map regeneration;
- the test login role.

## I. Unknowns

- Whether the staged files run on Python 3.12 (as in INV-I).
- Whether the beat's other organs run on a spine_app login. `0116:8-9` says RLS binds on no shipped connection. Running the living loop on a login before the sender lands would settle this; it can be its own precursor unit.
- Whether ruling 194's permission rule exists now. I read no settings file.
- Whether the STORE's gate has run `test_migrations` and `test_access_matrix`. The access matrix enumerates every non-system schema (`test_access_matrix.py:149-168`).
- Whether a cluster role created by a test trips the template-DB fixture's cluster fingerprint.
- How the export would carry the origin. K:59 says "held proof/export integration remains owed".
- Whether any red or green predicted above is actually what happens. I ran nothing.

The other counts in this report have their commands beside them. The 24 files that call the five entry points come from `git grep -l -E "(run_send|resume_send|release_deferred|claim_for_send|proceed_to_wire)\(" a2eed0dfb -- 'packages/spine/tests/test_*.py' | wc -l` → 24.
