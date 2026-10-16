Saved verbatim from 5207, REFUSED; not a qualified signature; 2026-10-16 20:21:17 IST.

Reviewer 5207 — T2, off-cliff, independent, delegated and report-only. I built none of this candidate. This is an R64(b)/89 bypass source review, not package approval.

**Qualification failure:** my frozen-tree byte audit exceeded the brief’s read boundary. It hashed all 1,974 tracked files, including 33 files under `sheets/`, four under `exchange/founder-lane/`, and six under `exchange/sealed-lane/`. The audit emitted no excluded file contents or individual digests. It made no writes. Nevertheless, the brief prohibited those reads. This report therefore ends REFUSED and must not serve as a qualified SAFE signature. The source assessment below remains useful evidence, with that limitation disclosed.

The registered brief matched SHA256 `9479d99b62dfcd72c04aed318eb4aaf56724923d90860b983e15209bdbf77f11`.

Aliases retain the brief’s meanings: `MAIN`, `WORK`, `C`, `U`, and `SOURCE`.

**Exact identities**

| Subject | Identity |
|---|---|
| MAIN HEAD; C HEAD | `f97e1c88b4b3584b5dadf40bdeb7f2a28b3dd5e4` |
| Frozen composition tree | `fce046d0a14bb75f673381a3939e04f559ae0a05` |
| Card, exact exclusive-marker span | `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a` |
| Vision | `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21` |
| U/REPORT.txt | `a05925e413aa0a3a27818a00220e4191f1d2f49b1e9309eafe5dd45f0c236175` |
| U/cure.patch | `ad143011050c158d9ed2bbaa8e16ffaab05e1d348762fc147305b6d814502726` |
| ReportPage.tsx | `c679b021c0e4e7a8547de37b7233944b4318f6281afd271308cf7245ce2f7602` |
| ReportPage.test.tsx | `d4788fcf844cda6a9a63f06afa2f4f6c5073ad9a26a0d59bca3ea946de6648d4` |
| a11y.test.tsx | `be551474e8d4a616ce87ecd82108e199e55199fe9d5471b796df89aa696fca3a` |

Opening and closing candidate hashes agreed. My first Card calculation accidentally omitted the newline immediately after the opening marker. Recalculating the exact exclusive-marker span produced the required pin above.

I read the entire 182-line maker report, patch and three final files: 414, 220 and 669 lines respectively. I retrieved frozen predecessors directly with `git show tree:path` and reviewed the changes against their unchanged bodies. I read the relevant router, SafetyLine, callback and receipt-admission paths, §5.8, and rulings 64, 89, 123, 147, 201 and 267. MAIN’s entry document, adapter and constitution equal the corresponding files already read in this checkout.

The static audit found exactly three changed tracked paths and 1,971 unchanged tracked paths, with no missing tracked files. An independent, in-memory patch reconstruction produced each final file exactly. No patch application or source mutation occurred.

**Written bypass answer**

**NO — within the exact three-path patch, I found no weakening of an existing check and no new bypass.**

No existing assertion was deleted or relaxed. The two original ReportPage test bodies remain byte-identical. Test selection, dependencies, lockfile, Vitest configuration, source contract, backend modules and console words remain unchanged.

This NO is a source assessment. Because of the qualification failure above, it is not the compliant independent signature owed by the integration ceremony.

**Every changed test/check and its obligation**

| Change | Before | After |
|---|---|---|
| `a11y.test.tsx` suite cleanup | Restored fetch mocks without explicit local cleanup | Unmounts with `cleanup()` before restoring mocks; existing assertions remain |
| MB-1 `send()` fixture | Returned the admission-shaped body for the render callback too | Returns the backend’s `{sealed: true, already_sealed: false}` shape for that callback |
| W1 admitted receipt case | Link, status containment, draft marks and no exposed IDs | Same obligations |
| W1 receiptless case | No receipt link or page mark; no exposed IDs | Same obligations |
| W1b admitted deflection | Emergency heading, correct receipt link, one page mark, no exposed IDs | Same obligations plus exactly one callback for the expected report |
| W1b queued deflection | Emergency heading, no link, no mark | Same obligations plus zero render callbacks after asynchronous flushing |
| ReportPage originals | Receipt custody/contest request; emergency contest renders and calls callback | Unchanged |
| Six new parameterized failure cases | No corresponding confirmation/recovery checks | Reject network failure, 409, 503, invalid JSON, false seal and missing dedup acknowledgment; preserve help; require deliberate retry and valid acknowledgment |
| New admitted/null case | No corresponding combined check | One POST for admitted guidance, accepted acknowledgment, zero POSTs for null queued report |
| Two new receiptless cases | No corresponding checks for new words | Null and empty receipts suppress new unseated feedback/control while emergency help remains |
| Two new late-settlement cases | No corresponding checks | Settling an unmounted request by resolution or rejection leaves the current surface unchanged |

The eleven added cases are six failure variants, one admitted/null case, two receiptless variants and two late-settlement variants. They are eleven cases, not eleven assertions.

The added helper mounts the production `routeTree` through a fresh router under StrictMode. It does not replace the product component with a mock. The admitted a11y callback assertion uses the exact expected URL; the queued assertion counts every callback suffix, preventing an unexpected report ID from satisfying that negative check.

**Behavior and false-green attack**

At `ReportPage.tsx:320–348`, both fetch and body parsing are inside the catch boundary. Non-OK responses fail. Confirmation requires a non-array object, `sealed === true`, and an explicitly boolean `already_sealed`. HTTP 200 alone cannot earn recording copy.

The request object is installed synchronously before awaiting fetch. Pending or confirmed requests for the current report prevent duplicate submission. Failed attempts permit a manual retry to the same endpoint. The button is disabled during retry, and the synchronous guard also protects before a UI update commits.

At lines 351–359, effect cleanup clears the active report. Reply handling requires both the active report identity and the exact current attempt object. An old request therefore cannot confirm or fail a newer attempt. StrictMode’s repeated effect setup sees the existing pending request and does not ordinarily issue a second initial request.

The tests exercise unmount settlement and StrictMode mounting. They do not exhaustively demonstrate same-instance report-ID transitions; that part of my assessment is static. The unmounted-DOM comparison also does not, by itself, prove the internal identity guard, because React already isolates an unmounted component. These are coverage limits, not weakened prior obligations.

A hanging request has no timeout or recovery button while pending. That limitation remains: the new manual recovery applies to settled failures. Guidance stays visible throughout.

At lines 364–411, emergency guidance precedes recording feedback. Neither acknowledgment nor retry gates calling. The former unconditional recording explanation now appears only after confirmed acknowledgment. The new copy claims recording of guidance, not human contact or human acknowledgment.

**Receipt gate and §5.8 limits**

The new feedback/control requires a non-null report ID and a nonempty receipt. The unchanged admission code reads `tenant.synthetic` and mints receipts only for a fictional campus. Mint failure leaves the receipt absent.

Consequently, receiptless fictional admissions also lose the new recovery feedback and button. Their callback rejection is caught, but this candidate supplies no visible retry path for them. This is an explicit limitation; it is not full §5.8 acceptance.

The existing callback locks the card, refuses incompatible or missing reports, deduplicates sealing, and returns the acknowledgment shape the candidate requires. It does not authenticate the caller or prove human viewing. This patch grants no additional authority to that callback.

R147/R201 draft discipline applies to the new member words. R267’s eleven locked console sentences are outside the changed paths and unchanged. No draft or candidate citation becomes main authority through this review.

**Runtime evidence, attributed**

The preserved original report is `WORK/5199/REPORT.md`.

> **[P1] The qualified full web run exits 1 with an unhandled rejection. The final package cannot receive my SAFE signature.**

The original raw log retains native-fetch `ERR_INVALID_URL`, reaching the old `ReportPage.tsx:317`. Vitest’s latest-test association is hedged. The queued fixture has a null report ID; the matching rejected URL belongs to the admitted fixture. The exact original interleaving remains UNPROVEN.

I inspected raw failure diagnostics and summaries in the maker’s captures. `negative.log` fails with missing router context (`isServer`): test setup error, not product RED. `negative-2.log` reaches the real deflection and fails nine cases for absent confirmation/recovery content. It independently distinguishes the proposed behavior; it does not reproduce the historical race.

The maker’s logs show 46 targeted cases passing, then 393 cases across twelve files passing, and a successful TypeScript/Vite build. The duplicated summaries come from two reporters. No unhandled-error section appears in those successful captures. Quiet captures record no oracle processes and no recent scoped captures.

These are maker observations. I executed no product tests, build, project imports, install, network operation or gate. I did not independently measure their exit codes or immediate loads. The six prior backend-module successes are not my runs.

**Source binding and integration obligations**

The cure leaves Journey 1 and `tools/stranger_sources.json` unchanged from C:

- Journey 1: `242f9825a3b384fc6f00c293b9fd6394153fab41b4d550e2638077dd2b512947`.
- Source contract: `21edaf01e1c5cced1c92cc1adb5035601697fd0aafd0821579fba72649a76e80`.

All fourteen existing contract digests match their corresponding files. The cure introduces no R123 re-binding and does not change required replay IDs. This does not approve EM1’s earlier composition binding.

Integration still owes an append-only checker-change entry naming the cure, its landing/basis, exact changed checks, compliant ordinary and bypass report paths, and rollback. It must retain the original refusal and failed captures. Historical PENDING statements receive dated dispositions rather than silent rewriting.

Rollback must restore product/checker behavior coherently while preserving register entries, evidence, banners, handoff records and immutable history; it needs a dated record, review and checks. The founder’s after-the-fact digest must name the cure and the applicable EM1 binding.

Composition, package inventories/digests, banner, qualified runtime finalization, full gate and CI remain owed. This report supplies no package approval or landing authorization.

Actual token usage and cost are unavailable. No further action is armed in this reviewer: explicit stop. The parent must obtain a replacement compliant independent bypass review before using a SAFE signature.

REFUSED
