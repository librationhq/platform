#!/usr/bin/perl
use strict;
use warnings;
use Cwd qw(abs_path);
use Digest::SHA ();
use Fcntl qw(:DEFAULT :flock :mode F_SETFD);
use File::Find qw(find);
use JSON::PP qw(decode_json);

my $install = '/Library/Application Support/LibrationRunner';
my $account = 'libration-ci';
my $home = "/Users/$account";
my $archive_sha = '25a065af409ffa317ab4d5a3b614dd15fc9c40f2172bc1b35a1b1258e919a388';
my @private_dirs = qw(_diag _work _tmp);
my @registration = qw(.runner .credentials .credentials_rsaparams);

sub refuse {
    print STDERR "runner-service: $_[0]\n";
    exit 78;
}

sub metadata {
    my ($path, $owner, $kind, $private_mode, $failure) = @_;
    my @data = lstat($path);
    my %types = (directory => S_IFDIR, file => S_IFREG, symlink => S_IFLNK);
    @data && $data[4] == $owner && S_IFMT($data[2]) == $types{$kind} or refuse($failure);
    if (defined($private_mode)) {
        ($data[2] & 07777) == $private_mode or refuse($failure);
    } elsif ($kind ne 'symlink') {
        ($data[2] & 07022) == 0 or refuse($failure);
    }
    $kind ne 'file' || $data[3] == 1 or refuse($failure);
}

sub no_extra_acl {
    my ($allow_deny_delete, @paths) = @_;
    while (@paths) {
        my @batch = splice(@paths, 0, 64);
        open(my $listing, '-|', '/bin/ls', '-lde', @batch) or refuse('cannot check installed ACLs');
        while (my $line = <$listing>) {
            next unless $line =~ /^\s*\d+:/;
            next if $allow_deny_delete && $line =~ /^\s*\d+: group:everyone deny delete\s*$/;
            refuse('unexpected installed ACL');
        }
        close($listing) or refuse('cannot check installed ACLs');
    }
}

sub file_sha {
    my ($path) = @_;
    open(my $file, '<:raw', $path) or refuse('cannot read trusted file');
    return Digest::SHA->new(256)->addfile($file)->hexdigest;
}

sub read_json {
    my ($path) = @_;
    (-s $path) && (-s $path) <= 2 * 1024 * 1024 or refuse('invalid installed JSON size');
    open(my $file, '<:raw', $path) or refuse('cannot read installed JSON');
    local $/;
    my $data = eval { decode_json(<$file>) };
    ref($data) eq 'HASH' or refuse('invalid installed JSON');
    return $data;
}

sub installed_ancestors {
    my ($root) = @_;
    my @paths = ('');
    push @paths, "$paths[-1]/$_" for grep { length } split('/', $root);
    $paths[0] = '/';
    metadata($_, 0, 'directory', undef, 'unsafe install ancestor') for @paths;
    no_extra_acl(1, @paths);
}

sub check_account {
    my @administrator = getgrnam('admin');
    $> >= 501 && $< == $> && (getpwuid($>) // '') eq $account && @administrator
        or refuse('requires the dedicated standard account');
    open(my $group_list, '-|', '/usr/bin/id', '-G', $account) or refuse('cannot check account groups');
    my $declared_groups = <$group_list>;
    close($group_list) or refuse('cannot check account groups');
    defined $declared_groups or refuse('cannot check account groups');
    my %forbidden = map { $_ => 1 } (0, $administrator[2]);
    !grep { $forbidden{$_} } split(' ', "$declared_groups $( $)")
        or refuse('requires the dedicated standard account');
    metadata('/Users', 0, 'directory', undef, 'unsafe account parent');
    metadata($home, $>, 'directory', undef, 'unsafe account home');
    no_extra_acl(1, '/', '/Users', $home);
}

sub inventory {
    my ($app, $owner) = @_;
    my %persistent = map { $_ => 1 } (@private_dirs, @registration);
    my (%files, @acl_paths);
    find({no_chdir => 1, wanted => sub {
        my $path = $File::Find::name;
        return if $path eq $app;
        my $name = substr($path, length($app) + 1);
        if ($persistent{$name}) {
            $File::Find::prune = 1;
            return;
        }
        my $kind = -l $path ? 'symlink' : -d $path ? 'directory' : 'file';
        metadata($path, $owner, $kind, undef, "unsafe installed $kind");
        push @acl_paths, $path;
        my $entry = [$kind];
        if ($kind eq 'file') {
            push @$entry, file_sha($path);
        } elsif ($kind eq 'symlink') {
            my $target = readlink($path);
            my $resolved = abs_path($path);
            defined($target) && $target !~ m{^/} && defined($resolved) &&
                ($resolved eq $app || index($resolved, "$app/") == 0) or refuse('unsafe installed symlink');
            push @$entry, $target;
        }
        $files{$name} = $entry;
    }}, $app);
    no_extra_acl(0, @acl_paths);
    return \%files;
}

sub check_layout {
    my ($root, $owner, $configured) = @_;
    my $app = "$root/app";
    my @trusted = map { "$root/$_" } qw(expected.json runner-service.pl libration-job-vm);
    metadata($_, $owner, 'directory', undef, 'unsafe installed directory') for ($root, $app);
    metadata($_, $owner, 'file', undef, 'unsafe trusted file') for @trusted;
    no_extra_acl(0, $root, $app, @trusted);
    my $expected = read_json($trusted[0]);
    ($expected->{archive_sha256} // '') eq $archive_sha && ref($expected->{app}) eq 'HASH'
        or refuse('invalid trusted inventory');
    file_sha($trusted[1]) eq ($expected->{guard_sha256} // '') or refuse('installed guard digest differs');
    file_sha($trusted[2]) eq ($expected->{launcher_sha256} // '') or refuse('installed launcher digest differs');
    -x $trusted[2] or refuse('installed launcher is not executable');

    my @writable_dirs = map { "$app/$_" } @private_dirs;
    metadata($_, $>, 'directory', 0700, 'unsafe writable state') for @writable_dirs;
    metadata("$root/listener.lock", $>, 'file', 0600, 'unsafe writable state');
    no_extra_acl(0, @writable_dirs, "$root/listener.lock");
    my $canonical = JSON::PP->new->canonical;
    $canonical->encode(inventory($app, $owner)) eq $canonical->encode($expected->{app})
        or refuse('installed vendor inventory differs');
    for my $file (qw(config.sh bin/Runner.Listener bin/Runner.Worker externals/node24/bin/node)) {
        -x "$app/$file" or refuse('installed vendor executable is missing or lacks execute permission');
    }
    if ($configured) {
        my @records = map { "$app/$_" } @registration;
        metadata($_, $>, 'file', 0600, 'unsafe registration state') for @records;
        no_extra_acl(0, @records);
        my $settings = read_json("$app/.runner");
        ($settings->{GitHubUrl} // '') eq 'https://github.com/librationhq' &&
            ($settings->{PoolName} // '') eq 'platform-isolated' && ($settings->{AgentName} // '') eq 'platform-mac-01' &&
            ($settings->{WorkFolder} // '') eq '_work' && JSON::PP::is_bool($settings->{DisableUpdate}) &&
            $settings->{DisableUpdate} && !$settings->{Ephemeral} && !$settings->{MonitorSocketAddress}
            or refuse('registered settings differ from the approved slot');
    }
    return $app;
}

umask 077;
%ENV = (PATH => '/usr/bin:/bin:/usr/sbin:/sbin', LC_ALL => 'C');
my $command = shift(@ARGV) // '';
if ($command eq 'verify-fixture' && @ARGV == 1 && $ARGV[0] =~ m{^/}) {
    my $target = $ARGV[0];
    (abs_path($target) // '') eq $target or refuse('expected the absolute fixture layout without symlinks');
    check_layout($target, $>, 0);
    print "runner-service: fixture layout verified\n";
    exit 0;
}
@ARGV == 0 && ($command eq 'verify-installed' || $command eq 'verify-registered' || $command eq 'listen')
    or refuse('expected a fixed service command');
check_account();
installed_ancestors($install);
my $app = check_layout($install, 0, $command ne 'verify-installed');
if ($command ne 'listen') {
    print "runner-service: installed layout verified\n";
    exit 0;
}
sysopen(my $lock, "$install/listener.lock", O_RDWR | O_NOFOLLOW) or refuse('could not open listener lock');
flock($lock, LOCK_EX | LOCK_NB) or refuse('a listener already holds this slot');
fcntl($lock, F_SETFD, 0) or refuse('could not retain listener lock');
$ENV{HOME} = $home;
$ENV{TMPDIR} = "$app/_tmp";
$ENV{ACTIONS_RUNNER_SVC} = '1';
chdir($app) or refuse('cannot enter installed application directory');
exec { "$app/externals/node24/bin/node" } "$app/externals/node24/bin/node", "$app/bin/RunnerService.js"
    or refuse('could not start the sealed service host');
