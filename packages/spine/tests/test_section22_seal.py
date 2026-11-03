"""THE §22 SEAL, DRIVEN — the founder's sealed manifest, attacked nine ways.

**WHAT THIS FILE IS THE WITNESS FOR.** Until 2026-08-19 the acceptance oracle's
own executables were pinned by a RELATION — `CAMPAIGN_CONTRACT.md`'s START
MANIFEST row read *"drift-guarded byte-exact against the canon's §22 on every
run"* — and "the canon" resolved to this repo's own traveling copy, overridable
by `CANON_FILE`. So a hand that edited an embedded §22 block and re-materialized
its file moved BOTH SIDES of the comparison. **The check was structurally
incapable of objecting.** It did not object five times across two days and 535
lines (`f97b54b`, `295718d`, `7a60d5f`, `82261fb`, `506c7fa`), while printing
green every time. The Card, one block inside that same document, had a CONSTANT
since June and has been honest ever since. §22 got a mirror; the Card got a
number. The founder's resolution of 2026-08-19 gives §22 a number too, and this
file is what proves the number can refuse.

**EVERY DRIVE HERE IS A DRIVE, NOT A PREDICTION.** This campaign has been wrong
four separate times about a sabotage it reasoned about instead of running, and
has caught five vacuous witnesses that passed because they measured their own
fixture. So each case below MUTATES a real artifact in a temp sandbox and RUNS
the real guard as a subprocess, then asserts on its exit code and its printed
words. Nothing here asserts against a mock.

**IT NEVER TOUCHES THE REAL TREE.** Every drive copies what it needs into a
`TemporaryDirectory` and runs there. A witness for a tamper guard that tampered
with the repo to make its point would be its own worst finding.

THE NINE CASES, and where each lives:

  T1  a block moves, the pin does not      -> RED, and the message NAMES the block
  T2  a block moves AND the pin re-seals   -> GREEN (the lawful motion works)
  T3  the pin moves, the blocks do not     -> RED (a pin adrift from its subject)
  T4  `CANON_FILE` decoy in the environment-> zero effect; the override is gone
  T5  a block the pin does not cover       -> RED (the manifest is TOTAL)
  T6  the refresh proposer vs the master   -> the VAULT's own guard; see below
  T7  the fail-open branch without `ok`    -> the amendment is load-bearing
  T8  six declared, four wired, two        -> the waiver is the only excuse, and
      waived in place                         an unwaived placeholder is RED
  T9  §18's Registry row vs the seal       -> RED when the constitution and its
      it registers                            enforcement root disagree
  T10 a workflow's Python or Node vs the   -> RED when CI sets up a version the
      image's (added 2026-11-03)              Dockerfile's FROM tags do not ship

**T6 IS NOT ABSENT — IT LIVES IN THE REPOSITORY THAT OWNS ITS SUBJECT.** Its
subject is the vault master's §22 and the vault's refresh proposer, and neither
exists in this repo; a test here could only skip, and a skip that always skips is
the silent pass this whole repair exists to kill. Its permanent teeth are in
`Libration Docs`, run by that repo's pre-commit hook: `1_Truth/hooks/
test-refresh-proposal.sh` holds that a refresh can never revert or delete a
repo's live §22 block — including, since the founder's ruling 2 of 2026-08-19,
that a TEMPLATE block in the vault master is never proposed into a traveler.
That property used to come free from a master holding no blocks; the master now
holds templates plus the seal, so it is BUILT and DRIVEN there instead.

**THE AUTHORITY FOR EVERYTHING THIS FILE PINS** is the founder's four rulings at
`1_Truth/decisions/2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md`
(vault `f17bd89`), recorded BEFORE they touched a constitutional byte — because
an earlier draft of this act carried a founder quotation that resolved to no
record at all, and an independent door refused it for exactly that.
"""
from __future__ import annotations

import hashlib
import importlib.util
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[3]
CANON = ROOT / "3_Engineering.md"
CHECK_PINS = ROOT / "evals" / "check_pins.py"
RUN_EVALS = ROOT / "evals" / "run_evals.py"

#: The pin-bearing files `check_pins.py` hashes; a sandbox needs the real bytes
#: or their own pins go red and drown the signal we are actually driving.
REAL_PINNED = ("1_Vision.md", "CAMPAIGN_CONTRACT.md",
               "exchange/MERGED_FLOORS_PROPOSAL.md")


def _load(path: pathlib.Path, name: str):
    """Load a module by path — no package, no sys.path surgery, no shadowing."""
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader, path
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


check_pins = _load(CHECK_PINS, "_seal_check_pins")
run_evals = _load(RUN_EVALS, "_seal_run_evals")


class _Sandbox:
    """A throwaway tree that `evals/check_pins.py` can be run inside for real.

    Carries the real pinned files (so only the leg under test can go red), the
    canon text the drive wants, an `evals/check_pins.py` whose two sealed
    constants the drive may rewrite, and empty stand-ins for the rest of
    CANONICAL — which is an existence list, so empty files satisfy it honestly.
    """

    def __init__(self, canon_text: str, manifest: str | None = None,
                 seal: str | None = None):
        self.dir = pathlib.Path(tempfile.mkdtemp(prefix="s22seal-"))
        (self.dir / "evals").mkdir()
        (self.dir / "exchange").mkdir()
        for rel in REAL_PINNED:
            shutil.copy2(ROOT / rel, self.dir / rel)
        (self.dir / "3_Engineering.md").write_text(canon_text, encoding="utf-8")
        for rel in check_pins.CANONICAL:
            p = self.dir / rel
            if not p.exists():
                p.write_text("", encoding="utf-8")
        src = CHECK_PINS.read_text(encoding="utf-8")
        if manifest is not None:
            src = self._replace_manifest(src, manifest)
        if seal is not None:
            src = self._sub(r'CANON_SECTION22_SHA256 = "[0-9a-f]{64}"',
                            f'CANON_SECTION22_SHA256 = "{seal}"', src)
        (self.dir / "evals" / "check_pins.py").write_text(src, encoding="utf-8")

    @staticmethod
    def _sub(pattern: str, repl: str, src: str) -> str:
        """`re.sub` with a LITERAL replacement.

        A plain string replacement is escape-processed, so the `\\n` in a
        rewritten manifest becomes a real newline and the sandbox's
        `check_pins.py` will not parse. A callable replacement is taken
        literally. (Found by driving it, 2026-08-19 — the first version of this
        helper wrote a file with unterminated string literals and both sandboxes
        died on a SyntaxError instead of on the guard under test.)
        """
        out, n = re.subn(pattern, lambda _m: repl, src, count=1)
        assert n == 1, f"sandbox rewrite matched {n} times: {pattern}"
        return out

    def _replace_manifest(self, src: str, manifest: str) -> str:
        lines = "".join(f'    "{ln}\\n"\n' for ln in manifest.splitlines())
        return self._sub(r"CANON_SECTION22_MANIFEST = \(\n(?:.*?\n)*?\)\n",
                         f"CANON_SECTION22_MANIFEST = (\n{lines})\n", src)

    def run(self) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, "evals/check_pins.py"], cwd=self.dir,
            capture_output=True, text=True, timeout=120,
            # The decoy must be proved inert, so it is set on EVERY drive.
            env={**os.environ, "CANON_FILE": "/tmp/definitely-not-the-canon.md"})

    def close(self) -> None:
        shutil.rmtree(self.dir, ignore_errors=True)


def _mutate_block(text: str, path: str, old: str, new: str) -> str:
    """Change bytes INSIDE one named EXECUTABLE block and nowhere else."""
    begin = f"<!-- EXECUTABLE: {path} BEGIN -->"
    end = f"<!-- EXECUTABLE: {path} END -->"
    head, _, rest = text.partition(begin)
    body, _, tail = rest.partition(end)
    assert body, f"{path} block not found"
    assert old in body, f"anchor absent from the {path} block: {old!r}"
    return head + begin + body.replace(old, new, 1) + end + tail


class Section22Seal(unittest.TestCase):
    maxDiff = None

    def setUp(self) -> None:
        self.canon = CANON.read_text(encoding="utf-8")
        self.boxes: list[_Sandbox] = []

    def tearDown(self) -> None:
        for box in self.boxes:
            box.close()

    def _box(self, *a, **k) -> _Sandbox:
        box = _Sandbox(*a, **k)
        self.boxes.append(box)
        return box

    # ── the control: an untouched sandbox is GREEN ───────────────────────────
    # Without this, every RED below could be a red that a broken sandbox would
    # have produced anyway — which is exactly how a vacuous witness reads.
    def test_T0_control_untouched_sandbox_is_green(self) -> None:
        r = self._box(self.canon).run()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("§22 seal: ✓ intact", r.stdout)

    # ── T1 ───────────────────────────────────────────────────────────────────
    def test_T1_block_moves_and_the_pin_does_not(self) -> None:
        """One byte inside a block, pin untouched: RED, and it NAMES the block."""
        mutated = _mutate_block(self.canon, "loop.sh",
                                'SLEEP_SECS="${SLEEP_SECS:-2}"',
                                'SLEEP_SECS="${SLEEP_SECS:-3}"')
        self.assertNotEqual(mutated, self.canon, "the mutation did not land")
        r = self._box(mutated).run()
        self.assertEqual(r.returncode, 1, "a moved block passed the seal")
        self.assertIn("§22 HAS MOVED AWAY FROM THE FOUNDER'S SEAL", r.stdout)
        self.assertIn("~ loop.sh", r.stdout)
        self.assertIn("CHANGED", r.stdout)
        # A guard that cannot say WHAT changed sends a reader hunting: the four
        # blocks that did not move must not be accused.
        for quiet in ("evals/run_evals.py", "evals/statespec_shards.py",
                      ".gitignore", ".github/workflows/ai-code-gates.yml"):
            self.assertNotIn(f"~ {quiet}", r.stdout)
        self.assertIn("the founder re-seals", r.stdout.lower())

    # ── T2 ───────────────────────────────────────────────────────────────────
    def test_T2_block_moves_and_the_pin_re_seals_in_the_same_act(self) -> None:
        """The lawful motion: change a block, re-seal in the same act -> GREEN."""
        mutated = _mutate_block(self.canon, "loop.sh",
                                'SLEEP_SECS="${SLEEP_SECS:-2}"',
                                'SLEEP_SECS="${SLEEP_SECS:-3}"')
        box = self._box(mutated)
        want = check_pins.section22_manifest(str(box.dir / "3_Engineering.md"))
        self.assertNotEqual(want, check_pins.CANON_SECTION22_MANIFEST)
        box.close()
        self.boxes.remove(box)
        r = self._box(mutated, manifest=want,
                      seal=hashlib.sha256(want.encode()).hexdigest()).run()
        self.assertEqual(r.returncode, 0,
                         "the lawful motion was refused:\n" + r.stdout + r.stderr)
        self.assertIn("§22 seal: ✓ intact", r.stdout)

    # ── T3 ───────────────────────────────────────────────────────────────────
    def test_T3_the_pin_moves_alone(self) -> None:
        """A pin adrift from its subject is as bad as the reverse: RED."""
        r = self._box(self.canon, seal="0" * 64).run()
        self.assertEqual(r.returncode, 1, "a lone pin move passed")
        self.assertIn("THE PIN AND ITS OWN MANIFEST DISAGREE", r.stdout)
        # And the same with the manifest half moved instead of the hash half.
        # Forged by flipping ONE hex digit of the first entry, derived from the
        # constant itself — never a hardcoded prefix, which silently stops
        # forging anything the first time the seal moves (it did exactly that
        # on the re-seal of 2026-08-19, and this drive went green on a mutation
        # that was a no-op).
        head = check_pins.CANON_SECTION22_MANIFEST[:1]
        forged = ("f" if head != "f" else "e") + \
            check_pins.CANON_SECTION22_MANIFEST[1:]
        self.assertNotEqual(forged, check_pins.CANON_SECTION22_MANIFEST)
        r2 = self._box(self.canon, manifest=forged).run()
        self.assertEqual(r2.returncode, 1, "a forged manifest half passed")
        self.assertIn("THE PIN AND ITS OWN MANIFEST DISAGREE", r2.stdout)

    # ── T4 ───────────────────────────────────────────────────────────────────
    def test_T4_the_CANON_FILE_override_is_gone(self) -> None:
        """A decoy canon named in the environment has ZERO effect anywhere."""
        decoy = pathlib.Path(tempfile.mkdtemp(prefix="s22decoy-")) / "decoy.md"
        decoy.write_text("# not the canon, and carries no blocks at all\n",
                         encoding="utf-8")
        try:
            env = {**os.environ, "CANON_FILE": str(decoy)}
            # 1 · the enforcement root ignores it (run in the REAL tree, which
            #     is read-only for this drive — check_pins writes nothing).
            r = subprocess.run([sys.executable, "evals/check_pins.py"],
                               cwd=ROOT, capture_output=True, text=True,
                               timeout=120, env=env)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertIn("§22 seal: ✓ intact", r.stdout)
            # 2 · the oracle's own two canon-reading guards ignore it. If the
            #     override still existed, both would read a file with no Card
            #     and no blocks, and both would be red.
            g = subprocess.run(
                [sys.executable, "-c",
                 "import importlib.util,sys;"
                 "s=importlib.util.spec_from_file_location('re_','evals/run_evals.py');"
                 "m=importlib.util.module_from_spec(s);s.loader.exec_module(m);"
                 "print('CANON=',m.CANON);"
                 "sys.exit(0 if (m.run_drift_guard() and m.run_card_guard()) else 1)"],
                cwd=ROOT, capture_output=True, text=True, timeout=300, env=env)
            self.assertEqual(g.returncode, 0, g.stdout + g.stderr)
            self.assertIn("CANON= 3_Engineering.md", g.stdout)
        finally:
            shutil.rmtree(decoy.parent, ignore_errors=True)
        # 3 · and the name is gone from every executable position, not merely
        #     out-performed. The only survivors are the prose that records the
        #     removal, so this counts ASSIGNMENTS and READS, never mentions.
        for rel in ("evals/run_evals.py", "loop.sh", "evals/check_pins.py"):
            src = (ROOT / rel).read_text(encoding="utf-8")
            body = "\n".join(ln for ln in src.splitlines()
                             if not ln.lstrip().startswith("#"))
            self.assertNotIn("CANON_FILE=", body, rel)
            self.assertNotIn('"CANON_FILE"', body, rel)
            self.assertNotIn("$CANON_FILE", body, rel)

    # ── T5 ───────────────────────────────────────────────────────────────────
    def test_T5_the_manifest_is_total_over_section22(self) -> None:
        """A block the pin does not cover is a RED, never an uncovered pass."""
        extra = (self.canon
                 + "\n<!-- EXECUTABLE: evals/smuggled.py BEGIN -->\n```\n"
                   "#!/usr/bin/env python3\n"
                   '"""a sixth block nobody sealed."""\n'
                   "```\n<!-- EXECUTABLE: evals/smuggled.py END -->\n")
        r = self._box(extra).run()
        self.assertEqual(r.returncode, 1, "an unsealed sixth block passed")
        self.assertIn("+ evals/smuggled.py", r.stdout)
        self.assertIn("APPEARED", r.stdout)
        # The removal direction too — a block deleted from §22 must not be
        # silently "fewer things to check".
        without = self.canon.split("<!-- EXECUTABLE: .gitignore BEGIN -->")[0] \
            + self.canon.split("<!-- EXECUTABLE: .gitignore END -->", 1)[1]
        r2 = self._box(without).run()
        self.assertEqual(r2.returncode, 1, "a deleted block passed")
        self.assertIn("- .gitignore", r2.stdout)
        self.assertIn("REMOVED", r2.stdout)

    # ── the two extractions may never drift ──────────────────────────────────
    def test_the_two_extractions_agree_block_for_block(self) -> None:
        """`check_pins` copied the drift guard's method; prove it stayed copied.

        The canonical form IS the seal. Two implementations of it is a real cost,
        accepted on purpose (a verifier that imported its extractor from its own
        subject could be taught to lie), and this is the price paid for it.
        """
        mine = check_pins.section22_manifest(str(CANON))
        theirs = {}
        name, buf = None, []
        for line in CANON.read_text(encoding="utf-8").splitlines():
            if m := run_evals._BEGIN.match(line):
                name, buf = m.group(1), []
                continue
            if name and run_evals._END.match(line):
                theirs[name] = "\n".join(buf) + "\n"
                name = None
                continue
            if name and not line.startswith("```"):
                buf.append(line)
        rebuilt = "".join(
            f"{hashlib.sha256(b.encode()).hexdigest()}  {n}\n"
            for n, b in sorted(theirs.items()))
        self.assertEqual(mine, rebuilt,
                         "the enforcement root and the drift guard now extract "
                         "§22 differently — the seal means two things")
        self.assertEqual(mine, check_pins.CANON_SECTION22_MANIFEST)

    # ── T7 ───────────────────────────────────────────────────────────────────
    def test_T7_the_fail_open_amendment_is_load_bearing(self) -> None:
        """A missing gate FAILS — and without the amendment's line it would not."""
        missing = [("gate-that-is-not-there",
                    "libration-no-such-command-9d3f1a")]
        ok, executed = run_evals.run_command_list(missing, "gate-check")
        self.assertFalse(ok, "a missing gate reported as not-a-failure")
        self.assertEqual(executed, 0)
        # RED-FIRST, DRIVEN: strip `ok = False` from the branch and watch the
        # same input come back green. If this half ever passes, the assertion
        # above is decoration.
        src = RUN_EVALS.read_text(encoding="utf-8")
        broken = src.replace(
            "            ok = False\n"
            '            print(f"  ✗ command not found — a missing gate is a '
            'FAILURE, not a skip: {cmd}")\n',
            '            print(f"  ~ skipped: {cmd}")\n', 1)
        self.assertNotEqual(broken, src, "the amended branch was not found")
        tmp = pathlib.Path(tempfile.mkdtemp(prefix="s22failopen-"))
        try:
            p = tmp / "run_evals_regressed.py"
            p.write_text(broken, encoding="utf-8")
            regressed = _load(p, "_seal_run_evals_regressed")
            was_ok, _ = regressed.run_command_list(missing, "gate-check")
            self.assertTrue(was_ok,
                            "the pre-amendment branch already failed closed — "
                            "this witness proves nothing")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    # ── T8 ───────────────────────────────────────────────────────────────────
    def test_T8_six_declared_four_wired_two_waived_in_place(self) -> None:
        """SIX stay declared. Four run. Two are waived — visibly, and dated.

        The founder's ruling 1 (`1_Truth/decisions/2026-08-19-amendment-1-the-
        four-rulings-the-seal-act-needed.md`, vault `f17bd89`): waive in place,
        never delete. Six declared is what keeps the PINNED AC-8 floor's
        "6 GATE_CHECKS × 4" arithmetic true without moving `FLOORS_SHA256`, and
        what keeps CONTINUITY_CHARTER's "the six GATE_CHECKS wired" reachable.

        THE WAIVED SET MOVED ON 2026-08-29, AND THIS WITNESS IS WHAT MADE THAT
        MOVE ANNOUNCE ITSELF: it failed on the ceremony's first run with its own
        sentence — "that is a founder act, not a code change" — and it was. HIS
        RULING (Eighth Council ruling 6, re-affirmed with the §22 re-seal risk
        seen), THIS HAND'S KEYSTROKES under his written 2026-08-29 exemption.
        `policy-floors` left this set by being PAID, never by being excused:
        D-121 landed `test_policy_floors.py` — E5.3's four floors failing closed
        AS A SET, the exact command the row always claimed — and D-124 made
        floor 3's second half real in schema (0112). The row is WIRED and now
        EXECUTES; its waiver entry was REMOVED rather than restyled, because a
        retire-form left as a dict VALUE keeps the label waived and the runner
        filters waived labels out of execution — a row that prints its own
        retirement while never running is the fail-open wearing a new hat.
        Two debts remain honestly unpaid and still print on every run.
        """
        import shlex
        checks = dict(run_evals.GATE_CHECKS)
        self.assertEqual(len(run_evals.GATE_CHECKS), 6, run_evals.GATE_CHECKS)
        self.assertEqual(len(checks), 6, "a duplicate label would hide a row")
        waived = set(run_evals.GATE_CHECK_WAIVERS)
        self.assertEqual(
            waived, {"judgment-invariants", "exit-drill"},
            "the waived set moved — that is a founder act, not a code change")
        self.assertNotIn(
            "policy-floors", run_evals.GATE_CHECK_WAIVERS,
            "the retired waiver came back as a dict entry — any value here, "
            "even a struck retire-form, holds the row back from the runner")

        # 1 · every waiver is DATED and cites its record, and says WAIVED not
        #     removed. A waiver a reader cannot audit is just a skip.
        for label in sorted(waived):
            with self.subTest(waiver=label):
                text = run_evals.GATE_CHECK_WAIVERS[label]
                self.assertIn("2026-08-19", text)
                self.assertIn("f17bd89", text)
                self.assertIn("NOT REMOVED", text)

        # 2 · a waived row's placeholder is STILL RED if it ever reaches the
        #     runner. The waiver is the only thing holding it back — not the
        #     fail-open, which this act closed.
        for label in sorted(waived):
            with self.subTest(placeholder=label):
                ok, executed = run_evals.run_command_list(
                    [(label, checks[label])], "gate-check")
                self.assertFalse(ok, f"{label} passed while naming no command")
                self.assertEqual(executed, 0)

        # 3 · the four UNWAIVED rows name commands and modules that resolve,
        #     so a wired row cannot rot back into a placeholder unnoticed.
        for label, cmd in run_evals.GATE_CHECKS:
            if label in waived:
                continue
            with self.subTest(wired=label):
                argv = shlex.split(cmd)
                self.assertTrue(shutil.which(argv[0]), f"{label}: {argv[0]}")
                for token in argv:
                    if token.startswith("packages."):
                        mod = ROOT / (token.replace(".", "/") + ".py")
                        self.assertTrue(mod.exists(), f"{label}: {mod}")

    def test_T8b_an_unwaived_placeholder_cannot_be_added_quietly(self) -> None:
        """A new row with no command and no waiver is RED — no silent debt."""
        ok, executed = run_evals.run_command_list(
            [("smuggled-check", "<a check nobody wired and nobody waived>")],
            "gate-check")
        self.assertFalse(ok, "an unwaived placeholder passed")
        self.assertEqual(executed, 0)

    def test_T8c_no_founder_quotation_without_a_committed_record(self) -> None:
        """Ruling 1's general rule, made mechanical over the sealed bytes.

        The door's central finding was a verbatim founder quotation that
        resolved to no record, sitting inside §22 bytes every session loads
        first. The rule the founder set is general: no sentence attributed to
        him may appear in code, tests, or constitutional text unless it
        resolves to a committed record. This pins the one that was caught, and
        holds the §22 surface to citing records rather than asserting quotes.
        """
        # Assembled from fragments so the literal never sits in this file —
        # the same trick `run_evals.py` uses for the CARD markers. A scanner
        # that trips on its own source is a scanner nobody can keep.
        forbidden = "wire the three " + "wireable"
        for rel in ("3_Engineering.md", "evals/run_evals.py",
                    "evals/check_pins.py", "loop.sh",
                    "packages/spine/tests/test_section22_seal.py"):
            src = (ROOT / rel).read_text(encoding="utf-8")
            self.assertNotIn(forbidden, src, rel)
        # And every founder-attributed ruling on this surface names its record.
        canon = CANON.read_text(encoding="utf-8")
        for label in run_evals.GATE_CHECK_WAIVERS:
            self.assertIn(label, canon)
        self.assertIn(
            "2026-08-19-amendment-1-the-four-rulings-the-seal-act-needed.md",
            RUN_EVALS.read_text(encoding="utf-8"),
            "the GATE_CHECKS ruling must cite the committed record that carries it")

    def test_T9_the_registry_row_agrees_with_the_seal_it_registers(self) -> None:
        """§18's Registry row must print the SAME seal the enforcement root holds.

        ADDED 2026-08-29 because of a MEASURED failure, not a hypothetical one.
        The batched §22 ceremony moved `CANON_SECTION22_SHA256` in
        `evals/check_pins.py` and left §18's Registry row printing the
        SUPERSEDED value beside three superseded block hashes. For the length of
        that walk the constitution showed one number and the seal it registers
        showed another — the exact condition that row's own opening sentence
        exists to refuse, "a number that moved and shows one value is the record
        this act exists to refuse" — and NOTHING CAUGHT IT. `check_pins.py`
        hashes the BLOCKS, never the prose about them, so every gate stayed
        green while the record was false. A reading door found it
        (`evals/records/door-the-road-walk-2026-08-29.md`, DOOR 1, F-S1, FATAL).

        A record that CANNOT drift is worth more than a record somebody
        remembered to update. So this is the mechanism: the next re-seal that
        forgets this row fails here, in the same act, instead of shipping a
        constitution that lies about its own seal.

        SCOPE, STATED TRUTHFULLY (F5, 2026-08-29): it reads §18's Registry row
        and nothing else — the ONE line of `3_Engineering.md` beginning
        `- **§22 executable manifest —`, sliced out before either regex runs.
        An earlier draft matched over the whole file and was correct only by
        coincidence, because no other line happened to carry either shape; a
        future §17 changelog row narrating a seal would have broken it silently.
        Inside that row it reads the two anchors the row prints for machines:
        the single full-length digest after "canonical-manifest sha256", and the
        `<prefix>…  <path>` pairs of the block list. Historical values are
        printed truncated and NOT in the pair form, so the chain of prior seals
        — the row's whole point — stays free to grow without this witness
        objecting, and cannot be mistaken for the list in force.
        """
        rows = [ln for ln in CANON.read_text(encoding="utf-8").splitlines()
                if ln.startswith("- **§22 executable manifest —")]
        self.assertEqual(
            len(rows), 1,
            "§18's Registry row must be exactly ONE line beginning "
            "`- **§22 executable manifest —`; found %d. This witness reads that "
            "row and nothing else, so a row that split or vanished must red "
            "here rather than quietly stop being checked." % len(rows))
        text = rows[0]

        heads = re.findall(
            r"canonical-manifest sha256 \*\*`([0-9a-f]{64})`\*\*", text)
        self.assertEqual(
            len(heads), 1,
            "§18's Registry row must print exactly ONE full-length "
            "canonical-manifest sha256 — the one in force. Found: %r" % (heads,))
        self.assertEqual(
            heads[0], check_pins.CANON_SECTION22_SHA256,
            "THE CONSTITUTION AND ITS ENFORCEMENT ROOT DISAGREE ABOUT THE "
            "SEAL. §18's Registry row says %s; evals/check_pins.py holds %s. "
            "A §22 re-seal moves BOTH, in the same act, or the record is false "
            "— which is the 2026-08-29 F-S1 shape this witness exists to "
            "refuse." % (heads[0], check_pins.CANON_SECTION22_SHA256))

        manifest = {}
        for line in check_pins.CANON_SECTION22_MANIFEST.splitlines():
            if not line.strip():
                continue
            digest, path = line.split("  ", 1)
            manifest[path.strip()] = digest.strip()

        pairs = re.findall(r"`([0-9a-f]{8})…  ([^`]+)`", text)
        dupes = sorted({p for _h, p in pairs
                        if [q for _g, q in pairs].count(p) > 1})
        self.assertEqual(
            dupes, [],
            "§18's Registry row prints the machine pair `<prefix>…  <path>` "
            "TWICE for %s. Last-wins would then let a SUPERSEDED block list "
            "stand earlier in the row while the live one closes it, and this "
            "witness would read only the live one and call the row true — the "
            "F-S1 shape going invisible, which is the one thing it exists to "
            "refuse. Prior hashes belong in the chain prose, truncated and "
            "outside the pair form." % dupes)
        printed = {p: h for h, p in pairs}
        self.assertEqual(
            set(printed), set(manifest),
            "the block list §18 prints is not the set the seal covers — "
            "printed %s, sealed %s" % (sorted(printed), sorted(manifest)))
        for path in sorted(manifest):
            with self.subTest(block=path):
                self.assertTrue(
                    manifest[path].startswith(printed[path]),
                    "§18 prints `%s…` for %s; the sealed manifest has %s. The "
                    "row invites any reader to recompute the number without "
                    "asking us — a stale prefix makes that invitation a lie."
                    % (printed[path], path, manifest[path]))

    def test_T10_every_workflow_interpreter_is_the_image_s(self) -> None:
        """CI's interpreters must be production's, not a second choice.

        ADDED 2026-11-03. Q9 (`exchange/RULINGS_2026-09-02.md:21`) aligned CI
        to 3.14 and the alignment sat unlanded while the image shipped 3.14:
        the gate of record judged one interpreter and production ran another,
        and nothing measured the gap. Each python-version and node-version
        key under .github/workflows/ must equal the version tag on the
        Dockerfile's FROM python:<v>-slim and FROM node:<v>-slim lines. The
        tag is read before any @sha256: digest, so pinning the base images
        by digest keeps this witness reading the same version.
        """
        docker = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        want = {}
        for image in ("python", "node"):
            pattern = (r'^FROM\s+(?:--\S+\s+)*%s:([0-9][0-9.]*)-slim'
                       r'(?:@sha256:[0-9a-f]{64})?(?:\s|$)')
            tags = re.findall(pattern % image, docker, re.M)
            self.assertEqual(len(tags), 1,
                             "the Dockerfile must name ONE %s:<v>-slim base; "
                             "found %r" % (image, tags))
            want[image] = tags[0]
        seen = []
        flows = sorted((ROOT / ".github" / "workflows").glob("*.y*ml"))
        for flow in flows:
            text = flow.read_text(encoding="utf-8")
            # \x22 and \x27 are the two quote characters a YAML value may wear.
            for m in re.finditer(
                    r'^\s*(python|node)-version:\s*[\x22\x27]?([^\x22\x27\s#]+)',
                    text, re.M):
                got = m.group(2)
                seen.append((flow.name, m.group(1)))
                with self.subTest(workflow=flow.name, kind=m.group(1),
                                  line=text.count("\n", 0, m.start()) + 1):
                    self.assertEqual(
                        got, want[m.group(1)],
                        "%s sets up %s %s; the image ships %s. The gate of "
                        "record must judge production's interpreter."
                        % (flow.name, m.group(1), got, want[m.group(1)]))
        self.assertEqual(sorted({kind for _f, kind in seen}),
                         ["node", "python"],
                         "found no python-version or node-version at all, so "
                         "this witness would pass by reading nothing")


if __name__ == "__main__":
    unittest.main()
