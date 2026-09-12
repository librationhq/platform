"""THE FREEZE MUST BE ABLE TO REFUSE.

`crucible/boot.sh --freeze` stamps CRUCIBLE_TIP into itself and the hash
table into BOOK_0_MANIFEST.md §4; `--verify` (acts 1–2) is the only witness
that a tree IS the frozen record. A verifier that cannot go RED is a
formality, so every refusal it can make is DRIVEN here, in a throwaway git
repo built from a COPY of the real `crucible/boot.sh` and a minimal manifest
of the real one's shape — never the real repo, whose stamp is the founder's
act.  The copy's one CRUCIBLE_TIP= line is put back to the placeholder
(`UNSTAMPED` below), so a fixture is a repo BEFORE its freeze whatever the
real file carries: the founder's stamp names a commit of THIS repo, which
no throwaway has, and a fixture copied verbatim from a STAMPED boot would
refuse TIP UNKNOWN where the pre-freeze refusal is NOT STAMPED.

WHY THE ACT-2 WITNESSES CALL ACT 2 BY NAME: act 1 asks git whether anything
moved (ancestry, `diff --quiet`, no index flag, a clean tree), and a plain
edit, a deletion, or an `--assume-unchanged` flag is caught THERE, before a
hash is read. The routes act 1 could not see — git's own content contract,
an `eol=` or `filter=` attribute putting bytes on disk that differ from the
index BY DESIGN, and a `status` silenced by a sleeping `core.fsmonitor` hook
— are now refused at act 1(f), which hashes EVERY tracked file at the tip
from the raw disk (`git hash-object --no-filters`). So act 2's SIZE, HASH
and MISSING are driven with act 1 not run: the boot's dispatch sits behind
a BASH_SOURCE guard, and `Scratch.call` sources the fixture's copy and calls
`act_2_verify_wholeness` (or `act_1f_tracked_disk`) in that shell — act 2
still refuses by its own eyes, and the same fixtures show `--verify`
refusing at (f) first. (`.git/info/attributes` is inside `.git`, so it is
neither tracked nor untracked: status never shows it.)

No DB, no SPINE_TEST_WORKER, no db_util, no psycopg. Needs bash, git and
shasum on PATH — the shard's ubuntu and this machine both carry them — and
FAILS, never skips, when one is missing: a guard that cannot run fails
closed. Nothing here writes outside its own `mkdtemp`, and every `mkdtemp`
is removed at the end of its case.
"""
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
import time
import unittest

REPO = pathlib.Path(__file__).resolve().parents[3]
BOOT = REPO / "crucible" / "boot.sh"
MANIFEST_REL = "crucible/BOOK_0_MANIFEST.md"

for _tool in ("bash", "git", "shasum"):
    if shutil.which(_tool) is None:
        raise RuntimeError(
            f"`{_tool}` is not on PATH — this witness cannot run, so it FAILS "
            "rather than skips (a guard that cannot run fails closed).")

# The COPY every fixture is built from: the real boot.sh with its one
# CRUCIBLE_TIP= line put back to the placeholder.  A fixture is a repo that
# has never been frozen — the state `--freeze` is driven from, and the state
# the NOT STAMPED witness reads — while the real file's literal is written by
# the founder's freeze at the tip of THIS repo, a commit no throwaway has.
# Copied verbatim from a stamped file, that witness would read TIP UNKNOWN
# and every fixture's tip commit would seat a foreign sha.  A lambda
# replacement, so the placeholder's own bytes are never read as escapes; and
# exactly one line, or this witness cannot run — it FAILS, as above.
UNSTAMPED = 'CRUCIBLE_TIP="<40-char sha, written at freeze>"'
BOOT_TEXT, _seen = re.subn(r"(?m)^CRUCIBLE_TIP=.*$", lambda _m: UNSTAMPED,
                           BOOT.read_text(encoding="utf-8"))
if _seen != 1:
    raise RuntimeError(
        f"{BOOT} carries {_seen} `CRUCIBLE_TIP=` lines, not 1 — the boot itself "
        "refuses that shape, and this witness cannot build a fixture from it.")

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

    def __init__(self, prefix="libration-freeze-"):
        self.root = pathlib.Path(tempfile.mkdtemp(prefix=prefix))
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
        self.write("crucible/boot.sh", BOOT_TEXT)
        self.git("-c", "init.defaultBranch=main", "init", "-q")
        self.tip = self.commit("the tip")

    def write(self, rel, text):
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text)

    def read(self, rel):
        return (self.root / rel).read_text()

    def git(self, *args, **env):
        return subprocess.run(["git", "-C", str(self.root), *args], env=dict(self.env, **env),
                              capture_output=True, text=True, check=True)

    def commit(self, msg):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD").stdout.strip()

    def boot(self, *args, **env):
        return subprocess.run(["bash", "crucible/boot.sh", *args], cwd=self.root,
                              env=dict(self.env, **env), capture_output=True, text=True)

    def call(self, shell):
        """One act by name, the others not run: `source` this fixture's boot
        — its dispatch is behind a BASH_SOURCE guard, so a source defines
        and runs nothing, and ROOT resolves from BASH_SOURCE to this
        fixture — then run `shell` in that shell (`act_2_verify_wholeness`;
        `CRUCIBLE_TIP=<sha>; act_1f_tracked_disk` for an unstamped tree)."""
        return subprocess.run(["bash", "-c", "source crucible/boot.sh; " + shell], cwd=self.root,
                              env=self.env, capture_output=True, text=True)

    def asleep(self):
        """A sleeping `core.fsmonitor` hook — a token and NO changed paths,
        trusted after two priming runs: status then says clean whatever the
        disk holds (an edit of any size, a deletion, a retargeted link)."""
        hook = self.root / ".git" / "fsmonitor-asleep"
        hook.write_text("#!/bin/sh\nprintf 'asleep\\0'\n")
        hook.chmod(0o755)
        # quoted: git runs the hook through a shell, and a root with spaces
        # (the (vi) fixture) would split the bare path and never be silenced
        self.git("config", "core.fsmonitor", f"'{hook}'")
        self.git("update-index", "--fsmonitor")
        self.git("status"); self.git("status")                  # prime — now trusted

    def pin(self):
        """`* filter=pin` with `filter.pin.clean = git show HEAD:%f`: git gets
        the committed bytes whenever it re-hashes a file, so a SAME-SIZE
        edit matches the index and status says clean (size is checked
        before any filter runs, so a longer edit is caught at (d))."""
        self.git("config", "filter.pin.clean", "git show HEAD:%f")
        self.attributes("* filter=pin")

    def attributes(self, line):
        """`.git/info/attributes` — read by git, never shown by status."""
        self.write(".git/info/attributes", line + "\n")

    def recheckout(self, rel):
        """Write `rel` afresh from the index, through whatever attributes
        now apply. A plain `checkout -- rel` is a no-op while the stat cache
        says the file is unchanged, so the file is removed first."""
        (self.root / rel).unlink()
        self.git("checkout", "--", rel)

    def rerow(self, rel):
        """Re-seat `rel`'s §4 row to the bytes now on disk, and the header
        after it — the tamperer's half of every act-1 bypass: the block may
        change after the tip, so a tampered file gets a true row."""
        raw = (self.root / rel).read_bytes()
        row = f"{hashlib.sha256(raw).hexdigest()}  {len(raw):6d}  {rel}"
        self.rewrite_block(lambda blk: [row if l.endswith("  " + rel) else l for l in blk])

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


class FreezeCase(unittest.TestCase):
    """--freeze writes what --verify reads, and the founder's commit is the
    only thing between them."""

    def scratch(self, **kw):
        s = Scratch(**kw)
        self.addCleanup(shutil.rmtree, s.root, ignore_errors=True)
        return s

    def stamped(self, s=None):
        """A scratch repo frozen at its tip and committed: the stamp commit.
        `s`: a scratch with more committed at its tip (its `tip` re-set)."""
        s = s or self.scratch()
        r = s.boot("--freeze")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        s.stamp = s.commit("stamp")
        return s

    def sibling(self, s, suffix):
        """An empty directory beside `s.root`, removed with it."""
        p = pathlib.Path(tempfile.mkdtemp(prefix=f"libration-freeze-{suffix}-"))
        self.addCleanup(shutil.rmtree, p, ignore_errors=True)
        return p

    def test_verify_PASSES_at_the_stamp_commit_and_the_stamp_is_exact(self):
        s = self.stamped()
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

    # -- act 2's own teeth, called by name ------------------------------------
    #    Each route here was one act 1 could not see; act 1(f) now refuses
    #    all three first, so each case asserts git's verdict (clean), then
    #    `--verify`'s refusal at (f), then calls act 2 DIRECT with act 1 not
    #    run — proving SIZE, HASH and MISSING still refuse by act 2's own eyes.

    def test_act_2_and_act_1f_called_by_name_pass_at_the_stamp(self):
        """The direct route can go green, so its refusals below mean what
        they say: at the stamp, act 2 alone verifies 4/4, and (f) alone
        finds the fixture's four non-stamp files on disk (covenant.md,
        docs/a.md, docs/b.md, loose.md — the two stamp files aside)."""
        s = self.stamped()
        r = s.call("act_2_verify_wholeness")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("4/4 bound files verified", r.stdout)
        self.assertNotIn("[1/5]", r.stdout)                      # act 1 not run
        r = s.call("act_1f_tracked_disk")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("4 tracked files at the tip are on disk", r.stdout)

    def test_a_line_ending_rewrite_git_calls_clean_is_SIZE(self):
        """`text eol=crlf` in .git/info/attributes and a fresh checkout: git
        writes CRLF to disk and, reading it back through the same attribute,
        sees LF — clean, no flag, no diff. 14 bytes against a row that says
        13. Re-shaped: `--verify` now refuses this at act 1(f) — `--no-filters`
        hashes the 14 raw bytes — so act 2 is called by name."""
        s = self.stamped()
        s.attributes("covenant.md text eol=crlf")
        s.recheckout("covenant.md")
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        self.assertEqual(len((s.root / "covenant.md").read_bytes()), 14)
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
        self.assertIn("EDITED   covenant.md", r.stderr)
        r = s.call("act_2_verify_wholeness")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("SIZE     covenant.md", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_a_same_length_rewrite_through_a_filter_git_calls_clean_is_HASH(self):
        """A `filter=` pair in .git/config: smudge upper-cases, clean
        lower-cases, the round trip is exact — git sees the index bytes,
        the disk holds 13 other ones. Re-shaped as SIZE's is: (f) refuses
        first, act 2 is called by name."""
        s = self.stamped()
        s.git("config", "filter.shout.smudge", "tr a-z A-Z")
        s.git("config", "filter.shout.clean", "tr A-Z a-z")
        s.attributes("covenant.md filter=shout")
        s.recheckout("covenant.md")
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        self.assertEqual(s.read("covenant.md"), "THE COVENANT\n")   # 13 bytes, as before
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
        self.assertIn("EDITED   covenant.md", r.stderr)
        r = s.call("act_2_verify_wholeness")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("HASH     covenant.md", r.stdout)
        self.assertNotIn("SIZE", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_a_tampered_manifest_row_fails_the_SELF_CHECK_before_any_row_is_read(self):
        s = self.stamped()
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
        s = self.stamped()
        s.write("docs/a.md", "a, moved\n")
        s.commit("move a bound path")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("BOUND PATHS MOVED SINCE THE TIP", r.stderr)
        self.assertIn("docs/a.md", r.stderr)

    def test_a_dirty_tree_is_act_1c(self):
        s = self.stamped()
        s.write("loose.md", "even an unbound edit is a dirty tree\n")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("WORKING TREE NOT CLEAN", r.stderr)

    def test_a_deletion_under_a_sleeping_fsmonitor_is_MISSING(self):
        """act 2's MISSING branch, driven through core.fsmonitor: a
        query-fsmonitor hook that answers with a token and NO changed paths
        tells git nothing moved; after two priming runs git trusts it, and
        `rm docs/b.md` then leaves status clean and `ls-files -v` unflagged.
        Re-shaped: act 1(f) now finds the file MISSING on disk first — the
        deletion the hook hid is caught at act 1 — so act 2 is called by
        name, and reads the disk and finds the bound file gone.
        THE REMAINDER this docstring used to docket — an edit of an UNBOUND
        tracked file (`loose.md`) verifying behind this same hook or the pin
        filter, because act 1's only witness to it was `status` — is CLOSED
        by (f), the founder's ruling of the four closures the door tabled:
        every tracked file at the tip, hashed from the raw disk. Its
        witnesses are the `_at_1f` cases below."""
        s = self.stamped()
        s.asleep()
        (s.root / "docs" / "b.md").unlink()
        self.assertEqual(s.git("status", "--porcelain").stdout, "")   # hook hides it
        self.assertEqual(s.git("ls-files", "-v").stdout.count("\nS"), 0)
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
        self.assertIn("MISSING  docs/b.md", r.stderr)
        r = s.call("act_2_verify_wholeness")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("MISSING  docs/b.md", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_a_bound_path_with_no_row_is_UNLISTED(self):
        s = self.stamped()
        s.rewrite_block(lambda blk: [l for l in blk if not l.endswith("  docs/a.md")])
        s.commit("drop a row, re-seat the header")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("UNLISTED docs/a.md", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_a_row_the_bind_list_does_not_bind_is_UNBOUND(self):
        s = self.stamped()
        raw = (s.root / "loose.md").read_bytes()
        row = f"{hashlib.sha256(raw).hexdigest()}  {len(raw):6d}  loose.md"
        s.rewrite_block(lambda blk: blk + [row])
        s.commit("add a true row for an unbound file")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("UNBOUND  loose.md", r.stdout)
        self.assertIn("MANIFEST DRIFT", r.stderr)

    def test_the_boot_edited_beyond_its_stamp_line_after_the_stamp_refuses(self):
        s = self.stamped()
        s.write("crucible/boot.sh", s.read("crucible/boot.sh") + "\n# a quiet edit to the verifier\n")
        s.commit("edit the verifier after the freeze")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("MOVED BEYOND ITS STAMP LINE", r.stderr)

    def test_the_bind_list_edited_after_the_stamp_refuses(self):
        s = self.stamped()
        s.write(MANIFEST_REL, s.read(MANIFEST_REL).replace("| `covenant.md` | the covenant |\n", ""))
        s.commit("unbind the covenant after the freeze")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("MOVED OUTSIDE ITS §4 BLOCK", r.stderr)

    def test_an_unstamped_boot_refuses_NOT_STAMPED(self):
        """The FIXTURE's copy is unstamped — never a claim about the real
        file, whose stamp is the founder's act.  `Scratch` puts the copy's
        CRUCIBLE_TIP= line back to the placeholder, so this refusal is the
        same on a stamped real tree as on an unstamped one."""
        s = self.scratch()                                     # no freeze
        self.assertIn(UNSTAMPED, s.read("crucible/boot.sh"))   # the copy, pre-freeze
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1)
        self.assertIn("NOT STAMPED", r.stderr)
        self.assertEqual(s.git("status", "--porcelain").stdout, "")   # wrote nothing

    def test_freeze_refuses_a_bound_path_that_is_absent_and_unmarked(self):
        s = self.scratch()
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
        s = self.scratch()
        s.write("covenant.md", "uncommitted\n")
        r = s.boot("--freeze")
        self.assertEqual(r.returncode, 1)
        self.assertIn("WORKING TREE NOT CLEAN", r.stderr)

    def test_no_argument_may_point_the_boot_at_a_tip(self):
        s = self.stamped()
        for args in (("--verify", "extra"), ("--tip", s.tip), ("--freeze", s.tip)):
            r = s.boot(*args)
            self.assertEqual(r.returncode, 1, args)
            self.assertIn("The tip is never a parameter", r.stderr, args)
        self.assertEqual(s.git("status", "--porcelain").stdout, "")

    # -- routes act 1 was blind to, and now refuses ------------------------
    #    Each of these said VERIFIED against the pre-cure boot.sh with the
    #    founder's CRUCIBLE_TIP line untouched; the refusal is the cure.

    def test_a_replaced_tip_is_refused_BOUND_PATHS_MOVED(self):
        """`git replace` hangs another commit's content on the tip's sha:
        every act-1 question about the tip is answered by the replacement,
        and with the tampered file re-rowed into §4 (the block may change
        after the tip) act 2 agrees. GIT_NO_REPLACE_OBJECTS=1 reads the tip
        itself."""
        s = self.stamped()
        s.write("docs/a.md", "a, replaced\n")
        s.rerow("docs/a.md")
        s.commit("tamper a bound path and re-row it")
        stand_in = s.git("commit-tree", "-m", "the tip, replaced", "HEAD^{tree}").stdout.strip()
        s.git("replace", s.tip, stand_in)
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        self.assertIn(f'CRUCIBLE_TIP="{s.tip}"', s.read("crucible/boot.sh"))
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("BOUND PATHS MOVED SINCE THE TIP", r.stderr)
        self.assertIn("docs/a.md", r.stderr)

    def test_GIT_DIR_aimed_at_a_clean_clone_is_refused_WORKING_TREE_NOT_CLEAN(self):
        """GIT_DIR and GIT_WORK_TREE in the environment make every
        `git -C $ROOT` answer for a clean clone while $ROOT on disk is
        tampered and re-rowed. The cure unsets the six routing variables
        before the first git call, so git looks at $ROOT and sees the
        dirt."""
        s = self.stamped()
        clean = self.sibling(s, "clean")
        s.git("clone", "-q", str(s.root), str(clean))
        s.write("docs/a.md", "a, tampered on disk\n")
        s.rerow("docs/a.md")
        r = s.boot("--verify", GIT_DIR=str(clean / ".git"), GIT_WORK_TREE=str(clean))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("WORKING TREE NOT CLEAN", r.stderr)
        self.assertIn("docs/a.md", r.stderr)

    def test_an_index_flag_on_a_tracked_unbound_file_is_refused_INDEX_FLAGS(self):
        """`loose.md` is tracked and bound by the tip sha alone — no §4 row
        enumerates it. Flag it and edit it: status is clean, no row
        disagrees, and the tree the books describe is not the one on disk.
        Act 1 now reads `ls-files -v` and refuses any flagged entry."""
        for flag, mark in (("--assume-unchanged", "h loose.md"), ("--skip-worktree", "S loose.md")):
            with self.subTest(flag=flag):
                s = self.stamped()
                s.git("update-index", flag, "loose.md")
                s.write("loose.md", "edited behind the flag\n")
                self.assertEqual(s.git("status", "--porcelain").stdout, "")
                r = s.boot("--verify")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("INDEX FLAGS SET", r.stderr)
                self.assertIn(mark, r.stderr)

    def test_a_second_CRUCIBLE_TIP_line_is_refused_by_verify_too(self):
        """bash keeps the last assignment and act 1(b′) strips every
        `CRUCIBLE_TIP=` line before comparing, so a SECOND line under the
        founder's could aim the verifier at a tampered commit — with §4's
        header re-seated to agree and boot.sh's own row re-seated to its new
        bytes, every other check held. `--freeze` already refused two lines;
        `--verify` now does, before anything else."""
        s = self.stamped()
        s.write("docs/a.md", "a, re-tipped\n")
        s.rerow("docs/a.md")
        tamper = s.commit("tamper a bound path and re-row it")
        s.write("crucible/boot.sh", s.read("crucible/boot.sh").replace(
            f'CRUCIBLE_TIP="{s.tip}"\n', f'CRUCIBLE_TIP="{s.tip}"\nCRUCIBLE_TIP="{tamper}"\n'))
        s.rerow("crucible/boot.sh")
        s.rewrite_block(lambda blk: [("CRUCIBLE_TIP".ljust(18) + tamper) if l.startswith("CRUCIBLE_TIP") else l
                                     for l in blk])
        s.commit("a second stamp line, and a §4 header that agrees with it")
        self.assertIn(f'CRUCIBLE_TIP="{s.tip}"', s.read("crucible/boot.sh"))   # the founder's line, untouched
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("exactly one CRUCIBLE_TIP= line", r.stderr)

    # -- routes the round-1 script drove to VERIFIED; each cure closes one --
    #    Every one of these said VERIFIED against boot.post.sh with the
    #    founder's literal untouched; the refusal is the cure.

    def test_git_aimed_at_another_tree_is_refused_GIT_IS_NOT_LOOKING(self):
        """`core.worktree` (a pristine copy) and `core.bare=true` both make
        git answer act 1 for a tree other than the one act 2 reads from
        $ROOT. Cure 1 refuses when `rev-parse --show-toplevel` is not $ROOT
        (bare has none). git honours core.worktree from the REPOSITORY config
        only — GIT_CONFIG_PARAMETERS/COUNT/GLOBAL/SYSTEM cannot inject it, so
        no witness is owed them."""
        with self.subTest(route="core.worktree + edited unbound file"):
            s = self.stamped()
            pristine = self.sibling(s, "pristine")
            shutil.copytree(s.root, pristine, ignore=shutil.ignore_patterns(".git"),
                            dirs_exist_ok=True)
            s.git("config", "core.worktree", str(pristine))
            s.write("loose.md", "edited where git is not looking\n")
            self.assertEqual(s.git("status", "--porcelain").stdout, "")   # reads pristine
            r = s.boot("--verify")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("GIT IS NOT LOOKING AT $ROOT", r.stderr)
        with self.subTest(route="core.bare=true"):
            s = self.stamped()
            s.git("config", "core.bare", "true")            # no work tree at all
            r = s.boot("--verify")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("GIT IS NOT LOOKING AT $ROOT", r.stderr)

    def test_an_external_diff_helper_trusted_for_the_bound_diff_is_refused(self):
        """A committed bound-path tamper, re-rowed so act 2 agrees, VERIFIES
        because act 1(b)'s `git diff --quiet` trusts an external diff helper's
        exit 0 — both the env form (GIT_EXTERNAL_DIFF + …_TRUST_EXIT_CODE) and
        the .git/config form (diff.external + diff.trustExitCode). `--no-ext-diff`
        on that one diff reads the change itself. The helper is a repo-local
        `exit 0` script, so the route is portable."""
        helper = None
        def tampered():
            s = self.stamped()
            s.write("docs/a.md", "a, unseen by a trusted helper\n")
            s.rerow("docs/a.md")
            s.commit("tamper a bound path and re-row it")
            h = s.root / ".git" / "always-clean.sh"
            h.write_text("#!/bin/sh\nexit 0\n"); h.chmod(0o755)
            return s, str(h)
        with self.subTest(form="GIT_EXTERNAL_DIFF env"):
            s, h = tampered()
            r = s.boot("--verify", GIT_EXTERNAL_DIFF=h, GIT_EXTERNAL_DIFF_TRUST_EXIT_CODE="true")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("BOUND PATHS MOVED SINCE THE TIP", r.stderr)
            self.assertIn("docs/a.md", r.stderr)
        with self.subTest(form="diff.external config"):
            s, h = tampered()
            s.git("config", "diff.external", h)
            s.git("config", "diff.trustExitCode", "true")
            r = s.boot("--verify")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("BOUND PATHS MOVED SINCE THE TIP", r.stderr)
            self.assertIn("docs/a.md", r.stderr)

    def test_a_ctime_blind_same_size_edit_is_refused_WORKING_TREE_NOT_CLEAN(self):
        """`core.trustctime=false` + a same-length in-place rewrite of the
        unbound `loose.md`, its mtime put back to a fixed past: size and mtime
        match the stat cache, ctime is ignored, `status` says nothing, and no
        §4 row covers loose.md — so only the dirty-tree check could catch it,
        and blind to ctime it does not. Act 1(d) forces `-c core.trustctime=
        true -c core.checkStat=default`, and the ctime the rewrite bumped gives
        it away.

        Two knobs here are load-bearing, not slop — they are what the physical
        clock forces, and a same-second recipe silently proves nothing:
          · mtime is aged to 2020 so the file is out of git's racy-clean
            window; a same-second mtime would make git re-hash and catch the
            edit regardless of ctime, so trustctime=false would not be blind.
          · the 1.3s pause puts the rewrite's ctime in a LATER second than the
            `update-index --refresh` that seeded the stat cache; git compares
            ctime at second granularity on this filesystem, so without the gap
            trustctime=true sees no difference either."""
        s = self.stamped()
        s.git("config", "core.trustctime", "false")
        p = s.root / "loose.md"
        before = p.read_bytes()
        after = before.upper()                              # same length, new bytes
        self.assertEqual(len(after), len(before))
        self.assertNotEqual(after, before)
        past = 1_577_836_800_000_000_000                    # 2020-01-01, out of the racy window
        os.utime(p, ns=(past, past))
        s.git("update-index", "--refresh")                  # stat cache: mtime=past, ctime=now
        time.sleep(1.3)                                     # rewrite's ctime → a later second
        p.write_bytes(after)
        os.utime(p, ns=(past, past))                        # mtime back to past; ctime bumped
        self.assertEqual(s.git("status", "--porcelain").stdout, "")   # git-as-configured is blind
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("WORKING TREE NOT CLEAN", r.stderr)
        self.assertIn("loose.md", r.stderr)

    def test_a_failed_git_query_is_not_a_clean_answer(self):
        """A git query that FAILS returns empty stdout; act 1 used to read
        that as `no flags` / `clean`. A corrupt `.git/index` makes `ls-files`
        and `status` exit non-zero while `rev-parse --show-toplevel` still
        succeeds — so it slips past cure 1's toplevel check and lands on the
        failed-query guard, where an edit to the unbound loose.md is hidden
        behind the broken index. (core.bare also fails these two, but cure 1
        refuses it at the toplevel check first — this is the route that
        reaches THIS guard.) `ls-files` is act 1's first such call, so its
        sentence is the one that fires."""
        s = self.stamped()
        s.write("loose.md", "edited behind a corrupt index\n")
        (s.root / ".git" / "index").write_bytes(b"garbage")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("git could not answer", r.stderr)

    # -- round 3: a silenced `status` and an UNCOMMITTED re-seat of §4 -------
    #    Both routes said VERIFIED against the round-2 boot.sh with the
    #    founder's literal untouched; act 1(e) is the cure.

    def test_a_bound_file_edited_and_rerowed_uncommitted_behind_a_silenced_status_refuses(self):
        """Act 2 trusts the §4 block ON DISK — it may change after the tip by
        design — so the only guard on an UNCOMMITTED re-seat of a row was act
        1(d)'s `status`, and two silencers make status say clean while the
        disk lies. Each drove an edit of the BOUND `docs/a.md`, re-rowed and
        never committed, to VERIFIED against the round-2 boot:
          · a sleeping `core.fsmonitor` hook (a token, no paths; trusted after
            two primings) hides an edit of any size — the MISSING witness's
            hook, with a re-seat in place of its `rm`;
          · `* filter=pin` with `filter.pin.clean = git show HEAD:%f` hands
            git the committed bytes whenever it re-hashes a file, so a
            SAME-SIZE edit (`a`→`A`) and a same-size re-seat (a 64-hex sha and
            a %6s count never change width) match the index. Size is checked
            before any filter runs, so a longer edit is caught at (d) anyway.
        The cure, act 1(e): `cmp` each stamp file on disk against its blob at
        HEAD — `git show` reads the object store, where no hook, filter or
        stat cache stands — so the manifest act 2 reads IS the committed one.
        Each subTest asserts git's verdict (clean) before the boot's."""
        sentence = "crucible/BOOK_0_MANIFEST.md ON DISK IS NOT THE ONE COMMITTED AT HEAD"
        with self.subTest(silencer="sleeping core.fsmonitor, any-size edit"):
            s = self.stamped()
            s.asleep()
            s.write("docs/a.md", "a, edited while the hook sleeps\n")
            s.rerow("docs/a.md")                                # uncommitted, on purpose
            self.assertEqual(s.git("status", "--porcelain").stdout, "")
            r = s.boot("--verify")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn(sentence, r.stderr)
        with self.subTest(silencer="filter=pin clean=git show HEAD:%f, same-size edit"):
            s = self.stamped()
            s.pin()
            width = len(s.read(MANIFEST_REL).encode())
            s.write("docs/a.md", "A\n")                          # 2 bytes, as "a\n" was
            s.rerow("docs/a.md")                                # uncommitted, same width
            self.assertEqual(len(s.read(MANIFEST_REL).encode()), width)
            self.assertEqual(s.git("status", "--porcelain").stdout, "")
            r = s.boot("--verify")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn(sentence, r.stderr)

    # -- round 4: a COMMITTED re-seat of §4 behind a silenced status ---------
    #    Both routes said VERIFIED against the round-3 boot.sh (and, the door
    #    reports, round 2's) with the founder's literal untouched; act 2(a′)
    #    is the cure.

    def test_a_bound_file_edited_and_rerowed_COMMITTED_behind_a_silenced_status_refuses(self):
        """Act 1(e) pins the manifest ON DISK to its blob at HEAD — and no
        further: it does not pin HEAD's §4 rows to the TIP. A re-seat that
        reaches a COMMIT passes (e) by construction, the disk being the
        commit, while the bound file's disk tamper rides behind the same
        silencers act 1(d)'s `status` cannot see. Porcelain will not commit
        it (the sleeping hook makes `git add` skip the manifest; the pin
        filter cleans it back to HEAD's bytes), but plumbing does. Each
        drove an edit of the BOUND `docs/a.md`, re-rowed AND committed, to
        VERIFIED against the round-3 boot:
          · the sleeping `core.fsmonitor` hook, any-size edit: `hash-object
            -w` the re-seated manifest, a temp index via `read-tree` +
            `update-index --cacheinfo`, `write-tree`, `commit-tree`,
            `update-ref HEAD`, then `--cacheinfo` on the main index so it
            agrees — two commits after the tip, disk manifest == HEAD;
          · `* filter=pin` with `filter.pin.clean = git show HEAD:%f`,
            same-size edit (`a`→`A`) and same-size re-seat, staged past the
            filter with `git -c filter.pin.clean=cat add`, then committed.
        The cure, act 2(a′): every row but boot.sh's is read back against
        `git show $CRUCIBLE_TIP:$path` — the object store at the TIP, where
        no hook, filter, index or stat cache stands. Each subTest asserts
        git's verdict (clean) before the boot's. Re-shaped: `--verify` now
        refuses both routes at act 1(f) — docs/a.md on disk is not the
        tip's blob — so (a′) is driven by calling act 2 by name."""
        sentence = "A §4 ROW DOES NOT DESCRIBE THE TIP"
        with self.subTest(route="sleeping core.fsmonitor, any-size edit, committed by plumbing"):
            s = self.stamped()
            s.asleep()
            s.write("docs/a.md", "a, edited while the hook sleeps\n")
            s.rerow("docs/a.md")
            blob = s.git("hash-object", "-w", MANIFEST_REL).stdout.strip()
            tmp = dict(GIT_INDEX_FILE=str(s.root / ".git" / "index.plumbing"))
            s.git("read-tree", "HEAD", **tmp)
            s.git("update-index", "--cacheinfo", f"100644,{blob},{MANIFEST_REL}", **tmp)
            tree = s.git("write-tree", **tmp).stdout.strip()
            commit = s.git("commit-tree", "-p", "HEAD", "-m", "re-seat, committed by plumbing", tree).stdout.strip()
            s.git("update-ref", "HEAD", commit)
            s.git("update-index", "--cacheinfo", f"100644,{blob},{MANIFEST_REL}")   # the main index agrees
            self.assertEqual(s.git("status", "--porcelain").stdout, "")
            self.assertIn(f'CRUCIBLE_TIP="{s.tip}"', s.read("crucible/boot.sh"))
            self.assertEqual(s.git("rev-parse", f"HEAD:{MANIFEST_REL}").stdout.strip(), blob)   # disk == HEAD
            self.assertEqual(s.git("rev-list", "--count", f"{s.tip}..HEAD").stdout.strip(), "2")
            r = s.boot("--verify")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
            self.assertIn("EDITED   docs/a.md", r.stderr)
            r = s.call("act_2_verify_wholeness")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn(sentence, r.stderr)
            self.assertIn("docs/a.md's row was re-seated after the freeze", r.stderr)
        with self.subTest(route="filter=pin clean=git show HEAD:%f, same-size edit, staged with clean=cat"):
            s = self.stamped()
            s.pin()
            width = len(s.read(MANIFEST_REL).encode())
            s.write("docs/a.md", "A\n")                          # 2 bytes, as "a\n" was
            s.rerow("docs/a.md")                                # same width
            self.assertEqual(len(s.read(MANIFEST_REL).encode()), width)
            s.git("-c", "filter.pin.clean=cat", "add", MANIFEST_REL)
            s.git("commit", "-q", "-m", "re-seat, committed past the pin")
            self.assertEqual(s.git("status", "--porcelain").stdout, "")
            self.assertIn(f'CRUCIBLE_TIP="{s.tip}"', s.read("crucible/boot.sh"))
            self.assertEqual(s.git("rev-list", "--count", f"{s.tip}..HEAD").stdout.strip(), "2")
            r = s.boot("--verify")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
            self.assertIn("EDITED   docs/a.md", r.stderr)
            r = s.call("act_2_verify_wholeness")
            self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
            self.assertIn(sentence, r.stderr)
            self.assertIn("docs/a.md's row was re-seated after the freeze", r.stderr)

    # -- round 5: an EMPTY plant at an OPTIONAL path absent at the tip --------
    #    Both hidings said VERIFIED against the round-4 boot.sh (the door
    #    drove three plant variants; all three); a `cat-file -e` ahead of act
    #    2(a′)'s `git show` is the cure.

    def test_an_empty_plant_at_an_optional_path_absent_at_the_tip_refuses(self):
        """§2 marks `crucible/NOT_YET.md` not yet written, so the tip has no
        blob at that path — and act 2(a′) read each row against `git show
        $CRUCIBLE_TIP:$path`, whose FAILURE (exit 128, empty stdout) hashes to
        the empty-input sha e3b0c442…, which is also the sha of a zero-byte
        file. A NON-empty plant there was already caught by (a′)'s sha; the
        hole is exactly that one value. So: plant an EMPTY file at the
        optional path, give it a row (`e3b0c442…  0  crucible/NOT_YET.md`),
        re-seat FILE_COUNT and MANIFEST_SHA256, commit the manifest normally
        (never the plant), and hide the plant with act 1(d)'s stated ceiling
        — `.git/info/exclude`, or `status.showUntrackedFiles=no`. The plant
        makes the optional path present, so `bound_paths` expects its row and
        act 2(c) finds it; (b) finds zero bytes on disk, as the row says:
        VERIFIED against the round-4 boot. The cure: `git cat-file -e
        $CRUCIBLE_TIP:$path` before the `git show` — a row for a path the tip
        does not have is refused outright, by name. Each subTest asserts
        git's verdict (clean) before the boot's."""
        plant = "crucible/NOT_YET.md"
        empty = hashlib.sha256(b"").hexdigest()
        sentence = "A §4 ROW NAMES A PATH THE TIP DOES NOT HAVE"
        def exclude(s): s.write(".git/info/exclude", plant + "\n")
        def config(s): s.git("config", "status.showUntrackedFiles", "no")
        for hiding, hide in (("`.git/info/exclude`", exclude), ("`status.showUntrackedFiles=no`", config)):
            with self.subTest(hidden_by=hiding):
                s = self.stamped()
                s.write(plant, "")                                  # zero bytes: what a failed show hashes to
                s.rewrite_block(lambda blk: blk + [f"{empty}  {0:6d}  {plant}"])
                s.git("add", MANIFEST_REL)                          # the manifest alone, never the plant
                s.git("commit", "-q", "-m", "a row for a plant")
                hide(s)
                self.assertEqual(s.git("status", "--porcelain").stdout, "")
                self.assertIn(f'CRUCIBLE_TIP="{s.tip}"', s.read("crucible/boot.sh"))
                self.assertEqual(s.git("rev-list", "--count", f"{s.tip}..HEAD").stdout.strip(), "2")
                r = s.boot("--verify")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(sentence, r.stderr)
                self.assertIn(f"{plant} has a row and no blob at {s.tip}", r.stderr)

    # -- the remainder, closed: an UNBOUND tracked file behind a silenced status
    #    (i)–(iii) each said VERIFIED against the round-5 boot.sh with the
    #    founder's literal untouched — act 1's only witness to an unbound
    #    edit was `status`, and no §4 row and no (e) `cmp` covers the file;
    #    (iv) was refused there at act 2, not act 1; (v) and (vi) verified
    #    their tampers. Act 1(f) is the cure: every tracked file at the tip,
    #    hashed from the raw disk against the tip's blob.

    def test_an_unbound_file_edited_larger_under_a_sleeping_fsmonitor_is_refused_at_1f(self):
        """(i) `loose.md` is tracked and bound by the tip sha alone. The
        sleeping hook hides an edit of any size from (d)."""
        s = self.stamped()
        s.asleep()
        s.write("loose.md", "tracked but not bound — and edited, longer, while the hook sleeps\n")
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
        self.assertIn("EDITED   loose.md", r.stderr)

    def test_an_unbound_file_edited_same_size_under_a_pinning_filter_is_refused_at_1f(self):
        """(ii) same size behind the pin filter: the size matches the index
        and the clean side hands git HEAD's bytes, so (d) is silent;
        `hash-object --no-filters` reads the disk's own bytes."""
        s = self.stamped()
        s.pin()
        before = s.read("loose.md")
        s.write("loose.md", before.upper())
        self.assertEqual(len(s.read("loose.md")), len(before))
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
        self.assertIn("EDITED   loose.md", r.stderr)

    def test_an_unbound_file_deleted_under_a_sleeping_fsmonitor_is_refused_at_1f(self):
        """(iii) the deletion the hook hides, on the UNBOUND file no §4 row
        reads back — MISSING, at act 1."""
        s = self.stamped()
        s.asleep()
        (s.root / "loose.md").unlink()
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
        self.assertIn("MISSING  loose.md", r.stderr)

    def test_a_bound_file_edited_under_a_silenced_status_is_now_refused_at_ACT_1(self):
        """(iv) the same two silencers on the BOUND `docs/a.md`, no re-seat:
        the round-5 boot refused these at act 2 (SIZE / HASH under MANIFEST
        DRIFT); act 1(f) now refuses them first, by its own sentence, and
        act 2 is never reached."""
        for silencer, silence, text in (("sleeping core.fsmonitor, any size", Scratch.asleep,
                                         "a, edited while the hook sleeps\n"),
                                        ("filter=pin, same size", Scratch.pin, "A\n")):
            with self.subTest(silencer=silencer):
                s = self.stamped()
                silence(s)
                s.write("docs/a.md", text)
                self.assertEqual(s.git("status", "--porcelain").stdout, "")
                r = s.boot("--verify")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
                self.assertIn("EDITED   docs/a.md", r.stderr)
                self.assertNotIn("MANIFEST DRIFT", r.stderr)
                self.assertNotIn("[2/5]", r.stdout)                 # act 2 never ran

    def test_a_symlink_at_the_tip_intact_passes_and_retargeted_refuses(self):
        """(v) mode 120000: git's blob for a symlink is its target, byte for
        byte, and `hash-object --stdin-paths` would FOLLOW the link and hash
        the target's content — so (f) hashes `readlink -n`'s answer. A link
        to `covenant.md` committed at the tip: the stamp and `--verify` pass,
        the link counted; retargeted to `docs/a.md` behind the sleeping hook
        it is EDITED, by name; retargeted to `covenant.md<LF>` likewise (the
        door's F3, a false green of the round-1 boot)."""
        s = self.scratch()
        os.symlink("covenant.md", s.root / "link.md")
        s.tip = s.commit("a symlink at the tip")
        self.assertEqual(s.git("ls-files", "-s", "link.md").stdout.split()[0], "120000")
        s = self.stamped(s)
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("5 tracked files at the tip are on disk", r.stdout)
        s.asleep()
        (s.root / "link.md").unlink()
        os.symlink("docs/a.md", s.root / "link.md")
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("TRACKED FILES DRIFTED FROM THE TIP ON DISK", r.stderr)
        self.assertIn("EDITED   link.md  (a symlink, retargeted)", r.stderr)
        # the door's F3: retargeted to `covenant.md<LF>` — dangling, and a
        # `$(readlink …)` strips the newline back to the tip's target, so the
        # round-1 boot VERIFIED; `readlink -n` reads the target byte for byte
        (s.root / "link.md").unlink()
        os.symlink("covenant.md\n", s.root / "link.md")
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("EDITED   link.md  (a symlink, retargeted)", r.stderr)

    def test_a_root_and_a_path_with_spaces_pass_1f_and_are_read_not_skipped(self):
        """(vi) a fixture root with spaces and a tracked `docs/with space.md`:
        `--verify` passes with the file counted — and, so a pass is not a
        skip, the same file edited behind the sleeping hook is EDITED by its
        spaced name."""
        s = self.scratch(prefix="libration freeze ")
        self.assertIn(" ", str(s.root))
        s.write("docs/with space.md", "spaced\n")
        s.tip = s.commit("a path with spaces at the tip")
        s = self.stamped(s)
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("5 tracked files at the tip are on disk", r.stdout)
        s.asleep()
        s.write("docs/with space.md", "spaced, edited\n")
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("EDITED   docs/with space.md", r.stderr)

    def test_a_tracked_path_git_must_quote_is_refused_not_guessed(self):
        """Renamed from `…with_a_newline…`: the newline guard is now one
        case of a wider one, the door's F1/F2. `hash-object --stdin-paths`
        reads one path per line, C-unquotes a line beginning with `"` and
        drops a CR before the LF — so for `"q".md` or `cr.md<CR>` the batch
        opened `q` / `cr.md`, some OTHER path: a clean tree refused (a false
        red), and with an excluded plant at that other path holding the
        tip's bytes, the tracked file edited under the sleeping hook said
        VERIFIED against the round-1 boot. (f) now refuses, by name, at the
        stamp and regardless of tamper, every path git itself must quote
        under `core.quotePath=false` — a double quote, a backslash, a
        control byte — a newline path among them. Over-wide on purpose (a
        tab or a mid-name quote would have read true): one rule, no guess.
        `--freeze` runs act 2 only, so the stamp itself passes. Each subTest
        plants the door's shape where there is one and asserts git's verdict
        (clean) before the boot's."""
        for name, other, quoted in (('"q".md', "q", r'"\"q\".md"'),
                                    ("cr.md\r", "cr.md", r'"cr.md\r"'),
                                    ("new\nline.md", None, r'"new\nline.md"')):
            with self.subTest(path=name.encode()):
                s = self.scratch()
                s.write(name, "tip bytes\n")
                s.tip = s.commit("a path git must quote, at the tip")
                s = self.stamped(s)
                if other:                                    # the false-green shape
                    s.write(other, "tip bytes\n")            # the OTHER path, the tip's bytes
                    s.write(".git/info/exclude", other + "\n")
                    s.asleep()
                    s.write(name, "edited while the hook sleeps\n")
                    self.assertEqual(s.git("status", "--porcelain").stdout, "")
                r = s.boot("--verify")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("A TRACKED PATH AT THE TIP MUST BE QUOTED", r.stderr)
                self.assertIn("  " + quoted, r.stderr)

    def test_a_gitlink_at_the_tip_is_refused_A_SUBMODULE(self):
        """mode 160000 names another repository's commit, whose content is
        outside this record: (f) refuses the entry outright, by name. With
        an empty `sub/` on disk — an uninitialised submodule's shape — the
        stamp passes (`--freeze` runs act 2 only) and `--verify` refuses at
        (f) through the front door. (The round-1 draft drove this by name,
        saying (d) saw a bare gitlink as ` D` first — true only with `sub/`
        absent; the door's L5.)"""
        s = self.scratch()
        s.git("update-index", "--add", "--cacheinfo", f"160000,{s.tip},sub")
        (s.root / "sub").mkdir()
        s.tip = s.commit("a gitlink at the tip")
        s = self.stamped(s)
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("A SUBMODULE AT THE TIP", r.stderr)
        self.assertIn("sub is a gitlink (mode 160000)", r.stderr)

    # -- round 2, the door's findings: three false greens in its fixture and
    #    two ceilings closed, each a line or two in act_1f_tracked_disk.
    #    F1/F2 live in the quote-class case above and F3 in the symlink case;
    #    the rest are here. Each said VERIFIED — or, for the LF target,
    #    refused a clean tree — against the round-1 boot.

    def test_a_symlink_whose_target_ends_in_a_newline_is_read_byte_for_byte(self):
        """The converse of F3: a tip symlink whose target is
        `covenant.md<LF>` — dangling, and legal — read EDITED on the round-1
        boot because `printf '%s' "$(readlink …)"` stripped the newline
        before hashing: a false red. `readlink -n | hash-object --stdin`
        reproduces the blob git stores; intact, it passes and is counted."""
        s = self.scratch()
        os.symlink("covenant.md\n", s.root / "lf.md")
        s.tip = s.commit("a symlink whose target ends in a newline")
        s = self.stamped(s)
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("5 tracked files at the tip are on disk", r.stdout)

    def test_the_executable_bit_flipped_under_a_sleeping_fsmonitor_is_MODE(self):
        """The bit git records as 100755 against 100644 — a stated ceiling
        of round 1, closed (the door's L1). Flipped under the sleeping hook
        — 755→644 on a tracked `bin/run.sh`, 644→755 on `loose.md` — the
        round-1 boot VERIFIED; (f) now compares the tip's mode with `-x` on
        disk and names the path. Under `core.fileMode=false` — git's own
        word that this filesystem cannot hold the bit — the comparison is
        skipped; that is the ceiling that remains, stated in the file."""
        def exe(s):
            s.write("bin/run.sh", "#!/bin/sh\n"); (s.root / "bin" / "run.sh").chmod(0o755)
            s.tip = s.commit("an executable at the tip")
            self.assertEqual(s.git("ls-files", "-s", "bin/run.sh").stdout.split()[0], "100755")
            return self.stamped(s)
        for path, tip_mode, chmod, disk_mode in (("bin/run.sh", "100755", 0o644, "100644"),
                                                 ("loose.md", "100644", 0o755, "100755")):
            with self.subTest(flip=f"{path} {tip_mode} -> {disk_mode}"):
                s = exe(self.scratch())
                s.asleep()
                (s.root / path).chmod(chmod)
                self.assertEqual(s.git("status", "--porcelain").stdout, "")
                r = s.boot("--verify")
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(f"MODE     {path}  (tip {tip_mode}, on disk {disk_mode})", r.stderr)
        with self.subTest(ceiling="core.fileMode=false"):
            s = exe(self.scratch())
            s.git("config", "core.fileMode", "false")
            (s.root / "bin" / "run.sh").chmod(0o644)
            self.assertEqual(s.git("status", "--porcelain").stdout, "")   # git ignores the bit too
            r = s.boot("--verify")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_a_tracked_directory_that_is_a_symlink_on_disk_is_LINKED(self):
        """`docs/` at the tip replaced on disk by a symlink to an untracked
        copy holding the same bytes — the link and the copy hidden by
        `.git/info/exclude` (bare, (d) prints `?? docs` even under the hook),
        the two leaves' disappearance by the sleeping hook: the leaves hash
        true THROUGH the link, so the round-1 boot VERIFIED (the door's L2).
        (f) now reads every directory at the tip (`ls-tree -r -d`) and
        refuses one that is a symlink on disk, by name."""
        s = self.stamped()
        shutil.copytree(s.root / "docs", s.root / "docs.real")
        s.write(".git/info/exclude", "docs\ndocs.real\n")
        s.asleep()
        shutil.rmtree(s.root / "docs")
        os.symlink("docs.real", s.root / "docs")
        self.assertEqual(s.git("status", "--porcelain").stdout, "")
        self.assertEqual((s.root / "docs" / "a.md").read_text(), "a\n")      # the bytes still serve
        r = s.boot("--verify")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("LINKED   docs/  (a directory at the tip; a symlink on disk)", r.stderr)


if __name__ == "__main__":
    unittest.main()
