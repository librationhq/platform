# Signed session operator UUID spelling cure — 2026-09-15

T0/off-cliff exchange candidate. The shared directory reader now binds canonical
UUID text to PostgreSQL. A server-signed `urn:uuid:...` operator claim previously
passed Python UUID validation and then raised SQLSTATE 22P02; it now resolves the
same current operator, or receives the existing flat 401 when that seat cannot
be witnessed. This is an inherited signed-claim edge, not an unsigned-cookie
bypass. The actual password-login handler still mints canonical directory IDs.

**Authorship:** `/root/destination` made the new runtime delta and ordinary test
module. The spelling finding was recorded by the initial reviewer-three report
`cbb94ba9f8eb58495db6f3b9d29718ed256076ce96eb616f4e8d5479205e21d8`
and independently reproduced here. The predecessor session integration was
made separately. This packet is maker evidence, not an independent approval,
policy amendment, deployment or landing.

## Exact change and authority boundary

Only `_read_operator` changes at runtime. After the existing transaction guard,
its SQL operator parameter is `str(uuid.UUID(str(operator_id)))`. Both public
`require_operator` → `_resolve_operator` and private
`_require_operator_in_transaction` already validate the UUID spelling and exact
tenant claim before reaching this shared reader. The signed cookie is verified
before normalization. SQL predicates, directory columns, active-seat filter,
tenant spelling comparison, IdP paths, cookie attributes and every API/method
signature remain unchanged. The existing conversion of claim fields to strings
is preserved; this does not introduce a new strict JSON claim schema.

No exception handler or production string literal changed. Unrelated database
faults remain faults. The complete production AST matches the predecessor once
this one assignment/SQL-parameter change is removed. ARCHITECTURE §§7.1–7.2
remain the governing identity/tenant boundary; the code does not seat anyone,
change a campus, or grant an acting permission.

The base is final tenant/session v2, manifest
`e0889aae147e2b16f4d4974a10c5d6649a2dae3e015bb40b8ffef256a8e68e06`.
This successor binds 60 selected sources: 58 unchanged parent files, one changed
session file and one new ordinary regression module. It is separate from the
dispatcher transaction successor, which also derives from that parent.

## Actual red → green evidence

Both runs used the same 14-method test source, normal unittest discovery and
`db_util` lifecycle on the selected historical 127 platform migrations. Tests
connect using the existing `spine_app` role with a fictional login inside the
owned fixture, and verify both current_user and session_user plus NOSUPERUSER/
NOBYPASSRLS. No new production migration or grant is proposed.

- `baseline01/`: 14 methods executed; seven failure records across six methods,
  zero errors. Every failure records actual SQLSTATE 22P02 on a signed URN.
  Canonical, uppercase, braced and compact neighboring spellings succeeded.
  Eight methods fully passed. Runtime 15.621s, 278 inputs unchanged.
- `candidate01/`: 14/14 passed, zero failures/errors/skips. Runtime 16.140s,
  279 inputs unchanged. The test bytes and selected method list are identical
  to the baseline.

The tests cover the five UUID spellings through public and private readers;
exactly one public checkout and zero additional private checkouts with a
max-size-one client pool; unknown IDs; an existing operator from another
campus; disabled seats; a fresh display-name change then disable within one
owned READ COMMITTED unit; exact tenant-spelling rejection; eight explicitly
listed malformed operator shapes; absent, bad-signature, expired, flow and
rotated-key claims; and unowned/wrong-tenant transaction refusal. The real
password-login handler with a controlled unconfigured-IdP posture creates a
canonical signed cookie. A test-only malformed SQL column produces actual 42703
through both readers, and a later lookup works after cleanup; no broad error
catch converted it to an authentication refusal.

`structural.json` records the unchanged maintained database-lifecycle checker
executed against this one candidate test file. It passes. No repository scan or
gate rule was changed. The new class calls `db_util.start_db` visibly, registers
cleanup and imports no other TestCase classes.

Each run used only assigned worker4318 / localhost9819 after absence and port
checks, pinned existing PG18 image
`sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`,
`--pull=never`, 1GiB / 2CPU / 256PIDs and its exact owner label. Both workers were
removed with their volumes after label verification. Final absence and the
copied source/runner/test inputs are recorded. Python was the existing 3.12
runtime; no packages, accounts or providers were installed or contacted.

## Reproduction and frozen bindings

From the repository root, with authorization for the absent owned fixture:

```sh
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/session-claim-uuid-cure-2026-09-15/run.py --output exchange/session-claim-uuid-cure-2026-09-15/fresh-baseline
/private/tmp/libration-r6-py312-olh27u7l/bin/python exchange/session-claim-uuid-cure-2026-09-15/run.py --candidate --output exchange/session-claim-uuid-cure-2026-09-15/fresh-candidate
```

Output directories must be new. The first command deliberately expects the
recorded baseline failures. `candidate.patch` contains only the two owned target
deltas over selected59; `runtime-delta.patch` isolates the production change.
Both proposed files reconstructed exactly in an owned disposable copy and
compiled. The 60-source manifest retains all frozen parent bindings.

- Session source: `a86afabb8fbb746cfa6b8df2012096364afdbf1c25b8948ae03ab61c027c7cff`
- New test: `c6f5fa0a53a67dc0390b9ebc2d147418b5671a63dddb8d7d32534014461c558f`
- Two-target patch: `4ed9afab41eb42c5ef5d3f06f1835433375643440482cebcbd9554062dea1048`
- Runtime-only patch: `58152903aa3ae64a1ba5580dcc947dbb9f4003acd5402f18995745367c64b62e`
- Manifest: `3d892b17e7840cd252c744a29bfb51bf85dfb848a88d06c527da18415a3e1e7a`
- Green result: `054f5853953f93ba789aedf106b931484a62bd941543c50f770915bac4a8f600`

No new product wording needs classification. These are actual database and
in-process handler witnesses, not native browser, real IdP, provider, server
transaction-pooler or full-oracle qualification. The existing claim coercion,
other API/worker migration, complete tenant/role authorization, strict wire/
event P0 and independent connection-loss problem are not resolved by this
spelling correction. No product/canon/Git, protected/parked package or frozen
source was changed. Work stops at the frozen candidate for independent review.
