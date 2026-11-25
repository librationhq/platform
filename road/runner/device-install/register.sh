#!/bin/sh
# Run explicitly in the physical, unrecorded runner-account terminal after group approval.
set -eu
umask 077
[ "$(/usr/bin/id -un)" = libration-ci ] && [ -t 0 ] && [ -t 1 ] || exit 1
case "$0" in /*) ;; *) exit 1 ;; esac
case "$#:${1:-}" in
  0:) set -- ;;
  1:retry-after-empty-remote) set -- --preserve-unregistered ;;
  *) exit 1 ;;
esac
base='/Library/Application Support/LibrationRunner'
home=/Users/libration-ci
registration_app=$home/.libration-runner/registration-2.338.2
/usr/bin/env -i /usr/bin/perl "$base/runner-service.pl" verify-installed
host=$base/libexec/host-v1
/usr/bin/env -i "$host/bin/python3.14" -I -B -c \
  'import pathlib, sys; p = pathlib.Path(sys.argv[1]); assert sys.version_info[:3] == (3, 14, 10) and pathlib.Path(sys.base_prefix) == p and pathlib.Path(pathlib.__file__).is_relative_to(p / "lib/python3.14")' \
  "$host"
/usr/bin/env -i /Library/Developer/CommandLineTools/usr/bin/python3 -I -B \
  "${0%/*}/apply.py" prepare-registration "$@"
exec /usr/bin/env -i HOME="$home" PATH=/usr/bin:/bin:/usr/sbin:/sbin LC_ALL=C \
  /bin/bash "$registration_app/config.sh" --url https://github.com/librationhq \
  --runnergroup platform-isolated --name platform-mac-01 --labels platform-guest \
  --no-default-labels --work _work --disableupdate
