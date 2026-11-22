"""Tests of road/tier.py, road/trust.py and road/path_map.toml. Table-driven; no network.
    python3 -I -B road/test_road.py"""
import contextlib, copy, hashlib, io, json, os, shutil, subprocess, sys, tempfile, time, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tier, trust  # noqa: E402

REAL_LOAD_MAP = tier.load_map
M = tier.load_map()
T = "packages/spine/tests/"
S, SA, SAF, F, SF, NONE = ("suite",), ("suite", "attack"), ("suite", "attack", "founder"), ("founder",), \
    ("suite", "founder"), ()
LATER = ("suite", "attack_after_merge")

# THE WALL LIST, written here a second time on purpose: a rule of a class that needs the founder cannot be deleted
# from the map, moved to another class or reworded without this test turning red.
WALLS = {
    "WALL-FOUNDER": ["sheets", "exchange/founder-lane", "exchange/sealed-lane", "sheets/**", "exchange/founder-lane/**",
                     "exchange/sealed-lane/**", "**DOSSIER**", "crucible/ANSWERS**", "**/.env*", "**/.env*/**"],
    "WALL-CHECKS": [".github/**", "road/**", "REVIEW.md", "CODEOWNERS", "docs/CODEOWNERS", "evals/run_evals.py",
                    "evals/check_pins.py", "evals/statespec_shards.py", "web/vitest.config.*", "**/.gitignore", ".claude/**",
                    "**/.claude/**", "**/.mcp.json", "**/.codex/**"],
    "WALL-LAW": ["1_Vision.md", "3_Engineering.md", "GOAL.md", "OPERATIONS.md", "**/CLAUDE.md", "**/AGENTS.md", "**/CLAUDE.*.md", "**/AGENTS.*.md", ".cursor/**", ".devin/**", ".windsurf/**",
                 "session/harness", "session/harness/**",
                 "road/attack_identity.toml"],  # the one check path that is not attacked: the founder alone
    "WALL-WORDS": ["PROMPTS_RATIFICATION.md", "PRODUCT_RULINGS.md", "A35_RATIFICATION.md", "A43_PANEL_SENTENCES.md", "A44_PANEL_SENTENCES_2.md",
                   "A45_NOTICE_TEMPLATES.md", "design/console/DESIGN.md",
                   "design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html",
                   "exchange/SEATED_SENTENCES_2026-09-24.md", "exchange/MERGED_FLOORS_PROPOSAL.md",
                   "exchange/ACTIVATION_SHEET.md", "WIRE_GATE_CHECKLIST.md", "exchange/MERGED_DRAFTS_PROPOSAL.md",
                   T + "test_prompts.py",
                   T + "test_notice_templates.py", T + "test_console_panel_sentences.py", T + "test_console_lexicon.py"],
    "FLOOR-TEST": ["db/apply_harness.py"] + [T + n for n in ("test_appeal_permanence.py", "test_fictional_register.py",
                                                             "test_policy_floors.py", "test_schema_immutability.py")],
}
# THE FLOOR LIST, likewise: the tests that keep a product promise.
FLOOR = ["web/src/ReportPage.test.tsx"] + [T + f"test_{n}.py" for n in (
    "ac10_crash_replay access_matrix appeals audience_delta confession confession_told_first consent_carveout console "
    "console_freeze console_holds console_ledger console_notices console_route_guard corpus correction criteria_declared "
    "criteria_dedupe criteria_expand criteria_people criteria_seal damper delivery_receipt_matrix epoch_hold freeze intake "
    "journey_5_verifier_establishes living_audience member_door member_surface_floor migrations notify_dispatch "
    "notify_token pii pipeline process_export proof_export proof_verify send_policy stale_clock third_party_verifier "
    "understand verification workorder").split()]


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
                self.assertIn("founder", tier.NEEDS[klass])
        self.assertEqual(set(WALLS), {k for k, v in tier.NEEDS.items() if "founder" in v})
        self.assertEqual(sorted(r["glob"] for r in M["rules"] if r["class"] == "FLOOR"), sorted(FLOOR))
        self.assertEqual((len(FLOOR), len(WALLS["FLOOR-TEST"])), (44, 5))
        self.assertFalse([r["glob"] for r in M["rules"] if r["retired"] and (r["class"] in WALLS or r["class"] == "FLOOR")])

    def test_the_map_names_every_class_and_the_numbers(self):
        self.assertEqual({r["class"] for r in M["rules"]}, set(tier.NEEDS) - {"UNKNOWN"})
        self.assertEqual(M["trust"], {"widening": False, "widen_after": 40, "narrow_for": 20,
                                      "since": "26aeddcf171f41c6f088bbb0d23c2dc4167eae81"})
        self.assertEqual(tier.LADDER_CLASSES, ("PRODUCT", "TEST"))  # FLOOR and the probes are never on the ladder
        for r in M["rules"]:  # the reform retires the campaign's instruments, every one
            if r["class"] == "INSTRUMENT":
                self.assertTrue(r["retired"], r["glob"])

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
        (".github/workflows/ai-code-gates.yml", SAF, "WALL-CHECKS"),
        ("road/path_map.toml", SAF, "WALL-CHECKS"),  # the map itself changed
        ("road/tier.py", SAF, "WALL-CHECKS"),
        (".claude/settings.json", SAF, "WALL-CHECKS"),
        ("web/.claude/settings.local.json", SAF, "WALL-CHECKS"),  # a session started in web/ would load it
        (".mcp.json", SAF, "WALL-CHECKS"),
        ("packages/spine/.mcp.json", SAF, "WALL-CHECKS"),
        (".codex/config.toml", SAF, "WALL-CHECKS"),
        ("web/.codex/config.toml", SAF, "WALL-CHECKS"),
        ("docs/mcp.json", SA, "UNKNOWN"),  # a file that only looks like it: not a wall; unknown, so the full weight
        ("evals/run_evals.py", SAF, "WALL-CHECKS"),
        ("3_Engineering.md", F, "WALL-LAW"),
        ("GOAL.md", F, "WALL-LAW"),
        ("OPERATIONS.md", F, "WALL-LAW"),
        ("goal.md", F, "WALL-LAW"),
        ("docs/OPERATIONS.md", (), "PROSE"),
        ("PRODUCT_RULINGS.md", SF, "WALL-WORDS"),  # the founder's product rulings, word for word
        ("product_rulings.md", SF, "WALL-WORDS"),
        ("docs/PRODUCT_RULINGS.md", (), "PROSE"),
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
        ("exchange/SEATED_SENTENCES_2026-09-24.md", SF, "WALL-WORDS"),
        ("exchange/MERGED_FLOORS_PROPOSAL.md", SF, "WALL-WORDS"),
        ("exchange/ACTIVATION_SHEET.md", SF, "WALL-WORDS"),
        ("Exchange/seated_sentences_2026-09-24.md", SF, "WALL-WORDS"),
        ("exchange/merged_floors_proposal.md", SF, "WALL-WORDS"),
        ("EXCHANGE/Activation_Sheet.md", SF, "WALL-WORDS"),
        ("exchange/SEATED_SENTENCES_2026-09-25.md", NONE, "PROSE"),  # that file, not its neighbours
        # two more of that kind: his one-sitting checklist, and the ratified contracts of the build's start
        ("WIRE_GATE_CHECKLIST.md", SF, "WALL-WORDS"),
        ("exchange/MERGED_DRAFTS_PROPOSAL.md", SF, "WALL-WORDS"),
        ("wire_gate_checklist.md", SF, "WALL-WORDS"),
        ("Exchange/Merged_Drafts_Proposal.md", SF, "WALL-WORDS"),
        ("docs/WIRE_GATE_CHECKLIST.md", NONE, "PROSE"),  # at the root, not a namesake below it
        ("exchange/MERGED_DRAFTS_PROPOSAL_2.md", NONE, "PROSE"),
        # the architecture and its decisions, at the root, change like product code
        ("ARCHITECTURE.md", SA, "PRODUCT"),
        ("DECISIONS.md", SA, "PRODUCT"),
        ("docs/ARCHITECTURE.md", NONE, "PROSE"),
        ("specs/DECISIONS.md", NONE, "PROSE"),
        # a change to the checks is attacked; the ONE check path that is not: it says whose attack counts
        ("road/decide.py", SAF, "WALL-CHECKS"),
        (".github/workflows/road.yml", SAF, "WALL-CHECKS"),
        ("REVIEW.md", SAF, "WALL-CHECKS"),
        (".github/CODEOWNERS", SAF, "WALL-CHECKS"),
        ("road/attack_identity.toml", F, "WALL-LAW"),
        ("Road/Attack_Identity.toml", F, "WALL-LAW"),
        ("road/attack_identity.toml.bak", SAF, "WALL-CHECKS"),  # that file alone
        ("road/x/attack_identity.toml", SAF, "WALL-CHECKS"),
        ("packages/spine/CLAUDE.md", F, "WALL-LAW"),
        ("session/harness/claude-code.md", F, "WALL-LAW"),  # the entry file sends an agent there at its start
        ("session/harness", F, "WALL-LAW"),  # ...and a file or a link named like that folder, in any letter case
        ("session/Harness", F, "WALL-LAW"),
        ("Session/HARNESS", F, "WALL-LAW"),
        ("session/harness.md", NONE, "PROSE"),
        ("PROMPTS_RATIFICATION.md", SF, "WALL-WORDS"),
        (T + "test_prompts.py", SF, "WALL-WORDS"),  # a pinning test is a wall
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
        ("././.GitHub/workflows/x.yml", SAF, "WALL-CHECKS"),
        ("road//tier.py", SAF, "WALL-CHECKS"),
        ("sheets//a.md", F, "WALL-FOUNDER"),
        (T[:-1] + "//test_policy_floors.py", SAF, "FLOOR-TEST"),  # a doubled slash must not turn a probe into a plain test
        ("design//console//DESIGN.md", SF, "WALL-WORDS"),
        ("web/../Road/tier.py", SAF, "WALL-CHECKS"),
        (T + "TEST_policy_floors.py", SAF, "FLOOR-TEST"),
        # #721: a path that runs THROUGH a wall file's name (a folder where the file was), or a file, link or
        # submodule named like a folder that holds a wall (in its place), is that wall, in any letter case or
        # Unicode form a file system may fold; it carries its own class's needs too
        ("claude.md/notes.md", F, "WALL-LAW"),
        ("CLAUDE.md/notes.md", F, "WALL-LAW"),
        (T + "test_appeals.py.", SA, "FLOOR"),      # a floor's place: off trust's ladder, though PRODUCT asks as much
        ("docs/Agents.md/x.ts", SAF, "WALL-LAW"),   # its own class (UNKNOWN) asks the suite and the attack
        ("review.md/a.md", SAF, "WALL-CHECKS"),
        ("product_rulings.md/a.md", SF, "WALL-WORDS"),
        ("db/apply_harness.PY/x.md", SAF, "FLOOR-TEST"),
        ("ROAD", SAF, "WALL-CHECKS"),
        ("road", SAF, "WALL-CHECKS"),
        (".GitHub", SAF, "WALL-CHECKS"),
        ("x/.Claude", SAF, "WALL-CHECKS"),
        ("DB", SAF, "FLOOR-TEST"),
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
        ("db/apply_harness.py", SAF, "FLOOR-TEST"),
        ("DB/Apply_Harness.py", SAF, "FLOOR-TEST"),
        (T + "test_policy_floors.py", SAF, "FLOOR-TEST"),
        (T + "test_appeal_permanence.py", SAF, "FLOOR-TEST"),
        (T + "test_schema_immutability.py", SAF, "FLOOR-TEST"),
        (T + "test_fictional_register.py", SAF, "FLOOR-TEST"),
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

    def test_table(self):
        """The weight of a path is the same whatever was done to it: added, modified, deleted, type changed."""
        for path, needs, klass in self.TABLE:
            for status in "AMDT?":
                with self.subTest(path=path, status=status):
                    self.assertEqual(tier.classify(path, M)[0], klass)
                    self.assertEqual(needs_of([(status, path)]), needs)

    def test_a_change_to_the_checks_is_attacked_whatever_trust_says(self):
        widened = dict.fromkeys(tier.NEEDS, "AFTER")  # even told that every class is widened
        for path in ("road/decide.py", ".github/workflows/road.yml", ".github/workflows/checks.yml", "REVIEW.md",
                     "road/tier.py", "road/path_map.toml", "evals/run_evals.py", ".claude/settings.json"):
            for states in (None, widened):
                r = tier.compute([("M", path)], M, states)
                self.assertEqual(r["needs"], {"suite": True, "attack": True, "founder": True, "attack_after_merge": False}, path)
                self.assertEqual(r["reasons"]["attack"], [path])
        self.assertNotIn("WALL-CHECKS", tier.LADDER_CLASSES)
        # the one exempt check path, alone: the founder and no attack; with any other check path: the attack again
        alone = tier.compute([("M", "road/attack_identity.toml")], M, widened)
        self.assertEqual(alone["needs"], {"suite": False, "attack": False, "founder": True, "attack_after_merge": False})
        self.assertEqual(alone["classes"], {"WALL-LAW": 1})
        both = tier.compute([("M", "road/attack_identity.toml"), ("M", "road/decide.py")], M, widened)
        self.assertEqual(both["needs"], {"suite": True, "attack": True, "founder": True, "attack_after_merge": False})

    def test_nothing_that_can_sit_in_a_tests_folder_is_lighter_than_attack(self):
        """A run over the map itself. Every rule's glob is filled and placed under the folders the suite and the
        web tests run from; whatever class the road then gives a path there must need attack. The only rules that
        give a class without attack there are the eleven below, and each of those needs the founder: the four
        pinning tests (his approval and the suite), the three any-place rules of his own wall and the four of the
        entry files. No rule gives such a path a class that needs neither a reviewer nor an approval."""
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
                self.assertIn("founder", tier.NEEDS[klass], path)  # never a class with neither a reviewer nor an approval
        self.assertEqual({g: sorted(k) for g, k in light.items()}, {
            T + "test_prompts.py": ["WALL-WORDS"], T + "test_notice_templates.py": ["WALL-WORDS"],
            T + "test_console_panel_sentences.py": ["WALL-WORDS"], T + "test_console_lexicon.py": ["WALL-WORDS"],
            "**DOSSIER**": ["WALL-FOUNDER"], "**/.env*": ["WALL-FOUNDER"], "**/.env*/**": ["WALL-FOUNDER"],
            "**/CLAUDE.md": ["WALL-LAW"], "**/AGENTS.md": ["WALL-LAW"], "**/CLAUDE.*.md": ["WALL-LAW"], "**/AGENTS.*.md": ["WALL-LAW"]})
        # and the classes themselves: all that a rule under a tests folder can give, but the founder's, need attack
        for klass in ("TEST", "PRODUCT", "INSTRUMENT", "FLOOR", "FLOOR-TEST", "WALL-CHECKS", "UNKNOWN"):
            self.assertIn("attack", tier.NEEDS[klass], klass)
        self.assertEqual(tier.LADDER_CLASSES, ("PRODUCT", "TEST"))  # a retired name is off the ladder: attacked before the merge

    def test_the_cases_the_amendments_review_ran(self):
        needs = lambda *paths: needs_of([("A", p) for p in paths])  # noqa: E731
        self.assertEqual(needs("AGENTS.override.md", "CLAUDE.local.md"), F)   # was: PROSE 2, only the fast checks
        self.assertEqual(needs("exchange/SEATED_SENTENCES_2026-09-24.md", "packages/spine/api/receipt_door.py"), SAF)  # was: no founder
        self.assertEqual(needs("exchange/notes.md"), NONE)
        self.assertEqual(needs("ARCHITECTURE.md"), SA)                        # was: PROSE
        self.assertEqual(needs("DECISIONS.md"), SA)
        self.assertEqual(needs("ARCHITECTURE.md", "DECISIONS.md", "docs/notes.md"), SA)  # and not the founder
        # its second reading: a new module at a retired test name was class INSTRUMENT, the suite alone
        self.assertEqual(needs(T + "test_archmap.py"), SA)
        self.assertEqual(needs(T + "test_session_tool.py"), SA)
        self.assertEqual(needs("WIRE_GATE_CHECKLIST.md"), SF)
        self.assertEqual(needs("exchange/MERGED_DRAFTS_PROPOSAL.md"), SF)

    def test_a_new_test_file_needs_attack(self):
        """A brand-new, undecorated test module is not free of the reviewer: only trust lightens a test."""
        for path in (T + "test_a_new_promise.py", "web/src/console/BrandNew.test.tsx"):
            r = tier.compute([("A", path)], M)
            self.assertEqual(r["classes"], {"TEST": 1})
            self.assertEqual(r["needs"], {"suite": True, "attack": True, "founder": False, "attack_after_merge": False})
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
        self.assertEqual(r["needs"], {"suite": True, "attack": True, "founder": True, "attack_after_merge": False})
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
        self.assertEqual(needs_of(got), SAF)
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
                ([("M", "db/apply_harness.py")], after, SAF),   # the schema's harness is a probe
                (prod + [("M", "db/apply_harness.py")], after, SAF),
                (prod + probe, after, SAF),    # nor a floor probe
                (probe, after, SAF),
                ([("M", ".github/x.yml")] + prod, after, SAF),  # a check path is attacked before the merge, always
                ([("M", "PROMPTS_RATIFICATION.md")] + prod, after, ("suite", "founder", "attack_after_merge")),  # his words need no attack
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
        self.assertEqual(r["needs"], {"suite": True, "attack": True, "founder": True, "attack_after_merge": False})
        moved = tier.read_changes_git(self.c2, self.c3, self.repo)  # git sees a rename; we ask for none
        self.assertEqual(sorted(moved), [("A", T + "test_floors_moved.py"), ("D", T + "test_policy_floors.py")])
        self.assertEqual(needs_of(moved), SAF)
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
                         {"suite": True, "attack": True, "founder": True, "attack_after_merge": False})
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
        self.assertEqual(self.needs(self.p3, self.probe)[0], SAF)         # a probe in the change is never moved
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
        """--tree on a large change (the reform's own landing removes about 1,900 documents): seconds, not minutes."""
        top = os.path.dirname(HERE)
        if not os.path.isdir(os.path.join(top, "packages", "spine", "tests")):
            self.skipTest("not beside the product's tests")
        changes = ([("D", f"evidence/gone/{i}/report-{i}-of-a-door.md") for i in range(1800)]
                   + [("D", f"evidence/gone/{i}/README.md") for i in range(190)]
                   + [("M", p) for p in ("ARCHITECTURE.md", "tools/stranger_sources.json", "crucible/boot.sh", "x/TECTURE.md",
                                         "research/a note with spaces.md", "evidence/x/it's.md", "docs/n.md", "fix_plan.md",
                                         "evidence/x/zz-no-test-says-this.md", "tools/zz_no_test_says_this.py")])
        started = time.process_time()
        tests = tier.read_tests(top, M)
        result = tier.compute(changes, M, None, tests)
        cpu = time.process_time() - started
        print(f"--tree: {len(tests)} test files, {len(changes)} changed paths, {cpu:.2f} s of CPU", file=sys.stderr)
        self.assertLess(cpu, 5.0)
        self.assertEqual((len(changes), result["needs"]["suite"]), (2000, True))
        self.assertIn("named by packages/", result["reasons"]["suite"][0])
        for _status, path in changes[::199] + changes[-10:]:  # and the same answers as a plain search of every test
            needles = {tier._norm(path), path.rsplit("/", 1)[-1]}
            plain = next((rel for rel, text in tests.items() if any(n in text for n in needles)), None)
            self.assertEqual(tier.named_by(path, tests), plain, path)


if __name__ == "__main__":
    unittest.main(verbosity=1)
