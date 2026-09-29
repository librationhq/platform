# Scratch: the parsing body of
# test_assignment_words.py::test_canons_authoritative_table_carries_every_sealed_literal,
# copied verbatim, run against WT's ARCHITECTURE.md and container 4662's store.
import pathlib as _pl, re as _re, sys
import psycopg

arch = _pl.Path(sys.argv[1])
text = arch.read_text()
sect = text.index("### 5.7")
i = text.index("THE CLOSED LITERAL TABLE", sect)
i = text.index(":**", i) + 3
j = text.index("A literal not in this table does not exist", i)
block = text[i:j]
parts = _re.split(r"`([a-z_]+)\.`", block)
canon = set()
for k in range(1, len(parts), 2):
    ns, seg = parts[k], parts[k + 1]
    for cell in seg.split("·"):
        cell = _re.sub(r"\*\([^)]*\)\*", "", cell)
        toks = _re.findall(r"[a-z_]{2,}", cell)
        if len(toks) == 1:
            canon.add(f"{ns}.{toks[0]}")
with psycopg.connect("postgresql://postgres:test@127.0.0.1:10163/postgres") as conn:
    db = {r[0] for r in conn.execute("SELECT literal FROM spine.event_literals")}
print("namespaces:", len(parts) // 2, "canon:", len(canon), "db:", len(db))
print("new cells read:", sorted(x for x in canon if x.startswith(("emergency_handoff.", "redirect."))))
print("only in DB:", sorted(db - canon))
print("only in canon:", sorted(canon - db))
