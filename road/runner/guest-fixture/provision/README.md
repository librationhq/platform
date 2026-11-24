# Provision the Debian ARM64 boot fixture

Run the build from the reviewed source revision as an unprivileged user in a trusted Debian 13 ARM64 build container. It needs the Debian archive keyring, CA certificates, Python 3, APT, dpkg, kmod and zstd. Keep the source readable to the build user and the parent of the output private to that user. The build does a fresh authenticated APT update with the Debian archive keyring, obtains the exact kernel and BusyBox versions declared by `stage_debian.py` and stages them without installing either package. It checks the package digests and binds the screened output file inventory to the two signed release index digests. If Debian no longer serves either exact package or an index fails signature or validity checks, the build stops. Updating the fixture pins or qualifying a signed historical archive requires review. [Debian APT verification](https://manpages.debian.org/trixie/apt/apt-secure.8.en.html) · [Debian snapshot service](https://snapshot.debian.org/)

```sh
/usr/bin/python3 -I road/runner/guest-fixture/provision/provision.py build "$protected_revision" "$output"
```

The protected main squash that publishes the provisioning workflow or changes the guest fixture starts the hosted build automatically. It produces `guest-fixture-arm64.tar.gz` and `SHA256SUMS`. The artifact name contains the verified **inner** tar.gz SHA-256, the squash and the run attempt. GitHub's artifact `digest` describes the outer ZIP.

## Identify the artifact with read-only metadata

Set `squash` to the reviewed protected merge SHA, `agents_gh` to the authorized read-only GitHub App command and `receipt_dir` to a private task-owned directory. The workflow path is `.github/workflows/runner-fixture-provision.yml`. Wait for its run on that exact push to complete. The commands require a unique run and a complete, unambiguous artifact listing for its current attempt. [GitHub workflow runs](https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-workflow) · [GitHub run artifact metadata](https://docs.github.com/en/rest/actions/artifacts#list-workflow-run-artifacts)

```sh
actions_path=repos/librationhq/platform/actions
run_id=$("$agents_gh" api   "$actions_path/workflows/runner-fixture-provision.yml/runs?event=push&branch=main&head_sha=$squash&per_page=100"   --jq 'if .total_count == 1 and (.workflow_runs | length) == 1 then .workflow_runs[0].id else error("expected one exact provisioning run") end') || exit 1
"$agents_gh" api "$actions_path/runs/$run_id" --jq   '{id,path,event,head_branch,head_sha,run_attempt,status,conclusion,repository:(.repository|{id,full_name,private}),head_repository:(.head_repository|{id,full_name,private})}'   > "$receipt_dir/run.json" || exit 1
"$agents_gh" api "$actions_path/runs/$run_id/artifacts?per_page=100" --jq   '{total_count,artifacts:[.artifacts[]|{id,name,expired,workflow_run}]}'   > "$receipt_dir/artifacts.json" || exit 1
python3.14 -I road/runner/guest-fixture/provision/artifact_metadata.py   "$run_id" "$squash" "$receipt_dir/run.json" "$receipt_dir/artifacts.json"
```

The authorized provisioning owner retrieves the artifact by the verified run and artifact ID. Transfer the two data files to the dedicated Mac account with the reviewed scripts and the `inner_sha256` from that independently obtained receipt. It needs no GitHub sign-in. The unpack command verifies the tar.gz digest before reading the archive and verifies the vendor inventory before publishing the result. Use the `vendor_sha256` printed by successful unpack for the subsequent fixture build.

```sh
python3.14 road/runner/guest-fixture/provision/provision.py unpack   "$downloaded_bundle" "$approved_inner_sha256" "$unpacked"
python3.14 road/runner/guest-fixture/build.py "$boot_output"   --vendor "$unpacked/vendor" --vendor-sha256 "$verified_vendor_sha256"
```

The Debian build leaves the physical Mac untouched. The fixture README covers boot and ordinary success, failure and cleanup witnesses. Run the offline provisioning tests with `python3.14 road/runner/guest-fixture/provision/test_provision.py -v`. They use fictional inputs and do not contact Debian.
