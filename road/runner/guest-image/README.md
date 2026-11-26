# ARM64 Linux workload image for #657

This recipe builds one Debian ARM64 guest for the #881 launcher. The image contains the reviewed workload supervisor and its parser, a private rootless Docker daemon, its two offline image archives, Python 3.14, and the systemd boot and shutdown units. The workload container adds Node 26, the locked Python wheels, native offline npm dependencies, Git, Bash, the Docker client, OpenSSL 3.x and Perl `shasum`. `psql` and `pg_isready` are supplied by the pinned PostgreSQL image, and the workload uses psycopg's binary package. The build records the actual runtime and OpenSSL versions. The launcher still supplies `/dev/vda` as a disposable writable clone, `/dev/vdb` as the screened read-only input, and a new eight-MiB `/dev/vdc` for the result. It gives the guest no virtual NIC. [#657 acceptance](https://github.com/librationhq/platform/issues/657) · [Docker rootless requirements](https://docs.docker.com/engine/security/rootless/)

## Protected build

Use the separately reviewed standard `ubuntu-26.04-arm` GitHub-hosted job. It starts after a protected `main` push in the private platform repository that changes `road/runner/guest-image/selection.json`. Publish the reviewed workflow at `.github/workflows/runner-guest-image.yml`. Land the reviewed selection once the required source revisions are on protected main. GitHub lists this label for private repositories. Ubuntu 26.04 provides e2fsprogs 1.47.2. Importing a tar filesystem into `mke2fs` needs version 1.47.1 or later and libarchive support. The command proves that support on a small fictional filesystem before fetching guest payloads. It also checks free disk. Before checkout, the job installs Ubuntu’s signed `mmdebstrap=1.5.7-3` through the system package manager. The unprivileged builder independently obtains that version from the signed Ubuntu ARM archive and compares the extracted executable with the root-owned `/usr/bin/mmdebstrap`. Both roots use the installed application in unshare mode. Its documented copy-in hook transfers each root’s verified inputs from private scratch. The build rejects a root tar that retains the transfer directory. The builder runs the verified `umoci` from private scratch and uses the hosted Skopeo to read OCI images. [GitHub runner classes](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#standard-runners-for-private-repositories) · [Ubuntu mmdebstrap manual](https://manpages.ubuntu.com/manpages/resolute/en/man1/mmdebstrap.1.html) · [Ubuntu e2fsprogs](https://packages.ubuntu.com/resolute/e2fsprogs) · [Upstream tar support](https://github.com/tytso/e2fsprogs/blob/master/doc/RelNotes/v1.47.1.txt)

The protected `road/runner/guest-image/selection.json` supplies this reviewed source selection. A missing, incomplete or unlanded selection fails before fetching guest assets.

| Field | Value to review |
| --- | --- |
| `workload_revision` | Full protected commit containing the reviewed runtime and final input packer. |
| `dependency_revision` | Full protected dependency baseline whose requirements and npm files must match the candidate. |
| `wheel_lock_revision` | Full protected shared #452 lock commit. It supplies the hashed pip requirements, official Python and Node index pins and the pgvector index. #740 is a proposal until it lands on protected main. |
| `apt_snapshot` | Official Debian trixie snapshot timestamp in `YYYYMMDDTHHMMSSZ` form. |
| `debian_key_fingerprint`, `docker_key_fingerprint` | Full uppercase primary fingerprints independently confirmed for Debian's trixie archive key and Docker's Debian package key. |
| `docker_ce_version`, `containerd_version` | Exact signed Docker CE version used for engine, CLI and rootless extras, and exact `containerd.io` version. Docker CE requires at least 29.5. |

A maintainer reviews these choices through the ordinary protected route. Use the archive's dated release identity and the package metadata from official vendor sources. The command discovers the exact ARM64 kernel package and verifies it and the engine packages against the signed indexes. The same verified local `.deb` files enter the image. Debian package dependencies resolve from the authenticated dated snapshot. [Debian archive keys](https://ftp-master.debian.org/keys.html) · [Debian snapshot archive](https://snapshot.debian.org/) · [Docker's Debian package source](https://docs.docker.com/engine/install/debian/) · [Shared dependency issue](https://github.com/librationhq/platform/issues/452) · [Shared pin proposal](https://github.com/librationhq/platform/pull/740)

The protected job uses separate steps for reading source and building. The checkout is sparse and leaves Git credentials unpersisted. `prefetch` uses the job's short-lived read-only checkout credential for the fixed source-file list and commits proven to be ancestors of protected main. `build` reads those Git objects locally, uses clean subprocess configuration, and accepts no job checkout credential. Both commands run from the protected builder source. The build output belongs in a fresh directory outside the checkout.

```sh
python -E -s -B road/runner/guest-image/provision_image.py prefetch
python -E -s -B road/runner/guest-image/provision_image.py build "$RUNNER_TEMP/libration-guest-image"
```

The command acquires OCI indexes by approved digest, verifies the unique Linux ARM64 child and hashes its exact configuration and layer bytes. The Python and Node prefixes come from those same verified bytes. Pip collects native wheels using the shared hashes and npm uses the exact lockfile's public registry URLs and SHA-512 integrities. Both caches are used offline inside the image build. npm lifecycle scripts remain disabled. The one-use input directory and its `pins.json` are generated and consumed by the protected process. There is no manual manifest or archive assembly. [OCI image format](https://github.com/opencontainers/image-spec) · [Skopeo copy](https://github.com/containers/skopeo/blob/main/docs/skopeo-copy.1.md) · [pip hash checking](https://pip.pypa.io/en/stable/topics/secure-installs/) · [npm ci](https://docs.npmjs.com/cli/commands/npm-ci)

The private `libration-guest-image-<squash>-<attempt>-<inner-sha256>` artifact contains `kernel.img`, `initrd.img`, `root.raw.zst`, `build.json` and `provision.json`. `build.json` contains the compressed and uncompressed hashes, package and runtime versions, dependency file hashes and OCI identifiers. `provision.json` binds the resolved selection and build hashes to the exact protected revision, workflow, run and attempt. Its SHA-256 is the artifact name’s inner digest. It records the signed package records and APT release file hashes. The 8 GiB sparse guest disk, 3 GiB input limit, 12 GiB admission threshold for free builder disk and 3 GiB compressed transfer limit are configured bounds. Record the actual storage, time and hosted minutes from the approved run. A failed command never promotes the requested output directory.

Use the private artifact from the exact verified protected squash and run attempt. Take the attempt metadata and full artifact listing from GitHub’s read-only Actions API. The receipt command selects exactly one unexpired artifact ID bound to the main push and recovers the inner SHA-256 from its immutable name. The GitHub wrapper digest is independent metadata. [Workflow run attempt API](https://docs.github.com/en/rest/actions/workflow-runs#get-a-workflow-run-attempt) · [Workflow run artifact API](https://docs.github.com/en/rest/actions/artifacts#list-workflow-run-artifacts)

```sh
python3 road/runner/guest-image/artifact_metadata.py receipt "$run_id" "$attempt" "$protected_squash" \
  "$attempt_metadata" "$complete_listing" > "$receipt"
```

Transfer that artifact directly to the dedicated Mac installation route, together with the separately verified metadata receipt. Verify the five extracted files on that route. The SHA-256 chain goes from the inner digest to `provision.json`, `build.json` and all three compressed-transfer assets. Decompress the root and verify the three uncompressed launcher hashes from `build.json` before sealing the files in the installed assets. The agents' checkout handles metadata only. [GitHub workflow artifacts](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts)

```sh
python3 artifact_metadata.py verify-files "$dedicated_delivery" "$receipt"
```

Run the offline fixture tests with:

```sh
python3 -m unittest discover -s road/runner/guest-image -v
ruby road/runner/guest-image/test_workflow.rb "$reviewed_workflow_file"
```

## First boot evidence

The root-only udev rules apply to `vda`, `vdb` and `vdc`. The boot unit checks their final permissions and Linux's loopback-only inventory. It then starts the UID/GID 1000 systemd user manager's rootless Docker service, loads the two OCI archives into an empty containerd-backed daemon and checks the observed ARM64 manifest identities. The database seed preserves the complete upstream index and the exact ARM64 manifest, config and layers. Other platform payloads are absent. With an approved digest reference, boot checks that Docker resolves the exact tag plus index, reports the canonical repository digest and selects the expected ARM64 child. It then creates an unstarted PostgreSQL container using that exact reference with pulls forbidden, removes that container and requires an empty daemon before the protected supervisor runs. The service stops the daemon on exit and requests clean poweroff for success or failure. The launcher timeout remains the deadline for a failure before the service starts. Rootful Docker and its socket are masked in the image. The private rootless daemon receives cgroup v2 delegation and uses its own storage and Unix socket. Docker Engine 29.5 or newer is required for the workload container's guest-local host network namespace. [Docker rootless cgroup configuration](https://docs.docker.com/engine/security/rootless/tips/#limiting-resources) · [Docker rootless networking](https://docs.docker.com/engine/security/rootless/troubleshoot/#known-limitations) · [Moby 29.5.2 load and inspect implementation](https://github.com/moby/moby/tree/docker-v29.5.2/daemon/containerd)

On the first isolated ARM64 boot, record actual block names and modes, cgroup controllers, engine version and IDs, the daemon socket peer, only loopback, and concurrent PostgreSQL reads through guest ports 5502 and 5503. Verify that no Docker pull occurs and that the root-owned supervisor and receipt cannot be written by the testing account. Repeat after a failed and cancelled job to verify the authorized teardown. Compare the runtime versions with the hosted controls, including the OpenSSL 3.x version used by the checkpoint witness. No native build, authentic guest boot, database job or qualification evidence is produced by the offline tests.
