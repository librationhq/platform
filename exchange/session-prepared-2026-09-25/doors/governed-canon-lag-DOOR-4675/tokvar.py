import sys, tokenize
T = tokenize
def run(p, drop):
    with open(p,'rb') as f:
        return [(t.type,t.string) for t in T.tokenize(f.readline) if t.type not in drop]
base, head = sys.argv[1], sys.argv[2]
variants = {
 "STRING only": {T.STRING},
 "STRING+NL": {T.STRING, T.NL},
 "STRING+NL+COMMENT": {T.STRING, T.NL, T.COMMENT},
 "STRING+NL+NEWLINE+COMMENT+INDENT+DEDENT": {T.STRING,T.NL,T.NEWLINE,T.COMMENT,T.INDENT,T.DEDENT},
 "STRING+NL+COMMENT+ENCODING+ENDMARKER": {T.STRING,T.NL,T.COMMENT,T.ENCODING,T.ENDMARKER},
 "STRING+NL+NEWLINE+COMMENT+INDENT+DEDENT+ENCODING+ENDMARKER": {T.STRING,T.NL,T.NEWLINE,T.COMMENT,T.INDENT,T.DEDENT,T.ENCODING,T.ENDMARKER},
}
for k,v in variants.items():
    a,b = run(base,v), run(head,v)
    print(f"{k}: equal={a==b} {len(a)} {len(b)}")
