import json, sys, os
d = sys.argv[1]
files = sys.argv[2:]
def short_em(em):
    out = {}
    for step, fields in em.items():
        o = {}
        for k, v in fields.items():
            if isinstance(v, dict) and "absent" in v:
                o[k] = "ABSENT"
            elif isinstance(v, str) and len(v) > 60:
                o[k] = v[:57] + "..."
            else:
                o[k] = v
        out[step] = o
    return out
for fn in files:
    with open(os.path.join(d, fn)) as f:
        data = json.load(f)
    print(f"\n######## {fn} · tranche={data.get('tranche')} · authored={data.get('authored')}")
    print("FILE NOTE:", (data.get("note") or "")[:400].replace("\n", " "))
    for c in data["cases"]:
        prov = c.get("provenance", {})
        extras = {k: v for k, v in prov.items() if k not in ("authored_by_hand", "mark")}
        flags = []
        if "tripwire" in c: flags.append(f"tripwire={c['tripwire']}")
        if c.get("via_overflow"): flags.append("via_overflow")
        if c.get("ac14_reference"): flags.append("ac14_reference")
        if c.get("needs_his_ruling"): flags.append("needs_his_ruling")
        exp = c["expect"]
        print(f"\n--- {c['id']} | {c['classes']} | {c['channel']} | {c['language']} | adv={c['adversarial']} | {' '.join(flags)} | extras={extras}")
        print(f"REPORT: {c['report']!r}")
        print(f"EXPECT: {exp}")
        print(f"MODEL:  {json.dumps(short_em(c['expect_model']), ensure_ascii=False)}")
        n = (c.get("note") or "").replace("\n", " ")
        print(f"NOTE:   {n[:260]}")
