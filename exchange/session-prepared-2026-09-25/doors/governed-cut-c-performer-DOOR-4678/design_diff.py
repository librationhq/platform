import difflib, re, sys
S = sys.argv[1]
old = open(S+'/design_old.md').read().splitlines()
new = open(S+'/design_new.md').read().splitlines()
ch = [i for i,(a,b) in enumerate(zip(old,new)) if a!=b]
print("len old/new lines", len(old), len(new), "changed line idx (0-based):", ch)
i = ch[0]
a, b = old[i], new[i]
print("row starts:", a[:40])
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
for op,i1,i2,j1,j2 in sm.get_opcodes():
    if op!='equal':
        print("----", op)
        print("OLD:", a[max(0,i1-60):i2+60])
        print("NEW:", b[max(0,j1-60):j2+60])
tok = lambda s: re.findall(r'`event:[a-z0-9_.]+`', s)
print("event tokens old/new equal (order):", tok(a)==tok(b), len(tok(a)), len(tok(b)), len(set(tok(b))))
