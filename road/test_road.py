"""Tests of road/tier.py, road/trust.py and road/path_map.toml. Table-driven; no network.
    python3 -I -B road/test_road.py"""
import contextlib, copy, hashlib, io, json, os, re, shutil, subprocess, sys, tempfile, types, unittest
from unittest.mock import patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import clocks, tier, trust  # noqa: E402

REAL_LOAD_MAP = tier.load_map
M = tier.load_map()
T = "packages/spine/tests/"
S, SA, SAF, F, SF, NONE = ("suite",), ("suite", "attack"), ("suite", "attack", "founder"), ("founder",), \
    ("suite", "founder"), ()
SAP, SP, SAFP = ("suite", "attack", "approval"), ("suite", "approval"), ("suite", "attack", "founder", "approval")
LATER = ("suite", "attack_after_merge")

# THE WALL LIST, written here a second time on purpose: a rule of a class that asks for the founder or for an
# approval cannot be deleted from the map, moved to another class or reworded without this test turning red.
WALLS = {
    "WALL-FOUNDER": ["sheets", "exchange/founder-lane", "exchange/sealed-lane", "sheets/**", "exchange/founder-lane/**",
                     "exchange/sealed-lane/**", "**DOSSIER**", "crucible/ANSWERS**", "**/.env*", "**/.env*/**"],
    # the files that say who must approve: the founder's (#959); with the files that tell git what bytes to write
    # at checkout (#748), which can rewrite any wall file's bytes in every clone
    "WALL-RULE": ["road/tier.py", "road/decide.py", "road/path_map.toml", "road/codeowners.py", "road/attack_status.py",
                  "road/approval_status.py", ".github/workflows/road.yml", ".github/CODEOWNERS", "CODEOWNERS",
                  "docs/CODEOWNERS", "REVIEW.md", "**/.gitattributes", "**/.lfsconfig",
                  "road/scan.py", "road/trust.py",  # what the rule programs import: closed under import (below)
                  ".claude/**", "**/.claude/**", "**/.mcp.json", "**/.codex/**",  # a harness's settings (#959)
                  "**/.agents/**", "**/GEMINI.md", "**/.gemini/**", "**/.cursorrules",
                  "**/.cursor/**", "**/.devin/**", "**/.windsurf/**", "**/.vscode/mcp.json",
                  "PLATFORM_UPDATE_FORMAT.md", "exchange/FLOOR-ENUMERATIONS.md",  # keeper-owned (#480/#672, #476/#676)
                  "road/runner/**",  # the protected runner's folder, named on its own line: his
                  "road/**",  # and everything else under road/: his, all of it (the second attack, A2.1 and C4)
                  ".github/workflows/**"],  # every workflow file (line B, B-1): until the organisation rule requires
                                            # the two workflow files from main, a workflow can answer for `road`
    # the other checks: no file of road/ (all of it is his, the second attack)
    "WALL-CHECKS": [".github/**", "evals/run_evals.py",
                    "evals/check_pins.py", "evals/statespec_shards.py", "web/vitest.config.*", "**/.gitignore"],
    "WALL-LAW": ["1_Vision.md", "3_Engineering.md", "GOAL.md", "OPERATIONS.md", "**/CLAUDE.md", "**/AGENTS.md", "**/CLAUDE.*.md", "**/AGENTS.*.md",
                 "session/harness", "session/harness/**",
                 "road/attack_identity.toml",  # the check paths that are not attacked: the founder alone
                 "road/approval_identity.toml", "APPROVAL.md"],
    "WALL-WORDS": ["PROMPTS_RATIFICATION.md", "PRODUCT_RULINGS.md",
                   "A35_RATIFICATION.md", "A43_PANEL_SENTENCES.md", "A44_PANEL_SENTENCES_2.md",
                   "A45_NOTICE_TEMPLATES.md", "design/console/DESIGN.md",
                   "design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html",
                   "exchange/SEATED_SENTENCES_2026-09-24.md", "exchange/MERGED_FLOORS_PROPOSAL.md",
                   "exchange/ACTIVATION_SHEET.md", "WIRE_GATE_CHECKLIST.md", "exchange/MERGED_DRAFTS_PROPOSAL.md",
                   T + "test_prompts.py",
                   T + "test_notice_templates.py", T + "test_console_panel_sentences.py", T + "test_console_lexicon.py"],
    "FLOOR-TEST": ["db/apply_harness.py", "web/src/review_response_words.json", "web/src/founder-browser-text-pins.test.tsx",
                   "README.md",
                   "exchange/DERIVED-FLOORS-PACKET-r2.md", "exchange/AC-14-DERIVED-SPECIFICATION-r3.md"] + [
        T + n for n in ("test_appeal_permanence.py", "test_fictional_register.py",
                        "test_policy_floors.py", "test_schema_immutability.py",
                        "test_review_response_words.py",
                        "member_word_expectations_python.json", "ratified_member_words_records.json",
                        "test_founder_browser_design_text_pins.py", "test_member_words_python.py",
                        "test_ratified_member_words_records.py")],
}
# THE FLOOR LIST, likewise: the tests that keep a product promise.
FLOOR = ["web/src/ReportPage.test.tsx"] + [T + f"test_{n}.py" for n in (
    "ac10_crash_replay access_matrix appeals audience_delta confession confession_told_first consent_carveout console "
    "console_freeze console_holds console_ledger console_notices console_route_guard corpus correction criteria_declared "
    "criteria_dedupe criteria_expand criteria_people criteria_seal damper delivery_receipt_matrix epoch_hold freeze intake "
    "journey_5_verifier_establishes living_audience member_door member_surface_floor migrations notify_dispatch "
    "notify_token pii pipeline process_export proof_export proof_verify send_policy stale_clock third_party_verifier "
    "understand verification workorder").split()]


# The programs road.yml runs (its steps call road/decide.py, which runs road/tier.py), and the other programs that
# decide whose status counts and who is asked: with everything they import from road/, the founder's (#959).
RULE_PROGRAMS = ("decide.py", "tier.py", "codeowners.py", "attack_status.py", "approval_status.py")


def imports_of(folder, programs):
    """The files of `folder` that `programs` import, at any depth of the code and transitively, read by syntax
    tree: an `import x` or `from x import y` (absolute) whose first name is a file `x.py` in that folder."""
    import ast
    seen, todo = set(), list(programs)
    while todo:
        name = todo.pop()
        if name in seen:
            continue
        seen.add(name)
        with open(os.path.join(folder, name), encoding="utf-8") as fh:
            tree = ast.parse(fh.read(), name)
        for node in ast.walk(tree):
            names = ([a.name for a in node.names] if isinstance(node, ast.Import)
                     else [node.module] if isinstance(node, ast.ImportFrom) and node.module and not node.level else [])
            todo += [n.split(".")[0] + ".py" for n in names if os.path.isfile(os.path.join(folder, n.split(".")[0] + ".py"))]
    return seen


BEFORE = os.path.join(HERE, "before_959")
# git's blob ids of main ab882824's road/tier.py and road/path_map.toml: the copies below are those bytes
BEFORE_BLOBS = {"tier.py.txt": "67c2dc857f33db5bca8bf311deffc8fdc16b4267",
                "path_map.toml": "8925aae2e4e1f2c3615d10f9892eb07a695a1d6d"}


def baseline_tier():
    """Main's road before this change, loaded from its bytes: its tier reads its own map beside it."""
    import hashlib, importlib.machinery, importlib.util
    for name, blob in BEFORE_BLOBS.items():
        with open(os.path.join(BEFORE, name), "rb") as fh:
            data = fh.read()
        assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blob, f"{name} is not main's bytes"
    loader = importlib.machinery.SourceFileLoader("tier_before_959", os.path.join(BEFORE, "tier.py.txt"))
    spec = importlib.util.spec_from_loader("tier_before_959", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    module.HERE = BEFORE
    return module


def tracked_paths():
    done = subprocess.run(["git", "-C", os.path.dirname(HERE), "ls-files", "-z"], capture_output=True, check=True)
    return [os.fsdecode(p) for p in done.stdout.split(b"\0") if p]


HOSTILE = """road/CLAUDE.md road/AGENTS.md road/CLAUDE.local.md .github/CLAUDE.md .github/workflows/CLAUDE.md .claude/CLAUDE.md
.github/workflows/AGENTS.override.md road/.claude/settings.json road/runner/.claude/x road/.mcp.json .github/.mcp.json
road/.codex/config.toml .github/.codex/x road/.gitattributes .github/.gitattributes road/runner/.gitattributes
road/.lfsconfig .github/.lfsconfig road/.gitignore .github/.gitignore road/.env .github/.env road/.env.local
.github/workflows/.env road/DOSSIER.md .github/DOSSIER x/DOSSIER/y road/x_DOSSIER_y.py .github/workflows/sync-DOSSIER.yml
.github/actions/send/DOSSIER.yml road/runner/service/DOSSIER.pl .claude/hooks/x-DOSSIER.sh packages/web/.claude/hooks/.env.sh
.codex/rules/DOSSIER .github/workflows/sync-DOSSIER/.gitattributes
Road/tier.py ROAD/decide.py road/Tier.py road/TIER.PY .GitHub/workflows/road.yml .github/Workflows/Road.yml .github/codeowners
Codeowners docs/codeowners review.md Review.md road/Path_Map.toml road/attack_identity.TOML road/Approval_Identity.toml
approval.md Approval.md APPROVAL.MD 3_engineering.md Claude.md agents.md OPERATIONS.MD
road/tier.py/x road/decide.py/y .github/workflows/road.yml/z road/path_map.toml/a REVIEW.md/x CODEOWNERS/x
.github/CODEOWNERS/x APPROVAL.md/x road/approval_identity.toml/x road/attack_identity.toml/x
road .github road/runner .claude .github/workflows sheets/x exchange/founder-lane/x
db/apply_harness.py/x DB/Apply_Harness.py packages/spine/tests/TEST_POLICY_FLOORS.py
PRODUCT_RULINGS.md/x product_rulings.md design/console/design.md design/CONSOLE/DESIGN.md
exchange/seated_sentences_2026-09-24.md packages/spine/tests/Test_Prompts.py
.github/workflows/runner-guest-jobs.yml .github/actions/x/action.yml .github/workflows/new.yml
road/new.py road/runner/new.py road/scan/__init__.py road/json.py road/selectors.py road/json/__init__.py
road/__pycache__/scan.cpython-312.pyc road/__pycache__/codeowners.cpython-314.pyc road/scan.abi3.so road/tier.cpython-312-x86_64-linux-gnu.so
road/suite/__init__.py road/suite.pyc road/runner.py evals/run_evals.py/x
web/vitest.config.ts web/VITEST.config.ts road/tier.py. road/tier.py\u200b road/ti\u00e9r.py
road/tier.py \uff52\uff4f\uff41\uff44/tier.py road/\uff54\uff49\uff45\uff52.py \uff32\uff25\uff36\uff29\uff25\uff37.md
.Claude/settings.json .CLAUDE/x x/.Claude/y .MCP.json x/.Codex/y .GitAttributes x/.LFSConfig
road/runner/claude.md road/runner/agents.md road/runner/a/b/agents.override.md road/runner/.claude road/runner/x/.codex
.github/actions/CLAUDE.md .github/actions/claude.md .github/actions/x/.claude .github/actions/x/.codex evals/CLAUDE.md
README.MD Readme.MD README.Md PLATFORM_UPDATE_FORMAT.MD platform_update_format.MD
exchange/DERIVED-FLOORS-PACKET-r2.MD exchange/AC-14-DERIVED-SPECIFICATION-r3.MD exchange/FLOOR-ENUMERATIONS.MD""".split()
HOSTILE = [h.encode().decode("unicode_escape") if "\\u" in h else h for h in HOSTILE]


def family_samples(*maps):
    """Names made from every glob of the maps (as the attack's line C made them), and the hostile spellings."""
    out = set(HOSTILE)
    for m in maps:
        for r in m["rules"]:
            g = r["glob"]
            for fill in ("x", "new_file.py", "a/b"):
                out.add(g.replace("**/", "deep/er/").replace("**", fill).replace("*", "x").replace("?", "x"))
                out.add(g.replace("**/", "").replace("**", fill).replace("*", "x").replace("?", "x"))
    return out


def tier_can(path):
    try:
        tier.require_writable(path)
        return True
    except tier.PortableNameError:
        return False


def asked(module, m, path):
    """What a change adding `path` asks for, by that road's own compute (an unreadable name included)."""
    needs = module.compute([("A", path)], m)["needs"]
    return {f for f in ("suite", "attack", "founder", "approval") if needs.get(f)}


# THE HANDOVER, written here and never read from the tier under test (the second attack, C5): the paths whose
# founder an approver now stands for. `.github/**` but its workflows and its code-owner file; four other checks and the
# ignore files; his words as implemented; the floors' probes. A path inside one of these names (a folder where the
# file was) is on the list too. Read in any letter case and Unicode form, as the tier reads its walls.
HANDED_OVER = (".github/**", "evals/run_evals.py", "evals/check_pins.py", "evals/statespec_shards.py", "web/vitest.config.*",
               "**/.gitignore",
               "PROMPTS_RATIFICATION.md", "PRODUCT_RULINGS.md", "A35_RATIFICATION.md", "A43_PANEL_SENTENCES.md",
               "A44_PANEL_SENTENCES_2.md", "A45_NOTICE_TEMPLATES.md", "design/console/DESIGN.md",
               "design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html", "exchange/SEATED_SENTENCES_2026-09-24.md",
               "exchange/MERGED_FLOORS_PROPOSAL.md", "exchange/ACTIVATION_SHEET.md", "WIRE_GATE_CHECKLIST.md",
               "exchange/MERGED_DRAFTS_PROPOSAL.md", T + "test_prompts.py", T + "test_notice_templates.py",
               T + "test_console_panel_sentences.py", T + "test_console_lexicon.py",
               "db/apply_harness.py", T + "test_appeal_permanence.py", T + "test_fictional_register.py",
               T + "test_policy_floors.py", T + "test_schema_immutability.py")
NOT_HANDED_OVER = (".github/workflows/**", ".github/workflows", ".github/CODEOWNERS",
                   "**/CLAUDE.md", "**/AGENTS.md", "**/CLAUDE.*.md", "**/AGENTS.*.md",
                   "**/.claude/**", "**/.mcp.json", "**/.codex/**",
                   "**/.agents/**", "**/GEMINI.md", "**/.gemini/**", "**/.cursorrules",
                   "**/.cursor/**", "**/.devin/**", "**/.windsurf/**", "**/.vscode/mcp.json",
                   "**/.gitattributes", "**/.lfsconfig", "**DOSSIER**", "**/.env*", "**/.env*/**",
                   "**/.claude", "**/.codex")
# two files the founder keeps alone by design: they ask for him and nothing else
FOUNDER_ALONE = ("road/approval_identity.toml", "APPROVAL.md")


def _on(globs, path):
    """True when the path, or a folder on its way, matches one of the globs in any letter case and Unicode form."""
    p = tier._norm(path) or path
    try:
        folded = tier.fold(p)
    except tier.PortableNameError:
        folded = p
    nodes = ["/".join(folded.split("/")[:i]) for i in range(1, folded.count("/") + 2)]
    return any(tier._glob_re(g, True).fullmatch(n) for g in globs for n in nodes)


def no_lighter(was, now, path):
    """True when `now` asks for what `was` asked or more; or for `was` with the founder replaced by an approval, on
    a path of this test's own HANDED_OVER list (and of none of NOT_HANDED_OVER); or, for the two files kept by
    design, for the founder."""
    if now >= was:
        return True
    if "founder" in was and (was - {"founder"}) | {"approval"} <= now and _on(HANDED_OVER, path) \
            and not _on(NOT_HANDED_OVER, path):
        return True
    return _on(FOUNDER_ALONE, path) and now == {"founder"}


def owned_by_codeowners(paths):
    """{path: owned}: the code-owner file in the tree, every line one team's, read by git's own matcher in exact
    letter case (a path inside a matched folder is matched)."""
    with open(os.path.join(os.path.dirname(HERE), ".github", "CODEOWNERS"), encoding="utf-8") as fh:
        lines = [l.split() for l in fh.read().splitlines() if l.strip() and not l.startswith("#")]
    assert all(len(w) == 2 for w in lines), "a line with no owner or more than one"
    with tempfile.TemporaryDirectory() as repo:
        subprocess.run(["git", "init", "-q", repo], check=True, capture_output=True)
        with open(os.path.join(repo, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
            fh.writelines(w[0] + "\n" for w in lines)
        done = subprocess.run(["git", "-C", repo, "-c", "core.ignorecase=false", "check-ignore", "--no-index", "--stdin",
                               "-z"], input=b"\0".join(os.fsencode(p) for p in paths), capture_output=True)
    hit = {os.fsdecode(x) for x in done.stdout.split(b"\0") if x}
    return {p: p in hit for p in paths}


def codeowners_unseen(paths):
    import codeowners
    out = []
    for p in paths:
        try:
            out += codeowners.unseen([p], M)
        except tier.PortableNameError:
            out.append(p)  # the guard refuses a name it cannot judge: road fails it
    return out


def needs_of(changes, **kw):
    r = tier.compute(changes, M, **kw)
    return tuple(f for f in tier.FLAGS if r["needs"][f])


class TheMap(unittest.TestCase):
    def test_every_rule_is_reachable_and_gives_its_class(self):
        """A sample path made from each glob must be classed by THAT rule: no rule is shadowed by an earlier one."""
        for r in M["rules"]:
            sample = r["glob"].replace("**/", "x/").replace("**", "x").replace("*", "x").replace("?", "x")
            with self.subTest(glob=r["glob"]):
                self.assertEqual(tier.classify(sample, M), (r["class"], r))

    def test_the_wall_list_and_the_floor_list_are_exactly_these(self):
        for klass, globs in WALLS.items():
            with self.subTest(klass=klass):
                self.assertEqual(sorted(r["glob"] for r in M["rules"] if r["class"] == klass), sorted(globs))
                self.assertTrue({"founder", "approval"} & set(tier.NEEDS[klass]), klass)
        self.assertEqual(set(WALLS), {k for k, v in tier.NEEDS.items() if "founder" in v or "approval" in v})
        self.assertEqual(sorted(r["glob"] for r in M["rules"] if r["class"] == "FLOOR"), sorted(FLOOR))
        self.assertEqual((len(FLOOR), len(WALLS["FLOOR-TEST"])), (44, 16))
        self.assertFalse([r["glob"] for r in M["rules"] if r["retired"] and (r["class"] in WALLS or r["class"] == "FLOOR")])

    def test_the_files_that_say_who_must_approve_are_closed_under_import(self):
        """Every file the rule programs import from road/, however deep, asks for the founder: a change to one runs
        inside `road`'s own jobs once merged. A later import of a handed-over file turns this red."""
        reached = imports_of(HERE, RULE_PROGRAMS)
        self.assertGreaterEqual(reached, set(RULE_PROGRAMS) | {"scan.py", "trust.py"})
        for name in sorted(reached):
            with self.subTest(name=name):
                self.assertIn(tier.classify("road/" + name, M)[0], ("WALL-RULE", "WALL-LAW"))
        for data in ("path_map.toml", "attack_identity.toml", "approval_identity.toml"):  # and what they read
            self.assertIn(tier.classify("road/" + data, M)[0], ("WALL-RULE", "WALL-LAW"), data)
        # the walk sees what it is for: an import of a handed-over file, at any depth of the code, is found
        with tempfile.TemporaryDirectory() as folder:
            for name, text in (("a.py", "import os, b\n"), ("b.py", "def f():\n    from suite import x\n"),
                               ("suite.py", ""), ("c.py", "from . import suite\n")):
                with open(os.path.join(folder, name), "w", encoding="utf-8") as fh:
                    fh.write(text)
            self.assertEqual(imports_of(folder, ["a.py"]), {"a.py", "b.py", "suite.py"})
            self.assertEqual(tier.classify("road/suite.py", M)[0], "WALL-RULE")  # and suite.py, too, is his now

    def test_no_rule_of_the_map_under_road_is_handed_over(self):
        """All of road/ is his (the second attack, A2.1 and C4: no carve-outs): no rule whose glob lies under road/
        belongs to a class that asks for an approver, and `road/**` itself asks for him."""
        under = [r for r in M["rules"] if r["glob"].startswith("road/")]
        self.assertEqual([r["glob"] for r in under if "approval" in tier.NEEDS[r["class"]]], [])
        self.assertTrue(all("founder" in tier.NEEDS[r["class"]] for r in under))
        self.assertIn("road/**", [r["glob"] for r in under if r["class"] == "WALL-RULE"])
        # nothing puts another folder on the rule programs' path, and road.yml runs no other program
        for name in RULE_PROGRAMS + ("scan.py", "trust.py"):
            with open(os.path.join(HERE, name), encoding="utf-8") as fh:
                text = fh.read()
            self.assertEqual(re.findall(r"sys\.path\.\w+\([^)]*\)", text), ["sys.path.insert(0, HERE)"] if "sys.path" in text else [], name)
        with open(os.path.join(os.path.dirname(HERE), ".github", "workflows", "road.yml"), encoding="utf-8") as fh:
            road_text = fh.read()
        runs = re.findall(r"\bpython3?(?:\.\d+)? +(\S+)", road_text)
        has_mq = bool(re.search(r"(?m)^  merge_group:\s*$", road_text))
        self.assertEqual((len(runs), set(runs)), (6 if has_mq else 4, {"road/decide.py"}))

    def test_no_path_is_lighter_than_on_main_but_by_the_handover(self):
        """The standing guard. Every tracked path, and families of names made from both maps' globs and the attacks'
        hostile spellings, is weighed by main's own road before this change (`road/before_959/`: main's road/tier.py
        and road/path_map.toml, pinned by blob id) and by this road. Each must ask for what main asked, or more, or
        main's needs with `founder` replaced by `approval` on a path that THIS TEST lists as handed over (HANDED_OVER,
        written here, never read from the tier under test). And every path this road gives the founder is owned by the
        code-owner file as git's matcher reads it, or failed by the founder's twin guard (codeowners.unseen)."""
        before = baseline_tier()
        mb = before.load_map()
        samples = set(tracked_paths()) | family_samples(mb, M)
        self.assertGreater(len(samples), 900)
        lighter, unasked = [], []
        his = []
        for path in sorted(samples):
            was, now = asked(before, mb, path), asked(tier, M, path)
            if not no_lighter(was, now, path):
                lighter.append(f"{path!r}: main {sorted(was)} now {sorted(now)}")
            if "founder" in now:
                his.append(path)
        owned = owned_by_codeowners(his)
        blind = set(codeowners_unseen(his))
        unasked = [p for p in his if not owned[p] and p not in blind]
        self.assertEqual(lighter, [], "\n".join(lighter[:40]))
        self.assertEqual(unasked, [], "his by the tier, owned by no line and passed by the guard:\n" + "\n".join(unasked[:40]))
        # the guard sees what it is for
        self.assertFalse(no_lighter({"suite", "attack", "founder"}, {"suite", "approval"}, "evals/run_evals.py"))
        self.assertFalse(no_lighter({"suite", "attack", "founder"}, {"suite", "attack", "approval"}, "REVIEW.md"))
        self.assertFalse(no_lighter({"suite", "attack", "founder"}, {"suite", "attack", "approval"}, "road/suite.py"))
        self.assertTrue(no_lighter({"suite", "attack", "founder"}, {"suite", "attack", "approval"}, "db/apply_harness.py"))
        self.assertTrue(no_lighter({"suite", "attack", "founder"}, {"suite", "attack", "approval"}, ".github/actions/x.yml"))
        self.assertFalse(no_lighter({"suite", "attack", "founder"}, {"suite", "attack", "approval"}, ".github/workflows/x.yml"))
        self.assertFalse(no_lighter({"suite", "attack", "founder"}, {"suite", "attack", "approval"}, ".github/actions/CLAUDE.md"))
        # and its list is its own: were the map under test to hand REVIEW.md over, the guard still refuses it
        kept = globals()["M"]
        globals()["M"] = handed = copy.deepcopy(kept)
        try:
            for r in handed["rules"]:
                if r["glob"] == "REVIEW.md":
                    r["class"] = "WALL-CHECKS"
            self.assertEqual(tier.classify("REVIEW.md", handed)[0], "WALL-CHECKS")
            self.assertFalse(no_lighter({"suite", "attack", "founder"}, {"suite", "attack", "approval"}, "REVIEW.md"))
        finally:
            globals()["M"] = kept

    def test_the_map_names_every_class_and_the_numbers(self):
        self.assertEqual({r["class"] for r in M["rules"]}, set(tier.NEEDS) - {"UNKNOWN"})
        self.assertEqual(M["trust"], {"widening": False, "widen_after": 40, "narrow_for": 20,
                                      "since": "26aeddcf171f41c6f088bbb0d23c2dc4167eae81"})
        self.assertEqual(tier.LADDER_CLASSES, ("PRODUCT", "TEST"))  # FLOOR and the probes are never on the ladder
        active = [r for r in M["rules"] if r["class"] == "INSTRUMENT" and not r["retired"]]
        self.assertEqual([r["glob"] for r in active],
                         ["ROUTINE_OPERATIONS.md", "ROUTINE_OPERATIONS.md/**",
                          "tools/suite_weights.tsv", "tools/suite_weights.tsv/**"])
        for rule in active:
            self.assertTrue(rule["fold"], rule["glob"])
            self.assertTrue(rule["re"].flags & re.IGNORECASE, rule["glob"])
        for rule in M["rules"]:
            if rule["class"] == "INSTRUMENT" and rule["retired"]:
                self.assertFalse(rule["fold"], rule["glob"])

    def test_routine_operations_always_uses_exact_head_review_and_suite(self):
        routine = "ROUTINE_OPERATIONS.md"
        self.assertEqual(tier.classify(routine, M)[0], "INSTRUMENT")
        widened = {"PRODUCT": "AFTER", "TEST": "AFTER"}
        for status in ("A", "M", "D"):
            with self.subTest(status=status):
                self.assertEqual(needs_of([(status, routine)], trust_states=widened), SA)
        # Compare policy in memory. The actual checkout has only the canonical root file.
        for spelling in (routine.lower(), routine.upper(), routine.title()):
            self.assertEqual(tier.classify(spelling, M)[0], "INSTRUMENT")
            self.assertEqual(needs_of([("A", spelling + "/notes.md")], trust_states=widened), SA)
        fullwidth = "\uff32\uff2f\uff35\uff34\uff29\uff2e\uff25_\uff2f\uff30\uff25\uff32\uff21\uff34\uff29\uff2f\uff2e\uff33.md"
        for twin in (
            "ROUTINE\u200b_OPERATIONS.md",
            "ROUTINE_OPERATIONS\u200b.md",
            "ROUTINE\u00ad_OPERATIONS.md",
            "ROUTINE_OPERATIONS\u00ad.md",
            fullwidth,
            "ROUTINE_OPERATIONS.md./notes.md",
            "ROUTINE_OPERATIONS.md /notes.md",
            "ROUTINE\u200b_OPERATIONS.md/notes.md",
        ):
            with self.subTest(twin=twin):
                klass, _rule, needs = tier.measure(twin, M)
                self.assertEqual(klass, "INSTRUMENT")
                self.assertEqual(needs, SA)
                self.assertEqual(needs_of([("A", twin)], trust_states=widened), SA)
        self.assertEqual(tier.measure("ROUTINE_OPERATIONS\u00ad", M)[2], SA)
        klass, _rule, needs = tier.measure(routine + "/AGENTS.md", M)
        self.assertEqual(klass, "WALL-LAW")
        self.assertEqual(needs, SAF)
        self.assertEqual(needs_of([("A", routine + "/AGENTS.md")], trust_states=widened), SAF)
        mixed = [("M", routine), ("M", "OPERATIONS.md")]
        self.assertEqual(needs_of(mixed, trust_states=widened), SAF)
        self.assertEqual(tier.classify("docs/ROUTINE_OPERATIONS.md", M)[0], "PROSE")

    def test_suite_weights_always_uses_exact_head_review_and_suite(self):
        widened = {"PRODUCT": "AFTER", "TEST": "AFTER"}
        for path in (
            "tools/suite_weights.tsv",
            "tools/Suite_Weights.tsv",
            "TOOLS/SUITE_WEIGHTS.TSV",
            "tools/suite_weights.tsv/x",
            "tools/suite_weights.ts\u200bv",
            "tools/suite_weights.ts\u200bv/x",
        ):
            with self.subTest(path=path):
                klass, _rule, needs = tier.measure(path, M)
                self.assertEqual(klass, "INSTRUMENT")
                self.assertEqual(needs, SA)
                for status in ("A", "M", "D"):
                    self.assertEqual(needs_of([(status, path)], trust_states=widened), SA)

    def test_a_new_standalone_migration_probe_always_receives_independent_review(self):
        changes = [("A", "db/apply_probe_example.py")]
        self.assertEqual(tier.classify(changes[0][1], M)[0], "TEST")
        self.assertEqual(needs_of(changes, trust_states={"TEST": "AFTER"}), SA)

    def test_the_widening_of_trust_is_switched_off_as_the_road_lands(self):
        """Locked, like the wall list: the switch of the law's section 5 is OFF in the map as it lands, and a
        missing value, or anything but a plain `true`, reads as off."""
        self.assertIs(M["trust"]["widening"], False)
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            good = fh.read()
        self.assertEqual([line for line in good.split("\n") if line.startswith("widening")], ["widening = false"])

        def loaded(text):
            with tempfile.NamedTemporaryFile("w", suffix=".toml", encoding="utf-8") as fh:
                fh.write(text); fh.flush()
                return tier.load_map(fh.name)["trust"]["widening"]
        self.assertIs(loaded(good), False)
        self.assertIs(loaded(good.replace("widening = false", "widening = true")), True)   # only a plain true is on
        self.assertIs(loaded(good.replace("widening = false\n", "")), False)               # a missing value is off
        for other in ('"true"', "1", '"on"', "[true]", '"yes"', "0", '""'):
            self.assertIs(loaded(good.replace("widening = false", f"widening = {other}")), False, other)

    def test_in_a_tests_folder_only_a_file_named_test_is_a_test(self):
        """At any depth: `test_*.py` is TEST; a helper, a conftest, an __init__, a data file is PRODUCT."""
        for path, want in ((T + "test_x.py", "TEST"), (T + "deep/er/test_x.py", "TEST"),
                           (T + "helper.py", "PRODUCT"), (T + "conftest.py", "PRODUCT"), (T + "__init__.py", "PRODUCT"),
                           (T + "deep/helper.py", "PRODUCT"), (T + "deep/er/conftest.py", "PRODUCT"),
                           (T + "deep/__init__.py", "PRODUCT"), (T + "corpus/shapes.json", "PRODUCT"),
                           (T + "deep/testing.py", "PRODUCT"), (T + "deep/my_test_x.py", "PRODUCT"),
                           ("packages/other/tests/a/b/util.py", "PRODUCT"), ("packages/other/tests/a/test_b.py", "TEST")):
            with self.subTest(path=path):
                self.assertEqual(tier.classify(path, M)[0], want)

    def test_a_bad_map_is_refused(self):
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            good = fh.read()
        since = 'since = "26aeddcf171f41c6f088bbb0d23c2dc4167eae81"'
        self.assertEqual(good.count(since), 1)
        for bad in ("extra = 1\n" + good, 'floor_variant = "briefed"\n' + good,
                    good.replace("[trust]", "[trust]\nsample_one_in = 2"),
                    good.replace('class = "FLOOR-TEST" }', 'class = "FLOOR-TEST", probe = true }', 1),
                    good.replace('class = "TOOL"', 'class = "FREE"', 1),
                    good.replace("narrow_for = ", "narrow_for = 0 #"),
                    good.replace(since, ""), good.replace(since, 'since = "main"'), good.replace(since, "since = 26")):
            with tempfile.NamedTemporaryFile("w", suffix=".toml", encoding="utf-8") as fh:
                fh.write(bad); fh.flush()
                with self.assertRaises(ValueError):
                    tier.load_map(fh.name)


class OnePath(unittest.TestCase):
    # (path, what any change of it needs, its class)
    TABLE = [
        # the fail-closed default
        ("newfolder/thing.bin", SA, "UNKNOWN"),
        ("evals/new_check.py", SA, "UNKNOWN"),
        ("", SA, "UNKNOWN"),
        ("../outside", SA, "UNKNOWN"),
        # the walls
        ("sheets/any/thing.md", F, "WALL-FOUNDER"),
        ("evidence/x/THE_DOSSIER_2.md", F, "WALL-FOUNDER"),
        ("web/.env.local", F, "WALL-FOUNDER"),
        (".github/workflows/ai-code-gates.yml", SAF, "WALL-RULE"),
        ("road/path_map.toml", SAF, "WALL-RULE"),  # the map itself changed
        ("road/tier.py", SAF, "WALL-RULE"),
        (".claude/settings.json", SAF, "WALL-RULE"),       # a harness's settings: today's weight, the founder's (#959)
        ("web/.claude/settings.local.json", SAF, "WALL-RULE"),  # a session started in web/ would load it
        (".mcp.json", SAF, "WALL-RULE"),
        ("packages/spine/.mcp.json", SAF, "WALL-RULE"),
        (".codex/config.toml", SAF, "WALL-RULE"),
        ("web/.codex/config.toml", SAF, "WALL-RULE"),
        (".claude/hooks/x.sh", SAF, "WALL-RULE"),          # code that runs in a session: attacked, and his
        (".Claude/Settings.json", SAF, "WALL-RULE"),
        ("web/.MCP.json", SAF, "WALL-RULE"),
        ("road/.mcp.json", SAF, "WALL-RULE"),              # under road/: his
        (".github/.codex/config.toml", SAF, "WALL-RULE"),
        ("road/x/.claude/settings.json", SAF, "WALL-RULE"),
        ("docs/mcp.json", SA, "UNKNOWN"),  # a file that only looks like it: not a wall; unknown, so the full weight
        # #567 (#993) harness settings stay founder-owned
        (".agents/skills/run.md", SAF, "WALL-RULE"),
        ("packages/spine/.agents/config.toml", SAF, "WALL-RULE"),
        ("GEMINI.md", SAF, "WALL-RULE"),
        ("packages/spine/gemini.md", SAF, "WALL-RULE"),
        (".gemini/settings.json", SAF, "WALL-RULE"),
        ("web/.gemini/policies.json", SAF, "WALL-RULE"),
        (".cursorrules", SAF, "WALL-RULE"),
        ("packages/spine/.cursorrules", SAF, "WALL-RULE"),
        (".vscode/mcp.json", SAF, "WALL-RULE"),
        ("web/.vscode/mcp.json", SAF, "WALL-RULE"),
        ("evals/run_evals.py", SAP, "WALL-CHECKS"),
        ("3_Engineering.md", F, "WALL-LAW"),
        ("GOAL.md", F, "WALL-LAW"),
        ("OPERATIONS.md", F, "WALL-LAW"),
        ("goal.md", F, "WALL-LAW"),
        ("docs/OPERATIONS.md", (), "PROSE"),
        ("PRODUCT_RULINGS.md", SP, "WALL-WORDS"),  # the founder's product rulings, word for word
        ("product_rulings.md", SP, "WALL-WORDS"),
        ("docs/PRODUCT_RULINGS.md", (), "PROSE"),
        ("PLATFORM_UPDATE_FORMAT.md", SAF, "WALL-RULE"),
        ("PLATFORM_UPDATE_FORMAT.MD", SAF, "WALL-RULE"),
        ("platform_update_format.MD", SAF, "WALL-RULE"),
        ("README.md", SAP, "FLOOR-TEST"),
        ("readme.md", SAP, "FLOOR-TEST"),
        ("README.MD", SAP, "FLOOR-TEST"),
        ("Readme.MD", SAP, "FLOOR-TEST"),
        ("README.Md", SAP, "FLOOR-TEST"),
        ("docs/README.md", NONE, "PROSE"),
        ("exchange/DERIVED-FLOORS-PACKET-r2.md", SAP, "FLOOR-TEST"),
        ("exchange/DERIVED-FLOORS-PACKET-r2.MD", SAP, "FLOOR-TEST"),
        ("exchange/AC-14-DERIVED-SPECIFICATION-r3.md", SAP, "FLOOR-TEST"),
        ("exchange/AC-14-DERIVED-SPECIFICATION-r3.MD", SAP, "FLOOR-TEST"),
        ("exchange/FLOOR-ENUMERATIONS.md", SAF, "WALL-RULE"),
        ("exchange/FLOOR-ENUMERATIONS.MD", SAF, "WALL-RULE"),
        ("web/src/review_response_words.json", SAP, "FLOOR-TEST"),
        ("web/src/founder-browser-text-pins.test.tsx", SAP, "FLOOR-TEST"),
        (T + "test_review_response_words.py", SAP, "FLOOR-TEST"),
        (T + "member_word_expectations_python.json", SAP, "FLOOR-TEST"),
        (T + "ratified_member_words_records.json", SAP, "FLOOR-TEST"),
        (T + "test_founder_browser_design_text_pins.py", SAP, "FLOOR-TEST"),
        (T + "test_member_words_python.py", SAP, "FLOOR-TEST"),
        (T + "test_ratified_member_words_records.py", SAP, "FLOOR-TEST"),
        # a file that replaces or adds to the entry file is the entry file's wall: at the root, at depth, in any case
        ("AGENTS.override.md", F, "WALL-LAW"),   # one harness reads it INSTEAD of AGENTS.md
        ("CLAUDE.local.md", F, "WALL-LAW"),      # the other loads it after CLAUDE.md
        ("packages/spine/AGENTS.override.md", F, "WALL-LAW"),
        ("web/src/console/CLAUDE.local.md", F, "WALL-LAW"),
        ("agents.override.md", F, "WALL-LAW"),
        ("docs/Claude.Local.md", F, "WALL-LAW"),
        ("AGENTS.md", F, "WALL-LAW"),
        ("AGENTS.override.txt", SA, "UNKNOWN"),  # not a file a harness reads as its entry file: unknown, the full weight
        ("docs/THE_AGENTS.md", NONE, "PROSE"),   # the name must BEGIN so,
        ("evidence/identity/harness/research/claude-code-github.md", NONE, "PROSE"),  # and go on with a dot: a note
        ("docs/agents-overview.md", NONE, "PROSE"),                                   # that begins with the word is no entry file
        ("CLAUDE.local.txt", SA, "UNKNOWN"),
        ("packages/spine/CLAUDE.anything.at.all.md", F, "WALL-LAW"),
        # three texts of the founder's that tests or pins read from disk are his words, in any letter case
        ("exchange/SEATED_SENTENCES_2026-09-24.md", SP, "WALL-WORDS"),
        ("exchange/MERGED_FLOORS_PROPOSAL.md", SP, "WALL-WORDS"),
        ("exchange/ACTIVATION_SHEET.md", SP, "WALL-WORDS"),
        ("Exchange/seated_sentences_2026-09-24.md", SP, "WALL-WORDS"),
        ("exchange/merged_floors_proposal.md", SP, "WALL-WORDS"),
        ("EXCHANGE/Activation_Sheet.md", SP, "WALL-WORDS"),
        ("exchange/SEATED_SENTENCES_2026-09-25.md", NONE, "PROSE"),  # that file, not its neighbours
        # two more of that kind: his one-sitting checklist, and the ratified contracts of the build's start
        ("WIRE_GATE_CHECKLIST.md", SP, "WALL-WORDS"),
        ("exchange/MERGED_DRAFTS_PROPOSAL.md", SP, "WALL-WORDS"),
        ("wire_gate_checklist.md", SP, "WALL-WORDS"),
        ("Exchange/Merged_Drafts_Proposal.md", SP, "WALL-WORDS"),
        ("docs/WIRE_GATE_CHECKLIST.md", NONE, "PROSE"),  # at the root, not a namesake below it
        ("exchange/MERGED_DRAFTS_PROPOSAL_2.md", NONE, "PROSE"),
        # the architecture and its decisions, at the root, change like product code
        ("ARCHITECTURE.md", SA, "PRODUCT"),
        ("DECISIONS.md", SA, "PRODUCT"),
        ("docs/ARCHITECTURE.md", NONE, "PROSE"),
        ("specs/DECISIONS.md", NONE, "PROSE"),
        # a change to the checks is attacked; the ONE check path that is not: it says whose attack counts
        ("road/decide.py", SAF, "WALL-RULE"),
        (".github/workflows/road.yml", SAF, "WALL-RULE"),
        ("REVIEW.md", SAF, "WALL-RULE"),
        (".github/CODEOWNERS", SAF, "WALL-RULE"),
        ("road/attack_identity.toml", F, "WALL-LAW"),
        # who approves (#959): the files that say who must approve ask for the founder; the other checks, his words
        # as implemented and the floors' probes ask for an approver's status, in any letter case and Unicode form
        ("road/approval_status.py", SAF, "WALL-RULE"),
        ("road/attack_status.py", SAF, "WALL-RULE"),
        ("road/codeowners.py", SAF, "WALL-RULE"),
        ("CODEOWNERS", SAF, "WALL-RULE"),
        ("docs/CODEOWNERS", SAF, "WALL-RULE"),
        ("ROAD/TIER.PY", SAF, "WALL-RULE"),
        (".GitHub/Workflows/Road.yml", SAF, "WALL-RULE"),
        ("review.md", SAF, "WALL-RULE"),
        ("road/approval_identity.toml", F, "WALL-LAW"),
        ("Road/Approval_Identity.toml", F, "WALL-LAW"),
        ("APPROVAL.md", F, "WALL-LAW"),
        ("approval.md", F, "WALL-LAW"),
        ("docs/APPROVAL.md", NONE, "PROSE"),
        ("road/suite.py", SAF, "WALL-RULE"),
        ("road/check-fast", SAF, "WALL-RULE"),
        ("road/tier.py.bak", SAF, "WALL-RULE"),           # under road/: his
        (".github/workflows/checks.yml", SAF, "WALL-RULE"),
        (".github/workflows/lint.yml", SAF, "WALL-RULE"),             # a new workflow: his (B-1)
        (".github/actions/x/action.yml", SAP, "WALL-CHECKS"),          # the rest of .github/ is an approver's
        ("Road/Suite.py", SAF, "WALL-RULE"),
        ("\uff52oad/suite.py", SAF, "WALL-RULE"),          # a full-width letter: one name where names fold
        ("ro\u200bad/suite.py", SAF, "WALL-RULE"),         # a zero-width space: read away where names fold
        ("\uff52oad/tier.py", SAF, "WALL-RULE"),
        ("EVALS/Run_Evals.py", SAP, "WALL-CHECKS"),
        # a node in the place of a rule file, or of a folder that holds one: the rule file, and every need it meets
        ("road", SAF, "WALL-RULE"),
        ("Road", SAF, "WALL-RULE"),
        (".github", SAFP, "WALL-RULE"),
        (".github/workflows", SAFP, "WALL-RULE"),
        (".github/workflows/road.yml/x.yml", SAF, "WALL-RULE"),       # every workflow path is his (line B)
        # an entry file under a handed-over wall is still the law's: the founder's need is never lost where two meet
        ("road/CLAUDE.md", SAF, "WALL-RULE"),
        (".claude/CLAUDE.md", SAF, "WALL-RULE"),          # one harness reads it as the project's instructions
        ("road/scan.py", SAF, "WALL-RULE"),               # imported by road/decide.py
        ("road/trust.py", SAF, "WALL-RULE"),              # imported by road/tier.py; it reads the widening switch
        (".github/AGENTS.override.md", SAFP, "WALL-LAW"),
        ("road/x/CLAUDE.local.md", SAF, "WALL-RULE"),
        ("Road/Attack_Identity.toml", F, "WALL-LAW"),
        ("road/attack_identity.toml.bak", SAF, "WALL-RULE"),  # that file alone is the founder's alone
        ("road/x/attack_identity.toml", SAF, "WALL-RULE"),
        ("packages/spine/CLAUDE.md", F, "WALL-LAW"),
        ("session/harness/claude-code.md", F, "WALL-LAW"),  # the entry file sends an agent there at its start
        ("session/harness", F, "WALL-LAW"),  # ...and a file or a link named like that folder, in any letter case
        ("session/Harness", F, "WALL-LAW"),
        ("Session/HARNESS", F, "WALL-LAW"),
        ("session/harness.md", NONE, "PROSE"),
        ("PROMPTS_RATIFICATION.md", SP, "WALL-WORDS"),
        (T + "test_prompts.py", SP, "WALL-WORDS"),  # a pinning test is a wall
        # the bare name of one of his folders (a file or a link named like it), and its letter-case twin
        ("sheets", F, "WALL-FOUNDER"),
        ("Sheets", F, "WALL-FOUNDER"),
        ("exchange/founder-lane", F, "WALL-FOUNDER"),
        ("exchange/Founder-Lane", F, "WALL-FOUNDER"),
        ("exchange/sealed-lane", F, "WALL-FOUNDER"),
        ("EXCHANGE/Sealed-Lane", F, "WALL-FOUNDER"),
        ("sheets.md", NONE, "PROSE"),  # ...and no more than the bare name
        ("exchange/notes.md", NONE, "PROSE"),
        # a letter-case twin of a wall path, a leading ./, a doubled slash, a detour: read as the wall path
        ("SHEETS/a.txt", F, "WALL-FOUNDER"),
        ("Exchange/Founder-Lane/a.md", F, "WALL-FOUNDER"),
        ("claude.md", F, "WALL-LAW"),
        ("./CLAUDE.md", F, "WALL-LAW"),
        ("././.GitHub/workflows/x.yml", SAF, "WALL-RULE"),
        ("road//tier.py", SAF, "WALL-RULE"),
        ("sheets//a.md", F, "WALL-FOUNDER"),
        (T[:-1] + "//test_policy_floors.py", SAP, "FLOOR-TEST"),  # a doubled slash must not turn a probe into a plain test
        ("design//console//DESIGN.md", SP, "WALL-WORDS"),
        ("web/../Road/tier.py", SAF, "WALL-RULE"),
        (T + "TEST_policy_floors.py", SAP, "FLOOR-TEST"),
        # #748: a file that tells git what bytes to write at checkout can rewrite a wall file's bytes in every clone, at
        # any level and in any case: the founder's, with the suite and the attack (#959 keeps its weight)
        (".gitattributes", SAF, "WALL-RULE"),
        ("design/console/.gitattributes", SAF, "WALL-RULE"),  # a prose folder that holds his ratified words
        ("Design/Console/.GITATTRIBUTES", SAF, "WALL-RULE"),
        (T + ".gitattributes", SAF, "WALL-RULE"),
        (".lfsconfig", SAF, "WALL-RULE"),                       # it steers the lfs filter the agents' machine requires
        ("web/src/.lfsconfig", SAF, "WALL-RULE"),
        ("road/.gitattributes", SAF, "WALL-RULE"),              # under road/: his
        # #916's and #954's road/runner/: his, as all of road/ (the second attack)
        ("road/runner/guest-fixture/provision/provision.py", SAF, "WALL-RULE"),
        ("road/runner/guest-fixture/provision/README.md", SAF, "WALL-RULE"),
        ("road/runner/test_watch_route.py", SAF, "WALL-RULE"),
        ("road/runner/job_input.py", SAF, "WALL-RULE"),
        ("road/runner/device-install/x.sh", SAF, "WALL-RULE"),
        ("road/runner/host-job/x.py", SAF, "WALL-RULE"),
        ("road/runner/claude.md", SAF, "WALL-RULE"),          # the second attack's paths: his, and seen (`/road/`)
        ("road/runner/.claude", SAF, "WALL-RULE"),
        ("road/runner/x/.codex", SAF, "WALL-RULE"),
        # #959, the attack's lines A and C: inside road/ nothing a rule program could load in place of its own code is
        # handed over: a package folder, a cached or compiled module, a file named like a standard module, a new file
        ("road/scan/__init__.py", SAF, "WALL-RULE"),
        ("road/codeowners/__init__.py", SAF, "WALL-RULE"),
        ("road/__pycache__/scan.cpython-312.pyc", SAF, "WALL-RULE"),
        ("road/__pycache__/codeowners.cpython-314.pyc", SAF, "WALL-RULE"),
        ("road/scan.abi3.so", SAF, "WALL-RULE"),
        ("road/json.cpython-312-x86_64-linux-gnu.so", SAF, "WALL-RULE"),
        ("road/json.py", SAF, "WALL-RULE"),
        ("road/json/__init__.py", SAF, "WALL-RULE"),
        ("road/selectors.py", SAF, "WALL-RULE"),
        ("road/sitecustomize.py", SAF, "WALL-RULE"),
        ("road/new_program.py", SAF, "WALL-RULE"),
        ("road/suite/__init__.py", SAF, "WALL-RULE"),
        ("road/suite.pyc", SAF, "WALL-RULE"),
        ("road/__pycache__/suite.cpython-312.pyc", SAF, "WALL-RULE"),
        ("road/suite.py/x", SAF, "WALL-RULE"),
        ("road/runner.py", SAF, "WALL-RULE"),
        ("road/runner", SAF, "WALL-RULE"),                   # a file where the runner's folder was
        ("road/test_approve_attack_a.py", SAF, "WALL-RULE"),
        ("Road/Weekly.py", SAF, "WALL-RULE"),
        # a check whose name is one of his own paths' keeps the checks' suite and attack (line C, C2)
        (".github/workflows/sync-DOSSIER.yml", SAF, "WALL-FOUNDER"),
        (".github/workflows/.env-sync.yml", SAF, "WALL-FOUNDER"),
        (".github/actions/send/DOSSIER.yml", SAF, "WALL-FOUNDER"),
        ("road/runner/service/DOSSIER.pl", SAF, "WALL-FOUNDER"),
        (".claude/hooks/x-DOSSIER.sh", SAF, "WALL-FOUNDER"),
        ("packages/web/.claude/hooks/.env.sh", SAF, "WALL-FOUNDER"),
        ("road/.env", SAF, "WALL-FOUNDER"),
        ("x/DOSSIER/y.md", F, "WALL-FOUNDER"),               # outside the checks: his alone, as before
        (".github/workflows/runner-fixture-provision.yml", SAF, "WALL-RULE"),
        (".github/workflows/runner-guest-image.yml", SAF, "WALL-RULE"),
        (".github/workflows/runner-guest-jobs.yml", SAF, "WALL-RULE"),
        ("road/landing_guard.py", SAF, "WALL-RULE"),                   # the transition's guard (B-2): his
        (".gitmodules", SA, "UNKNOWN"),                           # measured: no effect on what a clone writes
        (".mailmap", SA, "UNKNOWN"),                              # measured: no effect on what a clone writes
        ("docs/gitattributes.md", NONE, "PROSE"),                 # a document about it is a document
        # #721: a path that runs THROUGH a wall file's name (a folder where the file was), or a file, link or
        # submodule named like a folder that holds a wall (in its place), is that wall, in any letter case or
        # Unicode form a file system may fold; it carries its own class's needs too
        ("claude.md/notes.md", F, "WALL-LAW"),
        ("CLAUDE.md/notes.md", F, "WALL-LAW"),
        (T + "test_appeals.py.", SA, "FLOOR"),      # a floor's place: off trust's ladder, though PRODUCT asks as much
        ("docs/Agents.md/x.ts", SAF, "WALL-LAW"),   # its own class (UNKNOWN) asks the suite and the attack
        ("review.md/a.md", SAF, "WALL-RULE"),
        ("product_rulings.md/a.md", SP, "WALL-WORDS"),
        ("db/apply_harness.PY/x.md", SAP, "FLOOR-TEST"),
        ("ROAD", SAF, "WALL-RULE"),
        ("road", SAF, "WALL-RULE"),
        (".GitHub", SAFP, "WALL-RULE"),              # holds both WALL-RULE (.github/workflows/**) and WALL-CHECKS (.github/**)
        ("x/.Claude", SAF, "WALL-RULE"),
        ("DB", SAP, "FLOOR-TEST"),
        ("Session", SAF, "WALL-LAW"),                # its own class (UNKNOWN) asks the suite and the attack
        ("Docs/notes.md", NONE, "PROSE"),            # its files join docs/ and stand in no wall: the SCAN refuses the twin
        ("\u017fheets/a.md", F, "WALL-FOUNDER"),     # the long s: this machine reads it as sheets
        ("GOAL.md.", SAF, "WALL-LAW"),               # a trailing dot: Windows reads it as GOAL.md
        ("CLAU\u200cDE.md", F, "WALL-LAW"),          # a zero-width character: some file systems ignore it
        ("\uff23LAUDE.md", F, "WALL-LAW"),           # a fullwidth letter: folded, to be stricter than any file system
        ("se\u017fsion/harne\u00df", SAF, "WALL-LAW"),  # the long and the sharp s: this machine reads them as s and ss
        ("CLAUDE\u0301.md", NONE, "PROSE"),          # an accent is a letter of its own: no file system reads it away
        ("evidence/CLAUDE/x.md", NONE, "PROSE"),     # ...nor a name that only begins like the wall's
        # a control character in a name: never a light class, and still a wall under a wall
        ("evidence/a\nb.md", SA, "UNKNOWN"),
        ("evidence/a\tb.md", SA, "UNKNOWN"),
        ("README\x7f.md", SA, "UNKNOWN"),
        ("sheets/a\nb.md", F, "WALL-FOUNDER"),
        # case matters outside the walls and floors: a twin of a light path is not that path
        ("Evidence/x.md", NONE, "PROSE"),  # ...but any .md is prose
        ("Evidence/x.txt", SA, "UNKNOWN"),
        # the five floor probes: four test modules and the schema's harness (its refusal probes)
        ("db/apply_harness.py", SAP, "FLOOR-TEST"),
        ("db/apply_probe_example.py", SA, "TEST"),
        ("db/nested/apply_probe_example.py", SA, "PRODUCT"),
        ("DB/Apply_Harness.py", SAP, "FLOOR-TEST"),
        (T + "test_policy_floors.py", SAP, "FLOOR-TEST"),
        (T + "test_appeal_permanence.py", SAP, "FLOOR-TEST"),
        (T + "test_schema_immutability.py", SAP, "FLOOR-TEST"),
        (T + "test_fictional_register.py", SAP, "FLOOR-TEST"),
        # the floor: the tests that keep a promise
        (T + "test_appeals.py", SA, "FLOOR"),
        (T + "Test_Appeals.py", SA, "FLOOR"),
        (T + "test_pii.py", SA, "FLOOR"),
        ("web/src/ReportPage.test.tsx", SA, "FLOOR"),
        # every other test
        (T + "test_api.py", SA, "TEST"),
        (T + "test_brand_new.py", SA, "TEST"),
        (T + "deep/test_brand_new.py", SA, "TEST"),
        ("web/src/console/New.test.tsx", SA, "TEST"),
        (T + "db_util.py", SA, "PRODUCT"),
        (T + "corpus/new_shapes.json", SA, "PRODUCT"),
        # product, instrument, prose, tool
        ("packages/spine/notify/send.py", SA, "PRODUCT"),
        ("db/migrations/0140_x.sql", SA, "PRODUCT"),
        ("web/package-lock.json", SA, "PRODUCT"),
        ("Dockerfile", SA, "PRODUCT"),
        (".dockerignore", SA, "PRODUCT"),
        ("verifier/verify_libration_export.py", SA, "PRODUCT"),
        ("verifier/EXPORT_FORMAT.md", SA, "PRODUCT"),  # a document inside product is product, not prose
        ("infra/rds.tf", SA, "PRODUCT"),
        ("infra/README.md", SA, "PRODUCT"),
        ("evals/tranche/run_tranche.py", SA, "PRODUCT"),
        # the retired names: a change at one is attacked (twelve of them are names in the tests folder)
        ("tools/landing/gate.py", SA, "INSTRUMENT"),
        ("tools/landing/engine.py", SA, "INSTRUMENT"),
        (T + "test_landing_engine.py", SA, "INSTRUMENT"),
        (T + "test_archmap.py", SA, "INSTRUMENT"),
        (T + "test_session_tool.py", SA, "INSTRUMENT"),
        (T + "test_new_name.py", SA, "TEST"),  # ...as a new name beside them is
        ("fix_plan.md", NONE, "PROSE"),
        ("evidence/doors/x/README.md", NONE, "PROSE"),
        ("docs/anything.md", NONE, "PROSE"),
        ("session/STATE.toml", NONE, "PROSE"),
        ("tools/seed.py", NONE, "TOOL"),
        ("crucible/boot.sh", NONE, "TOOL"),
    ]

    def test_a_path_no_clone_can_write_asks_the_founder_and_is_never_shown(self):
        """#747. A path over the bound (512 bytes whole, 255 bytes a name, in the longer of the stored and the decomposed
        form; a name git refuses) can keep every wall from arriving: the tier asks the founder, the suite and an attack,
        and never shows the name (a founder's path may be the long one). At the bound, a document is a document."""
        def path_of(n):  # exactly n bytes: names of 255 bytes, the last one ending in `.md`
            segs, left = [], n
            while left > 255:
                segs.append("b" * 255); left -= 256
            if left < 4:
                k = 4 - left; segs[-1] = segs[-1][:-k]; left += k
            return "/".join(segs + ["c" * (left - 3) + ".md"])
        self.assertEqual([len(path_of(n).encode()) for n in (512, 513)], [512, 513])
        for long in (path_of(513), "notes/" + "n" * 253 + ".md", "notes/" + "/".join([chr(0xE9) * 120] * 2) + "/a.md",
                     "notes/" + chr(0x3B0) * 100 + ".md", "notes/" + chr(0x6587) * 86, "n/" + chr(0x1D6) * 86 + ".md",
                     "notes/.git/x.md", "notes/GIT~1/x.md"):
            with self.subTest(path=ascii(long)[:60]):
                r = tier.compute([("A", long)], M)
                self.assertEqual(needs_of([("A", long)]), SAF)
                self.assertNotIn(long, json.dumps(r, ensure_ascii=False))
        for fine in (path_of(512), "notes/" + "n" * 252 + ".md", "notes/" + chr(0xE9) * 120 + ".md"):
            self.assertEqual((tier.classify(fine, M)[0], needs_of([("A", fine)])), ("PROSE", NONE))

    def test_table(self):
        """The weight of a path is the same whatever was done to it: added, modified, deleted, type changed."""
        for path, needs, klass in self.TABLE:
            for status in "AMDT?":
                with self.subTest(path=path, status=status):
                    self.assertEqual(tier.classify(path, M)[0], klass)
                    self.assertEqual(needs_of([(status, path)]), needs)

    def test_a_change_to_the_checks_is_attacked_whatever_trust_says(self):
        widened = dict.fromkeys(tier.NEEDS, "AFTER")  # even told that every class is widened
        for path, asked in (("road/decide.py", "founder"), (".github/workflows/road.yml", "founder"), ("REVIEW.md", "founder"),
                            ("road/tier.py", "founder"), ("road/path_map.toml", "founder"),
                            (".github/workflows/checks.yml", "founder"), (".github/actions/x.yml", "approval"),
                            ("evals/run_evals.py", "approval"),
                            ("road/suite.py", "founder"), ("road/scan.py", "founder"), ("road/trust.py", "founder")):
            for states in (None, widened):
                r = tier.compute([("M", path)], M, states)
                self.assertEqual(r["needs"], {"suite": True, "attack": True, "founder": asked == "founder",
                                              "approval": asked == "approval", "attack_after_merge": False}, path)
                self.assertEqual(r["reasons"]["attack"], [path])
        self.assertNotIn("WALL-CHECKS", tier.LADDER_CLASSES)
        # the one exempt check path, alone: the founder and no attack; with any other check path: the attack again
        for identity in ("road/attack_identity.toml", "road/approval_identity.toml"):
            alone = tier.compute([("M", identity)], M, widened)
            self.assertEqual(alone["needs"], {"suite": False, "attack": False, "founder": True, "approval": False,
                                              "attack_after_merge": False})
            self.assertEqual(alone["classes"], {"WALL-LAW": 1})
            both = tier.compute([("M", identity), ("M", "road/decide.py")], M, widened)
            self.assertEqual(both["needs"], {"suite": True, "attack": True, "founder": True, "approval": False,
                                             "attack_after_merge": False})

    def test_nothing_that_can_sit_in_a_tests_folder_is_lighter_than_attack(self):
        """A run over the map itself. Every rule's glob is filled and placed under the folders the suite and the
        web tests run from; whatever class the road then gives a path there must need attack. The only rules that
        give a class without attack there are the eleven below, and each of those asks for an approval: the four
        pinning tests (an approver's and the suite), the three any-place rules of his own wall and the four of the
        entry files (his). No rule gives such a path a class that needs neither a reviewer nor an approval."""
        dirs = [T, T + "deep/", "packages/other/tests/", "packages/other/tests/a/b/", "web/src/", "web/src/console/"]

        def fillings(glob):
            many = [""]
            for piece, options in (("**/", ["", "x/"] + dirs), ("**", ["x", "x/y", "spine/tests/test_x.py", "src/a.test.tsx"]),
                                   ("*", ["x", "test_x", "a.test", "spine", "src"]), ("?", ["x"])):
                glob = glob.replace(piece, "\0" + str(len(many)) + "\0")
                many.append(options)
            parts = [many[int(tok)] if i % 2 else [tok] for i, tok in enumerate(glob.split("\0"))]
            out = [""]
            for options in parts:
                out = [o + x for o in out for x in options][:600]
            return out

        def under(path):
            seg = (tier._norm(path) or "").split("/")
            return (len(seg) >= 4 and seg[0] == "packages" and seg[2] == "tests") or (len(seg) >= 3 and seg[:2] == ["web", "src"])
        samples = {d + n for d in dirs for n in ("test_new_name.py", "helper.py", "conftest.py", "data.json", "notes.md", "a.ts",
                                                 "new.test.tsx", "README.md", "seed.py", "boot.sh", "check_x.py", "loop.sh")}
        for r in M["rules"]:
            for s in fillings(r["glob"]):
                samples |= {s} | {d + s for d in dirs} | {d + s.rsplit("/", 1)[-1] for d in dirs}
        inside = [s for s in samples if under(s)]
        self.assertGreater(len(inside), 5000)
        light = {}
        for path in inside:
            klass, rule = tier.classify(path, M)
            if "attack" not in tier.NEEDS[klass]:
                light.setdefault(rule["glob"], set()).add(klass)
                self.assertTrue({"founder", "approval"} & set(tier.NEEDS[klass]), path)  # never neither a reviewer nor an approval
        self.assertEqual({g: sorted(k) for g, k in light.items()}, {
            T + "test_prompts.py": ["WALL-WORDS"], T + "test_notice_templates.py": ["WALL-WORDS"],
            T + "test_console_panel_sentences.py": ["WALL-WORDS"], T + "test_console_lexicon.py": ["WALL-WORDS"],
            "**DOSSIER**": ["WALL-FOUNDER"], "**/.env*": ["WALL-FOUNDER"], "**/.env*/**": ["WALL-FOUNDER"],
            "**/CLAUDE.md": ["WALL-LAW"], "**/AGENTS.md": ["WALL-LAW"], "**/CLAUDE.*.md": ["WALL-LAW"], "**/AGENTS.*.md": ["WALL-LAW"]})
        # and the classes themselves: all that a rule under a tests folder can give, but the founder's, need attack
        for klass in ("TEST", "PRODUCT", "INSTRUMENT", "FLOOR", "FLOOR-TEST", "WALL-CHECKS", "WALL-RULE", "UNKNOWN"):
            self.assertIn("attack", tier.NEEDS[klass], klass)
        self.assertEqual(tier.LADDER_CLASSES, ("PRODUCT", "TEST"))  # a retired name is off the ladder: attacked before the merge

    def test_the_cases_the_amendments_review_ran(self):
        needs = lambda *paths: needs_of([("A", p) for p in paths])  # noqa: E731
        self.assertEqual(needs("AGENTS.override.md", "CLAUDE.local.md"), F)   # was: PROSE 2, only the fast checks
        self.assertEqual(needs("exchange/SEATED_SENTENCES_2026-09-24.md", "packages/spine/api/receipt_door.py"), SAP)  # was: no founder
        self.assertEqual(needs("exchange/notes.md"), NONE)
        self.assertEqual(needs("ARCHITECTURE.md"), SA)                        # was: PROSE
        self.assertEqual(needs("DECISIONS.md"), SA)
        self.assertEqual(needs("ARCHITECTURE.md", "DECISIONS.md", "docs/notes.md"), SA)  # and not the founder
        # its second reading: a new module at a retired test name was class INSTRUMENT, the suite alone
        self.assertEqual(needs(T + "test_archmap.py"), SA)
        self.assertEqual(needs(T + "test_session_tool.py"), SA)
        self.assertEqual(needs("WIRE_GATE_CHECKLIST.md"), SP)
        self.assertEqual(needs("exchange/MERGED_DRAFTS_PROPOSAL.md"), SP)

    def test_a_new_test_file_needs_attack(self):
        """A brand-new, undecorated test module is not free of the reviewer: only trust lightens a test."""
        for path in (T + "test_a_new_promise.py", "web/src/console/BrandNew.test.tsx"):
            r = tier.compute([("A", path)], M)
            self.assertEqual(r["classes"], {"TEST": 1})
            self.assertEqual(r["needs"], {"suite": True, "attack": True, "founder": False, "approval": False,
                                          "attack_after_merge": False})
            self.assertEqual(r["reasons"]["attack"], [path])

    def test_no_changed_file_is_ever_read(self):
        """No content of a change, no line count, no second version: the programs have no call that could read a
        blob. (The one content read is --tree: the test files of the base's checkout, never a changed path.)"""
        for name in ("tier.py", "trust.py"):
            with open(os.path.join(HERE, name), encoding="utf-8") as fh:
                source = fh.read()
            for word in ("numstat", "cat-file", '"show"', '"blame"', "import ast", "--raw", "--patch"):
                self.assertNotIn(word, source, f"{name}: {word}")
            self.assertEqual(source.count("--end-of-options"), 1, name)  # its one git call that takes a revision
            self.assertEqual(source.count('"git"'), 1, name)
        self.assertFalse(hasattr(tier, "only_adds_tests") or hasattr(tier, "weigh") or hasattr(tier, "VARIANTS"))

    def test_the_report(self):
        r = tier.compute([("M", "sheets/private name.md"), ("A", "zzz/new.bin"), ("M", T + "test_api.py"),
                          ("M", "fix_plan.md")], M)
        self.assertEqual(r["classes"], {"PROSE": 1, "TEST": 1, "UNKNOWN": 1, "WALL-FOUNDER": 1})
        self.assertEqual(r["needs"], {"suite": True, "attack": True, "founder": True, "approval": False,
                                      "attack_after_merge": False})
        self.assertEqual(r["unknown_paths"], ["zzz/new.bin"])
        self.assertEqual(r["reasons"]["founder"], ["<founder's path: sheets/**>"])  # named by its rule only
        self.assertNotIn("private name", json.dumps(r))
        self.assertEqual(sorted(r), ["classes", "line", "needs", "reasons", "unknown_paths"])
        many = tier.compute([("M", f"packages/spine/m{i}.py") for i in range(9)], M)
        self.assertEqual(len(many["reasons"]["suite"]), 3)
        free = tier.compute([("M", "fix_plan.md")], M)
        self.assertEqual(free["needs"], dict.fromkeys(tier.FLAGS, False))
        self.assertEqual(free["reasons"], {})
        self.assertIn("only the fast checks", free["line"])
        self.assertIn("only the fast checks", tier.compute([], M)["line"])


class WhoIsAsked(unittest.TestCase):
    """#959: the founder keeps his own paths, the law and the files that say who must approve; an approver's
    status is asked for the other checks, his words as implemented and the floors' probes. Driven through
    `tier.py --changes`, as a process, the way road/check-fast runs it."""

    def tier(self, *paths):
        with tempfile.NamedTemporaryFile("w", suffix=".changes", encoding="utf-8") as fh:
            fh.writelines(f"M\t{p}\n" for p in paths); fh.flush()
            done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "tier.py"), "--changes", fh.name],
                                  capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def asked(self, *paths):
        out = self.tier(*paths)
        return tuple(f for f in ("suite", "attack", "founder", "approval", "attack_after_merge") if out["needs"].get(f)), out

    def test_the_table(self):
        self.assertEqual(tier.FLAGS, ("suite", "attack", "founder", "approval", "attack_after_merge"))
        self.assertEqual({k: tier.NEEDS[k] for k in WALLS}, {
            "WALL-FOUNDER": ("founder",), "WALL-LAW": ("founder",), "WALL-RULE": ("suite", "attack", "founder"),
            "WALL-CHECKS": ("suite", "attack", "approval"), "WALL-WORDS": ("suite", "approval"),
            "FLOOR-TEST": ("suite", "attack", "approval")})
        self.assertFalse([k for k, v in tier.NEEDS.items() if "founder" in v and "approval" in v])  # one asker per class

    def test_the_files_that_say_who_must_approve_the_law_and_his_paths_ask_for_the_founder_and_no_approval(self):
        for path in WALLS["WALL-RULE"] + ["Road/Decide.py", ".GitHub/Workflows/Road.yml", "Review.md", "\uff52oad/tier.py"]:
            with self.subTest(path=path):
                got, out = self.asked(path)
                self.assertEqual(got, SAF)
                self.assertEqual(out["classes"], {"WALL-RULE": 1})
                self.assertIn("needs the fast checks and suite, attack, founder", out["line"])
        for path in ("3_Engineering.md", "OPERATIONS.md", "CLAUDE.md", "AGENTS.md", "APPROVAL.md", "Approval.md",
                     "road/approval_identity.toml", "road/attack_identity.toml", "sheets/a.md", "x/MY_DOSSIER.md"):
            with self.subTest(path=path):
                self.assertEqual(self.asked(path)[0], F)

    def test_the_other_checks_his_words_and_the_probes_ask_for_an_approval_and_not_the_founder(self):
        for path, want in ((".github/actions/x/action.yml", SAP), ("evals/run_evals.py", SAP),
                           ("PROMPTS_RATIFICATION.md", SP), (T + "test_prompts.py", SP),
                           ("design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html", SP),
                           ("db/apply_harness.py", SAP), (T + "test_policy_floors.py", SAP)):
            with self.subTest(path=path):
                got, out = self.asked(path)
                self.assertEqual(got, want)
                self.assertEqual(out["reasons"]["approval"], [path])
                self.assertNotIn("founder", out["reasons"])
                self.assertIn("approval", out["line"])

    def test_a_handed_over_wall_in_another_letter_case_or_unicode_form_still_asks_for_the_approval(self):
        for path, want in ((".GITHUB/actions/x.yml", SAP), ("\uff45vals/run_evals.py", SAP),
                           ("ev\u200bals/run_evals.py", SAP), ("Prompts_Ratification.md", SP),
                           ("DB/Apply_Harness.py", SAP), (T + "TEST_Policy_Floors.py", SAP), ("EVALS/run_evals.py", SAP),
                           ("design/console/variants/lock-candidate-the-quiet-cockpit.HTML", SP)):
            with self.subTest(path=path):
                self.assertEqual(self.asked(path)[0], want)

    def test_a_harnesss_settings_keep_todays_weight_and_ask_for_the_founder_and_no_approval(self):
        """Suite, attack and founder, as before this change: hooks and skills are code that runs in a session."""
        for path in (".claude/settings.json", ".claude/hooks/guard.sh", "web/.claude/skills/x/run.py", ".mcp.json",
                     "packages/spine/.mcp.json", ".codex/config.toml", "x/.codex/hooks.toml", ".CLAUDE/Settings.json",
                     "road/.mcp.json", ".github/.claude/settings.json", "road/x/.codex/config.toml"):
            with self.subTest(path=path):
                got, out = self.asked(path)
                self.assertEqual(got, SAF)
                self.assertNotIn("approval", out["reasons"])

    def test_a_rule_file_and_a_handed_over_path_together_ask_for_all_four(self):
        got, out = self.asked("road/tier.py", "evals/run_evals.py")
        self.assertEqual(got, SAFP)
        self.assertEqual(out["classes"], {"WALL-CHECKS": 1, "WALL-RULE": 1})
        self.assertIn("needs the fast checks and suite, attack, founder, approval", out["line"])
        self.assertEqual(self.asked("APPROVAL.md", "PROMPTS_RATIFICATION.md")[0], ("suite", "founder", "approval"))
        # one path where two walls meet is read as the rule file: the founder's need is never lost
        for path, want in ((".github", SAFP), (".github/workflows", SAFP), ("road", SAF), ("Road", SAF), ("road/suite.py/x", SAF)):
            with self.subTest(path=path):
                got, out = self.asked(path)
                self.assertEqual(got, want)
                self.assertEqual(out["classes"], {"WALL-RULE": 1})


class NamedByATest(unittest.TestCase):
    """--tree: a free path (PROSE, TOOL) that a test of the base names needs the suite."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.tree = t = cls.tmp.name
        for path, text in (("packages/spine/tests/test_reads.py", 'DOC = ROOT / "ARCHITECTURE.md"\nrun("tools/seed.py")\n'),
                           ("packages/spine/tests/deep/helper.py", 'open("exchange/SEATED_SENTENCES.md")\n'),
                           ("web/src/a/B.test.tsx", "import guide from '../../../design/GUIDE.md?raw'\n"),
                           ("packages/spine/notify/send.py", 'open("fix_plan.md")  # product code is not a test\n'),
                           ("web/src/a/B.tsx", "CHANGELOG.md\n"),
                           # test files whose own names are under the founder's wall: never opened
                           ("packages/spine/tests/test_the_DOSSIER.py", 'open("CHANGELOG.md")\n'),
                           ("packages/spine/tests/.env.py", 'open("fix_plan.md")\n')):
            os.makedirs(os.path.dirname(os.path.join(t, path)), exist_ok=True)
            with open(os.path.join(t, path), "w", encoding="utf-8") as fh:
                fh.write(text)
        cls.opened, real = [], open

        def spy(file, *a, **k):
            cls.opened.append(str(file))
            return real(file, *a, **k)
        tier.open = spy  # the module's own name `open`: every file read_tests opens goes through it
        try:
            cls.tests = tier.read_tests(t, M)
        finally:
            del tier.open

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_only_the_test_files_are_read(self):
        self.assertEqual(sorted(self.tests), ["packages/spine/tests/deep/helper.py", "packages/spine/tests/test_reads.py",
                                              "web/src/a/B.test.tsx"])
        self.assertEqual(sorted(os.path.relpath(p, self.tree) for p in self.opened), sorted(self.tests))  # and no other file
        self.assertFalse([p for p in self.opened if "DOSSIER" in p or ".env" in p])
        with tempfile.TemporaryDirectory() as empty, self.assertRaises(ValueError):
            tier.read_tests(empty, M)

    def test_a_test_file_that_is_a_symbolic_link_is_not_followed(self):
        with tempfile.TemporaryDirectory() as tree, tempfile.TemporaryDirectory() as outside:
            folder = os.path.join(tree, "packages", "spine", "tests")
            os.makedirs(folder); os.makedirs(os.path.join(tree, "web", "src"))
            with open(os.path.join(folder, "test_real.py"), "w", encoding="utf-8") as fh:
                fh.write('open("GUIDE.md")\n')
            with open(os.path.join(outside, "secret.py"), "w", encoding="utf-8") as fh:
                fh.write('open("CHANGELOG.md")\n')
            os.symlink(os.path.join(outside, "secret.py"), os.path.join(folder, "test_link.py"))   # out of the tree
            os.symlink("test_real.py", os.path.join(folder, "test_twin.py"))                       # and inside it
            os.symlink(os.path.join(outside, "secret.py"), os.path.join(tree, "web", "src", "a.test.ts"))
            tests = tier.read_tests(tree, M)
            self.assertEqual(sorted(tests), ["packages/spine/tests/test_real.py"])
            self.assertIsNone(tier.named_by("CHANGELOG.md", tests))
            os.remove(os.path.join(folder, "test_real.py"))  # only links are left: no test file to read
            with self.assertRaises(ValueError):
                tier.read_tests(tree, M)

    def test_the_lookup_answers_as_a_search_of_every_test_would(self):
        """The words of the tests are collected once; each answer must be the one a plain search gives: the first
        test file, in order, whose text holds the path or its base name."""
        def plain(path, tests):
            needles = {n for n in (tier._norm(path) or path, path.rstrip("/").rsplit("/", 1)[-1]) if n}
            return next((rel for rel, text in tests.items() if any(n in text for n in needles)), None)
        paths = ["ARCHITECTURE.md", "docs/TECTURE.md", "tools/seed.py", "seed.py", "x/eed.py", "y/tools", "design/GUIDE.md",
                 "x/GUIDE.md?raw", "E.md", "MD", "notes.md", "exchange/SEATED_SENTENCES.md", "z/SENTENCES.md", "a/b/c",
                 "run", "open", "x/(", "x y.md", "x/ROOT / \"ARCHITECTURE.md", "x/it's.md", "a/", "/", "", "raw'", "from"]
        for path in paths:
            with self.subTest(path=path):
                self.assertEqual(tier.named_by(path, self.tests), plain(path, self.tests))
        self.assertEqual((len(paths), sum(1 for p in paths if plain(p, self.tests))), (25, 20))  # named and not named, both kinds

    def test_table(self):
        named = "named by packages/spine/tests/"
        for path, tests, needs, reason in (
                ("ARCHITECTURE.md", self.tests, SA, None),                            # PRODUCT at the root: by its class
                ("docs/ARCHITECTURE.md", self.tests, S, named + "test_reads.py"),     # PROSE, named by its base name
                ("docs/old/ARCHITECTURE.md", self.tests, S, named + "test_reads.py"),  # ...or by its base name
                ("tools/seed.py", self.tests, S, named + "test_reads.py"),             # TOOL
                ("exchange/SEATED_SENTENCES.md", self.tests, S, named + "deep/helper.py"),
                ("design/GUIDE.md", self.tests, S, "named by web/src/a/B.test.tsx"),
                ("fix_plan.md", self.tests, NONE, None),       # named by product code only: not by a test
                ("CHANGELOG.md", self.tests, NONE, None),
                ("evidence/x/notes.md", self.tests, NONE, None),
                ("docs/ARCHITECTURE.md", None, NONE, None),    # without --tree nothing changes
                ("evidence/x/notes.md", tier.UNREADABLE, S, "could not be scanned"),  # the scan cannot run: fail closed
                ("tools/seed.py", tier.UNREADABLE, S, "could not be scanned"),
                (T + "test_api.py", tier.UNREADABLE, SA, None),  # only the free classes are touched by --tree
                ("tools/landing/gate.py", self.tests, SA, None)):
            with self.subTest(path=path, tests=type(tests).__name__):
                r = tier.compute([("M", path)], M, None, tests)
                self.assertEqual(tuple(f for f in tier.FLAGS if r["needs"][f]), needs)
                if reason:
                    self.assertEqual(len(r["reasons"]["suite"]), 1)
                    self.assertIn(reason, r["reasons"]["suite"][0])

    def test_the_command_line(self):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8") as fh:
            fh.write("M\tdocs/ARCHITECTURE.md\n"); fh.flush()
            for extra, suite in (((), False), (("--tree", self.tree), True), (("--tree", self.tree + "/absent"), True)):
                out = io.StringIO()
                with contextlib.redirect_stdout(out):
                    self.assertEqual(tier.cli(["--changes", fh.name, *extra]), 0)
                self.assertEqual(json.loads(out.getvalue())["needs"]["suite"], suite, extra)


class ChangesFile(unittest.TestCase):
    def read(self, text):
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="") as fh:
            fh.write(text); fh.flush()
            return tier.read_changes_file(fh.name)

    def test_lines(self):
        """The optional line counts are read and not used; one trailing CR is dropped; every line counts."""
        got = self.read(f"M\ta.py\nA\tb.py\t5\t0\nM\tc.bin\t-\t-\nM\t{T}test_api.py\t9\t0\n\nM\tCLAUDE.md\r\n")
        self.assertEqual(got, [("M", "a.py"), ("A", "b.py"), ("M", "c.bin"), ("M", T + "test_api.py"), ("M", "CLAUDE.md")])
        self.assertEqual(needs_of(got[3:4]), SA)
        self.assertEqual(needs_of(got[4:]), F)
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="") as fh:  # every line is judged, not the first only
            fh.write("M\tfix_plan.md\nM\tevidence/x.md\nM\t3_Engineering.md\n"); fh.flush()
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                self.assertEqual(tier.cli(["--changes", fh.name]), 0)
            self.assertEqual(json.loads(out.getvalue())["needs"]["founder"], True)
            self.assertEqual(json.loads(out.getvalue())["classes"], {"PROSE": 2, "WALL-LAW": 1})

    def test_a_rename_is_a_delete_and_an_add(self):
        got = self.read(f"R087\t{T}test_policy_floors.py\t{T}test_floors_moved.py\n")
        self.assertEqual(got, [("D", T + "test_policy_floors.py"), ("A", T + "test_floors_moved.py")])
        self.assertEqual(needs_of(got), SAP)
        self.assertEqual(needs_of(got[1:]), SA)  # without the delete, the new name alone is no wall
        self.assertEqual(self.read("C100\ta.py\tb.py\n"), [("A", "b.py")])

    def test_a_line_that_cannot_be_read_stops_the_program(self):
        """Never one UNKNOWN path: a wall path could be on that line. The program exits 2."""
        for text in ("M\tsheets/a\tb.md\n", "M\troad/a\tb.py\n", "no tab at all\n", "\tx.md\n", "M  3_Engineering.md\n",
                     "r100\t3_Engineering.md\tx.md\n", "m\tCLAUDE.md\n", "M\tevidence/a.md\t1\n", "M\tevidence/a.md\tfive\t0\n",
                     "M\tCLAUDE.md\r\r\n", "M\tCLA\rUDE.md\n", "R100\tonly-one-name.md\n", "M\told.md\tnew.md\n", "M\t\n",
                     "MM\tx.md\n", "M\tfix_plan.md\nsecond line is broken\n"):
            with self.subTest(text=text):
                with self.assertRaises(ValueError):
                    self.read(text)
                with tempfile.NamedTemporaryFile("w", encoding="utf-8", newline="") as fh:
                    fh.write(text); fh.flush()
                    out = io.StringIO()
                    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                        self.assertEqual(tier.cli(["--changes", fh.name]), 2)
                    self.assertEqual(out.getvalue(), "")


def sha(n):
    return hashlib.sha1(str(n).encode()).hexdigest()


def landing(n, paths, subject=None, defect_in=()):
    return {"commit": sha(n), "subject": subject or f"change {n} (#{n})", "pr": n,
            "defect_in": list(defect_in), "paths": list(paths)}


class Trust(unittest.TestCase):
    P, TST, DOC, FLR = "packages/spine/a.py", T + "test_api.py", "fix_plan.md", T + "test_appeals.py"

    def setUp(self):
        self.m = copy.copy(M)
        self.m["trust"] = {"widening": True, "widen_after": 3, "narrow_for": 2, "since": "0" * 40}  # the ladder, switched on

    def state(self, landings):
        return {c: v["state"] for c, v in trust.final(landings, self.m).items()}

    def test_widening_after_n(self):
        two = [landing(1, [self.P]), landing(2, [self.P, self.DOC])]
        self.assertEqual(self.state([]), {"PRODUCT": "EVERY", "TEST": "EVERY"})  # trust starts closed
        self.assertEqual(self.state(two), {"PRODUCT": "EVERY", "TEST": "EVERY"})
        self.assertEqual(self.state(two + [landing(3, [self.DOC, self.FLR])]), {"PRODUCT": "EVERY", "TEST": "EVERY"})
        self.assertEqual(self.state(two + [landing(3, [self.P])]), {"PRODUCT": "AFTER", "TEST": "EVERY"})

    def test_narrowing_on_a_revert(self):
        hist = [landing(n, [self.P, self.TST]) for n in (1, 2, 3)]
        self.assertEqual(self.state(hist), {"PRODUCT": "AFTER", "TEST": "AFTER"})
        hist.append(landing(4, [self.P], subject='Revert "change 2 (#2)" (#4)'))
        self.assertEqual(self.state(hist), {"PRODUCT": "EVERY", "TEST": "AFTER"})
        hist.append(landing(5, [self.P]))
        self.assertEqual(self.state(hist)["PRODUCT"], "EVERY")
        hist.append(landing(6, [self.P]))  # narrow_for = 2 landings in the class
        self.assertEqual(self.state(hist)["PRODUCT"], "AFTER")
        self.assertEqual(self.state(hist + [landing(7, [self.P], subject="Reverting nothing")])["PRODUCT"], "AFTER")

    def test_narrowing_on_a_trailer(self):
        hist = [landing(1, [self.TST]), landing(2, [self.P]), landing(3, [self.P]), landing(4, [self.P]),
                landing(5, [self.TST]), landing(6, [self.TST]), landing(50, [self.DOC, self.FLR])]
        self.assertEqual(self.state(hist), {"PRODUCT": "AFTER", "TEST": "AFTER"})
        for ref, want in (("#1", {"PRODUCT": "AFTER", "TEST": "EVERY"}),  # the EARLIER landing's classes narrow
                          ("#2", {"PRODUCT": "EVERY", "TEST": "AFTER"}),
                          (sha(3), {"PRODUCT": "EVERY", "TEST": "AFTER"}),
                          (sha(3)[:12], {"PRODUCT": "EVERY", "TEST": "AFTER"}),
                          ("#50", {"PRODUCT": "EVERY", "TEST": "EVERY"}),  # a landing with no PRODUCT or TEST path: both
                          ("#999", {"PRODUCT": "EVERY", "TEST": "EVERY"}),  # names no landing: both
                          ("#7", {"PRODUCT": "EVERY", "TEST": "EVERY"}),  # itself is not an earlier landing
                          ("see the thread", {"PRODUCT": "EVERY", "TEST": "EVERY"})):
            with self.subTest(ref=ref):
                self.assertEqual(self.state(hist + [landing(7, [self.DOC], defect_in=[ref])]), want)
        # a fix that names itself names no EARLIER landing: both classes, not only the one it touches
        self.assertEqual(self.state(hist + [landing(7, [self.TST], defect_in=["#7"])]), {"PRODUCT": "EVERY", "TEST": "EVERY"})

    def test_a_signal_before_the_first_widening_does_not_shorten_the_wait(self):
        hist = [landing(1, [self.P]), landing(2, [self.P], subject='Revert "change 1 (#1)" (#2)'),
                landing(3, [self.P]), landing(4, [self.P])]
        self.assertEqual(self.state(hist)["PRODUCT"], "EVERY")  # 2 clean landings: narrow_for, but never yet widened
        self.assertEqual(self.state(hist + [landing(5, [self.P])])["PRODUCT"], "AFTER")  # widen_after = 3

    def test_the_walk_gives_the_state_before_each_landing(self):
        hist = [landing(n, [self.P]) for n in (1, 2, 3, 4)]
        before = [s["PRODUCT"]["state"] for l, s, _ in trust.walk(hist, self.m)]
        self.assertEqual(before, ["EVERY", "EVERY", "EVERY", "AFTER", "AFTER"])

    def test_with_the_switch_off_no_count_widens_a_class(self):
        hundred = [landing(n, [self.P, self.TST]) for n in range(1, 101)]  # one hundred clean landings in both classes
        self.assertEqual(self.state(hundred), {"PRODUCT": "AFTER", "TEST": "AFTER"})  # the ladder, on: long since widened
        for off in (False, None, "true", 1, "on"):  # off; and whatever is not a plain true reads as off
            self.m["trust"]["widening"] = off
            final = trust.final(hundred, self.m)
            self.assertEqual({c: v["state"] for c, v in final.items()}, {"PRODUCT": "EVERY", "TEST": "EVERY"}, off)
            # the counts are still computed, and say what the state would be with the switch on
            self.assertEqual({c: (v["clean"], v["threshold"], v["counted"]) for c, v in final.items()},
                             {"PRODUCT": (100, 3, "AFTER"), "TEST": (100, 3, "AFTER")})
            self.assertEqual({s[c]["state"] for _l, s, _h in trust.walk(hundred, self.m) for c in s}, {"EVERY"})  # at no landing
        del self.m["trust"]["widening"]  # a map with no such line at all
        self.assertEqual(self.state(hundred), {"PRODUCT": "EVERY", "TEST": "EVERY"})
        self.m["trust"]["widening"] = True
        self.assertEqual(self.state(hundred), {"PRODUCT": "AFTER", "TEST": "AFTER"})

    def test_nothing_is_drawn(self):
        """Nothing a change's author can re-roll decides its attack: no hash, no draw, no pull request number."""
        self.assertFalse(hasattr(trust, "sampled_in"))
        for name in ("path_map.toml", "tier.py", "trust.py"):
            with open(os.path.join(HERE, name), encoding="utf-8") as fh:
                source = fh.read()
            self.assertNotIn("sample", source, name)
            self.assertNotIn("hashlib", source, name)
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            tier.main(["--base", "a", "--head", "b", "--pr", "5"])

    def test_a_widened_class_is_attacked_after_the_merge(self):
        after, mixed = dict.fromkeys(tier.NEEDS, "AFTER"), {"PRODUCT": "EVERY", "TEST": "AFTER"}
        prod, test, unk, floor = [("M", self.P)], [("A", self.TST)], [("A", "zzz/x.bin")], [("M", self.FLR)]
        probe = [("M", T + "test_policy_floors.py")]
        for changes, states, want in (
                (prod, None, SA),              # no trust given: every class EVERY
                (test, None, SA),
                (prod, after, LATER),          # widened: merges without the reviewer, the attack is owed after
                (test, after, LATER),
                (prod + test, after, LATER),
                (prod, mixed, SA),             # its class is EVERY
                (test, mixed, LATER),
                (prod + test, mixed, SA),      # one class EVERY holds the attack before the merge
                (prod + unk, after, SA),       # an unknown path never leaves EVERY, even told so
                (floor, after, SA),            # nor a floor test
                (prod + floor, after, SA),
                ([("M", "db/apply_harness.py")], after, SAP),   # the schema's harness is a probe
                (prod + [("M", "db/apply_harness.py")], after, SAP),
                (prod + probe, after, SAP),    # nor a floor probe
                (probe, after, SAP),
                ([("M", ".github/x.yml")] + prod, after, SAP),  # a check path is attacked before the merge, always
                ([("M", "road/tier.py")] + prod, after, SAF),   # and so is a file that says who must approve
                ([("M", "PROMPTS_RATIFICATION.md")] + prod, after, ("suite", "approval", "attack_after_merge")),  # his words need no attack
                ([("M", "tools/landing/gate.py")], after, SA),  # a retired name: attacked before the merge, off the ladder
                ([("A", T + "test_archmap.py")], after, SA),    # ...the same for a new module at a retired test name,
                ([("A", T + "test_archmap.py")] + test, after, SA),
                ([("A", T + "test_new_name.py")], after, LATER),  # where a new name beside it follows class TEST
                ([("M", "fix_plan.md")], after, NONE)):
            with self.subTest(changes=changes, states=states):
                r = tier.compute(changes, M, states)
                self.assertEqual(tuple(f for f in tier.FLAGS if r["needs"][f]), want)
                self.assertFalse(r["needs"]["attack"] and r["needs"]["attack_after_merge"])
                if r["needs"]["attack_after_merge"]:
                    self.assertTrue(r["reasons"]["attack_after_merge"])
                    self.assertIn("after the merge", r["line"])


def build(repo, commits):
    """A repository made by ONE `git fast-import`: commits = (key, parent keys, message, {path: text, or None to
    delete}). No work tree is needed: the programs read trees and history. -> {key: commit id}"""
    subprocess.run(["git", "init", "-q", "--bare", repo], capture_output=True, check=True)
    quote = lambda path: '"' + path.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\t", "\\t") + '"'
    data = lambda text: b"data %d\n%s\n" % (len(text.encode()), text.encode())
    stream, marks = [], {}
    for n, (key, parents, message, files) in enumerate(commits, 1):
        marks[key] = n
        stream.append(b"commit refs/heads/k%d\nmark :%d\ncommitter road test <road-test@example.edu> %d +0000\n" % (n, n, 1700000000 + n))
        stream.append(data(message))
        stream += [(b"from :%d\n" if i == 0 else b"merge :%d\n") % marks[parent] for i, parent in enumerate(parents)]
        for path, text in files.items():
            stream.append(b"D " + quote(path).encode() + b"\n" if text is None
                          else b"M 100644 inline " + quote(path).encode() + b"\n" + data(text))
    marks_file = os.path.join(repo, "marks")
    subprocess.run(["git", "-C", repo, "-c", "core.ignorecase=false", "fast-import", "--quiet", "--export-marks=" + marks_file], input=b"".join(stream),
                   capture_output=True, check=True)
    with open(marks_file, encoding="ascii") as fh:
        ids = dict(line.split() for line in fh)
    return {key: ids[f":{n}"] for key, n in marks.items()}


def run(cli, repo, *argv):
    """The program's own entry point, in this process, in a checkout -> (exit code, its JSON or None, stderr)."""
    out, err, here = io.StringIO(), io.StringIO(), os.getcwd()
    os.chdir(repo)
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = cli(list(argv))
    finally:
        os.chdir(here)
    return code, json.loads(out.getvalue()) if out.getvalue() else None, err.getvalue()


class WithGit(unittest.TestCase):
    """The two programs against a small real repository: names read with -z, history in one call."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = os.path.join(cls.tmp.name, "repo")
        odd, api = "evidence/odd\nname\tindeed.md", T + "test_api.py"
        ids = build(cls.repo, [
            ("c0", [], "before the start", {"README.md": "x\n"}),
            ("c1", ["c0"], "first (#1)", {"packages/spine/a.py": "a = 1\n", api: "one\ntwo\n", T + "test_policy_floors.py": "one\n",
                                          "fix_plan.md": "x\n", "sheets/a.md": "x\n"}),
            ("c2", ["c1"], "second (#2)", {api: "one\ntwo\nthree\n", odd: "x\n", "sheets/a.md": "y\n", T + "test_new.py": "x\n",
                                           T + "deep/conftest.py": "\n"}),
            ("c3", ["c2"], "third (#3)", {T + "test_floors_moved.py": "one\n", T + "test_policy_floors.py": None}),
            ("c4", ["c3"], 'Revert "second (#2)"\n\nThis reverts commit c2.\n',
             {api: "one\ntwo\n", odd: None, "sheets/a.md": "x\n", T + "test_new.py": None, T + "deep/conftest.py": None}),
            ("c5", ["c4"], "a cure (#5)\n\nSome words.\n\nDefect-in: #1\n", {"fix_plan.md": "y\n"}),
            ("c6", ["c5"], "only a new test (#6)", {T + "test_added.py": "x\n"}),
            ("c7", ["c6"], "his folder's bare name", {"sheets/a.md": None, "Sheets": "a file, or a link, named like his folder\n",
                                                     "fix_plan.md": "z\n"}),
            ("side1", ["c7"], "side 1", {"packages/spine/b.py": "1\n"}),  # two commits on a side branch,
            ("side2", ["side1"], "side 2", {"packages/spine/b.py": "2\n"}),
            ("c8", ["c7", "side2"], "merge the side branch (#8)", {"packages/spine/b.py": "2\n"}),  # merged as ONE landing
        ])
        for key, commit_id in ids.items():
            setattr(cls, key, commit_id)
        # a copy of road/ whose map starts trust at c0 with small numbers, to run as a real process
        cls.road = os.path.join(cls.tmp.name, "road")
        os.makedirs(cls.road)
        for name in ("tier.py", "trust.py"):
            shutil.copy(os.path.join(HERE, name), cls.road)
        with open(os.path.join(HERE, "path_map.toml"), encoding="utf-8") as fh:
            text = fh.read().replace(M["trust"]["since"], cls.c0).replace("widening = false", "widening = true")
        with open(os.path.join(cls.road, "path_map.toml"), "w", encoding="utf-8") as fh:
            fh.write(text)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_changes_from_git(self):
        changes = tier.read_changes_git(self.c1, self.c2, self.repo)
        self.assertEqual(sorted(changes), sorted([
            ("M", T + "test_api.py"), ("A", T + "test_new.py"), ("A", T + "deep/conftest.py"),
            ("M", "sheets/a.md"), ("A", "evidence/odd\nname\tindeed.md")]))
        r = tier.compute(changes, M)
        self.assertEqual(r["classes"], {"PRODUCT": 1, "TEST": 2, "UNKNOWN": 1, "WALL-FOUNDER": 1})
        self.assertEqual(r["needs"], {"suite": True, "attack": True, "founder": True, "approval": False,
                                      "attack_after_merge": False})
        moved = tier.read_changes_git(self.c2, self.c3, self.repo)  # git sees a rename; we ask for none
        self.assertEqual(sorted(moved), [("A", T + "test_floors_moved.py"), ("D", T + "test_policy_floors.py")])
        self.assertEqual(needs_of(moved), SAP)
        self.assertEqual(needs_of(tier.read_changes_git(self.c5, self.c6, self.repo)), SA)  # one new test file
        bare = [c for c in tier.read_changes_git(self.c6, self.c7, self.repo) if c[1] == "Sheets"]
        self.assertEqual((bare, needs_of(bare)), ([("A", "Sheets")], F))  # the bare name of his folder, in another case

    def test_history_from_git(self):
        hist = trust.read_history(self.c5, self.repo, self.c0)
        self.assertEqual([l["commit"] for l in hist], [self.c1, self.c2, self.c3, self.c4, self.c5])
        self.assertEqual([l["pr"] for l in hist], [1, 2, 3, None, 5])
        self.assertEqual([l["defect_in"] for l in hist], [[], [], [], [], ["#1"]])
        self.assertIn("evidence/odd\nname\tindeed.md", hist[1]["paths"])
        self.assertNotIn("sheets/a.md", hist[1]["paths"])  # the founder's wall is left out of the walk
        self.assertTrue(hist[3]["subject"].startswith('Revert "second (#2)"'))
        m = copy.copy(M)
        m["trust"] = {"widening": True, "widen_after": 1, "narrow_for": 9, "since": self.c0}
        steps = [(l["subject"][:6] if l else None, s["PRODUCT"]["state"], s["TEST"]["state"], sorted(hit))
                 for l, s, hit in trust.walk(hist, m)]
        self.assertEqual(steps, [("first ", "EVERY", "EVERY", []), ("second", "AFTER", "AFTER", []),
                                 ("third ", "AFTER", "AFTER", []), ("Revert", "AFTER", "AFTER", ["PRODUCT", "TEST"]),
                                 ("a cure", "EVERY", "EVERY", ["PRODUCT", "TEST"]), (None, "EVERY", "EVERY", [])])

    def test_only_landings_after_the_start_count(self):
        """Trust starts closed: `since` itself and everything before it are not read; a first-parent line only."""
        commits = lambda rev, since: [l["commit"] for l in trust.read_history(rev, self.repo, since)]
        self.assertEqual(commits(self.c5, self.c2), [self.c3, self.c4, self.c5])
        self.assertEqual(commits(self.c5, self.c5), [])
        self.assertEqual(commits(self.c2, self.c5), [])  # a revision older than the start: nothing counts
        self.assertEqual(commits(self.c8, self.c6), [self.c7, self.c8])  # the merged side branch is ONE landing
        self.assertEqual(trust.read_history(self.c8, self.repo, self.c7)[0]["paths"], ["packages/spine/b.py"])
        self.assertEqual(len(commits(self.c8, None)), 9)  # no start: the whole line (a replay of old history only)

    def test_the_command_line(self):
        tier_py = os.path.join(self.road, "tier.py")
        # once as a real, isolated process (the form the workflow runs), in the checkout
        r = subprocess.run([sys.executable, "-I", "-B", tier_py, "--base", self.c1, "--head", self.c2],
                           capture_output=True, text=True, cwd=self.repo)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout)["needs"],
                         {"suite": True, "attack": True, "founder": True, "approval": False, "attack_after_merge": False})
        # the map as it is on the branch starts trust at a commit this checkout does not hold: could not compute
        code, out, err = run(tier.cli, self.repo, "--base", self.c5, "--head", self.c6)
        self.assertEqual((code, out), (2, None))
        self.assertIn("could not compute", err)
        self.assertEqual(run(tier.cli, self.repo, "--base", self.c1, "--head", "no-such-commit")[:2], (2, None))
        self.assertEqual(run(tier.cli, self.repo, "--changes", os.path.join(self.repo, "absent"))[0], 2)
        with tempfile.NamedTemporaryFile("w", encoding="utf-8") as fh:
            fh.write("M\tfix_plan.md\n"); fh.flush()
            code, out, _ = run(tier.cli, self.repo, "--changes", fh.name)
            self.assertEqual((code, out["needs"]["suite"], out["trust_at"]), (0, False, None))
        self.assertEqual(run(trust.cli, self.repo, "--rev", self.c5)[0], 2)
        # a revision that begins with a dash is a revision, never an option of git
        planted = os.path.join(self.tmp.name, "planted")
        for cli, argv in ((tier.cli, ("--base=--output=" + planted, "--head", self.c1)),
                          (tier.cli, ("--base", self.c1, "--head=--output=" + planted)),
                          (trust.cli, ("--rev=--output=" + planted,))):
            self.assertEqual(run(cli, self.repo, *argv)[0], 2)
            self.assertFalse(os.path.exists(planted))


class TrustOnTheCommandLine(unittest.TestCase):
    """tier.py --base/--head reads trust from history, at the revision it is told, under a map of small numbers."""
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = os.path.join(cls.tmp.name, "repo")
        P, OWN = "packages/spine/a.py", "packages/spine/own.py"
        ids = build(cls.repo, [
            ("s0", [], "the start", {"README.md": "x\n"}),
            ("p1", ["s0"], "product 1", {P: "1\n"}),
            ("p2", ["p1"], "product 2", {P: "2\n"}),
            ("p3", ["p2"], "product 3", {P: "3\n"}),
            ("rv", ["p3"], 'Revert "product 3"\n\nThis reverts commit p3.\n', {P: "2\n"}),
            # changes cut from a commit of main: their own commits, on no branch of main
            ("from_p2", ["p2"], "own commit", {OWN: "a\n"}),
            ("m1", ["p2"], "own commit 1", {OWN: "1\n"}), ("m2", ["m1"], "own commit 2", {OWN: "2\n"}),
            ("m3", ["m2"], "own commit 3", {OWN: "3\n"}), ("from_p2_many", ["m3"], "own commit 4", {OWN: "4\n"}),
            ("from_p3", ["p3"], "own commit", {OWN: "b\n"}),
            ("from_rv", ["rv"], "own commit", {OWN: "c\n"}),
            ("probe", ["from_p3"], "and a probe", {T + "test_policy_floors.py": "x\n"}),
        ])
        for key, commit_id in ids.items():
            setattr(cls, key, commit_id)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def needs(self, base, head, *more, since=None, widen_after=3, widening=True):
        m = REAL_LOAD_MAP()
        m["trust"] = {"widen_after": widen_after, "narrow_for": 2, "since": since or self.s0}
        if widening is not None:  # None: the line is missing from the map
            m["trust"]["widening"] = widening
        tier.load_map = lambda path=None: m
        try:
            code, out, err = run(tier.cli, self.repo, "--base", base, "--head", head, *more)
        finally:
            tier.load_map = REAL_LOAD_MAP
        self.assertEqual(code, 0, err)
        return tuple(f for f in tier.FLAGS if out["needs"][f]), out

    def test_trust_is_read_from_history_at_the_base(self):
        self.assertEqual(self.needs(self.p2, self.from_p2)[0], SA)        # one landing short of 3
        self.assertEqual(self.needs(self.p2, self.from_p2_many)[0], SA)   # the change's own commits do not count
        self.assertEqual(self.needs(self.p3, self.from_p3)[0], LATER)     # at 3: the attack moves after the merge
        self.assertEqual(self.needs(self.rv, self.from_rv)[0], SA)        # after a revert: before the merge again
        self.assertEqual(self.needs(self.p3, self.probe)[0], SAP)         # a probe in the change is never moved
        self.assertEqual(self.needs(self.p3, self.from_p3, widen_after=4)[0], SA)

    def test_with_the_switch_off_a_product_change_needs_attack_before_the_merge(self):
        self.assertEqual(self.needs(self.p3, self.from_p3)[0], LATER)                   # on: after the merge (the control)
        for off in (False, None, "true"):
            needs, out = self.needs(self.p3, self.from_p3, widening=off)                # off, missing, not a boolean
            self.assertEqual((needs, out["needs"]["attack_after_merge"]), (SA, False), off)
            needs, out = self.needs(self.p2, self.from_p2, "--trust-at", self.p3, widening=off)
            self.assertEqual(needs, SA, off)
        # trust.py's own answer says the switch is off, and still prints the counts
        m = REAL_LOAD_MAP()
        m["trust"] = {"widening": False, "widen_after": 3, "narrow_for": 2, "since": self.s0}
        tier.load_map = lambda path=None: m
        try:
            code, out, err = run(trust.cli, self.repo, "--rev", self.p3)
            self.assertEqual(code, 0, err)
            self.assertIn("switched OFF", out["line"])
            self.assertEqual((out["classes"]["PRODUCT"]["state"], out["classes"]["PRODUCT"]["counted"],
                              out["classes"]["PRODUCT"]["clean"]), ("EVERY", "AFTER", 3))
            m["trust"]["widening"] = True
            code, out, err = run(trust.cli, self.repo, "--rev", self.p3)
            self.assertIn("switched ON", out["line"]); self.assertEqual(out["classes"]["PRODUCT"]["state"], "AFTER")
        finally:
            tier.load_map = REAL_LOAD_MAP

    def test_trust_starts_closed(self):
        self.assertEqual(self.needs(self.p3, self.from_p3, since=self.p1)[0], SA)   # only 2 landings after the start
        self.assertEqual(self.needs(self.p3, self.from_p3, since=self.p3)[0], SA)   # none
        self.assertEqual(self.needs(self.p3, self.from_p3, since=self.rv)[0], SA)   # the start is later than the base

    def test_trust_is_read_where_the_caller_says(self):
        needs, out = self.needs(self.p3, self.from_p3, "--trust-at", self.rv)  # cut from an old commit: main has narrowed
        self.assertEqual((needs, out["trust_at"]), (SA, self.rv))
        self.assertNotIn("own base", out["line"])
        needs, out = self.needs(self.p2, self.from_p2, "--trust-at", self.p3)
        self.assertEqual((needs, out["trust_at"]), (LATER, self.p3))
        needs, out = self.needs(self.p3, self.from_p3)
        self.assertEqual((needs, out["trust_at"]), (LATER, self.p3))  # without the option: at the base, and it says so
        self.assertIn("trust was read at the change's own base", out["line"])
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            tier.main(["--changes", "x", "--trust-at", self.p3])


class TheRealTree(unittest.TestCase):
    def test_every_tracked_path_gets_a_class(self):
        top = os.path.dirname(HERE)
        try:
            out = subprocess.run(["git", "-C", top, "ls-files", "-z"], capture_output=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not in a git checkout")
        paths = [os.fsdecode(p) for p in out.split(b"\0") if p]
        classes = {}
        for p in paths:
            classes.setdefault(tier.classify(p, M)[0], []).append(p)
        self.assertTrue(set(classes) <= set(tier.NEEDS))
        self.assertEqual(sum(map(len, classes.values())), len(paths))
        unknown = classes.get("UNKNOWN", [])
        print(f"\nreal tree: {len(paths)} tracked paths; UNKNOWN: {len(unknown)} {unknown[:50]}; "
              + ", ".join(f"{k} {len(v)}" for k, v in sorted(classes.items())), file=sys.stderr)
        self.assertGreater(len(classes.get("WALL-CHECKS", [])), 0)
        for p in classes.get("TEST", []):  # nothing but a test module (or a web test) is TEST
            if os.path.dirname(p) == "db":
                self.assertIsNotNone(tier.APPLY_PROBE_NAME.fullmatch(os.path.basename(p)), p)
                continue
            self.assertTrue(os.path.basename(p).startswith("test_") and p.endswith(".py") or ".test." in p, p)

    def test_no_tracked_path_is_weighed_through_a_twin_and_no_two_tracked_names_are_one(self):
        """#721. The tier weighs a path through the wall its name shadows; no tracked path shadows one (each keeps
        the class and the needs of the first rule that names it), and the tracked tree holds no two nodes that a
        folding file system reads as one: the scan's rule binds main as it stands."""
        top = os.path.dirname(HERE)
        try:
            out = subprocess.run(["git", "-C", top, "ls-files", "-z"], capture_output=True, check=True).stdout
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("not in a git checkout")
        paths = [os.fsdecode(p) for p in out.split(b"\0") if p]
        self.assertGreater(len(paths), 100)
        for p in paths:
            own = next((r for r in M["rules"] if r["re"].fullmatch(tier._norm(p))), None)
            klass = own["class"] if own else "UNKNOWN"
            self.assertEqual((tier.classify(p, M)[0], needs_of([("M", p)])),
                             (klass, tuple(f for f in tier.FLAGS if f in tier.NEEDS[klass])), p)
        self.assertEqual(tier.twins(paths), [])

    def test_the_fold_reads_as_one_every_spelling_a_folding_file_system_reads_as_one(self):
        """FAILURE-MODES F4: the pairs this machine's file system (APFS) was measured to read as one name, those
        other file systems are documented to (a trailing dot or space: NTFS; an ignorable character: HFS+ and
        Linux casefold), and compatibility forms no file system measured folds (stricter is safe). Apart: what no
        file system reads as one."""
        one = [("CLAUDE.md", "claude.md"), ("caf\u00e9.md", "cafe\u0301.md"), ("CAF\u00c9.md", "caf\u00e9.md"),
               ("sheets", "\u017fheets"), ("k.md", "\u212a.md"), ("ss.md", "\u00df.md"), ("ss.md", "\u1e9e.md"),
               ("fi.md", "\ufb01.md"), ("\u03c3.md", "\u03c2.md"), ("\u03c3.md", "\u03a3.md"), ("\u03bc.md", "\u00b5.md"),
               ("\u00c5.md", "\u212b.md"), ("\u03a9.md", "\u2126.md"), ("\u0410.md", "\u0430.md"),
               ("CLAUDE.md", "CLAUDE.md."), ("CLAUDE.md", "CLAUDE.md "), ("CLAUDE.md", "CLAUDE.md. ."),
               ("CLAUDE.md", "CLAU\u200bDE.md"), ("CLAUDE.md", "CLAU\u200cDE.md"), ("CLAUDE.md", "CLAU\u200dDE.md"),
               ("CLAUDE.md", "\ufeffCLAUDE.md"), ("CLAUDE.md", "CLAU\u00adDE.md"), ("CLAUDE.md", "CLAUDE\ufe0f.md"),
               ("CLAUDE.md", "CLAUDE\u034f.md"), ("CLAUDE.md", "CLAUDE.md\u200f"), ("CLAUDE.md", "CLAU\u2060DE.md"),
               ("CLAUDE.md", "CLAUDE\U000e0041.md"), ("A.md", "\uff21.md"), ("A.md", "\uff41.md"), ("2.md", "\u00b2.md"),
               ("Road/CLAUDE.md", "road/claude.md"), ("a/b", "A./B ")]
        apart = [("caf\u00e9.md", "cafe.md"), ("i.md", "\u0131.md"), ("I.md", "\u0130.md"), ("a.md", "\u0430.md"),
                 ("CLAUDE.md", "CLAUDEmd"), ("CLAUDE.md", "CLAUDE\u0301.md"), ("a/b", "a/c"), ("a/b", "ab")]
        for a, b in one:
            self.assertEqual(tier.fold(a), tier.fold(b), ascii((a, b)))
        for a, b in apart:
            self.assertNotEqual(tier.fold(a), tier.fold(b), ascii((a, b)))
        self.assertEqual(tier.twins(["CLAUDE.md", "claude.md/notes.md", "x/a.md", "X/b.md", "k/n.md", "k/N.md", "e/f", "e"]),
                         [["CLAUDE.md", "claude.md"], ["X", "x"], ["e", "e/"], ["k/N.md", "k/n.md"]])

    def test_two_thousand_changed_paths_against_the_real_tests(self):
        """--tree on a large change (the reform's own landing removes about 1,900 documents): seconds, not minutes.
        The work is counted, not timed: a busy runner took more CPU for the same work and turned this red. What makes
        it minutes is going through the text of the tests again for every path, so that is what is counted."""
        top = os.path.dirname(HERE)
        if not os.path.isdir(os.path.join(top, "packages", "spine", "tests")):
            self.skipTest("not beside the product's tests")
        changes = ([("D", f"evidence/gone/{i}/report-{i}-of-a-door.md") for i in range(1800)]
                   + [("D", f"evidence/gone/{i}/README.md") for i in range(190)]
                   + [("M", p) for p in ("ARCHITECTURE.md", "tools/stranger_sources.json", "crucible/boot.sh", "x/TECTURE.md",
                                         "research/a note with spaces.md", "evidence/x/it's.md", "docs/n.md", "fix_plan.md",
                                         "evidence/x/zz-no-test-says-this.md", "tools/zz_no_test_says_this.py")])
        opened = []
        with patch.object(tier, "open", lambda *a, **k: opened.append(a[0]) or open(*a, **k), create=True):
            tests = tier.read_tests(top, M)
        self.assertEqual(sorted(opened), sorted(os.path.join(top, rel) for rel in tests))  # each file once
        whole, seen = sum(map(len, tests.values())), 0
        limit = whole * (len(changes) // 50)

        def goes_through(characters):  # a search counts as all of its text; stops here, not after all 2,000 paths
            nonlocal seen
            seen += characters  # whole numbers: a sum of fractions made 0.9999999999999987 of exactly once
            self.assertLess(seen, limit, "the text of all tests is gone through again and again for one change")

        class Text(str):  # every way a text is searched whole by its own methods
            pass

        def counting(method):
            def call(self, *args):
                goes_through(len(self))
                return method(self, *args)
            return call

        for name in ("__contains__", "__iter__", "split", "splitlines", "find", "index", "count", "partition", "replace"):
            setattr(Text, name, counting(getattr(str, name)))

        class Tokens(list):
            def __iter__(self):
                goes_through(sum(map(len, super().__iter__())))
                return super().__iter__()

        class Words(set):
            def __iter__(self):
                goes_through(sum(map(len, super().__iter__())))
                return super().__iter__()

        def searching(function):  # `re` goes through a string without a method of it
            def call(pattern, *args, **more):
                goes_through(max((len(a) for a in (*args, *more.values()) if isinstance(a, str)), default=0))
                return function(pattern, *args, **more)
            return call

        searches = types.SimpleNamespace(**vars(re))  # tier's `re`; a pattern that it compiles is as always
        for name in ("search", "match", "fullmatch", "finditer", "findall", "split", "sub", "subn"):
            setattr(searches, name, searching(getattr(re, name)))

        class Kept(dict):  # what the index keeps of the texts for later searches
            def __setitem__(self, key, text):
                super().__setitem__(key, Text(text))

        build = tier._build_word_index

        def counted(tests):
            index = {key: Text(kept) if isinstance(kept, str) else kept for key, kept in build(tests).items()}
            return Kept(index, token_list=Tokens(index["token_list"]), tokens=Words(index["tokens"]),
                        by_tail=Kept(), by_char=Kept())

        # The alarm ends a search that the count above does not see: in a string that is joined outside the index, or by
        # a compiled pattern's own methods. The whole takes about 3 s of CPU.
        with (patch.object(tier, "_build_word_index", counted), patch.object(tier, "re", searches),
              clocks.cpu_alarm(60)):
            result = tier.compute(changes, M, None, {rel: Text(text) for rel, text in tests.items()})
        print(f"--tree: {len(tests)} test files, {len(changes)} changed paths, their text gone through {seen / whole:.1f} times",
              file=sys.stderr)
        self.assertGreaterEqual(seen, whole)  # below that the count above has lost sight of the work
        self.assertEqual((len(changes), result["needs"]["suite"]), (2000, True))
        self.assertIn("named by packages/", result["reasons"]["suite"][0])
        for _status, path in changes[::199] + changes[-10:]:  # and the same answers as a plain search of every test
            needles = {tier._norm(path), path.rsplit("/", 1)[-1]}
            plain = next((rel for rel, text in tests.items() if any(n in text for n in needles)), None)
            self.assertEqual(tier.named_by(path, tests), plain, path)

    def test_a_path_is_held_against_each_rule_a_few_times_and_no_more_when_the_change_is_large(self):
        """The other half of a large change's cost: at most twice for the path, and twice for each name on its way."""
        paths = [f"evidence/gone/{i}/report-{i}-of-a-door.md" for i in range(100)] + ["road/tier.py", "web/src/x.test.tsx"]
        looks, limit = [], sum(len(M["rules"]) * (2 + 2 * len(p.split("/"))) for p in paths)

        class Look:
            def __init__(self, pattern):
                self.pattern = pattern

            def fullmatch(self, text):
                looks.append(1)
                if len(looks) > limit:  # here, not after a product that never comes back
                    raise clocks.TooMuchWork(f"more than {limit} looks at a rule for {len(paths)} paths")
                return self.pattern.fullmatch(text)

        counted = dict(M, rules=[dict(r, re=Look(r["re"])) for r in M["rules"]])
        self.assertEqual(tier.compute([("M", p) for p in paths], counted), tier.compute([("M", p) for p in paths], M))
        self.assertGreater(len(looks), len(paths))
        made, compiled = [], tier._glob_re  # and what is built from the rules is built once, not for each path
        with patch.object(tier, "_glob_re", lambda *a: made.append(a) or compiled(*a)):
            tier.compute([("M", p) for p in paths], dict(M, rules=[dict(r) for r in M["rules"]]))
        self.assertLessEqual(len(made), sum(2 * len(r["glob"].split("/")) for r in M["rules"]))


if __name__ == "__main__":
    unittest.main(verbosity=1)
