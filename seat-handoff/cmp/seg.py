"""seg.py <dialog-post.md> <text.md>

Compare a founder dialog part, as posted on #1277 for comparison, against the bytes of the text it was cut from.
- <dialog-post.md>: the comment body, saved whole (gh api .../issues/comments/<id> --jq .body > file).
- <text.md>: the sent text, rebuilt from its post and matched to the sha256 the post names.

For the question paragraph and each option, it prints every segment: SENT (found in the text, with its line
numbers) or MAKER (words found nowhere in the text). Copied text must be whole sentences of the text. Only the
question paragraph and a shortened label may be the maker's words. It writes parts.json to the current folder,
for cov.py.

Options are read in either form: "- **KEY: label**" or "- **label**", each followed by an indented description.
The choices tail of each description begins at the last " Buildout: first|second|..." when there is one.
"""
import json, re, sys

post, text = open(sys.argv[1]).read(), open(sys.argv[2]).read()

def norm(s): return re.sub(r'\s+', ' ', s).strip()
def deb(s): return s.replace('**', '')

LINES = text.split('\n')
LN = [norm(deb(re.sub(r'^\s*(?:[-*]|\d+\.|>|#+)\s+', '', l))) for l in LINES]
REF = ' '.join(LN)
TAIL = re.compile(r' Buildout: (first|no choice|second|third|fourth|rejects)')

parts = []
for m in re.finditer(r'^### (.+?)\n\n\*\*Question shown:\*\* (.*?)\n\n(.*?)(?=^### |^\*\*Not put in the dialog|\Z)', post, re.S | re.M):
    head, q, rest = m.groups()
    opts = []
    for om in re.finditer(r'^- \*\*(.+?)\*\*\n  (.*?)(?=\n\n- \*\*|\n\n---|\Z)', rest, re.S | re.M):
        d = om.group(2); ms = list(TAIL.finditer(d)); i = ms[-1].start() if ms else len(d)
        opts.append(dict(label=om.group(1), desc=d, body=d[:i].strip(), tail=d[i:].strip()))
    parts.append(dict(head=head, q=q, opts=opts))

def lines_of(s): return [i + 1 for i, l in enumerate(LN) if s in l]

def segment(t, minlen=25):
    t = norm(deb(t)); out = []; i = 0
    while i < len(t):
        lo, hi = 0, len(t) - i
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if t[i:i + mid] in REF: lo = mid
            else: hi = mid - 1
        if lo < minlen:
            if out and out[-1][0] == 'MAKER': out[-1] = ('MAKER', out[-1][1] + t[i])
            else: out.append(('MAKER', t[i]))
            i += 1; continue
        out.append(('SENT', t[i:i + lo])); i += lo
    return out

def show(name, t):
    segs = segment(t)
    print(f'{name}: {len(t.split())} words, {sum(1 for s in segs if s[0] == "MAKER")} maker segments')
    for kind, s in segs:
        where = lines_of(s)[:4] if kind == 'SENT' else ''
        print(f'  [{kind}] {where} {s[:110]!r}' + (f' ... {s[-50:]!r}' if len(s) > 160 else ''))

for p in parts:
    print(f'== {p["head"]}')
    show('QUESTION', p['q'])
    for o in p['opts']:
        show(f'OPTION {o["label"]}', o['body'])
        print(f'  choices tail: {len(o["tail"].split())} words')
json.dump(parts, open('parts.json', 'w'), indent=1)
