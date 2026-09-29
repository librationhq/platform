import pathlib, re, sys
from packages.spine.tests import test_console_lexicon as t

S = pathlib.Path(sys.argv[1])
answers, blocks = t.parse_lexicon()
sizes = {axis: len(t.registry_words(tb, c)) for axis, tb, c in t.REGISTRIES}
n_events = len(t.event_literals())
n_all = n_events + sum(sizes.values())
n_domain = len(t.the_domain())
n_unmapped = len([k for k, h in answers.items() if not h])
print("n_domain", n_domain)
print("n_events", n_events)
print("n_all", n_all)
print("n_unmapped", n_unmapped)
print("sizes", sizes, "event_literals", n_events)
print("keys", len(answers), "with_sentence", sum(answers.values()))
print("null_event", sum(1 for k, h in answers.items() if not h and k.startswith("event:")))
print("event_keys", sum(1 for k in answers if k.startswith("event:")))
print("event_with_sentence", sum(1 for k, h in answers.items() if h and k.startswith("event:")))
# indents in HEAD map body
text = t.LEXICON_TS.read_text()
body = text[text.index("export const LEXICON"):]
body = body[:body.index("\n}\n")]
ind = {}
for m in t._COMMENT_INDENT.finditer(body):
    ind[len(m.group(1))] = ind.get(len(m.group(1)), 0) + 1
print("head_comment_indents", dict(sorted(ind.items())))
head_answers = dict(answers)
head_blocks = dict(blocks)
# base
t.LEXICON_TS = S / "lexicon_base.ts"
b_answers, b_blocks = t.parse_lexicon()
text = t.LEXICON_TS.read_text()
body = text[text.index("export const LEXICON"):]
body = body[:body.index("\n}\n")]
ind = {}
for m in t._COMMENT_INDENT.finditer(body):
    ind[len(m.group(1))] = ind.get(len(m.group(1)), 0) + 1
print("base_comment_indents", dict(sorted(ind.items())))
print("base_keys", len(b_answers), "base_with_sentence", sum(b_answers.values()), "base_null", sum(1 for h in b_answers.values() if not h))
print("added", sorted(set(head_answers) - set(b_answers)))
print("removed", sorted(set(b_answers) - set(head_answers)))
print("value_changed", sorted(k for k in b_answers if k in head_answers and b_answers[k] != head_answers[k]))
print("block_changed", sorted(k for k in b_blocks if k in head_blocks and b_blocks[k] != head_blocks[k]))
print("added_values", {k: head_answers[k] for k in sorted(set(head_answers) - set(b_answers))})
for k in sorted(set(head_answers) - set(b_answers)):
    print("added_block", repr(head_blocks[k]))
# domain vs map at head
t.LEXICON_TS = t.REPO / "web" / "src" / "console" / "lexicon.ts"
dom = t.the_domain()
print("missing", sorted(dom - set(head_answers)), "extra", sorted(set(head_answers) - dom))
# per-migration literal counts
tot = 0
for p in sorted(t.MIGRATIONS.glob("*.sql")):
    n = len(t.literals_in(p.read_text()))
    if n:
        tot += n
        print("mig", p.name[:4], n, "cum", tot)
print("0127_literals", sorted(t.literals_in((t.MIGRATIONS / "0127_governed_emergency_handoff.sql").read_text())))
