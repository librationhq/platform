# FD1 — retained-cohort queue correction recheck

## 1. Verdict

**READY TO AUTHOR the bounded retained-cohort witnesses. The preparation correction passes at specification level.**

The appendix fixes the enqueue-after-wait defect and composes coherently with F12 and F19. I found no remaining specification defect in its preparation, release or failure boundary.

This is not runtime qualification, intended-red evidence, product acceptance, a measured fairness result, or whole FD1 acceptance. The four earlier specification cures remain controlling; they were not reopened.

## 2. Exact basis

Controlling brief, read completely:

```text
P/briefs/CODEX-FD1-QUEUE-CORRECTION-RECHECK-2026-10-02.md
3,129 bytes
SHA256 446e04c0c6e8feff9db8fe1a118336c35842b3da486b7b3e3149392b34fb9d07
```

Candidate appendix, lines51–159, read completely:

```text
P/investigations/CODEX-FD1-WEB-BINDINGS-AND-RETAINED-COHORT-CORRECTION-2026-10-02.md
27,958 bytes
SHA256 cc5d8472baafa2f43e99e38762c6da5ea0536bbd09a4981bb19f51a23548b70e
```

It composes with the unchanged successor and four-cure report:

| Record | Bytes | SHA256 |
|---|---:|---|
| Successor erratum | 33,985 | `52e36bcdcec156f63e228df7c7dbb95b34ba707b91619ec6e16b9dbb882cf83a` |
| Four specification corrections | 19,475 | `b010413b34b4f23190d53c547285a7bbad1b383b1e6618742970b07e82f6e8b4` |

Product basis remains fixed main:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

Final recheck clock: **2026-10-02 14:08:43–14:10:37 UTC**.

Requested model/effort: **GPT-6.1 Sol High**. Served telemetry was unavailable.

## 3. Preparation defect is cured

The previous construction allowed an ordinary cohort to age before later priority submissions. Those later real arrivals could drain the ordinary rows while ostensibly preparing the test.

Appendix lines98–110 instead require:

1. Empty owned fixture state, qualified sessions and no independent drainer.
2. All participating tenant/channel scopes filled before any overflow exists.
3. Twenty distinct real admitted submissions and committed filler records per scope.
4. The complete ordered overflow cohort enqueued while those fillers remain inside the unchanged 60-second admission window.
5. Zero nonempty queue selections during preparation.
6. A committed retained-ID, lane, order and eligibility snapshot.
7. Aging only after the complete cohort is committed, with no intervening arrivals.
8. A fresh transaction snapshot immediately before release, proving retained rows, actual overdue eligibility and zero landed count/headroom20.

This addresses both identified mechanisms:

- Arrival headroom cannot become available between the ordinary and priority preparation submissions.
- Tenant-wide backlog cannot cause a second scope’s supposed filler admissions to overflow, because every scope is filled before backlog creation.

Empty claim attempts remain recorded and cannot be mistaken for selections or phase advances.

Priority rows also becoming overdue is harmless here: the ordinary rows remain older, while the priority arm still has its distinct tripwire ordering.

## 4. Independent count and sequence check

| Case | Recomputed result |
|---|---|
| **F10/F11** | Twelve initial overflow rows; twelve serial worker claims. Three continuing processes produce the declared O/O/O, E/E/E, O/O/O, E/E/E rounds. No arrival intervenes between release commands. |
| **F12A** | `48 − 4 selected + 2 incoming = 46` queued rows. Four cohort-derived admissions; the two incoming arrival IDs remain separately identified outside the original cohort. |
| **F12B** | Each arrival removes one cohort row and adds its independently identified incoming row. Every scope therefore remains at48 queued rows; total144. Four cohort-derived admissions across T/web, T/SMS and U/web. |
| **F22N/L/T** | Four retained rows per independently reset atom. Initial overdue selection is respectively N1/L1/T1. The following law selection is T1/T1/E1. Aging all four rows does not erase either discriminating assertion. |
| **F19** | Five cohort selections: webO1, SMSO1, webO2, then SMSE1 and webE1. Web ends at `12 − 3 + 2 = 11`; SMS at `12 − 2 = 10`; total21 queued. Five cohort-derived admissions. |

These are specification calculations conditional on qualified fixtures and successful observed outcomes, not measured results.

### F19’s actual contention schedule

Lines139–153 now bind the holder and contender precisely:

- P1’s real web preclaim establishes its web law phase.
- Fresh P0 pauses after successful actual blocking advisory-lock acquisition, before selection.
- Continuing P1 uses the uppercase alias, progresses on free SMS, and loses the web try-lock without selecting or advancing web.
- P0 then selects webO2 and completes its real arrival.
- P1’s recovery uses the retained web law phase and its continuing SMS law phase.

The two incoming arrival reports cannot be confused with the five selected cohort reports. Tenant-wide backlog remains at least20 during both arrival admission decisions, supporting their required overflow outcomes.

The expected final window headroom is web17/SMS18 while those five new admissions remain in the current window. Runtime verification must observe the actual window rather than infer it from this arithmetic.

Actual canonical keys, lock receipts and the existing fixture collision check remain required. The losing try-lock is positive contention evidence, not setup failure or a missing phase advance.

## 5. Settings and failure boundary

The appendix explicitly proposes:

- Cap20 and a 60-second admission window.
- Two-second exercise overdue bound.
- Preparation≤30 seconds.
- Aging≥60.4 seconds after final enqueue completion.
- Whole case≤240 seconds.
- Existing ten-second readiness/command deadlines.
- Worker bound1 and arrival batch1 for the identified cases.

They require ordinary registration before implementation/run. They do not amend production floors or create a user-facing latency promise.

At the minimum aging wait, the declared preparation and twelve command allowances account for:

```text
30 + 60.4 + 12×10 = 210.4 seconds
```

The 240-second envelope leaves29.6 seconds for other case work under that calculation. This is a proposed harness budget, not proof that preparation, startup or verification will meet it. Longer waits consume that remainder.

The failure distinction is sound:

- Missing ownership/session evidence, lost or mistyped rows, timestamp ties, unexpected classifications, expired preparation, positive landed count, unexpected drainers or missed deadlines produce **FIXTURE_PREPARATION_FAILED**.
- Receipts are preserved and the exercise stops.
- No refill, backdating, clock substitution, re-aging or replacement-row splice repairs the evidence silently.
- A selection mismatch after qualified release remains behavioral evidence eligible for the intended-red verdict.
- Instrumentation or import/setup failures cannot substitute for that red.

## 6. Remaining obligations and next action

The next ready action is independent witness authoring and source/capture review. Before a separately authorized bounded run, qualify its actual interpreter/imports, owned database/schema, lawful sessions, fixture ownership, registered settings and cleanup.

Those are concrete requirements of this witness’s execution. Final clone/CI, whole-unit floors, maps, bindings, browser evidence or landing acceptance need not precede authoring this bounded witness.

Retain the distinction between a real selected row, local memory advance, nested completion, outer commit and independent database verification. The proposal establishes neither durable global alternation nor rollback synchronization. **FD1b remains owed under R212.**

No new product source was read during this final recheck. It reused the previously reviewed source basis and root’s bounded source confirmation, then independently checked the literal construction and arithmetic. No source edit, import, runtime, database, browser, container, network, provider or Git action occurred.

The separate web verdict remains separate. All specific holds survive. **STOP.**