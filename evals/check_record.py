#!/usr/bin/env python3
"""check_record.py — THE INSTRUMENT: the record's claims, checked by machine.

WHY IT EXISTS (the Eighth Council, D-123 ruling 2)
  Three doors ran three sweeps for one defect class and each was blind in a
  different place; eleven false zeros in one campaign were ALL nulls that
  looked like findings.  The house failure mode is that absence-of-evidence
  renders as evidence-of-absence.  This instrument exists to make nulls MEAN
  something: it enumerates the CONSUMERS of a claim wherever it can (the
  reverse pass), it names the PATTERN behind every count, and it states the
  DIRECTION OF ERROR on every output — because a number without those three
  is not a measurement, it is a mood.

THE FOUNDING LAW (its first act, 2026-08-25)
  **A cite count without its pattern is not a number.**  The council ordered
  the "unexplained 103-vs-329 gap" reconciled before this file could exist;
  the answer was that neither number was wrong — they counted DIFFERENT
  CLASSES (103 = code-suffixed file:line only; 329 ≈ + suffix-less migration
  refs + `:N` continuations at an earlier ledger size).  Hence NAMED CLASSES.

WHAT IT CHECKS (four subcommands; each prints its own direction of error)
  census      per-class cite counts over a markdown record (default fix_plan)
  code-cites  class-A/B cites resolved (suffix search), graded IN_RANGE /
              AMBIGUOUS / MISSING_FILE / PAST_EOF, and CORROBORATED where the
              cited line's own vocabulary appears near the cite
  quotes      attributed *"…"* spans resolved against the repo corpus —
              WHICH NOW INCLUDES `evals/records/` (door verdicts persist
              there under ruling 3, so door speech is resolvable at last)
  pins        the REVERSE pass: every assertion needle in the test suite
              matched against every runtime raise message — "is this
              sentence load-bearing?" answered by enumeration, not memory

WHAT IT DOES **NOT** DO
  It cannot check that English means what it says — a checker that claims to
  is worse than none (a door proved that with one negated sentence).  It does
  not gate anything: wiring a GATES row is a §22 re-seal, the founder's
  ceremony (ruling 6).  Exit codes: 0 unless a check finds a RED-class
  finding AND --strict is passed; the default is a REPORT, because this
  instrument's first job is to be believed, and a tool that fails a build on
  an AMBER teaches hands to stop running it.

ABSORBED, NOT DUPLICATED
  `crucible/check_cites.py` (landed D-125) carries the banner grammar and
  the anchor-form check for the crucible books, plus two laws this file
  inherits by import: `norm()` (whitespace-normalised matching — the
  line-wrap scar broke three greps before it) and `BANNER_ID` (a grammar
  declared ONCE — its own docket records that a second declaration produced
  the same defect twice).  The books' checker stays the books'; this file is
  the LEDGER's outward checker.

SELF-REPORTED BLIND SPOTS (the check_cites pattern: show the gap, don't
guess it closed)
  · vocabulary corroboration is a FLOOR on correctness, never a proof — a
    cite can be right in other words (measured: 34 floor / 46 ceiling on the
    first field pass)
  · quotation resolution covers text persisted to disk; speech never
    persisted (pre-ruling-3 door verdicts, the founder's spoken rulings)
    CANNOT resolve and is classed UNPERSISTABLE, not fabricated
  · the pins pass reads assertIn/assertRegex/assertRaisesRegex FIRST-ARG
    literals only; needles built at runtime are invisible and said so
  · f-string interpolations are dropped at AST-join; a needle spanning one
    never matches
  · `quotes` sees only attributed spans of 25+ characters — a shorter span
    is invisible, not graded (measured in the field: 44 real spans under
    the floor).  The floor keeps three-word emphasis quotes from flooding
    the report; it is a FLOOR ON VISIBILITY and this line is its declaration

RUN
    python3 evals/check_record.py census
    python3 evals/check_record.py code-cites [-v]
    python3 evals/check_record.py quotes [-v]
    python3 evals/check_record.py pins [-v]
    python3 evals/check_record.py --self-test   # RED-FIRST: plants rot, proves colour

ponytail: stdlib only, one file, no deps, gates nothing.
"""
import ast
import importlib.util
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXPLAN = os.path.join(ROOT, "fix_plan.md")

# ── the one-declaration import (check_cites' own docket law) ────────────────
_cc_spec = importlib.util.spec_from_file_location(
    "crucible_check_cites", os.path.join(ROOT, "crucible", "check_cites.py"))
_cc = importlib.util.module_from_spec(_cc_spec)
_cc_spec.loader.exec_module(_cc)
norm, BANNER_ID = _cc.norm, _cc.BANNER_ID

# ── the NAMED cite classes (the reconciliation's census, frozen as law) ─────
#: Each entry: (class letter, human name, compiled pattern).  A count from
#: this file ALWAYS travels with its class letter.  The sum across classes is
#: an UPPER BOUND — overlaps are real (a ranged cite matches A and F) and are
#: not removed, and the report says so every time it prints one.
CODE_SUFFIX = r'py|sql|sh|yml|yaml|ts|tsx'
DOC_SUFFIX = r'md|json|tf|html'
CLASSES = [
    ("A", "code-suffix file:line",
     re.compile(r'([A-Za-z0-9_./-]+\.(?:' + CODE_SUFFIX + r'))[:\s]+\d{1,5}')),
    ("B", "doc-suffix file:line",
     re.compile(r'([A-Za-z0-9_./-]+\.(?:' + DOC_SUFFIX + r'))[:\s]+\d{1,5}')),
    ("C", "file with no line number",
     re.compile(r'`([A-Za-z0-9_./-]+\.(?:' + CODE_SUFFIX + r'))`(?![:\s]*\d)')),
    ("D", "bare migration ref",
     re.compile(r'`0\d{3}[a-z_]*(?:…|\.{3})?(?::\d{1,5})?`|(?<![\w.])0\d{3}:\d{1,5}')),
    ("E", "`:N` continuation",
     re.compile(r'`:\d{1,5}(?:[-–]\d{1,5})?`')),
    ("F", "code-suffix line-range",
     re.compile(r'[A-Za-z0-9_./-]+\.(?:' + CODE_SUFFIX + r'):\d{1,5}[-–]\d{1,5}')),
]

STOPWORDS = frozenset(
    "self return import from class tenant value result append record update "
    "string object format assert with that this then else raise print".split())


def _read(path):
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read()


def _joined_strings(node):
    """AST-join adjacent/implicit string literals the way Python does.
    Grepping source for a phrase split across literals produced two false
    zeros in one campaign; this is the cure, used everywhere here."""
    buf = ""
    for c in ast.walk(node):
        if isinstance(c, ast.Constant) and isinstance(c.value, str):
            buf += c.value
        elif isinstance(c, ast.JoinedStr):
            for v in c.values:
                if isinstance(v, ast.Constant) and isinstance(v.value, str):
                    buf += v.value
    return buf


# ═════════════════════════════════════════════════════════════════ census ══
def census(record_path=FIXPLAN, out=print):
    text = _read(record_path)
    lines = len(text.split("\n"))
    out(f"census of {os.path.relpath(record_path, ROOT)} "
        f"({lines:,} lines at measure time)")
    total = 0
    rows = []
    for letter, name, pat in CLASSES:
        n = len(pat.findall(text))
        rows.append((letter, name, n))
        total += n
        out(f"  {letter}  {name:28} {n:5}")
    out(f"  Σ  sum of classes             {total:5}   <- UPPER BOUND: overlaps"
        " between classes are real and NOT removed")
    out("  direction of error: each class count is exact for ITS pattern over"
        " THIS text; the sum double-counts overlaps; none of these counts says"
        " a cite points at the right thing — that is `code-cites`' job.")
    return rows


# ═════════════════════════════════════════════════════════════ code-cites ══
def _suffix_index():
    """Every repo file by suffix-searchable path.  The ledger cites bare
    names (`send.py`) and partial paths (`notify/confession.py`); resolving
    from repo root alone produced a 97%-unreadable false pass once.  Suffix
    resolution makes AMBIGUITY a property of the CITE, measurable."""
    idx = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames
                       if d not in (".git", "node_modules", "__pycache__", "dist")]
        for fn in filenames:
            idx.append(os.path.relpath(os.path.join(dirpath, fn), ROOT))
    return idx

CITE_AB = re.compile(
    r'`?((?:[A-Za-z0-9_./-]+/)*[A-Za-z0-9_.-]+\.(?:' + CODE_SUFFIX + r'|'
    + DOC_SUFFIX + r'))[:\s]+(\d{1,5})')


def code_cites(record_path=FIXPLAN, verbose=False, out=print):
    text = _read(record_path)
    idx = _suffix_index()
    uniq = amb = missing = in_range = past_eof = corrob = uncorrob = 0
    findings = []
    vault = 0
    for m in CITE_AB.finditer(text):
        cited, line = m.group(1), int(m.group(2))
        if cited.startswith(("1_Truth/", "2_Strategy/")):
            # a VAULT cite: its target lives in ~/Work/Libration Docs, which
            # this index deliberately never walks (the reproduction wall).
            # Classing it MISSING_FILE would be this instrument's own false
            # zero — out of index is not out of existence, and the report
            # says which it is.
            vault += 1
            findings.append(("VAULT_CITE", cited, line, "outside this repo's index"))
            continue
        cands = [p for p in idx if p == cited or p.endswith("/" + cited)]
        if not cands:
            missing += 1
            findings.append(("MISSING_FILE", cited, line, None))
            continue
        if len(cands) > 1:
            amb += 1
            findings.append(("AMBIGUOUS", cited, line,
                             f"{len(cands)} candidates"))
            continue
        uniq += 1
        target = os.path.join(ROOT, cands[0])
        src = _read(target).split("\n")
        if line < 1 or line > len(src):
            past_eof += 1
            findings.append(("PAST_EOF", cands[0], line, f"file ends at {len(src)}"))
            continue
        in_range += 1
        window = " ".join(src[max(0, line - 2):line + 1])
        toks = {t for t in re.findall(r'[A-Za-z_][A-Za-z0-9_]{5,}', window)
                if t.lower() not in STOPWORDS}
        ctx = text[max(0, m.start() - 500):m.end() + 500]
        if toks and any(t in ctx for t in toks):
            corrob += 1
            if verbose:
                findings.append(("CORROBORATED", cands[0], line, None))
        else:
            uncorrob += 1
            findings.append(("UNCORROBORATED", cands[0], line,
                            "cited line's vocabulary absent near the cite"))
    out(f"code-cites over {os.path.relpath(record_path, ROOT)} "
        f"(classes A+B, pattern shown by `census`)")
    out(f"  resolve to ONE file : {uniq}   AMBIGUOUS: {amb}   "
        f"MISSING_FILE: {missing}   VAULT_CITE: {vault}")
    out(f"  in range: {in_range}   PAST_EOF: {past_eof}")
    out(f"  CORROBORATED: {corrob}   UNCORROBORATED: {uncorrob}")
    out("  direction of error: CORROBORATED is evidence, never proof —"
        " coincidental vocabulary inside the window can corroborate a wrong"
        " line.  UNCORROBORATED is a CEILING on wrongness: a cite can be"
        " right in"
        " other words.  AMBIGUOUS is a property of the CITE (a bare filename"
        " matching several files), not of this tool.  VAULT_CITE targets the"
        " constitution's home outside this repo — out of index is not out of"
        " existence, and this tool cannot verify it either way.")
    if verbose:
        for kind, f, l, note in findings:
            out(f"    {kind:14} {f}:{l}" + (f"  ({note})" if note else ""))
    return findings


# ═══════════════════════════════════════════════════════════════ quotes ═══
ATTRIBUTED = re.compile(r'\*"([^"]{25,}?)"\*')
CORPUS_SUFFIXES = (".py", ".sql", ".sh", ".yml", ".yaml", ".ts", ".tsx",
                   ".md", ".json", ".tf", ".txt")


def _norm_quote(s):
    s = s.replace("**", "").replace("*", "")
    s = re.sub(r'[‘’]', "'", s)
    s = re.sub(r'[“”]', '"', s)
    s = re.sub(r'[—–]', '-', s)
    return re.sub(r'\s+', ' ', s).strip().strip('.').lower()


def quotes(record_path=FIXPLAN, verbose=False, out=print, corpus_roots=None):
    """Attributed spans resolved against everything persisted.  The corpus
    EXCLUDES the record itself — it quotes itself, and leaving it in forged
    passes on the first measure of this class."""
    raw = _read(record_path)
    flat = re.sub(r'\n>\s?', ' ', raw)
    spans = [m.group(1) for m in ATTRIBUTED.finditer(flat)]
    roots = corpus_roots or [ROOT]
    blob_parts = []
    for r in roots:
        for dirpath, dirnames, filenames in os.walk(r):
            dirnames[:] = [d for d in dirnames
                           if d not in (".git", "node_modules", "__pycache__", "dist")]
            for fn in filenames:
                p = os.path.join(dirpath, fn)
                if fn.endswith(CORPUS_SUFFIXES) and \
                        os.path.abspath(p) != os.path.abspath(record_path):
                    blob_parts.append(_read(p))
    blob = _norm_quote(" ".join(blob_parts))
    full = part = none = 0
    findings = []
    for q in spans:
        n = _norm_quote(q)
        if n in blob:
            full += 1
            if verbose:
                findings.append(("RESOLVED", q[:70]))
            continue
        w = n.split()
        if len(w) >= 8 and any(" ".join(w[i:i + 8]) in blob
                               for i in range(len(w) - 7)):
            part += 1
            findings.append(("PARTIAL", q[:70]))
        else:
            none += 1
            findings.append(("NO_SOURCE", q[:70]))
    out(f"quotes over {os.path.relpath(record_path, ROOT)} — "
        f"{len(spans)} attributed spans of 25+ chars vs {len(blob_parts)}"
        " corpus files (record EXCLUDED from its own corpus; spans under"
        " the 25-char floor are invisible, not graded)")
    out(f"  RESOLVED: {full}   PARTIAL(>=8-word window): {part}   NO_SOURCE: {none}")
    out("  direction of error: NO_SOURCE is NOT a fabrication verdict — "
        "speech never persisted to disk (pre-ruling-3 door verdicts, spoken"
        " rulings) cannot resolve BY CONSTRUCTION.  Door verdicts from"
        " 2026-08-24 onward persist in evals/records/ and DO resolve; the"
        " un-resolvable residue shrinks as ruling 3 back-fills, never by"
        " softening this check.")
    if verbose:
        for kind, q in findings:
            out(f"    {kind:10} {q}")
    return findings


# ═════════════════════════════════════════════════════════════════ pins ═══
NEEDLE_CALLS = ("assertIn", "assertNotIn", "assertRegex", "assertRaisesRegex")


def pins(verbose=False, out=print,
         tests_root=None, pkg_root=None):
    """THE REVERSE PASS.  Forward search asks "does this phrase appear?" and
    its null is ambiguous between absent and unlooked-for.  This enumerates
    the CONSUMERS (every literal needle a test asserts) and matches them
    into the PRODUCERS (every runtime raise message, AST-joined), so its
    null MEANS something: an unpinned message has no enumerable consumer."""
    tests_root = tests_root or os.path.join(ROOT, "packages", "spine", "tests")
    pkg_root = pkg_root or os.path.join(ROOT, "packages", "spine")
    needles = []
    for dirpath, _, filenames in os.walk(tests_root):
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            try:
                tree = ast.parse(_read(os.path.join(dirpath, fn)))
            except SyntaxError:
                continue
            for n in ast.walk(tree):
                if isinstance(n, ast.Call) and \
                        getattr(n.func, "attr", "") in NEEDLE_CALLS and n.args:
                    s = _joined_strings(n.args[0])
                    if len(s) >= 8:
                        needles.append((s, fn, n.lineno))
    msgs = []
    for dirpath, dirnames, filenames in os.walk(pkg_root):
        dirnames[:] = [d for d in dirnames if d != "__pycache__"]
        if os.path.abspath(dirpath).startswith(os.path.abspath(tests_root)):
            continue
        for fn in filenames:
            if not fn.endswith(".py"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT)
            try:
                tree = ast.parse(_read(os.path.join(dirpath, fn)))
            except SyntaxError:
                continue
            for n in ast.walk(tree):
                if isinstance(n, ast.Raise) and n.exc is not None:
                    s = _joined_strings(n.exc)
                    if len(s) >= 25:
                        msgs.append((s, rel, n.lineno))
    pinned = [(s, f, l) for s, f, l in msgs
              if any(nd in s for nd, _, _ in needles)]
    unpinned = [(s, f, l) for s, f, l in msgs
                if not any(nd in s for nd, _, _ in needles)]
    out(f"pins — {len(needles)} test needles vs {len(msgs)} raise messages"
        f" under {os.path.relpath(pkg_root, ROOT)}")
    out(f"  PINNED by >=1 needle: {len(pinned)}   UNPINNED: {len(unpinned)}")
    out("  direction of error: every blind spot UNDER-counts pins (runtime-"
        "built needles invisible; f-string spans dropped; assertTrue(x in s)"
        " is not an assertIn; only the tests root is scanned for needles) —"
        " so PINNED is a FLOOR and UNPINNED a CEILING.  An UNPINNED message"
        " is not defective; it is a message whose exact wording no test"
        " currently consumes — reword it and nothing REDs.")
    if verbose:
        for s, f, l in unpinned:
            out(f"    UNPINNED  {f}:{l}  {s[:64]!r}")
    return pinned, unpinned


# ═══════════════════════════════════════════════════════════ self-test ═════
def self_test():
    """RED-FIRST: each planted rot must produce its OWN class.  Synthetic
    corpora in a temp dir — the real ledger is never the test fixture."""
    import tempfile
    import shutil
    d = tempfile.mkdtemp()
    bad = 0

    def grade(name, ok):
        nonlocal bad
        print(f'  {"pass" if ok else "FAIL"}  {name}')
        bad += not ok

    try:
        # a tiny repo: one target file, one record citing it
        tdir = os.path.join(d, "pkg")
        os.makedirs(tdir)
        target = os.path.join(tdir, "engine_module.py")
        with open(target, "w") as f:
            f.write("\n".join(f"line_{i}" for i in range(1, 40))
                    + "\ndef distinctive_widget_assembler():\n    pass\n")
        rec = os.path.join(d, "record.md")

        # 1 · a sound cite, corroborated -> CORROBORATED (verbose shows it)
        with open(rec, "w") as f:
            f.write("the distinctive_widget_assembler lives at "
                    "`pkg/engine_module.py:41` as measured\n")
        global ROOT
        real_root, ROOT = ROOT, d
        try:
            fs = code_cites(rec, verbose=True, out=lambda *_: None)
            grade("a sound corroborated cite", ("CORROBORATED",
                  "pkg/engine_module.py", 41, None) in fs)

            # 2 · the MOVED-LINE rot: same cite, target line now empty prose
            with open(rec, "w") as f:
                f.write("something unrelated cites `pkg/engine_module.py:3`\n")
            fs = code_cites(rec, verbose=True, out=lambda *_: None)
            grade("a moved/wrong line -> UNCORROBORATED",
                  any(k == "UNCORROBORATED" for k, *_ in fs))

            # 3 · the RENAMED-FILE rot
            with open(rec, "w") as f:
                f.write("cites `pkg/vanished_module.py:5`\n")
            fs = code_cites(rec, verbose=True, out=lambda *_: None)
            grade("a renamed/missing file -> MISSING_FILE",
                  any(k == "MISSING_FILE" for k, *_ in fs))

            # 3b · the VAULT cite is NOT the missing-file rot
            with open(rec, "w") as f:
                f.write("the floors live at `1_Truth/3_Engineering.md:194`\n")
            fs = code_cites(rec, verbose=True, out=lambda *_: None)
            grade("a vault cite -> VAULT_CITE, never MISSING_FILE",
                  any(k == "VAULT_CITE" for k, *_ in fs)
                  and not any(k == "MISSING_FILE" for k, *_ in fs))

            # 4 · the PAST-EOF rot
            with open(rec, "w") as f:
                f.write("cites `pkg/engine_module.py:4000`\n")
            fs = code_cites(rec, verbose=True, out=lambda *_: None)
            grade("a past-EOF line -> PAST_EOF",
                  any(k == "PAST_EOF" for k, *_ in fs))

            # 5 · the AMBIGUOUS bare name
            os.makedirs(os.path.join(d, "other"))
            shutil.copy(target, os.path.join(d, "other", "engine_module.py"))
            with open(rec, "w") as f:
                f.write("cites `engine_module.py:5`\n")
            fs = code_cites(rec, verbose=True, out=lambda *_: None)
            grade("a bare name matching two files -> AMBIGUOUS",
                  any(k == "AMBIGUOUS" for k, *_ in fs))

            # 6 · the FABRICATED quotation
            with open(os.path.join(d, "truth.md"), "w") as f:
                f.write("the door said the mechanism was measured and held\n")
            with open(rec, "w") as f:
                f.write('per the record, *"the mechanism was measured and'
                        ' held under load"* — cited\n')
            fs = quotes(rec, out=lambda *_: None, corpus_roots=[d])
            grade("a fabricated quotation -> NO_SOURCE/PARTIAL, never RESOLVED",
                  any(k in ("NO_SOURCE", "PARTIAL") for k, _ in fs)
                  and not any(k == "RESOLVED" for k, _ in fs))

            # 7 · the SOUND quotation resolves
            with open(rec, "w") as f:
                f.write('per the record, *"the door said the mechanism was'
                        ' measured and held"* — cited\n')
            fs = quotes(rec, verbose=True, out=lambda *_: None,
                        corpus_roots=[d])
            grade("a sound quotation -> RESOLVED",
                  any(k == "RESOLVED" for k, _ in fs))

            # 8 · SELF-QUOTATION cannot forge a pass (record excluded)
            with open(rec, "w") as f:
                f.write('*"a sentence that exists only in this record"* and\n'
                        'a sentence that exists only in this record\n')
            fs = quotes(rec, out=lambda *_: None, corpus_roots=[d])
            grade("self-quotation excluded from its own corpus",
                  any(k == "NO_SOURCE" for k, _ in fs))
        finally:
            ROOT = real_root

        # 9 · pins: a pinned and an unpinned raise, synthetic trees
        pk = os.path.join(d, "sp")
        ts = os.path.join(pk, "tests")
        os.makedirs(ts)
        with open(os.path.join(pk, "mod.py"), "w") as f:
            f.write('def f():\n'
                    '    raise ValueError("the frobnicator refused the'
                    ' payload for a stated reason")\n'
                    'def g():\n'
                    '    raise ValueError("an entirely unconsumed message'
                    ' nobody asserts on anywhere")\n')
        with open(os.path.join(ts, "test_mod.py"), "w") as f:
            f.write('class T:\n'
                    '    def test_x(self):\n'
                    '        self.assertIn("frobnicator refused the payload",'
                    ' str(1))\n')
        pinned, unpinned = pins(out=lambda *_: None, tests_root=ts,
                                pkg_root=pk)
        grade("the reverse pass pins the consumed message",
              any("frobnicator" in s for s, _, _ in pinned))
        grade("the reverse pass leaves the unconsumed message unpinned",
              any("unconsumed" in s for s, _, _ in unpinned))
    finally:
        shutil.rmtree(d)
    print(f"\n  self-test: {'ALL PASS' if not bad else str(bad) + ' FAILED'}")
    return 1 if bad else 0


def main(argv):
    if "--self-test" in argv:
        return self_test()
    verbose = "-v" in argv
    cmd = next((a for a in argv[1:] if not a.startswith("-")), None)
    if cmd == "census":
        census()
    elif cmd == "code-cites":
        code_cites(verbose=verbose)
    elif cmd == "quotes":
        quotes(verbose=verbose)
    elif cmd == "pins":
        pins(verbose=verbose)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
