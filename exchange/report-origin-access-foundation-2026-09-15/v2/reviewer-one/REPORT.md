# Independent report-ancestry v2 review one

**REFUSED — P2 test integration: ordinary discovery repeats the22 imported origin tests.** I found no new ancestry runtime defect in six own behavioral controls. This is a bounded independent review of the report-origin delta, which I did not author. My correction-operation work is separate and does not supply approval of this delta or its ancestors. No other current v2 review was read.

## Exact subject

README `b16d19bbd5dc2a196319974a85026d7b613e4fc2de4da6ff4954ffe494d06c58`; source manifest `49fa010fec4dd986d902fece90dc98b458c0325f2f18738da55ff93d48592d58`; migration0131 `20406a23b240de40b1fddc7cc6738f7405e62391ce2c666b0ed4cd8970f14b5e`. All four submitted sources and all60 frozen parent bindings matched. I inspected the SQL, tests, runner and patch changes. Both `v2-only.patch` (`4dffa4815ac472e1895a512f9545cc1fc393ec41710a5a4e4b6dc04a942b5056`) and `own-delta.patch` (`387c891479b79af5e98d0995020aa7e2a9eaf38241dcedf344733c8c6070dbb2`) reconstructed exact source bytes in finite owned directories with no fuzz or offset. `source-verification.json` records the actual checks; all bound files were rechecked after execution.

## F1 — P2: imported fixture class becomes an extra discovered suite

`files/packages/spine/tests/test_report_visits.py:7` imports `ReportOrigin`, a `unittest.TestCase` subclass, into the new module's namespace. The new `ReportVisits` class uses its named fixture helpers. Python's ordinary `unittest.defaultTestLoader.loadTestsFromModule(test_report_visits)` discovers both classes: **32 methods**, consisting of its10 intended visit methods and22 imported origin methods. `loadTestsFromTestCase(ReportVisits)` finds10.

The maintained maker runner explicitly selects `ReportVisits`, so its reported41-method run is not false. The integration defect appears when the new module undergoes ordinary discovery: it repeats the original suite and its fixture lifecycle in addition to the original module's own discovery. It adds unnecessary database/test work and makes the maintained module's discovery differ from the packet's intended test ownership. My unchanged predicate fails in both runs with `32 != 10`; no PostgreSQL failure or timing inference is needed to establish this finding.

The narrow repair is to import the fixture module and reference `fixture.ReportOrigin` for the finite setup/teardown/helpers, keeping the TestCase class out of this module's namespace. Preserve the runtime SQL. The maker should publish a separate successor and demonstrate ordinary discovery finds exactly10 intended methods plus relevant compatibility. I made no source fix.

## Own execution and boundaries

The final own run `pg02` executed7 methods: **6 passed,1 failed for F1,0 errors**,15.94 seconds. Passing controls independently establish:

- A temporarily missing intermediate card withholds both claim and prompt hash. The existing terminal-parent guard refuses committing that deletion with23503; rollback restores the prior readable state. This does not claim a committed missing-card fixture was installed by disabling a guard.
- A stale REPEATABLE READ report move waits for the actual winning backend, then refuses with40001 after its commit. No losing destination is added to ancestry.
- Rolling back an outer transaction removes its copied AI row and every transient report move. A later actual shred on a separate fictional report at that nonvisited card does not falsely withhold the original copy.
- A two-report card swap retains both card histories. A mixed copy with duplicate and uppercase-equivalent UUID refs withholds after an actual shred of either retained source domain.
- A failed savepoint rolls back its move; the app cannot delete ancestry. Subsequent copy and independent shred controls preserve the correct original history.
- Movement and direct current-card observation leave a legacy NULL origin unknown; the existing three legacy copies remain withheld.

The first run `pg01` had1 discovery failure and2 reviewer-fixture errors. The real shred correctly refused to erase content on an empty middle card. Its exact probe and runner are preserved in `pg01/`; `FIXTURE-CORRECTION.md` records the correction. The successor supplies separate fictional content for those two shred controls. Neither error is attributed to the candidate. No candidate, privilege or trigger was changed between runs.

Both runs used Python3.12.14 and only existing PG18 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`, assigned worker4319/loopback9820, no pull,1GiB/2CPU/256PIDs and label `report-origin-v2-review-one-2026-09-15-4319`. Both recorded absence/image/port preflight, label-checked container/volume removal and unchanged inputs. No runtime remains. The runner preserves frozen candidate precedence over historical original aliases. This is historical128 plus isolated0131 component evidence; I did not run the full41 methods again, a gap checker or an oracle.

## Mechanism, wording and unqualified duties

The actual-report AFTER triggers record the final birth and each changed card in the same transaction. The immutable set supports repeated visits without inventing ordering. The current-row insertion predicate refuses unrelated card or tenant edges; reservations retain UUID identity after raw deletion and missing-source references. The view's single statement requires known birth/current edges and checks every recorded visited card's current existence and shred state. Direct observation does not fill a legacy origin. These properties are consistent with the inspected source and the bounded controls above; they do not authorize an operator or prove arbitrary copied text's ancestry.

The SQL explicitly limits the app to INSERT on the two new tables, retaining ENABLE/FORCE RLS; the existing view owner receives the named column reads. The source migration's temporary policies remain owner-scoped, source tables are exclusively locked, and restrictive-policy/ownership/app-membership preconditions are checked. I did not disable a guard, grant a bypass or rerun a modified privilege environment to call installation successful. The maker's complete narrow-maintenance-role installation failure at the existing tenants RI hardener remains an explicit unqualified dependency; I did not independently rerun that failed installation. Neither hosted/RDS compatibility nor impossibility follows from this component review.

I independently classify the one new internal diagnostic, “Report ancestry requires its current report card”, as routine factual D10 wording in its23514 structural-refusal branch. It echoes no supplied identity, private history, content or actor, and creates no human authority. This classification is not D10 enactment or approval of consequential action copy. No UI wording changed.

Current authorization after waits, complete writer/access coordination, protected officer/zone/purpose roles, complete retention/DEK immutability, future merge semantics, HTTP correction access, deployment-scale performance, current numbering/P0 integration and the full adversarial examination remain unqualified. The six passing controls do not override F1 or convert the migration into a deployable platform. Only this owned review directory and disposable fictional fixtures changed; product/canon/Git, protected/parked sources, providers and other reviews were untouched.

REFUSED

Evidence precision, appended before handoff: the imported TestCase statement is at `test_report_visits.py:8`; line7 is the separate db_util import. The two-report swap probe actually shreds card A, which is retained in both histories. Its passing result does not independently execute a separate card-B shred. The source predicate checks every retained card, but the phrase “either retained source domain” above must not be read as two executed shred cases. These corrections do not change F1, the six passing method results or the refusal.
