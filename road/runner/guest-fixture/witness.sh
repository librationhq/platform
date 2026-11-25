#!/bin/sh
set -eu

IFS=' ' read -r version status < "$1"
[ "$version" = LIBRATION-FIXTURE-1 ] || exit 70
case "$status" in
    completed|queued|omit) ;;
    *) exit 70 ;;
esac

marker="$2/fixture.txt"
[ ! -e "$marker" ] || exit 70
text='fictional visit recorded'
printf '%s\n' "$text" > "$marker"
IFS= read -r written < "$marker"
[ "$written" = "$text" ] || exit 70

[ "$status" != omit ] || exit 0
if [ "$status" = completed ]; then
    verdict='\000'
else
    verdict='\001'
fi
line="fixture status=$status, expected completed, guest filesystem started clean"
# This fixed message stays below 256 bytes. The four-byte length includes its newline.
length=$(printf '%03o' "$((${#line} + 1))")
printf 'LIBRATION-VM-1\n%b\000\000\000%b%s\n' "$verdict" "\0$length" "$line"
