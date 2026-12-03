import re,sys,json
def norm(s): return re.sub(r'\s+',' ',s).strip()
def parse(path):
    t=open(path).read()
    parts=[]
    for m in re.finditer(r'^### (.+?) \(dialog (\d+); header shown: "([^"]*)"\)\n(.*?)(?=^### |^\*\*Not put in the dialog|\Z)',t,re.S|re.M):
        pid,dn,hdr,body=m.groups()
        q=re.search(r'\*\*Question shown:\*\* (.*?)\n\n',body,re.S).group(1)
        opts=[]
        for om in re.finditer(r'^- \*\*([A-Z0-9]+): (.+?)\*\*\n  (.*?)(?=\n\n- \*\*|\n\n---|\Z)',body,re.S|re.M):
            k,lab,desc=om.groups()
            opts.append(dict(key=k,label=lab,desc=desc))
        parts.append(dict(id=pid,dialog=dn,header=hdr,q=q,opts=opts))
    return parts
TAIL=re.compile(r' Buildout: (first|no choice|second|rejects)')
def split_desc(d):
    m=list(TAIL.finditer(d))
    i=m[-1].start() if m else len(d)
    return d[:i].strip(), d[i:].strip()
def sents(s):
    # split after . ? ! or closing quote/paren followed by space + capital/quote/asterisk
    out=re.split(r'(?<=[.?!])(?:[”"\)])?\s+(?=[A-Z“"*(])',s)
    return [x.strip() for x in out if x.strip()]
if __name__=='__main__':
    parts=parse(sys.argv[1]); ref=norm(open(sys.argv[2]).read())
    for p in parts:
        print(f"== {p['id']} [{p['header']}] opts={[o['key'] for o in p['opts']]}")
        for o in p['opts']:
            body,tail=split_desc(o['desc'])
            miss=[s for s in sents(body) if norm(s) not in ref]
            print(f"  {o['key']} ({o['label']}): {len(sents(body))} sentences, {len(miss)} not in ref | tail: {tail}")
            for s in miss: print('     MISSING:',s[:300])
