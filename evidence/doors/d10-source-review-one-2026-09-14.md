# Independent D10 v2 review — 2026-09-14

D10-REVIEWER codex-d10-v2-review-one

**Guard disposition: REFUSED pending the narrow runtime-heritage census cure below.**
The seven routine-copy entries and four machine-context entries receive the
separate, exact semantic approvals below. Those dispositions do not approve
the guard, enact the authority amendment, ratify historical wording debts, or
authorize a landing.

I am `/root/d10_v2_review_one`, independently spawned to review this frozen
candidate. I made none of the candidate, product cure or catalog. I wrote only
this report and `v2/review-one-*` evidence/configuration. This was T0,
off-cliff, report-only examination of a future reserved safeguard/authority
change. No actual source, catalog, Git ref, gate, provider, protected material
or parked package was changed. The Card and Vision pins matched the supplied
values. No skill supplied an additional approval requirement.

The reviewed patch SHA-256 values, independently checked before examination
and again after testing, are:

- `candidate.patch`: `8f3a3a1b22ef6a47945914a71d35bd5b7221aa80336b35c844a1e034efa56082`.
- `../product-cure.patch`: `961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a`.

I read the v2 README in full, the proposed authority appendix, extractor,
catalog, relevant old/new guard logic, full product diff, A43 §0.3, the
server's password-retirement contract, and the complete executable source of
all four bound surfaces. The source inspection included the relevant existing
comments/markers; comment-stripped code views were used to inspect every
runtime use without confusing comments with rendering. I independently
applied the two patches only to an explicitly enumerated disposable file
overlay, and verified every entry's actual source instances and source hash.

## Finding: runtime class heritage is wrongly excluded as a type

**P2, required before this guard is enacted.** At
`console_strings.cjs:65`, the blanket `ts.isTypeNode(n)` exclusion skips
`ExpressionWithTypeArguments` in a class's `extends` clause. That node contains
a real runtime expression. The failure contradicts the new guard's explicit
claim to inventory runtime literals wherever declared; it is not merely the
documented exclusion of computed or imported wording.

My independent fixture was:

```tsx
function makeLabel(value: string) {
  return class { render() { return value } }
}
class Message extends makeLabel('Unreviewed words.') {}
globalThis.observed = new Message().render()
```

Under the frozen v2 scanner this yields `[]`. TypeScript 5.9.3 transpiles it,
and Node 22.23.2 executes it with `observed === 'Unreviewed words.'`. A second
parenthesized/type-asserted class-heritage case also escapes. Eight controls
using `satisfies`, `as const`, a destructuring default, a computed property,
JSX spread, a nested template, a decorator and a Unicode escape all expose
the same literal.

The limit of the finding matters. Appending the runtime fixture to the
proposed `ConsoleShell.tsx` leaves its literal census unchanged, **but its
old whole-source binding refuses**. Updating only that source hash preserves
the old instances, while the changed entry still requires fresh semantic
reviews. I have not demonstrated an unreviewed full-guard or landing bypass.
The defect is a missing authored literal in the promised census, which would
make a new fixed-copy mechanism invisible to occurrence accounting and leave
its discovery solely to whole-source review.

My preferred cure is to distinguish runtime class heritage from type-only
heritage: traverse the runtime expression and continue excluding the type
arguments. Keep the conservative syntax census; no expression interpreter is
needed. Second-best is a deliberate fail-closed refusal of unsupported runtime
heritage syntax. Silently treating this executable expression as a type, or
merely weakening the stated invariant, does not satisfy the candidate's
acceptance claim. Add a regression with executed runtime evidence and retain
the actual source-hash protection demonstrated here.

## What the revised controls do establish

The per-entry binding cures the earlier unrelated-count problem: instances
contain their own surface positions, kinds and text; the derived count is
checked against those instances; duplicate ownership is refused. W1–W6 each
remain a single adopted occurrence. Every machine record also binds the full
source, so reusing an old declaration in a changed rendering context changes
the required review digest. The exact classification reviews cannot be
carried forward merely because the words stayed constant.

My fresh review-evidence attacks refused double separators, parent segments,
a symlinked file, a hard link claimed as another reviewer, NFKC-equivalent
reviewer identities, a case-equivalent maker identity, and changed evidence
bytes. The positive control used two plainly synthetic identities in two
disposable files and was never installed as authority. The hard-link case
refused at the single-header identity check; I do not describe it as an
independent demonstration of the later inode check. The maker's existing
physical-identity tests also ran in the bounded suite.

Canonical path opening, regular-file checks and directory descriptors are
appropriate defenses for the declared evidence-reading boundary. Typed names
and digests establish record consistency, not the independence of actual
review events; ordinary reviewer provenance and the separate door control
remain necessary. This report's guard refusal and semantic approvals must
remain distinct in the landing decision.

The conservative census is more maintainable than the discarded partial
JavaScript interpreter. Its cost is substantial: a harmless comment or code
change invalidates source-bound approvals for that surface, and the four
machine records require contextual review. That cost is explicit and avoids
an implicit exemption for moved copy. Nothing here justifies expanding the
four ruled surfaces' historical docket or admitting imported/computed copy
without ordinary review.

## Exact semantic dispositions

These approvals concern the current entries, including their source hashes,
instances, classifications and stated behavioral bases. They take effect as
review evidence only under a properly enacted D10 boundary. They do not grant
that boundary themselves. No source or catalog change inherits them unless
the exact entry digest remains the same.

| Routine key | Independent classification and truth assessment |
|---|---|
| `seat:out` | Approve as a session-state/empty-state label. Only the explicit `whoami` HTTP 401 branch establishes this state. In this masthead it describes the browser's session, not all campus staffing. The cure prevents null or malformed successful bodies from claiming either signed-out or authenticated state. |
| `seat:unavailable` | Approve as an unavailable-read statement. Other non-OK responses, invalid JSON, malformed bodies and failed transport enter the error state. The wording does not invent the cause or say that no operator exists. |
| `posture:minutes` | Approve as the existing computed elapsed-time label for the sub-hour branch. It adds no response deadline or claim of clock synchronization. |
| `posture:hours` | Approve as the corresponding whole-hour label from 60 minutes to below 24 hours. |
| `posture:days` | Approve as the corresponding whole-day label thereafter. All three are evaluated from the supplied timestamp and local clock on render, clamp negative differences to zero, and are not a qualified continuously advancing clock. This approval does not establish operational timestamp accuracy. |
| `posture:error` | Approve as an outcome-limited error statement. The non-OK HTTP branch without truthy server detail supports “returned an error response”; it does not support the old claim of refusal or a claim that no effect occurred. The cure preserves uncertainty and does not automatically retry. |
| `signin:retired` | Approve as an instruction for an already-authorized sign-in interface. The login HTTP 410 contract is `_PASSWORD_RETIRED`, raised when the configured identity provider replaces sandbox-password entry. The fallback does not grant access or claim successful authentication. The existing campus-account link and historical shell wording are not ratified by this entry. |

D10-COPY-REVIEW seat:out 04fe39be92b71ef6ab635f1f797417da24476b44c888ff5e19ce5a708243fb0e APPROVE classification-and-truthfulness
D10-COPY-REVIEW seat:unavailable 8fbe95f7156785b1722bf150ce1d58e5db453fef6114bdb313166b1ab2b53cef APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:minutes 02f51fb1e9db659f8a3a47e95211706575b7b131c911040ea227aef02bb4a3e8 APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:hours c3a7d8a93133719246e314d07edf6c6b83e33b25f17fe49e008d936b404da98f APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:days 6614400f38f128f7a35fced552f8d6055260e2b6f480b187a63f591788370dc5 APPROVE classification-and-truthfulness
D10-COPY-REVIEW posture:error 693bcac599a59632834946f6a913e699d38cf0403a0d31c135355b8fc8ad0a7a APPROVE classification-and-truthfulness
D10-COPY-REVIEW signin:retired 8c1d4eb5fe479efafeabdcafbb73420945c69eac9b6828482e8bd4776e3c0fa5 APPROVE classification-and-truthfulness

I approve the four machine-context classifications for their exact current
instances: CaseRoom 107, ConsoleShell 115, Escalations 40 and Quarantine 48,
totalling 310 authored source units. These are neither 310 visible sentences
nor 310 newly ratified wording choices.

CaseRoom's instances are styles, DOM metadata/IDs, endpoint and wire-format
tokens, comparisons, validation syntax and lexicon lookup keys; I checked
their actual uses, including the `Entry` variant properties. ConsoleShell's
instances are the corresponding state/schema/HTTP/DOM tokens and the OIDC
destination constant; its seven routine fragments are separately classified
above. Escalations and Quarantine likewise contain metadata, HTTP, state and
lookup tokens, **plus their three existing visible `age()` unit templates
each**. A43 §0.3 explicitly puts those machine spans outside its candidate
wording. They are not invisible, and this technical classification does not
ratify their surrounding historical sentences or certify clock quality.

The four exact surface SHA-256 values are:

- CaseRoom: `0d876978cc3405b371ae5a75bf031c78c6b22d687cbf75d47df26dfa026bce39`.
- ConsoleShell: `3354a0b9e8e0554cedb94262ea196b20418e275e77781bf9833be8de3cbaa8df`.
- Escalations: `ba641301c68fe2b9ca1190cfc8149ac015ec5e447109849c1ce7fdf54d976a57`.
- Quarantine: `6fed48f1fbff543ca3f81440ab10ea59d4dd22723a008cd6527fb82e31b31a2b`.

D10-COPY-REVIEW machine:caseroom b135f74f4a1911585bae8a67329adce39b5efffe0f07001507ef27f6794929fb APPROVE machine-classification-and-source-context
D10-COPY-REVIEW machine:consoleshell c1a4e67650a8f9fd036e9bf5a31ccc66bcfd9e91c89f3cb3c972392aa5978e59 APPROVE machine-classification-and-source-context
D10-COPY-REVIEW machine:escalations cce9e89be3b75c4702c38729c6d6b089ead678e12a24918a37c24bb21a35cfe8 APPROVE machine-classification-and-source-context
D10-COPY-REVIEW machine:quarantine 9776984d54492b8c5d76b56ed4736e8481b7d7d32b38f343206e4adfdcc8fc74 APPROVE machine-classification-and-source-context

## Verification and limits

`python3 exchange/wording-enactment-2026-09-14/v2/review-one-probe.py`
independently reconstructs the finite patch overlay, checks the hashes and
instances, runs the bounded guard suite, drives my new syntax/runtime fixture
and identity cases, and deletes its temporary overlay. All 25 methods ran:
the authority method produced exactly 11 missing-semantic-review subcase
failures, the other 24 methods passed, and there were no errors. This is an
expected **red candidate guard**, not a green gate. Its own successful wrapper
exit only verifies that exact outcome and the independent probes.

The targeted product command was:

```sh
D10_PRODUCT=candidate PATH=/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin:$PATH web/node_modules/.bin/vitest run --config exchange/wording-enactment-2026-09-14/v2/review-one-vitest.config.ts --configLoader runner --reporter=verbose
```

It passed **56/56 ConsoleShell tests**, including the 200/malformed-seat
regressions and the 503 switch-error regression. The config redirects the
shell source and its test through the already prepared read overlay and uses
my separate cache; it does not replace the router or edit live product files.
This is Node 22.23.2/macOS ARM64 and jsdom with mocked transport, not real IdP,
browser layout, assistive-technology, Linux/CI or full-platform qualification.
The unchanged product cure is supportable within this bounded review, while
the complete guard candidate remains refused.

Evidence SHA-256 values:

- `review-one-probe.py`: `39fce50d0098bdb3f65ddb40d6b80971187e89e8dff6d8e9fd96fbde62a91d4b`.
- `review-one-results.json`: `4406ccced3cfd4d970b6a1e8716df64f90b2737e2251aa74f9845f9b8f3fdbeb`.
- `review-one-guard-output.txt`: `ba0af15b08af9f014986d8b62adfe13f4fe4f2f53f4fdf96f4951e23038eea59`.
- `review-one-product-output.txt`: `fae977551b35f574a60ad7e41d7a8bb3a2decc8b5cf732d34a7b66ad96739f33`.

No formal constitutional loop, full oracle, CI, §22 reseal, founder enactment
or landing ceremony was performed or satisfied by this review. No catalog
review references were installed. Stop the current guard candidate, cure the
specific executable-syntax omission and obtain a fresh disposition on the
changed guard. Preserve these semantic dispositions only for their exact
unchanged entry digests; preserve the actual refusal as history.

REFUSED — NOT SAFE TO LAND

Citation correction, measured before handoff: the blanket `isTypeNode`
condition is at `console_strings.cjs:60`; line 65 is the later child walk.
The fixture, cause, disposition and exact semantic digests above are unchanged.

REFUSED — NOT SAFE TO LAND
