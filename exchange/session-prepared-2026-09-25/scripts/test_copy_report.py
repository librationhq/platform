#!/usr/bin/env python3
"""The witness of door 4708's A5 for copy-report.py, written before its cure (maker 4709).

The failure mode: a copy landed with a redacted address, a redacted name or an inserted
"*Landed copy…*" disclosure paragraph can never be extended again — the script's prefix test
and its alignment only understood account-name redactions, so the NEXT extension of the same
file is refused. Each test lands a copy through the script, commits it as a fixture repo's
origin/main, grows the source, and runs the script again.

    COPY_REPORT=<script> LANDING_WT=<checkout holding packages/spine/pii.py> python3 test_copy_report.py

COPY_REPORT defaults to the copy-report.py beside this file. Fixture bytes only: the account is
`fixtureuser`, the co-founder slug is a made-up name, and the address is assembled at run time
on the reserved `.invalid` domain so no address-shaped literal sits in this file.

The phone witnesses (records door 4710's A1 on part 15): a guard-refused phone-shaped run is
refused unless the landing's --machine-numbers list names it by source path, line and sha256;
every phone-shaped value here is built at run time, and no assertion message carries one."""
import hashlib
import os, pathlib, subprocess, sys, tempfile, unittest

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = os.environ.get("COPY_REPORT", str(HERE / "copy-report.py"))
LANDING = os.environ["LANDING_WT"]
sys.path.insert(0, LANDING)
from packages.spine import pii  # noqa: E402

ADDR = b"notify" + b"@" + b"mailer.invalid"      # refused by pii.registered_email, reserved TLD
HOMEPATH = b"/Users/fixtureuser/Work/scratch/notes.md"
NAME = b"Quill Ashdown"                            # the fixture co-founder, from the slug below
REVIEW = b"%d" % (31415 * 10**5 + 92653)          # a review-id-shaped run the guard reads as a telephone number, built at run time
MARKED = b"31415\xc2\xb792653"                     # the same digits, a middle dot after the fifth (a marked redaction)


class Fixture:
    def __init__(self, tmp):
        self.t = pathlib.Path(tmp)
        self.w = self.t / "w"; self.w.mkdir()
        (self.w / "packages").symlink_to(pathlib.Path(LANDING) / "packages")
        mem = self.t / "home/.claude/projects/-Users-fixtureuser/memory"; mem.mkdir(parents=True)
        (mem / "libration-cofounder-quill-ashdown.md").write_text("fixture\n")
        self.env = dict(os.environ, USER="fixtureuser", HOME=str(self.t / "home"),
                        GIT_AUTHOR_NAME="f", GIT_AUTHOR_EMAIL="f@example.com",
                        GIT_COMMITTER_NAME="f", GIT_COMMITTER_EMAIL="f@example.com")
        self.git("init", "-q"); self.git("commit", "-q", "--allow-empty", "-m", "root")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def git(self, *a):
        return subprocess.run(["git", "-C", str(self.w), *a], env=self.env,
                              capture_output=True, check=True).stdout

    def land(self, dst, data):
        """Commit `data` at `dst` and make it origin/main (what main carries)."""
        p = self.w / dst; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(data)
        self.git("add", "-f", dst); self.git("commit", "-q", "-m", "land")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def copy(self, src_bytes, dst, listed=()):
        """`listed`: (line, run, kind[, path]) rows for the landing's --machine-numbers list, keyed to this source unless a path is given."""
        src = self.t / "src.md"; src.write_bytes(src_bytes)
        extra = []
        if listed:
            tsv = self.t / "machine-numbers.tsv"
            tsv.write_text("".join(f"{(r[3:] or [src])[0]}\t{r[0]}\t{hashlib.sha256(r[1]).hexdigest()}\t{r[2]}\n" for r in listed))
            extra = ["--machine-numbers", str(tsv)]
        r = subprocess.run([sys.executable, "-B", SCRIPT, str(src), dst, str(self.w), *extra],
                           env=self.env, capture_output=True, cwd=str(self.t))
        out = self.w / dst
        return r.returncode, r.stdout + r.stderr, (out.read_bytes() if out.exists() else b"")


def clean(tc, data):
    tc.assertEqual(pii.non_fictional_pii(data.decode()), [], "the guard flags the landed copy")
    tc.assertTrue(b"fixtureuser" not in data, "the account name survived")
    tc.assertTrue(NAME.split()[0] not in data, "the co-founder's name survived")


class ExtendAfterRedaction(unittest.TestCase):
    def run_chain(self, dst, main0):
        with tempfile.TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            if main0 is not None:
                f.land(dst, main0)
            # 1: an account-name path and an address — the kinds today's script redacts on a first copy
            raw1 = (main0 or b"# DOCKET\n") + (b"- (01:00 IST) a path " + HOMEPATH + b" was read\n"
                    b"- (01:01 IST) the vendor wrote from " + ADDR + b" as attribution\n")
            rc, log, m1 = f.copy(raw1, dst)
            self.assertEqual(rc, 0, log); clean(self, m1); f.land(dst, m1)
            # 2: the NEXT extension, a clean line only (door 4708 A5) — exactly that line is appended
            raw2 = raw1 + b"- (02:00 IST) nothing to redact here\n"
            rc, log, m2 = f.copy(raw2, dst)
            self.assertEqual(rc, 0, log)
            self.assertTrue(m2.startswith(m1))
            self.assertEqual(m2[len(m1):], b"- (02:00 IST) nothing to redact here\n")
            f.land(dst, m2)
            # 3: all three kinds in one line — main's bytes stay a prefix, each kind disclosed
            raw3 = raw2 + b"- (03:00 IST) " + ADDR + b" and " + HOMEPATH + b" and " + NAME + b" and review " + REVIEW + b"\n"
            rc, log, m3 = f.copy(raw3, dst, listed=[(raw3.count(b"\n"), REVIEW, "github-review-id")])
            self.assertEqual(rc, 0, log)
            self.assertTrue(m3.startswith(m2)); clean(self, m3)
            tail = m3[len(m2):]
            self.assertEqual(tail.count(b"*Landed copy, appended section:"), 4, "four disclosure paragraphs")
            self.assertTrue(b"line %d: github-review-id" % raw3.count(b"\n") in tail, "the phone paragraph names the run's kind")
            # a copy with no first-line disclosure must not point at one
            self.assertEqual(b"the first line's count" in tail, main0 is None, "the first-line pointer")
            self.assertTrue(tail.endswith(b"- (03:00 IST) [an address-shaped token the person-data "
                                          b"guard refuses, redacted] and ~/Work/scratch/notes.md and "
                                          b"[the co-founder] and review " + MARKED + b"\n"), "the redacted line")
            f.land(dst, m3)
            # 4: a clean extension after a name redaction in main's copy
            raw4 = raw3 + b"- (04:00 IST) still clean\n"
            rc, log, m4 = f.copy(raw4, dst)
            self.assertEqual((rc, m4[len(m3):]), (0, b"- (04:00 IST) still clean\n"), log)
            self.assertTrue(m4.startswith(m3)); f.land(dst, m4)
            # 5: re-running on the same source appends nothing
            rc, log, m5 = f.copy(raw4, dst)
            self.assertTrue(rc == 0 and m5 == m4, "a re-run changed the copy")

    def test_a_file_already_on_main_is_extended_after_each_redaction_kind(self):
        self.run_chain("exchange/DOCKET-X.md", b"# DOCKET\n- (00:00 IST) on main already\n")

    def test_a_new_file_is_extended_after_each_redaction_kind(self):
        self.run_chain("exchange/NEW-X.md", None)

    def test_a_review_id_the_guard_reads_as_a_phone_is_marked_and_disclosed(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            rc, log, m = f.copy(b"# A DOOR REPORT\nits only output is review " + REVIEW + b" by the bot\n", "evidence/doors/x/DOOR-1.md",
                                listed=[(2, REVIEW, "github-review-id")])
            self.assertEqual(rc, 0, log); clean(self, m)
            self.assertTrue(m.startswith(b"*Landed copy: 1 phone-shaped token"), "the first-line disclosure")
            self.assertTrue(b"line 2: github-review-id" in m.split(b"\n")[0], "the disclosure names the run's kind")
            self.assertTrue(m.endswith(b"its only output is review " + MARKED + b" by the bot\n"), "the marked line")


def _shapes():
    """Five non-fictional phone shapes (door 4710's probe), built at run time, never printed."""
    a, b, c = 200 + 12, 300 + 45, 6000 + 789
    return [b"%d-%d-%d" % (a, b, c), b"(%d) %d-%d" % (a, b, c), b"%d.%d.%d" % (a, b, c),
            b"+1 %d %d %d" % (a, b, c), b"%d%d%d" % (a, b, c)]


def _marked(run):
    i = [j for j, ch in enumerate(run) if 48 <= ch <= 57][4] + 1
    return run[:i] + b"\xc2\xb7" + run[i:]


class MachineNumbersOnly(unittest.TestCase):
    """A guard-refused phone-shaped run lands only when the landing's list names it (door 4710 A1)."""
    DST = "evidence/doors/y/DOOR-2.md"

    def source(self, run):
        return b"# A REPORT\ncall the resident at " + run + b" about the leak\n"

    def test_a_an_unlisted_refused_run_is_refused_and_nothing_is_written(self):
        for run in _shapes():
            with self.subTest(shape=len(run)), tempfile.TemporaryDirectory() as tmp:
                f = Fixture(tmp)
                self.assertEqual(pii.non_fictional_pii(self.source(run).decode()), ["phone"], "the fixture is not refused by the guard")
                rc, log, m = f.copy(self.source(run), self.DST)
                self.assertEqual(rc, 2, "the script did not refuse")
                self.assertFalse((f.w / self.DST).exists(), "a file was written")
                self.assertTrue(run not in log, "the refusal printed the run")
                self.assertTrue(b"source line(s) 2;" in log, "the refusal names the source line")

    def test_b_a_list_naming_another_line_or_another_digest_is_refused(self):
        run = _shapes()[0]
        for case, listed in (("line", [(1, run, "github-review-id")]), ("digest", [(2, run + b"0", "github-review-id")]),
                             ("path", [(2, run, "github-review-id", "/nonexistent/other-source.md")])):
            with self.subTest(case=case), tempfile.TemporaryDirectory() as tmp:
                f = Fixture(tmp)
                rc, log, m = f.copy(self.source(run), self.DST, listed=listed)
                self.assertEqual(rc, 2, "the script did not refuse")
                self.assertFalse((f.w / self.DST).exists(), "a file was written")

    def test_c_a_listed_run_is_marked_every_digit_kept_and_its_kind_disclosed(self):
        run = _shapes()[0]
        with tempfile.TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            rc, log, m = f.copy(self.source(run), self.DST, listed=[(2, run, "fixture-machine-number")])
            self.assertEqual(rc, 0, "the script refused a listed run"); clean(self, m)
            self.assertTrue(m.endswith(b"call the resident at " + _marked(run) + b" about the leak\n"), "the marked line")
            self.assertTrue(b"line 2: fixture-machine-number" in m.split(b"\n")[0], "the disclosure names the run's kind")
            self.assertTrue(b"GitHub review id" not in m, "an origin the list did not give")

    def test_d_the_fictional_555_01xx_shape_is_unchanged_and_unflagged(self):
        run = b"%d-555-%04d" % (600 + 17, 142)
        with tempfile.TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            rc, log, m = f.copy(self.source(run), self.DST)
            self.assertEqual(rc, 0, "the script refused the fictional shape"); clean(self, m)
            self.assertTrue(m == self.source(run), "the fictional shape was changed or disclosed")


if __name__ == "__main__":
    print("script under test:", SCRIPT)
    unittest.main(argv=[sys.argv[0], "-v"])
