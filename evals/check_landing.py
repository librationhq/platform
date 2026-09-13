#!/usr/bin/env python3
"""check_landing.py — THE DETERMINISTIC LANDING CHECKER (ruling 16 of 2026-09-12).

WHY THIS FILE EXISTS, in the founder's own selected words (ruling 16,
`exchange/RULINGS_2026-09-12.md`): *"A script in CI enforces the mechanical
invariants the door was actually reliable at: no sealed path touched,
append-only files really append-only, trailers present, every digest a text
claims matches the file it names, the person-data guard clean. Free, instant,
deterministic, and it works when your subscription does not. The AI read stays
advisory for the judgment a script cannot make."*

Those five are the five checks below, in that order, and nothing else is here.
A judgment a script cannot make belongs to `tools/door.py`, which is a reader
whose findings are evidence — not a gate (ruling 12 retired the veto).

  python3 evals/check_landing.py --base <sha> --head <sha>

  exit 0  every check clean
  exit 1  REFUSED — at least one check found a defect
  exit 2  COULD NOT RUN — fail closed; a checker that cannot read its subject
          says so and never prints a clean bill.

FAIL CLOSED IS THE WHOLE DISPOSITION. Every unreadable input, every raised
exception, every `git` that does not answer is exit 2. The one deliberate
exception is a digest claim naming a path that does not exist at head: that is
reported NOT CHECKABLE by name and does not refuse, because landed reports
legitimately carry digests of files outside this repository (the campaign
directory's own build trees), and refusing those would red history that was
lawful when it landed.

THE SINGLE DEFINITION, NEVER A SECOND COPY. The sealed set and the never-open
prefixes are read from `tools/session.py`'s `SEALED`, `NEVER_OPEN` and
`NEVER_OPEN_SUBSTR` — the constants §2.1 and §2.2 of `exchange/THE_HANDOFF.md`
describe. A list re-typed here would be a mirror, and a mirror cannot refuse:
that is the lesson `evals/check_pins.py` records about its own §22 relation,
which moved both sides of its own comparison and printed green five times.

WHY THE TRAILER RULE HAS AN EPOCH, said plainly because a date constant in a
checker looks like a loophole. `Landing-Basis` is introduced BY the landing
that introduces this file; no commit before it can carry one. A checker that
demanded it of all history would red every commit in the repository, which is
the one thing ruling 16's script may never do. So the trailer check applies to
commits authored on or after BASIS_EPOCH and exempts everything before it. The
exemption is a fact about the calendar, not about the commit: it cannot be
claimed, set, or widened by anything in a pull request.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# THIS PROGRAM DOES NOT WRITE INTO THE TREE IT IS MEASURING. `load()` imports
# `tools/session.py` and `packages/spine/pii.py` by path, and an ordinary import
# leaves a `__pycache__/*.pyc` beside each. `.gitignore` hides those, so the
# landing control's binding never sees them and this is hygiene rather than a
# defect — but the campaign has been bitten by exactly this shape once already,
# when loading the person-data guard wrote an artefact into the repository being
# screened and refused the very next pause by name, invisible for the same
# reason. A checker that disturbs its own subject is one measurement away from
# explaining an anomaly it caused.
sys.dont_write_bytecode = True

#: The declaration ruling 13 of 2026-09-12 made the thing that replaces the
#: door's approving review. It is a GIT TRAILER — a key in the commit's last
#: paragraph — because `git interpret-trailers --parse` is the parser, and a
#: declaration git cannot parse is not machine-checkable. Measured on the five
#: commits landed before this one: that parser returned exactly ONE trailer on
#: each (`Co-authored-by:`), because `Claude-Session:` sat above a blank line
#: and fell outside git's trailer block.
BASIS_TRAILER = "landing-basis"

#: Optional. Names extra paths this landing declares append-only, beyond the
#: two every landing carries. Comma-separated.
APPEND_ONLY_TRAILER = "landing-append-only"

#: Append-only for every landing, on §2.3 of `exchange/THE_HANDOFF.md` and
#: §4.7's first check. Not a declaration — a standing fact about these two.
ALWAYS_APPEND_ONLY = ("fix_plan.md", "session/HANDOFF_LOG.md")

#: The day the declaration begins. See the module docstring.
BASIS_EPOCH = "2026-09-13"

#: The two lawful bases, and the whole vocabulary. `founder <date>` is his live
#: word with the date he gave it; `unattended` is the hand acting under ruling
#: 19 of 2026-09-13. Free text may follow either; the prefix is what is parsed.
BASIS_FORMS = re.compile(r"^(founder \d{4}-\d{2}-\d{2}|unattended)(\s|$)")

#: A session trailer by SHAPE, not by name: `Claude-Session`, `Codex-Session`.
#: §4.9 of `exchange/THE_HANDOFF.md`: *"Codex runs carry Codex's own
#: attribution; keep the shape, change the name."*
SESSION_TRAILER = re.compile(r"^[a-z0-9]+-session$")

ATTRIBUTION_TRAILER = "co-authored-by"

#: `<sha256>  <path>` — `shasum -a 256`'s own output line, which is the one
#: digest shape that names the file it measures unambiguously.
#: ponytail: this one shape only. A bare `sha256 <hex>` names no file and
#: cannot be checked at all; the shell idiom `shasum -a 256 F | cut -c1-16`
#: names one but is a script, not a claim. Add a pattern here if a landed text
#: ever starts claiming digests in a second shape.
DIGEST_CLAIM = re.compile(r"^\+([0-9a-f]{64})  (\S+)$")


class CannotRun(Exception):
    """The checker could not read its subject. Always exit 2, never exit 0."""


def git(*args: str) -> str:
    p = subprocess.run(["git", "-C", REPO, *args], capture_output=True, text=True)
    if p.returncode != 0:
        raise CannotRun("git %s exited %d: %s"
                        % (" ".join(args), p.returncode, p.stderr.strip()[:300]))
    return p.stdout


def load(path: str, name: str):
    """Load a repository module BY PATH, the way `tools/session.py` loads the
    person-data guard: the file in this tree is the definition, never whatever
    an installed package of the same name happens to be."""
    full = os.path.join(REPO, path)
    if not os.path.exists(full):
        raise CannotRun("%s is missing; this checker reads its definitions from "
                        "the tree and will not guess them" % path)
    try:
        spec = importlib.util.spec_from_file_location(name, full)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    except Exception as exc:                                  # noqa: BLE001
        raise CannotRun("%s would not load (%s: %s)" % (path, type(exc).__name__, exc))
    return mod


def trailers(sha: str) -> list[tuple[str, str]]:
    """Every trailer of `sha`'s message AS GIT PARSES IT — which is the only
    reading that matters, and is not the same as "a line that looks like one"."""
    body = git("log", "-1", "--format=%B", sha)
    p = subprocess.run(["git", "-C", REPO, "interpret-trailers", "--parse"],
                       input=body, capture_output=True, text=True)
    if p.returncode != 0:
        raise CannotRun("interpret-trailers exited %d on %s" % (p.returncode, sha[:12]))
    out = []
    for line in p.stdout.splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            out.append((k.strip().lower(), v.strip()))
    return out


# ── 1 · no sealed path touched ───────────────────────────────────────────────

def check_sealed(paths: list[str], session, commits: list[dict],
                 pre_epoch: bool) -> tuple[bool, list[str]]:
    """The founder's hand only. His by seal (§2.1), and his in the stronger
    sense (§2.2) — the lanes a machine may name but never open.

    WHAT DECIDES A SEALED PATH IS THE DECLARATION, and this was got wrong once
    before it was got right. The first draft of this check refused ANY touch of
    a sealed path, and driving it against the five commits landed before it
    REFUSED `6bcfb75`, which moved the sealed `AGENTS.md` under the founder's
    own ruling 2 of 2026-09-12 (*"This is his word for the edit to the sealed
    `AGENTS.md` and its mirror"*). A check that refuses a landing he ordered is
    not enforcing his seal, it is contradicting him.

    So the rule is ruling 13's own architecture, applied where it already
    belongs: a sealed path moves when the landing declares HIS word, dated, and
    never under `unattended`. That bounds ruling 19 of 2026-09-13's standing authority exactly
    where it should be bounded — an unattended hand may land corrections and
    mechanical fixes, and may never move a file he sealed. Seven of the twelve
    carry no content hash at all, so the declaration is the only machine-
    checkable gate they have.

    Before the epoch no commit could carry a declaration, so a sealed touch is
    reported NOT CHECKABLE and does not refuse — the same disposition as a
    digest naming a path that is not in the tree.
    """
    # A C-QUOTED PATH IS NOT A PATH, AND IT NEVER REACHES THE WALL AS ONE.
    # `run()` derives paths with `-z`, which never quotes, so this cannot fire
    # from the one caller there is. It exists because of what it guards: a
    # quoted name begins `"`, which sits exactly where `/sheets/` needs its
    # leading slash, so the lane test below would PASS a path into the
    # founder's own lanes — measured at function level by a code door. If a
    # future caller ever loses the `-z`, this refuses instead of waving it
    # through, which is the disposition every other branch here takes.
    quoted = sorted(p for p in paths if p.startswith('"'))
    if quoted:
        return False, ["• sealed set: ✗ REFUSED — %d path(s) arrived C-QUOTED, which "
                       "means a caller derived them without `-z`:" % len(quoted)]\
                      + ["  ✗ %s" % p for p in quoted]\
                      + ["  A quoted name matches nothing as a pathspec and defeats "
                         "the §2.2 lane test. Fix the derivation, never this check."]
    sealed = sorted(p for p in paths if p in set(session.SEALED))
    # SUBSTRING, AT ANY DEPTH, which is what the constants mean: `/sheets/`
    # matches `sheets/x.md` and `a/sheets/x.md` alike once the path is given a
    # leading slash, and `/crucible/ANSWERS` matches `crucible/ANSWERS_x.md`
    # because it is deliberately not slash-terminated.
    lanes = sorted(p for p in paths
                   if any(w in "/" + p for w in session.NEVER_OPEN)
                   or any(s in p for s in session.NEVER_OPEN_SUBSTR))
    if not sealed and not lanes:
        return True, ["• sealed set: ✓ none of the %d sealed paths touched, no "
                      "never-open lane touched" % len(session.SEALED)]
    out = []
    # A NEVER-OPEN LANE HAS NO LAWFUL MOTION BY A MACHINE, declared or not.
    # §2.2 is "do not even read", which no basis can license, so this half
    # refuses unconditionally and is not reached by the epoch exemption.
    for p in lanes:
        out.append("  ✗ HIS LANE, NEVER OPENED (§2.2): %s" % p)
    if lanes:
        out.insert(0, "• sealed set: ✗ REFUSED")
        return False, out

    if pre_epoch:
        for p in sealed:
            out.append("  · %s — sealed, touched before the %s epoch: NOT "
                       "CHECKABLE (no declaration existed to read)" % (p, BASIS_EPOCH))
        out.insert(0, "• sealed set: ✓ %d sealed path(s) touched, none checkable"
                      % len(sealed))
        return True, out

    # PER COMMIT, NEVER A POOLED LIST. `bases` collected only the values that
    # EXIST, so a commit carrying no declaration at all contributed nothing and
    # a range of {declared-founder, undeclared} read as "every commit declares".
    # A code door drove exactly that: check 1 printed its ✓ sentence while it
    # was false of the range, and only check 3's refusal of the undeclared
    # commit made the program exit 1. The hole was closed by COMPOSITION and
    # not by the check that reported on it, which is an accident and not a
    # design. Asked per commit, the sentence is true whenever it is printed.
    his = [next((v for k, v in c["trailers"]
                 if k == BASIS_TRAILER and v.startswith("founder ")), None)
           for c in commits]
    if commits and all(his):
        out.append("  · declared under his word: %s" % "; ".join(sorted(set(his))[:3]))
        for p in sealed:
            out.append("  · %s — sealed, moving under that declaration (§2.1)" % p)
        out.insert(0, "• sealed set: ✓ %d sealed path(s) touched, every commit in "
                      "range declares the founder's own dated word" % len(sealed))
        return True, out

    for p in sealed:
        out.append("  ✗ SEALED, THE FOUNDER'S HAND ONLY (§2.1): %s" % p)
    out.insert(0, "• sealed set: ✗ REFUSED")
    out.append("  A sealed path moves only when the landing declares HIS word:")
    out.append("  `%s: founder <YYYY-MM-DD> …` on every commit in the range."
               % BASIS_TRAILER.title())
    out.append("  `unattended` is not a basis for a sealed path — ruling 19 of")
    out.append("  2026-09-13 grants corrections and mechanical fixes, not the seal.")
    out.append("  For the five §22 blocks he also re-pins evals/check_pins.py in")
    out.append("  the SAME ACT; editing a block without re-sealing is the fork")
    out.append("  that pin exists to refuse.")
    return False, out


# ── 2 · declared append-only files really are ────────────────────────────────

def check_append_only(base: str, head: str, declared: list[str]) -> tuple[bool, list[str]]:
    """Zero deletions — which is exactly §4.7's *"zero deletions, every base
    line present in order"*: a diff that removes no line cannot have reordered
    or rewritten one either, because a rewrite is a deletion plus an add."""
    want = sorted(set(ALWAYS_APPEND_ONLY) | set(declared))
    out, ok = [], True
    for path in want:
        stat = git("diff", "--no-renames", "--numstat", base, head, "--", path).strip()
        if not stat:
            out.append("  · %s untouched" % path)
            continue
        added, removed = stat.split("\t")[0], stat.split("\t")[1]
        if removed == "0":
            out.append("  · %s +%s -0" % (path, added))
            continue
        ok = False
        out.append("  ✗ %s REMOVED %s line(s) — it is append-only" % (path, removed))
    out.insert(0, "• append-only: %s %d path(s) (%d standing, %d declared by "
                  "this landing's %s trailer)"
                  % ("✓" if ok else "✗ REFUSED", len(want), len(ALWAYS_APPEND_ONLY),
                     len(set(declared) - set(ALWAYS_APPEND_ONLY)), APPEND_ONLY_TRAILER))
    return ok, out


# ── 3 · the trailers present as git parses them ──────────────────────────────

def check_trailers(commits: list[dict]) -> tuple[bool, list[str]]:
    out, ok = [], []
    for c in commits:
        date, short = c["date"], c["sha"][:7]
        if date < BASIS_EPOCH:
            out.append("  · %s authored %s, before the %s epoch — exempt"
                       % (short, date, BASIS_EPOCH))
            ok.append(True)
            continue
        parsed = c["trailers"]
        keys = [k for k, _ in parsed]
        bad = []
        basis = [v for k, v in parsed if k == BASIS_TRAILER]
        if not basis:
            bad.append("no %s trailer — git parsed %d trailer(s): %s"
                       % (BASIS_TRAILER, len(parsed), ", ".join(keys) or "none"))
        elif not BASIS_FORMS.match(basis[0]):
            bad.append("%s is %r — it must begin `founder <YYYY-MM-DD>` (his live "
                       "word, dated) or `unattended` (ruling 19 of 2026-09-13)"
                       % (BASIS_TRAILER, basis[0][:80]))
        if not any(SESSION_TRAILER.match(k) for k in keys):
            bad.append("no <hand>-Session trailer (§4.9)")
        if ATTRIBUTION_TRAILER not in keys:
            bad.append("no %s trailer (§4.9)" % ATTRIBUTION_TRAILER)
        if bad:
            ok.append(False)
            out.append("  ✗ %s (%s):" % (short, date))
            out += ["      %s" % b for b in bad]
        else:
            ok.append(True)
            out.append("  · %s declares: %s" % (short, basis[0][:70]))
    good = all(ok)
    out.insert(0, "• trailers: %s %d commit(s), parsed by `git interpret-trailers "
                  "--parse`" % ("✓" if good else "✗ REFUSED", len(commits)))
    if not good:
        out.append("  A TRAILER IS A KEY IN THE COMMIT MESSAGE'S LAST PARAGRAPH.")
        out.append("  A blank line above a key puts it OUTSIDE the trailer block and")
        out.append("  git does not parse it. Keep the declaration, the session and")
        out.append("  the attribution CONTIGUOUS, with no blank line between them.")
    return good, out


# ── 4 · every digest a landed text claims matches the file it names ──────────

def check_digests(diff: str, head: str) -> tuple[bool, list[str]]:
    claims, out, ok = [], [], True
    for line in diff.splitlines():
        m = DIGEST_CLAIM.match(line)
        if m:
            claims.append((m.group(1), m.group(2)))
    # -z, for the reason at `run()`: `--name-only` C-quotes a path carrying a
    # non-ASCII byte, a quote, a backslash, a newline or a tab, and a quoted
    # name never matches the path it names.
    tracked = {p for p in git("ls-tree", "-r", "--name-only", "-z", head).split("\0") if p}
    checked = 0
    for want, path in claims:
        if path not in tracked:
            out.append("  · %s  %s — NOT CHECKABLE (no such path at head)"
                       % (want[:16], path))
            continue
        checked += 1
        blob = subprocess.run(["git", "-C", REPO, "show", "%s:%s" % (head, path)],
                              capture_output=True)
        if blob.returncode != 0:
            raise CannotRun("could not read %s at %s" % (path, head[:12]))
        got = hashlib.sha256(blob.stdout).hexdigest()
        if got == want:
            out.append("  · %s  %s ✓" % (want[:16], path))
        else:
            ok = False
            out.append("  ✗ %s CLAIMS %s BUT IS %s" % (path, want, got))
    out.insert(0, "• digests: %s %d claim(s) added, %d checkable against the tree"
                  % ("✓" if ok else "✗ REFUSED", len(claims), checked))
    return ok, out


# ── 5 · the repository's own person-data guard, over the added lines ─────────

#: The repo-wide static scan's own exemption table, read from the file that
#: owns it rather than retyped. Each row is (path prefix, exact value): under
#: that prefix, that one value is not a finding. Read soft — if the file cannot
#: be read this returns no exemptions, which is STRICTER, never looser.
REGISTER_GUARD = "packages/spine/tests/test_fictional_register.py"


def exemptions() -> tuple[list, str]:
    try:
        mod = load(REGISTER_GUARD, "_landing_register")
        rows = [(p, v.decode() if isinstance(v, bytes) else v)
                for p, v in getattr(mod, "_COMMIT_TRAILER", ())]
        return rows, "%d row(s) from %s" % (len(rows), REGISTER_GUARD)
    except Exception:                                         # noqa: BLE001
        return [], "NONE — %s unreadable; scanning without exemptions, which is stricter" % REGISTER_GUARD


def added_lines(base: str, head: str, path: str) -> list[str]:
    """The lines this range ADDS to `path` — asked of git, one path at a time.

    THE PATH COMES FROM GIT, NEVER FROM THE DIFF'S TEXT, and that is the whole
    point of doing it this way. An earlier version parsed one combined diff and
    took each file's name from its `+++ b/<path>` header. A code door defeated
    it: an added line whose own CONTENT begins `++ b/<path>` renders as
    `+++ b/<path>` once the diff's own `+` is prefixed, was consumed as a
    header, and re-attributed every following added line to a path of the
    attacker's choosing — `evidence/…`, which is exactly the prefix the one
    exemption below is scoped to. The forged commit passed; the same value
    without the forged line refused.

    A checker whose purpose is to be trustworthy cannot be steered by the
    content it is reading. So the path is now git's answer to a question about
    that path, and nothing inside the diff can change which file a line is
    attributed to.

    ponytail: one `git diff` per changed path rather than a parser. Splitting
    at the first `@@` drops the header block whole, so a `+++`-shaped line in
    the CONTENT is scanned as content — which is both safer and more correct
    than the special-case it replaces.
    """
    out = git("diff", "--no-renames", base, head, "--", path)
    _, sep, body = out.partition("\n@@")
    if not sep:
        return []
    return [ln[1:] for ln in ("@@" + body).splitlines() if ln.startswith("+")]


def check_person_data(base: str, head: str, paths: list[str], pii,
                      exempt: list, note: str) -> tuple[bool, list[str]]:
    """THE REPOSITORY'S OWN GUARD, never a regex written here. `pii.py` is the
    single definition the repo-wide source scan and the runtime prompt guard
    both read; a second register in this file would be a second answer.

    AND THE REPOSITORY'S OWN EXEMPTION, for the same reason. The static scan
    exempts one address under one prefix — the commit trailer quoted inside a
    door report under `evidence/`. Without that row this check refuses every
    lawful evidence landing, since a records door's report quotes the commit it
    judged. With any wider row it stops seeing a real address. So it is read
    from the file that owns it and applied per path, exactly as that file does.
    """
    total, found, seen = 0, {}, 0
    for path in sorted(paths):
        lines = added_lines(base, head, path)
        if not lines:
            continue
        seen += 1
        total += len(lines)
        text = "\n".join(lines)
        for prefix, value in exempt:
            if path.startswith(prefix):
                text = text.replace(value, "")
        kinds = pii.non_fictional_pii(text)
        if kinds:
            found[path] = kinds
    if not found:
        return True, ["• person-data: ✓ clean over %d added line(s) in %d file(s) "
                      "(packages/spine/pii.py; exemptions: %s)"
                      % (total, seen, note)]
    # VALUE-FREE BY CONSTRUCTION: `non_fictional_pii` returns KINDS, never the
    # span, and this report is posted publicly on a pull request. The PATH is
    # named because a hand cannot cure what it cannot find.
    out = ["• person-data: ✗ REFUSED — the guard found person-data in %d file(s). "
           "THE VALUES ARE NOT PRINTED, here or anywhere." % len(found)]
    for path, kinds in sorted(found.items()):
        out.append("  ✗ %s: %s" % (path, ", ".join(kinds)))
    out.append("  Find them locally against packages/spine/pii.py; do not paste one")
    out.append("  into a report, a commit message, or a pull request body.")
    return False, out


def read_commits(base: str, head: str) -> list[dict]:
    """Every commit in the range, with its date and its trailers, read ONCE.
    Three of the five checks ask about the same messages; reading them once is
    why this program is measured in tenths of a second."""
    out = []
    for sha in git("rev-list", "%s..%s" % (base, head)).splitlines():
        if not sha:
            continue
        out.append({
            "sha": sha,
            "date": git("log", "-1", "--format=%ad", "--date=format:%Y-%m-%d", sha).strip(),
            "trailers": trailers(sha),
        })
    return out


def run(base: str, head: str) -> int:
    session = load("tools/session.py", "_landing_session")
    pii = load("packages/spine/pii.py", "_landing_pii")
    # -z IS LOAD-BEARING, AND EVERY CHECK BELOW DEPENDS ON IT. Without it git
    # C-QUOTES any path carrying a non-ASCII byte, a quote, a backslash, a
    # newline or a tab (`core.quotePath` defaults true) — `exchange/naïve.md`
    # arrives as `"exchange/na\303\257ve.md"`, quotes and all. A code door drove
    # what that costs: the quoted string matches NOTHING when fed back as a
    # pathspec, so `added_lines` returned 0 lines and four probes carrying real
    # person-data exited 0 with `0 added line(s) in 0 file(s)`; and in
    # `check_sealed` the leading `"` sits exactly where `/sheets/` needs its
    # slash, so `"sheets/…"` and `"exchange/founder-lane/…"` walked through the
    # §2.2 lane wall while check 1 printed its ✓.
    #
    # `-z` never quotes. One derivation feeds all three checks — the lane wall,
    # the person-data scan and the digest lookup — so this closes all three.
    # `--no-renames` IS LOAD-BEARING TOO, AND IT IS THE SAME LINE. Rename
    # detection is ON by default, so a MOVED file is reported under its NEW name
    # only. A code door drove what that costs on the check this program exists
    # for: `git mv` of AGENTS.md, .gitignore, Dockerfile and evals/run_evals.py
    # each exited 0 printing `✓ none of the 12 sealed paths touched` — an
    # AFFIRMATIVE CLEARANCE for the exact act check 1 refuses. (A pure `git rm`
    # was always refused, so deletion was caught and moving was not.) With the
    # flag, git reports the old path as a deletion and the new one as an
    # addition, so the sealed name is in `paths` and check 1 refuses.
    #
    # Every other `git diff` in this file carries it too, so the whole program
    # reads ONE SHAPE OF HISTORY. That is consistency, and nothing more: a code
    # door drove whether the other checks needed it and they did not. A pathspec
    # on the new name stops git pairing it with the old, so `git diff --
    # <newname>` on a pure rename OVER-reports rather than under-reports it —
    # on this repository's own `Dockerfile` (123 lines), a `git mv` then
    # `git diff --numstat HEAD~1 HEAD -- moved_Dockerfile` returns `123  0`,
    # the whole file counted as added, against an `R100` in `--name-status`. And
    # with the flag stripped from all four sites, rename+person-data,
    # rename+digest-claim and a pure rename of a file already holding
    # person-data all still exit 1: behaviour is unaffected either way, because
    # `added_lines` returns `[]` for the shapes that report nothing.
    #
    # NO COUNT HERE, DELIBERATELY — the sentence above is directional, not
    # numeric. Two earlier drafts carried a count and both were false: the first
    # said such a diff yields no added lines, the second said it never yields 0.
    # The counterexamples, derived with `--numstat` per the rule below: an empty
    # file returns `0  0`, and a BINARY file returns `-  -` — git declines to
    # count lines for it at all — both `R100` in `--name-status`. That `-` is
    # the cleaner demonstration: a pathspec on the new name is not a
    # line-counting instrument, and git says so itself rather than answering
    # zero. A sentence on its third draft is a sentence to strip a claim from,
    # not to refine again.
    #
    # AND THE FOURTH DRAFT WAS FALSE TOO, WHICH IS WHERE THIS RULE COMES FROM:
    # NO NUMBER IN THIS PROGRAM'S OWN DOCUMENTATION MAY BE DERIVED BY GREPPING
    # DIFF TEXT. That draft cited `… | grep -c '^+'` = 124 for the same file,
    # which is 123 content lines plus the `+++ b/…` header counted as content.
    # Read that beside E13, the first defeat this checker suffered: a forged
    # `++ b/…` CONTENT line consumed as a HEADER. Same confusion, opposite
    # direction, and in the very sentence documenting the cure for it. The diff
    # text is the thing this program refuses to trust, so it is the thing this
    # program must not measure with. The instruments are `--numstat`,
    # `--name-status` and `ls-tree`: git's own answers, needing no parsing.
    paths = [p for p in git("diff", "--no-renames", "--name-only", "-z",
                            base, head).split("\0") if p]
    commits = read_commits(base, head)
    diff = git("diff", "--no-renames", base, head)

    pre_epoch = bool(commits) and all(c["date"] < BASIS_EPOCH for c in commits)
    declared = [p.strip() for c in commits for k, v in c["trailers"]
                if k == APPEND_ONLY_TRAILER for p in v.split(",") if p.strip()]

    print("check_landing: base %s  head %s  %d commit(s)  %d path(s)"
          % (base[:12], head[:12], len(commits), len(paths)))
    results = [
        check_sealed(paths, session, commits, pre_epoch),
        check_append_only(base, head, declared),
        check_trailers(commits),
        check_digests(diff, head),
        check_person_data(base, head, paths, pii, *exemptions()),
    ]
    for ok, lines in results:
        for line in lines:
            print(line)
    refused = [i for i, (ok, _) in enumerate(results, 1) if not ok]
    if refused:
        print("\ncheck_landing: ✗ REFUSED — check(s) %s"
              % ", ".join(str(i) for i in refused))
        return 1
    print("\ncheck_landing: ✓ all five checks clean")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="check_landing.py",
                                description=__doc__.split("\n")[0])
    p.add_argument("--base", required=True, help="the sha the landing was scoped against")
    p.add_argument("--head", required=True, help="the head sha of the pull request")
    args = p.parse_args(argv)
    try:
        return run(args.base, args.head)
    except CannotRun as exc:
        print("check_landing: ✗ COULD NOT RUN — %s" % exc, file=sys.stderr)
        print("  Fail closed: this is NOT a clean bill.", file=sys.stderr)
        return 2
    except Exception as exc:                                  # noqa: BLE001
        print("check_landing: ✗ COULD NOT RUN — %s: %s"
              % (type(exc).__name__, exc), file=sys.stderr)
        print("  Fail closed: this is NOT a clean bill.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
