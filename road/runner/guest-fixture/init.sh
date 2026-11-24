#!/bin/busybox sh
set -eu

bb=/bin/busybox
shutdown() {
    "$bb" sync
    "$bb" poweroff -f || :
    while :; do "$bb" sleep 1; done
}
"$bb" mount -t devtmpfs devtmpfs /dev
"$bb" mount -t sysfs sysfs /sys
for module in /modules/*.ko; do
    if [ -f "$module" ]; then "$bb" insmod "$module"; fi
done

attempts=0
while [ ! -b /dev/vda ] || [ ! -b /dev/vdb ] || [ ! -b /dev/vdc ]; do
    [ "$attempts" -lt 20 ] || exit 70
    attempts=$((attempts + 1))
    "$bb" sleep 1
done
IFS= read -r read_only < /sys/block/vdb/ro
[ "$read_only" = 1 ] || exit 70
"$bb" mount -t vfat -o nodev,nosuid,noexec,codepage=437,iocharset=iso8859-1 /dev/vda /mnt
"$bb" sh /witness.sh /dev/vdb /mnt > /receipt
"$bb" sync
"$bb" umount /mnt
if [ -s /receipt ]; then
    "$bb" dd if=/receipt of=/dev/vdc bs=512 conv=notrunc
fi
shutdown
