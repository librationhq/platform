# Holds test timeout successor

T0/off-cliff, exchange-only successor to the frozen four-target Holds candidate.
Root's review found the adapted `_http_wait` still used SESSION
`statement_timeout`, although its connection was now pooled. This successor
uses `SET LOCAL` only inside that wait fixture. The separate short-lived blocker
connection keeps its timeout. The existing pooled transaction fixture records
`SHOW statement_timeout` before the method and requires the same value after it.
No new test method or checker is introduced. All production bytes are unchanged.

The source manifest selects62 files, with60 unchanged from the initial candidate.
Only `_http_wait` and `_pooled` differ in the two revised test files. The two-file
successor patch and cumulative four-file Holds patch reconstruct exact bytes with
zero fuzz/offset. All59 selected Python files compile. Production API digest
remains `2697c63534b346fe77e5073d2dc79b86f35e04e8b7a51dc130dfc7a4caa470f4`.

Actual runtime evidence:

- `baseline01`: the existing three-act lock/expiry/disabled-seat method completes
  its behavioral assertions, then fails the new pool cleanup assertion: timeout
  changed from `0` to `6s`. One method, one failure, zero errors;17.728s.284 inputs
  unchanged during the run; owned worker removed.
- `candidate01`: the attempted source replacement found two matches (blocker and
  pooled helper) and aborted before writing. The subsequent explicit-candidate
  run therefore repeats the unchanged leak. One failure;18.925s,285 unchanged
  inputs. This harness mistake is retained, not reported as a cure. The exact
  former bytes and explanation are in `preserved-source.json`.
- `candidate02`: the scoped LOCAL cure passes that same affected method;18.775s,
  285 inputs unchanged.52 review calls use one effective `spine_app` backend;
  pooled return is idle, tenant/owner-marker context is empty, and statement
  timeout is `0` before and after. Cookie expiration after real PostgreSQL waits,
  disabled-seat refusals, renamed-actor refusal, valid controls and changed-target
  refusals all retain the method's existing assertions. Worker4318/9819 is absent
  after ownership-label checked volume removal.

The initial candidate's53-method runtime pass and final isolation-method pass
remain historical evidence for the unchanged product. This successor reruns the
affected actual-wait method; it does not claim a new53-method runtime run. Normal
module discovery on final sources is still exactly53 unique cases (19+29+5).
Both existing finite collection/lifecycle checker methods pass over just those
three ordinary test files. No full suite scan or full oracle occurred.

Source manifest:
`0a9708b80be1fcf9f667dc9e24d3c17dbe4dcb99d9cc2fa3279a56a0e50dc054`.
Two-test-file patch:
`d45619f16a949d05236bb62a0cd029d9514920ed2ffac02798612c5a7c66b577`.
Cumulative four-target Holds patch over the common dispatch/session selection61:
`520c43cbdde1494f6bc9c42b8923fc6d560a387071af1e1bf54ffcce5f071e5c`.
The parent README/evidence manifest preserve full runtime scope, baseline
ownership failure, meaningful stale-refusal assertion correction, fixture
extraction and ordinary authored test details. This agent remains the maker.
Root supplied the review finding; no independent approval is claimed.

The existing Python/cached PG18.6 historical127, no-pull/resource/loopback and
ownership cleanup restrictions are unchanged. No production/canon, Git,
provider, parked campaign, vault or activation action occurred. The inherited
Holds IntegrityError-to409 mapping remains; XX000 rollback/recovery was qualified
in the initial candidate. All broader tenant-unit, actual server-pooler, current
migration, authorization and full-platform limits still apply.

Next action: root independently reviews the cumulative four-target candidate
with two nonauthors, accounts for every refusal, and composes the explicit delta.
