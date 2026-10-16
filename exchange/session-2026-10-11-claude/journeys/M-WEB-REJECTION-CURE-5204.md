Saved verbatim from worker5204's returned report text, maker candidate only; 2026-10-16 20:15:28 IST.

5204 — WEB REJECTION CURE — INTERIM (2026-10-16 20:07 IST)
T2, off-cliff. Ordinary draft preparation in OWN only; no real-use activation.
Maker: delegated GPT-6.1-Sol high. Independent review remains owed.

Registered brief SHA256:
a6043294527c2b5618490fc177588c8e73133010ecec7bedfa7691a2b2efe04b
MAIN measured HEAD f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4
CARD_SHA256 e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a
Vision SHA256 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21
Original frozen composition tree fce046d0a14bb75f673381a3939e04f559ae0a05.

First causal finding
The original web-test.log (read whole, 735 lines) is RED despite twelve test
files and 382 test cases passing: one unhandled native-fetch rejection carries
/api/reports/report-7a2b-fictional/deflection-rendered, ReportPage.tsx:317.
Deflection sets sealed.current=true BEFORE an unhandled void fetch. A rejected
request escapes, and a failed or refused callback is never distinguished from a
confirmed render. The product has no truthful recording recovery path.

The queued test supplies report_id:null, and the effect returns on null. It is
not established as the request's origin. The preceding admitted W1b uses the
matching non-null report id. a11y at() reuses the production singleton router;
afterEach restores mocks without explicit cleanup, and admitted W1b waited for
DOM/link only, not its passive render callback. These are source-grounded
lifetime hazards, NOT a demonstrated exact interleaving. No reproduction of the
prior flaky race is claimed. A mocked rejection regression independently tests
the product failure path.

Contract and proposed delta
app.py456–565 accepts a confirmed web deflection only for a compatible live
report, locks the card, deduplicates one seal per card, and returns sealed:true
plus already_sealed:boolean. It refuses missing/live-incompatible reports.
ARCHITECTURE.md §5.8 requires immediate guidance and a recorded deflection.
No new automatic retry cadence is invented. The candidate handles rejection,
HTTP refusal, malformed JSON/body and missing acknowledgment explicitly; guidance
remains primary. Failed confirmation is uncertain (the server may have committed
before a lost reply). A deliberate retry uses the same idempotent callback. A
synchronous in-flight token prevents duplicate submissions; stale/unmounted
replies do not repopulate the current surface. Only the actual server body earns
the recording statement. No claim that a human was contacted/acknowledged.

R147 and R201 read directly at exchange/RULINGS_2026-09-30.md:174–178,470;
R267 read at exchange/RULINGS_2026-10-13.md:27. The new member words use existing
tokens and DRAFT — not seated; receipt link's DRAFT, not locked stays once.
app.py801–814 directly joins tenant.synthetic and mints a receipt only if true.
New draft feedback/control is therefore receipt-gated; a receiptless reply gets
no new unseated prose. LIMIT: fictional receipt mint failure also withholds this
feedback, because Result has no explicit campus flag. Rejection is still handled
for those replies. An API expansion is outside the authorized cure paths.
EM1 W1–W8 and TERM1 locked console words are untouched.

Prepared artifacts
source/ was created with git archive fce046d0a14bb75f673381a3939e04f559ae0a05
from C piped to tar, without mutating C. All 1974 tracked paths were compared by
git blob hash, in tree order, after additive tests: only the two authorized test
files differ. frozen-paths.txt, frozen-blob-hashes.txt and own-hashes-after-tests.txt
are the comparison inputs. The earlier export-blob-hashes-after-tests.txt ran
from C and hashed C itself; it is NOT OWN verification and is retained as a
disclosed mistaken measurement. own-hashes-after-tests.txt is the corrected one.

source/web/src/ReportPage.test.tsx has additive deterministic cases for rejection,
409,503,invalid JSON,false acknowledgment, successful/already-sealed retry,
single attempt under StrictMode/re-render, queued null gate, receiptless words,
and unmounted late settlement. Existing assertions remain.
source/web/src/a11y.test.tsx explicitly cleans up before restoring mocks, gives
the render endpoint its actual reply shape, awaits the admitted render callback,
and adds a no-callback assertion for queued null. Existing assertions remain.
ReportPage.candidate.tsx holds the product candidate separately; source product
is still original, preserving the failure-first run when the load check permits.
ReportPage.tests-first.tsx preserves the initial regression draft; later added
cases are in source and will be captured separately without rewriting that file.

Runtime and evidence to this point
No runtime before root's explicit interval release. Root released the sole serial
interval after 5199 completed and was told no further runtime.
quiet.py source was read before execution. Exact read-only quiet command needed
managed permission after sandbox ps PermissionError; identical-command escalation
was allowed. No actual denial was bypassed. quiet-install.log passed; immediate
uptime at20:05 was4.82/8.24/10.93. Own source/web npm ci --offline --ignore-scripts
exited0; install.log retained. No network install used.
quiet-negative.log passed but immediate20:06 uptime8.58/8.85/11.08 exceeded8.
quiet-negative-retry.log passed but immediate20:06 uptime15.71/10.44/11.59 exceeded8.
No tests started on either failed load precondition. No RED/GREEN candidate claim.
Original 5199/web-test.log remains untouched.

Pending next action
Obtain fresh quiet plus separate immediate uptime<=8; run additive regressions
against original product and preserve RED; copy candidate into OWN/source; run
targeted affected tests then full web and build once, each with fresh prechecks.
Export cure.patch against frozen tree and exact changed-path SHA256 hashes.
Root owns integration, ordinary/bypass review, package integration review and
all gate/landing choices. No commits, pushes, windows, full gate or source/main
edits outside OWN were performed.

FINAL ADDENDUM — 2026-10-16 20:13 IST (supersedes interim pending state only)
The product candidate is now applied in OWN/source. cure.patch is the final
three-path patch against the frozen tree; cure-candidate.patch is an earlier,
unverified preparation snapshot and is retained, not the delivery artifact.

Exact final changed paths and SHA256:
web/src/ReportPage.tsx
c679b021c0e4e7a8547de37b7233944b4318f6281afd271308cf7245ce2f7602
web/src/ReportPage.test.tsx
d4788fcf844cda6a9a63f06afa2f4f6c5073ad9a26a0d59bca3ea946de6648d4
web/src/a11y.test.tsx
be551474e8d4a616ce87ecd82108e199e55199fe9d5471b796df89aa696fca3a
cure.patch
ad143011050c158d9ed2bbaa8e16ffaab05e1d348762fc147305b6d814502726
FINAL_HASHES.txt retains these with package and lock hashes. All 1974 tracked
paths were hashed after the fix: only these three paths differ from the frozen
composition tree. The post-build hash list equals the pre-build final list
(cmp exit0). No tracked dependency, vitest setting, console word or source
outside the three paths changed. All existing assertions remain; eleven test
cases were added, not eleven individual assertions.

Additional preconditions/runs, sequential and in OWN/source/web:
quiet-negative-fourth.log passed;20:08 uptime14.70/14.10/13.04: did not run.
quiet-negative-fifth.log passed;20:09 uptime7.11/12.02/12.34:
  npm test -- --reporter=default src/ReportPage.test.tsx
  negative.log, start20:09:58,exit1;11failed/2passed across13cases.
  This was MY TEST SETUP ERROR: direct ReportPage mount omitted the router
  context SafetyLine's Link needs (null isServer). It is not product RED.
  Fixed only the additive helper to mount the production routeTree through
  a fresh router instance, under StrictMode; existing tests unchanged.
quiet-negative-2.log passed;20:10 uptime5.85/11.17/12.01:
  npm test -- --reporter=default src/ReportPage.test.tsx
  negative-2.log,start20:10:30,exit1;9failed/4passed across13cases.
  These are the absent confirmation/recovery behavior on ORIGINAL product,
  before candidate copy. Six failure variants, the success/null case and
  two late-settlement cases fail. Two original cases and two receiptless
  cases pass. This independently distinguishes product behavior; it does
  not reproduce or claim the precise original native-fetch lifecycle race.
Product candidate was copied into source only after negative-2 exited.
quiet-targeted.log passed;20:10 uptime5.15/10.40/11.70:
  npm test -- --reporter=default src/ReportPage.test.tsx src/a11y.test.tsx
  targeted.log,start20:11:03,exit0;2files/46cases passed.
quiet-full.log passed;20:11 uptime4.55/9.92/11.49:
  npm test -- --reporter=default
  full-web.log,start20:11:25,exit0;12files/393cases passed in29.76s.
  Split393=382existing+11added; duplicated summaries come from the two
  requested reporters and are not two runs. No unhandled-error section.
quiet-build.log passed;20:12 uptime4.20/9.17/11.15:
  npm run build
  build.log,exit0;tsc-b and Vite8.2.0 built117modules,409ms Vite build.

Preexisting jsdom canvas/scrollTo/experimental localStorage and act warnings
remain visible in the logs; no global suppression, blanket error handler,
settings weakening, skipped tests, added dependency or network call was used.
The raw failed logs and initial regression snapshots are preserved.

Final product behavior and limits
One initial request per actual report identity is guarded synchronously, even
under StrictMode. A retry is offered only after failure and disabled in flight;
the server's idempotent already-sealed acknowledgment is accepted. Both sealed
true and an explicit boolean already_sealed are required, not merely HTTP200.
Stale/unmounted replies are ignored using mounted identity plus request token.
No request is made for null report id. Emergency instructions stay primary,
and calling is never gated on recording or retry. The existing recording
assertion now waits for confirmed acknowledgment. New words require a nonempty
server-minted fictional-campus receipt and carry DRAFT — not seated; no second
DRAFT, not locked is introduced. No human contact/acknowledgment is claimed.

Residual risks/review obligations: the exact original a11y interleaving is
UNPROVEN. Explicit cleanup-before-restore and admitted-callback assertion cure
the identified test lifetime hazards, but no precise prior race is claimed.
Receiptless fictional admissions conservatively get no new retry feedback;
their rejection is handled but loss recovery stays limited. Browser lifetime
is not durable: leaving before confirmation still cannot guarantee a seal.
The server callback's existing source compatibility is not caller authentication
or proof of human viewing; this cure does not expand that authority. Formal
retry/clock machinery owed in §5.8 is not invented by this manual recovery.
R201 wording seating/activation remains the founder's later act.

NEXT: independent ordinary and bypass source reviews, package integration
review, then root's integration/gate choice. Maker has not self-signed. Runtime
work is complete; no further runtime will be started by5204 without root's word.
