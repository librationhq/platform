import sys, datetime as dt, collections
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
rows=[l.rstrip('\n').split('\t',3) for l in open(sys.argv[1])]
for label, idx, tzmode in [("author date, own tz",1,"own"),("author date, IST",1,"ist"),("commit date, own tz",2,"own"),("commit date, IST",2,"ist")]:
    wk=collections.Counter(); days=collections.Counter()
    for r in rows:
        t=dt.datetime.fromisoformat(r[idx])
        if tzmode=="ist": t=t.astimezone(IST)
        y,w,_=t.isocalendar(); wk[(y,w)]+=1; days[t.date()]+=1
    print(label, " ".join(f"W{w}:{c}" for (y,w),c in sorted(wk.items())), "| days with commits:", len(days), "| first", min(days), "last", max(days))
