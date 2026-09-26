# prints one cost bullet for the deletion batch from the two registers' rows (harness figures; a cumulative or resumed-agent row supersedes an agent's earlier rows)
import re, pathlib, sys
S=pathlib.Path("/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad")
ids=["4540","4554","4555","4556","4557","4565","4566","4569","4570","4571","4573","4574","4575","4576","4582","4586","4591","4615","4622","4627"]
best={}
for f in ("cost-ledger-2026-09-25.md","cost-ledger-2026-09-26.md"):
    for l in (S/f).read_text(encoding="utf-8").splitlines():
        m=re.match(r"\| (\d{4})( · [^|]*| \([^|]*\))? \|", l)
        if not m or m.group(1) not in ids: continue
        c=[x.strip() for x in l.strip().strip("|").split("|")]; t=re.search(r"([\d,]+) \(harness", c[3]) or re.match(r"([\d,]+)", c[3])
        if not t: continue
        n=int(t.group(1).replace(",","")); k=m.group(1); cum=("cumulative" in c[3]) or ("as notified for this resume" in c[3])
        if cum: best[k]=("cum", max(n, best.get(k,("",0))[1]))
        elif k not in best or best[k][0]!="cum": best[k]=("sum", best.get(k,("sum",0))[1]+n)
missing=[k for k in ids if k not in best]
tot=sum(v[1] for v in best.values())
parts="; ".join(f"{k} {best[k][1]:,}" for k in ids if k in best)
print(f"- **Cost (the 2026-09-25 and 2026-09-26 registers, harness figures; a cumulative or resumed-agent row supersedes an agent's earlier rows, the harness's figure for a resumed agent not being additive):** {parts} — {tot:,} tokens in all over {len(best)} agents, summed by script at the cut" + (f"; no harness figure yet for {', '.join(missing)}" if missing else "") + ".")
