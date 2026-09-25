import sys, datetime as dt, collections, re
def kind(p):
    if p.startswith('packages/spine/tests/') or re.search(r'(^|/)test_[^/]*\.py$', p) or re.search(r'\.test\.tsx?$', p): return 'tests'
    if p.startswith(('packages/','web/','verifier/','db/','infra/','Dockerfile','.github/')): return 'product-code'
    if p.startswith(('tools/','evals/','scripts/','crucible/')) and re.search(r'\.(py|sh|ts|js|json|toml|ya?ml|tf|sql)$', p): return 'instrument-code'
    return 'records'
wk=collections.defaultdict(lambda: collections.Counter()); cm=collections.defaultdict(lambda: collections.Counter())
cur=None; touched=set()
def flush():
    if cur: 
        for k in touched: cm[cur][k]+=1
for l in open(sys.argv[1]):
    l=l.rstrip('\n')
    if l.startswith('@@\t'):
        flush(); _,h,d=l.split('\t'); cur=("last14 (09-12..09-25)" if d[:10]>="2026-09-12" else "before 09-12"); touched=set(); continue
    if not l: continue
    a,b,p=l.split('\t',2)
    if '=>' in p: p=re.sub(r'\{[^}]*=> ([^}]*)\}', r'\1', p).replace('//','/')
    k=kind(p); touched.add(k)
    if a!='-': wk[cur][k+'+']+=int(a)
flush()
print('week | commits touching product-code / tests / instrument-code / records | lines added product-code / tests / instrument-code / records')
for w in sorted(wk):
    c=cm[w]; x=wk[w]
    print(f"{w} | {c['product-code']} / {c['tests']} / {c['instrument-code']} / {c['records']} | {x['product-code+']} / {x['tests+']} / {x['instrument-code+']} / {x['records+']}")
