"""Door 4675: exec the parsing body of test_canons_authoritative_table_carries_every_sealed_literal
VERBATIM (sliced from the test source at run time by its own anchor lines) over a given
ARCHITECTURE.md, then compare with the store's literal list (one per line)."""
import sys, textwrap, re as _re
test_src, arch_path, db_path, label = sys.argv[1:5]
src = open(test_src).read().splitlines(keepends=True)
start = next(i for i, l in enumerate(src) if 'sect = text.index("### 5.7")' in l)
end = next(i for i, l in enumerate(src) if 'canon.add(f"{ns}.{toks[0]}")' in l)
body = textwrap.dedent("".join(src[start:end + 1]))
print(f"[{label}] body = test lines {start+1}-{end+1}, {len(body)} chars")
ns = {"text": open(arch_path).read(), "_re": _re}
exec(body, ns)
canon = ns["canon"]
db = {l.strip() for l in open(db_path) if l.strip()}
print(f"[{label}] namespaces: {len({x.split('.')[0] for x in canon})} canon: {len(canon)} db: {len(db)}")
print(f"[{label}] only in DB: {sorted(db - canon)}")
print(f"[{label}] only in canon: {sorted(canon - db)}")
print(f"[{label}] table namespaces: {sorted({x.split('.')[0] for x in canon})}")
