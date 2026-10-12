I could not save the report. I have no Write tool, and the harness tells sub-agents not to write report files, so I did not try a Bash workaround (ruling 142 forbids routing around a guard). Please save the text below verbatim to `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/INV-I-sender-map.md`.

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

---

# INV-I — the ACT1 SENDER, mapped (worker 4871, report-only, 2026-10-11)

**Basis.** main = `a2eed0dfb`. C is at `e884b36e9`. STORE composition is at `d1f0cba2d` on `claude/store-composition-4859`. I made nothing, ran no test, started no container and fetched nothing.

Abbreviations: C = `…/claude-continuation-20260923/exchange`, P = `C/session-prepared-2026-09-25`, S = the composition worktree, M = main.

**Disclosed slips:**
- One read-only command began with `cd /tmp >/dev/null;`. That is the same class as row E-3 in the handoff's errors index (§8.8). Nothing was written.
- My search `grep -rn PR-219 "$C"` walked all of `C/exchange`, including the walled lanes, before a name filter ran. It printed no walled path and I used nothing from one. This is the same class as investigator 4834's disclosed slip.

## A. What the sender is

**The card.** The settlement lists ACT-1 among the units "built behind its fake with an activation line" (`C/SETTLEMENT-2026-10-01.md:63`, ruling 195). Its card reads: tier **ACT**, lane **M**, done means *"one enclosure function and its flip inventory; activation refuses while a campus's values, seat names, numbers or seats are unset"*, basis rulings 209 and 215 (`:161`). Codex re-planned ACT-1 as **lane S** with a migration: *"Durable authority cannot honestly be supplied by a lane-M helper"* (`P/investigations/CODEX-ACT1-DURABLE-AUTHORITY-PLAN-2026-10-04.md:7`). It then split the work into STORE first and SENDER second (`P/investigations/CODEX-ACT1-D1-INTEGRATION-DISPOSITION-2026-10-06.md:66`).

**The fixture-only store plus sender does not meet the card's done-means.** In the sender handback's own words: *"All twelve real readiness gate-owner bindings and the actual inspector remain unimplemented; real transport/real-use admission is absent"* (`P/source/act1-sender-2026-10-04/HANDOFF.md:58`).

**What it does, in the contract's words.** *"Select one actual sender engine with mandatory store checks, service-owned short data transactions, immutable origin metadata, a separately held guard, and one product-owned inert SMS transport … under the existing run_send / _drive_queued / resume_send / release_deferred engine"* (`P/investigations/CODEX-ACT1-SENDER-INTEGRATION-CONTRACT-2026-10-04.md:7`; 69,112 B, sha256 `27c0e5de…`, which I verified). In practice:
- **Store check before sending.** It reads the STORE's `require_notice_authority` before admitting a transport (`:31`, `:42`).
- **Immutable origin.** It stamps an immutable origin on the outbox and on each delivery.
- **Durable preparation.** It commits one admission per delivery when the delivery moves from queued to sending (`HANDOFF.md:11`, `:66–68`).
- **Ordering.** It takes SHARE locks in a fixed order (global → tenant → campus control) and holds them across the local entry (`:15`).
- **Consent.** Committed STOPs, opt-outs and declaration withdrawals are serialized through the local entry ("D1"; contract §13 `:239–362`). The person benefit: *"a committed STOP, contact opt-out or personal declaration withdrawal must govern the next affected local send. A contact replacement must not retarget an already minted delivery"* (`P/investigations/CODEX-ACT1-NEXT-COMPLETE-SENDER-UNIT-2026-10-04.md:9`).

**What it refuses:**
- Missing trusted context → `CONTEXT_INVALID`. A synthetic notice with no grant → `UNAUTHORIZED`. A real or non-synthetic notice → `MISSING_BINDING` (contract `:29–31`).
- Every adapter except `LocalSmsReceiptV1`, and any `email_adapter`, is refused before the claim (`:57`). The staged code does this at `entry.py:410–414`: `if type(adapter) is not LocalSmsReceiptV1 or email_adapter is not None: raise EntryRefusal('TRANSPORT_UNBOUND')`.
- There is no real provider: *"Ordinary provider injection is presently refused pre-claim"* (`:63`).

**The defect it cures.** The incumbent two-case B2 run showed *"no campus authority was constructed, yet the dispatch claimed/executed the queue and reached the fake wire"* (`P/doors/CODEX-ACT1-TWO-CASE-NATIVE-OPERATION-INDEPENDENT-DOOR-2026-10-04.md:231`). Main's `run_send` has no authority read (`M:packages/spine/notify/send.py:522–546`).

**Journeys.** No Codex record names a journey; a grep for "journey" in the contract found none. From main's ledger and tests, the mapping is my inference:
- **J-3** (recipient receives guidance): `exchange/CAPABILITY_LEDGER.md:134` (L-S7), `:224` (J-3), `:233` (J-3.stale-approval), `:234` (J-3.delivery), and `:280/:282/:284/:285` (R-S7 epoch, freeze, STOP, emergency).
- **J-4** (maintainer recovers): `test_journey_4_maintainer_recovers.py:412/:424` calls `claim_for_send`/`proceed_to_wire`. The native-failure and resume evidence below speaks to J-4.

## B. What is accepted, per Codex directory

All native runs used a fixed basis: main `f05c1bc6` plus nine overlays, in a Codex-owned container (Python 3.14.3, PostgreSQL 18.6, cached image). That is not main and not CI. Hashes come from `wc -c` plus `shasum -a 256` over each directory's files.

| Directory | Scope line (quote) | Door verdicts (quote) | Ran natively? |
|---|---|---|---|
| `act1-sender-2026-10-04` (product) | "T2 isolated source preparation, off runtime, real authority/provider and person-effect cliffs" (`HANDOFF.md:3`) | Contract door: "NOT IMPLEMENTATION-READY. One P1 domain-serialization blocker", cured by contract §13 D1. Product door: "SOURCE REPAIR REQUIRED. Two P1 findings and one P2 finding", cured by the A/B/C repair (`:83–116`). R2 integration door: "NATIVE RED … incumbent/ACT1 trigger compatibility defect", cured by the R2 SQL repair (`:119–157`). | Yes, through the support packages below |
| `act1-sender-native-2026-10-04` (first four) | "frozen preparation for independent review" | R4: "QUALIFIED NATIVE PASS for the exact four corrected first witnesses … full sender remains owed" (`P/doors/CODEX-ACT1-SENDER-R4-INTEGRATION-INDEPENDENT-DOOR-2026-10-04.md:7–14`) | R1 apparatus, R2 RED, R3 RED (witness), **R4 4/4 pass** |
| `act1-sender-origin-native-2026-10-04` | "origin/preparation eight" | "QUALIFIED NATIVE PASS for the exact eight … Full sender C1 end-to-end qualification, S/D1 later matrix, races/loss/pool behavior, held consumers, gate owners and platform acceptance remain separate" (`…ORIGIN-R2-RUNTIME…:7–9`) | R1 stopped before any case, **R2 8/8 pass** |
| `act1-sender-ordering-native-2026-10-04` | "Five new files only; all nine methods/eleven schedules are UNRUN" | "PASS at the bounded fixture-only sender-ordering scope: nine … eleven … It does not accept the whole sender, ACT/platform/Floor, CI, main or real transport" (`P/doors/CODEX-ACT1-ORDERING-R3-INDEPENDENT-RESULT-DOOR-2026-10-04.md:7`) | R1 apparatus, R2 2 pass / 1 RED / 6 unrun, **R3 9/11 pass** |
| `act1-sender-native-failures-runtime-2026-10-04` | "four-case native-failure support" | R1: "control capability is supported … cancellation witness failed … four-case result is not accepted". R2: "all three selected native-failure/recovery oracles passed" (`…NATIVE-REMAINING-R2-INDEPENDENT-RESULT-DOOR…:3`). Delivery map: "alternate deadlock branch unobserved" (`P/investigations/CODEX-PHASE1-FOUNDER-STATUS-INVENTORY-2026-10-02.md:196`) | R1 partial, **R2 3/3 pass** |
| `act1-sender-consent-completion-native-2026-10-04` | "D1 consent completion native support source" | "SUPPORTED at the exact fictional D1 ten-method/47-context unit scope … no register, binding, main, complete sender, S1–S12, full-gate or floor acceptance" (`P/doors/CODEX-ACT1-D1-CONSENT-NATIVE-RESULT-INDEPENDENT-DOOR-2026-10-06.md:5`; 7,625 B, `ff43922d…`). Limits: "Natural before/after discrimination is explicitly false and DELETE/TRUNCATE evidence is ACL-only" (`…D1-INTEGRATION-DISPOSITION…:7`) | **R1 10/47 pass** |
| `act1-two-case-native-2026-10-04` | Incumbent support (F2) | A5: "one completed baseline pass and one completed expected incumbent safety red … not a post-cure safety pass" (`TWO-CASE door :231–233`) | B1 apparatus; B2 `completed_baseline_pass_and_expected_incumbent_red` (`P/evidence/act1-two-case-native-2026-10-04/attempt-b2/RESULT.json`) |

**Product files** (`P/source/act1-sender-2026-10-04/`). These match the R2 handback's pins (`HANDOFF.md:139–147`):
- `01NN_notification_activation_send_binding.sql`: 40434 B, `856ce968fd4b964c110c56c1fbb227f7da01b4ab5f6865e89f8d2d11fdcb1c69`
- `notify/send.py`: 96444 B, `d81b284c0f8a61aa9dc83da6975bf710c8c8a444f6274bd72ae4f4d7c2182c1f`
- `notify/dispatch.py`: 60904 B, `d5b973457b092dc25c86cb47eaa3c37c3e2c75687a5f08fb7becc5c348c82b6c`
- `notify/entry.py`: 17380 B, `896a86ccb5d84c06b85958da55c2dd2cdc491a56c3b5a53742fd6535e4319cf1`
- `notify/locking.py`: 2530 B, `a052e41999cbfea84386594ec1454c3a1a022ff3ac38b216c3ff025d675340b6`
- `tenancy.py`: 8608 B, `8396652410b2249fda0f5cee338ce0c33f595b8f34fa56c77e01a9ea2f454c8e`

**Witnesses** (`P/witnesses/`):
- `first-uuid/test_notification_activation_sender.py`: 30104 B, `1cd67c5bf442673137e874c08a3d990400a6be490da0e3086c52a914f3a396ce`. The original `first/` is 30098 B, `95970d8e…`.
- `origin/test_notification_activation_origin.py`: 32620 B, `91042eba8917edc9962b3c4235dada35e6163c12007eee14b16bf8b38e17c8dd`
- `ordering-core/test_notification_activation_sender_ordering.py`: 72037 B, `9ed25bef2564d43f3a3411e00302b6437c79291615457aebc288df27723df6ec`
- `native-failures/test_notification_activation_native_failures.py`: 34522 B, `cd292f323f80d098baf8aa4adf9ad310d417267141074dd005062c67e56751d5`
- `consent-completion/test_notification_activation_consent.py`: 97150 B, `b3b4d5300dc17579d23bef392248aa139a596d26b592804a1fcd2ded1df26a19`
- `incumbent-authority/test_activation_incumbent.py`: 18307 B, `f2e4c2582e6dc35848ce184d009ae7e6b93f113c0ffff48d1633d790c9e1b1b7`

**Support files** (fixture / case_caller / operate, bytes and sha256 prefix):

| Package | fixture | case_caller | operate |
|---|---|---|---|
| first four | 19565 `b0ec6523…` | 49946 `1c28b339…` | 53077 `4ad5e5c8…` |
| origin | 26689 `3a12d637…` | 55383 `f6e9b169…` | 54351 `3e7e7377…` |
| ordering | 25878 `886b5189…` | 58729 `9247d123…` | 55082 `15b9e05f…` |
| native failures | 26042 `4bf1f3fe…` | 61980 `7ce156a5…` | 56754 `265b4368…` |
| consent | 32786 `3922e76e…` | 59645 `5d7231b7…` | 55760 `7e9a4820…` |

The consent `fixture.py` and `case_caller.py` differ from their first-handback pins (29644 / 59265 B). The later D1-F1 capacity correction and PR308/309 appends explain this (`HANDOFF.md:39–78`).

## C. Interfaces: main versus what the STORE composition adds

The six sender paths are byte-unchanged between `f05c1bc6` and main (`git diff --stat f05c1bc6 a2eed0dfb -- packages/spine/notify packages/spine/tenancy.py db/migrations` prints nothing). Main has 128 migrations, the last being 0128. The composition branch touches none of the six paths (`git diff --name-status a2eed0dfb d1f0cba2d`).

**On main today:**

| Interface | path:line |
|---|---|
| `claim_for_send(conn,*,tenant_id,outbox_id,claimant,lease_seconds)`: a single-claimant lease that pins the epoch | `M:packages/spine/notify/dispatch.py:704` |
| `proceed_to_wire(conn,*,tenant_id,outbox_id,claimant)`: compare-and-proceed fence. Its docstring: "There is no provider in this repo" | `dispatch.py:738`, `:749–751` |
| `current_epoch`, `verify_hold_epoch`, `EpochStale` | `dispatch.py:244`, `:455`, `:223` |
| `run_send(conn,*,…,adapter,email_adapter=None)`, `resume_send`, `release_deferred` | `send.py:522`, `:1070`, `:1119` |
| Consent reads: `_consent_why` over `member_contacts` and `channel_suppressions`; `record_endpoint_suppression` | `send.py:254`, `:349–350`, `:1248` |
| `SmsAdapter` protocol (`wire`, `send`); `EmailAdapter`; `SendRefused` / `SendAmbiguous` | `sms.py:36`, `:46`; `email.py:48`, `:54`; `provider.py:26`, `:30` |
| `lock_notice_parent` | `locking.py:17` |
| Production callers | `worker.py:862` (`run_send`), `:883` (`release_deferred`); `ride_back.py:636` calls `adapter.send` directly |

**Added by the STORE at `d1f0cba2d` and consumed by the sender:**

| Interface | path:line |
|---|---|
| `ActivationRefusal`, `WitnessedTenantV1`, `FixtureDecisionV1` | `S/packages/spine/activation/authority.py:43`, `:90`, `:179` |
| `require_notice_authority(cur, witnessed_tenant, notice_id, approval_id) -> FixtureDecisionV1` | `authority.py:388` |
| Registrar side, used by fixtures: `CallerContextV1`, `record_fixture_bundle`, `apply_fixture_act` | `:80`, `:326`, `:354` |
| Schema `activation`; roles `spine_activation_registrar` and `spine_activation_invalidator` | `S/db/migrations/0129_notification_activation_store.sql:5`, `:6`, `:8` |
| Tables `global_source_epoch`, `campus_control`, `notice_bundles`, `notice_acts` | `0129:25`, `:31`, `:41`, `:71` |
| `activation.read_notice_authority_v1(uuid,uuid,uuid)`; the one definer, `invalidate_owned_source` | `0129:423`; `:500` |

**What the staged sender actually imports.**
- `entry.py:13–16` imports `ActivationRefusal, FixtureDecisionV1, WitnessedTenantV1, require_notice_authority`. `send.py:131` and `dispatch.py:145` import `ActivationRefusal, WitnessedTenantV1`.
- The sender SQL references `notice_bundles` (2 times), `notice_acts` (2) and `read_notice_authority_v1` (3), counted by `grep -o … | uniq -c`.

**The store has not drifted under the sender.** `authority.py` at S is 16942 B, `150ba9b0…`, exactly the pin the sender was authored against (`HANDOFF.md:36`). `0129` differs from the frozen store SQL (56023 B, `02b461c2…`) only in its header comment and its `schema_migrations` registration (`diff`, exit 1, hunks `1c1` and `675,676c675,678`).

## D. Founder decisions and holds that bind it

- **Q84 / R284**, verbatim: *"Authorize the full bounded store integration lifecycle (Recommended)"* (`C/ANSWERS-Q84-Q85-Q86-RELEASES-2026-10-08.json`). Its packet preserves *"sole migration ordering, store-before-sender"* (`C/QUESTIONS-Q84-Q85-STORE-NORMAL-LIFECYCLE-2026-10-08.json`, `fa45fa43…`, question text item 5).
- **Q85 / R285** (one root fetch) and **Q86 / R286** (QG retry, consumed) do not bear on the sender.
- **PR314 is a presumed ruling, the hand's and not the founder's.** It reads: *"The six sender payloads wait for store landing and migration-slot release; no second number is reserved"* (`C/PRESUMED_RULINGS.md:4767–4771`).
- **Rulings 209 and 215** (ACT-1): *"Numbers bind the fictional campus"*; *"A recipient sees the seat's published name"* (`SETTLEMENT:106`, `:112`). Ruling 211, *"STOP stays per channel … STOP ALL exists"* (`:108`), bears on the STOP helper.
- **Ruling 201:** *"One words document; nothing waits; no real person reads an unseated word"* (`SETTLEMENT:98`). The disposition says *"No new outward words, template release, campus settings or policy duration is required to install this fictional unit"* (`D1-DISPOSITION:116`).
- **No real provider or recipient.** The activation sheet records ruling 136 (a real SMS provider brings a question back first) and ruling 97 ("Twilio and every other wire" closed) (`M:exchange/ACTIVATION_SHEET.md:296`, `:324`).
- **No activation-sheet line for ACT-1 exists on main.** `grep -i 'ACT-0|ACT-1|enclosure|seat name'` over that file returns nothing. Ruling 195 makes that line owed.
- **Fictional data only, and it holds.** The witnesses and fixtures carry only `555-01xx` numbers (0101, 0102, 0196–0199) and 9 addresses, all at `example.edu`. My phone regex found no other phone shape. That regex is the limit of this check.

## E. The smallest honest buildable unit now

**What it owns** (`D1-DISPOSITION:75–80`): the sender migration (next slot), `notify/send.py`, `dispatch.py`, `entry.py` (new), `locking.py`, and `packages/spine/tenancy.py`. None of these six is among the 14 files `tools/stranger_sources.json` binds. Those 14 are: tests `__init__`, `db_util`, `local_tsa`, `stranger_capture`, `test_capability_ledger`, journeys 1–5, `test_living_loop`, `test_third_party_verifier`, `tools/stranger.py`, and `verifier/verify_libration_export.py`.

**Migration.** Yes, one is needed. Lanes: *"S is the stack's migration queue: one migration-bearing unit in flight, numbers assigned at integration"* (`SETTLEMENT:124`). The STORE holds 0129. FD1c also claims 0129 provisionally (`4f1e60bf9` on `claude/fd1c-python-4855`). By D1-DISPOSITION:68, the sender may be **staged** but must not reserve a number.

**Stacking on the composition branch is mechanically possible but cannot be honestly green.** The six files apply to unchanged paths, and the store interfaces match the authored pins. But four source-derived breakages follow. I ran none of this; each comes from reading the code.

1. **Main's callers break.** `require_context` raises `CONTEXT_INVALID` unless a `WitnessedTenantV1` is supplied (`entry.py:54–56`), and it runs first in `run_send` (`send.py:660`). `worker._dispatch` passes neither that nor a guard connection, and its adapters are FakeSMS-type (`M:worker.py:862–864`).
   - `worker.py:871` catches each item, so sends would silently become `refused`. `release_deferred` at `:883` is not wrapped.
   - Every journey drives `worker.beat`, so J-3 and the sending legs of the others would go red.
   - 30 files under `packages/spine/tests/` named `test_*` mention one of the five entry points by whole word (`git grep -l -w … main`). The count includes docstring mentions. Two of them are bound: `test_journey_4` and `test_living_loop`.
   - Changing the bound files or `db_util` means re-binding `stranger_sources.json`, which the LED branches 4842, 4861 and 4873 also touch.
2. **The email leg is refused.** `admit_transport` refuses any `email_adapter` (`entry.py:412`), so main's cascading email leg (the D3 email channel) is lost unless it is reconciled.
3. **The ride-back ask's send bypasses authority.** `ride_back.py:636` calls `adapter.send` directly, outside the sender. With a `LocalSmsReceiptV1` adapter it would fail, because that adapter's `send` requires an `entry` argument (contract `:51`).
4. **The STORE gate refuses the sender SQL.** At `d1f0cba2d`, `check_d3_privileges` demands exact set equality for spine_app's privileges on `activation.*` and for all EXECUTE in `activation` (`S/db/apply_harness.py:846–860`, constants `:506`, `:559`). The sender SQL grants spine_app SELECT and column INSERT on `activation.notice_delivery_admissions` plus EXECUTE on nine activation functions (`01NN…sql:411–431`). The D3 check would report those as unexpected and refuse.
   - Curing that is a checker edit in `db/apply_harness.py`. That file is not in `SEALED` (`M:tools/session.py:108–121`), but it is a gate and gets a bypass door (rulings 64 and 123).
   - The sender SQL has no definer (`grep -c 'SECURITY DEFINER'` = 0). It does `CREATE OR REPLACE spine.delivery_moves_are_lawful()`, whose last definition on main is `0089`.

**Contested files and units:**
- `worker.py`, `ride_back.py`: ACT0 (`claude/act0-product-4870`, +47/−12).
- `ARCHITECTURE_MAP.md`: `test_archmap.py` exists, so the new `entry.py` presumably forces a regeneration. The map is also touched by STORE, FD1c and ACT0.
- `db/apply_harness.py`: STORE (4843, 4850, 4859, 4862, 4866) and FD1c.
- `stranger_sources.json`: LED.
- In the program, LK-2 touches `notify/dispatch.py` (`PROGRAM-PHASE-1.md:446–452`), DL-2 touches `notify/send.py` (`:471–477`), and DL-5 touches `worker.py` (`:490–496`).
- These come from a scan of the 40 most recent local branches.

**Recommendation.**
- **First (buildable now, stacked on `d1f0cba2d`, no number reserved):** brief an **investigator, not a maker**, to plan the sender's caller seam. The plan should cover:
  - wiring `worker._dispatch` and `release_deferred` to supply guard, context and transport;
  - the ride-back path;
  - the email leg;
  - fixture grants for the journeys and living loop;
  - the D3 constants;
  - re-binding and the archmap;
  - the end-to-end witness: J-3 through `worker.beat`, ending in a verifiable export, per the testing doctrine.

  The investigator should then write failure modes and witnesses red-first. Only then does the six-file maker build. The Codex native packages are fixture-scope evidence and do not run portably (`D1-DISPOSITION:98–100`); their failure modes (S1–S12 and D1-A–I, `:108`) seed the witness list.
- **Second:** wait for the STORE to land and the slot to release, then do all of the above as one unit. Two parts collide with existing rulings and records and go to the orchestrator, and the founder if needed: the email-leg loss and any decision to keep incumbent behavior for callers without context. That second choice contradicts the contract's selected refusal (`contract :33`).

## F. Unknowns

- Whether the staged files run on Python 3.12, which CI installs. Every recorded native run used 3.14.3, and I compiled nothing.
- What the email-leg and ride-back dispositions should be. No record decides either.
- Whether ACT-1's card should be re-scoped. Codex's reading (lane S, fixture-only authority) differs from the settlement card (lane M, done-means unmet). The records do not show the founder adopting it.
- Whether the composition's two pending founder decisions change any interface the sender consumes. I did not read them.
- Whether the S1–S12 residuals are already covered on main by incumbent tests. Not established.
- The public `RESULT.json` files and raw private results live in C. None are on main, and the raw private ones are not portable.
- Whether each journey would go red exactly as described. I inferred it from source; I did not run it.
