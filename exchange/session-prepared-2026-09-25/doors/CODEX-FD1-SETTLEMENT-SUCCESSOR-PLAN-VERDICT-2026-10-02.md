# FD1 — independent settlement erratum plan door

**REFUSED — four finite witness-specification corrections are required before dispatch.** R196/R212 remain settled. The refusal concerns the proposed witness oracle and its bindings; it does not reopen the selected policy or require completion of all eventual unit duties before a bounded witness cut.

## 1. Basis and exact candidate

I read the complete successor candidate:

[CODEX-FD1-SETTLEMENT-SUCCESSOR-ERRATUM-2026-10-02.md](/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/CODEX-FD1-SETTLEMENT-SUCCESSOR-ERRATUM-2026-10-02.md)

- **33,985 bytes; 432 lines**
- SHA256 **`52e36bcdcec156f63e228df7c7dbb95b34ba707b91619ec6e16b9dbb882cf83a`**

I authored none of FD1’s plan, successor, witness or product. I remain their checker and must not become their maker.

This was T0, off cliff, read-only. Review clocks were **2026-10-02 12:54:53–13:02:32 UTC**. Requested model: **GPT-6.1 Sol High**; served-model and effort telemetry were unavailable.

Product reads used only `git show origin/main:<admitted path>`. The verified main ref was **`f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`**. Historical runtime results were reviewed as historical evidence; none was repeated.

## 2. Mandatory corrections

### FD-F1 — simultaneous try-lock contention invalidates the exact-wave oracle

**Affected text:** successor §7.3, lines 292–304; F10/F11 participation expectations; §7.4’s setup classification where applied to this schedule.

The plan releases three children together and requires each actual `drain_tick` to claim one row in that round.

Current `intake/worker.py:164–168` uses `pg_try_advisory_xact_lock`. A losing process immediately breaks out of that channel’s loop. It may correctly return without claiming a row. Four rounds can therefore fail the proposed oracle even when alternation and locking work correctly.

**Required cure:**

1. For the exact-wave case, keep three distinct, continuing live processes, but release one child at a time. Await its actual call, transaction completion and receipt before releasing the next child.
2. Each child makes one claim in each round. With validated budget, eligibility and row order, retain the proposed sets:
   - Round 1: O1–O3.
   - Round 2: E1–E3.
   - Round 3: O4–O6.
   - Round 4: E4–E6.
3. Add or explicitly bind a separate concurrent contention case to F19. Exercise actual callers against the same channel key. A lawful losing try-lock consumes no turn; after release, its continuing process must make a real recovery claim.
4. Distinguish lawful lock loss from import, startup, missing participation and genuinely expired harness deadlines. Do not label an observed lawful skip as setup failure.

Serial release controls the fixture’s command schedule; it does not implement a replacement product scheduler. The separate case preserves actual concurrent behavior.

**Falsifiable consequence:** a correct product may presently fail F10/F11 solely because one child owns the advisory lock when another tries it.

### FD-F2 — textual scope qualification cannot exclude supported UUID aliases

**Affected text:** §3.1, lines 48–70; §3.4’s supported-key claim; F12 and its fixtures.

The proposed scope key preserves raw tenant spelling. The two actual advisory expressions also use raw spelling:

- `damper.py:784–785`
- `intake/worker.py:164–166`

The plan correctly notices that canonicalizing memory alone would not fix different advisory inputs. Its remaining qualification is insufficient, however: supported alternate UUID spelling is an existing lawful-call case, not merely an unestablished configuration possibility.

The admitted incumbent witness, `test_tenancy_guard.py:301–336`, explicitly establishes that a genuinely uppercase UUID and its lowercase form denote the same tenant and that `assert_session_tenant` accepts the lawful alias. Root separately corroborated `_canonical` and the actual comparison in `tenancy.py`; I did not widen my source reads to that file.

Moreover, proposed T/U contain only digits. Uppercasing either produces the same string and cannot expose this defect.

**Required cure:**

- Choose and name the ordinary engineering correction that makes the actual advisory-lock inputs and process-turn identity agree for supported aliases. Normalize at the actual caller/key boundaries, rather than silently normalizing only the memory dictionary.
- Preserve lawful alias acceptance. Do not manufacture a canonical-only caller restriction or convert supported calls into refusals.
- Use a UUID with hexadecimal letters and a genuinely distinct accepted spelling.
- Exercise actual arrival/beat callers, with separate connections/processes as applicable. Record:
  - the distinct supplied spellings;
  - their same database tenant;
  - actual advisory-key inputs and observed lock behavior;
  - shared process-turn scope where applicable;
  - selected row IDs and no duplicate landing.
- Retain a genuinely different-tenant control. Carry the correction’s exact source allotment and incumbent compatibility obligation into the successor.

This is a bounded identity/locking correction, not a new founder policy choice.

**Falsifiable consequence:** lawful aliases can target the same tenant’s rows while using different textual turn scopes and potentially different advisory keys. Canonical-only fixtures cannot establish the promised tenant/channel serialization.

### FD-F3 — F08’s listed mutations do not necessarily redden F08

**Affected text:** F08 at line 264 and §8’s requirement that negative controls redden their named observations.

F08 currently asserts that the emergency target is eventually claimed within twelve windows. The historical recheck already records that FIFO/overdue-first behavior satisfies that assertion at window nine.

Therefore:

- Omitting the priority arm does not necessarily make F08 red.
- Skipping the tripwire overdue head while retaining the priority arm can still allow the emergency target to be claimed through that priority arm.

**Required cure:**

Keep F08’s eventual emergency-progress protection, including its historical green-at-main status. Correct the mutation map:

- Assign “always overdue / omit priority arm” to the exact law-wave or per-process phase assertion in F10/F11 or another explicitly named discriminating case.
- Assign omitted overdue lanes to their actual discriminating overdue-selection assertion, including F22’s LEP/normal sequence where applicable.
- State which assertion must fail for each mutation. If a mutation intentionally leaves F08 green while another case catches it, say so.
- Do not invent a new emergency waiting-time floor merely to force this control red.

**Falsifiable consequence:** the current wording can report a legitimate green F08 as a failed sabotage campaign, or claim discrimination that the asserted bound does not provide.

### FD-F4 — freeze the actual selection-receipt interface

**Affected text:** §7.3 line 304; §7.4 line 320; F14–F17/F23; §8’s per-process claim evidence.

Current `drain_tick` returns aggregate counts and age information, not selected row IDs. `drain_overflow` returns IDs for successfully drained rows, but that return cannot account for a selected row subsequently rolled back or quarantined.

The candidate requires exact per-process selections, pre-claim candidate observations and claim-versus-commit distinctions without specifying how the witness obtains them from these actual interfaces.

**Required cure:**

Freeze one literal observation contract before witness authorship. It must distinguish:

1. Actual selected-row receipt from the real claim query.
2. Successful local drain return.
3. Outer transaction completion or rollback.
4. Parent-side independent database verification.

A transparent, delegating cursor/connection observer is a possible ordinary witness mechanism: it must execute the unchanged real SQL, retain the actual fetched tuple and parameters, and never supply a fabricated row or implement selection itself. The successor must specify the chosen mechanism, its exact observation boundary and fields.

At minimum bind PID, scope, call/claim ordinal, query arm or fallback, actual `overflow_id`, and transaction outcome. Observe the overdue candidate set on the same connection while the actual channel key is held. Independent database checks then establish landing, survival or quarantine.

A serial parent-side before/after check can attribute committed cohort results, but does not replace selected-row evidence for rollback and poison cases.

**Falsifiable consequence:** twelve committed reports alone cannot prove which process selected them, and successful-return receipts alone omit the very failed claims whose memory effects F16/F17/F23 assert.

This is a finite interface clarification, not authority to add a production telemetry system.

## 3. Supported parts of the successor

The following survive this refusal:

- **R196:** FD1 carries D03/D04 in lane M; FD2 carries inbound idempotency before U5; FD3 follows MB1/OV1. Existing ledger duties remain.
- **R212:** memory alternation now, with actual several-process evidence; FD1b’s stored turn remains mandatory before the Phase 1 claim. Neither FIFO-only nor waiting for durability is the selected default.
- The correction that the historical toggle was **not refuted** is accurate. Window-three/window-five results remain historical one-process probe results.
- Advance after a nonempty selected tuple is recorded is a definite proposed claim-attempt boundary. The table correctly distinguishes empty/pre-row failures from obtained-row failures.
- Memory does not roll back with the inner savepoint or outer transaction. The successor expressly preserves that limitation and does not assert committed-delivery fairness.
- Per-process alternation is neither loop-index parity nor global alternation. Restart and single-claim-process limitations remain material.
- Ordinary overdue work and the protected priority arm both remain. No general FIFO assertion survives the selected road.
- R-A1 through R-A6 are carried at their proper scope, including corrected sabotage attribution, fixture isolation, registration, FD1b’s lawful state home, U5’s person consequence, and implicitly concatenated tenant-scoped SQL.
- `_CLAIM_SQL` identities independently match:
  - Evaluated string: **313 bytes**, SHA256 `bf3f18b912bc29cb250d436d363cfce8897d375730853f5f34777b12bfddb767`.
  - Source assignment without terminal LF: **377 bytes**, SHA256 `db7254b7f8316212422903f534f59dc8f1a5587615ff79d9184a109844d3e087`.
- Existing incumbent priority/order witnesses are preserved; the derived interval remains an instrument change with its own ordinary/bypass ceremony.
- Static focus loss, possible transient loss of guidance and unannounced elevation remain actionable design/acceptance work. The successor does not accept those harms.
- FD1c’s script-independent submission remains separate. Static safety markup alone does not fulfill it.

## 4. Presumed-ruling challenge

| Authority | Result of challenge |
|---|---|
| PR180 | The general lane distinction remains compatible. Its historical pair/queue state is not current evidence and cannot override R196 or the later settlement order. |
| PR184 | Its blanket “take the first recommendation” is not an acceptance rule for this successor. Settlement PR196 expressly replaces the cheaper-road rule where completeness/person protection was lost. Proposed interfaces still need this door. |
| PR192–215 | Four-tier assignment and the full unit ceremony preserve FD1’s P1 duties. Historical ordering does not lift specific holds or prove implementation. PR207/208 retain sabotage and nonmaker checking at their actual acceptance triggers. |
| PR225 C17 | The separate FD1c assignment correctly preserves initial script-independent submission and handling. It neither retrospectively changes R196 nor lets FD1’s safety-line interim claim full reporting access. |
| PR278 | Advancing the next ready FD1 preparation while GS is stopped is compatible with the settlement’s sequencing rule. It authorizes no GS retry, substitution, product write or witness run. |

R198/199 allow the unit’s exact ordinary prose and RED rows through their separate nonmaker checks; this plan door does not enact them. R201 preserves fictional DRAFT rendering and real-campus seating controls.

PS16 and PS21 were checked. No duplicate registration is needed. The proposed process counts, offsets, windows, waits and deadlines must receive their ordinary reason/reader/date/scope registration before a runtime assignment. They are unmeasured exercise settings, not ratified fairness floors.

No new reserved founder choice emerged.

## 5. Verified source identities and read limits

Complete historical records read:

| P-relative record | Bytes | SHA256 |
|---|---:|---|
| `investigations/fd1-front-door-PLAN-INV-4790/PLAN.md` | 43,857 | `feecb9ccceb103b5775616ad0e7930ea2966c518a61af2a7ae10eb95830e8a62` |
| `investigations/fd1-front-door-PLAN-INV-4790/PLAN-ERRATA-1.md` | 44,875 | `ac769cdb524a51c54447c449bed1b10c1c52df530556bf5e8525a6f090d4b2ef` |
| `doors/fd1-front-door-PLAN-DOOR-4803/REPORT.md` | 26,262 | `47859212a87733855c505269ca11496a9ab33d32ab41c9976d11e0632ee846aa` |
| `doors/fd1-front-door-PLAN-DOOR-4803/ERRATA-1-RECHECK-REPORT.md` | 14,794 | `e130b4febcbbcf55b20fd3fbd865cca695351a038fc1fbaf037f25602a12f3c3` |

The controlling current brief is **6,036 bytes**, SHA256 `1ac9faff2f4e5610b54f3b440793c80a8cfdd76148454f964abf35bfc807cf6c`.

Fixed-main containing blobs independently authenticated:

| Path | Bytes | SHA256 |
|---|---:|---|
| `packages/spine/intake/damper.py` | 78,102 | `27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a` |
| `packages/spine/intake/worker.py` | 13,178 | `d9e504c85decadd2af58825673c0deea66c1a9a0bb5f03bd3fda9571cab9be4c` |
| `packages/spine/intake/intake.py` | 9,666 | `a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844` |
| `packages/spine/tests/test_damper.py` | 122,065 | `dafaaf70255c20f5b8178a98652375b7038d0bd00d782399cb6b3db14afb678a` |
| `packages/spine/tests/test_tenancy_guard.py` | 40,962 | `005fefe6b04d05d8cea69f28dc20860b6000abbec1e37277fd10f3169cc2b40b` |
| `web/index.html` | 327 | `8a0d2b445a0d2fdc913182177e01c7638f58c5be49e3bfc500ec71682618e8c7` |
| `web/src/SafetyLine.tsx` | 766 | `8a8ad2f2b62f504bd3ebe1d570de3d46c6bb4a310d1ea7713281c05543ccfa17` |
| `web/src/ReportPage.tsx` | 8,878 | `4e7012b1d368474ae382bfda8479bac7535230438bf59b5a4e1a1e7436e78c51` |
| `web/src/main.tsx` | 326 | `dd37d6b7c1f4ee6dd7ee869afb772984d365d0cf3744f7f82d18e2991a348129` |

Hashes identify whole containing blobs; reads were bounded to relevant declarations, complete applicable functions and named incumbent assertions. The four web files were read whole. No app, router, database helper, migration or held-source execution followed their references.

Authority anchors were settlement Part III/Part V; whole R196 at 450–452, R198 at 462, R199 at 464, R201 at 468, R209 at 488 and R212 at 496; applicable whole PR180/184, PR192–215, PR225 and PR278 entries; PS16/21 and the register’s governing clauses. Historical unresolved B2 text yields to R212.

## 6. Next smallest action and closure

The next action is an append-only maker correction closing **FD-F1–FD-F4**, followed by this independent plan recheck. Then the distinct witness maker can freeze the corrected cases, observation interfaces, registered settings and bounded runtime-entry assignment.

Database custody, qualified interpreter/imports, runtime roles/context and the concrete D03 mounting cure remain exact later preparation duties. They do not demand another general investigation. FD1b/FD2/FD3/FD1c, design/AT/browser floors, map/instrument/binding work, sabotage, clone, CI and landing retain their own triggers.

No unit, floor or product is accepted here. No test, prototype, import, write, container, provider, network, Git mutation or guard retry occurred.

One early display filter failed to mask a short fictional phone fixture; I corrected the filter before subsequent output. The literal is omitted here. No real contact/private source was exposed. Truncated batches were completed with bounded follow-up reads; sanitized displays are not represented as complete raw reading receipts.

**Final disposition: REFUSED for four finite specification cures; R196/R212 choices remain closed. STOP.**