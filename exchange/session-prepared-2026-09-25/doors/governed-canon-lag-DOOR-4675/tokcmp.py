import sys, tokenize, io
def toks(p):
    with open(p, 'rb') as f:
        return [(t.type, t.string) for t in tokenize.tokenize(f.readline)
                if t.type not in (tokenize.STRING, tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.INDENT, tokenize.DEDENT, tokenize.ENCODING, tokenize.ENDMARKER)]
def strs(p):
    with open(p, 'rb') as f:
        return [t.string for t in tokenize.tokenize(f.readline) if t.type == tokenize.STRING]
a, b = toks(sys.argv[1]), toks(sys.argv[2])
print("non-string tokens equal:", a == b, len(a), len(b))
sa, sb = strs(sys.argv[1]), strs(sys.argv[2])
print("string tokens:", len(sa), len(sb))
# where do string lists differ?
import difflib
d = [l for l in difflib.unified_diff(sa, sb, lineterm='', n=0) if l[:1] in '+-' and not l.startswith(('+++','---'))]
print("changed string tokens:", len(d))
for l in d: print(l)
