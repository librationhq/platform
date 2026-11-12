"""The write: the banner wrapped to the windows' 78 columns under the Now anchor of `fix_plan.md`, the entry
appended to `session/HANDOFF_LOG.md`, each an insertion only (catalogue §1.W), and the banner's opener rule
(catalogue T13) kept deterministically: a wrapped line never opens with a number or a markdown marker.
"""
import re
import textwrap
from pathlib import Path

from . import FIX_PLAN, LOG, NOW_ANCHOR, git, refuse
from .carry import guard, guard_name
from .manifest import QUOTED

BAD_OPENER = re.compile(r'^> ?([0-9]|[-*+]\s|#|>|\||```|~~~|"|=+\s*$|-+\s*$)')
GLUE = "\x00"
#: The words after which a number is an id, never a count: glued, never spelled (the hand's decision).
ID_WORDS = {"ruling", "rulings", "round", "rounds", "door", "doors", "entry", "entries", "migration", "migrations", "rule",
            "rules", "last", "as"}


# ---- the banner's wrap: the windows' fill, and a line never opens with a digit or a marker ---------
def fill(t) -> str:
    return textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ",
                         break_long_words=False, break_on_hyphens=False) + "\n\n"


ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
       "seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n: int) -> str:
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("-" + ONES[n % 10] if n % 10 else "")
    if n < 1000:
        return ONES[n // 100] + " hundred" + (" " + words(n % 100) if n % 100 else "")
    return words(n // 1000) + " thousand" + (" " + words(n % 1000) if n % 1000 else "")


def wrap_banner(text: str) -> str:
    """`fill`, then: where a line would open with a bare number under a thousand (a count), that number is
    spelled in words; where it would open with anything else the rule refuses (an id such as a door's number,
    a quotation's digit, a marker), the token is glued to the word before it. Repeated until no line breaks
    the rule; deterministic, and no quotation is altered."""
    t = " ".join(text.split())
    for _ in range(500):
        b = fill(t)
        lines = b.rstrip("\n").split("\n")
        off = 0
        for ln in lines:
            body = ln[2:]
            if len(ln) > 78:
                refuse(f"a banner token is longer than the wrap admits: {body[:60]!r}")
            if BAD_OPENER.match(ln):
                break
            off += len(body) + 1
        else:
            return b.replace(GLUE, " ")
        tok = re.match(r"\S+", t[off:]).group(0)
        inside = any(m.start() < off < m.end() for m in QUOTED.finditer(t.replace(GLUE, " ")))
        num = re.fullmatch(r"(\d{1,3}(?:,\d{3})*|\d+)([.,;:)]?)", tok)
        before = t[:off].replace(GLUE, " ").split()
        while before and (re.fullmatch(r"[\d,.;:()]+", before[-1]) or before[-1].lower() in ("and", "or", "to")):
            before.pop()                # a list of ids ("rulings 278, 279 and 282") takes its head word's kind
        prev = re.sub(r"[^a-z]", "", (before or [""])[-1].lower())
        nxt = t[off + len(tok):].lstrip(" " + GLUE)[:1]
        # an id: after an id word or a list of them ("main's last, 0130"; "as 32 ("), zero-led ("0132"), or one a
        # parenthesis names ("33 (MB-1 …)"); gluing never changes a word, so a doubtful number is glued, never spelled
        is_id = prev in ID_WORDS or num and num.group(1).startswith("0") or nxt == "("
        if num and not inside and not is_id and int(num.group(1).replace(",", "")) < 1000:
            # a count is spelled; an id (a ruling's, a round's, a door's, an entry's, a migration's) is glued
            t = t[:off] + words(int(num.group(1).replace(",", ""))) + num.group(2) + t[off + len(tok):]
        elif off and t[off - 1] == " ":
            t = t[:off - 1] + GLUE + t[off:]
        else:
            refuse(f"the banner's line cannot be kept from opening with {tok[:20]!r}")
    refuse("the banner's wrap did not settle")


# ---- the write: the banner under the Now anchor, the entry at the log's end (catalogue §1.W) ------
def write(c, d, banner: str, ent: str, pii) -> dict:
    d = Path(d)
    s = (d / FIX_PLAN).read_text(encoding="utf-8")
    if s.count(NOW_ANCHOR) != 1:
        refuse("the Now anchor does not stand exactly once in fix_plan.md")
    head = banner.split(".**")[0]
    if head in s.replace("\n> ", " "):
        refuse("the banner is already present in fix_plan.md")
    if not re.match(r"^\*\*⟢ \d{4}-\d{2}-\d{2} · [^*]+\(.+\)\.\*\*", banner):
        refuse("the banner's head is not **⟢ <date> · <TITLE> (<ID>).**")
    if re.search(r"__[A-Z0-9_]+__", banner + ent) and c.real:
        refuse("a placeholder is left in the banner or the entry")
    b = wrap_banner(banner)
    i = s.index(NOW_ANCHOR) + len(NOW_ANCHOR)
    new = s[:i] + b + s[i:]
    if new.replace(b, "", 1) != s or new.count(NOW_ANCHOR) != 1:
        refuse("the banner would not be an insertion only")
    L = entry_fits(d, ent)
    b_ = b + "".join(q + "\n" for q in vars(c).get("banner_whole", ()))   # each heading texts.WIDE stands for, whole
    if "@" in b_:
        refuse("an at-sign in the banner or the entry")
    if pii(b_) or pii(ent):
        refuse("the person-data guard finds a kind in the banner or the entry")
    guard_name(b_ + ent, "the banner or the entry")
    (d / FIX_PLAN).write_text(new, encoding="utf-8")
    (d / LOG).write_text(L + ent, encoding="utf-8")
    dels = sum(int(x.split("\t")[1]) for x in git(d, "diff", "--numstat", "--", FIX_PLAN, LOG).split("\n") if x)
    if dels:
        refuse("a line was removed; discard the clone's edits")
    want = sorted([f"{x[0]}  {x[1]}" for x in (ln.split("\t") for ln in git(d, "diff", "--cached", "--name-status",
                   "--no-renames", "HEAD").split("\n") if ln)] + [" M fix_plan.md", " M session/HANDOFF_LOG.md"])
    got = sorted(git(d, "status", "--porcelain", "--no-renames", "--untracked-files=all").rstrip("\n").split("\n"))
    if got != want:
        refuse(f"the residue is not the staged files and the two edits: extra {sorted(set(got) - set(want))[:3]}, "
               f"missing {sorted(set(want) - set(got))[:3]}")
    return {"lines": len(b.rstrip("\n").split("\n")), "at": s[:i].count("\n") + 1, "log_after": L.count("\n"),
            "longest": max(map(len, b.rstrip("\n").split("\n"))), "wrapped": b}


def entry_fits(d, ent: str) -> str:
    """The log as it stands, once the entry is shown to append to it whole (catalogue W3, W4, J6)."""
    L = (Path(d) / LOG).read_text(encoding="utf-8")
    if not (L.endswith("\n") and ent.startswith("\n## ") and ent.count("\n") == 6):
        refuse("the entry is not six lines appended after a blank line")
    if ent.split("\n")[1] in L.split("\n"):
        refuse("the entry is already in the log")
    if "@" in ent:
        refuse("an at-sign in the banner or the entry")
    return L


def append_entry(c, d, ent: str) -> None:
    """The records entry, appended once the tree's carry.guard has read it (its person-data guard, the attribution
    address set aside, its receipt and digest-claim shapes and the account name; door 7013's A7), as the carried files
    are read; the code entry and the banner are read by the person-data guard and the account-name test before their
    write. Every records entry passes here, before its write."""
    L = entry_fits(d, ent)
    guard(c, d, [], {LOG: ent})
    (Path(d) / LOG).write_text(L + ent, encoding="utf-8")
