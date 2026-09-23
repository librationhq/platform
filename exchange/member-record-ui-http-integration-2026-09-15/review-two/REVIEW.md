# Integration-test correction adjudication TWO

T0/off-cliff, source-only review. I authored neither this host nor this integration-test correction. Prior work on unchanged record-adapter/foundation dependencies and earlier host reviews is disclosed. No peer correction review was read.

**This is a legitimate expectation correction to the reviewed host contract, not a demonstrated product cure.** No supported refusal arises from this six-line addition.

The complete host source binds `ready` to `checked.view === state` (MemberRecordRoute.tsx:53). Its own `check()` records that exact snapshot after `owner.refresh()`; the Sign out handler instead invokes `owner.logout()` directly. Logout clears the report and publishes subsequent context through the existing owner, without certifying a fresh record-host check. Therefore its new ready snapshot must remain undisplayed until the offered host check completes. The README explicitly requires this boundary, and the existing test “removes displayed records when an external refresh starts and requires explicit host rechecking afterward” asserts the same intermediate instruction.

The failed integration expected the final unverified-record message too early. Its preserved DOM shows “Check your session before continuing.” and no record body. All 13 recorded Alpha requests returned 200; the failure is the missing expected text, not an HTTP refusal. Source and captures support the intermediate state, while its new focus/null-member assertions still require execution.

I reproduced the complete diff. Every original line and assertion remains in order. The correction adds the truthful intermediate prompt, focus and null-member checks, then activates the real offered Check session control before retaining the original final message, focus, null-member, cleared-draft and exact record-read assertions. It does not forge context, force a host state, remove a privacy assertion or weaken expected record access. Eighteen named source/configuration/fixture/API/harness dependencies are unchanged against the captured inputs.

Exact bindings:

- Host: `d8b1614a49c9e7baedcaa28264c91e4d8539dd73a112927914d7e4aa3007d401`
- Corrected test: `c8b9cc5d3525fd6b83f731ae694f9aa39dd3247942e6796dc970fc469d24ba45`
- Correction diff: `f567d7897145f195603ec88309f97d83689ed1e8f77ec7b862b201e7d9f92151`
- [Evidence](EVIDENCE.json): `a2dbbfd89bab7de86926e892e07be89ed79b884e5850ead60864d6db689b848a`

The actual run remains **37/38, TypeScript 0**. Its runner stopped at the failing test result before database verification. Six HTTP record observations do not establish the six exact staged access-row comparison. The corrected full 38 and that comparison remain owed; I executed nothing.

The correction's `fireEvent.click` does not assign native keyboard focus to Check session. Its final focus assertion covers this simulated sequence, not native tab/activation behavior. Native/AT, browser cookie enforcement, production notice provenance, full own-record rights and landing remain outside this adjudication. Prior failures remain preserved. Stop: this bounded review is complete.

APPROVED FOR BOUNDED PREPARATION
