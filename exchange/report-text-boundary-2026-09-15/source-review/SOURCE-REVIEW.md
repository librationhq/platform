# Report-text representation — independent source review

2026-09-15. T0, off-cliff, report-only. No source implementation, application
execution, database action, provider call, or runtime finding is claimed here.
The parent owns the separate runtime witness and any proposed cure. The two
stopped backend tasks were not inspected or retried.

## Basis and freeze

The governing task basis is the unratified
`exchange/intake-decision-preparation-2026-09-14/ENTRY-CONTRACT-CANDIDATE.md`.
Its candidate status remains unchanged by this report. The selected source
manifest hash was measured as:

```text
f0ea3464fa33b7935ab899a033a393de94ecb9de34f4d1e2931f05da493b3eec
```

Below, `F/` means
`exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/files/packages/spine/`.
Measured file hashes agree with that manifest:

| Source | SHA-256 |
|---|---|
| `F/api/app.py` | `3a548195bfcb493574083a2f8dc9c7e4d0e9245f4005d5567723a22f3e86493d` |
| `F/intake/intake.py` | `a158dfda4f57125a4141060d305657b0d28c8acad9be3cea768fc8e49ad371e7` |
| `F/intake/receipt_intake.py` | `cd5870fa319c5dec23078ca5b9d238176cd0794382596801fb2bf999e20c8a2f` |

The unchanged `packages/spine/reasons.py` measured
`0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f`.
Only `_validate` was AST-extracted from frozen `F/intake/damper.py`, with the
parent's explicit authorization to resolve this direct dependency. Startup
instructions and the constitution Card were read; the required Card constant
and Vision hash matched the prescribed pins.

## Exact source observations

1. **The application predicate establishes presence, not representability.**
   `F/api/app.py:152` bounds `content_text` to 0–20,000 characters. Lines
   162–168 accept a value having any visible character, or exactly `''` when
   `affirmative_emergency_request` is true. The affirmative field is a
   `StrictBool` at line 154. `packages/spine/reasons.py:94–102` implements the
   visibility predicate as
   `any(c.isprintable() and not c.isspace() for c in reason or "")` and does not
   change its argument. A visible character therefore suffices even when another
   character in the Python string is NUL or a surrogate. This is a statement
   about these predicates, not proof that every HTTP parser reaches them with
   such a string.

2. **The receipt validator adds no per-character encoding test.**
   `F/intake/receipt_intake.py:64–67` delegates to `damper._validate`, permitting
   the empty exception only for `affirmative is True and content_text == ''`.
   Frozen `damper._validate:447–449` checks `str` and the same visible-or-empty
   condition. Lines 78–80 of receipt intake return the original `content_text`.
   The contact and timestamp normalization there does not normalize narrative.

3. **Both persistence representations receive the supplied narrative.**
   `F/api/app.py:491–496` forwards the text and affirmative flag to
   `submit_received_report`. `F/intake/receipt_intake.py:180–188` copies the
   normalized fields, serializes them with `json.dumps(payload)`, and inserts
   them into `spine.intake_overflow.payload`. That column is `jsonb NOT NULL`
   in `db/migrations/0004_intake_and_cures.sql:128–132`. The later
   `intake_report` inserts `content_text` directly into `spine.reports`, whose
   original declaration is `content_text text NOT NULL` in the same migration.
   Its content commitment receives the same text before the report insert.
   No escaping/decoding representation layer for narrative appears in the
   inspected application paths. JSON serialization alone is not source evidence
   that the target column will accept every serialized string.

4. **Acceptance failure and later admission failure are different boundaries.**
   In `receipt_intake.py:152–196`, the receipt metadata insert, overflow insert,
   and affirmative/lexical grounds belong to one acceptance transaction.
   Overflow insertion precedes `record_ground` at lines 190–195, and
   `ReceiptAcceptance` is returned only after the transaction context exits.
   `submit_received_report:273–284` calls `accept_receipt` before entering the
   exception handler for later admission. Therefore, *if* a storage
   representation error raises at overflow insertion, this code cannot return
   the later `admission_state='unavailable'` fallback or claim confirmed
   acceptance. `create_report:497–498` explicitly translates only
   `ReceiptInputMismatch` and `ReceiptInputUnavailable` into 409. This report
   does not claim the observed HTTP status or committed row outcome of any case.

5. **A silent rewrite would change input identity as well as narrative.**
   `receipt_intake.py:83–93` includes the original text and affirmative boolean
   in adapter equivalence. Lines 119–134 reconstruct the stored input and compare
   that tuple on a retry, while checking `NORMALIZER_VERSION`. The prospective
   `receipt_engagement.sql:210–215` compares report text with overflow text;
   its receipt input view at lines 570–577 projects the stored representation.
   Dropping NUL, substituting U+FFFD, truncating at NUL, or storing visible
   backslash escapes as if they were the original narrative would require an
   explicit representation/version decision and corresponding consumers. None
   is an innocuous invocation of the current visibility predicate.

## Cases that distinguish an adequate correction

These are source-derived test obligations for the parent's witness, not executed
cases in this report. Example content is fictional.

| Input class | Relevant distinction |
|---|---|
| Ordinary text with embedded U+0000 | The visible-character predicates alone do not reject it; exercise affirmative false and true separately. |
| Ordinary text with a lone high or low surrogate | A Python-string/Unicode representation case; distinguish escaped JSON input from malformed transport bytes. |
| Malformed UTF-8 request bytes | May fail at HTTP/JSON decoding before `ReportIn`; do not equate that parser outcome with application-string acceptance. |
| Exactly empty text with strict true / false | Preserve the existing independent affirmative-only route and ordinary empty refusal. |
| NUL-only, surrogate-only, whitespace-only, or invisible-only text | Existing presence checks differ from visible-plus-problem-character strings, even with affirmative true. |
| Valid non-ASCII, astral characters, combining marks, and visible text containing newline/tab/ZWJ | Preserve exact content; an all-characters-printable or ASCII-only rule would be broader than representation compatibility. |
| Literal backslash-plus-`u0000` text | It is not an actual NUL character; distinguish JSON escaping from the decoded value. |
| Exact retry / different text under the same request ID | A correction must preserve input identity and must not relabel a changed narrative as the original accepted input. |

## Recommendation and unresolved contract boundary

**The smallest schema-compatible defensive correction, conditional on the
parent's runtime confirmation, is an explicit narrative representation
predicate at the receiving model and shared receipt preflight.** It would
require strict UTF-8 encodability of the decoded string and absence of actual
U+0000, preserve every accepted string unchanged, retain the current exact-empty
affirmative exception, and return an intentional validation response for an
unrepresentable value. The unchanged `has_visible_character` should retain its
presence-only meaning; it is used for human reasons elsewhere and need not be
redefined to solve an intake storage constraint. Non-HTTP adapters need the same
preflight and deliberate error mapping. This proposal is not implemented or
qualified here.

**That defensive predicate alone does not resolve the affirmative-true mixed
text case under the supplied entry contract.** Clause 2, lines 46–55, says the
receiving adapter records a submitted affirmative act as an independent fact
that survives overflow and retries. Refusing the whole parsed submission for
its narrative representation records no such fact in this receipt path. An
ordinary malformed-transport rejection before a request can be identified is
not the same case as an already parsed `affirmative_emergency_request=true`
beside an unpersistable string. The source does not provide a separate durable
affirmative acceptance path for that second case.

First recommendation: keep this as an explicit acceptance-contract decision
before calling a validation-only patch complete. To preserve both the submitted
request and original content, a lossless protected representation and coherent
read/compare/commitment behavior would have to be authorized and reviewed; this
report does not authorize or design that storage change. Dropping or replacing
the narrative to manufacture the existing empty affirmative path is not a
content-preserving correction. Returning manual guidance alone is also not
durable receipt of the submitted request, and receipt is not dispatch success.

Second recommendation, only if the accountable decision explicitly establishes
that this class is outside accepted request input: use the narrow predicate and
honest validation response, preserving manual guidance and the exact-empty
affirmative route. Record that input-boundary decision and its limitation; do
not present it as having preserved an affirmative request from the rejected
mixed-text submission.

No severity, reproduced failure, qualified fix, or completion of the parent goal
is asserted from this source-only analysis. **Explicit stop:** this bounded
source review ends here. The parent's runtime witness and any decision/cure
remain separate and outstanding.

## Superseding clarification after the parent's runtime witness

The parent subsequently reported its actual run01: embedded-NUL narrative,
affirmative-NUL narrative, and NUL-containing contact returned HTTP 500 at the
first JSONB insert; a lone surrogate returned HTTP 500 while rendering a
validation error after Pydantic had rejected it; the valid control returned 200;
none of the rejected requests had a receipt. These are **parent-reported runtime
results**, not independently executed or audited by this source reviewer.

On reconsideration against `ReportIn`'s existing strict boolean, forbidden extra
fields, maximum length, and exact-empty-versus-whitespace rules, the earlier
recommendation to require a separate acceptance-contract decision was too
strong. **No genuine conflict with ENTRY or new founder fork is established.**
The candidate does not expressly require persistence of every malformed or
rejected HTTP body. Its affirmative request duty can consistently apply to
valid submitted acts within the receiving API's declared representation bounds.
Preserving an already accepted affirmative fact remains required; refusing an
unrepresentable request before acceptance does not claim that fact was accepted
and then cancel it. A malformed-body recovery interface would be additional
scope, not a prerequisite inferred from this narrow correction.

This clarification supersedes the earlier section's recommendation to pause
for an acceptance-contract decision. The supported narrow correction is:

- Reject actual NUL explicitly in the decoded `content_text` and `reporter_ref`
  fields before persistence. Leave valid strings unchanged; preserve strict
  true plus exactly empty content. Do not weaken `has_visible_character` or
  introduce broad printable/ASCII restrictions.
- Make `POST /api/reports` validation failures return an intentional, fixed,
  non-echoing response that can itself serialize safely when rejected input
  contains a surrogate. The runtime witness does not justify claiming that
  lone surrogates passed Pydantic or reached the receipt path.
- Preserve the distinction between a rejected request and a durable receipt;
  do not claim that these rejected affirmative bodies were recorded or that
  guidance is dispatch. Any claim about non-HTTP adapters still needs their
  own shared preflight and response handling; an HTTP cure alone earns an
  HTTP-boundary claim.

A future attempt to recover and durably record an affirmative request from a
malformed rejected narrative would need explicit interface and representation
work. It is not silently introduced here. **Explicit stop remains:** report-only
analysis is complete; no cure is made or checked by this reviewer.
