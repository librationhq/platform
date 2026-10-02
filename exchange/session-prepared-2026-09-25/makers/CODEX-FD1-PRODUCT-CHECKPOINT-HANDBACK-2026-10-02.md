# FD1 — reviewed local checkpoint complete

**Commit:** `17aecbdbdeb339509d9fdecf78a4e020fce0dff8`  
**Tree:** `3c1a401e05b3c24a271dfc00e51289f16618831b`  
**Parent:** `0fcd9c76b3089f2af98f404f7aeb41b1280fc66f`  
**Branch:** `codex/fd1-front-door-20261002`

Normal local commit succeeded. **Worktree clean; index empty.** Closure: **2026-10-02T16:26:48.203315+00:00**.

Basis: activated 4353-byte checkpoint brief, SHA256 `eec5d61bb0d43588422f1249fa7361715b92fecf45844624bbd34d1ba33b3621`. B is product maker; D/root independently reviewed actual source/results. T2/cliff-adjacent fictional UI. Requested Sol High; no served-telemetry claim.

## Exact 55-file receipt

The commit contains **6 product + 48 preserved evidence + 1 summary**, and no other paths.

**Six product paths:**

```text
web/index.html
web/src/main.tsx
web/src/router.tsx
web/src/SafetyLine.tsx
web/src/ReportPage.tsx
web/src/EmergencyHelp.tsx
```

**Each of these two evidence homes contains exactly the same 24 committed filenames:**

```text
exchange/fd1-web-product-verification-2026-10-02/
exchange/fd1-web-product-verification-r2-2026-10-02/
```

At each home:

```text
AUTHORING.md
capture.py
SOURCE-MANIFEST.json
SOURCE-DIFF.patch
```

And under **each** of its four run directories:

```text
run-production-mount/
run-production-error/
run-components/
run-incumbent-replacement/
```

Exactly these five files are committed:

```text
RESULT.json
invocation.json
stdout.log
stderr.log
vitest.json
```

**One added summary:**

`exchange/fd1-web-product-verification-r2-2026-10-02/PRODUCT-CHECKPOINT.md`

- 3081 bytes
- SHA256 `1a3d965a096ad81c98df30aceea5a7bbc425a6f6f0f11d5ace1ad7735b8c6a4b`

The exact ordered `git diff-tree --name-only` membership, joined with LF and **no final LF**, hashes to:

`3ee771f60e326a990e365c839bea1d0527a424ed58a8fd4e085311fa2a595faf`

All **55 committed blobs matched disk bytes** after commit. Baseline, committed witnesses, config and `.gitignore` remain unchanged.

## Source and result checks

All six product hashes remain the corrected freeze identities. The checkpoint made no product modification.

Before staging, verification reproduced:

- All **27 r2 frozen inputs**.
- All four exact RESULT inventories and their **16 bound raw outputs**.
- Exact source diff: **23997 bytes**, SHA256 `e68ca2f369a02d6d11d8b05769cadd4371ba9193af98a5d092788441c9bc991d`.
- r2 manifest: **18524 bytes**, SHA256 `faa1bd799c06f399f4545afa4acb851ff2288ed0832cf09d12ebcfbbff36d8ff`.

Preserved result history:

| Stage | Selected | Passed | Failed |
|---|---:|---:|---:|
| Baseline | 34 | 22 | 12 |
| First product | 34 | 27 | 7 |
| Corrected r2 | 34 | 34 | 0 |

All four r2 exits are zero, inventories exact, with no timeout or reporter error. The incumbent’s 28 unselected skips remain outside the denominator.

## Whitespace and housekeeping

Normal staged `git diff --check` returned **2**, with **27 warnings confined to immutable evidence**:

- Both `SOURCE-DIFF.patch` files: trailing context whitespace at lines **44, 78, 127, 135, 141, 286, 302, 456, 477, 534, 549**.
- First-product `stderr.log` EOF blank lines:
  - components: **84**
  - incumbent-replacement: **51**
  - production-error: **30**
  - production-mount: **37**
- r2 production-error `stderr.log`: **3**.

Raw bytes were retained exactly as instructed. No source/config/prose warning occurred; no hook bypass was used.

Removed only the three owned zero-byte capture locks and the verified dependency symlink. Its target was untouched. All eight owned ignored `tmp` directories and ignored cache were preserved.

An initial preflight assertion incorrectly excluded the explicitly permitted `tmp` directories. It stopped before writes; the predicate was corrected to preserve them. No guard refusal occurred.

## Qualified closure

The summary retains axe color-contrast incompleteness, jsdom diagnostics, controlled route-error warnings and unconfirmed full cache/socket containment. These 34 passing selections establish bounded jsdom behavior; browser/AT/layout/full-web/queue/floor/CI/clone/landing acceptance and overall FD1 completion remain separate.

No runtime, push, PR, merge, main synchronization, canonical promotion or held-source action occurred. All holds survive.

**Stopped at the clean local checkpoint for root’s actual-commit verification.**