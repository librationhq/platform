#!/bin/sh
# mmdebstrap customization only. $5 is its fresh root in the build user namespace.
set -eu
umask 022
kind=$1
stage=$2
inputs=$3
release=$4
root=$5
export LC_ALL=C

in_root() {
    chroot "$root" /usr/bin/env -i HOME=/root PATH=/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C "$@"
}

# Install the exact package files already checked against the signed indexes.
debdir=/var/tmp/libration-debs
mkdir -m 0755 "$root$debdir"
if test "$kind" = workload; then
    tar -xzf "$inputs/apt-debs.tar.gz" --directory "$root$debdir" --no-same-owner docker-ce-cli.deb
    set -- "$debdir/docker-ce-cli.deb"
else
    test "$kind" = guest
    tar -xzf "$inputs/apt-debs.tar.gz" --directory "$root$debdir" --no-same-owner
    set -- "$debdir/containerd.io.deb" "$debdir/docker-ce.deb" "$debdir/docker-ce-cli.deb" \
        "$debdir/docker-ce-rootless-extras.deb" "$debdir/linux-image-$release.deb"
fi
in_root /usr/bin/env DEBIAN_FRONTEND=noninteractive /usr/bin/apt-get \
    -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false \
    --yes --no-install-recommends install "$@"
rm -rf "$root$debdir"

tar -xzf "$inputs/python-prefix.tar.gz" --directory "$root" --no-same-owner --no-overwrite-dir
cp -a "$stage/$kind/." "$root/"
in_root /sbin/ldconfig
in_root /usr/local/bin/python3.14 -I -c 'import lzma, sqlite3, ssl, sys; assert sys.version_info[:2] == (3, 14)'
in_root /usr/bin/docker --version

if test "$kind" = workload; then
    tar -xzf "$inputs/node-prefix.tar.gz" --directory "$root" --no-same-owner --no-overwrite-dir
    install -d "$root/var/tmp/libration-build/wheels" "$root/var/tmp/libration-build/npm-cache"
    cp -a "$stage/build/." "$root/var/tmp/libration-build/"
    tar -xzf "$inputs/wheelhouse.tar.gz" --directory "$root/var/tmp/libration-build/wheels" --no-same-owner
    tar -xzf "$inputs/npm-cache.tar.gz" --directory "$root/var/tmp/libration-build/npm-cache" --no-same-owner
    in_root /usr/local/bin/python3.14 -I -m pip --isolated install --no-index --only-binary=:all: --require-hashes \
        --find-links=/var/tmp/libration-build/wheels -r /var/tmp/libration-build/requirements.hash.txt
    in_root /usr/local/bin/python3.14 -I -m pip --isolated check
    in_root /usr/local/bin/python3.14 -I -c 'import psycopg, fastapi, httpx, procrastinate, uvicorn; assert psycopg.pq.__impl__ == "binary"'
    in_root /usr/local/bin/node -e 'if (!process.version.startsWith("v26.")) process.exit(1)'
    in_root /usr/local/bin/npm ci --offline --ignore-scripts --no-audit --no-fund \
        --cache=/var/tmp/libration-build/npm-cache --prefix=/var/tmp/libration-build/web
    test -x "$root/var/tmp/libration-build/web/node_modules/.bin/vitest"
    mv "$root/var/tmp/libration-build/web/node_modules" "$root/opt/libration/node_modules"
    rm -rf "$root/var/tmp/libration-build"
    install -d "$root/run"
    touch "$root/run/docker.sock"
else
    test "$kind" = guest
    in_root /usr/sbin/groupadd -g 1000 libration-job
    in_root /usr/sbin/useradd -u 1000 -g 1000 -d /var/lib/libration-job -m -s /usr/sbin/nologin libration-job
    in_root /usr/sbin/passwd -l root
    printf 'libration-job:100000:65536\n' > "$root/etc/subuid"
    printf 'libration-job:100000:65536\n' > "$root/etc/subgid"
    chmod 0700 "$root/var/lib/libration-job"
    install -d -m 0755 "$root/etc/libration/docker-client" "$root/srv/libration-workload"
    install -d -m 0700 "$root/opt/libration/seed"
    install -m 0644 "$stage/seed/workload.json" "$root/etc/libration/workload.json"
    install -m 0644 "$inputs/postgres.arm64.json" "$root/etc/libration/database-manifest.json"
    gzip -3 -c "$stage/seed/workload.tar" > "$root/opt/libration/seed/workload.tar.gz"
    gzip -3 -c "$inputs/postgres.tar" > "$root/opt/libration/seed/postgres.tar.gz"
    printf '/dev/vda / ext4 defaults 0 1\n' > "$root/etc/fstab"
    printf 'libration-guest\n' > "$root/etc/hostname"
    install -d "$root/etc/initramfs-tools/conf.d"
    printf 'MODULES=most\nCOMPRESS=gzip\n' > "$root/etc/initramfs-tools/conf.d/libration"
    for driver in 'CONFIG_VIRTIO_PCI virtio_pci' 'CONFIG_VIRTIO_MMIO virtio_mmio' \
        'CONFIG_VIRTIO_BLK virtio_blk' 'CONFIG_EXT4_FS ext4'; do
        set -- $driver
        if grep -Fqx "$1=m" "$root/boot/config-$release"; then
            printf '%s\n' "$2" >> "$root/etc/initramfs-tools/modules"
        fi
    done
    in_root /usr/sbin/mkinitramfs -o /boot/libration-initrd.img "$release"
    in_root /usr/bin/systemctl --root=/ set-default multi-user.target
    in_root /usr/bin/systemctl --root=/ enable libration-job.service
    in_root /usr/bin/systemctl --root=/ mask docker.service docker.socket containerd.service \
        getty@.service serial-getty@.service systemd-networkd.service systemd-networkd.socket \
        apt-daily.timer apt-daily-upgrade.timer
    test -x "$root/usr/bin/dockerd-rootless.sh"
    test -u "$root/usr/bin/newuidmap"
    test -u "$root/usr/bin/newgidmap"
fi

# Persist build evidence and remove build-only resolver configuration from the image.
in_root /usr/local/bin/python3.14 -I -c '
import json, re, ssl, subprocess, sys
from pathlib import Path

def output(*command):
    return subprocess.check_output(command, text=True).strip()

evidence = {"python": sys.version, "python_openssl": ssl.OPENSSL_VERSION,
            "docker_client": output("docker", "--version"),
            "packages": sorted(output("dpkg-query", "-W", "-f=${Package}=${Version}\n").splitlines())}
if sys.argv[1] == "workload":
    openssl = output("openssl", "version")
    if not re.match(r"^OpenSSL 3\.\d+\.\d+\b", openssl):
        raise SystemExit("workload requires OpenSSL 3.x")
    evidence.update(node=output("node", "--version"), npm=output("npm", "--version"), openssl=openssl,
                    git=output("git", "--version"), shasum=output("shasum", "--version"),
                    python_packages=json.loads(output(sys.executable, "-I", "-m", "pip", "--isolated", "list", "--format=json")))
else:
    evidence["dockerd"] = output("dockerd", "--version")
    evidence["kernel_config"] = Path("/boot/config-" + sys.argv[2]).read_text().splitlines()
    evidence["initrd_modules"] = [name for name in output("lsinitramfs", "/boot/libration-initrd.img").splitlines()
                                  if "/modules/" in name and ".ko" in name]
Path("/opt/libration/build-evidence.json").write_text(json.dumps(evidence, sort_keys=True) + "\n")
' "$kind" "$release"
rm -f "$root/etc/resolv.conf" "$root/etc/apt/sources.list"
if test -d "$root/etc/apt/sources.list.d"; then
    find "$root/etc/apt/sources.list.d" -maxdepth 1 -type f -delete
fi
