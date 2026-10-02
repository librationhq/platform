# Append-only C1–C4 specification cure

**Design correction for independent B review; no self-acceptance.** T2, privacy/evidence adjacent. I read the complete4092-byte cure brief and8772-byte B verdict, with their supplied digests. No implementation, transformation, import, runtime or write occurred.

All other protections in the original design remain.

## C1 — exact detached approval and read boundary

Replace the original CLI with:

```text
copy-public-report.py SOURCE_ROOT LANDING_ROOT
  --profile PROFILE_REL
  --approval APPROVAL_REL
  --approval-sha256 SHA256
```

`PROFILE_REL`, `APPROVAL_REL` and every persisted source/destination locator are repository-relative public paths. The two local root arguments locate those known inputs; neither is persisted as an account-bearing home path. No environment discovery occurs.

**Remove review references from the operative profile.** The detached approval binds `SHA256(profile_bytes)` over the complete, exact file bytes—including final newline. No canonicalization or circular hash is involved.

The profile remains closed JSON containing the operative source, destination, guard, coverage, spans, machine exceptions, main-history bindings and C4 annotations. Reject duplicate/unknown keys, invalid types and malformed coordinates.

The detached public approval is closed JSON containing:

```text
version: 1
decision: APPROVE
profile_path
profile_sha256
source_sha256
destination_path
guard_sha256
main_commit
main_blob_sha256: digest | null
checker: public checker identifier
```

Authenticate the approval against the explicitly supplied `--approval-sha256`; verify every duplicated binding agrees with the profile. The approval asserts review of the **whole subject**, including coverage completeness, each machine exception, annotations and retained substantive conditions.

**Genuine independent semantic review remains an external precondition**, checked by root before dispatch. A file claiming `APPROVE` cannot prove its author’s independence. A self-asserted `REVIEWED` field is insufficient.

The complete read boundary is:

- Exact supplied profile, detached approval and selected public source.
- Exact destination blob at the profile’s fixed main commit.
- `LANDING_ROOT/packages/spine/pii.py`, with the previously pinned digest.
- `LANDING_ROOT/packages/__init__.py` and `packages/spine/__init__.py`, both authenticated as empty.

No linked review/source references are followed. Before normal guard loading, authenticate these files and the selected module origin; the frozen single-writer custody must preserve those same bytes through use. Wrong bindings refuse before loading or writing.

**Controls:** independently approved zero-hit coverage succeeds. Missing approval, self-asserted coverage, changed approval/profile, stale source/main, wrong guard or missing coverage refuses without output.

## C2 — literal account forms and boundaries

Every `build_account` span gains required:

```text
form: home_prefix | scratch_prefix
```

Coordinates cover the **complete prefix through the final account byte**, excluding the subsequent path separator/suffix:

| Form | Covered source shape | Replacement bytes |
|---|---|---|
| `home_prefix` | `/Users/<account>` | `~` |
| `scratch_prefix` | `-Users-<account>` | `-Users-<user>` |

The account component must be nonempty, valid UTF-8 and contain no slash, whitespace/control byte, quote, backtick, angle bracket or colon. The following boundary must be a path separator, textual delimiter or end of line; scratch form additionally permits the following `-` separator.

The independent review must establish the complete account extent, especially where scratch-path hyphens are ambiguous. Coordinates and character checks cannot establish that fact alone. Unsupported or unknown extent refuses the affected copy.

`cofounder_name` spans retain replacement `[the co-founder]`; no account form is permitted on them. All suffixes and surrounding conditions remain unchanged.

**Controls:** both forms preserve their path suffixes. Account-only coordinates, wrong form, bad boundary, overlapping spans and clause-swallowing selections refuse or fail the required semantic review. Reviewed zero-hit sources require no invented substitutions.

## C3 — preserve original run identity through replacements

Maintain a byte-origin map for each transformed line:

- Unchanged bytes retain their original source offsets.
- Replacement bytes have no original offset.
- Account/name replacements occur first; incumbent email treatment follows.
- Phone matching then uses the incumbent guard.

A refused phone hit may use a machine exception only if **every byte of the hit maps consecutively to exactly one original interval** and all of these agree:

```text
source digest + original line + original start/end + run digest
```

Its bytes must equal the bound original run. No value-only or line/digest fallback is allowed.

Reject any machine exception overlapping an identity/email replacement, any partially surviving or noncontiguously mapped hit, duplicate exception entries and unused exceptions. Identity spans remain mutually disjoint. Earlier replacements must never transfer an exception to another occurrence.

**Controls:** a preceding redaction changes displayed offsets while preserving the approved original binding. An identical unlisted neighbor still refuses. Shifted coordinates, partial hits and overlap cases refuse before publication. Verified machine marking retains the incumbent digits and middle-dot operation; no guard exemption is broadened.

## C4 — exact digest-line marker and disclosure

Fresh bounded reading confirmed the established marker at fixed main:

`evidence/doors/walked_reach-2026-09-30/DOOR-4645.md`

**52561 bytes**, SHA256 `d8e5e14f190121778d4b0aa6fbfee3d86dbc2e8b07b3276e46ca424aee9d3a3e`.

Line1 specifies the marker; lines123–126 demonstrate it. Standing-r17 Step2 item1, line19, requires this treatment and first-line disclosure.

The exact prefix is:

```text
[sha256 line, transformed at landing] 
```

**One trailing ASCII space.**

Add `digest_lines` to the approved profile. Each entry binds the source digest, original line number and SHA256 of that complete original line, including its terminator. It selects only original lines beginning with64 hexadecimal digits, two ASCII spaces and a nonempty path.

Require every qualifying source line to have exactly one annotation; otherwise refuse incomplete preparation. Apply the marker once at that line’s beginning after the privacy transformations. Preserve its remaining transformed bytes and terminator. These annotations authorize no phone exception.

For a new copy, the first disclosure line names the exact marker and actual transformed-line count, alongside accurate privacy disclosures. Replace “all other bytes preserved” with:

> Differences consist only of the approved privacy substitutions, verified machine-number marking, annotated digest-line prefixes and their disclosures.

For an existing main file, preserve its bytes exactly. If fulfilling the required first-line disclosure would require changing that prefix, **refuse that destination**; do not silently substitute a later disclosure or rewrite history.

**Controls:** annotated qualifying rows receive the exact prefix; ordinary neighboring lines remain unchanged. A qualifying unannotated neighbor, stale line digest, duplicate annotation or unsupported existing-prefix disclosure refuses.

Root reports D found zero qualifying rows in the six DL1 reports. I did not duplicate that inventory; zero annotations remain valid when independently reviewed.

## Publication outcome precision

Before publication, refusal or failure leaves the destination unchanged. After successful atomic publication, a later reporting failure is reported as **published, reporting failed**—never rollback. Retain the existing single-writer, temporary-file and exact-main-prefix protections.

These four corrections are ready for B’s finite recheck. All holds remain; no implementation or runtime is armed.