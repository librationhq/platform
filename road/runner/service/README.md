# macOS runner service

The listener runs as the dedicated standard account `libration-ci`. The system service uses `UserName=libration-ci` after macOS has booted and the APFS volume is available. A user LaunchAgent is available for a foreground acceptance session and stops with that login session. Choose one launch domain for the slot. Keep the hosted checks authoritative through shadow qualification. [Apple launchd jobs](https://developer.apple.com/library/archive/documentation/MacOSX/Conceptual/BPSystemStartup/Chapters/CreatingLaunchdJobs.html) · [Runner acceptance](https://github.com/librationhq/platform/issues/657)

## 1. Prepare a handoff

From the protected service revision, prepare artifacts in a private directory using the official macOS arm64 `2.338.2` archive and independently approved SHA-256 values for `libration-job-vm` and `runner-service.pl`. The archive's pin comes from the same upstream release as #881. Use a copy of the archive held in the authorized preparer's private directory throughout verification and installation. The inventory is derived directly from that pinned archive, without extracting or executing it. The plist command creates and natively lints both files. [Pinned release](https://github.com/actions/runner/releases/tag/v2.338.2)

```sh
python3.14 road/runner/service/prepare.py inventory "$release_archive" "$approved_vm_sha" \
  "$approved_service_sha" "$handoff/expected.json"
python3.14 road/runner/service/prepare.py plists "$handoff/plists"
```

Record SHA-256 values for the inventory, both plists, guard and launcher in the protected handoff. Send only those artifacts and the already verified public runner archive to the authorized installer. Compare their digests with the handoff before using them. No repository checkout is needed in the runner account. For a local, no-daemon validation use `python3.14 road/runner/service/test_service.py -v`.

## 2. Provision the inactive application

This is a Mac administrator step, after #881 has staged the separate runner-owned registration copy. The approved installation path is `/Library/Application Support/LibrationRunner`. Check that it is absent and that its parents are root-owned directories, without symlinks, group/other write or ACL grants. Keep a list of the files created. Use the following commands from the administrator's authorized installation session with verified input paths. Stop on a failed command. This phase leaves the plists outside any launch directory and does not load either one.

```sh
base='/Library/Application Support/LibrationRunner'
test ! -e "$base" && test ! -L "$base"
umask 022
/bin/mkdir -m 0755 "$base" "$base/app"
/usr/bin/bsdtar -xf "$release_archive" -C "$base/app" \
  --no-same-owner --no-same-permissions --no-acls --no-xattrs --no-fflags --no-mac-metadata
/usr/bin/install -o root -g wheel -m 0644 "$handoff/expected.json" "$base/expected.json"
/usr/bin/install -o root -g wheel -m 0644 "$handoff/runner-service.pl" "$base/runner-service.pl"
/usr/bin/install -o root -g wheel -m 0755 "$handoff/libration-job-vm" "$base/libration-job-vm"
/usr/bin/install -o root -g wheel -m 0644 "$handoff/plists/launch-agent.plist" "$base/launch-agent.plist"
/usr/bin/install -o root -g wheel -m 0644 "$handoff/plists/launch-daemon.plist" "$base/launch-daemon.plist"
/usr/bin/install -d -o libration-ci -g staff -m 0700 "$base/app/_diag" "$base/app/_work" "$base/app/_tmp"
/usr/bin/install -o libration-ci -g staff -m 0600 /dev/null "$base/listener.lock"
```

As `libration-ci`, run the installed guard with `verify-installed` before registration. It checks the actual immutable files and their parents against the trusted inventory and verifies the private writable paths. Resolve any refusal through the protected handoff before registering. Repeat the check with `verify-registered` after importing the three registration files. The guard inspects only registration-file metadata and the non-secret routing settings in `.runner`. [Pinned runner paths and config file names](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Common/HostContext.cs#L371-L485)

```sh
/usr/bin/env -i /usr/bin/perl '/Library/Application Support/LibrationRunner/runner-service.pl' verify-installed
```

## 3. Register only after group approval

On the owner's GitHub device, confirm the saved organization group `platform-isolated` allows only `librationhq/platform` and the approved reusable workflow at its full protected commit SHA. The hardware jobs must be defined directly in that selected workflow. Stop if the account plan or saved settings cannot enforce both restrictions. Group registration uses the organization URL. Confirm the one-repository restriction as part of the acceptance evidence for #657. The provisional runner name is `platform-mac-01` and its only custom label is `platform-guest`. [GitHub runner group policy](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/manage-access) · [Workflow pin and direct-job restriction](https://docs.github.com/en/enterprise-cloud%40latest/actions/how-tos/manage-runners/self-hosted-runners/manage-access)

In the dedicated account's physical, non-recorded terminal, recheck the #881 staging receipt. Extract its verified archive into the new private directory `/Users/libration-ci/.libration-runner/registration-2.338.2`. Only this copy is changed by interactive configuration. The #881 staging directory stays inert and can be reverified by the same staging command. The owner opens **Organization Settings → Actions → Runners → New runner** on their own device and types the one-time value only into the runner's masked `What is your runner register token?` prompt. If any other option prompts again, including a replacement prompt, abort and check the saved policy. The registration output should leave the listener offline. [Pinned registration prompt](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Listener/CommandSettings.cs#L271-L286) · [Pinned terminal masking](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Common/Terminal.cs#L56-L90)

```sh
test "$(/usr/bin/id -un)" = libration-ci && test -t 0 && test -t 1 && (
  umask 077
  registration_app=/Users/libration-ci/.libration-runner/registration-2.338.2
  archive=/Users/libration-ci/.libration-runner/2.338.2/release.tar.gz
  archive_sha=25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388
  test -f "$archive" && test ! -L "$archive" || exit 1
  test "$(/usr/bin/shasum -a 256 < "$archive" | /usr/bin/awk '{print $1}')" = "$archive_sha" || exit 1
  /bin/mkdir -m 0700 "$registration_app" || exit 1
  /usr/bin/bsdtar -xf "$archive" -C "$registration_app" \
    --no-same-owner --no-same-permissions --no-acls --no-xattrs --no-fflags --no-mac-metadata || exit 1
  /usr/bin/env -i HOME=/Users/libration-ci PATH=/usr/bin:/bin:/usr/sbin:/sbin LC_ALL=C \
    /bin/bash "$registration_app/config.sh" \
      --url https://github.com/librationhq --runnergroup platform-isolated \
      --name platform-mac-01 --labels platform-guest --no-default-labels --work _work --disableupdate
)
```

After the terminal reports success, the Mac administrator imports only the named registration state. Verify each source is a single-link regular file owned by `libration-ci` at mode `0600` without ACLs before copying. Use the local files directly and leave their contents out of receipts. After the installed copy passes `verify-registered`, the owner retires the known `registration-2.338.2` workspace and its original copies of those records. Keep the independently sealed application and the untouched #881 staging tree. The listener reads the installed records where the upstream layout expects them. `_diag`, `_work`, and `_tmp` provide private writable state. Only the registration workspace receives the top-level generated `.env` and `.path`. [Pinned configuration store](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Common/ConfigurationStore.cs#L210-L253) · [Pinned environment import](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Listener/Program.cs#L172-L197)

```sh
base='/Library/Application Support/LibrationRunner'
registration_app=/Users/libration-ci/.libration-runner/registration-2.338.2
for record in .runner .credentials .credentials_rsaparams; do
  /usr/bin/install -o libration-ci -g staff -m 0600 "$registration_app/$record" "$base/app/$record" || exit 1
done
```

On the owner device, confirm the exact registered group, unique runner, `platform-guest` alone, and offline status. GitHub keeps the label assignment server-side. The local `.runner` verification proves the saved route and options. `--disableupdate` preserves the package pin. GitHub can refuse outdated runners, and its pinned code can request migrations that need a writable application root. If an update or migration is required, stop and prepare a separately reviewed sealed installation. [GitHub update window](https://docs.github.com/en/actions/reference/runners/self-hosted-runners#runner-software-updates-on-self-hosted-runners) · [Pinned runner registration and saved settings](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Listener/Configuration/ConfigurationManager.cs) · [Pinned migration writes](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Runner.Common/ConfigurationStore.cs#L333-L376)

## 4. Activate, interrupt and remove

Activation follows the separate #657 approval. In the isolated account run `verify-registered` with the same command shown above, replacing its final verb. The installed launchd job runs the verified vendor Node service host with a cleared environment, a private temp directory, and the stock `service` startup type and listener cancellation. The launchd program and its environment come from the protected installation, and the selected workflow supplies the immutable launcher. Rejected routes and a checkout that never runs code on the host still require an end-to-end witness. [Pinned service host](https://github.com/actions/runner/blob/d1eb12d4b115c301201de27d667284e1a80f2ab5/src/Misc/layoutbin/RunnerService.js#L23-L73)

- For a user-session trial, `libration-ci` starts `launchctl bootstrap "gui/$(/usr/bin/id -u)" "$base/launch-agent.plist"`. Stop that same label in the same domain with `launchctl bootout "gui/$(/usr/bin/id -u)/org.libration.platform-runner"`. Its absence after logout is expected.
- For the persistent route, the Mac administrator installs the exact root-owned, mode `0644` `launch-daemon.plist` as `/Library/LaunchDaemons/org.libration.platform-runner.plist`. Compare its approved SHA-256 and run `plutil -lint` on the installed copy before `launchctl bootstrap system /Library/LaunchDaemons/org.libration.platform-runner.plist`. Stop with `launchctl bootout system/org.libration.platform-runner`. Test boot after normal disk unlock with no signing or desktop login. Keep the existing disk security settings.
- Use one authorized fictional shadow job to verify the process UID and GitHub runner state. Stop the loaded job while the fictional VM is active. Record the GitHub cancellation or failure, listener and VM termination, and that the approved job slot is clean before the next admitted job. Restart in the same domain and repeat. Reboot and repeat for the system route, including a normal disk unlock where required. If there is any doubt that an outstanding job or guest stopped, leave the runner offline pending local verification.
- For rollback of routed checks, restore the approved hosted route first through the protected publication path. Unload the chosen service and confirm the GitHub record goes offline. Remove the installed daemon plist if that option was installed so it cannot restart on reboot. The owner removes the exact organization runner in GitHub. For the official local removal flow, prepare a fresh private writable copy from the verified archive, transfer only the three installed registration records at mode `0600`, and type the removal value only at the official masked prompt. Retire the temporary copy after removal. Delete only the verified installed and staged files from the recorded installation, after the owner confirms there is no active process or unowned material in those paths. [GitHub runner removal](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/remove-runners)

After #881's account creation and staging, the normal owner sequence has five action blocks. Approve the group and pinned workflow on GitHub, provision the inactive files as Mac administrator, register interactively as `libration-ci`, import and verify local state, and activate the selected service after approval. The fourth and fifth blocks can be done in one authorized Mac session while retaining the activation gate. This candidate leaves account creation, group policy, registration, activation, service interruption and reboot for the owner and independent verification.
