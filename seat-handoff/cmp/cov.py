"""cov.py <text.md> [parts.json]

Coverage of a sent text by its dialog parts (run seg.py first). For every non-empty line of the text, it prints
whether the line is in the dialog whole, sentence by sentence, or which sentences are missing. Every missing
block must then be either copied or named in the post's "Not put in the dialog" list, with its lines and an
agreed reason (briefs/dialog-check-form.md). No block that holds a cost, a loss, a trade, a later page or a
caveat may be named instead of copied, unless the same words are copied elsewhere in that option.
"""
import json, re, sys

text = open(sys.argv[1]).read().split('\n')
parts = json.load(open(sys.argv[2] if len(sys.argv) > 2 else 'parts.json'))

def norm(s): return re.sub(r'\s+', ' ', s).strip()
def deb(s): return s.replace('**', '')
def sents(s): return [x.strip() for x in re.split(r'(?<=[.?!])(?:[”"\)])?\s+(?=[A-Z“"*(`])', s) if x.strip()]

ALL = ' '.join(norm(deb(p['q'])) + ' ' + ' '.join(norm(deb(o['desc'])) for o in p['opts']) for p in parts)
sec = ''
for i, raw in enumerate(text, 1):
    if raw.startswith('#'): sec = raw
    if not raw.strip(): continue
    line = norm(deb(re.sub(r'^\s*(?:[-*]|\d+\.|>|#+)\s+', '', raw)))
    if line in ALL:
        print(f'L{i}: whole'); continue
    ss = sents(line); miss = [s for s in ss if s not in ALL]
    if not miss:
        print(f'L{i}: all {len(ss)} sentences'); continue
    print(f'L{i} [{sec[:40]}]: {len(ss) - len(miss)}/{len(ss)} in dialog; missing:')
    for s in miss: print('    -', s[:300])
