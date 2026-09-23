# Independent second review — member retained-record client

**Verdict: APPROVED for the bounded exchange client adapter only.** I built none of the candidate. I did not read the first review before forming this verdict. This is not a landing verdict, server-authority qualification, UI acceptance, or complete own-record journey acceptance.

Reviewed source: `web/src/memberRecord.ts`, SHA-256 `99d2e5a344278740797142f398fb0793a54e8addf79e0065bab15ff2bf868929`. Reviewed the complete source, 22 captured tests, implementation diff, maker evidence, referenced public scope types, and current cured backend projection. The backend module remains `0deb56f9185dea033b9324b4c55176e2e94346b6fa6688b630fe94fa39db8535`; composed app binding remains `619dfc007bb6b1739434bf4c7ba84f3070d8c756cc3dd5bf745cdec5a92747eb`. I hashed the app binding; this review does not independently examine the app implementation or qualify its runtime.

No supported blocking adapter defect remains in this review. Scope equality is enforced independently for tenant, member and current session. The request exposes only kind and opaque cursor; expected scope is local comparison data and never a credential. Successful responses require the bounded, closed versioned projection and no-store response directive. Error-status bodies are not consumed. Report dispositions, withheld reasons, notice lifecycle and delivery outcomes match the named backend, including the absence of an SMS/email comprehension claim. Returned objects are frozen copies; the adapter creates no record cache or persistence mechanism.

The timestamp parser compares microseconds without JavaScript millisecond truncation, preserves valid Python UTC year bounds, and intentionally allows live disposition time after the page's initial read clock. The cutoff remains an entry-key boundary. Unicode code-point counting preserves supplementary characters. The three-million-character parsing bound accommodates the tested complete page with the current non-ASCII-escaped JSON representation and the maker's control-character escaping case; it is not a proof over every equivalent alternative JSON encoding, nor a streaming memory limit.

Cancellation is rechecked after transport, body read, projection and the final asynchronous handoff. A late old request cannot clear the newer request's cancellation handle. The adapter can be reused after cancellation and cannot be reused after disposal. Already returned records remain the caller's responsibility; cancellation neither retracts them nor undoes server access auditing.

## Independently executed evidence

`RESULTS.json` records exact commands and finite input hashes. Cached Node 22.23.2, TypeScript and Vitest ran in reviewer-owned `review-two/web/`, with explicit `--configLoader runner`, one worker, two named test files, no install, and a 60-second bound per child. Both children exited normally. TypeScript exited **0**. Vitest ran **30 distinct tests: 30 passed, 0 failed, 0 skipped**. The maker's captured 22 tests and implementation were copied unchanged; the additional eight reviewer probes cover:

- Adjacent microseconds and equivalent fractional representations.
- UTC years 0001, 0099 and 9999, the year-2000 leap day, and invalid century leap days.
- A disposition recorded after the initial read clock, preserving live-state semantics.
- Twenty notices each containing 20,000 supplementary Unicode code points.
- An old scope finishing after a newer read without disabling the newer cancellation.
- Reader reuse after cancellation and refusal after disposal.
- Scope supersession at the final asynchronous return.
- Sanitized body-read rejection and a nested unexpected projection field.

`RESULTS.json` SHA-256: `a7b02a8eeafd7f80916fcc609fc140583bcce444988c157daa92cb4ed2fcb8e1`.

`probes.test.ts` SHA-256: `e140091f45a1a819afeff5b63e197bcc1c2696f112a64e0a322eab6cbcc1dd8d`.

`run.py` SHA-256: `22542d69c62c4c7f6107c4088a0456ccc3e037b2090c963978ea8e46809df841`.

All seven maker source/config hashes matched both live packet and captured candidate03 before execution, and remained unchanged afterward. Referenced code hashes matched. The maker's implementation-diff and result hashes also matched their manifest.

## Evidence correction and limits

The referenced backend README has changed since the client manifest: recorded `b9fbd3cbe5411c833adbce2eed3fa3d39460d4543e3dba8f686716e2e00520e0`, current `90dd3169028fbdffa4bd38f6e65353998339e1d3b2fc415da5b771ef3d29d7f8`. I verified mechanically that the exact old bytes survive as the prefix before the appended assembled-successor section. This is an appended evidence update, not code or response-contract drift. The old manifest is not silently described as matching the entire current README.

These were Node tests with fictional stub fetch. **No HTTP, API, database, browser, native cookie, UI, provider or server execution occurred in this review.** No product/canon, Git, parked package, vault or stopped investigation was changed. Caller integration must still bind to the existing ready context, cancel and clear displayed records on pause or identity changes, and restart pagination after a scope change. Backend provenance, synthetic notice-producer restrictions, redaction, retention/ownership after source retirement, audit sealing, actual delivery, appeals and departed-member access remain unqualified by this adapter review. Full oracle and all reserved enactments remain separate.

Explicit stop: this delegated review is complete; no further action is armed here. Root may use this approval as evidence for the exact bounded candidate and continue independently authorized integration preparation.
