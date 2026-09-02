"""THE FREEZE MUST BE ABLE TO REFUSE.

`crucible/boot.sh --freeze` stamps CRUCIBLE_TIP into itself and the hash
table into BOOK_0_MANIFEST.md §4; `--verify` (acts 1–2) is the only witness
that a tree IS the frozen record. A verifier that cannot go RED is a
formality, so every refusal it can make is DRIVEN here, in a throwaway git
repo built from a COPY of the real `crucible/boot.sh` and a minimal manifest
of the real one's shape — never the real repo, whose stamp is the founder's
act.

WHY THE TAMPERS USE `git update-index --assume-unchanged`: act 1 asks git
whether anything bound moved (ancestry, `diff --quiet`, a clean tree), and a
plain edit or deletion is caught THERE, before a hash is read. `--assume-
unchanged` makes git look away from an edit and from a deletion alike — so
it is the only way act 2's hashes are ever the last line, and the reason act
2 exists beside act 1.

No DB, no SPINE_TEST_WORKER, no db_util, no psycopg. Needs bash, git and
shasum on PATH — the shard's ubuntu and this machine both carry them — and
FAILS, never skips, when one is missing: a guard that cannot run fails
closed. Nothing here writes outside its own `mkdtemp`.
"""
import hashlib
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
BOOT = REPO / "crucible" / "boot.sh"
MANIFEST_REL = "crucible/BOOK_0_MANIFEST.md"

for _tool in ("bash", "git", "shasum"):
    if shutil.which(_tool) is None:
        raise RuntimeError(
            f"`{_tool}` is not on PATH — this witness cannot run, so it FAILS "
            "rather than skips (a guard that cannot run fails closed).")

# The real manifest's shape, reduced: §2 tables (one multi-name cell, one
# row marked not yet written, the manifest's own row, boot.sh's row), a §3,
# a §4 fenced placeholder, a §5 after it.
MANIFEST = """# BOOK 0 — scratch manifest

## §1 · FORMAT

prose

## §2 · THE BIND LIST

### 2.1 · THE COVENANT

| path | why bound |
|---|---|
| `covenant.md` | the covenant |

### 2.2 · TWO IN ONE CELL

| path | why bound |
|---|---|
| `docs/a.md`, `b.md` | the second inherits the first's directory |

### 2.3 · THE BOOKS

| path | status |
|---|---|
| `crucible/BOOK_0_MANIFEST.md` | **this file** — regenerates at freeze |
| `crucible/NOT_YET.md` | ⚠ **not yet written** — skipped only while absent |
| `crucible/boot.sh` | regenerates at freeze |

## §3 · WHAT IS NOT BOUND

- `loose.md` — tracked, unbound

## §4 · THE HASH TABLE

> placeholder

```
CRUCIBLE_TIP      0000000000000000000000000000000000000000
GENERATED_AT      0000-00-00T00:00:00Z
GENERATED_BY      crucible/boot.sh (skeleton — never run)
FILE_COUNT        0
MANIFEST_SHA256   0000000000000000000000000000000000000000000000000000000000000000

0000000000000000000000000000000000000000000000000000000000000000       0  covenant.md
…
```

## §5 · AFTER THE TABLE

prose that must survive a freeze untouched
"""

BOUND = ["covenant.md", "crucible/boot.sh", "docs/a.md", "docs/b.md"]  # C order


class Scratch:
    """A throwaway repo with a copy of the REAL boot.sh."""

    def __init__(self):
        self.root = pathlib.Path(tempfile.mkdtemp(prefix="libration-freeze-"))
        self.env = dict(
            os.environ,
            GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull,
            GIT_AUTHOR_NAME="witness", GIT_AUTHOR_EMAIL="hand@example.edu",
            GIT_COMMITTER_NAME="witness", GIT_COMMITTER_EMAIL="hand@example.edu")
        self.write("covenant.md", "the covenant\n")
        self.write("docs/a.md", "a\n")
        self.write("docs/b.md", "b\n")
        self.write("loose.md", "tracked but not bound\n")
        self.write(MANIFEST_REL, MANIFEST)
        (self.root / "crucible").mkdir(exist_ok=True)
        shutil.copy(BOOT, self.root / "crucible" / "boot.sh")
        self.git("-c", "init.defaultBranch=main", "init", "-q")
        self.tip = self.commit("the tip")

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def read(self, rel):
        return (self.root / rel).read_text()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], env=self.env,
                              capture_output=True, text=True, check=True)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD").stdout.strip()

    def boot(self, *args):
        return subprocess.run(["bash", "crucible/boot.sh", *args], cwd=self.root,
                              env=self.env, capture_output=True, text=True)

    def hide(self, rel):
        """Make git look away from `rel` — the tamper act 1 cannot see."""
        self.git("update-index", "--assume-unchanged", rel)

    # -- the §4 block, read and rewritten the way boot.sh defines it -------
    def block(self):
        lines = self.read(MANIFEST_REL).split("\n")
        start = next(i for i, l in enumerate(lines) if l.startswith("## §4"))
        open_ = next(i for i in range(start, len(lines)) if lines[i].startswith("```"))
        close = next(i for i in range(open_ + 1, len(lines)) if lines[i].startswith("```"))
        return lines, open_, close

    def split(self):
        """The block's lines and the index of its MANIFEST_SHA256 line: the
        header is everything through that line, the table everything after
        — boot.sh's `manifest_rows` draws the same line."""
        lines, o, c = self.block()
        blk = lines[o + 1:c]
        return blk, next(i for i, l in enumerate(blk) if l.startswith("MANIFEST_SHA256"))

    def header(self):
        blk, at = self.split()
        return {l.split()[0]: l.split(None, 1)[1] for l in blk[:at + 1]}

    def rows(self):
        blk, at = self.split()
        return [l.split() for l in blk[at + 1:] if len(l.split()) == 3]

    def rewrite_block(self, edit, restamp=True):
        """Apply `edit` to the block's lines; then (unless told not to)
        re-seat FILE_COUNT and MANIFEST_SHA256 by the manifest's own
        definition — sha256 over every line after the MANIFEST_SHA256 line,
        to the end of the block, each newline-terminated — so the self-check
        PASSES and the later acts are what is being driven."""
        lines, o, c = self.block()
        blk = edit(lines[o + 1:c])
        if restamp:
            at = next(i for i, l in enumerate(blk) if l.startswith("MANIFEST_SHA256"))
            body = "\n".join(blk[at + 1:]) + "\n"
            nrows = sum(1 for l in blk[at + 1:] if len(l.split()) == 3)
            blk = [("FILE_COUNT".ljust(18) + str(nrows)) if l.startswith("FILE_COUNT") else l
                   for l in blk]
            blk[at] = "MANIFEST_SHA256".ljust(18) + hashlib.sha256(body.encode()).hexdigest()
        self.write(MANIFEST_REL, "\n".join(lines[:o + 1] + blk + lines[c:]))


def stamped():
    """A scratch repo frozen at its tip and committed: the stamp commit."""
    s = Scratch()
    r = s.boot("--freeze")
    assert r.returncode == 0, r.stdout + r.stderr
    s.stamp = s.commit("stamp")
    return s


class FreezeCase(unittest.TestCase):
    """--freeze writes what --verify reads, and the founder's commit is the
    only thing between them."""

    def test_verify_PASSES_at_the_stamp_commit_and_the_stamp_is_exact(self):
        s = stamped()
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("VERIFIED", r.stdout)
        self.assertIn("4/4 bound files verified", r.stdout)
        self.assertIn("skipped", r.stdout)
        self.assertIn("crucible/NOT_YET.md", r.stdout)
        # the literal and the header name the TIP, not the stamp commit
        self.assertIn(f'CRUCIBLE_TIP="{s.tip}"', s.read("crucible/boot.sh"))
        h = s.header()
        self.assertEqual(h["CRUCIBLE_TIP"], s.tip)
        self.assertNotEqual(s.tip, s.stamp)
        self.assertEqual(h["FILE_COUNT"], "4")
        self.assertEqual(h["GENERATED_BY"], "crucible/boot.sh --freeze")
        # the table: sorted by path, C collation; sha and bytes re-derived here
        rows = s.rows()
        self.assertEqual([p for _, _, p in rows], BOUND)
        for sha, size, path in rows:
            raw = (s.root / path).read_bytes()
            self.assertEqual(int(size), len(raw), path)
            self.assertEqual(sha, hashlib.sha256(raw).hexdigest(), path)
        # boot.sh's own row is true AFTER its literal was written
        self.assertIn(f'CRUCIBLE_TIP="{s.tip}"', s.read("crucible/boot.sh"))
        # the self-check, re-derived by the manifest's own definition
        blk, at = s.split()
        body = "\n".join(blk[at + 1:]) + "\n"
        self.assertEqual(h["MANIFEST_SHA256"], hashlib.sha256(body.encode()).hexdigest())
        # the stamp commit touched exactly the two stamp files
        touched = s.git("show", "--name-only", "--format=", s.stamp).stdout.split()
        self.assertEqual(sorted(touched), ["crucible/BOOK_0_MANIFEST.md", "crucible/boot.sh"])
        # …and nothing outside §4 in the manifest
        self.assertIn("prose that must survive a freeze untouched", s.read(MANIFEST_REL))

    def test_a_longer_tamper_hidden_from_git_is_SIZE(self):
        s = stamped()
        s.write("covenant.md", "the covenant, amended\n")
        s.hide("covenant.md")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("SIZE     covenant.md", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_a_same_length_tamper_hidden_from_git_is_HASH(self):
        s = stamped()
        s.write("covenant.md", "THE covenant\n")          # 13 bytes, as before
        s.hide("covenant.md")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("HASH     covenant.md", r.stdout)
        self.assertNotIn("SIZE", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_a_tampered_manifest_row_fails_the_SELF_CHECK_before_any_row_is_read(self):
        s = stamped()
        # a committed edit INSIDE the §4 block passes act 1 (that is the stamp
        # commit's own shape) — so the self-check is what must catch it
        s.rewrite_block(lambda blk: [l.replace(l[:1], "f" if l[:1] != "f" else "0", 1)
                                     if len(l.split()) == 3 and l.endswith("docs/a.md") else l
                                     for l in blk], restamp=False)
        s.commit("tamper a row")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("THE MANIFEST DOES NOT VERIFY ITSELF", r.stderr)
        self.assertNotIn("HASH", r.stdout)                 # no row was believed

    def test_a_commit_touching_a_bound_path_after_the_stamp_is_act_1b(self):
        s = stamped()
        s.write("docs/a.md", "a, moved\n")
        s.commit("move a bound path")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("BOUND PATHS MOVED SINCE THE TIP", r.stderr)
        self.assertIn("docs/a.md", r.stderr)

    def test_a_dirty_tree_is_act_1c(self):
        s = stamped()
        s.write("loose.md", "even an unbound edit is a dirty tree\n")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("WORKING TREE NOT CLEAN", r.stderr)

    def test_a_bound_file_missing_hidden_from_git_is_MISSING(self):
        s = stamped()
        s.hide("docs/b.md")
        (s.root / "docs" / "b.md").unlink()
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("MISSING  docs/b.md", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_a_bound_path_with_no_row_is_UNLISTED(self):
        s = stamped()
        s.rewrite_block(lambda blk: [l for l in blk if not l.endswith("  docs/a.md")])
        s.commit("drop a row, re-seat the header")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("UNLISTED docs/a.md", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_a_row_the_bind_list_does_not_bind_is_UNBOUND(self):
        s = stamped()
        raw = (s.root / "loose.md").read_bytes()
        row = f"{hashlib.sha256(raw).hexdigest()}  {len(raw):6d}  loose.md"
        s.rewrite_block(lambda blk: blk + [row])
        s.commit("add a true row for an unbound file")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("UNBOUND  loose.md", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_the_boot_edited_beyond_its_stamp_line_after_the_stamp_refuses(self):
        s = stamped()
        s.write("crucible/boot.sh", s.read("crucible/boot.sh") + "\n# a quiet edit to the verifier\n")
        s.commit("edit the verifier after the freeze")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("MOVED BEYOND ITS STAMP LINE", r.stderr)

    def test_the_bind_list_edited_after_the_stamp_refuses(self):
        s = stamped()
        s.write(MANIFEST_REL, s.read(MANIFEST_REL).replace("| `covenant.md` | the covenant |\n", ""))
        s.commit("unbind the covenant after the freeze")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("MOVED OUTSIDE ITS §4 BLOCK", r.stderr)

    def test_an_unstamped_boot_refuses_NOT_STAMPED(self):
        s = Scratch()                                       # no freeze
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("NOT STAMPED", r.stderr)
        self.assertEqual(s.git("status", "--porcelain").stdout, "")   # wrote nothing

    def test_freeze_refuses_a_bound_path_that_is_absent_and_unmarked(self):
        s = Scratch()
        s.write(MANIFEST_REL, s.read(MANIFEST_REL).replace(
            "| `covenant.md` | the covenant |",
            "| `covenant.md` | the covenant |\n| `GONE.md` | named, unmarked, absent |"))
        s.commit("bind a path that is not there")
        r = s.boot("--freeze")
        self.assertEqual(r.returncode, 1)
        self.assertIn("BOUND PATH ABSENT", r.stderr)
        self.assertIn("GONE.md", r.stderr)
        self.assertEqual(s.git("status", "--porcelain").stdout, "")   # wrote nothing

    def test_freeze_refuses_a_dirty_tree(self):
        s = Scratch()
        s.write("covenant.md", "uncommitted\n")
        r = s.boot("--freeze")
        self.assertEqual(r.returncode, 1)
        self.assertIn("WORKING TREE NOT CLEAN", r.stderr)

    def test_no_argument_may_point_the_boot_at_a_tip(self):
        s = stamped()
        for args in (("--verify", "extra"), ("--tip", s.tip), ("--freeze", s.tip)):
            r = s.boot(*args)
            self.assertEqual(r.returncode, 1, args)
            self.assertIn("The tip is never a parameter", r.stderr, args)
        self.assertEqual(s.git("status", "--porcelain").stdout, "")


if __name__ == "__main__":
    unittest.main()
