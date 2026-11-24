# Single-job Linux VM

The launcher is an Apple silicon macOS executable using the system Virtualization framework. It creates one Linux guest with two vCPUs, 4 GiB of memory, an entropy device, and three virtual block devices. The configuration exposes no host networking, directory sharing, VM sockets, or serial console. The guest's container engine lives inside its VM. A host supervisor owns the launcher, inputs, evidence directory, and process lifetime.

## Build and preflight

The candidate build uses Apple Command Line Tools `27.2.0.0.1792721180`, Swift `6.4.2` (`swiftlang-6.4.2.1.9 clang-2100.4.1.1`), macOS SDK `27.2` build `26B118`, and the `arm64-apple-macosx14.0` deployment target. It uses the SDK frameworks and no third-party build dependencies. From the trusted checkout, use a private build directory and the following commands. [Apple Virtualization entitlement](https://developer.apple.com/documentation/bundleresources/entitlements/com.apple.security.virtualization)

```sh
test "$(xcrun --sdk macosx --show-sdk-build-version)" = 26B118
xcrun --sdk macosx swiftc -swift-version 6 -target arm64-apple-macosx14.0 \
  -O -warnings-as-errors -parse-as-library -import-objc-header road/runner/JobVM.h \
  -module-cache-path "$build_directory/module-cache" \
  -o "$build_directory/libration-job-vm" road/runner/JobVM.swift
codesign --force --sign - --entitlements road/runner/job-vm.entitlements \
  "$build_directory/libration-job-vm"
codesign --verify --strict "$build_directory/libration-job-vm"
shasum -a 256 "$build_directory/libration-job-vm"
JOB_VM_BINARY="$build_directory/libration-job-vm" python3.14 road/runner/test_job_vm.py -v
"$build_directory/libration-job-vm" capability
```

Install through the protected route with the executable and trusted asset files owned outside the runner's authority to modify. The supervisor checks the installed executable's approved SHA-256 before each use. `capability` reads Apple's support flag. `check` stages and authenticates the supplied snapshots, creates the framework configuration and disks, then discards them. A successful `check` establishes file and configuration construction preflight. Launch requires framework validation and a live boot under the installed runner identity.

## Supervisor interface

```text
libration-job-vm check SLOT ASSETS KERNEL_SHA INITRD_SHA ROOT_SHA INPUT INPUT_SHA
libration-job-vm run SLOT ASSETS KERNEL_SHA INITRD_SHA ROOT_SHA INPUT INPUT_SHA OUTPUT_DIR SECONDS
```

`SLOT` and `OUTPUT_DIR` are existing directories owned by the runner, mode `0700` without extended ACLs. Give each invocation its own empty output directory. The directory paths must be absolute and have no symlink components. Use a fixed slot provisioned outside Actions' checkout or the guest's control. The launcher checks administrator group membership before `run`. The installed supervisor chooses the dedicated standard account and verifies ownership and ACLs on all ancestors. The supervisor obtains digests from protected image configuration and hashes the input from its own pinned, sparse checkout producer. The producer stages completed, read-only regular files on the same APFS volume as the slot.

The launcher holds an exclusive slot lock while preparing and running the VM. Preparation discards a previous generation's named files before cloning anything. It opens the source files without following symlinks, clones each file with copy-on-write, and checks its clone's SHA-256. Framework errors, admission errors, and cleanup errors yield exit 70. `SECONDS` limits the launcher process lifetime to between 1 and 1,800 seconds from admission. Handle a signaled or timed-out invocation as infrastructure failure and discard its output. The supervisor owns signal handling, reaping, and cleanup of input and result directories. Confirm that cancellation and forced process death also stop the Virtualization guest on the isolated installation. On restart the next lock holder discards a stale job directory before provisioning any new VM. Use an externally bounded volume or verify free capacity for the installation. A writable root copy can consume up to 24 GiB of blocks per active slot.

## Offline guest inputs and evidence

The trusted image producer supplies `kernel.img`, `initrd.img` and `root.raw` under `ASSETS` and pins each digest. The guest needs an Apple silicon compatible Linux arm64 kernel and initramfs with virtio block and the root filesystem driver, and a raw filesystem image mountable as `/dev/vda`. The root device is a writable clone. Build the trusted root with the pinned interpreter, Node, package caches, the Linux engine and its required images, test tooling, and the protected guest supervisor. The guest's init launches that supervisor without login or network access. [Apple Linux boot example](https://developer.apple.com/documentation/virtualization/running-linux-in-a-virtual-machine)

`/dev/vdb` is the read-only raw input image. Its filesystem and versioned work description belong to the input producer and guest supervisor. Include only the allowed synthetic checkout, pinned revision and selected job, with no `.git` metadata, credentials or host paths. The guest supervisor mounts the input read-only, verifies the requested job, and supplies the checkout to the test container. The container can use a separate working copy inside the guest when tests or package installation require writes. The engine and any service containers use the guest's own files and loopback. [Apple read-only block attachment](https://developer.apple.com/documentation/virtualization/vzdiskimagestoragedeviceattachment/isreadonly)

`/dev/vdc` is a freshly zeroed 8 MiB raw result disk. Write the exact bytes `LIBRATION-VM-1\n`, a single byte `0x00` for test success or `0x01` for test failure, a four-byte unsigned big-endian count, then that many bytes of candidate log. The payload must be nonempty and fit in the remaining disk bytes. Flush the result device before guest shutdown. A clean shutdown and well-formed receipt produce exit 0 or 1 and a private `candidate.log` in `OUTPUT_DIR`. The launcher emits only fixed messages. The caller handles the output as untrusted bytes and uses command-safe presentation. Confirm the guest supervisor and result disk are beyond the reach of code under test before associating the candidate bytes with a protected test verdict. A missing or malformed receipt yields exit 70.
