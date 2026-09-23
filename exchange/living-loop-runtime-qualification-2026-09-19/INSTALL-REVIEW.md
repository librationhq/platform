# Independent offline installation review

2026-09-19 — `/root/retention_schedule_review`. T0/off-cliff, report only. I made none of the plan, archives or executor. **READY for the exact root-owned local installation below.** No material static discrepancy found. This is not runtime qualification or a landing verdict.

## Exact reviewed bytes

| Artifact | SHA256 |
| --- | --- |
| INSTALL-PLAN.json | `8d90867c35a53867f87e739ebaa7f6de01e82cbb551f6801739262af494c0273` |
| INSTALL-PREPARATION.md | `17fe8440bc812a8b0cc7fd4cf18292126f9431af724c082f880882bc7ce4efa8` |
| requirements.proposed.txt | `49e62c6a2b10282788d8b51646ba8d001b81eb8c1a37de3615a07551a0191941` |
| STAGED-WHEELS.json | `e27ac0dfc2579f92625e5820458ce8290cb1af1cbe55ee94eac6e9fa10d2ac8c` |
| install_local.py | `c90d80ba3950035d3445619ba897378ea0532eb76f33621d06217bceab9f0080` |

## Independent checks

Stdlib filesystem, ZIP, CSV, email-metadata and hash inspection verified all sixteen staged archive sizes and hashes. The staged manifest, plan and sixteen pinned requirement lines agree exactly, including the sole requested `psycopg[binary]` extra. The wheels directory contains exactly that selection. All 529 archive files are uniquely accounted for: 513 SHA256/size RECORD checks pass; the sixteen RECORD files alone are unhashed. No traversal, symlink/special-file member, overlapping path, `.data` install relocation, `.pth`/startup hook, bytecode or archive script member was found. All thirteen native members match their bound bytes and ARM64 signatures; the nine additions are pure Python. The seven reused archive hashes match the prior selection, irrespective of their original staging directory.

Actual METADATA, WHEEL and entry-point declarations match the plan. All sixteen Python constraints and 23 active dependency edges admit the stated CPython 3.12/macOS selection; 81 requirements are inactive under its markers and unselected extras. FastAPI, HTTPX and IDNA CLI declarations and AnyIO's pytest plugin remain declarations only. Archive self-consistency does not authenticate the publisher or establish runtime security.

I rehashed the interpreter, bundled pip seed, ensurepip/venv sources, referenced manifests/previous plan and the seven declared later-native inputs. Static bootstrap/config source inspection confirms local bundled pip selection under the measured empty `WHEEL_PKG_DIR`, ensurepip's `--no-index` local-wheel path, and pip's `/dev/null` configuration bypass even with isolated option handling. Standard ensurepip's internal `--upgrade` seeds this new environment; it does not upgrade a prior runtime or authorize a download.

The scratch path resolves to itself, is a non-symlink directory with mode `0700`, and currently contains only `wheels`. The new `venv` is absent, including as a dangling symlink; execution outputs are absent. This is an observation now, not a substitute for the executor's immediate prechecks.

## Finite execution boundary

The fully read executor pins the plan and rehashes its execution inputs. It invokes the exact two argv lists sequentially, with scratch cwd, closed stdin and only the four declared environment entries. Venv uses the pinned interpreter and `--copies`; target installation uses local hashed wheels with `--no-index`, `--no-deps`, binary-only, no cache, no compilation and no input. There is no shell expansion, download, prior-runtime installation target, CLI/plugin invocation or retry. Only the new scratch and this packet's execution evidence receive writes.

Each direct child has a 60-second deadline in its own process group, followed on timeout by group TERM, a three-second wait, group KILL if still needed, and a five-second reap wait. Output files are exclusive; command exits, timeout state and hashes are retained. Failure stops progression and preserves partial scratch. This is the reviewed known bootstrap/install process path, not a universal descendant-containment claim. Root must read this verdict before execution: the executor's report-existence check cannot interpret an approving verdict.

Afterward, actual exits and installed-byte inventory remain owed. No target was imported or installed in this review. Framework compatibility, the visible Starlette fallback warning, source-origin/native checks, thread cleanup and prohibited-action checks remain the later preflight's work. No API, DB, provider, real-data, parked-package or reserved action is admitted here.
