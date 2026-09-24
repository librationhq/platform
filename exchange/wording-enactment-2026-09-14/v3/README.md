# D10 v3 — frozen narrow mechanism cure

T0/off-cliff maker preparation only. This cures the two independent v2
findings. It changes no product, source surface, catalog entry, actual review
record, authority text, workflow requirement, live repository file or Git ref.
The v1/v2 artifacts, their mechanism refusals and the product patch are preserved.
No full oracle, provider, Docker or parked-package action was performed here.

`candidate.patch` is the complete replacement candidate, used instead of v1/v2:
`b752f3631fe681405662e821ae040bc75789aca191712fb95abd771a3a0be7b5`.

`cure.patch` is the two-file delta from v2 for review:
`b1e035e1937a2ec48bba5e0276bf9200023c343cc7090b68c2b2ceae30495c83`.

The delta is **71 added / 3 removed lines across two files**: 21 added / 3
removed mechanism/comment lines and 50 added regression-test lines. All other
v2 patch sections are retained byte for byte by `package-candidate.py`.
The complete candidate passed `git apply --check`; no patch was applied here.

## Exact cures

The scanner now distinguishes type-only heritage from executable expressions.
Interface `extends` and class `implements` remain excluded. A runtime class
base and a runtime instantiation expression visit their expression, while
their actual type arguments remain excluded. This addresses TypeScript's
`ExpressionWithTypeArguments` node being included in `isTypeNode`; it adds
no evaluation, dataflow interpretation or function-name exemption.

Review validation parses only the reserved five-token machine record:

`D10-COPY-REVIEW <key> <entry-digest> <APPROVE|REFUSE> <purpose>`

Every line whose first whitespace-delimited token is `D10-COPY-REVIEW` must
have that valid shape, a valid key and digest, and one of the two existing
purpose tokens. For the exact entry/digest/purpose being checked, exactly one
`APPROVE` and no other disposition is required. An explicit refusal before or
after an approval, duplicate approval, unknown disposition or malformed record
refuses. A conflicted artifact cannot become an approval by appending another
approval; a genuine superseding review must be a separately reviewed record.

A valid refusal for another key, digest or purpose does not revoke this scope.
Ordinary prose, including an overall guard `REFUSED`, is not interpreted as a
scoped copy disposition. Arbitrary natural-language withdrawal still requires
ordinary review judgment; this is deliberately not a prose-meaning parser.

## Measured evidence

Run `python3 exchange/wording-enactment-2026-09-14/v3/probe.py` from the repo.
It uses the supplied temporary official Node **22.23.2**, existing TypeScript
**5.9.3**, and a read-only candidate source/authority overlay on macOS ARM64.

- `old-red-output.txt`: the two new methods against frozen v2 fail in **19
  subcases**, with no errors. Both underlying defects are reproduced.
- `probe-output.json`: the decisive class-heritage fixture transpiles and
  executes with output `Unreviewed words.`. Its v2 census is `[]`; v3 records
  the words. Class expressions, type assertions, generic heritage and runtime
  instantiation controls pass; type-only arguments remain absent.
- `guard-output.txt`: all **27 methods** ran in 6.280 seconds. **26 passed**;
  the catalog method produced exactly **11 expected missing-review subcase
  refusals**, with no errors. The old safeguards and both new methods pass.
  The successful probe wrapper confirms that exact result, not a green guard.
- Scoped-record checks exercise both purposes, refusal in either order,
  duplicate approval, unknown/malformed records, and distinct-scope/overall
  refusal controls using plainly synthetic temporary records. None is seated
  in the catalog or claimed as actual review authority.

The census is unchanged at **498 authored source pieces**: CaseRoom 183,
ConsoleShell 168, Escalations 69, Quarantine 78. Every source hash, instance
list and all 17 entry digests agree with v2. These are not visible-sentence
counts. The catalog remains byte-identical, SHA-256
`973c00be48bba554d2ac50193d5b03389b9cec5118a9889e20763bc91e7a7853`.

## Actual review evidence and remaining boundary

Both actual v2 reports separately approve the seven routine and four machine
entries at these unchanged digests. Their mechanism refusals remain intact:

- `../v2/independent-review-one.md`:
  `206d1857b41aa2da445314afa2ffdbfe87e84dd5ea00327ef5058d3e1a1ad95d`.
- `../v2/independent-review-two.md`:
  `91f52e593147d24b21bff1b544e316da2929d467af56ede6379db6e5d19984ee`.

This candidate seats **no review references**. Root owns verification and
placement of the actual reports at canonical evidence paths with their exact
hashes; this maker does not invent or transfer a mechanism approval. Fresh
independent mechanism review, Linux/CI qualification of v3, the full oracle,
reserved authority/safeguard enactment and formal §22 work remain outstanding.

The product patch remains unchanged at
`961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a`.
It was not retested in this narrow cure. The v2 reviews' product observations
retain their own stated environment and limits. Whole-program behavior,
computed/imported output, semantic truth, actual reviewer independence and
historical wording debts retain the explicit v2 limitations.
