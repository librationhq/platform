# Public-input report copier — independent plan door

**Verdict: REFUSED pending four finite specification corrections.** The successor’s scope is appropriate, but its current contract leaves enforcement choices unresolved. No implementation or runtime finding is claimed.

I am the independent checker; F proposed this design. T0 read-only review of a T2 privacy/evidence instrument. Requested GPT-6.1 Sol High; served telemetry is unavailable.

## Basis

Read whole and authenticated:

| Source | Bytes | SHA256 |
|---|---:|---|
| Independent review brief | 2703 | `e76d7ba74f0c9543dbe38380a9ac5ee7b0be119070d09bd02bcacb705fcffb3c` |
| Maker design brief | 4021 | `a6cf71b3c6ffc787ff50c5360dd12e7840df1431ce3c91bcf237c43728449068` |
| F’s complete design handback | 8378 | `63f52b2548b96099d92a7d8ababe576218e71e0561fa3057f989ca35f39a17bf` |
| Existing `P/scripts/copy-report.py` | 9388 | `41203bad03da2d8494d44d18b9cc9c3f9ec9177351a68932f2ab80d46fd63517` |

At fixed main `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`, the permitted guard is:

- `packages/spine/pii.py`: **12848 bytes**, SHA256 `a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e`.
- `packages/__init__.py` and `packages/spine/__init__.py`: both **empty**, SHA256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

The legacy helper statically depends on ambient `USER` and private metadata discovery. Its absent-name branch removes that matcher. This was established from public source; the lookup was never executed.

The public guard checks email/phone patterns and explicitly does not recognize names. It cannot establish semantic completeness of the proposed name coverage.

## Four required corrections

### C1 — make review binding computable and its read boundary explicit

**Evidence:** design lines 39–41, 51–55 and 59 require a public approving review, but line 84’s read allowlist omits that review record. No literal rule binds its approval to the complete profile content. The profile itself contains review references, so a review that hashes the complete profile while the profile hashes that review would be circular.

**Minimal cure:**

- Define one closed profile-content projection containing every operative source, destination, guard, coverage, span, exception, main-history and annotation field, excluding detached review references.
- Specify its exact serialization/hash construction.
- Require the independent public review to approve that digest, exact source digest, destination, guard and fixed-main binding.
- Attach the review path/digest afterwards. Explicitly allow reading those exact supplied review bytes; do not follow linked evidence or discover reviews.
- Name the guard/package paths under the selected root and their required identities. Verify that the guard bytes used for transformation are the authenticated bytes.

The program may verify identities, agreement and an approving section. **It cannot prove semantic class coverage from a self-asserted `REVIEWED` field.** Genuine independent review remains an external precondition.

A complete, independently reviewed **zero-hit** coverage record is valid. Missing or unreviewed empty coverage refuses.

**Controls:** valid detached zero-hit review succeeds; wrong profile subject, stale source/main/guard, missing review, changed review bytes, or self-asserted approval refuses before output. A wrong guard must produce a named binding refusal, not an import/setup failure.

### C2 — define the account replacement selected by each span

**Evidence:** lines 43–53 give `class`, line and offsets, then promise “existing account-path role forms.” `build_account` alone does not select between the incumbent home-prefix replacement and scratch-prefix replacement. Nor does it establish whether coordinates cover the account name alone or the complete prefix.

**Minimal cure:**

Add a closed account form, such as `home_prefix | scratch_prefix`, with:

- Exact required source-span shape and coordinate boundary.
- Exact incumbent replacement bytes for each form.
- Refusal for an unsupported form or mismatched span.

Keep `[the co-founder]` as the fixed name replacement. No identity value or separately published identity hash belongs in the profile.

**Controls:** both account forms preserve their suffixes and substantive sentences; wrong form, account-only coordinates, clause-swallowing span and invalid boundary refuse or fail the required semantic review. Do not demand invented redactions for a reviewed zero-hit source.

### C3 — retain machine exceptions’ original coordinate identity through transformation

**Evidence:** line 55 binds exceptions to original source-run offsets. Lines 60–62 first apply identity/email transformations, then guard/mark phone hits. Those earlier replacements can change offsets. The design does not define how a surviving detected hit maps back to its original coordinates.

This matters especially for two identical runs on one line: a line/digest fallback could grant the reviewed exception to its unlisted neighbor.

**Minimal cure:**

Define a source-coordinate mapping or an equivalent source-bound transformation procedure. Every exception must match one exact original run and its surviving transformed hit. Specify treatment of overlap with identity/email replacements; never replace exact-coordinate matching with value-only or line/digest matching.

**Controls:** a preceding redaction shifts the displayed position but preserves the exact authorized run binding; an identical unlisted neighbor still refuses. Stale/shifted offsets, partial hits and undefined overlaps refuse before publication.

### C4 — include the prescribed digest/path line treatment honestly

**Evidence:** design lines 63 and 80 promise preservation of all other source bytes. The already-read standing-r17 Step 2 item 1 separately requires marker-prefix treatment, disclosed in the first line, for reports carrying `<64 hex>  <path>` lines. The legacy helper does not implement that separate treatment.

**Minimal cure:**

Either:

- Add exact source-bound line annotations and the prescribed marker/disclosure operation to this copier’s reviewed contract; or
- Name a separate required, reviewed transformation step and its owner/input/output identities.

Use the established marker form; do not invent it. Cover these annotations in C1’s approved subject. Adjust the “nothing else differs” claim to enumerate this transformation.

**Controls:** only specifically bound lines receive the marker; neighboring unannotated digest/path lines remain unchanged or trigger the required incomplete-preparation refusal. Changed lines invalidate the annotation. Disclosures must describe the actual transformation, while existing main bytes remain an immutable prefix.

## Sound elements to retain

The following are supported design choices, subject to the corrections above:

- One explicitly selected source and destination per invocation.
- No ambient identity lookup, discovery or empty fallback profile.
- Reuse of the incumbent email/phone guard and its disclosed limits.
- Individually reviewed machine-origin exceptions, without broad exemptions.
- Fixed-main history binding, exact complete-line alignment and refusal of ambiguity or forged disclosure text.
- In-memory validation/rendering before a temporary file and atomic publication.
- Explicit single-writer custody; no filesystem compare-and-swap claim.
- Independent review of retained duties and decision conditions before publication.

The publication witness should distinguish pre-publication refusal/failure, successful publication and any reporting failure. It must not claim rollback of a successfully published file merely because a later diagnostic fails.

## Source limits and next act

F cites public doors 4537/4562/4578/4604 by ID without exact report locators. I have not independently authenticated those reports’ wording. The legacy source supports its home/scratch treatment and optional first-name matcher; I adopt no broader identity scope from unverified summaries. Any cure relying on a precedent must supply its exact public citation. This is source preparation, not a new founder policy fork.

F should supply one compact append-only specification cure for **C1–C4**. Then this plan door can recheck those bindings before source and independently authored witness work are dispatched. No broader audit or new architecture is needed.

No code, fixtures, transformed report, runtime, private lookup, mutation, remote request or publication occurred. Contact/private-location display spans were withheld or sanitized; they are not raw reading receipts. All existing holds remain.

**Stopped after the finite independent verdict.**