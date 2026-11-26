# Mac job bridge for #657

The protected reusable workflow calls one root-owned executable. Keep the entry and its versioned bundle at `/Library/Application Support/LibrationRunner/libexec/host-v1`. Install `run` there byte-for-byte at mode `0755`. The caller pins its SHA-256 independently and passes the approved `config.json` SHA-256 to every invocation. The entry clears the inherited environment and invokes the private interpreter in isolated mode. Keep all bundle files and ancestors root-owned without group or other write permissions or extended ACLs. The signed launcher is the service's existing `/Library/Application Support/LibrationRunner/libration-job-vm`. Its digest and strict signature must agree with the approved package before launch.

Install the approved relocatable Astral CPython 3.14.10 ARM64 runtime with its private standard library under `host-v1`, with its actual executable at `host-v1/bin/python3.14`. The proposed archive is release `20261123` and the ARM64 Apple Darwin install-only archive for CPython 3.14.10, SHA-256 `167ad04069d3c43f087d995336e36b879ec2ad8dfcf99112c034350240d9ecdb`. The protected installation must verify this archive, screen the extraction, enforce immutable root ownership on its libraries, record the staged binary digest, and smoke-test isolated execution at the final path. That acquisition and installation did not run in the workstation fixtures. [Astral release](https://github.com/astral-sh/python-build-standalone/releases/tag/20261123)

Use the standard runner account already provisioned by the service. Its `_work` resolves inside `app`, and the checkout action selects the exact workspace `/Library/Application Support/LibrationRunner/app/_work/platform/platform`. The approved `config.json` equality pin comes from the admitted caller. Store it with these fields.

| Key | Approved value |
| --- | --- |
| `schema` | `libration-host-v1` |
| `runner_uid` | Dedicated standard macOS account's numeric UID |
| `python_archive_sha256` | SHA-256 of the approved Astral runtime archive |
| `launcher_sha256` | SHA-256 of the signed `libration-job-vm` at the service path |
| `files` | Exact manifest of relative paths and SHA-256 digests listed below |
| `assets` | SHA-256 of each approved `kernel.img`, `initrd.img`, `root.raw` in the bundle's `assets/` |

The `files` map has the exact keys `run`, `bin/python3.14`, `road/runner/job_input.py`, `road/runner/host-job/bridge.py`, `road/runner/host-job/evidence.py`, `road/scan.py`, `road/tier.py`, `road/path_map.toml`, and `tools/runner_shadow.py`. Use the approved #882 input source, the signed #881 launcher, and reader #880 from its reviewed revision. Keep the asset files immutable at mode `0444`. JobVM verifies the image digests against its staged clones.

## Caller steps

Provision a runner-owned mode-0700 `/Library/Application Support/LibrationRunner/state/slot` with no extended ACLs and root-owned ancestors. Store job-private state there on the same APFS volume as the assets. The bridge owns `bridge/` and `.bridge.lock` in this slot. JobVM separately owns `job/` and `.vm.lock`. The bridge never edits service registration or Actions runtime.

For every command supply the same values for `--run-id`, `--attempt`, `--sha`, `--config-sha256`, and `--job`. Suite commands also supply `--group 1` through `--group 8`. Pass these as quoted shell arguments from trusted inputs or Actions environment fields. Choose a distinct name for `actions/checkout` so the comparator recognizes exactly one checkout evidence step.

| GitHub step name | Arguments after the installed `run` |
| --- | --- |
| `Record checked-out commit` | `prepare --checkout "$GITHUB_WORKSPACE"` and the common binding flags |
| `One job of the suite` | `emit suite` and the common binding flags |
| `The oracle's rows that need a database, once` | `emit oracle` and the common binding flags |
| `The console's witnesses` | `emit vitest` and the common binding flags |
| Cleanup, using `if: always()` | `cleanup` and the common binding flags |

Keep normal success gating between oracle and Vitest. `prepare` packs and runs the VM once and compares the launcher's framed SHA with the archive whose packer verified actual Git HEAD. It prints that SHA only. A valid red receipt still reaches the appropriate named phase. The phase command prints strictly screened #880 records and returns the recorded ordinary exit. An incomplete result returns 70. The projector emits outer unittest trailers and supported ordinary failure identifiers, module deal/counts, and fixed oracle and Vitest summaries. It drops all other candidate bytes. No raw logs or workflow commands are written to step output.

Only the screened record persists across steps. Each phase is consumable once and must match the bound run, attempt and role. Cleanup leaves a marker for the most recent job so the same attempt cannot be restarted in place. A fresh GitHub attempt runs a fresh VM. A timeout or interruption yields no reusable result. If a prior launcher still holds its lock, the next job refuses the slot rather than deleting its files. The next idle job can clear stale bridge-owned scratch. Hard cancellation and physical VM release still require an installed-run witness.

## Local verification

Point `LIBRATION_TEST_READER` to the checked #880 source and run `python3.14 road/runner/host-job/test_bridge.py -v`. This exercises the real #882 packer, the integrated guest framing of fictional two-worker test output, the #880 parser, and separate synthetic fixtures for state, truncation, oversized output and subprocess timeout. The local bridge entry refuses the workstation invocation. Separate signed JobVM `check` with sealed placeholders establishes only Virtualization configuration and copy-on-write preflight. It does not run the installed account or boot an actual workload.
