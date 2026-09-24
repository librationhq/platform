#!/usr/bin/env python3
"""Act 10: the §22 workflow re-seal (ruling 93 of 2026-09-24), drafted for the founder's own hand.

It applies the preparation of 2026-09-14 to a clean checkout of origin/main: the D10 evidence
candidate's workflow hunk (`.github/workflows/ai-code-gates.yml`: the `gates` job, the six
oracle shards, gains Node 22 and `npm ci` in `web/`) and the two-file supplement
(`3_Engineering.md`: the §22 workflow block and the §18 registry row; `evals/check_pins.py`:
the two seal constants and the seal's history). It then rewrites the supplement's "PROPOSAL,
NOT ENACTED" labels as a DRAFT of his enactment record (prose only; he edits every word),
runs the seal tests, the pin check and the oracle's drift and Card guards, and prints the
manifest and the seal beside derivation.json's. Nothing here enacts anything; his commit does.

RUN IT FIRST (step 0), before step 1's record copy, apply_drafts.py, his edits and
reseat_pins.py:
- the supplement's anchors are main's own bytes: the workflow block and the §18 row in
  3_Engineering.md, and the manifest line, the seal and the history's closing law line in
  evals/check_pins.py. On the untouched tree its hunks reproduce the two reviewed candidate
  files byte for byte (derivation.json `outputs`), and those are the bytes the two doors read;
- apply_drafts.py touches none of these anchors (its one 3_Engineering.md edit is §22's
  bootstrap sentence, outside every block) and tolerates exactly this act's three files;
- reseat_pins.py later rewrites only VISION_SHA256 and CONTRACT_SHA256 by regex (and
  tools/session.py's prefix), then records evals/check_pins.py's post-act sha256 in D-078.
  So the order composes, and that binding covers this act's seal constants.

It refuses on a dirty tree, off the worktree's top level, on a pinned input whose sha256 is
not derivation.json's, or on any anchor not found exactly once. Every anchor, the manifest and
the seal (computed by the tree's own extractor, `section22_manifest()` in evals/check_pins.py)
are verified before the first byte is written. It touches exactly three files.
"""
from __future__ import annotations
import ast, hashlib, importlib.util, json, os, pathlib, re, subprocess, sys, tempfile

sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
PREP = HERE.parent / "wording-enactment-2026-09-14"
ROOT = pathlib.Path.cwd()
CANON, CHECKER, WORKFLOW = "3_Engineering.md", "evals/check_pins.py", ".github/workflows/ai-code-gates.yml"
ROW = "- **§22 executable manifest —"   # the one §18 line test_section22_seal.py's T9 reads
LAW = "# A §22 change re-seals by his hand, in the same act, or it is a fork.\n"
RESTORE = f"git checkout -- {CANON} {CHECKER} {WORKFLOW}"


def sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def die(msg): print("REFUSED:", msg); sys.exit(2)
def git(*a): return subprocess.run(["git", *a], capture_output=True, text=True)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod


def hunks(patch: str, path: str) -> list[tuple[str, str]]:
    """(old, new) per hunk that a unified diff carries for `path`: context and '-' lines, context and '+' lines."""
    lines, out = patch.splitlines(keepends=True), []
    for i, line in enumerate(lines):
        if line == f"--- a/{path}\n" and lines[i + 1] == f"+++ b/{path}\n":
            i += 2
            while i < len(lines) and lines[i].startswith("@@ "):
                m = re.match(r"@@ -\d+(?:,(\d+))? \+\d+(?:,(\d+))? @@", lines[i])
                n_old, n_new, old, new, i = int(m[1] or 1), int(m[2] or 1), [], [], i + 1
                while len(old) < n_old or len(new) < n_new:
                    tag, body = lines[i][0], lines[i][1:]
                    if tag in " -": old.append(body)
                    if tag in " +": new.append(body)
                    i += 1
                out.append(("".join(old), "".join(new)))
            return out
    return out


def blocks(manifest: str) -> dict[str, str]:
    return {ln.split("  ", 1)[1]: ln.split("  ", 1)[0] for ln in manifest.splitlines()}


def card(text: str) -> str:
    return text.split("<!-- CARD:BEGIN -->")[1].split("<!-- CARD:END -->")[0]


def without_seal_constants(source: str) -> str:
    tree = ast.parse(source)
    tree.body = [n for n in tree.body if not (isinstance(n, ast.Assign) and any(
        isinstance(t, ast.Name) and t.id in {"CANON_SECTION22_MANIFEST", "CANON_SECTION22_SHA256"} for t in n.targets))]
    return ast.dump(tree, include_attributes=False)


# ── the tree ──────────────────────────────────────────────────────────────────────────────
top = git("rev-parse", "--show-toplevel")
if top.returncode != 0: die("not inside a git repository")
if pathlib.Path(top.stdout.strip()).resolve() != ROOT.resolve(): die("run this from the worktree's top level")
if git("status", "--porcelain").stdout.strip():
    die("the tree is not clean; act 10 runs FIRST (step 0), on a fresh branch of origin/main, before step 1 checks that every cited record is on main")

# ── the pinned inputs: the two reviewed patches, bound by derivation.json ─────────────────
D = json.loads((PREP / "section22-preparation/derivation.json").read_bytes())
supplement = (PREP / "section22-preparation/candidate.patch").read_bytes()
evidence = (PREP / "evidence-candidate/candidate.patch").read_bytes()
if sha(supplement) != D["candidate_patch_sha256"]: die("the supplement is not the reviewed section22-preparation/candidate.patch")
if sha(evidence) != D["guard_candidate_sha256"]: die("the workflow patch is not the reviewed evidence-candidate/candidate.patch")

# ── stage 1: the reviewed hunks, every anchor verified in memory ──────────────────────────
orig = {p: (ROOT / p).read_bytes().decode("utf-8") for p in (CANON, CHECKER, WORKFLOW)}
new = {}
for path, patch in ((CANON, supplement), (CHECKER, supplement), (WORKFLOW, evidence)):
    text, found = orig[path], hunks(patch.decode("utf-8"), path)
    if not found: die(f"{path}: its patch carries no hunk for it")
    for old, rep in found:  # only this file's hunks; the evidence patch's guard/tools/catalog files are not act 10
        if text.count(old) != 1:
            die(f"{path}: a hunk's anchor should occur exactly once and occurs {text.count(old)}×. Main has moved "
                f"since 2026-09-14; re-derive the supplement (ACT-10-SECTION22.md, 'If main has moved').")
        text = text.replace(old, rep)
    new[path] = text
at_baseline = all(sha(orig[p].encode()) == D["inputs"][p] for p in (CANON, CHECKER))
if at_baseline and any(sha(new[p].encode()) != D["outputs"][p] for p in (CANON, CHECKER)):
    die("stage 1 did not reproduce the reviewed candidate from its own baseline; this applier is wrong, stop")

# ── stage 2: the enactment wording (a DRAFT in his voice), from values the extractor computes
main_pins = load(ROOT / CHECKER, "act10_main_pins")
with tempfile.TemporaryDirectory() as tmp:
    (pathlib.Path(tmp) / "canon.md").write_bytes(new[CANON].encode("utf-8"))
    manifest = main_pins.section22_manifest(str(pathlib.Path(tmp) / "canon.md"))
seal, prior = sha(manifest.encode()), main_pins.CANON_SECTION22_SHA256
was, now = blocks(main_pins.CANON_SECTION22_MANIFEST), blocks(manifest)
pairs = " · ".join(f"`{h[:8]}…  {p}`" for p, h in sorted(now.items()))

HEADER = (
    "**Re-sealed 2026-09-24 by the founder's hand, as act 10 of his enacting commit (ruling 93 of 2026-09-24, "
    "`exchange/RULINGS_2026-09-24.md`), executed by the accountable hand under his supervised exception, ruling 98, "
    "the words adopted by him.** The blockquote below preserves the complete registry row as it stood before "
    "this re-seal, verbatim apart from its Markdown quote prefix. Its historical “value above” references refer to the "
    f"prior seal `{prior}`; its dated authority and vault observations are historical claims, not newly verified "
    "events. The unquoted row after it is the row in force.")
NEWROW = (
    f"{ROW} SEALED BY THE FOUNDER'S HAND, RE-SEALED 2026-09-24 in his own enacting commit (act 10; ruling 93, "
    "`exchange/RULINGS_2026-09-24.md`; by the hand under ruling 98, his words adopted).** Repo "
    "**`librationhq/platform`**: canonical-manifest sha256 "
    f"**`{seal}`**, mirrored in that repo's enforcement root `evals/check_pins.py` as `CANON_SECTION22_SHA256` and "
    f"verified on every run against §22's *content*. It supersedes `{prior[:8]}…`, the seal the row preserved above "
    f"records. **One block moves:** `{WORKFLOW}`, `{was[WORKFLOW]}` → `{now[WORKFLOW]}`. The six oracle shards (the "
    "`gates` job) gain the locked Node 22 toolchain the `web-tests` job already uses (`actions/setup-node@v4`; "
    "`npm ci` in `web/`), so the D10 copy guard's TypeScript extractor, which lands after this commit (rulings 70 "
    "and 92), runs inside the oracle. No oracle selection, threshold, waiver, role or guard logic changes. The other "
    "four blocks and the Card are unchanged. The blocks this seal covers, printed so any reader can recompute it "
    f"without asking us, derived by the repository's own `section22_manifest()` and not chosen: {pairs}. The bytes "
    "were prepared 2026-09-14 (`exchange/wording-enactment-2026-09-14/section22-preparation/README.md`) and read by "
    "two doors of bounded scope: `independent-review-one.md` (APPROVE: technical and record fidelity; enactment not "
    "reviewed) and `independent-review-two.md` (SAFE: bounded mechanical proposal review). **OWED, by his hand "
    "after the merge:** the vault master's §18 row mirrored from this one and the master's template block, then a "
    "run of the vault's pin ceremony (`verify-pins.sh`). This row does not state the master's current state.")
ENTRY = (
    f"#   {seal[:8]}…  RE-SEALED 2026-09-24, BY HIS HAND: act 10 of his enacting commit\n"
    "#              (by the hand under ruling 98, his words adopted; ruling 93,\n"
    "#              exchange/RULINGS_2026-09-24.md). ONE block moves:\n"
    f"#              `{WORKFLOW}` {was[WORKFLOW][:8]}… -> {now[WORKFLOW][:8]}…,\n"
    "#              the six oracle shards gaining the locked Node 22 / `npm ci`\n"
    "#              toolchain the web-tests job already uses, for the D10 copy\n"
    "#              guard's TypeScript extractor (rulings 70, 92). The other four\n"
    f"#              blocks and the Card are unchanged. The `{prior[:8]}…` entry\n"
    "#              above, and its \"← IN FORCE\", describe the state before this\n"
    "#              act and stand unedited; its full value, kept in the tree:\n"
    f"#              {prior}\n"
    "#              Bytes prepared 2026-09-14 and read by two doors:\n"
    "#              exchange/wording-enactment-2026-09-14/section22-preparation/.\n"
    "#              ← IN FORCE. This is the value `CANON_SECTION22_SHA256` carries\n"
    "#              below and the one CI enforces; every entry above it is history.\n")

lines = new[CANON].split("\n")
for prefix, text in (("**D10 coupling proposal — 2026-09-14; prepared by Codex, not enacted.**", HEADER),
                     (f"{ROW} D10 COUPLING PROPOSAL, NOT ENACTED (2026-09-14).**", NEWROW)):
    at = [i for i, ln in enumerate(lines) if ln.startswith(prefix)]
    if len(at) != 1: die(f"{CANON}: the supplement's line {prefix[:40]!r}… found {len(at)}×, not once")
    lines[at[0]] = text
new[CANON] = "\n".join(lines)
start = "#   2026-09-14 — D10 COUPLING PROPOSAL, NOT ENACTED.\n"
c = new[CHECKER]
if c.count(start) != 1 or c.count(LAW) != 1 or c.index(start) > c.index(LAW):
    die(f"{CHECKER}: the supplement's history note or the closing law line is not where the supplement put it")
new[CHECKER] = c[:c.index(start)] + ENTRY + c[c.index(LAW):]

# ── every check, before the first byte is written ────────────────────────────────────────
old_rows = [ln for ln in orig[CANON].split("\n") if ln.startswith(ROW)]
if len(old_rows) != 1: die(f"{CANON}: main carries {len(old_rows)} §18 rows beginning {ROW!r}, not one")
if [ln for ln in new[CANON].split("\n") if ln.startswith(ROW)] != [NEWROW]: die("§18: the row in force is not the one drafted")
if new[CANON].count("\n> " + old_rows[0] + "\n") != 1: die("§18: the prior row is not preserved verbatim, once, as a quote")
if card(new[CANON]) != card(orig[CANON]) or sha(card(new[CANON]).encode()) != D["unchanged_card_sha256"]: die("the Card moved")
if without_seal_constants(new[CHECKER]) != without_seal_constants(orig[CHECKER]):
    die(f"{CHECKER}: something executable other than the two seal constants changed")
if set(now) != set(was) or {p for p in now if now[p] != was[p]} != {WORKFLOW}: die("a §22 block other than the workflow moved")
if sha(new[WORKFLOW].encode()) != now[WORKFLOW]: die(f"{WORKFLOW}: the materialized file is not the canon's block")
with tempfile.TemporaryDirectory() as tmp:
    (pathlib.Path(tmp) / "canon.md").write_bytes(new[CANON].encode("utf-8"))
    (pathlib.Path(tmp) / "check_pins.py").write_bytes(new[CHECKER].encode("utf-8"))
    pins = load(pathlib.Path(tmp) / "check_pins.py", "act10_new_pins")
    final = pins.section22_manifest(str(pathlib.Path(tmp) / "canon.md"))
if not (final == manifest == pins.CANON_SECTION22_MANIFEST == D["proposed_manifest"]):
    die("the manifest the extractor computes is not the new CANON_SECTION22_MANIFEST and derivation.json's proposed_manifest")
if not (sha(final.encode()) == pins.CANON_SECTION22_SHA256 == D["proposed_seal"]):
    die("the seal is not sha256(manifest) and derivation.json's proposed_seal")
if (main_pins.CANON_SECTION22_MANIFEST, prior) != (D["old_manifest"], D["old_seal"]):
    die("main's enforcement root does not carry the seal the preparation started from")

# ── write, then prove it on the written tree ──────────────────────────────────────────────
print("stage 1:", "the two reviewed candidate files reproduced byte for byte from main (derivation.json outputs)"
      if at_baseline else "main differs from the 2026-09-14 baseline outside the hunks: the reviewed whole-file "
      "bytes are NOT reproduced; the executable subject is verified below")
for p in (CANON, CHECKER, WORKFLOW):
    (ROOT / p).write_bytes(new[p].encode("utf-8")); print("applied:", p)

env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
def run(*args): return subprocess.run([sys.executable, *args], cwd=ROOT, env=env, capture_output=True, text=True, timeout=900)
DRIFT = ("import importlib.util; s=importlib.util.spec_from_file_location('oracle','evals/run_evals.py');"
         "m=importlib.util.module_from_spec(s); s.loader.exec_module(m);"
         "raise SystemExit(0 if m.run_drift_guard() and m.run_card_guard() else 1)")
tests, pinck, drift = run("-m", "unittest", "packages.spine.tests.test_section22_seal"), run(CHECKER), run("-c", DRIFT)
ran = [ln for ln in tests.stderr.splitlines() if ln.startswith("Ran ")]
print(f"\n$ python3 -m unittest packages.spine.tests.test_section22_seal\n{ran[-1] if ran else '(no Ran line)'} · "
      f"{tests.stderr.strip().splitlines()[-1] if tests.stderr.strip() else '(no output)'}")
print(f"\n$ python3 {CHECKER}\n{pinck.stdout.rstrip()}")
print(f"\n$ the oracle's drift and Card guards (evals/run_evals.py, read-only)\n{drift.stdout.rstrip()}")

written = load(ROOT / CHECKER, "act10_written_pins")
got = written.section22_manifest(str(ROOT / CANON))
want = blocks(D["proposed_manifest"])
table = [(f"block {p}", h, want.get(p)) for p, h in blocks(got).items()]
table += [("seal (sha256 of the manifest)", sha(got.encode()), D["proposed_seal"]),
          ("CANON_SECTION22_SHA256 as written", written.CANON_SECTION22_SHA256, D["proposed_seal"]),
          ("Card", sha(card((ROOT / CANON).read_bytes().decode("utf-8")).encode()), D["unchanged_card_sha256"])]
print("\nthe tree's own extractor, beside derivation.json (2026-09-14):")
for label, have, expect in table:
    print(f"  {label}\n    computed        {have}\n    derivation.json {expect}  {'✓' if have == expect else '✗ DIFFERS'}")

failed = [name for name, r in (("the seal tests", tests), ("the pin check", pinck), ("the drift/Card guards", drift)) if r.returncode]
if failed or any(have != expect for _, have, expect in table):
    if tests.returncode: print(tests.stdout + tests.stderr)
    die(f"{', '.join(failed) or 'a value above'} failed on the written tree. Nothing is committed; "
        f"restore the three files with: {RESTORE}")
print(f"\nAct 10 applied and proved: seal {seal}. Now step 1, then apply_drafts.py. Read the three hunks "
      f"(git diff -- {CANON} {CHECKER} {WORKFLOW}) and write the §18 row and the history entry in your own words, "
      "keeping the row's one full seal after 'canonical-manifest sha256' and its five `prefix…  path` pairs (T9 reads them).")
