# Checkpoint inventory review — 2026-09-23

T0, off-cliff, report-only. Buildout is stopped. This is a filesystem/publishing audit, not product correctness, gate, landing, activation, or performance approval. No index changes, deletions, target imports, project scripts, tests, Docker, or runtime invocation occurred. No vault, parked campaign package, secret store, unrelated worktree, or symlink target was traversed.

## Result

Preserve the unique source, fixture snapshots, patches, reviews, manifests, logs, results, historical failures, disabled successors, and handoff records at their current paths in the isolated checkpoint ref. Exclude the narrowly enumerated reproducible caches and dependency symlinks below. Do not replace the preserved evidence with an opaque archive: existing manifests and recipes bind its paths and bytes. Neither old failures nor unexecuted candidates become accepted through checkpointing.

The initial `git ls-files --others --exclude-standard -z` snapshot contained **43,681 original entries / 675,457,732 bytes**, excluding the inventory file created by this audit itself: **43,398 regular files and 283 symlinks**. Root's concurrent checkpoint documents can increase the final count; root must derive the final index inventory after its own changes. Read-only `git status --short` also showed tracked modifications, which are outside this untracked-file inventory and remain root's checkpoint responsibility.

| Disposition | Entries | Bytes |
|---|---:|---:|
| Keep at original paths | 24,554 | 462,212,668 |
| Exclude generated caches/dependency symlinks | 19,127 | 213,245,064 |
| Ignored CPython caches, additional to snapshot | 55 | 633,375 |

The retained regular files number **24,541**, with **10,141 distinct SHA-256 contents / 213,192,223 distinct-content bytes** before Git compression. This supports an ordinary complete-path checkpoint: repeated fixture snapshots will naturally share Git objects. No original untracked file exceeds 50 MB; the largest is the preserved source11 worker `run01/child-results.json`, 1,972,151 bytes. No nested `.git` entries were found. Many fixture trees are copies of earlier/current candidate sources; similarity is not permission to delete their bound paths.

## Exact exclusions and proof

`EXCLUDE-generated.txt` inside the accompanying inventory archive is the exact 19,127-path list. It is restricted to:

- **18,623 Node compile-cache files / 167,744,204 bytes**, under `node-cache/` or `node-compile-cache/`. Existing authored runners expressly create these as `NODE_COMPILE_CACHE` outputs; for example `exchange/member-http-integration-2026-09-15/run.py:168–173`. They are architecture/version-specific generated caches, not source or verdict records.
- **234 optimized Vite dependency-cache files / 45,479,046 bytes**, under `.live-vite-cache/deps/`, `.live-vite-v2-cache/deps/`, or `.vite-cache/deps/`. Existing configurations expressly name these cache directories, for example `exchange/r6-browser-verification-2026-09-14/vite.config.mjs:10`. Preserve the configurations and source dependencies used to recreate them.
- **270 `node_modules` symlinks / 21,814 link-text bytes**: 269 point absolutely at this worktree's `web/node_modules`; one is a relative `../../../web/node_modules` link. Their targets were neither read nor included in this inventory. Recreate dependency installation/linking only as an explicit future runtime-preparation act.

A content search over every original regular non-cache untracked file found 40 files mentioning the named Node/Vite cache paths. These are runner/configuration declarations, corresponding source diffs, and the earlier `0124-inventory-before.json` / `0124-inventory-after.json` filename inventories. Those historical inventories record the cache filenames in `files_scanned`; keep them unchanged. The scan found no separate hash-bound cache-byte fixture requirement among the inspected regular files. This is a bounded repository scan, not a claim about external references.

**Retain all `dist/` outputs, formal and cached test-result JSON, logs, source maps outside the narrowly named optimized-dependency caches, rejected patches, negative fixtures, and historical/hash-bound candidates.** No broad `tmp`, `build`, `runtime`, `overlay`, `.cache`, `.vite*`, or `candidate` deletion is justified by this audit. In particular, five native-rehearsal `dist/` trees are retained because they represent built surfaces used by historical browser work.

The additional 55 ignored entries are all `.cpython-*.pyc` files. Every one has its corresponding `.py` source present (`ignored-without-source.txt` is empty). They can remain ignored; if root chooses local cleanup, these exact ignored paths are reproducible cache candidates. No cleanup was performed here.

## Portability and publishing risks

The remaining **13 symlinks** are fixture structure: two `.` links, one `../predecessor` link, and ten absolute links to source files under `exchange/r6-notice-client-2026-09-14/v4/candidate/web/src/console/`. Preserve them as links and preserve their targets at original paths. Do not recursively follow them during archive/copy operations. The ten absolute links will require explicit rebinding or materialization in a future portable successor; rewriting them now would alter historical fixtures.

**3,058 regular non-cache files contain machine-local paths** (`/Users/`, `/private/tmp/`, `/private/var/folders/`, or `/opt/homebrew/`). These include recorded source origins, runtime/native-library identities, commands, and historical logs. They disclose the local account/worktree layout and do not establish portable executability. Preserve the truthful record. A fresh machine must qualify/rebind its runtime rather than fabricate the old paths or reuse old runtime qualification as current evidence.

No untracked `.env`, private-key/certificate/credential-named file was found by filename screening. A content scan of every original regular untracked file found **zero matches** for PEM/OpenSSH private-key headers or high-confidence AWS, GitHub, OpenAI, Anthropic, and Slack credential-token patterns. It returned filenames only; no potential credential values were copied into this report. Fictional fixture passwords and loopback connection strings are intentionally present in the prepared code and evidence. This pattern scan is not proof that arbitrary secrets or personal data cannot exist: all prose was not manually re-read. A scan for the four hold-close source-name markers found only the existing prepared copy of `3_Engineering.md`; no vault source was opened. This does not certify unpublished narrative content as public-safe.

No large-blob publishing obstacle was identified at the requested 50 MB threshold. Repository size and machine-local metadata remain material considerations. The founder-authorized isolated checkpoint ref is the appropriate destination; a checkpoint is not a feature merge. Do not force-add ignored files or dereference the dependency links.

## Audit evidence and compact storage

Keep this report and `INVENTORY-data.tar.gz` (1,388,412 bytes; SHA-256 **4fa591d2e8ade3c22c1aaaa044d763751ea47943a3045109438bd053d81820c3**). The archive contains only this audit's machine-readable records, not product source or dependencies:

- `untracked-paths.nul`, the original NUL-delimited Git inventory; `untracked-inventory.tsv`, byte size/type/path. Their one self-created audit entry is excluded from original-content totals above.
- `ignored-paths.nul`, `ignored-inventory.tsv`, and empty `ignored-without-source.txt`.
- `symlinks.tsv`, exact link text without following targets.
- `EXCLUDE-generated.txt`, exact proposed cache/dependency-link exclusions.
- `retained-sha256.txt`, content hashes for all 24,541 retained original regular files.
- `credential-pattern-paths.txt` (empty), `cache-reference-paths.txt`, `machine-local-reference-paths.txt`, and `private-source-reference-paths.txt`.

The twelve loose files with these same names were made solely by this audit and are redundant once the archive is kept and verified. Root may omit/remove those exact loose duplicates after consuming `EXCLUDE-generated.txt`; this reviewer has not deleted them. No product artifact, historical report, or prior inventory is included in that disposable-audit-duplicate recommendation.
