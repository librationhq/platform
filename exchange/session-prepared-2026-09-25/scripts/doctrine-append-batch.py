# The batch landing's records step (run by cut-unit.sh through LEDGER_FIX with the worktree path): append maker 4622's dated §8.9 correction bullet to exchange/TESTING_DOCTRINE.md after its last line, by the maker's one-hunk patch; refuse if the file is not main's 151 lines at 47c82414 (re-prepare the patch) or the appended text is not bullet.md byte for byte.
import sys, pathlib, subprocess, hashlib
W=pathlib.Path(sys.argv[1]); S=pathlib.Path('/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
patch=S/'a2/doctrine-8.9-append.patch'; bullet=(S/'a2/bullet.md').read_text(encoding='utf-8')
assert hashlib.sha256(bullet.encode('utf-8')).hexdigest()[:16]=='336344f94bc937af', 'bullet.md is not the confirmed text'
if not bullet.endswith('\n'): bullet+='\n'
f=W/'exchange/TESTING_DOCTRINE.md'; before=f.read_text(encoding='utf-8')
assert before.endswith('\n') and before.count('\n')==151, f'the doctrine has {before.count(chr(10))} lines, not the 151 the patch was prepared against — re-prepare'
subprocess.run(['git','-C',str(W),'apply',str(patch)],check=True)
after=f.read_text(encoding='utf-8'); assert after==before+bullet, 'the appended text is not bullet.md'
ns=subprocess.run(['git','-C',str(W),'diff','--numstat','--','exchange/TESTING_DOCTRINE.md'],capture_output=True,text=True,check=True).stdout.strip()
assert ns=='1\t0\texchange/TESTING_DOCTRINE.md', ns
print("  doctrine: one dated correction bullet appended to exchange/TESTING_DOCTRINE.md §8.9 after its last line (maker 4622's text, sha256/16 336344f94bc937af, confirmed by door 4627 and tightened in its A6 words; numstat 1 added, 0 removed; no existing line moved)")
