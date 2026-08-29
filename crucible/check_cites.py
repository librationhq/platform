#!/usr/bin/env python3
"""check_cites.py — the transfer book's citations must resolve, or this reddens.

WHY IT EXISTS
  The books used to cite `fix_plan.md:1196-1206`.  fix_plan.md is APPEND-AT-TOP,
  so every banner seated above a cited line moves it, and a bare line number
  carries nothing to recover from.  Measured 2026-08-23 at the pinned tip ff7d428,
  on the only cites whose intended target is knowable without inference — the 48
  across these books whose own text names their banner — 44 of 48 (92%) no longer
  point wholly inside the banner they name.  That 92% is measured on those 48; it
  is NOT measured on the other 154, whose targets this pass could not recover.

THE ANCHOR FORM THIS ENFORCES
      `fix_plan.md` D-NNN · "a whole quoted phrase"
  BOTH halves or neither.  D-NNN alone is coarser than a line number (banners run
  to 265 lines); the quoted phrase carries the precision the line number used to.
  Every quoted phrase must be WHOLE — a spliced or invented quote is the defect
  this checker exists to catch, and it is checked for directly (PHRASE_MISSING).

THE SECOND TOOTH — DEAD `path:N` CITES (his ruling, 2026-08-29: fix_plan.md's
tail banner "THE COUNCIL OF THE RECOVERY PROMPT", ruling ④ — "a check_cites
path:N resolver (the stale-cite class, four generations today, ends
mechanically)")
  Every cite shaped `<path>:<N>` or `<path>:<N>-<M>` in the scanned files is
  RESOLVED against this repo's tree: the path must exist — exactly, or as a
  unique-enough path SUFFIX, because the books shorten
  `packages/spine/intake/damper.py` to `damper.py` — and N (and M) must lie
  within the file.  A path no repo file carries, or a line beyond every
  matching file's end, is PROVABLY dead (DEAD_LINE_CITE).
  Severity is AMBER, not RED, for the same reason the legacy class ambers:
  the scanned books are landed and move only on the founder's word, so a dead
  cite found in them is docketed debt for a deltas sheet, never a defect the
  running hand may cure in place.  The regression tooth is the LEDGER: door
  records quote this checker's counts against a named baseline, so a
  DEAD_LINE_CITE count that MOVES is the new dead cite, caught at the door.
  Out of jurisdiction, on purpose: a cite into the vault — a path opening
  `N_…/` that no repo file carries, e.g. `1_Truth/audits/t3-trail.md:70` —
  is another tree's address and is not graded (eleven stand lawfully in the
  books today, each written beside the word "vault").  And death is PROVEN,
  never suspected: a shortened path matching several repo files is graded
  dead only if the cited line fits NONE of them.

RUN
      python3 crucible/check_cites.py            # all crucible/BOOK_*.md
      python3 crucible/check_cites.py -v         # list every cite, not just the red
      python3 crucible/check_cites.py --self-test  # drive each failure and prove its colour
  Exit 1 if anything is RED.  AMBER alone exits 0 — an un-recovered legacy cite is
  a known debt, not a regression.

ponytail: stdlib only, one file, no deps.  Wiring this into the oracle's GATES is
the landing hand's next act — as of this writing it GATES NOTHING; it is a script
you run.
"""
import re, sys, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXPLAN = os.path.join(ROOT, "fix_plan.md")

# ---------------------------------------------------------------- normalisation
def norm(text):
    """The ONE matching form.  Markdown blockquote prefixes are structure, not
    content; whitespace is collapsed because a phrase that wraps a line is
    invisible to a literal grep — the blindness that has broken three greps in
    this campaign, and that this checker's own anchors trip: of the 34 anchors
    written on 2026-08-23, 24 span a line break."""
    text = re.sub(r'(?m)^[ \t]*>[ \t]?', ' ', text)
    return re.sub(r'\s+', ' ', text).strip()

# A banner opens at a blockquote line whose bold run OPENS with one of the ledger's
# banner ids (leading status glyphs allowed).  The id VOCABULARY is closed on purpose:
# a looser class such as [A-Z]+-?\d+ swallows mid-banner bold lines like
# "**A4-A8 FIVE VACUOUS WITNESSES**" and shadows the real banner above them --
# measured, it turned 107 banners into 146 and mis-homed a correct anchor.
BANNER_ID = r'D-\d+[a-z]?|C\d+-\d+[a-z]?|C\d+[a-z]?|G-\d+|Q-\d+'
BANNER_START = re.compile(r'^>\s\*\*[\s✅⚡\U0001f6d1⛔⟢✳\U0001f6a7⚑→·▶⚔]*'
                          r'(?P<id>' + BANNER_ID + r')\b')
#: ⟢ THE DEFECT IS NOT THE REGEX — IT IS THAT THIS GRAMMAR IS HAND-ENUMERATED
#: AND THE FILE IS NOT (2026-08-23, corrected twice under a door).
#:
#: An earlier note here framed the fault as "`C\d+-\d+` needed a trailing
#: letter". **That teaches the wrong lesson and would have loaded the next
#: instance**, which is exactly what happened: the fix went in and a door
#: measured that the grammar was STILL narrower than the file in TWO
#: independent dimensions — the id class (`C\d+` had no `[a-z]?`, so
#: `C1a`/`C1b`/`C1c` collapsed as `C3-1a/b/c` had) and the GLYPH class
#: (`▶` and `⚔` were absent, hiding two `G-` banners whose ids were already
#: in the vocabulary).
#:
#: **MEASURED: NINE real banners were invisible** — 108 recognised, 117 with
#: both widenings. Their split between "id class" and "glyph class" is
#: ORDER-DEPENDENT (two need both fixes), so 7/2 and 5/4 are the same nine
#: decomposed differently; **only the 9 is invariant**, and a note that
#: quoted a split as if it were a fact would be this campaign's own defect.
#: Both widenings were proven anchor-safe before landing: 108→113→117
#: banners, **anchors broken = 0 at every step.**
#:
#: The lesson for the next hand is NOT a character class. It is: **check the
#: FILE, not the regex.** `looks_like_banner()` below exists so that this
#: blind spot reports itself instead of being found by a door a fourth time.
#:
#: ⟢ DOCKETED, AND NOT AS "WIDEN THE OTHER REGEX": the recoverer
#: (`plan_edits.py`, scratchpad) declares this grammar a SECOND time, and
#: **instance (5) exists only because the grammar is declared twice.** The
#: cure is one declaration — the recoverer imports `BANNER_ID` from here —
#: not a second widening, which is the instruction that produced this arc
#: twice already. A door's words: treating the symptom leaves a sibling
#: behind on the next widening.
#: The FLOOR note's tally of sweeps that under-reported this campaign now
#: reads SEVEN, three of them this file's own — and it enumerates all seven,
#: because the first draft of THIS line said SIX above a list of four. A door
#: refused it with the sentence that ends this arc: *the note about
#: under-reported counts under-reported its own count.* Same shape as the
#: `C3-1a/b/c` refusal, one sentence over, and caught the same way — by
#: counting the list instead of trusting the number in front of it.

#: A line that OPENS like a banner but whose id this grammar cannot parse.
#: Deliberately loose — its job is not to classify but to make the gap
#: between the grammar and the file VISIBLE, which is the only cure for a
#: hand-enumerated vocabulary that a file keeps outgrowing.
BANNER_SHAPED = re.compile(r'^>\s\*\*[^A-Za-z0-9`*]*'
                           r'(?P<tok>[A-Z][A-Za-z0-9]*(?:-\d+[a-z]?)?)\b')
#: ...and the token must be shaped like one of the LEDGER's OWN id families.
#: ⟢ THE FIRST VERSION OF THIS REPORTER CRIED WOLF FORTY TIMES. Without this
#: filter it flagged `A`, `A4`, `F5` — sheet ids and mid-banner bold runs,
#: precisely the over-match the note above already warned about. **A report
#: that is 100% false positives is not a check; it is a thing a hand learns
#: to skip**, which is worse than no report at all. Filtered, it answers
#: ZERO today — the honest state, and one that can still speak: narrow the
#: grammar back and the nine reappear by name.
LEDGER_SHAPE = re.compile(
    r'^(?:D-\d+[a-z]*|C\d+(?:-\d+)?[a-z]*|G-\d+[a-z]*|Q-\d+[a-z]*)$')


def unparsed_banner_shapes(lines):
    """Lines that look like banner openings this grammar does not recognise.

    Reported, never fatal: over-matching mid-banner bold runs is a real risk
    (a looser id class once turned 107 banners into 146 and mis-homed a
    correct anchor), so this SHOWS rather than decides. A hand reads the
    list and widens the vocabulary — or does not, knowingly."""
    out = []
    for i, l in enumerate(lines, 1):
        if BANNER_START.match(l):
            continue
        m = BANNER_SHAPED.match(l)
        if m and LEDGER_SHAPE.match(m.group('tok')):
            out.append((i, m.group('tok')))
    return out

def banners(lines):
    starts = [(i, m.group('id')) for i, l in enumerate(lines, 1)
              if (m := BANNER_START.match(l))]
    return [(s, (starts[k+1][0]-1 if k+1 < len(starts) else len(lines)), nm)
            for k, (s, nm) in enumerate(starts)]

# ---------------------------------------------------------------- the two forms
ANCHOR = re.compile(r'`fix_plan\.md`\s+(?P<id>' + BANNER_ID + r')\s*·\s*"(?P<phrase>[^"]+)"')
LEGACY = re.compile(r'`?fix_plan\.md:(?P<a>\d+)(?:-(?P<b>\d+))?`?')
# A fix_plan reference carrying a line-number token in NEITHER form.  A bare mention
# with no line number is not a defect and must not redden -- there is nothing to rot.
UNPARSEABLE = re.compile(r'`fix_plan\.md`\s+(?:' + BANNER_ID + r')?\s*\(?`:\d+')
# Any file:line token, plus the bare `:N(-M)` CONTINUATION form that inherits the
# filename from the last one named.  A grep for "fix_plan\.md:[0-9]+" cannot see a
# continuation -- a plain grep for "fix_plan\.md:[0-9]+" found 190 of these where
# counting continuations too gives 202.
# ONE declaration of the extension vocabulary: ANYCITE and the dead tooth's repo
# index both read it (the recoverer's twice-declared-grammar lesson, above).
# css is in the list because the books cite `console-tokens.css` -- measured
# 2026-08-29 against the books themselves, not guessed.
CITE_EXTS = 'md|py|ts|tsx|sql|sh|json|yml|yaml|txt|css'
ANYCITE = re.compile(r'(?P<file>[A-Za-z0-9_./-]+\.(?:' + CITE_EXTS + r'))?'
                     r':(?P<a>\d+)(?:-(?P<b>\d+))?')

RED   = ("BANNER_MISSING", "PHRASE_MISSING", "PHRASE_OUTSIDE_BANNER", "UNPARSEABLE")
AMBER = ("UNRECOVERED_LEGACY_CITE", "PHRASE_AMBIGUOUS", "DEAD_LINE_CITE")

def cite_walk(src):
    """Left-to-right over RAW lines, carrying the last filename named -- the only way to
    see a continuation.  Reset at a blank line or a heading, which end a citation run.
    ONE walk: the legacy class and the dead tooth both read it -- a second copy of
    this carry logic would be the recoverer's twice-declared grammar all over again."""
    out=[]; last=None
    for i, ln in enumerate(src.split("\n"), 1):
        if not ln.strip() or ln.lstrip().startswith('#'): last=None
        if ANCHOR.search(ln): last='fix_plan.md'   # the anchor form names the file too,
        for m in ANYCITE.finditer(ln):              # so a continuation after one still attaches
            f=m.group('file')
            if f: last=f
            # A bare ":N" only continues the last NAMED file if it starts at a token
            # boundary.  Without this, "0080_....:88" -- a migration reference whose stem
            # carries no extension -- is silently attributed to fix_plan.md.
            elif m.start() and ln[m.start()-1] not in '` ([,': continue
            if not (f or last): continue
            out.append((i, m.group(0), f or last, int(m.group('a')),
                        int(m.group('b')) if m.group('b') else None, bool(f)))
    return out

def legacy_cites(src):
    """fix_plan.md's bare line-number cites -- the 92%-rotted class the header measures."""
    return [(i, tok, explicit) for i, tok, fname, a, b, explicit in cite_walk(src)
            if fname == 'fix_plan.md']

# ------------------------------------------------------------- the dead tooth
SKIP_DIRS = {'.git', 'node_modules', '__pycache__', '.venv', 'venv',
             'dist', 'build', '.next', '.terraform'}
VAULT_SHAPED = re.compile(r'^\d+_[^/]*/')   # 1_Truth/…, 2_Strategy/… -- the vault's own
# naming, and the slash is load-bearing (the continuity-arc door's finding 5,
# 2026-08-29): the vault's addresses are DIRECTORIES, so only a path that
# enters one is another tree's business.  A bare `N_…` FILENAME — a migration
# cited by basename, or a typo'd `4_Anything.md` — must fall through to
# ordinary resolution and grade DEAD when it resolves to nothing, not hide
# behind the vault's skirt.  Today every bare migration cite resolves by
# suffix (alive); the day one is renamed, this slash is what reddens the
# ledger instead of silence.
_INDEX = None
_LINES = {}

def _repo_index():
    """Every repo file a cite could name, repo-relative, /-joined.  Built once
    per process; the junk dirs are pruned, not walked."""
    global _INDEX
    if _INDEX is None:
        exts = tuple('.' + e for e in CITE_EXTS.split('|'))
        _INDEX = []
        for dp, dns, fns in os.walk(ROOT):
            dns[:] = [d for d in dns if d not in SKIP_DIRS]
            for fn in fns:
                if fn.endswith(exts):
                    _INDEX.append(os.path.relpath(os.path.join(dp, fn), ROOT)
                                  .replace(os.sep, '/'))
    return _INDEX

def _linecount(rel):
    if rel not in _LINES:
        with open(os.path.join(ROOT, rel), errors='replace') as f:
            _LINES[rel] = sum(1 for _ in f)
    return _LINES[rel]

def dead_cites(src):
    """Cites into THIS repo whose target provably moved or died: a path no repo
    file carries (exactly or as a path suffix), or N (and M) beyond every
    matching file's end.  fix_plan.md tokens belong to the legacy class and are
    never double-claimed; an unresolved vault-shaped path is another tree's
    address and is skipped (header: out of jurisdiction, on purpose)."""
    out = []
    files = _repo_index()
    for i, tok, fname, a, b, explicit in cite_walk(src):
        if fname == 'fix_plan.md':
            continue                    # UNRECOVERED_LEGACY_CITE owns these
        hits = [p for p in files if p == fname or p.endswith('/' + fname)]
        if not hits:
            if VAULT_SHAPED.match(fname):
                continue                # a vault cite -- not this tree's address
            out.append((i, tok, f"{fname} -- no repo file carries this path (moved or died)"))
            continue
        need = max(a, b or a)
        if all(_linecount(p) < need for p in hits):
            longest = max(hits, key=_linecount)
            out.append((i, tok, f"{fname} -- line {need} is beyond every matching file "
                                f"({longest} ends at line {_linecount(longest)})"))
    return out

def check(paths, verbose=False):
    raw = open(FIXPLAN).read()
    lines = raw.split("\n")
    flat = norm(raw)                       # one whitespace-normalised stream
    # char offset -> source line, so a resolved phrase can be located
    off2line, cur = [], 1
    for ch_line in lines:
        t = re.sub(r'\s+', ' ', re.sub(r'^[ \t]*>[ \t]?', '', ch_line)).strip()
        if t:
            if off2line: off2line.append(cur)
            off2line.extend([cur] * len(t))
        cur += 1
    B = banners(lines)
    ids = {nm for _, _, nm in B}

    findings = []
    for p in paths:
        src = open(p).read()
        body = norm(src)                   # normalise the BOOK too — anchors wrap
        for m in ANCHOR.finditer(body):
            bid, phrase = m.group('id'), norm(m.group('phrase'))
            if bid not in ids:
                findings.append((p, "BANNER_MISSING", bid, phrase, None)); continue
            hits, at = [], flat.find(phrase)
            while at != -1:
                hits.append(at); at = flat.find(phrase, at + 1)
            if not hits:
                findings.append((p, "PHRASE_MISSING", bid, phrase, None)); continue
            homes = []
            for h in hits:
                ln = off2line[h] if h < len(off2line) else None
                homes.append((ln, next((nm for s, e, nm in B if ln and s <= ln <= e), None)))
            if not any(nm == bid for _, nm in homes):
                findings.append((p, "PHRASE_OUTSIDE_BANNER", bid, phrase,
                                 f"resolves at line(s) {[l for l,_ in homes]} in {[n for _,n in homes]}"))
            elif len(hits) > 1:
                findings.append((p, "PHRASE_AMBIGUOUS", bid, phrase, f"{len(hits)} occurrences"))
            elif verbose:
                findings.append((p, "OK", bid, phrase, f"line {homes[0][0]}"))
        for m in UNPARSEABLE.finditer(body):
            findings.append((p, "UNPARSEABLE", None, body[m.start():m.start()+56],
                             "a fix_plan.md reference carrying a line number in neither form"))
        for ln, tok, explicit in legacy_cites(src):
            findings.append((p, "UNRECOVERED_LEGACY_CITE", None, tok,
                             f"line {ln}: bare line number, unverifiable"
                             + ("" if explicit else " (continuation form)")))
        for ln, tok, why in dead_cites(src):
            findings.append((p, "DEAD_LINE_CITE", None, tok, f"line {ln}: {why}"))
    return findings

def self_test():
    """RED-FIRST.  Each sabotage must produce its OWN colour -- if two collapse into
    one, the second hides inside the first, which is the failure this file was
    written against.  No framework: asserts and a temp dir."""
    import tempfile, shutil
    real = open(FIXPLAN).read()
    lines = real.split("\n")
    B = banners(lines)
    bid, s0, e0 = B[20][2], B[20][0], B[20][1]
    good = None
    for l in lines[s0:e0]:
        t = norm(l)
        if len(t) > 45 and '"' not in t: good = t[:45]; break
    assert good, "no quotable line in the sample banner"
    cases = [
        (f'x `fix_plan.md` {bid} · "{good}" y',            "OK",                    "a whole quote in its own banner"),
        (f'x `fix_plan.md` {bid} · "{good} AND THEN SOME" y', "PHRASE_MISSING",     "a FABRICATED quote -- text no banner holds"),
        (f'x `fix_plan.md` D-999 · "{good}" y',            "BANNER_MISSING",        "a banner id that does not exist"),
        (f'x `fix_plan.md` {bid} (`:1337`) y',             "UNPARSEABLE",           "a line number in neither form"),
        (f'x `fix_plan.md:1196-1206` y',                   "UNRECOVERED_LEGACY_CITE", "a bare line-number cite"),
        (f'x `fix_plan.md:99-100` (D-1) · `:200-201` y',   "UNRECOVERED_LEGACY_CITE", "a CONTINUATION cite"),
        # was `0080_a_b.sql:88`, a path that never existed -- honest under the dead
        # tooth only as a REAL file: same :88, the real 0080 migration (100 lines).
        (f'x `db/migrations/0080_the_model_spend_has_a_ceiling.sql:88` y',
                                                           None,                    "another file's REAL cite, in range: not legacy, not dead"),
        (f'x the `fix_plan.md` banners are historical y',  None,                    "a bare mention has nothing to rot"),
        (f'x `crucible/does_not_exist_zz9.md:5` y',        "DEAD_LINE_CITE",        "a path no repo file carries"),
        (f'x `crucible/check_cites.py:999999` y',          "DEAD_LINE_CITE",        "N beyond the file's end"),
        (f'x `crucible/check_cites.py:1-999999` y',        "DEAD_LINE_CITE",        "a range end M beyond the file"),
        (f'x `check_cites.py:1` y',                        None,                    "a SHORTENED path resolves by suffix, in range"),
        (f'x `1_Truth/audits/t3-trail.md:70` y',           None,                    "a vault cite is another tree's address"),
        # the slash in VAULT_SHAPED is load-bearing (continuity-arc door,
        # finding 5): a bare N_-leading FILENAME is not a vault address.
        (f'x `4_no_such_file_zz9.md:5` y',                 "DEAD_LINE_CITE",        "a bare N_ filename that resolves to nothing grades DEAD, never vault-skipped"),
    ]
    d = tempfile.mkdtemp(); bad = 0
    try:
        for i, (body, want, why) in enumerate(cases):
            f = os.path.join(d, f"BOOK_T{i}.md")
            open(f, "w").write("# t\n\n" + body + "\n")
            got = {st for _, st, *_ in check([f], verbose=True)}
            ok = (want in got) if want else not got
            print(f'  {"pass" if ok else "FAIL"}  {why:42s} want={want or "nothing"} got={sorted(got) or "nothing"}')
            bad += not ok
        # the line-wrap scar: the SAME anchor split across a line must still resolve
        f = os.path.join(d, "BOOK_W.md")
        cut = good.index(" ", 15)                       # a real wrap only ever breaks at a space
        open(f, "w").write(f'# t\n\nx `fix_plan.md`\n{bid} ·\n"{good[:cut]}\n{good[cut+1:]}" y\n')
        got = {st for _, st, *_ in check([f], verbose=True)}
        ok = got == {"OK"}
        print(f'  {"pass" if ok else "FAIL"}  {"an anchor WRAPPED across three lines":42s} want=OK got={sorted(got)}')
        bad += not ok
        # class separation, EXACT: the legacy class owns fix_plan.md even out of
        # range (its numbers are unverifiable-by-design, not resolvable), and the
        # dead tooth never double-claims -- one token, one class, or the ledger lies.
        for body, want, why in [
            ('x `fix_plan.md:99999999` y', {"UNRECOVERED_LEGACY_CITE"},
             "fix_plan.md out of range is LEGACY ONLY"),
            ('x `crucible/does_not_exist_zz9.md:5` y', {"DEAD_LINE_CITE"},
             "a dead cite is DEAD ONLY, nothing else"),
        ]:
            f = os.path.join(d, "BOOK_X.md")
            open(f, "w").write("# t\n\n" + body + "\n")
            got = {st for _, st, *_ in check([f], verbose=True)}
            ok = got == want
            print(f'  {"pass" if ok else "FAIL"}  {why:42s} want={sorted(want)} got={sorted(got) or "nothing"}')
            bad += not ok
    finally:
        shutil.rmtree(d)
    print(f"\n  self-test: {'ALL PASS' if not bad else str(bad)+' FAILED'}")
    return 1 if bad else 0

def main():
    if "--self-test" in sys.argv: return self_test()
    verbose = "-v" in sys.argv
    paths = [a for a in sys.argv[1:] if not a.startswith("-")] or \
            sorted(glob.glob(os.path.join(ROOT, "crucible", "BOOK_*.md")))
    f = check(paths, verbose)
    order = {k: i for i, k in enumerate(RED + AMBER + ("OK",))}
    f.sort(key=lambda x: (order.get(x[1], 99), x[0]))
    counts = {}
    for _, st, *_ in f: counts[st] = counts.get(st, 0) + 1
    if not verbose:
        per = {}
        for p, st, *_ in f:
            if st == "UNRECOVERED_LEGACY_CITE": per[os.path.basename(p)] = per.get(os.path.basename(p), 0) + 1
        for k, v in sorted(per.items()):
            print(f'AMBER UNRECOVERED_LEGACY_CITE  {k:32s} {v:4d} legacy line-number cites (-v to list)')
    for p, st, bid, phrase, note in f:
        if st == "OK" and not verbose: continue
        if st == "UNRECOVERED_LEGACY_CITE" and not verbose: continue
        tag = "RED  " if st in RED else "AMBER" if st in AMBER else "ok   "
        print(f'{tag} {st:24s} {os.path.basename(p):32s} {bid or "-":8s} "{phrase[:64]}"'
              + (f"  [{note}]" if note else ""))
    red = sum(counts.get(k, 0) for k in RED)
    amber = sum(counts.get(k, 0) for k in AMBER)
    print(f"\n{'-'*78}")
    for k in RED + AMBER + ("OK",):
        if counts.get(k): print(f"  {k:24s} {counts[k]}")
    print(f"\n  RED {red}   AMBER {amber}   files {len(paths)}   fix_plan.md banners {len(banners(open(FIXPLAN).read().split(chr(10))))}")

    shapes = unparsed_banner_shapes(open(FIXPLAN, encoding="utf-8").read().splitlines())
    if shapes:
        print(f"\n  ⚠ {len(shapes)} line(s) OPEN like a banner this grammar cannot parse.")
        print("    Reported, not fatal — the grammar is hand-enumerated and the file is")
        print("    not; this is the gap reporting itself instead of a door finding it.")
        for ln, tok in shapes[:12]:
            print(f"      fix_plan.md:{ln}  {tok}")
        if len(shapes) > 12:
            print(f"      … and {len(shapes)-12} more")
    print("""
  THIS COUNT IS A FLOOR, NEVER A TOTAL.  It sees exactly three shapes:
  `fix_plan.md` D-NNN · "phrase"  ·  `fix_plan.md:N(-M)`  ·  and `path:N(-M)`
  resolved against this repo's own tree (a vault cite — `1_Truth/…` and its
  siblings — is another tree's address and is not graded; an extensionless
  stem like `0115:73` is invisible; a shortened path matching several files is
  graded dead only if the line fits none of them).  A citation written
  any other way is invisible to it and is NOT counted above — SEVEN sweeps in this
  campaign under-reported for exactly that reason, and the list ends where the
  count does: (1) a hedge written in code · (2) a consequence preceding its
  mechanism · (3) a character class that excluded DESC · (4) a log group in the
  wrong file · (5) `C\\d+-\\d+` lacking `[a-z]?` · (6) `C\\d+` lacking it too, AFTER
  (5) was cured · (7) the glyph class missing `▶`/`⚔`.  Three of the seven are
  this file's own, and (6) and (7) are counted SEPARATELY because they are
  independent dimensions — collapsing them into one instance would quietly
  re-argue the very point the grammar note above makes.  It also only reads the
  files it was given, and it
  says nothing about whether a resolving phrase supports the claim citing it.""")
    return 1 if red else 0

if __name__ == "__main__":
    sys.exit(main())
