## Verdict: finite successor ready for independent plan review

**T2, adjacent to privacy and evidence fidelity.** I propose one successor, `P/scripts/copy-public-report.py`, limited to DL1/L12’s explicitly selected evidence copies. No implementation, transformation, import, test, commit or publication was performed. B must check this design before implementation; root remains the record writer.

### Controlling source findings

- The complete incumbent helper is **9388 bytes**, SHA256 `41203bad03da2d8494d44d18b9cc9c3f9ec9177351a68932f2ab80d46fd63517`.
- Line8 reads ambient `USER`; line13 constructs account-path matchers from it. Lines16–18 discover the co-founder matcher through private-memory metadata. An absent match silently removes name coverage.
- These are **static source defects**. I did not execute the helper or follow its private pointers.
- Fixed-main `packages/spine/pii.py` is **12848 bytes**, SHA256 `a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e`. Its only import is `re`; both package initializers are empty. Its email/phone rules remain the acceptance basis.
- Public doors4537/4562 establish covered build-account paths and accurate per-copy disclosures. Door4578 B2 includes co-founder first-name occurrences, including paths. Door4604 B2 preserves the distinction between prospective redaction and immutable landed history. The successor must retain that coverage without discovering identities privately.

## Exact interface

```text
copy-public-report.py SOURCE DEST_REL LANDING_ROOT
  --main-commit COMMIT
  --profile PROFILE_JSON
```

One invocation produces one declared report. It does not discover a batch, user, identity, private path or exception file.

`DEST_REL` must be the exact selected ordinary evidence path in the reviewed DL1/L12 allowlist. Reject absolute destinations, traversal, symlink destinations/parents and destinations outside `LANDING_ROOT`.

### Mandatory public profile

Use one small JSON object with these fields:

| Field | Required meaning |
|---|---|
| `version` | Literal `1` |
| `source_path`, `source_sha256` | Exact admitted public report and complete-byte digest |
| `destination_path` | Exact `DEST_REL` |
| `guard_sha256` | The pinned incumbent guard digest above |
| `coverage` | Separate `build_account` and `cofounder_name` records |
| `spans` | Ordered identity spans |
| `machine_numbers` | Individually reviewed machine-number exceptions |
| `main` | Fixed commit, destination-blob digest or explicit absence, and historical disclosure bindings |
| `review` | Public checker-record path/digest and exact approving section |

Each coverage record must explicitly state `REVIEWED`, its hit count and the public review reference. **A checked zero-hit record is valid; missing, unreviewed or unknown coverage refuses output.**

Each identity span contains:

```text
class: build_account | cofounder_name
line: one-based integer
start_byte, end_byte: offsets within that original source line
```

The complete source digest binds the coordinates. The profile contains **no identity literals or separately published identity hashes**. The independent reviewer identifies spans solely from the admitted public report, including covered first-name/path occurrences. Unknown identity scope refuses the particular copy.

Reject empty, overlapping, newline-containing or invalid-boundary spans. Replacements are fixed: the existing account-path role forms and `[the co-founder]`. A reviewer must confirm that the selected spans identify the covered material and preserve every substantive report condition.

Each machine-number entry contains the complete source digest, line, exact run offsets, run digest, verified machine-origin kind and independent public review reference. Two identical runs on one line require separate entries. No domain-wide, line-wide or “looks like a hash” exemption exists.

## Transformation and preservation

1. Authenticate all supplied inputs, profile, guard and fixed-main bindings before writing.
2. Apply the reviewed account/name spans. Reuse the incumbent `EMAIL`, `registered_email`, `PHONE` and `ALLOWED_PHONE` behavior.
3. Redact unregistered email hits using the incumbent neutral refusal marker. Do not automatically describe them as vendor decorations or non-person data.
4. Refuse every unverified, non-fictional phone-shaped hit. For each independently verified machine run, retain the incumbent digit-preserving middle-dot representation.
5. Preserve all other source bytes. Emit accurate class/count disclosures for the copied additions. A zero-hit copy must not claim redactions occurred.
6. Before publication, independently review the proposed sanitized diff for retained duties, qualifications, provenance and decision conditions. Pattern matching alone cannot establish semantic preservation.

### Existing main files

Read the destination from the supplied **fixed commit**, never a moving ref.

Retain source-to-main line alignment, including historical copy disclosures. Only exact historical disclosure spans listed by main-byte offset and digest in the reviewed profile may be skipped during alignment. Do not skip arbitrary text merely because it starts `*Landed copy`.

Require complete main consumption at a complete source-line boundary and one unambiguous consumed-source prefix. Reject mismatch, partial-line history or ambiguous alignment.

Output is:

```text
exact existing main bytes + new disclosure + transformed source tail
```

Existing main bytes remain immutable. Historical residue does not authorize rewriting them or support a claim that the whole file is clean. The profile covers the complete current source so that stale or inconsistent historical transformations fail alignment.

## Reads, writes and failure behavior

Allowed reads are the explicitly supplied report/profile, the fixed destination Git blob and authenticated public guard/package files. No environment lookup, glob, private fallback or linked-source recovery is allowed.

Perform validation, guarding, alignment and complete rendering in memory first. Require the destination to be absent or equal to the expected main blob; refuse unrelated existing candidate bytes.

After validation, write one exclusive temporary file in the destination directory, flush it, and atomically publish it under root’s single-writer custody. Recheck the expected destination immediately before publication. Report publication/I/O failures accurately; preserve the old destination and remove only the helper’s own temporary file. This is ordinary atomic replacement, **not a claim of filesystem compare-and-swap**.

## Concrete maker and independent witness inputs

The maker receives the authenticated incumbent helper, pinned guard, this reviewed interface and one independently reviewed source profile for each selected copy. Preserve the incumbent helper as history.

The independent witness freezes fictional fixtures and checks:

- Missing/unreviewed coverage refuses; explicitly reviewed zero-hit coverage succeeds.
- A source-byte change, shifted span, stale digest or changed guard refuses.
- Account home/scratch forms and co-founder first-name/path spans retain coverage without ambient identity access.
- Registered fictional emails and allowed fictional phones remain unchanged; unregistered email hits are marked; unverified phone-shaped runs refuse.
- A verified machine run is marked accurately; an identical unlisted neighboring run still refuses.
- Overlapping or clause-swallowing identity spans refuse or fail independent semantic review.
- Exact main-prefix preservation succeeds; mismatches, partial-line history and forged disclosure text refuse.
- Destination escape, symlink and stale-output cases refuse; injected write failure preserves existing bytes.
- Disclosures match actual changes, and all substantive conditions survive.
- Runtime read tracing for the **new successor**, once separately authorized, permits only the declared inputs and public guard closure.

Establish the legacy defect with a source/AST assertion that its account/name matchers depend on ambient/private discovery. **Do not execute the old helper to obtain a red.** Missing files or import/setup failures remain setup failures.

All holds remain. This design grants no synchronization, runtime slot, private-source access or publication authority.