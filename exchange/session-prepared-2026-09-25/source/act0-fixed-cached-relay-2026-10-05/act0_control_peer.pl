# PR306 source-only independent peer. No PostgreSQL protocol emulation.
BEGIN { @INC = ('/usr/lib/aarch64-linux-gnu/perl-base'); }
use strict;
use warnings;
use Socket qw(AF_INET SOCK_STREAM IPPROTO_TCP SOL_SOCKET SO_REUSEADDR SO_LINGER SHUT_WR sockaddr_in inet_aton);
use Fcntl qw(F_GETFL F_SETFL O_NONBLOCK);
my ($mode,$send_n,$corr,$delay)=@ARGV;
@ARGV==4 && $mode =~ /^(client-first|server-first|simultaneous|delayed-reverse|empty|reset|refused-connect|diagnostic-overflow)$/ &&
 $send_n =~ /^[0-9]+$/ && $send_n<=262144 && $corr =~ /^[a-f0-9]{32}$/ && $delay =~ /^[0-9]+$/ && $delay<=1000
 or die "ACTPEER_ARGUMENT\n";
binmode(STDOUT,':raw') or die "ACTPEER_OUTPUT\n";
binmode(STDERR,':raw') or die "ACTPEER_DIAGNOSTIC\n";
my $old_selected=select(STDERR);$|=1;select($old_selected);
$SIG{PIPE}='IGNORE';
if ($mode eq 'diagnostic-overflow') {
 # Actual diagnostic bound overflow, never a forged exception or a positive byte result.
 print STDERR ('X' x 4097);
 exit 0;
}
if ($mode eq 'refused-connect') {
 print STDERR "ACTPEER NO_LISTENER $corr $$\n";
 # A registered finite observation delay; no bound/termination fact inferred.
 select(undef,undef,undef,30);
 exit 0;
}
socket(my $listener,AF_INET,SOCK_STREAM,IPPROTO_TCP) or die "ACTPEER_SOCKET\n";
setsockopt($listener,SOL_SOCKET,SO_REUSEADDR,pack('i',1)) or die "ACTPEER_OPTION\n";
bind($listener,sockaddr_in(5432,inet_aton('127.0.0.1'))) or die "ACTPEER_BIND\n";
listen($listener,1) or die "ACTPEER_LISTEN\n";
print STDERR "ACTPEER READY $corr $$\n";
accept(my $client,$listener) or die "ACTPEER_ACCEPT\n";
close($listener) or die "ACTPEER_LISTENER_CLOSE\n";
if ($mode eq 'reset') {
 setsockopt($client,SOL_SOCKET,SO_LINGER,pack('ii',1,0)) or die "ACTPEER_RESET_OPTION\n";
 close($client) or die "ACTPEER_RESET_CLOSE\n";
 print STDERR "ACTPEER RESET $corr $$\n";
 exit 0;
}
my $flags=fcntl($client,F_GETFL,0);
defined($flags) && defined(fcntl($client,F_SETFL,$flags|O_NONBLOCK)) or die "ACTPEER_NONBLOCK\n";
my ($sent,$received,$read_eof,$write_eof)=(0,0,0,0);
sub event { print STDERR "ACTPEER EVENT $corr $$ $_[0]\n"; }
my $to_client='';
while (!$read_eof || !$write_eof) {
 if (!length($to_client) && $sent<$send_n) {
  my $count=$send_n-$sent; $count=997 if $count>997;
  $to_client=join('',map {chr(($_*73+19)%256)} ($sent..$sent+$count-1));
 }
 my $can_send=($mode eq 'server-first'||$mode eq 'simultaneous'||$read_eof);
 if ($can_send && $sent==$send_n && !length($to_client) && !$write_eof) {
  shutdown($client,SHUT_WR) or die "ACTPEER_HALF_CLOSE\n"; $write_eof=1; event('WRITE_EOF');
 }
 my ($rin,$win)=('','');
 vec($rin,fileno($client),1)=1 if !$read_eof && !($mode eq 'server-first' && !$write_eof);
 vec($win,fileno($client),1)=1 if $can_send && length($to_client);
 my $ready=select(my $rout=$rin,my $wout=$win,undef,undef);
 if (!defined($ready)) {next if $!{EINTR};die "ACTPEER_SELECT\n";}
 if (!$read_eof && vec($rout,fileno($client),1)) {
  # Small native reads/delay offer pressure; host observations must prove occurrence.
  my $n=sysread($client,my $raw,997);
  if (!defined($n)) {die "ACTPEER_READ\n" unless $!{EINTR}||$!{EAGAIN};}
  elsif (!$n) {
   $read_eof=1; event('READ_EOF');
   if ($mode eq 'delayed-reverse') { event('DELAY_ENTER'); select(undef,undef,undef,$delay/1000); event('DELAY_EXIT'); }
  } else {
   event('FIRST_READ') if !$received; $received+=$n;
   $received<=262144 or die "ACTPEER_RECEIVE_BOUND\n";
   my $offset=0;
   while ($offset<$n) {
    my $w=syswrite(STDOUT,$raw,$n-$offset,$offset);
    if (!defined($w)&&$!{EINTR}) {next;}
    defined($w)&&$w>0 or die "ACTPEER_CAPTURE_WRITE\n";
    $offset+=$w;
   }
   select(undef,undef,undef,$delay/1000) if $delay && $mode ne 'delayed-reverse';
  }
 }
 if ($can_send && length($to_client) && vec($wout,fileno($client),1)) {
  my $n=syswrite($client,$to_client);
  if (!defined($n)) {die "ACTPEER_WRITE\n" unless $!{EINTR}||$!{EAGAIN};}
  elsif (!$n) {die "ACTPEER_ZERO_WRITE\n";}
  else {event('FIRST_WRITE') if !$sent;substr($to_client,0,$n,'');$sent+=$n;}
 }
}
close($client) or die "ACTPEER_CLOSE\n";
print STDERR "ACTPEER END $corr $$ $received $sent\n";
exit 0;
