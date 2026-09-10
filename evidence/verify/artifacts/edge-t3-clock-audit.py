"""TEST 3 — clock audit. For every UTC ISO timestamp in the landed tree, find the
bare dates near it and report any that disagree with the timestamp's UTC date."""
import datetime as dt, pathlib, re, sys

ROOT = pathlib.Path(sys.argv[1]).resolve()
SKIP_DIRS = {".git","node_modules","dist","__pycache__",".pytest_cache",".venv","sheets"}
SKIP_PREFIX = ("exchange/founder-lane/","exchange/sealed-lane/","crucible/ANSWERS")
TS = re.compile(r"(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2}):(\d{2})Z")
BARE = re.compile(r"(?<![\dT])(\d{4}-\d{2}-\d{2})(?![\dT:])")
IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
DISCLOSE = re.compile(r"UTC|IST|\+05:?30|Z\b|GMT|clock|timezone|time zone|local time", re.I)
WINDOW = 3

rows = []
for p in sorted(ROOT.rglob("*")):
    if not p.is_file(): continue
    rel = p.relative_to(ROOT).as_posix()
    if SKIP_DIRS & set(rel.split("/")): continue
    if rel.startswith(SKIP_PREFIX): continue
    if rel.split("/")[-1].startswith(("DOSSIER",".env")): continue
    try: lines = p.read_text(encoding="utf-8").splitlines()
    except Exception: continue
    for i, ln in enumerate(lines):
        for m in TS.finditer(ln):
            d, hh, mm, ss = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
            try:
                utc = dt.datetime.fromisoformat(d).replace(hour=hh, minute=mm, second=ss,
                                                           tzinfo=dt.timezone.utc)
            except ValueError:
                print("SKIPPED unparseable stamp %s at %s:%d" % (m.group(0), rel, i+1))
                continue
            ist_date = utc.astimezone(IST).date().isoformat()
            lo, hi = max(0, i-WINDOW), min(len(lines), i+WINDOW+1)
            ctx = "\n".join(lines[lo:hi])
            near = sorted({b for b in BARE.findall(ctx)})
            odd = [b for b in near if b != d]
            if not odd: continue
            rows.append(dict(where="%s:%d" % (rel, i+1), stamp=m.group(0),
                             utc_date=d, ist_date=ist_date, rolls=(ist_date != d),
                             near=odd,
                             ist_match=[b for b in odd if b == ist_date],
                             discloses=bool(DISCLOSE.search(ctx))))
print("timestamps with a disagreeing bare date within +/-%d lines: %d\n" % (WINDOW, len(rows)))
for r in rows:
    flag = "IST-ROLLOVER" if r["rolls"] else "same-day-in-both"
    hit  = "  <-- matches the +05:30 date" if r["ist_match"] else ""
    print("%-70s %s  utc=%s ist=%s [%s]  nearby=%s%s  discloses=%s"
          % (r["where"], r["stamp"], r["utc_date"], r["ist_date"], flag,
             ",".join(r["near"]), hit, r["discloses"]))
