# Public report copier: literal interface

Source authoring only; no helper/witness run or real copy is armed. Root must establish independent semantic approval and single-writer custody before any invocation. An APPROVE field alone cannot establish independence or privacy completeness.

## Entry

`copy_public_report.py SOURCE_ROOT LANDING_ROOT --profile PROFILE_REL --approval APPROVAL_REL --approval-sha256 SHA256`

Profile and approval files resolve beneath SOURCE_ROOT. Their locators, selected source and destination are repository-relative public metadata. Roots are explicit local CLI coordinates and are never persisted or reported. Traversal, empty/dot components, backslashes, control characters, colons and symlink descendants refuse. No ambient user/home/private lookup occurs.

The profile approves precisely one source/destination, not a discovered batch. Its destination must already be the root-reviewed ordinary evidence allowlist selection. Program checks relative containment and exact detached destination binding; external approval establishes that selection's authority.

## Closed JSON schemas

All fields below are required. Unknown/duplicate keys refuse. Integers exclude bool. SHA256 means exactly 64 lowercase hex digits; commit means exactly 40 lowercase hex digits. Hashes bind full raw bytes, including final newline; no JSON canonicalization.

Profile:

```
{version:1, source_path:relative, source_sha256:sha256,
 destination_path:relative, guard_sha256:sha256,
 coverage:{build_account:{status:"REVIEWED",hit_count:integer>=0},
           cofounder_name:{status:"REVIEWED",hit_count:integer>=0}},
 spans:[account_span | name_span], machine_numbers:[exception],
 digest_lines:[annotation], main:{commit:commit,blob_sha256:sha256|null,
                                disclosures:[historical_disclosure]}}
```

```
account_span = {class:"build_account",form:"home_prefix"|"scratch_prefix",
               line:integer>=1,start_byte:integer>=0,end_byte:integer>start_byte}
name_span = {class:"cofounder_name",line,start_byte,end_byte}
exception = {source_sha256:sha256,line,start_byte,end_byte,run_sha256:sha256,
             kind:"sha256"|"timestamp"|"counter"|"identifier"}
annotation = {source_sha256:sha256,line:integer>=1,line_sha256:sha256}
historical_disclosure = {start_byte:integer>=0,end_byte:integer>start_byte,sha256:sha256}
```

Spans use original per-line byte coordinates, exclude CR/LF and preserve UTF-8 boundaries. Span list is ordered by line/start/end and nonoverlapping. Coverage counts must match its spans, including explicitly reviewed zero counts. Machine kind documents the independently checked origin; it never grants a broad exception. All exact exception tuples must be used once, after origin mapping; duplicate, unused, shifted or overlapping exceptions refuse.

Detached approval:

```
{version:1,decision:"APPROVE",profile_path:relative,profile_sha256:sha256,
 source_sha256:sha256,destination_path:relative,guard_sha256:sha256,
 main_commit:commit,main_blob_sha256:sha256|null,checker:public_role_identifier}
```

Checker identifier accepts ASCII letters/digits/underscore/period/hyphen, nonempty. The approval digest comes explicitly from root's reviewed dispatch. No review field is inserted into the profile; its exact full bytes remain the noncircular approval subject. Review covers source/destination metadata, identity extent, each exception, history, annotations and every retained substantive condition. References are not followed.

## Guard and transformations

Read only the supplied profile/approval/source, fixed main destination blob and three guard files under LANDING_ROOT. `packages/spine/pii.py` must hash to `a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e`; both package initializer inputs must be empty. Root approved compilation of those exact guard bytes in a private namespace, public logical filename `packages/spine/pii.py`, with no sys.path mutation, sys.modules borrowing, package discovery or fallback. Never compile mismatched bytes. The pinned guard imports only stdlib re.

Account spans include the complete `/Users/<account>` or `-Users-<account>` prefix, replaced respectively by `~` or `-Users-<user>`. Nonempty account components forbid slash, whitespace/control, quote, backtick, angle bracket and colon. Following delimiters are slash, whitespace, quotes, brackets/braces/parentheses, angle brackets, colon/semicolon/comma/exclamation/question mark or end; scratch additionally permits hyphen. Independent review resolves ambiguous extent. Names become `[the co-founder]`.

Unregistered email marker: `[an address-shaped token the person-data guard refuses, redacted]`. Reuse actual EMAIL/registered_email/PHONE/ALLOWED_PHONE. Every unallowed phone hit must map consecutively to one exact original exception interval; original bytes and digest must agree. Verified machine marking inserts UTF-8 middle dot immediately after the fifth digit, preserving every digit. Replacement bytes have no origin. Exceptions intersecting prior substitutions refuse.

Every original `<64 hexadecimal digits>  <nonempty path>` line requires its complete-line digest annotation, including its terminator. After privacy transformation prefix exactly `[sha256 line, transformed at landing] ` (one trailing ASCII space). Missing/stale/duplicate annotations refuse; annotations never authorize phone exceptions.

Fresh nonzero disclosure, including two final LF bytes:

```
*Landed copy: {build_account} build-account prefix(s) replaced; {cofounder_name} co-founder span(s) replaced; {email} unregistered email token(s) redacted; {machine} verified machine-number run(s) marked; {digest} digest/path line(s) prefixed with `[sha256 line, transformed at landing] `; approved transformations and disclosures only.*

```

All-zero transformations add no new header. Counts on append describe only the added tail. Main remains byte-exact. Historical disclosures must be ordered, nonoverlapping complete single-line paragraphs starting `*Landed copy` or `*Transformed at landing` and ending `*\n\n`; only exact approved offsets/digests may be skipped. Alignment must consume all main at one unique complete source-line boundary. Partial-line/mismatched/ambiguous history refuses.

Nonempty main cannot accept newly appended digest-marker rows because the immutable first-line count would need revision. For existing consumed digest rows, its approved first line must contain the marker and exact `{N} line(s)` or `{N} digest/path line(s)` count. Other semantic disclosure sufficiency is an external reviewed-history precondition.

## Functions and outcomes

`render_report(*, source_bytes, profile_bytes, approval_bytes, approval_sha256, profile_path, main_bytes, guard_bytes, packages_init_bytes=b'', spine_init_bytes=b'') -> CopyResult(data:bytes, consumed_lines:int, counts:dict)` performs the complete byte/approval/guard/transformation/history checks. No caller-supplied guard or review bypass exists. `main_bytes=None` is authenticated absence, not an empty file.

`publish(destination:Path,data:bytes,expected:bytes|None)->None` is the real file boundary; `report_success(destination_rel:str,data:bytes)->None` is the real reporting boundary. No test-only bypass is added.

`read_main(root:Path,commit:str,destination:str)->bytes|None` uses only exact 40-hex object IDs with raw `git cat-file --batch`. Every Git child explicitly sets `GIT_NO_LAZY_FETCH=1`, `GIT_ALLOW_PROTOCOL=''` and `-c protocol.allow=never`, retaining the literal clean environment without global/system Git config, optional locks or replacement objects. No transport is allowed and lazy fetch is suppressed. Required unavailable commit/tree/blob objects raise `Refusal('MAIN_OBJECT_UNAVAILABLE')`; malformed/wrong-type objects raise `MAIN_READ`, and unsupported selected path modes raise `MAIN_PATH_TYPE`. There is no revision-expression `missing` fallback.

The available commit identifies its root tree. Each required ancestor tree is read completely and authenticated against its SHA-1 Git object ID/type/size before selecting the next path component. Only absence of a component from a successfully read ancestor tree returns None. A present final ordinary-file entry requires its available authenticated raw blob. Unrelated branches are not traversed; their availability is unnecessary to this path-absence proof. Existing destination bytes remain separately bound by the profile's SHA256. This contains the local-only child calls by construction; runtime discrimination remains independently owed.

Before validation/rendering succeeds, no output is created. Destination must be absent or equal to expected main bytes. Publication creates parent directories as needed, exclusively creates one task-owned temporary file, flushes/fsyncs it, rechecks destination and uses os.replace as publication point. This relies on frozen single-writer custody, not filesystem compare-and-swap. Only its own temporary file is cleaned up. No directory durability guarantee is claimed.

`main(argv=None)` returns 0 for reported publication or unchanged output; 2 for named Refusal(code,line=None); 3 for prepublication I/O/setup failure; 4 for `published, reporting failed`. Errors never print offending input values or local absolute paths. Successful receipt contains only approved relative destination and output SHA256. A later reporting failure cannot undo publication. Stdlib-facing real publication/report seams permit independently injected faults once runtime is separately authorized.
