*Saved verbatim by the orchestrating hand from worker 5075's SubagentHandback message (DOOR-AC10-b, the fresh ruling-64(b) and ruling-123 door over AC-10 at 09c46cbf5; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:13 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5075: bypass and ruling-123 door over AC-10 (maker 5021, branch `claude/ac10-crash-5021`, tip `09c46cbf5`, delta `a2eed0dfb..09c46cbf5`, four commits). Report-only.

**What I measured at the start.** I read the clock with `date`: started Mon Oct 12 01:43:41 IST 2026, finished 02:08:44 IST.
- W HEAD was `09c46cbf5f6f11f475c7acbbd8c7df8e0f5362a3`. `git status --porcelain --ignored` printed nothing.
- H HEAD was `a2eed0dfb`, with the hand's five dirty entries (` M session/HANDOFF_LOG.md`, `?? exchange/FLOOR-ENUMERATIONS.md`, `?? exchange/RULINGS_2026-10-11.md`, `?? exchange/digests/cost-ledger-2026-10-11.md`, `?? exchange/session-2026-10-11-claude/`).
- `docker ps -a --format '{{.Names}}' | grep -c 5075` gave `0`.
- I exported both trees with `git -C W archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. Checking the listings for walled names (`^(sheets/|exchange/founder-lane/|exchange/sealed-lane/)|DOSSIER|crucible/ANSWERS|(^|/)\.env$`) gave `0` for the tip and `0` for the base. I opened no walled path.
- I read THE_HANDOFF §8 and its index, and the maker's report in full.
- Local `python3` is 3.14.3; CI uses 3.12, which is not the same oracle.

## Item 1 — checkers touched, and the assertion multiset base → tip

`git diff --name-status a2eed0dfb..09c46cbf5 -- packages/spine/tests evals tools scripts .github db`:
```
A db/migrations/0129_an_ambiguous_send_reconciles_or_resends.sql
M packages/spine/tests/delivery_receipt_model.py
A packages/spine/tests/test_ac10_crash_replay.py
M packages/spine/tests/test_delivery_receipt_matrix.py
M packages/spine/tests/test_journey_3_recipient_guided.py
M packages/spine/tests/test_migrations.py
M packages/spine/tests/test_workorder.py
M tools/stranger_sources.json
```
The numstat matches the brief: +23/−0, +7/−2, +5/−1, +36/−9, +19/−0, +1/−1. Nothing changed under `evals/`, `scripts/` or `.github/`, and `tools/stranger.py` is untouched.

The AST count: an `ast.walk` over each `def test*`. "Calls" means `assert*`/`fail*` calls, compared by `ast.unparse` text. "Helpers" means `self._*` calls. "Markers" means skip/expectedFailure decorators and `skipTest` calls.

| module | tests | calls | helpers | markers | only at base → only at tip |
|---|---|---|---|---|---|
| test_migrations | 10→10 | 34→34 | 0→0 | 0→0 | none. Data only: `ALLOWED_WEAKENINGS` gains the key `"0129"` (22 comment lines + 1 key) |
| test_delivery_receipt_matrix | 16→16 | 64→64 | 137→137 | 0→0 | none. The constant `LAW` moves from 0089 to 0129, with 4 comment lines |
| test_journey_3_recipient_guided | 1→1 | 55→57 | 14→15 | 0→0 | base only: `assertIn('may not move outcome_ambiguous → queued', …)`. Tip only: `assertEqual(self._rows(notice)[TAM], ('outcome_ambiguous', 'the transport died after the bytes left'), …)`; `assertEqual(cur.fetchone()[0], 0, 'Tam was resent inside the window')`; `assertIn('may not move outcome_ambiguous → carrier_delivered', …)`. One helper added: `self._rows(notice)`. The UPDATE inside the unchanged `assertRaises(psycopg.errors.RaiseException)` changes from `SET state = 'queued'` to `SET state = 'carrier_delivered' … AND channel = 'sms'` |
| test_workorder | 76→76 | 316→316 | 225→225 | 0→0 | none. 19 comment lines only |
| delivery_receipt_model (data) | — | — | — | — | `STORE_EDGES` goes from 14 to 17 edges. 2 comment lines replaced by 5 |
| stranger_sources.json (data) | — | — | — | — | journey 3's digest moves from `6a16e7bf…` to `7c60ec26…` |
| new: test_ac10_crash_replay | 9 | 25 | 27 | 0 | — |

No skip marker was added anywhere. Entry 32 quotes every removal and replacement verbatim, before and after: journey 3's removed UPDATE and `assertIn`, the model's two comment lines, `LAW`, and the allowlist key. I checked each against the diff. What the entry describes but does not count is the matrix's behavioural consequence: per channel, three ordered pairs move from expected-refused ("edge") to expected-admitted. The tip's pair walk printed `admitted: 22, refused: 50, pairs: 72` per channel. 22 = 8 same-state + 11 + the 3 new edges; the three moves into `confirmed_read` are refused by the ceiling for sms and email.

## Item 2 — entry 32

The heading, quoted: `## 32 (provisional) · 2026-10-11 — AC-10's reconcile moves four checkers with migration 0129: the weakening allowlist declares 0129, the delivery-receipt matrix reads 0129's law and its model gains the three edges, journey 3's ⑤ is re-bound to the new law, and journey 3's stranger-source digest is re-bound (maker 5021, branch `claude/ac10-crash-5021`; rulings 64, 89, 123 and 235)` (CHECKER_CHANGES.md:727 on the tip).

The body lists five numbered moves under "Four checkers pinned 0089's edge set exactly, and each would refuse the cure:":
1. test_migrations
2. the matrix's `LAW`
3. the model's `STORE_EDGES`
4. journey 3's ⑤
5. the stranger digest

A trailing bullet adds the comment-only change to test_workorder.

Each before/after checked against the bytes at `a2eed0dfb` and `09c46cbf5`:
- (1) The key is +23 lines (counted: `grep -c '^+    #'` gave 22, plus 1 key line). True.
- (2) The `LAW` line before and after, plus 4 comment lines. True. The assertion it feeds (`live.strip() == body.strip()`) is unchanged.
- (3) The three edges are added, and the comment goes from 1 line to "as the trigger lists them:" plus four lines. True (+7/−2).
- (4) Quoted verbatim before and after. True.
- (5) Both digests are right, and the change is +1/−1. True.

I reproduced the recorded refusals:
- **test_migrations with the `"0129"` key removed, in a copy of the export:** `AssertionError: Lists differ: ['CREATE OR REPLACE FUNCTION'] != []` … `0129_an_ambiguous_send_reconciles_or_resends.sql: L6 — weakening shape(s) not enumerated in ALLOWED_WEAKENINGS: ['CREATE OR REPLACE FUNCTION'] vs [].` · `Ran 10 tests in 0.519s` · `FAILED (failures=1)`. I restored the copy (`cmp` gave 0).
- **`check_source` with main's contract over the tip bytes:** `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py`, exit 1. With the tip's contract: `PASS`, exit 0.

Against the register preamble (`:3`, which requires what changed, why, the doors, the revert command, and the digest that told the founder): what changed, why, the doors and a revert path are all there. **The digest line is missing** (entry 31 has one). The entry says **"Doors owed: an ordinary door and a bypass door (ruling 64's question …)"**, and I am that bypass door. It also marks the matrix and journey 3 as UNRUN by the maker; I ran both (item 7).

## Item 3 — `ALLOWED_WEAKENINGS["0129"]`

The mechanism is `test_no_silent_weakening_after_migration_zero` (test_migrations.py:1591–1624):
- The version is the file name's prefix before the first `_`.
- The SQL has its comments stripped with `strip_comments`.
- `_WEAKENING.findall` must **equal, as an ordered list, exactly** `ALLOWED_WEAKENINGS.get(version, [])`.

So the key admits exactly one `CREATE OR REPLACE FUNCTION` and no other flagged shape, in any file numbered 0129. That is exactly what 0129 carries: I diffed the two function texts and got `added 11 removed 1`, the same as the header says, and the file holds nothing but `BEGIN`, the function, the version insert and `COMMIT`. It is no wider in shapes. **But the key does not pin which function is replaced.** The body is pinned elsewhere: the matrix binds the live `prosrc` to 0129's text.

On collision I measured 13 distinct `0129_*.sql` names across 26 local refs, with no fetch. I ran the export's own `_WEAKENING` over each of the other 12. **None of them would pass under this key**: six carry no flagged shape (`[]` ≠ the key's list) and the other six carry GRANT, CREATE ROLE, ALTER FUNCTION or DROP INDEX. A wrong pairing is therefore loud today. A future 0129 that replaces exactly one function would pass silently under this key's comment. Two 0129 files side by side fail `test_migrations_exist_and_gapless` and the apply's primary key. The integrator has to re-key at landing, together with everything listed in A4.

## Item 4 — the schema widening, driven live

I started a fresh database from the export with `SPINE_TEST_WORKER=5075`, using the matrix class's own fixtures. Every probe ran in one transaction under `SET CONSTRAINTS ALL IMMEDIATE` and was then rolled back; the row read `('outcome_ambiguous', 0)` before and after. I ran the same probe on a fresh **base** database.

| direct UPDATE (owner and `spine_app` alike) | base | tip |
|---|---|---|
| `outcome_ambiguous →` queued / gateway_accepted / dispatched | REFUSED "no such edge" | **ADMITTED** |
| `outcome_ambiguous →` carrier_delivered / confirmed_read / failed / sending / endpoint_suppressed | REFUSED | REFUSED "may not move outcome_ambiguous → …" |
| two resends with no seal in one transaction (ambiguous→queued→sending→ambiguous→queued→sending) | REFUSED | **ADMITTED** `[1,1,1,1,1]` |
| notice → `expired`, then its ambiguous row → queued → sending | REFUSED | **ADMITTED** |
| `attempt_count` raised, then reset to 0 | ADMITTED | ADMITTED (no change from main) |
| CONTROL: notice → `expired`, then a **queued** row → sending | ADMITTED | ADMITTED (no change from main) |

Other measurements:
- `spine_app` holds UPDATE/INSERT/DELETE on `spine.delivery_projections`: `(True, True, False)`, which is 0116:50.
- RLS is enabled and forced: `(True, True)`.
- The table's only triggers are `delivery_moves_are_lawful` (BEFORE UPDATE, `enabled=A`, not deferrable) and the delete and truncate guards. Nothing else on the table looks at the notice's state, the resend count or the seal.

**Plainly: yes, the wall moved from the schema to the code.** On main the schema alone made a second send of an ambiguous row impossible for every writer. On the tip it admits one, any number of times, for an ended notice, with no `delivery.resent_on_ambiguity` seal, both for the owner and for `spine_app`. What stops it now is code only:
- `reconcile_ambiguous`'s window, measured from the mutable `updated_at`;
- its once-bound, keyed on the mutable and non-monotonic `attempt_count`;
- its ended-notice check, which reads the notice's state at the SELECT, outside the resend's transaction;
- the CAS, which checks only the delivery's state;
- `release_deferred`'s `n.state IN ('dispatching','notice_active')` filter (send.py:1185).

Disclosure:
- **What is disclosed:** the edge-level widening, in all three places — 0129's header ("THE THREE EDGES, AND NOTHING ELSE", quoting send.py:102), send.py's "ANSWERED 2026-10-11" paragraph, and entry 32 — and in the allowlist comment, which names the replacing mechanism (the drive) and its witnesses.
- **What is not disclosed:** none of the three says that the bound, the window, the seal and the ended-notice refusal now rest on code alone.

I judge this below the blocking bar. The widening is declared through the repository's own mechanism and its schema effect is stated exactly: three edges for any writer, and the other five exits verified refused. The two guarantees affected were never schema laws for sendable rows on main, as the CONTROL row shows. See A1 for the cure.

## Item 5 — ruling 123

- **Digests.** `git show a2eed0dfb:…journey_3… | shasum -a 256` gives `6a16e7bf691cbac6b291f421f005abd085a5b1a404a487c6865d25d49f2285e5`. The tip gives `7c60ec2639b57bd38edc1e76f89b40e3d3e62712ceeeb59c5bd1a5eec5ae40b5`, and the tip export's file gives the same value. The contract numstat is `1 1`. No other bound file is in the delta.
- **`check_source`.** Red with main's contract, green with the tip's (item 2).
- **The instrument is not weakened.** `stranger.py`, `required_ids` and the coverage set are all unchanged.

Ruling 123's conditions, one by one:
1. One digest per changed file: met.
2. The refusal recorded first: met in entry 32 item 5. I reproduced the message; the order rests on the maker's timestamp.
3. A register entry: met (entry 32, provisional).
4. A revert path: met.
5. His digest: owed after landing, and the entry has no Digest line.
6. The doors: the ordinary door must sign the same bytes (`7c60ec26…`), which I could not verify. This report is the second door's written answer.

Does the replacement assert at least as much? The old ⑤ asserted a refusal that 0129 now makes false by design, so it could not stay. The new ⑤ asserts three things:
- Tam unchanged inside the window. The beat whose `run_send` makes Tam ambiguous runs `reconcile_ambiguous` right afterwards, so this is live.
- Zero resend seals.
- `→ carrier_delivered` refused. This was already law on main, so it is a witness pointed at a different, existing refusal.

Measured against the new law it does not weaken: it adds the behavioural facts that the law change made relevant. Whether those assertions bite is unmeasured; see A5.

Should `reviewed_base` have moved? No instrument reads it: grep finds it only in the contract. The three earlier ruling-123 re-bindings (`47f862a40`, `c9388a566`, `50a7f269e`) each left it unmoved. It already did not describe journey 3: at `ac26388c` that file digests `9eca808b…`. Leaving it unchanged follows precedent.

## Item 6 — stale bound prose

- `test_journey_4_maintainer_recovers.py:62–63`: "`outcome_ambiguous` is terminal by schema, `delivery.resent_on_ambiguity` has no producer". Both are false on the tip, and the file is bound (contract digest `0856af7b…`).
- `test_send_worker.py:36–37`: "resend-on-ambiguity (the ratified `delivery.resent_on_ambiguity` awaits the reconcile worker)". False, but not bound.

My judgment is in A6.

## Item 7 — module runs from the export, one per call

All runs used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5075 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`.

| module | result | exit |
|---|---|---|
| test_migrations | `Ran 10 tests in 0.455s` / `OK` | 0 |
| test_schema_immutability | `Ran 5 tests in 21.897s` / `OK` | 0 |
| test_delivery_receipt_matrix | `Ran 16 tests in 65.993s` / `OK` | 0 |
| test_journey_3_recipient_guided | `Ran 1 test in 38.102s` / `OK` (one Starlette deprecation warning) | 0 |
| test_suite_integrity | `Ran 6 tests in 47.318s` / `OK` | 0 |
| test_tenancy_guard | `Ran 11 tests in 42.508s` / `OK` | 0 |
| test_stranger | `Ran 34 tests in 8.514s` / `OK` | 0 |

- `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- The person-data guard: I ran check 5's logic from `evals/check_landing.py` (`added_lines` per path, through `git diff --no-renames --text`, then the export's `packages/spine/pii.py` `non_fictional_pii`). Result: `person-data: clean over 1226 added line(s) in 12 file(s)`, exit 0. 1226 equals the sum of the numstat additions. No path is under `evidence/`, so no exemption applied.

## Item 8 — close

- W HEAD is `09c46cbf5f6f…`. `status --porcelain --ignored | wc -l` gave `0`.
- H's porcelain shows the same five entries.
- `docker ps -a … | grep -c 5075` gave `0`.
- The exports (`tip/`, `base/`, the sabotage copy `sab/`, both tarballs) are deleted.
- What remains in my scratch: `…/scratchpad/5075/` holds the scripts and run captures only.

## BLOCKING

**None.**

## Advisory

- **A1. The move of the wall from schema to code is disclosed at the edge level but not at the level of the guarantees.** The schema now admits an unbounded resend cycle with no seal, and an ended notice's resend, for owner and `spine_app` (item 4). None of 0129's header, send.py's docstring or entry 32 says that the window, the once-bound, the seal and the ended-notice refusal live only in `reconcile_ambiguous`.
  - The allowlist comment's "NOT A WEAKENING IN ANY OTHER RESPECT" is true of the trigger's text but reads wider than its effect.
  - Cure, the minimum: one paragraph naming those four guarantees as code-only, in 0129's header, in the allowlist comment and in entry 32.
  - Stronger cure, a design call for the ordinary door and the hand: guard `outcome_ambiguous → queued` in the trigger on `attempt_count` and on the notice's state. 0126 already looks up notice state inside a trigger. The once-bound currently rides a column the schema lets any writer reset (measured).
- **A2. Entry 32 is incomplete against the preamble and the count law (§3.3).**
  - It has no `Digest:` line.
  - "Four checkers … each would refuse the cure:" is followed by five numbered moves. Item 5, the stranger digest, did not pin 0089's edge set, and a sixth touched checker (test_workorder) sits in a trailing bullet. Define the count, or say six files.
  - Its revert is "`git revert` of the commit carrying this entry", but the entry spans `7be70b5b1`, `0165f9073` and `09c46cbf5`, and the harness is in `1e2ff22ea`. Name the revert at the landed sha.
  - The journey-4 false sentence (A6) is not among its owed items.
- **A3. The re-witness in `db/apply_harness.py` that the allowlist's reviewer's bar asks for is absent** (the entry discloses it as owed). The precedents for this same function, the 0088 and 0089 entries, each cite `named=` probes.
  - grep finds no `outcome_ambiguous` probe in apply_harness, so the `db-apply` row neither witnesses the three edges nor the control (`→ carrier_delivered` refused), and nothing there should go red either. That last part is read, not run.
  - The matrix's live pair walk, which I ran green, does re-witness every ordered pair at the store.
- **A4. The provisional number is baked into a bound file.**
  - Journey 3 names "0129" five times (lines 40, 53, 91, 144, 385). Renumbering at landing therefore forces a second ruling-123 re-binding of journey 3, with its own two doors.
  - The rename also touches: the file name, its `'0129'` version insert, the allowlist key, the matrix's `LAW` path (by full name), the model's comment, send.py (2 mentions), `ARCHITECTURE_MAP.md` and entry 32.
  - The key is not tied to a function (item 3), so the integrator must re-key it together with the rename.
- **A5. Journey 3's re-bound ⑤ has no recorded bite.** The journey's own sabotage list says "not yet re-sabotaged — owed".
  - By reading: the seal count is the assertion a window sabotage reaches.
  - The row-state assertion may survive a resend that dies again with the same detail (Phones keeps losing Tam).
  - Unmeasured; owed before the e2e claims signal under TESTING_DOCTRINE.
- **A6. The stale prose (item 6) is a defect this unit created, not a checker weakening.** Journey 4's sentence under-claims, and no instrument reads it, so it does not block from my vantage.
  - Because journey 4 is bound, the only cure is a ruling-123 re-binding of journey 4: a dated correction like journey 3's, a digest, and two doors.
  - I recommend doing it on this branch before landing, entered in entry 32. The alternative is a landing that leaves `main` with a docstring saying "terminal by schema" beside a migration that ended that; §3.7 ranks docstrings above banners.
  - test_send_worker's docstring is unbound: a mechanical line at landing.
- **A7. The new floor witness can be made vacuous.**
  - `SPINE_AC10_TRIALS=0` makes K1–K5 pass with zero trials (`assertEqual(runs, len(CHANNELS) * TRIALS)` holds at 0), and the only sign is a stdout line.
  - Nothing in `.github`, `evals`, `scripts` or `tools` sets it (grep empty).
  - Cure: refuse `TRIALS < 1`.
- **A8. Commit `1e2ff22ea` is red at its own tip** (the maker's red-first: `FAILED (failures=3)`, plus the latent fixture defect cured in `7be70b5b1`). A rebase merge would put a red commit on `main`. Squash, or land it after `7be70b5b1`.
- **A9. test_workorder's new comment has two problems for the hand.**
  - It cites `exchange/FLOOR-ENUMERATIONS.md` §AC-10, a file on no ref (absent at the tip).
  - It carries the floor sentence "100 concurrent CMMS search/create races…", whose only tracked home at the tip would be this comment. Its stated source is the founder lane `:74`, through ruling 257's one-act publication by the hand only.
  - The hand should confirm that FLOOR-ENUMERATIONS.md lands first, and that ruling 257 covers carrying the sentence into a test file. I did not open the lane, so the quote's fidelity is unverified.
- **A10. For the ordinary door, product claims that differ from the bytes.**
  - The ended-notice check reads the notice's state outside `_resend_on_ambiguity`'s CAS transaction. A notice ended in between leaves the row `queued` under an ended notice. `release_deferred`'s filter means it is never sent, but it is never withdrawn either.
  - The ended witness's docstring says such a row "would be refused at every release, and seal that refusal". send.py:1185 shows it is never selected at all.
  - The maker's report says the beat gains a `"reconcile"` key "only when something moved", but `any(reconciled.values())` also counts `waiting`, `exhausted` and `ended`.

## Could not verify

- Whether the ordinary door 5074 signs the same tip bytes (`7c60ec26…`), which is ruling 123's door condition. Also the founder's digest, which comes after landing.
- `db-apply`, the full oracle, and every module outside the brief's list: `test_ac10_crash_replay`, journey 4, test_living_loop, test_send_worker and the others. The brief named neither of the first two, so I did not run them.
- The maker's sabotages S1–S6, and the timing behind "refusal recorded first" (13:47:28Z). I reproduced both refusal messages, not their order.
- That the floor sentence in test_workorder matches founder lane `:74`. The lane is walled and was not opened.
- The bite of journey 3's new ⑤ assertions (A5). A sabotage run was not among the brief's named checks.
- Remote refs: the 0129 collision count covers local refs only (13 distinct names over 26 refs), with no fetch.
- CI's Python 3.12. Every run here was 3.14.3.

NO
SAFE
