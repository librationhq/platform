#!/bin/sh
# Stage the official macOS ARM64 runner as the dedicated standard account.
set -eu

runner_version=2.338.2
runner_archive=actions-runner-osx-arm64-2.338.2.tar.gz
runner_digest=25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388
runner_url=https://github.com/actions/runner/releases/download/v2.338.2/$runner_archive
runner_account=libration-ci
runner_home=/Users/libration-ci

refuse() {
    printf 'runner staging: %s\n' "$*" >&2
    exit 1
}

configure_environment() {
    PATH=/usr/bin:/bin
    LC_ALL=C
    export PATH LC_ALL
    umask 077
}

# Owners can change a mode. Require both correct ownership and no extra writer.
trusted_path() {
    path_info=$(/usr/bin/stat -f '%u %Lp' "$1" 2>/dev/null) || return 1
    path_mode=${path_info#* }
    [ "${path_info%% *}" = "$2" ] && [ "$((0$path_mode & 0022))" -eq 0 ] && [ ! -L "$1" ]
}

no_extra_acl() {
    path_acl=$(/bin/ls -lde "$1" 2>/dev/null) || return 1
    printf '%s\n' "$path_acl" | /usr/bin/awk '
        NR > 1 && $0 !~ /^[[:space:]]*[0-9]+: group:everyone deny delete$/ { extra = 1 }
        END { exit extra }
    '
}

private_directory() {
    [ -d "$1" ] && trusted_path "$1" "$runner_uid" &&
        [ "$path_mode" = 700 ] && no_extra_acl "$1"
}

system_tools() {
    for directory in / /bin /usr /usr/bin /Users; do
        [ -d "$directory" ] && trusted_path "$directory" 0 && no_extra_acl "$directory" ||
            refuse "unsafe system or home parent directory"
    done
    for executable in /bin/sh /bin/cat /bin/ls /bin/mkdir /bin/mv /bin/rm /bin/rmdir \
        /usr/bin/awk /usr/bin/bsdtar /usr/bin/cmp /usr/bin/curl /usr/bin/env /usr/bin/find \
        /usr/bin/id /usr/bin/mktemp /usr/bin/perl /usr/bin/stat /usr/bin/uname; do
        [ -f "$executable" ] && [ -x "$executable" ] &&
            trusted_path "$executable" 0 && no_extra_acl "$executable" ||
            refuse "unsafe system executable"
    done
}

verify_account() {
    runner_uid=$(/usr/bin/id -u)
    [ "$runner_uid" -ge 501 ] && [ "$(/usr/bin/id -un)" = "$runner_account" ] ||
        refuse "requires the dedicated macOS standard account"
    account_groups=$(/usr/bin/id -G "$runner_account") ||
        refuse "could not verify the account's group membership"
    effective_groups=$(/usr/bin/id -G) ||
        refuse "could not verify the process's group membership"
    case " $account_groups $effective_groups " in
        *" 80 "*|*" 0 "*) refuse "requires the dedicated macOS standard account" ;;
    esac
    account_record=$(/usr/bin/id -P "$runner_account") ||
        refuse "could not verify the account's home"
    account_home=$(printf '%s\n' "$account_record" | /usr/bin/awk -F: '{print $9}')
    [ "$account_home" = "$runner_home" ] && [ -d "$runner_home" ] &&
        trusted_path "$runner_home" "$runner_uid" && no_extra_acl "$runner_home" ||
        refuse "unsafe runner account home"
}

digest_file() {
    /usr/bin/env -i LC_ALL=C /usr/bin/perl -MDigest::SHA -e '
        open my $input, "<:raw", $ARGV[0] or die "cannot read archive\n";
        print Digest::SHA->new(256)->addfile($input)->hexdigest;
    ' -- "$1"
}

# Inventory also records symbolic link text, so repeat staging detects link
# replacement without diff traversing links from an existing installation.
inventory() {
    /usr/bin/env -i LC_ALL=C /usr/bin/perl -MCwd=abs_path -MDigest::SHA -MFile::Find -e '
        use strict;
        use warnings FATAL => "all";

        my ($root, $uid) = @ARGV;
        $root = abs_path($root) // die "unreachable payload\n";
        my %inventory;
        find({no_chdir => 1, wanted => sub {
            my $path = $File::Find::name;
            my @entry = lstat $path;
            @entry && $entry[4] == $uid or die "unexpected payload owner\n";
            my $data;
            if (-l _) {
                my $target = readlink $path;
                defined($target) && $target !~ m{^/} or die "unsafe payload link\n";
                my $resolved = abs_path($path);
                defined($resolved) && ($resolved eq $root || index($resolved, "$root/") == 0)
                    or die "unsafe payload link\n";
                $data = "link:" . unpack("H*", $target);
            } else {
                ($entry[2] & 07022) == 0 or die "unsafe payload mode\n";
                if (-d _) {
                    $data = "directory";
                } elsif (-f _) {
                    open my $input, "<:raw", $path or die "unreadable payload\n";
                    $data = Digest::SHA->new(256)->addfile($input)->hexdigest;
                } else {
                    die "unexpected payload file type\n";
                }
            }
            $inventory{substr($path, length($root))} = [($entry[2] & 07777), $data];
        }}, $root);
        for my $name (sort keys %inventory) {
            print unpack("H*", $name), " ", join(" ", @{$inventory{$name}}), "\n";
        }
    ' -- "$1" "$runner_uid"
}

package_inventory() {
    private_directory "$1" && [ -d "$1/bin" ] && [ ! -L "$1/bin" ] || return 1
    for executable in config.sh run.sh bin/Runner.Listener bin/Runner.Worker; do
        [ -f "$1/$executable" ] && [ -x "$1/$executable" ] && [ ! -L "$1/$executable" ] ||
            return 1
    done
    tree_acl=$(/usr/bin/find -P "$1" -exec /bin/ls -lde {} + 2>/dev/null) || return 1
    printf '%s\n' "$tree_acl" | /usr/bin/awk '
        /^[[:space:]]*[0-9]+:/ { extra = 1 }
        END { exit extra }
    ' || return 1
    inventory "$1"
}

cleanup() {
    if [ -n "$scratch" ]; then
        /bin/rm -rf "$scratch"
    fi
    /bin/rmdir "$stage_lock"
}

stage() {
    stage_root=$1/.libration-runner
    input_archive=${2:-}
    installed=$stage_root/$runner_version
    stage_lock=$stage_root/.stage-lock

    if [ ! -e "$stage_root" ] && [ ! -L "$stage_root" ]; then
        /bin/mkdir "$stage_root" 2>/dev/null || refuse "cannot create staging directory"
    fi
    private_directory "$stage_root" || refuse "unsafe staging directory"
    /bin/mkdir "$stage_lock" 2>/dev/null || refuse "stage lock is held"
    scratch=
    trap cleanup EXIT
    trap 'exit 1' HUP INT TERM
    scratch=$(/usr/bin/mktemp -d "$stage_root/.stage.XXXXXXXX") ||
        refuse "cannot create private staging directory"

    if [ -e "$installed" ] || [ -L "$installed" ]; then
        private_directory "$installed" || refuse "unsafe existing installation"
        if [ -z "$input_archive" ]; then
            input_archive=$installed/release.tar.gz
        fi
    fi

    /bin/mkdir "$scratch/package" "$scratch/package/app"
    archive=$scratch/package/release.tar.gz
    if [ -n "$input_archive" ]; then
        [ -f "$input_archive" ] && [ ! -L "$input_archive" ] ||
            refuse "archive must be a regular file"
        /bin/cat < "$input_archive" > "$archive" || refuse "could not copy archive"
    else
        /usr/bin/env -i PATH=/usr/bin:/bin LC_ALL=C /usr/bin/curl -q --fail --silent --show-error \
            --location --proto '=https' --proto-redir '=https' --connect-timeout 20 --max-time 600 \
            --output "$archive" "$runner_url" || refuse "official archive download failed"
    fi

    actual_digest=$(digest_file "$archive") || refuse "could not hash archive"
    [ "$actual_digest" = "$runner_digest" ] || refuse "archive SHA-256 does not match"
    /usr/bin/env -i LC_ALL=C /usr/bin/bsdtar -xf "$archive" -C "$scratch/package/app" \
        --no-same-owner --no-same-permissions --no-acls --no-xattrs --no-fflags --no-mac-metadata ||
        refuse "could not extract verified archive"
    package_inventory "$scratch/package/app" > "$scratch/expected" ||
        refuse "unsafe archive or payload"

    if [ -d "$installed" ]; then
        existing_archive=$installed/release.tar.gz
        [ -f "$existing_archive" ] && trusted_path "$existing_archive" "$runner_uid" &&
            no_extra_acl "$existing_archive" &&
            [ "$(digest_file "$existing_archive")" = "$runner_digest" ] ||
            refuse "existing archive differs; installation left in place"
        package_inventory "$installed/app" > "$scratch/current" ||
            refuse "unsafe existing payload; installation left in place"
        /usr/bin/cmp -s "$scratch/expected" "$scratch/current" ||
            refuse "existing payload differs; installation left in place"
        stage_status=already-staged
    else
        /bin/mv "$scratch/package" "$installed" || refuse "could not publish verified package"
        stage_status=staged
    fi
    printf 'runner-stage status=%s version=%s platform=darwin-arm64 sha256=%s\n' \
        "$stage_status" "$runner_version" "$runner_digest"
}

main() {
    configure_environment
    [ "$#" -le 1 ] || refuse "usage: stage-macos.sh [official-archive]"
    [ "$(/usr/bin/uname -s -m)" = 'Darwin arm64' ] ||
        refuse "requires macOS on Apple silicon"
    system_tools
    verify_account
    stage "$runner_home" "${1:-}"
}

main "$@"
