import re,sys
plan=open(sys.argv[1]).read().splitlines()
act=open(sys.argv[2]).read().splitlines()
blocks=[];cur=None
for l in plan:
    if l.startswith('```diff'): cur=[];continue
    if l.startswith('```') and cur is not None: blocks.append(cur);cur=None;continue
    if cur is not None: cur.append(l)
addA=[l[1:] for l in act if l.startswith('+') and not l.startswith('+++')]
remA=[l[1:] for l in act if l.startswith('-') and not l.startswith('---')]
for i,b in enumerate(blocks[:5]):
    add=[l[1:] for l in b if l.startswith('+')]
    rem=[l[1:] for l in b if l.startswith('-')]
    ok=all(a in addA for a in add) and all(r in remA for r in rem)
    # contiguity: find the block's added lines as a contiguous run in addA
    s=None
    for k in range(len(addA)):
        if addA[k:k+len(add)]==add: s=k
    print(i,len(add),len(rem),'all-present' if ok else 'MISSING', 'contiguous-at',s)
tot=sum(len([l for l in b if l.startswith('+')]) for b in blocks[:5])
print('plan M added total',tot,'actual M added',len(addA),'plan removed',sum(len([l for l in b if l.startswith('-')]) for b in blocks[:5]),'actual removed',len(remA))
