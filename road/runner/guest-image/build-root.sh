#!/bin/sh
# Runs inside the fresh mmdebstrap target, with only the explicit copy-in inputs.
set -eu
umask 022
transfer=/var/tmp/libration-transfer
test "$#" -eq 2 && test "$0" = "$transfer/build-root.sh" || exit 2
kind=$1
release=$2
case "$release" in [0-9]?*-arm64) ;; *) exit 2 ;; esac
case "$release" in *[!0-9a-z.+~-]*) exit 2 ;; esac
case "$kind" in
    workload) set -- docker-ce-cli.deb node-prefix.tar.gz wheelhouse.tar.gz npm-cache.tar.gz \
        build/requirements.hash.txt build/web/package.json build/web/package-lock.json ;;
    guest) set -- apt-debs.tar.gz postgres.tar postgres.arm64.json workload.tar workload.json ;;
    *) exit 2 ;;
esac
test ! -L "$transfer" && test "$(stat -c '%u:%a' "$transfer")" = 0:700 || exit 2
test -d "$transfer/$kind" && test ! -L "$transfer/$kind" || exit 2
for file in build-root.sh python-prefix.tar.gz "$@"; do
    test -f "$transfer/$file" && test ! -L "$transfer/$file" || exit 2
done

# Install the exact package files already checked against the signed indexes.
debdir=/var/tmp/libration-debs
mkdir -m 0755 "$debdir"
if test "$kind" = workload; then
    install -m 0644 "$transfer/docker-ce-cli.deb" "$debdir/docker-ce-cli.deb"
    set -- "$debdir/docker-ce-cli.deb"
else
    test "$kind" = guest
    tar -xzf "$transfer/apt-debs.tar.gz" --directory "$debdir" --no-same-owner
    rm "$transfer/apt-debs.tar.gz"
    set -- "$debdir/containerd.io.deb" "$debdir/docker-ce.deb" "$debdir/docker-ce-cli.deb" \
        "$debdir/docker-ce-rootless-extras.deb" "$debdir/linux-image-$release.deb"
fi
/usr/bin/env DEBIAN_FRONTEND=noninteractive /usr/bin/apt-get \
    -o Acquire::AllowInsecureRepositories=false -o APT::Get::AllowUnauthenticated=false \
    --yes --no-install-recommends install "$@"
rm -rf "$debdir"

tar -xzf "$transfer/python-prefix.tar.gz" --directory / --no-same-owner --no-overwrite-dir
rm "$transfer/python-prefix.tar.gz"
# copy-in preserves operator IDs in the staging directory. Install the overlay as guest root.
cp -a --no-preserve=ownership "$transfer/$kind/." /
/sbin/ldconfig
/usr/local/bin/python3.14 -I -c 'import lzma, sqlite3, ssl, sys; assert sys.version_info[:2] == (3, 14)'
/usr/bin/docker --version

if test "$kind" = workload; then
    tar -xzf "$transfer/node-prefix.tar.gz" --directory / --no-same-owner --no-overwrite-dir
    rm "$transfer/node-prefix.tar.gz"
    install -d /var/tmp/libration-build/wheels /var/tmp/libration-build/npm-cache
    cp -a --no-preserve=ownership "$transfer/build/." /var/tmp/libration-build/
    tar -xzf "$transfer/wheelhouse.tar.gz" --directory /var/tmp/libration-build/wheels --no-same-owner
    tar -xzf "$transfer/npm-cache.tar.gz" --directory /var/tmp/libration-build/npm-cache --no-same-owner
    rm "$transfer/wheelhouse.tar.gz" "$transfer/npm-cache.tar.gz"
    /usr/local/bin/python3.14 -I -m pip --isolated install --no-index --only-binary=:all: --require-hashes \
        --find-links=/var/tmp/libration-build/wheels -r /var/tmp/libration-build/requirements.hash.txt
    /usr/local/bin/python3.14 -I -m pip --isolated check
    /usr/local/bin/python3.14 -I -c 'import psycopg, fastapi, httpx, procrastinate, uvicorn; assert psycopg.pq.__impl__ == "binary"'
    /usr/local/bin/node -e 'if (!process.version.startsWith("v26.")) process.exit(1)'
    /usr/local/bin/npm ci --offline --ignore-scripts --no-audit --no-fund \
        --cache=/var/tmp/libration-build/npm-cache --prefix=/var/tmp/libration-build/web
    test -x /var/tmp/libration-build/web/node_modules/.bin/vitest
    mv /var/tmp/libration-build/web/node_modules /opt/libration/node_modules
    rm -rf /var/tmp/libration-build
else
    test "$kind" = guest
    /usr/sbin/groupadd -g 1000 libration-job
    /usr/sbin/useradd -u 1000 -g 1000 -d /var/lib/libration-job -m -s /usr/sbin/nologin libration-job
    /usr/bin/passwd -l root
    printf 'libration-job:100000:65536\n' > /etc/subuid
    printf 'libration-job:100000:65536\n' > /etc/subgid
    chmod 0700 /var/lib/libration-job
    install -d -m 0755 /etc/libration/docker-client /srv/libration-workload
    install -d -m 0700 /opt/libration/seed
    install -m 0644 "$transfer/workload.json" /etc/libration/workload.json
    install -m 0644 "$transfer/postgres.arm64.json" /etc/libration/database-manifest.json
    gzip -3 -c "$transfer/workload.tar" > /opt/libration/seed/workload.tar.gz
    rm "$transfer/workload.tar"
    gzip -3 -c "$transfer/postgres.tar" > /opt/libration/seed/postgres.tar.gz
    rm "$transfer/postgres.tar"
    printf '/dev/vda / ext4 defaults 0 1\n' > /etc/fstab
    printf 'libration-guest\n' > /etc/hostname
    install -d /etc/initramfs-tools/conf.d
    printf 'MODULES=most\nCOMPRESS=gzip\n' > /etc/initramfs-tools/conf.d/libration
    for driver in 'CONFIG_VIRTIO_PCI virtio_pci' 'CONFIG_VIRTIO_MMIO virtio_mmio' \
        'CONFIG_VIRTIO_BLK virtio_blk' 'CONFIG_EXT4_FS ext4'; do
        set -- $driver
        if grep -Fqx "$1=m" "/boot/config-$release"; then
            printf '%s\n' "$2" >> /etc/initramfs-tools/modules
        fi
    done
    /usr/sbin/mkinitramfs -o /boot/libration-initrd.img "$release"
    /usr/bin/systemctl --root=/ set-default multi-user.target
    /usr/bin/systemctl --root=/ enable libration-job.service
    /usr/bin/systemctl --root=/ mask docker.service docker.socket containerd.service \
        getty@.service serial-getty@.service systemd-networkd.service systemd-networkd.socket \
        apt-daily.timer apt-daily-upgrade.timer
    test -x /usr/bin/dockerd-rootless.sh
    test -u /usr/bin/newuidmap
    test -u /usr/bin/newgidmap

    # The rootless daemon invokes sysctl by name inside its network namespace.
    daemon_path=$(sed -n 's/^Environment=PATH=//p' /etc/systemd/user/libration-docker.service)
    /usr/bin/env -i PATH="$daemon_path" LC_ALL=C sysctl --version

    # The guest prepares the checkout index before starting the workload container.
    /usr/local/bin/python3.14 -I -S -B -c '
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

sys.path.insert(0, sys.argv[1])
from archive_input import index

with TemporaryDirectory() as scratch:
    tree = Path(scratch)
    (tree / "fixture.txt").write_bytes(b"fictional checkout\n")
    index(tree, [("fixture.txt", 0o644)])
' /opt/libration/road/runner/guest-workload
fi

# Persist build evidence and remove build-only resolver configuration from the image.
/usr/local/bin/python3.14 -I -c '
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
rm -f /etc/resolv.conf /etc/apt/sources.list
if test -d /etc/apt/sources.list.d; then
    find /etc/apt/sources.list.d -maxdepth 1 -type f -delete
fi
