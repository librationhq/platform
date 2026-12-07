# Stage the macOS runner

This stage prepares an inert GitHub Actions runner package on the agents' Apple silicon Mac.
The owner creates a local **Standard** account with short name `libration-ci` and home `/Users/libration-ci` in **System Settings → Users & Groups**.
Keep that account dedicated to the runner and leave it signed out of online services.
The orchestrator retrieves `road/runner/stage-macos.sh` from the protected squash recorded on #657 and supplies the exact file plus its SHA-256 in the handoff.
The owner transfers just that file to the dedicated account as `/Users/libration-ci/stage-macos.sh`.
The runner account needs no repository clone or GitHub sign-in.
In the dedicated account's terminal, compare `/usr/bin/shasum -a 256 /Users/libration-ci/stage-macos.sh` with the handoff digest.
When they match, run this command.
[Runner issue](https://github.com/librationhq/platform/issues/657)

```sh
/usr/bin/env -i /bin/sh "$HOME/stage-macos.sh"
```

To stage a copy of the [official Actions release archive](https://github.com/actions/runner/releases/tag/v2.338.2) already available to this account, pass its local path as the single argument. Both routes check the same pinned SHA-256 before extraction. The command checks the local identity, the owner and write permissions of the system executables and their directories, and the ownership, permissions and access control lists of the staged files. It prints one receipt ending in the expected SHA-256. A repeat compares the installed package and staged archive with the official pin and reports `already-staged` when they agree.

The verified archive and extracted files live in `$HOME/.libration-runner/2.338.2`. Staging requires room for a second extraction during repeat verification. Preserve the directory if staging refuses an existing installation. The lock at `$HOME/.libration-runner/.stage-lock` is removed on ordinary exit. If power is interrupted, first confirm staging has stopped. From the `libration-ci` account, this command checks the owner, private mode and path types before removing the empty lock. It preserves any unfinished staging directory for inspection.

```sh
runner_stage_root=/Users/libration-ci/.libration-runner
runner_stage_lock="$runner_stage_root/.stage-lock"
runner_stage_uid=$(/usr/bin/id -u)
[ "$(/usr/bin/id -un)" = libration-ci ] &&
    [ -d "$runner_stage_root" ] && [ ! -L "$runner_stage_root" ] &&
    [ -d "$runner_stage_lock" ] && [ ! -L "$runner_stage_lock" ] &&
    [ "$(/usr/bin/stat -f '%u:%Lp' "$runner_stage_root")" = "$runner_stage_uid:700" ] &&
    [ "$(/usr/bin/stat -f '%u:%Lp' "$runner_stage_lock")" = "$runner_stage_uid:700" ] &&
    /bin/rmdir "$runner_stage_lock"
```

Before registration, removal consists of deleting the staged version directory in this account.

Registration and activation are separate phases with their own approval on #657. GitHub's macOS service script uses a user LaunchAgent, so the service procedure must establish what happens after a Mac reboot and before login. [GitHub service guidance](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/configure-the-application) · [Pinned macOS runner service source](https://github.com/actions/runner/blob/v2.338.2/src/Misc/layoutbin/darwin.svc.sh.template#L9)

Run the offline staging tests on macOS from a checkout using `python3 road/runner/test-stage-macos.py`. The tests construct fictional archives in temporary directories. The production command uses the macOS system tools listed in the script.
