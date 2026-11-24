# Synthetic Linux guest for #657

This fixture exercises the launcher with an upstream arm64 Debian kernel, a small protected initramfs, one disposable FAT filesystem and one read-only input disk. It writes a marker into the writable copy and reads it back before recording the input's ordinary success or failure. A third input deliberately omits the receipt. The fixture checks the guest's read-only flag for `/dev/vdb` and refuses to emit a receipt when the root filesystem already contains the marker. It does not contain a GitHub runner, product checkout, database, container engine, credentials, or network work.

## Build on trusted workspaces

The offline Mac command needs Python 3.14 and Apple's `newfs_msdos`. Use an empty destination on the authorized volume, outside the checkout. An offline build writes three sealed input sectors, a sealed FAT12 root image, a SHA-256 inventory, and a source-only archive. The source-only archive has the two scripts and their boot directories. It has no shell or kernel, so it is evidence of archive construction only.

```sh
python3.14 road/runner/guest-fixture/build.py "$offline_output"
python3.14 road/runner/guest-fixture/test_fixture.py -v
gzip -dc "$offline_output/initrd-source.cpio.gz" | cpio -it
```

For bootable artifacts, have an authorized Debian 13 build workspace use its authenticated arm64 indexes for Debian `trixie` or `trixie-security` and the Debian archive keyring. The archive must already have passed APT's signature and validity checks. Use a fresh private download directory and absolute paths for the protected source and staging output. APT downloads both packages for inspection without installing them or running package scripts. The release pins are `linux-image-6.12.117+deb13-cloud-arm64:arm64=6.12.117-1` and `busybox-static:arm64=1:1.37.0-6+b9`. If the trusted source cannot provide these versions, record the failure and review the pins before changing them. [Debian cloud kernel package pool](https://deb.debian.org/debian/pool/main/l/linux-signed-arm64/) · [Debian BusyBox package and SHA-256](https://packages.debian.org/trixie/arm64/busybox-static/download) · [APT signed archive verification](https://manpages.debian.org/trixie/apt/apt-secure.8.en.html)

```sh
cd "$download_directory"
kernel='linux-image-6.12.117+deb13-cloud-arm64:arm64=6.12.117-1'
busybox='busybox-static:arm64=1:1.37.0-6+b9'
apt-cache policy "${kernel%%=*}" "${busybox%%=*}" > provenance-policy.txt
apt-cache show "$kernel" > provenance-kernel.txt
apt-cache show "$busybox" > provenance-busybox.txt
kernel_sha=$(awk '/^SHA256: / {print $2}' provenance-kernel.txt | sort -u)
apt-get -o APT::Get::AllowUnauthenticated=false download "$kernel" "$busybox"
python3 "$trusted_source/road/runner/guest-fixture/stage_debian.py" \
  ./linux-image-*_arm64.deb ./busybox-static_*_arm64.deb "$kernel_sha" "$vendor_output"
sha256sum "$vendor_output/vendor.json"
```

The staging command checks the kernel package against the authenticated index digest and BusyBox against its published SHA-256. It verifies each package's exact identity, reads only regular boot files and kernel modules, and checks the Linux arm64 boot header and static arm64 BusyBox format. It uses `dpkg-deb`, `depmod` and `modprobe --show-depends` from the trusted builder. Install-time tools may also need `zstd` to decode Debian module bytes. No module is loaded onto the builder. It stages the configured virtio transport, block and FAT dependencies in insertion order. Retain the signed-index evidence, tool versions and the `vendor.json` digest as provenance. The kernel requires initramfs gzip, devtmpfs and sysfs. [Linux initramfs format](https://docs.kernel.org/driver-api/early-userspace/buffer-format.html)

Transfer the verified vendor directory through authorized provisioning. On the Mac, use the independently recorded `vendor.json` SHA-256 from the trusted build. This binds the transferred bytes to the authenticated packages. Run from the reviewed fixture revision and use a fresh output directory on the APFS volume allocated to the runner. The bootable build writes `kernel.img`, `initrd.img`, `root.raw`, and the three input images. The launcher requires the files to be sealed and on the same APFS volume as its slot.

```sh
python3.14 road/runner/guest-fixture/build.py "$boot_output" \
  --vendor "$verified_vendor_directory" --vendor-sha256 "$approved_vendor_sha"
(cd "$boot_output" && shasum -a 256 -c SHA256SUMS)
```

## Verify on the isolated runner account

Use the reviewed, installed launcher from the companion launcher change. Run this only under the authorized standard runner identity after `capability` passes. Keep outputs in the runner's private workspace. Set `boot_output`, `slot` and `results` to absolute paths without symlink components. Use an existing clean `0700` slot and results directory on the same APFS volume, without additional ACLs.

```sh
hash() { shasum -a 256 "$1" | awk '{print $1}'; }
kernel_sha=$(hash "$boot_output/kernel.img")
initrd_sha=$(hash "$boot_output/initrd.img")
root_sha=$(hash "$boot_output/root.raw")
run_fixture() {
  input="$boot_output/$1.raw"
  output="$results/$2"
  launcher_error="$results/$2.launcher.stderr"
  mkdir -m 700 "$output" || return 1
  actual=0
  "$launcher" run "$slot" "$boot_output" "$kernel_sha" "$initrd_sha" "$root_sha" \
    "$input" "$(hash "$input")" "$output" 120 2>"$launcher_error" || actual=$?
  test "$actual" -eq "$3" || return 1
  if test "$3" -eq 70; then
    test ! -e "$output/candidate.log" || return 1
    grep -Fqx 'job-vm: missing or malformed candidate guest receipt' "$launcher_error" || return 1
  else
    grep -Fqx "fixture status=$4, expected completed, guest filesystem started clean" \
      "$output/candidate.log" || return 1
  fi
  test ! -e "$slot/job" && test "$(hash "$boot_output/root.raw")" = "$root_sha"
}
run_fixture success first 0 completed &&
run_fixture failure second 1 queued &&
run_fixture missing third 70 omit &&
run_fixture success fourth 0 completed
```

The missing case requires the launcher's fixed receipt error. The guest powers off cleanly only after the fixture has completed. The final repeat checks that a previous write did not persist through the slot. These cases exercise virtio disk order, clean poweroff, the result boundary and reuse after normal teardown. Forced cancellation, repository data isolation, the per-job database engine, and test-suite parity have their own acceptance cases under #657.
