# prints the handoff's §6 from the 2026-09-26 register: one line per row with harness figures; totals computed
import re, pathlib, sys
r=pathlib.Path("/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/cost-ledger-2026-09-26.md").read_text(encoding="utf-8")
rows=[l for l in r.splitlines() if re.match(r"^\| \d{4} \|", l)]
tok=0; tools=0; n=0; inflight=[]
out=[]
for l in rows:
    c=[x.strip() for x in l.strip().strip("|").split("|")]
    aid, what, model, tokens, tu, dur = c[0], c[1], c[2], c[3], c[4], c[5]
    m=re.match(r"([\d,]+)", tokens)
    if m:
        tok+=int(m.group(1).replace(",","")); n+=1
        mt=re.match(r"(\d+)", tu); tools+=int(mt.group(1)) if mt else 0
        out.append(f"- {aid}: {what.split(' — ')[0]} — {tokens}, {tu} tool uses, {dur}")
    else:
        inflight.append(f"- {aid}: {what.split(' — ')[0]} — {tokens}")
print(f"Rows with harness figures: {n}; tokens summed {tok:,}; tool uses summed {tools}. Rows without a harness figure: {len(inflight)}.")
print("\n".join(out)); print("\n".join(inflight))
