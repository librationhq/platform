# Source-only fixed child: availability and all startup suppliers remain UNRUN.
# stdin/stdout are wire bytes exclusively; program comes only from pinned -e.
BEGIN { @INC = ('/usr/lib/aarch64-linux-gnu/perl-base'); }
use strict;
use warnings;
use Socket qw(AF_INET SOCK_STREAM IPPROTO_TCP SHUT_WR sockaddr_in inet_aton);
use Fcntl qw(F_GETFL F_SETFL O_NONBLOCK);
my $corr = shift @ARGV;
defined($corr) && $corr =~ /^[a-f0-9]{32}$/ && !@ARGV or die "ACT_RELAY_ARGUMENT\n";
binmode(STDIN, ':raw') or die "ACT_RELAY_STDIN\n";
binmode(STDOUT, ':raw') or die "ACT_RELAY_STDOUT\n";
binmode(STDERR, ':raw') or die "ACT_RELAY_STDERR\n";
$SIG{PIPE} = 'IGNORE';
socket(my $db, AF_INET, SOCK_STREAM, IPPROTO_TCP) or die "ACT_RELAY_SOCKET\n";
connect($db, sockaddr_in(5432, inet_aton('127.0.0.1'))) or die "ACT_RELAY_CONNECT\n";
for my $fh (\*STDIN, \*STDOUT, $db) {
    my $flags = fcntl($fh, F_GETFL, 0);
    defined($flags) && defined(fcntl($fh, F_SETFL, $flags | O_NONBLOCK))
        or die "ACT_RELAY_NONBLOCK\n";
}
my $QUEUE = 65536; # Proposed fictional operation bound; registration required.
my ($to_db, $to_host) = ('', '');
my ($host_eof, $db_eof, $db_wr_closed, $out_closed) = (0,0,0,0);
my ($host_read, $db_written, $db_read, $host_written) = (0,0,0,0);
# Bounded fixed diagnostics; no data, keys, passwords, DSN or arbitrary text.
sub diagnostic {
    my ($text)=@_;
    my $off=0;
    while ($off<length($text)) {
        my $n=syswrite(STDERR,$text,length($text)-$off,$off);
        if (!defined($n) && $!{EINTR}) { next; }
        defined($n) && $n>0 or die "ACT_RELAY_DIAGNOSTIC\n";
        $off+=$n;
    }
}
diagnostic("ACTRELAY1 START $corr $$\n");
while (!$host_eof || !$db_eof || length($to_db) || length($to_host)) {
    if ($host_eof && !length($to_db) && !$db_wr_closed) {
        shutdown($db, SHUT_WR) or die "ACT_RELAY_HALF_CLOSE\n";
        $db_wr_closed = 1;
    }
    if ($db_eof && !length($to_host) && !$out_closed) {
        close(STDOUT) or die "ACT_RELAY_OUTPUT_CLOSE\n";
        $out_closed = 1;
    }
    my ($rin,$win) = ('','');
    vec($rin,fileno(STDIN),1)=1 if !$host_eof && length($to_db)<$QUEUE;
    vec($rin,fileno($db),1)=1 if !$db_eof && length($to_host)<$QUEUE;
    vec($win,fileno($db),1)=1 if length($to_db);
    vec($win,fileno(STDOUT),1)=1 if length($to_host) && !$out_closed;
    my $ready = select(my $rout=$rin,my $wout=$win,undef,undef);
    if (!defined($ready)) { next if $!{EINTR}; die "ACT_RELAY_SELECT\n"; }
    if (!$host_eof && vec($rout,fileno(STDIN),1)) {
        my $n=sysread(STDIN,my $part,$QUEUE-length($to_db));
        if (!defined($n)) { die "ACT_RELAY_READ_HOST\n" unless $!{EAGAIN} || $!{EINTR}; }
        elsif (!$n) { $host_eof=1; }
        else { $to_db.=$part; $host_read+=$n; }
    }
    if (!$db_eof && vec($rout,fileno($db),1)) {
        my $n=sysread($db,my $part,$QUEUE-length($to_host));
        if (!defined($n)) { die "ACT_RELAY_READ_DB\n" unless $!{EAGAIN} || $!{EINTR}; }
        elsif (!$n) { $db_eof=1; }
        else { $to_host.=$part; $db_read+=$n; }
    }
    if (length($to_db) && vec($wout,fileno($db),1)) {
        my $n=syswrite($db,$to_db);
        if (!defined($n)) { die "ACT_RELAY_WRITE_DB\n" unless $!{EAGAIN} || $!{EINTR}; }
        elsif (!$n) { die "ACT_RELAY_ZERO_WRITE_DB\n"; }
        else { substr($to_db,0,$n,''); $db_written+=$n; }
    }
    if (length($to_host) && !$out_closed && vec($wout,fileno(STDOUT),1)) {
        my $n=syswrite(STDOUT,$to_host);
        if (!defined($n)) { die "ACT_RELAY_WRITE_HOST\n" unless $!{EAGAIN} || $!{EINTR}; }
        elsif (!$n) { die "ACT_RELAY_ZERO_WRITE_HOST\n"; }
        else { substr($to_host,0,$n,''); $host_written+=$n; }
    }
}
if (!$db_wr_closed) { shutdown($db,SHUT_WR) or die "ACT_RELAY_HALF_CLOSE\n"; }
if (!$out_closed) { close(STDOUT) or die "ACT_RELAY_OUTPUT_CLOSE\n"; }
close($db) or die "ACT_RELAY_SOCKET_CLOSE\n";
my $ack="ACTRELAY1 END $corr $$ $host_read $db_written $db_read $host_written\n";
diagnostic($ack);
exit 0;
