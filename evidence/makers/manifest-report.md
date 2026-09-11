# MAKER REPORT — the door manifests captures

**Model:** `claude-opus-5[1m]` (Opus 5, 1M context), the exact model id this session
reports for itself. **Effort:** the level this subagent was dispatched at is set by the
orchestrator and is not readable from inside the session — see WHAT I COULD NOT VERIFY.

**Base:** `main` at `d859d82` ("door: the door judges through Claude Code on the founder's
subscription", #143). **Working clone:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone`,
a `--no-hardlinks` clone of the founder's checkout, which was opened read-only and never written.

---

## WHAT I BUILT, TIED TO THE DESIGN NOTE

The design note's measured need: `MAX_DIFF_BYTES = 800_000` is exit 2 → COMMENT, and under the
flipped protection the App's APPROVE is required on every pull request, so a landing over the cap
can never merge. The proof's evidence landing carries 1,888,315 bytes of gate captures under
`evidence/captures/` — evidence a judge with no tools can verify against nothing.

**`tools/door.py`** — the note's "one file", changed in five places and nowhere else:

1. `MANIFEST_PREFIXES = ("evidence/captures/",)` sits directly under `MAX_DIFF_BYTES`, with a
   six-line comment carrying the measured need (1,888,315 bytes, 35 files, over twice the cap,
   and the consequence under a protection that requires this door's APPROVE).
2. `build_brief` keeps `paths = git(root, "diff", "--name-status", diff_range)` untouched, then
   walks those lines and splits them: a path matching any prefix becomes one manifest line, the
   rest are left to the diff. The inlined diff is now
   `git diff <range> -- . ':(exclude)evidence/captures/'` — one `:(exclude)` argument generated
   per prefix — so no manifested path's bytes enter the brief, and `size = len(diff.encode())`
   (unmoved) therefore measures the inlined diff alone.
3. Each manifest line is `<status>\t<path>\t<bytes> bytes\tsha256 <hex>`, where the size is
   `git cat-file -s <head>:<path>` and the digest is sha256 over `git show <head>:<path>` read
   as **bytes** (a new four-line helper, `blob_bytes`, because `git()` decodes to text and a
   digest over a decoding is not a digest over what git stores). Status `D` carries `deleted`
   and no size or digest. `--name-status` prints `R<score>\t<old>\t<new>` for a rename, so a
   three-field line is read as status `R` at the LAST path — the one that exists at head.
4. The user turn gains, immediately after `PATHS CHANGED`, the section
   `MANIFESTED EVIDENCE (<N> path(s); their bytes are not in this brief — judge their names,
   count and digests against the banner, the README and the commit message):` followed by the
   lines — present only when `N > 0`. The tip sentence becomes
   "The diff below is `git diff {rng}` in full for every path outside the manifested prefixes
   (`evidence/captures/`); if it is not, refuse." The prefix list is rendered from the constant,
   never retyped.
5. The transcript header composed in `main` gains `; manifested: <N>`. The count is read back
   out of the user turn that was actually built, with one regex, so the header cannot claim a
   manifest the brief does not carry.
6. One docstring sentence names the rule ("THE ONE EXCEPTION TO 'THE WHOLE DIFF' is
   MANIFEST_PREFIXES…"). Nothing else in the docstring changed except the re-wrapping of the two
   lines the insertion pushed.

**Nothing else moved.** The harness call (`call_harness`, every flag, every environment deletion),
the verdict grammar (`parse_verdict`), the exit map (`exit_code`, `EXIT`, `COULD_NOT_JUDGE`), the
system turn, the rubric reader, `could_not_judge`, and the cap's own reason string are byte-for-byte
`main`'s. The diff below is the whole of it.

**`packages/spine/tests/test_door_verdict.py`** — one new class, `ManifestedEvidenceIsListedNeverInlined`,
nine tests, two module-level helpers (`_manifest_repo`, which builds a real two-commit git
repository per test, and `_manifest_block`, which bounds the MANIFESTED EVIDENCE section at both
ends so an assertion about the manifest cannot be satisfied by `PATHS CHANGED` one section above),
one constant (`CAPTURES`), `import hashlib`, and one docstring paragraph. Every existing test and
helper is untouched.

The nine map to the design note's seven and add two:

| # | test | what it witnesses |
|---|------|-------------------|
| a | `test_a_capture_is_manifested_while_an_ordinary_file_is_inlined` | `+changed` is inlined; the capture's bytes are absent from the user turn |
| b | `test_the_manifest_carries_the_exact_size_and_digest_once` | exact size and sha256, both computed in the test from the bytes; manifested exactly once |
| c | `test_a_capture_over_the_cap_on_its_own_does_not_trip_it` | `MAX_DIFF_BYTES + 1` under the prefix raises nothing, and none of it is inlined |
| d | `test_a_non_manifested_change_over_the_cap_still_could_not_judge` | `MAX_DIFF_BYTES + 1` outside the prefixes still raises `CouldNotJudge` with the cap's own reason and "a door with a human hand" |
| e | `test_a_deleted_capture_is_manifested_as_deleted` | `D\t…\tdeleted`, and no `sha256` in the block |
| f | `test_a_path_outside_the_prefixes_is_never_manifested` | two near misses (`evidence/` and a bare `captures/`) stay inlined and out of the manifest |
| g | `test_with_nothing_manifested_the_section_is_absent` | no MANIFESTED EVIDENCE section, and the "in full" sentence still names the prefixes |
| + | `test_a_rename_into_the_prefix_is_manifested_at_its_new_path` | `R<score>\t<old>\t<new>` → status `R` at the NEW path; `R100` never appears as a status |
| + | `test_the_transcript_header_says_how_many_were_manifested` | `manifested: 2` and `manifested: 0` in the transcript, driven through `main` as a `--dry-run` |

`_manifest_repo` pins `core.autocrlf=false` and `diff.renames=true` on the throwaway repository,
because a global setting on the machine this runs on would otherwise rewrite the bytes git stores
(breaking the independently computed digest) or hide the rename case entirely.

### It was also run against real git, not only the fixtures

On `main`'s own history, commit `3bf4f8a` (a landing that touched four captures):

```
full diff bytes:      1,961,568
excluded diff bytes:  1,823,900
`diff --git a/evidence/captures/…` headers, full diff:     4
`diff --git a/evidence/captures/…` headers, excluded diff: 0
```

and on `574902c` (51 captures): 3,396,449 bytes → 1,087,805 excluded. Both remain over the cap for
reasons outside `evidence/captures/`, which is the cap doing its job, not the manifest failing.

An end-to-end `--dry-run` on a synthetic two-commit repository whose diff is 1,260,526 bytes
produced a **1,642-byte user turn**, header `manifested: 2`, and this section:

```
MANIFESTED EVIDENCE (2 path(s); their bytes are not in this brief — judge their names, count and digests against the banner, the README and the commit message):
A	evidence/captures/gate-2026-09-10.txt	1190000 bytes	sha256 773527ff416976850f18d8558168057c90faa5d35897e15f26f2e8569c3f0398
A	evidence/captures/note.txt	14 bytes	sha256 00e20cb957452e1e3f1048e6850ba5d24f8db0a67cba628aa936dee5b661e94d
```

An independent `hashlib.sha256` over the file on disk returned `1190000` and
`773527ff416976850f18d8558168057c90faa5d35897e15f26f2e8569c3f0398` — the same two numbers.

---

## THE UNIFIED DIFF AGAINST `main` (d859d82)

`git diff --numstat`: `tools/door.py` **63 insertions, 8 deletions**;
`packages/spine/tests/test_door_verdict.py` **199 insertions, 0 deletions**. Total, from
`git diff --shortstat`: **2 files changed, 262 insertions(+), 8 deletions(-)**.

### `tools/door.py`

```diff
diff --git a/tools/door.py b/tools/door.py
index 57fc91b..4c069cf 100755
--- a/tools/door.py
+++ b/tools/door.py
@@ -57,10 +57,15 @@ WHY THESE FLAGS, AND NOT OTHERS. Each one closes a documented trap:
 It builds the door's brief the way §4.10 says a door must be briefed — the tip
 it was scoped against, the six checks of §4.7 read from the canon AT RUN TIME so
 the rubric cannot drift from the file that defines it, the whole diff, and an
-order to end with one line. It writes the brief to `--out` BEFORE the call and
-the report AFTER, so a run that dies mid-stream leaves what it had (§4.10's
-checkpoint rule). The report alone — never the brief, never the diff — goes to
-`--report`, which is what the workflow posts as the review body.
+order to end with one line. THE ONE EXCEPTION TO "THE WHOLE DIFF" is
+MANIFEST_PREFIXES: a changed path under one of them is MANIFESTED — one line
+carrying its status, its byte size and the sha256 of its blob — and its bytes
+never enter the brief, because a gate capture is test-runner output that a judge
+with no tools cannot verify against anything and 1.9 MB of them would only trip
+the cap. It writes the brief to `--out` BEFORE the call and the report AFTER, so
+a run that dies mid-stream leaves what it had (§4.10's checkpoint rule). The
+report alone — never the brief, never the diff — goes to `--report`, which is
+what the workflow posts as the review body.
 
 THE EXIT CODE IS THE VERDICT, AND ONLY THE MODEL'S LAST LINE CAN SET 0 OR 1.
 `RECORDS SAFE` on the last line exits 0. `RECORDS REFUSED` on the last line
@@ -90,6 +95,7 @@ fixed.
 from __future__ import annotations
 
 import argparse
+import hashlib
 import json
 import os
 import re
@@ -122,6 +128,13 @@ COULD_NOT_JUDGE = 2
 # of this comment carried a false count each — "~120 KB" for the largest, then
 # "four" over the cap — and a code door measured both.
 MAX_DIFF_BYTES = 800_000
+# MANIFESTED, NEVER INLINED. Gate captures are pure evidence — tens of kilobytes
+# of test-runner output each, which a judge with no tools can verify against
+# nothing — and the proof's evidence landing carries 1,888,315 bytes of them in 35
+# files, over twice the cap above, so inlining them would make that landing
+# unmergeable under a protection that requires this door's APPROVE. A path under
+# one of these prefixes is listed with its size and digest instead of its bytes.
+MANIFEST_PREFIXES = ("evidence/captures/",)
 # The harness's own exit status for "you have hit a usage limit" in `-p`. It is
 # not a verdict and it is not a defect in the landing: the founder's window will
 # reset. Documented at https://code.claude.com/docs/en/errors.
@@ -145,6 +158,18 @@ def git(root: str, *args: str) -> str:
     return p.stdout
 
 
+def blob_bytes(root: str, rev: str, path: str) -> bytes:
+    """`rev:path` as BYTES. `git()` decodes its output; a manifested digest must
+    be over what git stores, not over a decoding of it."""
+    p = subprocess.run(["git", "-C", root, "show", "%s:%s" % (rev, path)],
+                       capture_output=True)
+    if p.returncode != 0:
+        raise CouldNotJudge("git show %s:%s failed (exit %d): %s"
+                            % (rev[:7], path, p.returncode,
+                               p.stderr.decode("utf-8", "replace").strip()[:300]))
+    return p.stdout
+
+
 def commit_exists(root: str, sha: str) -> bool:
     # `rev-parse --verify` echoes any 40-hex string back with exit 0 whether or not
     # the object exists — a code door measured it — so it cannot guard this. Asking
@@ -191,7 +216,28 @@ def build_brief(root: str, base: str, head: str, pr_body: str = "") -> tuple[str
             raise CouldNotJudge("%s %s is not a commit in this checkout" % (name, sha))
     diff_range, log_range = f"{base}...{head}", f"{base}..{head}"
     paths = git(root, "diff", "--name-status", diff_range)
-    diff = git(root, "diff", diff_range)
+    manifest = []
+    for line in paths.splitlines():
+        # `<status>\t<path>`, except a rename, which is `R<score>\t<old>\t<new>`:
+        # the path that exists at head is the LAST field and the status is the
+        # letter, never the similarity score.
+        field = line.split("\t")
+        if len(field) < 2:
+            continue
+        status, path = (field[0][0], field[-1]) if len(field) > 2 else (field[0], field[1])
+        if not any(path.startswith(pre) for pre in MANIFEST_PREFIXES):
+            continue
+        if status.startswith("D"):        # nothing at head to size or digest
+            manifest.append("%s\t%s\tdeleted" % (status, path))
+            continue
+        manifest.append("%s\t%s\t%s bytes\tsha256 %s"
+                        % (status, path,
+                           git(root, "cat-file", "-s", "%s:%s" % (head, path)).strip(),
+                           hashlib.sha256(blob_bytes(root, head, path)).hexdigest()))
+    # THE CAP IS ON THE INLINED DIFF ALONE. Every manifested path's bytes are
+    # excluded here, so they cannot spend the budget they would never be judged on.
+    diff = git(root, "diff", diff_range, "--", ".",
+               *(":(exclude)%s" % pre for pre in MANIFEST_PREFIXES))
     size = len(diff.encode())
     if size > MAX_DIFF_BYTES:
         raise CouldNotJudge("the diff is %s bytes, over the %s-byte cap this door can "
@@ -199,6 +245,7 @@ def build_brief(root: str, base: str, head: str, pr_body: str = "") -> tuple[str
                             % (f"{size:,}", f"{MAX_DIFF_BYTES:,}"))
     log = git(root, "log", "--format=%H%n%B", log_range)
     rng = diff_range
+    prefixes = ", ".join("`%s`" % pre for pre in MANIFEST_PREFIXES)
     system = (
         "You are the INDEPENDENT RECORDS DOOR for the Libration platform campaign. "
         "You built nothing here; you verify and you attack. A maker cannot audit its "
@@ -218,13 +265,17 @@ def build_brief(root: str, base: str, head: str, pr_body: str = "") -> tuple[str
     )
     user = (
         f"THE TIP THIS WAS SCOPED AGAINST: base {base}, head {head}. The diff below is "
-        f"`git diff {rng}` in full; if it is not, refuse.\n\n"
+        f"`git diff {rng}` in full for every path outside the manifested prefixes "
+        f"({prefixes}); if it is not, refuse.\n\n"
         f"YOUR MANDATE, read from exchange/THE_HANDOFF.md §4.7 at head:\n\n{rubric(root)}\n\n"
         "Run all six. For check 6 (the capture) you have no capture in CI: say so and "
         "mark it NOT AVAILABLE, not failed. For check 2 (doored bytes), compare against "
         "any sha a carried door report states; if none is stated, say NOT ESTABLISHED.\n\n"
         f"PATHS CHANGED (git diff --name-status):\n{paths}\n"
-        f"COMMIT(S) IN THE RANGE (sha then full message):\n{log}\n"
+        + (f"MANIFESTED EVIDENCE ({len(manifest)} path(s); their bytes are not in this "
+           "brief — judge their names, count and digests against the banner, the README "
+           "and the commit message):\n" + "\n".join(manifest) + "\n\n" if manifest else "")
+        + f"COMMIT(S) IN THE RANGE (sha then full message):\n{log}\n"
         + (f"PULL REQUEST BODY:\n{pr_body}\n\n" if pr_body else "")
         + "THE DIFF:\n```diff\n" + diff + "\n```\n\n"
         "OUTPUT: work check by check, numbered. Each ground as: file, the exact "
@@ -396,8 +447,12 @@ def main(argv=None) -> int:
     try:
         pr_body = open(a.pr_body_file, encoding="utf-8").read() if a.pr_body_file else ""
         system, user = build_brief(root, a.base, a.head, pr_body)
+        # READ BACK OUT OF THE BRIEF THAT WAS WRITTEN, not counted a second time:
+        # the header cannot then claim a manifest the user turn does not carry.
+        n = re.search(r"^MANIFESTED EVIDENCE \((\d+) ", user, re.M)
         write(a.out, head_line
-              + f"_model: {a.model}; effort: {a.effort}; brief written before the call, per §4.10_\n\n"
+              + f"_model: {a.model}; effort: {a.effort}; brief written before the call, "
+                f"per §4.10; manifested: {n.group(1) if n else 0}_\n\n"
               "## THE BRIEF\n\n### system\n\n" + system + "\n\n### user\n\n" + user + "\n")
         wrote["transcript"] = True
         print(f"-- brief written to {a.out} ({len(user.encode()):,} bytes of user turn)")
```

### `packages/spine/tests/test_door_verdict.py`

```diff
diff --git a/packages/spine/tests/test_door_verdict.py b/packages/spine/tests/test_door_verdict.py
index 2a82cf3..9e0d295 100644
--- a/packages/spine/tests/test_door_verdict.py
+++ b/packages/spine/tests/test_door_verdict.py
@@ -34,6 +34,17 @@ unreadable rubric file, the timeout, a non-4 non-zero exit, unparseable JSON, a
 non-object JSON and a non-string `result` are not driven here, and that is said
 rather than claimed.
 
+THE MANIFEST IS THE SIXTH THING IT DECIDES. `MANIFEST_PREFIXES` splits the
+changed paths in two: everything outside them is inlined as before, and a path
+under one of them is MANIFESTED — status, path, byte size and sha256 — with its
+bytes excluded from the diff entirely, so 1.9 MB of gate captures no longer
+spends a cap that a judge would never have judged them on. None of that shows in
+a verdict either: a mutant that inlined the captures anyway, or manifested a
+rename at its old path, or counted a digest over a decoded string, returns SAFE
+from a cooperative harness. So the split is witnessed against a real two-commit
+repository built per test, with the size and the digest computed here, from the
+bytes, and never read out of the brief being judged.
+
 The range handed to `git log` has its own witness: `A...B` is the symmetric
 difference for `log` and the merge-base diff for `diff`, so a three-commit
 repository where the base branch moved after the branch point tells the two
@@ -41,6 +52,7 @@ spellings apart — a mutant that hands `log` the diff's range lists a foreign
 landing in the brief and fails here.
 """
 
+import hashlib
 import importlib.util
 import json
 import os
@@ -95,6 +107,63 @@ def _throwaway_repo(tmp, extra_bytes=0):
     return repo, base, head
 
 
+CAPTURES = "evidence/captures/"
+
+
+def _manifest_repo(tmp, base_files=(), head_files=(), removed=()):
+    """A two-commit repository for the manifest witnesses.
+
+    `base_files` and `head_files` are `(repository-relative path, str or bytes)`
+    pairs written at the base commit and at the head commit; `removed` are paths
+    the head deletes. The §4.7 stand-in and `a.md` are always present and `a.md`
+    always changes at head, so every case carries one ordinary inlined hunk.
+    """
+    repo = os.path.join(tmp, "m")
+    os.makedirs(repo)
+    _git(tmp, "init", "-q", repo)
+    _git(repo, "config", "user.email", "door@example.edu")
+    _git(repo, "config", "user.name", "door")
+    # Both pinned against the machine this runs on: a global `core.autocrlf`
+    # would rewrite the bytes git stores and break the digest computed below,
+    # and a global `diff.renames=false` would hide the rename case entirely.
+    _git(repo, "config", "core.autocrlf", "false")
+    _git(repo, "config", "diff.renames", "true")
+
+    def put(rel, content):
+        full = os.path.join(repo, rel)
+        os.makedirs(os.path.dirname(full), exist_ok=True)
+        with open(full, "wb") as fh:
+            fh.write(content if isinstance(content, bytes) else content.encode())
+
+    put("exchange/THE_HANDOFF.md",
+        "### 4.7 What a records door checks\n\n1. **Shape** — stand-in.\n\n### 4.8 next\n")
+    put("a.md", "base\n")
+    for rel, content in base_files:
+        put(rel, content)
+    _git(repo, "add", "-A")
+    _git(repo, "commit", "-q", "-m", "base")
+    base = _git(repo, "rev-parse", "HEAD")
+    put("a.md", "changed\n")
+    for rel, content in head_files:
+        put(rel, content)
+    for rel in removed:
+        os.remove(os.path.join(repo, rel))
+    _git(repo, "add", "-A")
+    _git(repo, "commit", "-q", "-m", "head")
+    return repo, base, _git(repo, "rev-parse", "HEAD")
+
+
+def _manifest_block(user):
+    """The MANIFESTED EVIDENCE section of a user turn, or "" when it is absent.
+
+    Bounded at both ends so that an assertion about the manifest cannot be
+    satisfied by PATHS CHANGED, which lists the same paths one section above.
+    """
+    if "MANIFESTED EVIDENCE" not in user:
+        return ""
+    return user.split("MANIFESTED EVIDENCE", 1)[1].split("COMMIT(S) IN THE RANGE", 1)[0]
+
+
 def _clean_env():
     """The parent's environment with every `DOOR_*` variable and all three
     watched names removed. This suite runs inside a real Claude Code checkout on
@@ -584,5 +653,135 @@ class EveryDrivenFailurePathExitsTwoWithAReport(unittest.TestCase):
                           "Actions exports an unset variable as '', which must read as unset")
 
 
+class ManifestedEvidenceIsListedNeverInlined(unittest.TestCase):
+    """`MANIFEST_PREFIXES`: what is listed, what is still inlined, what the cap
+    counts, and what the transcript header says was manifested."""
+
+    def setUp(self):
+        self.door = _load()
+
+    def test_a_capture_is_manifested_while_an_ordinary_file_is_inlined(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            body = "GATE CAPTURE BYTES NO TOOLLESS JUDGE CAN VERIFY\n" * 40
+            repo, base, head = _manifest_repo(
+                tmp, base_files=[(CAPTURES + "first.txt", "first\n")],
+                head_files=[(CAPTURES + "second.txt", body)])
+            _system, user = self.door.build_brief(repo, base, head)
+            self.assertIn("+changed", user, "the ordinary file's hunk is still inlined")
+            self.assertNotIn("GATE CAPTURE BYTES", user,
+                             "a manifested path's bytes never enter the brief")
+            self.assertIn(CAPTURES + "second.txt", _manifest_block(user))
+
+    def test_the_manifest_carries_the_exact_size_and_digest_once(self):
+        # Both computed HERE, from the bytes, never read back out of the brief.
+        with tempfile.TemporaryDirectory() as tmp:
+            raw = ("capture line\n" * 97).encode()
+            repo, base, head = _manifest_repo(
+                tmp, head_files=[(CAPTURES + "second.txt", raw)])
+            _system, user = self.door.build_brief(repo, base, head)
+            block = _manifest_block(user)
+            self.assertIn("(1 path(s)", block)
+            self.assertEqual(block.count(CAPTURES + "second.txt"), 1,
+                             "manifested once, not once per prefix")
+            self.assertIn("A\t%s\t%d bytes" % (CAPTURES + "second.txt", len(raw)), block)
+            self.assertIn("sha256 " + hashlib.sha256(raw).hexdigest(), block)
+
+    def test_a_capture_over_the_cap_on_its_own_does_not_trip_it(self):
+        # 800,001 bytes of evidence in one file. Before the manifest this was
+        # exit 2 — "it needs a door with a human hand" — and under a protection
+        # that requires this door's APPROVE, a landing that could never merge.
+        with tempfile.TemporaryDirectory() as tmp:
+            big = "c" * (self.door.MAX_DIFF_BYTES + 1)
+            repo, base, head = _manifest_repo(
+                tmp, head_files=[(CAPTURES + "big.txt", big)])
+            _system, user = self.door.build_brief(repo, base, head)   # no raise
+            self.assertIn("%d bytes" % (self.door.MAX_DIFF_BYTES + 1),
+                          _manifest_block(user))
+            self.assertNotIn("c" * 200, user, "and not one of those bytes is inlined")
+            self.assertLess(len(user.encode()), self.door.MAX_DIFF_BYTES)
+
+    def test_a_non_manifested_change_over_the_cap_still_could_not_judge(self):
+        # The cap is not weakened, only re-aimed: outside the prefixes it stands.
+        with tempfile.TemporaryDirectory() as tmp:
+            repo, base, head = _manifest_repo(
+                tmp, head_files=[("notes/big.md", "b" * (self.door.MAX_DIFF_BYTES + 1))])
+            with self.assertRaises(self.door.CouldNotJudge) as caught:
+                self.door.build_brief(repo, base, head)
+            reason = str(caught.exception)
+            self.assertIn("over the %s-byte cap" % f"{self.door.MAX_DIFF_BYTES:,}", reason)
+            self.assertIn("a door with a human hand", reason)
+
+    def test_a_deleted_capture_is_manifested_as_deleted(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            repo, base, head = _manifest_repo(
+                tmp, base_files=[(CAPTURES + "gone.txt", "was here\n")],
+                removed=[CAPTURES + "gone.txt"])
+            _system, user = self.door.build_brief(repo, base, head)
+            block = _manifest_block(user)
+            self.assertIn("D\t%sgone.txt\tdeleted" % CAPTURES, block)
+            self.assertNotIn("sha256", block, "there is nothing at head to size or digest")
+
+    def test_a_path_outside_the_prefixes_is_never_manifested(self):
+        # `evidence/` and a bare `captures/` are near misses; the prefix is the
+        # whole `evidence/captures/`, and both near misses stay inlined.
+        with tempfile.TemporaryDirectory() as tmp:
+            repo, base, head = _manifest_repo(
+                tmp, head_files=[(CAPTURES + "in.txt", "in\n"),
+                                 ("evidence/near-miss.txt", "OUTSIDE ONE\n"),
+                                 ("captures/near-miss.txt", "OUTSIDE TWO\n")])
+            _system, user = self.door.build_brief(repo, base, head)
+            block = _manifest_block(user)
+            self.assertIn("(1 path(s)", block)
+            self.assertIn(CAPTURES + "in.txt", block)
+            self.assertNotIn("near-miss", block)
+            self.assertIn("+OUTSIDE ONE", user, "and their bytes are still inlined")
+            self.assertIn("+OUTSIDE TWO", user)
+
+    def test_a_rename_into_the_prefix_is_manifested_at_its_new_path(self):
+        # `--name-status` prints `R<score>\t<old>\t<new>`. The score is not a
+        # status and the old path is not the one that exists at head, so a naive
+        # two-field split manifests "R100" at a path `git cat-file` cannot size.
+        with tempfile.TemporaryDirectory() as tmp:
+            raw = ("renamed capture body\n" * 30).encode()
+            repo, base, head = _manifest_repo(
+                tmp, base_files=[("evidence/pending.txt", raw)],
+                head_files=[(CAPTURES + "moved.txt", raw)],
+                removed=["evidence/pending.txt"])
+            _system, user = self.door.build_brief(repo, base, head)
+            block = _manifest_block(user)
+            self.assertIn("R\t" + CAPTURES + "moved.txt", block)
+            self.assertNotIn("R100", block)
+            self.assertNotIn("pending.txt", block, "manifested at the new path, not the old")
+            self.assertIn("sha256 " + hashlib.sha256(raw).hexdigest(), block)
+
+    def test_with_nothing_manifested_the_section_is_absent(self):
+        with tempfile.TemporaryDirectory() as tmp:
+            repo, base, head = _manifest_repo(tmp)
+            _system, user = self.door.build_brief(repo, base, head)
+            self.assertNotIn("MANIFESTED EVIDENCE", user)
+            self.assertIn("in full for every path outside the manifested prefixes", user)
+            for prefix in self.door.MANIFEST_PREFIXES:
+                self.assertIn(prefix, user,
+                              "the 'in full' sentence names the prefixes even with none hit")
+
+    def test_the_transcript_header_says_how_many_were_manifested(self):
+        # The header is written before the call and is the only place a reader of
+        # the transcript learns that bytes were left out.
+        with tempfile.TemporaryDirectory() as tmp:
+            repo, base, head = _manifest_repo(
+                tmp, head_files=[(CAPTURES + "one.txt", "1\n"),
+                                 (CAPTURES + "two.txt", "2\n")])
+            out = os.path.join(tmp, "two.md")
+            r = _run(repo, base, head, out, "--dry-run")
+            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
+            self.assertIn("manifested: 2", _read(out))
+        with tempfile.TemporaryDirectory() as tmp:
+            repo, base, head = _manifest_repo(tmp)
+            out = os.path.join(tmp, "none.md")
+            r = _run(repo, base, head, out, "--dry-run")
+            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
+            self.assertIn("manifested: 0", _read(out))
+
+
 if __name__ == "__main__":
     unittest.main()
```

---

## THE TEST COMMAND AND ITS OUTPUT

Run in the clone, never in the founder's checkout, with an integer worker id:

```
cd /Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone
SPINE_TEST_WORKER=738 python3 -m unittest packages.spine.tests.test_door_verdict
```

**Counts of `def test_`, derived by `grep -c`:**

| | `def test_` | `^class ` | result |
|---|---|---|---|
| before (`git show d859d82:packages/spine/tests/test_door_verdict.py`) | **32** | 6 | `Ran 32 tests … OK` |
| after (the package's file) | **41** | 7 | `Ran 41 tests … OK` |

Nine added, none removed, none renamed. The "before" figure is not a memory: the file was read out
of `d859d82` with `git show` and counted, and `main`'s suite was run from a detached worktree at
`d859d82` (since removed) to confirm it was green before I touched anything.

```
=== AFTER (patched tree) ===
........./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpmqmvkrqd/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpi9vp2pax/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpjitb4690/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
../Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmp629_n0hq/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmp50znf8jd/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmp3wy3gs0w/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
../Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpuigmijaj/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
......./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpas46_y26/r/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
.................
----------------------------------------------------------------------
Ran 41 tests in 15.654s

OK

=== AFTER on python3.12 (the version CI pins) ===
........./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpsj6m1gy4/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmp99zicbu1/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmp0urzdja3/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
../Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpinn5yfjt/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpt1fbkb1b/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpylg_7dpn/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
../Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmpq6h2itt2/m/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
......./Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone/tools/door.py:191: ResourceWarning: unclosed file <_io.TextIOWrapper name='/var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/tmp65tx1ju8/r/exchange/THE_HANDOFF.md' mode='r' encoding='utf-8'>
  text = open(path, encoding="utf-8").read()
ResourceWarning: Enable tracemalloc to get the object allocation traceback
.................
----------------------------------------------------------------------
Ran 41 tests in 14.725s

OK
```

Python 3.14.3 (this machine's default) and Python 3.12.14 (the version CI pins) both green at 41.
git 2.50.1.

**Two neighbouring suites, also run, also green:**

```
SPINE_TEST_WORKER=738 python3 -m unittest packages.spine.tests.test_corpus
Ran 53 tests in 24.259s
OK
```

`test_corpus.py` is the tree-wide guard, and it is the one that would red on the two retired claim
strings in its `stale` tuple. Neither string occurs in either file I wrote: `grep -c` over both
files returns `0` and `0`.

`packages/spine/tests/test_door_verdict.py` and `.github/workflows/door.yml` are the only files in
the tree that reference `tools/door.py` (`grep -rln`), so no other suite is downstream of this change.

---

## SHA256 OF EACH PACKAGE FILE

```
a8c7cd7426d97bcbd266d68b1ed6a7a24b280c867116e175957eb2dd798f7455  pkg/tools/door.py
c02ac808818ac364cdf008840acaa3ec7b895ff9bd2e6f47179138bc8bb41ed4  pkg/packages/spine/tests/test_door_verdict.py
```

Byte-identical to the files the tests ran against in the clone (`shasum -a 256` over both pairs
returns the same two digests). Sizes: 27,982 and 40,937 bytes. For comparison, `main`'s two files
are `f542308b…` and `bf4baf5e…`.

No `__pycache__` and no `.pyc` exists anywhere under
`/Users/deepankerseth/Work/libration-campaign/build/manifest/` (`find … | wc -l` → `0`). Pre-existing
`__pycache__` directories elsewhere under `build/` — `build/harness/`, `build/arch/` — were there
before this job and were not touched.

---

## WHAT I COULD NOT VERIFY

1. **My own effort level.** I can state the model id exactly, because the session reports it. The
   reasoning-effort level a subagent was dispatched at is not exposed to the subagent, so
   "dispatched at max" is the orchestrator's claim relayed, not something I measured.
2. **Whether the real L4b landing now fits under the cap.** I measured that the exclusion removes
   the capture hunks (4 → 0 `diff --git` headers on `3bf4f8a`; 3,396,449 → 1,087,805 bytes on
   `574902c`). I did **not** build the L4b diff — that landing is not committed anywhere I can
   reach — so I cannot say its non-capture remainder is under 800,000 bytes. The design note's
   arithmetic (≈2.4 MB total, 1,888,315 of it captures) implies a remainder near 500 KB, but that
   is the note's figure, not my measurement. **If the remainder exceeds the cap, this change does
   not by itself make L4b mergeable.**
3. **That `evidence/captures/` is the right and complete prefix list.** I confirmed 54 paths live
   under `evidence/captures/` at `d859d82`. Whether other directories also hold judge-unverifiable
   evidence is a founder/design question I did not attempt to answer.
4. **CI behaviour.** `.github/workflows/door.yml` was read but not run; I have no runner. I cannot
   witness that the workflow posts an APPROVE on a manifested brief — only that `door.py` exits 0
   on a `--dry-run` and that the brief it writes is well formed.
5. **A live harness judgement.** Every test drives a FAKE `claude` (`main`'s existing fixture) or
   `--dry-run`. No real model has read a manifested brief, so whether a judge finds the manifest
   sufficient for §4.7 check 2 is unwitnessed by me. That is the records door's own question.
6. **The `git show <rev>:<path>` / `git cat-file -s` agreement in every case.** They agreed in every
   case I ran. I did not construct a case with a smudge/clean filter configured (`.gitattributes`
   in this tree defines none for `evidence/captures/`), and I state that rather than claim it.
7. **A pre-existing `ResourceWarning` I did not introduce and did not fix.** `rubric()` at
   `door.py:191` does `open(path, encoding="utf-8").read()` without closing — `main`'s code,
   unchanged by me, and the task forbade moving it. Its warning count in this suite goes from
   **1 on `main`** to **8 after**, because seven of my new tests call `build_brief` in-process
   where most existing tests call `door.py` as a subprocess. It is a visibility change, not a new
   defect, and both runs are `OK`. Worth a one-line `with` on a future landing.

---

## EVERY FILE I CHANGED

Exactly two, both full copies of `main`'s files with the change applied, written at their
repository-relative paths under the package:

1. `/Users/deepankerseth/Work/libration-campaign/build/manifest/pkg/tools/door.py`
2. `/Users/deepankerseth/Work/libration-campaign/build/manifest/pkg/packages/spine/tests/test_door_verdict.py`

Plus this report:

3. `/Users/deepankerseth/Work/libration-campaign/build/manifest/MAKER-REPORT.md`

Nothing else under `/Users/deepankerseth/Work/libration-campaign/build/` was created or modified —
`pkg/evidence/doors/` held its three carried door reports before I started and holds the same three
now. The founder's checkout `/Users/deepankerseth/Work/Libration AI Platform` was read once, by
`git clone`, and never written. The same two files exist in the throwaway clone at
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/manifest-maker-clone`, which is where they were run;
that clone is scratch and is not part of the package. Scratch also used: `/tmp/door-demo-738/`,
`/tmp/door-real-738*.md`, `/tmp/d1-738.diff`, `/tmp/d2-738.diff`, `/tmp/run-738.txt`. Two detached
worktrees at `d859d82` (`/tmp/door-main-738`, `/tmp/door-main-738b`) were created to run the baseline
and both were removed with `git worktree remove --force`. No `git stash` was run. No `pkill` was run.
No sealed path was opened.
---

# DELTA — 2026-09-10, after the code door

The code door (`build/manifest/doors/code-door-manifest.md`) judged the package
**CODE SAFE with seven advisories and no blocking defect**. The coordinator assigned me
three of the seven: **4** (the bytes-versus-decoded-text witness gap), **2** (a C-quoted
non-ASCII path missed by the `startswith` parse), and **7** (the docstring's missing
deletion carve-out). Nothing else moved. Advisories 1, 3, 5 and 6 are not mine and are
untouched.

**Previous package bytes, re-measured before I edited anything:**

```
a8c7cd7426d97bcbd266d68b1ed6a7a24b280c867116e175957eb2dd798f7455  pkg/tools/door.py
c02ac808818ac364cdf008840acaa3ec7b895ff9bd2e6f47179138bc8bb41ed4  pkg/packages/spine/tests/test_door_verdict.py
```

Both matched the shas the charge states and the shas the door measured, so the delta below
is against exactly the bytes the door read.

## What the three cures are

**Advisory 7 — the docstring's carve-out.** The manifest sentence now reads "…one line
carrying its status, its byte size and the sha256 of its blob, **and a deletion carries
`deleted` and no size or digest** — and its bytes never enter the brief…". Prose only; the
four lines after it re-wrap because the clause displaces them.

**Advisory 2 — `core.quotePath`.** The name-status call, and only that call, is now
`git(root, "-c", "core.quotePath=false", "diff", "--name-status", diff_range)`, with a
four-line comment saying what it closes. **`git()` needed no extension**: it splices its
arguments after `git -C <root>`, and git accepts `-c` among its global options in any
order before the subcommand — measured directly (`git -C . -c core.quotePath=false diff
--name-status …` exits 0). The one visible side effect is cosmetic and I disclose it
rather than fix it, because fixing it would move a shared helper the charge froze: `git()`
builds its failure message from `" ".join(args[:2])`, so a failure of *this* call would
now read "git -c core.quotePath=false failed" instead of "git diff --name-status failed".
Every other caller is unaffected.

**Advisory 4 — a fixture that tells bytes from text.** The body in
`test_the_manifest_carries_the_exact_size_and_digest_once` is now
`b"gate capture\r\nsecond line\r\n\xff\r\n" + b"capture line\r\n" * 97` — 1,388 bytes.
CRLF makes a text-mode read *shorter* than the blob (Python's `text=True` translates
universal newlines), and `0xff` makes a text-mode read *fail*. Two one-line guards assert
the fixture keeps both properties, so it cannot silently stop discriminating again:

```python
self.assertIn(b"\r\n", raw, "text mode would translate these to \\n")
self.assertRaises(UnicodeDecodeError, raw.decode, "utf-8")
```

My first attempt at that guard was wrong and the suite caught it: I asserted
`len(raw) != len(raw.decode("utf-8", "replace"))`, which is **false** (1,388 == 1,388) —
`replace` substitutes one character per bad byte and `decode` does not touch CRLF at all.
The gap lives in `subprocess`'s universal-newline translation, not in `bytes.decode`. The
failing run is in the record below; I fixed the guard rather than the assertion's target.

**One new test for Advisory 2** (`test_a_non_ascii_capture_is_still_manifested`): a capture
named `evidence/captures/land-capture-é.txt`, asserted manifested once, with its exact size
and sha256, with the path raw rather than C-quoted, and with its body absent from the brief.

## The unified diff of the delta

### `tools/door.py`

```diff
--- a/tools/door.py   (previous package, sha256 a8c7cd74…)
+++ b/tools/door.py   (this package, sha256 80fb1cf6…)
@@ -59,13 +59,14 @@
 the rubric cannot drift from the file that defines it, the whole diff, and an
 order to end with one line. THE ONE EXCEPTION TO "THE WHOLE DIFF" is
 MANIFEST_PREFIXES: a changed path under one of them is MANIFESTED — one line
-carrying its status, its byte size and the sha256 of its blob — and its bytes
-never enter the brief, because a gate capture is test-runner output that a judge
-with no tools cannot verify against anything and 1.9 MB of them would only trip
-the cap. It writes the brief to `--out` BEFORE the call and the report AFTER, so
-a run that dies mid-stream leaves what it had (§4.10's checkpoint rule). The
-report alone — never the brief, never the diff — goes to `--report`, which is
-what the workflow posts as the review body.
+carrying its status, its byte size and the sha256 of its blob, and a deletion
+carries `deleted` and no size or digest — and its bytes never enter the brief,
+because a gate capture is test-runner output that a judge with no tools cannot
+verify against anything and 1.9 MB of them would only trip the cap. It writes the
+brief to `--out` BEFORE the call and the report AFTER, so a run that dies
+mid-stream leaves what it had (§4.10's checkpoint rule). The report alone —
+never the brief, never the diff — goes to `--report`, which is what the workflow
+posts as the review body.
 
 THE EXIT CODE IS THE VERDICT, AND ONLY THE MODEL'S LAST LINE CAN SET 0 OR 1.
 `RECORDS SAFE` on the last line exits 0. `RECORDS REFUSED` on the last line
@@ -215,7 +216,11 @@
         if not commit_exists(root, sha):
             raise CouldNotJudge("%s %s is not a commit in this checkout" % (name, sha))
     diff_range, log_range = f"{base}...{head}", f"{base}..{head}"
-    paths = git(root, "diff", "--name-status", diff_range)
+    # `-c core.quotePath=false` ON THIS CALL ALONE: git C-quotes a non-ASCII path
+    # by default (`"evidence/captures/land-capture-\303\251.txt"`), which the
+    # pathspec below still excludes from the diff but `startswith` no longer
+    # matches — the path would fall out of both halves and be judged by neither.
+    paths = git(root, "-c", "core.quotePath=false", "diff", "--name-status", diff_range)
     manifest = []
     for line in paths.splitlines():
         # `<status>\t<path>`, except a rename, which is `R<score>\t<old>\t<new>`:
```

### `packages/spine/tests/test_door_verdict.py`

```diff
--- a/packages/spine/tests/test_door_verdict.py   (previous package, sha256 c02ac808…)
+++ b/packages/spine/tests/test_door_verdict.py   (this package, sha256 a8bc3c0b…)
@@ -674,8 +674,19 @@
 
     def test_the_manifest_carries_the_exact_size_and_digest_once(self):
         # Both computed HERE, from the bytes, never read back out of the brief.
+        #
+        # THE BODY IS DELIBERATELY NOT ASCII-WITH-LF. On such a body
+        # `git(...).encode()` and `blob_bytes(...)` are the same bytes, so a
+        # digest taken over DECODED TEXT passes and the docstring's claim that it
+        # must not be is unwitnessed — a code door measured that gap on 2026-09-10.
+        # CRLF makes the two lengths differ (a decoded digest would print the
+        # cat-file size beside a digest over fewer bytes, an internally
+        # inconsistent line) and the 0xff makes decoding fail outright.
         with tempfile.TemporaryDirectory() as tmp:
-            raw = ("capture line\n" * 97).encode()
+            raw = b"gate capture\r\nsecond line\r\n\xff\r\n" + b"capture line\r\n" * 97
+            # The fixture's own witness, so it cannot silently stop discriminating:
+            self.assertIn(b"\r\n", raw, "text mode would translate these to \\n")
+            self.assertRaises(UnicodeDecodeError, raw.decode, "utf-8")
             repo, base, head = _manifest_repo(
                 tmp, head_files=[(CAPTURES + "second.txt", raw)])
             _system, user = self.door.build_brief(repo, base, head)
@@ -754,6 +765,26 @@
             self.assertNotIn("pending.txt", block, "manifested at the new path, not the old")
             self.assertIn("sha256 " + hashlib.sha256(raw).hexdigest(), block)
 
+    def test_a_non_ascii_capture_is_still_manifested(self):
+        # git C-QUOTES a non-ASCII path in `--name-status` unless it is told not
+        # to: the line reads `A\t"evidence/captures/land-capture-\\303\\251.txt"`,
+        # which `str.startswith("evidence/captures/")` does not match — while the
+        # `:(exclude)` pathspec excludes the real path from the diff regardless.
+        # The path would then be in neither half: named in PATHS CHANGED, judged
+        # by nothing. Zero such paths exist in the tree today; this is the witness
+        # so the first capture named in a language with accents does not find it.
+        with tempfile.TemporaryDirectory() as tmp:
+            raw = "accented capture body\n".encode()
+            name = CAPTURES + "land-capture-\u00e9.txt"
+            repo, base, head = _manifest_repo(tmp, head_files=[(name, raw)])
+            _system, user = self.door.build_brief(repo, base, head)
+            block = _manifest_block(user)
+            self.assertIn("(1 path(s)", block)
+            self.assertIn("A\t%s\t%d bytes" % (name, len(raw)), block)
+            self.assertIn("sha256 " + hashlib.sha256(raw).hexdigest(), block)
+            self.assertNotIn("\\303", block, "the path is raw, not C-quoted")
+            self.assertNotIn("accented capture body", user, "and its bytes stay out")
+
     def test_with_nothing_manifested_the_section_is_absent(self):
         with tempfile.TemporaryDirectory() as tmp:
             repo, base, head = _manifest_repo(tmp)
```

## The mutation proof for Advisory 4 — and one for Advisory 2

Each mutant was applied to the cured `tools/door.py`, the whole file run, then the file
restored from a pristine copy and re-run. The restored file's sha256 is shown so "restored"
is a measurement, not a claim.

**Mutant ii-a — the digest taken over `git()`'s decoded text** (the mutant the door named):

```
-  hashlib.sha256(blob_bytes(root, head, path)).hexdigest()
+  hashlib.sha256(git(root, "show", "%s:%s" % (head, path)).encode()).hexdigest()

ERROR: test_the_manifest_carries_the_exact_size_and_digest_once
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 27: invalid start byte
Ran 42 tests in 15.033s
FAILED (errors=1)
```

**Mutant ii-a′ — the digest over a lossy decoding of the right bytes**, run because a crash
is a coarser proof than a wrong digest, and I wanted to see the manifest go *silently*
wrong:

```
-  hashlib.sha256(blob_bytes(root, head, path)).hexdigest()
+  hashlib.sha256(blob_bytes(root, head, path).decode("utf-8", "replace").encode()).hexdigest()

FAIL: test_the_manifest_carries_the_exact_size_and_digest_once
AssertionError: 'sha256 03b635074240f678ec9ca9d5c194f98935c2afc2ba31126deaac0611515c2ca4'
  not found in '… A\tevidence/captures/second.txt\t1388 bytes\tsha256 75c9229939482a2db…'
Ran 42 tests in 14.864s
FAILED (failures=1)
```

That second one is the door's exact concern rendered visible: `1388 bytes` printed beside a
digest over a different byte string.

**Mutant for Advisory 2 — the `-c` pair removed** (i.e. `main`'s own call restored):

```
-  paths = git(root, "-c", "core.quotePath=false", "diff", "--name-status", diff_range)
+  paths = git(root, "diff", "--name-status", diff_range)

FAIL: test_a_non_ascii_capture_is_still_manifested
AssertionError: '(1 path(s)' not found in ''
Ran 42 tests in 15.929s
FAILED (failures=1)
```

The empty string is the finding itself: with the C-quoted name there is **no MANIFESTED
EVIDENCE section at all**, so the capture is in neither the diff nor the manifest — the
door's "judged by neither" reproduced.

**Restored, and green on both interpreters:**

```
80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278  tools/door.py
80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278  /tmp/cured-door-738.py   (pristine copy)

SPINE_TEST_WORKER=738 python3   -m unittest packages.spine.tests.test_door_verdict  →  Ran 42 tests … OK   (3.14.3)
SPINE_TEST_WORKER=738 python3.12 -m unittest packages.spine.tests.test_door_verdict  →  Ran 42 tests … OK   (3.12.14)
SPINE_TEST_WORKER=738 python3   -m unittest packages.spine.tests.test_corpus        →  Ran 53 tests … OK
```

## Counts and identity after the delta

| | `def test_` | vs `main` |
|---|---|---|
| `main` at `d859d82` | 32 | — |
| previous package | 41 | +9 |
| **this package** | **42** | **+10** |

One test added (`test_a_non_ascii_capture_is_still_manifested`), none removed. Full change
against `main`, `git diff --numstat`: `tools/door.py` **69 insertions, 9 deletions**;
`packages/spine/tests/test_door_verdict.py` **230 insertions, 0 deletions**;
`git diff --shortstat`: **2 files changed, 299 insertions(+), 9 deletions(-)**.

**New sha256 of each package file:**

```
80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278  pkg/tools/door.py
a8bc3c0b94b024e321319c213f7b8bb2a364487991856854dcf647abfda8c315  pkg/packages/spine/tests/test_door_verdict.py
```

Byte-identical to the files the tests ran against in the clone. Neither retired claim string
occurs in either file (`grep -c` → `0`, `0`). No `__pycache__` or `.pyc` under
`build/manifest/` (`find … | wc -l` → `0`).

## WHAT I COULD NOT VERIFY — the delta

1. **`core.quotePath=false` does not un-quote every path git C-quotes.** I measured this
   rather than assume it. In a throwaway repository with two captures, one named with `é`
   and one with a backslash:

   ```
   default:                  M  "evidence/captures/has\\back.txt"
                             M  "evidence/captures/land-capture-\303\251.txt"
   -c core.quotePath=false:  M  "evidence/captures/has\\back.txt"
                             M  evidence/captures/land-capture-é.txt
   ```

   The setting governs **non-ASCII bytes only**; a name containing `\`, `"` or a control
   character is still C-quoted and would still be missed by `startswith`. The cure covers
   the advisory's live case (a capture named in a language with accents) and leaves that
   residue, which the coordinator's instruction scoped out. Unquoting properly needs a
   C-string unescaper, or `-z` and a NUL split, and neither is in this charge.

2. **The Advisory-4 witness is a witness, not a live cure.** The code was already right;
   what was missing was a fixture that could tell right from wrong. Gate captures are
   test-runner stdout on a POSIX runner, so LF and UTF-8, and I found no live wrong digest —
   the door said the same.

3. **Everything the previous WHAT I COULD NOT VERIFY section said still stands** — in
   particular that I still cannot measure whether L4b's non-capture remainder fits under
   the cap, and that no live harness has read a manifested brief.

4. **I did not re-run the code door.** Whether these three cures satisfy it is its call,
   not mine.

## EVERY FILE I CHANGED — the delta

The same two package files, overwritten in place, plus this report:

1. `/Users/deepankerseth/Work/libration-campaign/build/manifest/pkg/tools/door.py`
2. `/Users/deepankerseth/Work/libration-campaign/build/manifest/pkg/packages/spine/tests/test_door_verdict.py`
3. `/Users/deepankerseth/Work/libration-campaign/build/manifest/MAKER-REPORT.md` (this DELTA appended)

Nothing else under `build/` was created or modified. The founder's checkout was not touched.
New scratch for the delta, all outside the campaign tree: `/tmp/prev-door-738.py`,
`/tmp/prev-test-738.py`, `/tmp/cured-door-738.py`, `/tmp/delta-door-738.diff`,
`/tmp/delta-test-738.diff`, `/tmp/dd1-738.diff`, `/tmp/dd2-738.diff`, `/tmp/quote-738/`.
No `git stash`. No `pkill`. No sealed path opened. Worker id 738 throughout.

MAKER DONE
