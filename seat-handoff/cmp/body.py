import re,sys
sys.path.insert(0,sys.argv[3]); from dlg import parse,split_desc,sents,norm
page=open(sys.argv[2]).read(); parts={p['id']:p for p in parse(sys.argv[1])}
allq=norm(' '.join(p['q']+' '+' '.join(o['desc'] for o in p['opts']) for p in parts.values()))
for sec in re.split(r'^## ',page,flags=re.M)[1:]:
    sid=sec.split('.')[0]
    body=sec.split('### The recommendation')[0]
    body=body.split('*What your answer unblocks:*')[0]
    lines=[l for l in body.split('\n')[1:] if not re.match(r'^(- )?\*\*[A-D]\. ',l) and not l.startswith('>') and not l.startswith('*Correction')]
    txt=' '.join(l.lstrip('- ') for l in lines)
    miss=[s for s in sents(txt) if norm(s) and norm(s) not in allq and len(s)>3]
    print(f'== {sid}: {len(miss)} body sentences not in any dialog part')
    for s in miss: print('   -',s[:400])
