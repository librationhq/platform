import sys, datetime as dt, collections
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
rows=[l.rstrip('\n').split('\t',3) for l in open(sys.argv[1])]
mode=sys.argv[2]
days=collections.Counter()
for r in rows:
    t=dt.datetime.fromisoformat(r[1])
    if mode=="ist": t=t.astimezone(IST)
    days[t.date()]+=1
ds=sorted(days)
print("per day:", " ".join(f"{d.strftime('%m-%d')}:{days[d]}" for d in ds))
print("calendar span days (inclusive):", (ds[-1]-ds[0]).days+1)
gaps=[((ds[i]-ds[i-1]).days-1, ds[i-1], ds[i]) for i in range(1,len(ds))]
gaps=[g for g in gaps if g[0]>0]
gaps.sort(reverse=True)
print("gaps (empty days between commit days), largest first:")
for g in gaps: print(f"  {g[0]} empty days: {g[1]} -> {g[2]}")
# longest run of consecutive commit days
best=(0,None,None); run=1; start=ds[0]
for i in range(1,len(ds)):
    if (ds[i]-ds[i-1]).days==1: run+=1
    else: run=1; start=ds[i]
    if run>best[0]: best=(run,start,ds[i])
print("longest consecutive-commit-day run:", best)
# for candidate starts: days with commits from start to last, and calendar days
for s in ["2026-07-18","2026-07-19","2026-07-27","2026-07-28","2026-08-10","2026-08-11"]:
    s=dt.date.fromisoformat(s)
    n=sum(1 for d in ds if d>=s); cal=(ds[-1]-s).days+1
    print(f"  from {s}: calendar days to {ds[-1]} inclusive={cal}, commit days={n}")
