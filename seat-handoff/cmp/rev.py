import re,sys
sys.path.insert(0,sys.argv[3]); from dlg import parse,split_desc,sents,norm
page=open(sys.argv[2]).read(); parts={p['id']:p for p in parse(sys.argv[1])}
secs=re.split(r'^## ',page,flags=re.M)[1:]
for sec in secs:
    sid=sec.split('.')[0]
    p=parts.get(sid)
    body=sec.split('### The recommendation')[0]
    opts=re.findall(r'^(?:- )?\*\*([A-D])\. (.+?)\*\*:? ?(.*)$',body,re.M)
    print(f"== {sid}: page options {[o[0] for o in opts]}; dialog options {[o['key'] for o in p['opts']] if p else None}")
    for k,lab,txt in opts:
        lab=lab.rstrip('.').replace(' (Recommended)','')
        d=[o for o in p['opts'] if o['key']==k]
        if not d: print('  NO DIALOG OPTION',k); continue
        dl=d[0]['label'].replace(' (Recommended)','')
        if dl!=lab: print(f'  LABEL {k}: page "{lab}" dialog "{dl}"')
        db=norm(split_desc(d[0]['desc'])[0])
        miss=[s for s in sents(txt) if norm(s) not in db]
        print(f'  {k}: {len(sents(txt))} page sentences, {len(miss)} missing in dialog')
        for s in miss: print('     DROPPED:',s[:250])
