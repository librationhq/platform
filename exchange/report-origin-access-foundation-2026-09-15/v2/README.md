# Report ancestry v2 candidate

2026-09-15. T0/off-cliff, exchange-only maker preparation. V1 and its independent refusal remain frozen. This successor cures the measured A→B→C privacy defect: shredding intermediate B now withholds both the retained claim and prompt hash. **41/41 component methods pass. Complete installation under the tested narrow maintenance role fails and remains unqualified.** Independent reviews and integration remain owed; this is no landing or enactment approval.

## Exact subject

| Artifact | SHA-256 |
| --- | --- |
| `source-manifest.json` | `49fa010fec4dd986d902fece90dc98b458c0325f2f18738da55ff93d48592d58` |
| `v2-only.patch` — two changed targets relative to frozen v1 | `4dffa4815ac472e1895a512f9545cc1fc393ec41710a5a4e4b6dc04a942b5056` |
| `own-delta.patch` — four total targets relative to actual original files | `387c891479b79af5e98d0995020aa7e2a9eaf38241dcedf344733c8c6070dbb2` |
| Candidate0131 | `20406a23b240de40b1fddc7cc6738f7405e62391ce2c666b0ed4cd8970f14b5e` |

Only migration0131 and new `test_report_visits.py` differ from v1. The inherited `test_report_origin.py` and normative `test_console.py` are byte-identical. All60 historical producer dependency bindings were verified. Both patches were actually applied to finite owned copies with zero fuzz/offset and exact resulting hashes; see `verification.json` and reconstruction logs. No cumulative numbered67 composition is claimed.

## Narrow mechanism

Finite source inspection found no reusable exact report-movement history: the actual intake's `report.received` payload omits report ID, AI source refs name UUIDs, and existing generic merge event payloads do not establish actual membership changes. The candidate therefore adds only the immutable set `report_card_ancestry(tenant_id, report_id, card_id)`. It holds no narrative, actor, clock or ordering. Repeated actual visits collapse. There is no FK retaining raw reports or visited cards.

The existing AFTER INSERT reservation trigger records the final actual birth card. An AFTER UPDATE trigger records each actual changed card in the same transaction. The edge insertion guard joins the current report and card by tenant; direct INSERT cannot name an unrelated card, wrong tenant or missing report. Existing report identity/origin immutability and globally unique UUID reservation remain. Raw deletion remains possible under existing rights, and UUID reuse remains refused. All new guards are ALWAYS and INVOKER; no definer or trigger-depth exemption is added.

The existing evidence predicate now requires birth/current edges and checks every retained visited card. A missing visited card or a shredded visited-card DEK withholds claim and hash together. Current report shielding, malformed/missing/empty source checks and target-card shred behavior remain. Legacy origins stay NULL: later movement or a direct observation never supplies missing history. No historical visits are guessed. New-ID copies of arbitrary text remain outside this UUID ancestry mechanism.

Both new tables explicitly revoke all app table privileges then grant INSERT only, independent of the migration creator's default ACL. ENABLE/FORCE RLS remains. The existing view owner receives only the required origin/ancestry column reads; no new human role or report permission is introduced. Direct edge/reservation insertion is not a permission or proof of complete ancestry.

## Migration visibility and the measured deployment boundary

The v1 superuser/BYPASS attribute test is replaced by actual source ownership, ENABLE/FORCE, app exclusion from the applying role and refusal of restrictive source policies. Under the existing ACCESS EXCLUSIVE source locks, temporary owner-only SELECT policies expose both source tables and an owner-only INSERT policy permits reservation seeding. All three policies are removed immediately after the two seed statements, in the same transaction. Reservations are seeded from observed identities only; origins and visits are not backfilled.

The local complete-migration diagnostic uses an actual NOSUPERUSER/NOBYPASSRLS role owning reports/ai_runs, with schema USAGE/CREATE and REFERENCES on tenants. It has no membership in the view owner; the app cannot become it. **The first failure is42501, `must be owner of table tenants`, from the preexisting RI DDL hardener attempting `ALTER TABLE spine.tenants ENABLE ALWAYS TRIGGER ...` when the first new FK is created.** This occurs before reservation seeding and view replacement. Full rollback removes the origin column, both new tables and all temporary policies; source FORCE/ENABLE and the event trigger remain unchanged. Post-rollback app reads remain tenant scoped.

No broader grant, event-trigger disable, FORCE disable or bypass was attempted. Existing view ownership is another recorded prerequisite that this failed execution did not reach. The root's separate temporary-policy mechanism evidence is a dependency, not proof that this complete migration works under the narrow role. AWS customer event-trigger support is not equivalent to these local ownership/internal-RI capabilities. **Neither RDS impossibility nor hosted compatibility is established here.** The broader privileged migration/deployment work remains owed.

## Actual evidence

| Record | Result |
| --- | --- |
| `baseline-01` | Exact independent multihop method on v1:1 method,1 assertion failure,0 errors. |
| `candidate-01` | Ancestry version:39/39. Its exact SQL, runner and new tests are preserved before portability edits. |
| `portability-01` | Complete narrow-owner migration:1 method,1 qualification failure,0 errors; rollback/scope checks passed. |
| `candidate-02` |40/41 passed. Exact independent role-fragment probe got42501 with a schema-USAGE diagnostic instead of the expected generic refusal. Source and log preserved. |
| `candidate-03` | Final exact bytes:41/41,0 failures/errors. Catalog namespace/relation joins preserve the generic precondition refusal without granting schema access; the independent probe was unchanged. |
| `portability-02` | Final exact bytes: same complete-migration ownership failure,1 method/1 failure/0 errors; rollback/scope checks passed. |

The final41 split is22 inherited origin,10 new ancestry/ACL/seed,4 byte-identical independent reviewer methods and5 maintained console methods. Subtests are not counted as separate methods. `replayed/probes.py` is exactly SHA `8ede51eb3bdd665fce27695010612a637a9884b38f39356e72c66da40474ae4b`; the inherited role method's old name does not establish a general role-attribute law after this change.

New witnesses cover A/B/C shredding, repeated/no-op/rolled-back visits, competing moves with actual lock waits in commit and rollback orders, same-transaction copy/moves, forged edge/tenant attempts, legacy nonpromotion, raw cleanup, replica mode, exact app ACLs, and two-tenant legacy identities/reference conflicts without origin claims. Existing identity/default/trigger-assigned IDs, copy/birth, deletion/reuse and stale snapshot witnesses remain.

Every fixture used exclusive worker4318/loopback9819, Python3.12.14, existing pinned PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`,1GiB/2CPU/256PIDs and no pull. Absence/image/port preflight and exact label-checked container/volume removal are recorded; none remains. Inputs were checked unchanged. Reproduction uses the existing Python environment with `run.py --record=NEW`; `--portability` deliberately reports the failed install qualification, and `--baseline` replays the multihop red. No broad suite or gap checker was run.

## Remaining scope and copy

Historical128 plus isolated0131 is a component fixture, not gapless installation or P0 integration. Frozen originals, parked P0 and allocations are unchanged. Full current authorization after waits, all writer lock coordination, zone/officer/purpose authority, full HTTP correction access, complete retention/DEK immutability, future merge behavior, performance at deployment scale and the separate adversarial examination remain unqualified. Legacy unknown rows remain unavailable; this is not the completed protected recovery capability. Q11/Q12/Q13 and reserved initial enactments are unchanged.

One new internal diagnostic reads “Report ancestry requires its current report card”. It states a failed structural precondition without echoing supplied IDs, hidden ancestry, content or actor details. The existing generic migration refusal is retained. These are routine factual engineering diagnostics; that classification neither enacts D10 nor approves consequential action copy. No UI copy changed.
