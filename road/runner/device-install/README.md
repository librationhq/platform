# Offline device packet for #657

The agents project the exact protected source and a screened product artifact receipt into a small kit. A physical provisioning operator assembles the kit with the approved vendor releases, signed JobVM and delivered product image. Both operations are offline after their inputs are obtained. Installation is separate and inert. The fixed install root is `/Library/Application Support/LibrationRunner` and the dedicated account is `libration-ci`.

## Project the protected source kit

The orchestrator makes one private delivery folder and one small JSON plan on its authorized checkout. Use actual full protected main history SHAs. The following are the plan's keys and their meanings.

| Key | Value |
| --- | --- |
| `protected_head` | Independently observed protected main tip containing every source revision and the image selection |
| `sources` | Map of the exact protected SHAs for `stage` (#881), `input` (#882), `service`, `runtime` (guest supervisor and host bridge), `product` (builder and metadata reader), `comparison` (#880), and `installer` (this source) |
| `runner_uid` | Numeric UID from the screened account setup receipt |
| `launcher_sha256` | SHA-256 of the exact signed JobVM built under the protected #881 instructions |
| `bridge_sha256` | Independently reviewed bootstrap SHA-256 for the approved `host-v1/run` |
| `image` | Map of `head_sha`, positive numeric `run_id` and `run_attempt`, and `inner_sha256` from the exact protected product build |

The image selection's workload revision must equal `sources.runtime`. Each source role and the image selection must be in the protected anchor's Git ancestry. Record the anchor from GitHub and make only the named objects available. Supply the exact workflow attempt response and complete artifact listing from the read-only Actions API. The projector checks ancestry using the parents recorded in the commit objects and reads each named source file as a raw Git blob. It disables replacement objects, legacy grafts and lazy fetching for these reads. It checks the exact attempt with the reviewed artifact reader and exports only the screened receipt and protected blobs. The verified digest in the artifact name is for `provision.json`. It binds the build receipt, selection bytes and compressed payload. The wrapper ZIP checksum is separate. [Protected image attempt](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run-attempt) · [Artifact listing](https://docs.github.com/en/rest/actions/artifacts#list-workflow-run-artifacts)

```sh
python3.14 road/runner/device-install/prepare.py project \
  "$repo" "$plan" "$run_metadata" "$artifact_listing" "$kit"
```

The three-file kit contains `kit.json`, `prepare.py` and `apply.py`. Transfer the three printed SHA-256 values from the protected handoff. Keep the complete run responses and Git checkout with the agents. The physical bootstrap checks the `apply.py` digest before interpreting its bytes. It then copies and checks every kit file against the approved kit and verifies the archived Python before extraction. Assembly uses local files. A clone, GitHub sign-in and App credential stay outside the physical handoff.

## Assemble the physical packet

Use official runner `2.338.2` for Darwin ARM64 and the exact Astral CPython `3.14.10` Darwin ARM64 install-only gzip from release `20261123`. The preparer checks the published SHA-256 values before opening either archive. Both pinned releases use ASCII paths. The preparer rejects names that collide when compared case-insensitively and reserves the registration, scratch and lock paths under that same comparison. A symbolic link must point directly to an inventoried file or directory within its own payload root. Every directory traversed on the way to that target must be a real directory in the inventory. The official Astral generator moves members from `python/install/` to `python/`, and the packet requires a real `python/bin/python3.14` plus its private library. The real archives and installed interpreter must still pass their first device check. Use the protected JobVM build and sign steps to prepare the launcher. The preparer verifies that binary's hash and strict signature, then uses the reviewed service inventory and plist generator. [GitHub runner release](https://github.com/actions/runner/releases/tag/v2.338.2) · [Astral release](https://github.com/astral-sh/python-build-standalone/releases/tag/20261123) · [Astral archive construction](https://github.com/astral-sh/python-build-standalone/blob/20261123/src/release.rs)

Use the existing Apple Command Line Tools Python in the unprivileged physical operator's terminal. The protected handoff supplies `apply_sha` and `kit_sha`. Supply absolute direct paths, with the packet's output parent owned by that operator at mode `0700`.

```sh
/usr/bin/env -i /Library/Developer/CommandLineTools/usr/bin/python3 -I -S -B -c '
import hashlib, os, stat, sys
with os.fdopen(os.open(sys.argv[1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as script:
    info = os.fstat(script.fileno())
    if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= 65536:
        raise SystemExit("invalid device installer file")
    data = script.read(65537)
if hashlib.sha256(data).hexdigest() != sys.argv[2]:
    raise SystemExit("device installer digest differs")
sys.argv = sys.argv[1:2] + sys.argv[3:]
exec(compile(data, "device-install/apply.py", "exec"), {"__name__": "__main__"})
' "$kit/apply.py" "$apply_sha" bootstrap-assemble "$kit" "$kit_sha" \
  "$runner_archive" "$python_archive" "$signed_launcher" "$image_files" "$packet"
```

Apple Python 3.9 checks and copies the kit and pinned Astral gzip into fresh operator-private scratch. It screens the archive's inventory and uses Apple's `bsdtar` for extraction. The temporary Astral interpreter starts with a cleared environment and checks its exact version, executable, prefixes and private standard library before loading the copied consumer. Normal terminal interruption discards the temporary bootstrap scratch. After an abrupt stop, a retry picks fresh scratch. Preserve any packet already published and verify its manifest before use. Retire an orphaned `device-bootstrap-*` directory only after verifying its operator ownership and that the prior command has stopped.

Keep the exact product image and official releases on the physical side. The resulting `payload/` tree includes an 8 GiB logical sparse disk. Preserve the holes if transferring that directory. Keep the packet outside the runner's writable paths. Give the dedicated account read access to the stage archive, signed probe, and screened scripts through the agreed transfer. The printed `bundle.json` digest and script checksums bind the physical handoff. A missing or mismatched input leaves the packet unpublished.

## Stage under the standard account

In the dedicated account, compare the stage script against its screened digest. The protected script checks the release and records the inert stage. The signed launcher capability probe only reports platform support. Compare the launcher against the approved hash before running this probe. Stop on refusal.

```sh
/usr/bin/env -i /bin/sh "$packet/stage/stage-macos.sh" "$packet/stage/release.tar.gz" && \
  "$packet/payload/libration-job-vm" capability
```

## Apply with administrator authority, leaving the listener offline

The orchestrator supplies the exact command values `packet`, `apply_sha` and `bundle_sha` from the screened delivery. Use the existing Apple Command Line Tools Python, the direct path verified with the #881 toolchain. The bootstrap verifies the exact installer bytes before interpreting them. It takes no user-supplied install path. Copy and verify every file under a private temporary sibling, then publish the complete tree with one rename. Ordinary retries revalidate the exact inactive tree. The script recognizes and clears only its own marked incomplete staging directory (or an empty staging directory), and refuses a changed installation. The root installation does not consult the account's home and never creates or loads a launchd job.

```sh
sudo /usr/bin/env -i /Library/Developer/CommandLineTools/usr/bin/python3 -I -B -c '
import hashlib, os, stat, sys
with os.fdopen(os.open(sys.argv[1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as script:
    info = os.fstat(script.fileno())
    if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= 65536:
        raise SystemExit("invalid device installer file")
    data = script.read(65537)
if hashlib.sha256(data).hexdigest() != sys.argv[2]:
    raise SystemExit("device installer digest differs")
sys.argv = sys.argv[1:2] + sys.argv[3:]
exec(compile(data, "device-install/apply.py", "exec"), {"__name__": "__main__"})
' "$packet/apply.py" "$apply_sha" apply "$packet" "$bundle_sha"
```

Save the line `inactive install configuration SHA-256 …` after the successful fixed-path install. This is the digest of the root-owned `libexec/host-v1/config.json`, independent of the packet manifest digest. Recheck the installed file and give the exact digest to the orchestrator for the later literal caller. No planned value can substitute for this receipt.

## Register, import and validate locally

After the owner confirms the separately approved exact organization group, selected workflow hash and repository policy, compare `register.sh` against its screened digest and run it explicitly from the dedicated account's physical, unrecorded terminal. It first runs the installed service reader and isolated CPython version and prefix check. It creates the separate writable registration copy from the staged archive. Type the one-time value only into the official masked prompt. The interactive command does not start the listener.

```sh
/usr/bin/env -i /bin/sh "$packet/register.sh"
```

Retry the same command if preparation stops before publishing the registration copy. Preparation always starts from a fresh private scratch directory and atomically publishes the complete copy. A prior published copy is preserved. If a prior interactive command may have reached GitHub, the owner first confirms whether the exact runner exists. With complete local state and the approved matching remote runner, continue with local import and validation. For an incomplete or uncertain registration, reconcile the exact remote record through the owner's normal recovery procedure. Only after verifying that the exact remote runner is absent and that the prior local command has stopped, run the same wrapper with `retry-after-empty-remote` to preserve the old copy in a private folder and prepare another verified copy. The wrapper refuses that retry when a local registration record exists. Retire only known scratch and registration copies after resolving the prior attempt.

In the authorized administrator terminal, repeat the exact verified bootstrap command using `import-registration` in place of `apply`. It copies only the three named local records and prints no values. An interrupted import can retry unchanged originals and completes missing copies without replacing an existing difference. It creates no launchd job. As `libration-ci`, run the reviewed service reader against the installed state.

```sh
/usr/bin/env -i /usr/bin/perl '/Library/Application Support/LibrationRunner/runner-service.pl' verify-registered
```

Confirm GitHub reports the intended runner routing and offline state. Compare the numeric ID on the owner's exact organization runner detail page with the installed `agentId` below. Record only the matching ID, organization `librationhq`, group `platform-isolated`, name `platform-mac-01`, label `platform-guest`, approved full reusable workflow SHA, installed configuration SHA-256 and selected launchd domain in the screened #657 receipt. [Runner acceptance](https://github.com/librationhq/platform/issues/657)

```sh
/usr/bin/plutil -extract agentId raw -expect integer -o - \
  '/Library/Application Support/LibrationRunner/app/.runner'
```

## Roll back and retire the runner

### Temporary rollback

During advisory observation, verify that the required hosted checks and independent x86-64 post-landing suite remain authoritative. Stop the Mac service and leave its valid registration offline. Pause the advisory caller through protected publication when needed to stop scheduling new work.

Before any decisive Mac cutover, rehearse a fictional rollback PR with the installed Mac offline. A keeper-published PR that restores the hosted workflow can run its candidate merge's hosted `checks` in `pull_request`, while protected main runs `road` in `pull_request_target`. Record both protected contexts, then record the protected squash and the independent hosted x86-64 suite on that exact commit. If a future decisive Mac route is already offline and its rollback PR cannot pass its protected checks, keep the runner offline and escalate the specific blocked check or queue entry to the road owner. The existing publication and merge protections apply throughout. [Runner acceptance](https://github.com/librationhq/platform/issues/657)

With the Mac accessible, wait for or cancel the admitted job and verify its conclusion and clean slot. For a user trial, as `libration-ci` run `/bin/launchctl bootout "gui/$(/usr/bin/id -u)/org.libration.platform-runner"`. For a persistent install, the administrator runs `/bin/launchctl bootout system/org.libration.platform-runner`. To keep it offline across reboot, retire the verified `/Library/LaunchDaemons/org.libration.platform-runner.plist` and retain the sealed original for approved reactivation. Use `launchctl print` on the same domain and label to confirm absence. Record that the listener and VM stopped and that the exact runner is offline. [Launchd job lifecycle](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/CreatingLaunchdJobs.html)

### Permanent retirement

Verify hosted authority and retire the advisory caller through protected publication. Stop the recorded service as above. The organization owner checks the numeric ID and organization, group and name against the receipt before selecting **Remove** on the exact runner. With the Mac accessible, use the interactive procedure below. With the Mac inaccessible, the owner uses **Force remove this runner** on that record. Independently verify the exact ID is absent after either route. If the Mac is inaccessible, defer local retirement until the operator can verify the stopped domain, job teardown and exact files. [GitHub runner removal](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/remove-runners#removing-a-runner-from-an-organization)

### Interactive removal on a reachable Mac

Run in `libration-ci`'s physical, unrecorded terminal once the stopped state is verified. Set `runner_id` to the recorded, owner-confirmed positive numeric ID. The installed reader checks the sealed application and saved registration route. The procedure prepares a fresh private writable copy from the pinned #881 stage archive and copies the three registration records into it. The vendor command deletes the stored ID from GitHub, then clears the registration records in that copy. The sealed install and any retained original or earlier working copies still hold their own records. Type the one-time value from the owner's GitHub screen only at **Enter runner remove token:** in that command. Keep the value out of arguments, environment variables, chat, recordings and receipts. [Pinned remove implementation](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Listener/Configuration/ConfigurationManager.cs#L527-L609) · [Masked prompt](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Listener/CommandSettings.cs#L280-L286)

```sh
(
  set -eu
  umask 077
  test "$(/usr/bin/id -un)" = libration-ci && test -t 0 && test -t 1 || exit 1
  case "$runner_id" in ''|0*|*[!0-9]*) exit 1 ;; esac
  base='/Library/Application Support/LibrationRunner'
  local_home=/Users/libration-ci
  stage_root=$local_home/.libration-runner
  archive=$stage_root/2.338.2/release.tar.gz
  /usr/bin/env -i /usr/bin/perl "$base/runner-service.pl" verify-registered
  test "$(/usr/bin/plutil -extract agentId raw -expect integer -o - "$base/app/.runner")" = "$runner_id" || exit 1
  test -d "$stage_root" && test ! -L "$stage_root" || exit 1
  test "$(/usr/bin/stat -f '%u:%Lp' "$stage_root")" = "$(/usr/bin/id -u):700" || exit 1
  test -f "$archive" && test ! -L "$archive" || exit 1
  scratch=$(/usr/bin/mktemp -d "$stage_root/removal-$runner_id.XXXXXXXX")
  listing=$(/bin/ls -lde "$stage_root" "$scratch")
  if printf '%s\n' "$listing" | /usr/bin/grep -q '^[[:space:]]*[0-9][0-9]*:'; then exit 1; fi
  printf 'Private removal copy %s\n' "$scratch"
  /usr/bin/install -m 0600 "$archive" "$scratch/release.tar.gz"
  actual=$(/usr/bin/shasum -a 256 < "$scratch/release.tar.gz")
  test "${actual%% *}" = 25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388 || exit 1
  /bin/mkdir -m 0700 "$scratch/app"
  /usr/bin/bsdtar -xf "$scratch/release.tar.gz" -C "$scratch/app" \
    --no-same-owner --no-same-permissions --no-acls --no-xattrs --no-fflags --no-mac-metadata
  test ! -e "$scratch/app/.service" && test ! -L "$scratch/app/.service" || exit 1
  for record in .runner .credentials .credentials_rsaparams; do
    test ! -e "$scratch/app/$record" && test ! -L "$scratch/app/$record" || exit 1
    /usr/bin/install -m 0600 "$base/app/$record" "$scratch/app/$record"
    /usr/bin/cmp -s "$base/app/$record" "$scratch/app/$record" || exit 1
  done
  test "$(/usr/bin/plutil -extract agentId raw -expect integer -o - "$scratch/app/.runner")" = "$runner_id" || exit 1
  cd "$scratch/app"
  exec /usr/bin/env -i HOME="$local_home" PATH=/usr/bin:/bin:/usr/sbin:/sbin LC_ALL=C \
    /bin/bash ./config.sh remove
)
```

### Reconcile interruption and clean up

- If the command stops early, check the exact remote ID before doing anything further. If it is absent, remote removal is complete and only local retirement remains. If the same ID is still present, wait for the old process to exit, verify the sealed installed state and stop evidence again, then use a fresh copy and a newly issued removal value for that runner. Preserve the earlier working directory until reconciliation. If identity or remote state is uncertain, leave the service stopped and preserve all copies. Force removal is the alternative for an inaccessible host. A same-name replacement is a different registration. [Pinned local and remote ordering](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Listener/Configuration/ConfigurationManager.cs#L552-L613)
- After the owner confirms remote absence and the operator confirms no job, VM, listener or removal command remains, reconcile local state separately. The removal command acts on its scratch app. The sealed install, original registration and retry copies, and inert #881 stage have separate records. Use the approved `bundle.json` inventory for installed files and the pinned archive inventory for the extracted copies. Include only the recorded three registration files, generated wrapper files, work/diagnostic entries, launcher plist, locks and scratch entries that belong to this install. For each known file or symlink, verify the recorded path, type, owner and available digest, then unlink the exact entry. Use `rmdir` on recorded directories deepest first, which leaves any unexpected content in place. Preserve changed, unowned or unrecorded contents for the owner. Keep the dedicated account. Record any pending cleanup and follow it to a screened disposition.
- Keep the #657 receipt with the road owner and Mac operator. During operation, keep the approved routing, hashes, runner ID, launchd domain, version and update deadline reproducible at each change. To close acceptance for the running service, retain the live registration and record the removal procedure, fictional rehearsal, continuing custody and both independent approvals. If the owner later retires the runner, record the protected hosted squash and successful run, offline and teardown evidence, owner-confirmed remote absence, and the disposition of each local copy. [Runner acceptance](https://github.com/librationhq/platform/issues/657)
