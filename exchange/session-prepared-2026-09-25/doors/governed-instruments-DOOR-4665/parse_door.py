"""Door 4665: run test_assignment_words' parsing body VERBATIM (sliced from the
test's own source at run time, not retyped) over a given ARCHITECTURE.md, and
compare with a given literal list (one per line, from the live store)."""
import sys, textwrap, re as _re
test_src, arch_path, db_path = sys.argv[1:4]
src = open(test_src).read().splitlines(keepends=True)
start = next(i for i, l in enumerate(src) if 'sect = text.index("### 5.7")' in l)
end = next(i for i, l in enumerate(src) if 'canon.add(f"{ns}.{toks[0]}")' in l)
body = textwrap.dedent("".join(src[start:end + 1]))
print("---- body executed (verbatim slice, lines %d-%d) ----" % (start + 1, end + 1))
print(body, end="")
print("----")
ns = {"text": open(arch_path).read(), "_re": _re}
exec(body, ns)
canon = ns["canon"]
db = {l.strip() for l in open(db_path) if l.strip()}
namespaces = {x.split(".")[0] for x in canon}
print("namespaces:", len(namespaces), "canon:", len(canon), "db:", len(db))
print("only in DB:", sorted(db - canon))
print("only in canon:", sorted(canon - db))
print("new-literal cells read:", sorted(x for x in canon if x.startswith(("emergency_handoff.", "redirect."))))
