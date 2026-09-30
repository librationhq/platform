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
on the reserved `.invalid` domain so no address-shaped literal sits in this file."""
import os, pathlib, subprocess, sys, tempfile, unittest

HERE = pathlib.Path(__file__).resolve().parent
SCRIPT = os.environ.get("COPY_REPORT", str(HERE / "copy-report.py"))
LANDING = os.environ["LANDING_WT"]
sys.path.insert(0, LANDING)
from packages.spine import pii  # noqa: E402

ADDR = b"notify" + b"@" + b"mailer.invalid"      # refused by pii.registered_email, reserved TLD
HOMEPATH = b"/Users/fixtureuser/Work/scratch/notes.md"
NAME = b"Quill Ashdown"                            # the fixture co-founder, from the slug below
REVIEW = str(3141592653).encode()                  # a review-id-shaped run the guard reads as a telephone number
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

    def copy(self, src_bytes, dst):
        src = self.t / "src.md"; src.write_bytes(src_bytes)
        r = subprocess.run([sys.executable, "-B", SCRIPT, str(src), dst, str(self.w)],
                           env=self.env, capture_output=True, cwd=str(self.t))
        out = self.w / dst
        return r.returncode, r.stdout + r.stderr, (out.read_bytes() if out.exists() else b"")


def clean(tc, data):
    tc.assertEqual(pii.non_fictional_pii(data.decode()), [], "the guard flags the landed copy")
    tc.assertNotIn(b"/Users/fixtureuser", data)
    tc.assertNotIn(b"fixtureuser", data)
    tc.assertNotIn(NAME.split()[0], data)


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
            rc, log, m3 = f.copy(raw3, dst)
            self.assertEqual(rc, 0, log)
            self.assertTrue(m3.startswith(m2)); clean(self, m3)
            tail = m3[len(m2):]
            self.assertEqual(tail.count(b"*Landed copy, appended section:"), 4, tail)
            # a copy with no first-line disclosure must not point at one
            self.assertEqual(b"the first line's count" in tail, main0 is None, tail)
            self.assertTrue(tail.endswith(b"- (03:00 IST) [an address-shaped token the person-data "
                                          b"guard refuses, redacted] and ~/Work/scratch/notes.md and "
                                          b"[the co-founder] and review " + MARKED + b"\n"), tail)
            f.land(dst, m3)
            # 4: a clean extension after a name redaction in main's copy
            raw4 = raw3 + b"- (04:00 IST) still clean\n"
            rc, log, m4 = f.copy(raw4, dst)
            self.assertEqual((rc, m4[len(m3):]), (0, b"- (04:00 IST) still clean\n"), log)
            self.assertTrue(m4.startswith(m3)); f.land(dst, m4)
            # 5: re-running on the same source appends nothing
            rc, log, m5 = f.copy(raw4, dst)
            self.assertEqual((rc, m5), (0, m4), log)

    def test_a_file_already_on_main_is_extended_after_each_redaction_kind(self):
        self.run_chain("exchange/DOCKET-X.md", b"# DOCKET\n- (00:00 IST) on main already\n")

    def test_a_new_file_is_extended_after_each_redaction_kind(self):
        self.run_chain("exchange/NEW-X.md", None)

    def test_a_review_id_the_guard_reads_as_a_phone_is_marked_and_disclosed(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Fixture(tmp)
            rc, log, m = f.copy(b"# A DOOR REPORT\nits only output is review " + REVIEW + b" by the bot\n", "evidence/doors/x/DOOR-1.md")
            self.assertEqual(rc, 0, log); clean(self, m)
            self.assertTrue(m.startswith(b"*Landed copy: 1 phone-shaped token"), m)
            self.assertTrue(m.endswith(b"its only output is review " + MARKED + b" by the bot\n"), m)


if __name__ == "__main__":
    print("script under test:", SCRIPT)
    unittest.main(argv=[sys.argv[0], "-v"])
