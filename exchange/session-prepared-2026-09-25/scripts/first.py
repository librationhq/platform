import sys, re
wall=re.compile(r'^(sheets|exchange/founder-lane|exchange/sealed-lane)(/|$)|DOSSIER|crucible/ANSWERS|(^|/)\.env')
cur=None; first={}
for l in open(sys.argv[1]):
    l=l.rstrip('\n')
    if not l: continue
    if l.startswith('@@\t'):
        _,h,d,s=l.split('\t',3); cur=(d,h); continue
    if wall.search(l): continue
    parts=l.split('/')
    depth=int(sys.argv[2])
    key='/'.join(parts[:depth]) if len(parts)>depth else l
    if key not in first: first[key]=cur
for k,(d,h) in sorted(first.items(), key=lambda x:(x[1][0],x[0])):
    print(d,h,k)
