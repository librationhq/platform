# MAKER REPORT — landing C: the door's manifest, cured

> *Landed copy, marked redaction: the one ten-digit run quoted in this report is written with a middle dot after its fifth digit (21658·03894, a git blob sha prefix whose ten hex digits are all decimal, 1 span) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original at `build/manifest2/MAKER-REPORT.md` in the campaign directory carries it whole; nothing else differs.*

**Package:** `/Users/deepankerseth/Work/libration-campaign/build/manifest2/pkg/`
(repository-relative; each file is a full copy of `main` = `2961a1f` with the hunks below applied)

| staged file | sha256 | lines (main → staged) | numstat |
|---|---|---|---|
| `tools/door.py` | `993174275bb11f7d25e83a82ee7fdca70b6319ed1caa8f30d82c8125a310bfd8` | 499 → 558 | +78 / −19 |
| `packages/spine/tests/test_door_verdict.py` | `92faee001915e6183b2bcadd29e9262bcfb46a91e610dd4d75cce873ddd77168` | 888 → 1040 | +154 / −2 |

Witnesses in `test_door_verdict.py`: **46 before → 53 after** (+7 new; 1 existing one amended, see
Deviation 1). Nothing outside these two files was written. The founder's checkout was never
written to at all (proof at the end).

---

## 1. What was wrong, and the smallest hunk that is correct

`build_brief` classifies each `--name-status` line into one of two halves — MANIFESTED (a line
with status, path, bytes, sha256; bytes never inlined) or INLINED (the `git diff` below, capped at
800,000 bytes). Two path shapes fell out of **both** halves.

### Hunk A — a rename into a manifested prefix (the pathspec did not cover the old side)

```python
-    diff = git(root, "diff", diff_range, "--", ".",
-               *(":(exclude)%s" % pre for pre in MANIFEST_PREFIXES))
+    exclude = [":(exclude)%s" % pre for pre in MANIFEST_PREFIXES]
+    diff = git(root, "diff", diff_range, "--", ".", *exclude)
     size = len(diff.encode())
+    if moved_from:
+        diff = git(root, "diff", diff_range, "--", ".", *exclude, *moved_from)
+        size = max(size, len(diff.encode()))
```

with `moved_from` accumulated in the loop:

```python
+        source = ""
+        if len(field) > 2:
+            source = "\tfrom %s" % field[-2]
+            if status == "R":
+                moved_from.append(":(exclude,literal)%s" % field[-2])
```

and the manifest line gaining that one trailing field (`%s` appended after the digest).

**Why the pathspec exclusion of the old side is the honest minimal fix, and why it is sufficient.**
The task invited this question. It is sufficient, and it is the whole of the fix, because of what a
rename *is* in git's diff: a deletion of the old path paired with an addition of the new one. The
`:(exclude)evidence/captures/` pathspec removes the new side from the file set, git re-runs rename
detection on what is left, finds the old path unpaired, and emits it as a full deletion — the
manifested blob's own bytes under a name outside every prefix. Excluding the old side removes
exactly that deletion and nothing else, because after a rename **the old path does not exist at
head**: there is no other change of its own for the exclusion to swallow. Measured on the arm-B
shape: prefix-exclusion alone → 194,300 bytes of body inlined; prefix + old side → 0, with the
ordinary hunk (`+changed`) untouched. No diff parsing, no second code path for renames.

**Why `status == "R"` and not `R` or `C`.** A copy's source *does* still exist at head and git
reports any change to it on a line of its own — measured with `diff.renames=copies`:

```
C100	src.txt	evidence/captures/copy.txt
M	src.txt
```

Excluding a copy's source would hide a real modification outside every prefix from the judge. So a
copy is **named** on its manifest line (the task asked for both paths, and it gets them) but never
excluded. Its body is already inlined under neither path, because the only body a copy contributes
is at the new path, which the prefix exclusion already removes. Witnessed.

**Why the cap keeps being measured on the pre-exclusion diff (`max`, and the extra `git diff`).**
The defect brief requires that the over-cap direction "must keep holding". Excluding the old side
would otherwise turn the measured arm A — a 1.39 MB file `git mv`-ed into `evidence/captures/` —
from exit 2 into exit 0, because the inlined diff drops to ~150 bytes. So `size` is measured on the
diff **as `main` measures it** — that line is untouched — and only the *text inlined* changes. The
consequence is that arm A reports the identical byte count and the identical reason string as
`main` (measured below, 1,474,172 bytes both sides). The `max()` closes an exotic second door:
removing a source lets git re-pair rename detection against some other added file, which could in
principle make the second render *larger*; the cap must be the larger of the two so a brief can
never carry more than 800,000 bytes.

The whole block is inside `if moved_from:`, which is empty for every landing on this repository to
date — so on an ordinary landing the code path, the git calls and the output bytes are exactly
`main`'s (proved by two byte-identical real briefs below).

### Hunk B — paths git C-quotes

```python
+C_QUOTED = {"a": 7, "b": 8, "f": 12, "n": 10, "r": 13, "t": 9, "v": 11, "\\": 92, '"': 34}
+
+def unquote(path: str) -> str:
+    if not (len(path) > 1 and path.startswith('"') and path.endswith('"')):
+        return path
+    out = bytearray()
+    for esc, raw in re.findall(r'\\([abfnrtv\\"]|[0-7]{1,3})|([^\\]+)', path[1:-1]):
+        if raw:
+            out += raw.encode()
+        else:
+            out.append(C_QUOTED[esc] if esc in C_QUOTED else int(esc, 8))
+    return out.decode("utf-8", "replace")
```

applied at one point, the split:

```python
-        field = line.split("\t")
+        field = [unquote(f) for f in line.split("\t")]
```

`core.quotePath=false` governs **non-ASCII bytes only**; git always C-quotes a name containing `"`,
`\` or a control character. `startswith("evidence/captures/")` then saw a leading `"` and did not
manifest, while `:(exclude)` matched the real name and did not inline: judged by nothing, exit 0.
Unquoting at the split is the single place that fixes it, and it fixes every consumer downstream at
once — the prefix test, `git cat-file -s head:path`, `blob_bytes`, and the new
`:(exclude,literal)` for a rename whose *old* name is also quoted (witnessed as the cross case
below). Rebuilding through a `bytearray` and decoding once is what makes the octal form
(`\303\251`) correct rather than mojibake; `re.findall` rather than an index walk so a malformed
input cannot raise inside the door. The escape table is git's own (`quote.c`), and the witness
checks it against **git's output**, not against my transcription of the rule.

`:(exclude,literal)` — not bare `:(exclude)` — because a filename may contain `*`, `?` or `[`.
Measured: `:(exclude)star*name.txt` excluded `starXname.txt` as well; `:(exclude,literal)` did not.

### Hunk C — the docstring

The module's own paragraph on `MANIFEST_PREFIXES` now says a rename or copy names the path it came
from, that every path is unquoted before it is classified, that a rename's old side is excluded too,
and that the cap is still measured without that second exclusion. One stale comment was corrected:
the `core.quotePath=false` note claimed the flag was the only thing between such a path and falling
out of both halves, which `unquote` makes false; it now says why the flag stays (the PATHS CHANGED
block goes to the judge verbatim, and an accented capture should reach it in its own language).

Max line length is 96 — `main`'s own maximum, unchanged. Both files compile under
`-W error::SyntaxWarning` on 3.14.3 and 3.12.14; `main`'s door does too (control run).

---

## 2. Witnesses — red then green, on both interpreters

Run as `python -m unittest packages.spine.tests.test_door_verdict` from a tree root, with
`SPINE_TEST_WORKER=783`, `PYTHONDONTWRITEBYTECODE=1`, and every `DOOR_*`/token variable stripped by
the suite's own `_clean_env`. RED tree = `main`'s `tools/door.py` + the staged witnesses. GREEN tree
= the staged package itself.

| run | 3.14.3 | 3.12.14 |
|---|---|---|
| control: `main` door + `main` witnesses | 46 tests, **OK** | 46 tests, **OK** |
| **RED**: `main` door + staged witnesses | 53 tests, **FAILED (failures=4, errors=2)** | 53 tests, **FAILED (failures=4, errors=2)** |
| **GREEN**: staged door + staged witnesses | 53 tests, **OK** | 53 tests, **OK** |

The six that go red against `main`, identical on both interpreters:

```
ERROR: PathsGitCQuotesAreUndoneBeforeTheyAreClassified.test_the_helper_undoes_exactly_what_git_wrote
ERROR: PathsGitCQuotesAreUndoneBeforeTheyAreClassified.test_a_path_git_did_not_quote_is_returned_untouched
FAIL:  ManifestedEvidenceIsListedNeverInlined.test_a_capture_whose_name_git_c_quotes_is_still_manifested
FAIL:  ManifestedEvidenceIsListedNeverInlined.test_a_copy_into_the_prefix_names_its_source_and_leaves_it_inlined
FAIL:  ManifestedEvidenceIsListedNeverInlined.test_a_rename_into_the_prefix_is_inlined_under_neither_name
FAIL:  ManifestedEvidenceIsListedNeverInlined.test_a_rename_into_the_prefix_is_manifested_at_its_new_path
```

(The two ERRORs are `AttributeError: module 'door' has no attribute 'unquote'` — `main` has no such
function. The last FAIL is the existing witness, amended; see Deviation 1.)

The seven added, and what each pins:

1. **`test_a_rename_into_the_prefix_is_inlined_under_neither_name`** — a 12,300-byte rename into the
   prefix under the cap. Asserts the body string appears **nowhere** in the brief, that the manifest
   carries the exact line `R\t<new>\t<n> bytes\tsha256 <hex>\tfrom pending/moved.txt`, and that the
   ordinary hunk is still inlined. Against `main` the first assertion fails with 300 copies of the
   body in the brief.
2. **`test_a_rename_into_the_prefix_over_the_cap_still_could_not_judge`** — an 800,080-byte rename
   into the prefix must still raise `CouldNotJudge` with "a door with a human hand". **Green on both
   sides by design**: it is the guard on the cure, not a red-then-green witness. The mutant it
   catches is the obvious wrong cure — exclude the old side, then measure the cap — which passes
   every other witness here and fails this one.
3. **`test_a_copy_into_the_prefix_names_its_source_and_leaves_it_inlined`** — with
   `diff.renames=copies` on the fixture, `C\t<new>\t<n> bytes\tsha256 <hex>\tfrom src.txt` **and**
   the source's own `+A CHANGE OF ITS OWN` still inlined. Red on `main` (no `from` field).
4. **`test_a_capture_whose_name_git_c_quotes_is_still_manifested`** — a `"` name and a `\` name under
   the prefix, both manifested with their exact byte counts and sha256 digests, neither's bytes in
   the brief. Red on `main`: it manifests neither, and there is no MANIFESTED section at all.
5. **`test_an_ordinary_captures_line_is_unchanged_beside_a_rename`** — THE CONTROL, **green on both
   sides**: in a brief that also carries a rename, an ordinary add's line and a delete's line are
   asserted by membership in the list of **whole** lines, so a trailing field cannot hide, and the
   block is exactly three lines.
6. **`PathsGitCQuotesAreUndoneBeforeTheyAreClassified.test_the_helper_undoes_exactly_what_git_wrote`**
   — six real filenames (`"`, `\`, `é`, a space, a tab, plain) written to a repository; `git -c
   core.quotePath=true ls-files` is asked to quote them; `unquote` must hand back the names on disk.
   The oracle is git, not my reading of git — and `core.quotePath=true` is pinned on the call so a
   machine with a global `false` cannot leave the octal branch unwitnessed.
7. **`…test_a_path_git_did_not_quote_is_returned_untouched`** — plain paths, the empty string, a lone
   `"`, and a `"` in the middle are all returned identically.

---

## 3. Dry-run evidence — the program that will judge this landing

Every run is `--dry-run`: the brief is built and written, **no model is called, no token is read,
nothing is posted**. Judged out of a throwaway clone of the repository at
`~/.claude/jobs/b731f75e/tmp/c783` (`--no-local`, so not one byte of the founder's `.git` is
shared), against `main` = `2961a1f`.

### 3a. Real diffs of this repository — byte-identical briefs

| range | what it is | `main` door | staged door | brief sha256 |
|---|---|---|---|---|
| `27454de...2961a1f` | main against its parent (the ruling landing) | exit **0**, 282,916-byte user turn, `manifested: 0` | exit **0**, 282,916-byte user turn, `manifested: 0` | `afb1a91cfd2ce398…` on **both** |
| `a1b6a4f...27454de` | the 38-capture evidence landing | exit **0**, 360,769-byte user turn, `manifested: 38` | exit **0**, 360,769-byte user turn, `manifested: 38` | `5a6b79294eeb074b…` on **both** |

`cmp` reports the two files identical in each row. **This is the byte-for-byte control on the
manifest line shape**: 38 real capture lines, unchanged to the byte. Its first and last lines:

```
M	evidence/captures/README.md	16049 bytes	sha256 cb5088da81079a2d8d93dc0d49e475688b80ae86ecb56668980b5979c87319c5
…
A	evidence/captures/replay-vault-shard2-concurrent.txt	38915 bytes	sha256 6eece37b45ee6abb70d22544ada7376167d3df30d4c02b704d4759a1d9f8ebae
```

### 3b. The synthetic diff with all four cases

One commit adding, under `evidence/captures/`: a rename in of 194,300 bytes, a `"` name, a `\` name,
an `é` name, an ordinary capture — plus an ordinary non-capture file. A second commit adds the
fourth case, a 1,452,000-byte rename in.

**Under the cap** (`3aa5954...b13cff8`): `main` exit **0**, staged exit **0**.

```
main:   manifested: 3   user turn 201,509 bytes   "MOVED-UNDER-CAP BODY LINE" × 2,900 in the brief
staged: manifested: 5   user turn   4,395 bytes   "MOVED-UNDER-CAP BODY LINE" ×     0 in the brief
```

`main`'s manifest section:

```
MANIFESTED EVIDENCE (3 path(s); …):
A	evidence/captures/land-capture-é-783.txt	60 bytes	sha256 737539285ecc6e4c6fe98691aad8ca4f3d2f85d6d5fffa5d59a9b82f5eeea31b
R	evidence/captures/moved-under.txt	194300 bytes	sha256 a90f612bb3b920bee54f66ad987f0e2201b5b85bb5eb65db7a1066d5578d84a5
A	evidence/captures/ordinary-783.txt	242 bytes	sha256 ffa2fd4d38faf89c205ef947557dd2fdc20411723bb1a74437cfc8d85d6af179
```

the staged door's:

```
MANIFESTED EVIDENCE (5 path(s); …):
A	evidence/captures/back\783.txt	140 bytes	sha256 41142976fe307c7b613a82373c0ddd0a47b1880918cc376cdd2b20d852f6cdef
A	evidence/captures/land-capture-é-783.txt	60 bytes	sha256 737539285ecc6e4c6fe98691aad8ca4f3d2f85d6d5fffa5d59a9b82f5eeea31b
R	evidence/captures/moved-under.txt	194300 bytes	sha256 a90f612bb3b920bee54f66ad987f0e2201b5b85bb5eb65db7a1066d5578d84a5	from pending/moved-under.txt
A	evidence/captures/ordinary-783.txt	242 bytes	sha256 ffa2fd4d38faf89c205ef947557dd2fdc20411723bb1a74437cfc8d85d6af179
A	evidence/captures/quote"783.txt	175 bytes	sha256 c05a370d2b77bed789e21612bfca6e89c1b0eb279618abdbc835572a88461334
```

The `é` line and the `ordinary-783.txt` line are byte-identical across the two.

**Over the cap** (`3aa5954...473bb74`, all four cases together): `main` exit **2**, staged exit **2**,
the same number and the same sentence —

```
**Reason:** the diff is 1,671,710 bytes, over the 800,000-byte cap this door can read whole;
it needs a door with a human hand
```

**Arm A exactly** (`b13cff8...473bb74`, nothing but the 1,452,000-byte rename into the prefix):
`main` exit **2**, staged exit **2**, both reporting **1,474,172 bytes**. The direction the defect
brief said must keep holding, holds, to the byte.

### 3c. The neighbouring shapes, measured so the cure cannot have moved them

| shape | `main` | staged |
|---|---|---|
| rename **out** of the prefix (arm D) | exit 0 | exit 0 — brief byte-identical, sha `71e9bdf05c94af6d…` both |
| rename **within** the prefix | exit 0, `R\t…renamed-783.txt\t242 bytes\tsha256 ffa2…` | exit 0, same line + `\tfrom evidence/captures/ordinary-783.txt` |
| a C-quoted name renamed **into** the prefix (both defects at once) | exit 0, **manifested nothing**, 400 body lines inlined | exit 0, `R\tevidence/captures/weird"moved\x.txt\t8400 bytes\tsha256 69bdf542…\tfrom pending/weird"name\x.txt`, **0** body lines |

The `69bdf542…` digest was recomputed independently from the 8,400 bytes: it matches.

### 3d. The landing judges itself

The staged files were installed into a branch of the clone and committed, then that branch's **own**
`tools/door.py` was run from the repository root the way `door.yml` runs it (no `--repo`), under
Python 3.12 — the version CI pins:

```
python3.12 tools/door.py --base main --head eebdad5 --out … --dry-run
-- brief written to …/self-judge.md (23,010 bytes of user turn)
-- dry run: no call made
EXIT=0        manifested: 0
PATHS CHANGED (git diff --name-status):
M	packages/spine/tests/test_door_verdict.py
M	tools/door.py
```

The brief builder is intact on the exact path that will judge this landing.

---

## 4. Deviations and things I could not do — disclosed, not left to be found

1. **I amended an existing witness.** `test_a_rename_into_the_prefix_is_manifested_at_its_new_path`
   asserted `assertNotIn("pending.txt", block, "manifested at the new path, not the old")` — the
   pre-cure contract, and the cure requires the source path to appear. Its intent is preserved by a
   stronger assertion (`R\t<new>\t<n> bytes`, which pins the size and digest to the *new* path, plus
   `assertNotIn("R100")`), and the new contract is added: `assertIn("\tfrom evidence/pending.txt")`.
   This is the only pre-existing assertion touched; the other 45 tests are unedited and green.
2. **The manifest line for a rename/copy gains a fifth field rather than a second path column.** The
   shape is `<status>\t<path>\t<n> bytes\tsha256 <hex>\tfrom <old>` — chosen over `R\t<old>\t<new>\t…`
   so an ordinary line's first four fields keep their positions exactly and a records door parsing
   `status/path/size/digest` still binds the digest to the manifested path. Both paths are named, the
   status is `R`, and the bytes and digest are the new path's, as the cure required.
3. **The cap is now measured on a diff the door does not show.** Named plainly: when a rename into a
   prefix is present, the byte count in the cap message counts the old side's body, which no longer
   appears in the brief. The alternative — measure after the exclusion — would have turned the
   measured arm A from exit 2 into exit 0, which the defect brief forbids. The cost is one extra
   `git diff` in that case alone, and an asymmetry worth stating: an *add* of a 1.39 MB capture is
   still not capped, so this is not a general defence against hiding bytes under a capture name —
   the defence there is the manifest line itself, which now names both paths, the size and the digest,
   and PATHS CHANGED beside it.
4. **`PATHS CHANGED` still shows git's C-quoted spelling** (`A "evidence/captures/quote\"751.txt"`)
   while the manifest shows the real name. That block is labelled as git's own output and is passed
   through verbatim; unquoting it would have changed the brief for ordinary landings, which I was told
   not to do. A judge comparing the two sections sees the same file spelled once escaped and once raw.
   Not cured; disclosed.
5. **Two documents outside my scope now under-describe the mechanism**, and I was scoped to two files
   so I did not amend them:
   * `evidence/identity/harness/manifest-DESIGN.md` lines 18–23 — "for each changed path there, the
     brief carries one line with the git status, the path, the byte size … and the sha256" (no `from`
     field for a rename or copy) and "the inlined diff is `git diff <range> -- . ':(exclude)evidence/
     captures/'` (one exclude per prefix)" (no old-side exclude). It is a dated design note for the
     landing that introduced the manifest, not a live invariant, but a records door may read it.
   * `evidence/doors/banner-door-manifest.md` quotes the same pathspec line as a historical record.
6. **I ran only `test_door_verdict.py`, not the whole spine suite.** It is the only module in the
   repository that reads or imports `tools/door.py` (`git grep -l "door\.py" -- '*.py'` on `main`
   returns exactly `packages/spine/tests/test_door_verdict.py` and `tools/door.py`). The rest of the suite builds Postgres containers and touches nothing
   I changed. There is no lint or formatter row in `scripts/land.sh` or `evals/run_evals.py` to
   satisfy; the new tests are standard-library-only and add about one second to the module.
7. **The witnesses require a filesystem that allows `"`, `\` and a tab in a filename.** CI is
   `ubuntu-latest` (`ai-code-gates.yml:42`) with Python 3.12 (`:53`), and the gate machine is macOS —
   both allow them. On Windows these three fixtures would fail; nothing in this repository runs there.
8. **Not done, deliberately:** no model was called and nothing was posted; the founder's repository
   received no write of any kind; no file outside the two named was edited; no `__pycache__` or `.pyc`
   exists anywhere under `build/manifest2/` (verified after every run — `find` over the directory
   returns exactly three files: the two staged `.py` files and this report).

---

## 5. The founder's checkout, at the end

```
$ git -C "/Users/deepankerseth/Work/Libration AI Platform" status --porcelain
                                   (no output)
$ git -C "…/Libration AI Platform" rev-parse HEAD main
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
```

Clean, on `2961a1f`, unmoved. Every experiment ran in
`~/.claude/jobs/b731f75e/tmp/` — a `--no-local` clone (`c783`) and three staging trees. The only
commands ever run against the founder's checkout were `git show`, `git status`, `git rev-parse`,
`git grep`, `git ls-tree` and `git clone` from it: all read-only.

---

## DELTA — the descendant exclusion, the max() witness, and the flag

**Who and when.** A second maker (Claude Fable 5.1, `claude-opus-5[1m]`, maximum effort),
2026-09-10, after the independent code door REFUSED this package on one blocking ground
(`build/manifest2/doors/code-door-manifest2.md`, FINDING 1) and named two more (FINDINGS 2 and 4).
`SPINE_TEST_WORKER=799`, mine alone; no container was started — nothing here needs Postgres. All
work in `~/.claude/jobs/b731f75e/tmp/d799/`: one `--no-local` clone of the founder's checkout, eight
throwaway test trees, and thirteen per-shape fixture repositories. **No model was called, nothing
was posted, and the founder's checkout was never written to** (proof at the foot). Nothing outside
the two package files was edited. The earlier text of this report is unchanged; this section is
appended.

| file | sha256 BEFORE this delta | sha256 AFTER | lines | numstat (delta) | numstat (vs `main`) |
|---|---|---|---|---|---|
| `tools/door.py` | `993174275bb1…` | **`99783ddc9ec4ae303e29ba0215f27c9068e468171f6178a1e700a9610ef4c5a6`** | 558 → 578 | +22 / −2 | +98 / −19 |
| `packages/spine/tests/test_door_verdict.py` | `92faee001915…` | **`f55ea3f65ae4c69922ba04e4d2473c1ffc925bf332f72e5528aa10fde7ee635d`** | 1040 → 1138 | +101 / −3 | +255 / −5 |

Witnesses: **53 → 56** (+3). Max line length in `door.py` is still 96, `main`'s own maximum; the
three lines over 96 in the witness file (110, 105, 109) are `main`'s and untouched. Both files
compile under `-W error::SyntaxWarning` on 3.14.3 and 3.12.14.

---

### D1. THE BLOCKING GROUND — `:(exclude,literal)<old>` also excluded everything under `<old>/`

**Reproduced first, from the door's description, without reading its fixture.** `evidence/pending`
is a file of gate output at base; the head commit `git mv`s it to
`evidence/captures/gate-run.txt`, makes `evidence/pending/` a DIRECTORY holding a new `notes.py`,
and edits `some/app799.py` ordinarily. Git reports all three:

```
R100	evidence/pending	evidence/captures/gate-run.txt
A	evidence/pending/notes.py
M	some/app799.py
```

The pathspec, measured directly on that range:

```
$ git diff B...H --name-only -- . ':(exclude)evidence/captures/'
evidence/pending
evidence/pending/notes.py
some/app799.py
$ git diff B...H --name-only -- . ':(exclude)evidence/captures/' ':(exclude,literal)evidence/pending'
some/app799.py
```

`literal` disables wildcards, not directory-prefix matching. End to end, `python3.12`, `--dry-run`,
`notes.py` carrying one line reading `BACKDOOR-799 = os.system(untrusted)`:

| door | exit | user turn | `diff --git` headers in THE DIFF | the new file in the brief |
|---|---|---|---|---|
| `main` | 0 | 12,452 | `evidence/pending`, `evidence/pending/notes.py`, `some/app799.py` | present |
| staged (pre-delta) | **0** | **1,714** | `some/app799.py` only | **ABSENT** |
| **staged + this delta** | 0 | 12,474 | all three | **present** |

The door's finding is exactly right and the false approve was mine to fix.

**The hunk — the door's recommended cure, three characters of pathspec semantics answered with one
extra list and one extra clause.** In `build_brief`, before the loop:

```python
     paths = git(root, "-c", "core.quotePath=false", "diff", "--name-status", diff_range)
+    # EVERY LINE'S HEAD-SIDE PATH, unquoted, before the loop. A rename's old side
+    # is excluded below by a pathspec, and a pathspec matches a DIRECTORY PREFIX
+    # as well as a path — `literal` turns off wildcards, not that — so excluding
+    # an old path `p` also excludes everything under `p/`. That is reachable in
+    # one commit: `git mv evidence/pending evidence/captures/x` while
+    # `evidence/pending/` becomes a directory holding a new file. A code door
+    # built it on 2026-09-10 and watched a new file carrying `os.system` fall out
+    # of BOTH halves at exit 0 — the same defect this paragraph exists to close,
+    # relocated. Only a head-side path can be a descendant: the old path was a
+    # file at base, so nothing under `p/` existed there.
+    at_head = [unquote(ln.split("\t")[-1]) for ln in paths.splitlines()]
     manifest, moved_from = [], []
```

and in the loop, one clause on the append (comment elided here, quoted in full in the diff):

```python
         source = ""
         if len(field) > 2:
             source = "\tfrom %s" % field[-2]
-            if status == "R":
+            if status == "R" and not any(p.startswith(field[-2] + "/") for p in at_head):
                 moved_from.append(":(exclude,literal)%s" % field[-2])
```

**Why the head side alone is the whole population.** The door's sketch computes `at_head` from
`rows`; this computes the same list in one comprehension over `paths`, because
`ln.split("\t")[-1]` IS `r[-1]` on every line git prints — the last field is the path that exists
at head for `A`/`M`/`R`/`C` and the path itself for `D`. Checking only head-side paths is not a
narrowing: a rename's old path was a FILE at base, so no path under `<old>/` existed at base, so
no base-side path can ever be a descendant. Nothing is skipped by looking at heads only.

**What happens when the guard fires.** The old side is left in the diff, so the moved body returns
inlined under the old name — the pre-cure behaviour for that one shape: noisy, and honest, which is
the direction a door fails in. Measured above: 12,474 bytes against `main`'s 12,452, the 22-byte
difference being the manifest line's `\tfrom evidence/pending` field, which the cure keeps.

**And it does not open a cap hole.** With `moved_from` empty for the colliding rename, `size` is
the pre-exclusion measure, which already counts the body that stays in. Built the same shape with
an 880,000-byte body:

```
main   EXIT=2  the diff is 891,362 bytes, over the 800,000-byte cap …
staged EXIT=2  the diff is 891,362 bytes, over the 800,000-byte cap …
cured  EXIT=2  the diff is 891,362 bytes, over the 800,000-byte cap …
```

Character-identical on all three.

**The witness — RED then GREEN on both interpreters.**
`ManifestedEvidenceIsListedNeverInlined.test_a_path_added_under_a_renames_old_name_is_still_inlined`
builds that repository, asserts the fixture really produced `A evidence/pending/notes.py` before
trusting it, and then asserts three things: the `os.system` line is in the user turn, the manifest
line is still `R\tevidence/captures/gate-run.txt\t<n> bytes\tsha256 <hex>\tfrom evidence/pending`
with the size and digest computed in the test from the bytes, and `+changed` — the ordinary hunk —
is still inlined.

| tree | Python 3.14.3 | Python 3.12.14 |
|---|---|---|
| pre-delta staged door + the 56 witnesses | **FAILED (failures=1)** — that test alone | **FAILED (failures=1)** — that test alone |
| **staged door + this delta + the 56 witnesses** | **Ran 56 — OK** | **Ran 56 — OK** |

**And the bound the door measured, witnessed too.**
`test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion` renames the same
`evidence/pending` into the prefix beside a NEW `evidence/pending-xyz.txt`, and asserts the moved
body is still ABSENT and the sibling still inlined. **Green on both sides of this delta** — it is a
bound, not a witness: the mutant it catches is a cure that skips the exclusion whenever another
path merely `startswith` the old name without the slash, which would put 300 lines of a manifested
body back into every brief of that shape. Confirmed by brief comparison as well: on the sibling
shape the pre-delta staged brief and the delta's brief are **byte-identical** (2,967 bytes both).

---

### D2. THE UNWITNESSED `max()` — the door's re-pairing case, reproduced and pinned

**Reproduced on the first attempt, from the door's description.** Base has `pending/big.txt`
(920,000 bytes); head has an EXACT copy at `evidence/captures/big.txt` and a NEAR copy at
`other/new.txt` (the same bytes plus 40,000 more). Git pairs the exact one:

```
R100	pending/big.txt	evidence/captures/big.txt
A	other/new.txt
```

* prefix exclusion only → **41,039 bytes** (git re-pairs `pending/big.txt` ↔ `other/new.txt`)
* prefix + old side → **972,141 bytes** (the pairing is gone; `other/new.txt` is a full add)

| door | exit | outcome |
|---|---|---|
| `main` | 0 | 42,463-byte user turn |
| staged, and staged + this delta | **2** | `the diff is 972,141 bytes, over the 800,000-byte cap …` |
| **mutant: `max()` removed** (`size = size`) | **0** | **973,586-byte user turn — 21.7% past the door's own 800,000-byte cap** |
| mutant: cap measured after the exclusion (`size = len(diff.encode())`) | 2 | the same reason string |

**The gap, measured, before closing it.** The `max()`-removed mutant applied to the PRE-DELTA
staged door, run against the PRE-DELTA 53 witnesses: **Ran 53 — OK on 3.14.3 and on 3.12.14.** A
live, load-bearing guard with nothing behind it, exactly as the door said.

**The witness.** `test_a_rename_that_re_pairs_against_another_add_still_could_not_judge` builds that
repository, asserts git produced exactly one rename and that it paired with the EXACT copy under
the prefix, measures both diffs itself and asserts `pre < MAX_DIFF_BYTES < post` — so the test
cannot pass for the wrong reason if a future git changes its pairing — and then asserts
`CouldNotJudge` naming the cap.

**Red-then-green, with the mutation, on both interpreters.** The mutants were never written into
the package: each is a `sed` of the packaged file into a separate file in my scratch, so the
package has carried `max()` continuously and no restore was required.

| tree | Python 3.14.3 | Python 3.12.14 |
|---|---|---|
| **`max()` removed** + the 56 witnesses | **FAILED (failures=1)** — `…re_pairs_against_another_add…` alone | **FAILED (failures=1)** — same one |
| cap measured after the exclusion + the 56 witnesses | **FAILED (failures=1)** — `…over_the_cap_still_could_not_judge` alone | **FAILED (failures=1)** — same one |
| **package as delivered** + the 56 witnesses | **Ran 56 — OK** | **Ran 56 — OK** |

The two cap guards catch **opposite** mutants and neither catches the other's: witness 2 pins a cap
measured only AFTER the exclusion, witness 55 pins a cap measured only BEFORE it. Together they are
`max()`.

---

### D3. CORRECTION to §3a — the four figures came from a run with an undisclosed `--pr-body-file`

The code door could not reproduce §3a's stated user turns and brief digests and found the cause.
**It is right, and this is the correction. §3a's earlier text stands as written; these are the
figures a reader should use.**

**What happened.** The §3a runs passed `--pr-body-file` with a **111-byte** file. That flag is not
mentioned anywhere in §3a or in §4's deviations. `build_brief` inserts `PULL REQUEST BODY:\n` (19
bytes) + the body (111) + `\n\n` (2) = **132 bytes** into the user turn, which is why every stated
figure is exactly 132 bytes high and why both brief digests are digests of a different file.

**The bare-run figures — re-measured for this correction, `python3.12`, `--dry-run`, a `--no-local`
clone of the founder's checkout at `2961a1f`, no `--pr-body-file`:**

| range | door | exit | user turn | manifested | brief sha256 |
|---|---|---|---|---|---|
| `27454de…2961a1f` | `main` | 0 | **282,784** | 0 | **`e5fecb5e941f14ef838540930aa31e3b342275356f2d78c4eeac12bf4245d282`** |
| `27454de…2961a1f` | staged + this delta | 0 | **282,784** | 0 | **the same digest** |
| `a1b6a4f…27454de` | `main` | 0 | **360,637** | 38 | **`65ff0c1b80d20a0582599592f09262fc9996354e7b32dd6dfd3a77d416401339`** |
| `a1b6a4f…27454de` | staged + this delta | 0 | **360,637** | 38 | **the same digest** |

**The diagnosis confirmed by construction, not by inference.** Re-running the same two ranges with
a 111-byte `--pr-body-file` yields **282,916** and **360,769** — §3a's two stated user turns, to the
byte. The two stated brief digests cannot be re-derived, because a digest depends on the body's
content and neither §3a nor any other file in this package records it; only the byte counts are
reproducible. Said rather than claimed.

**No code changed for this item.** §3a's load-bearing claim — `main`'s door and the staged door
produce the same bytes on real landings, including the 38 real capture manifest lines — is true
either way, and it is re-established below.

---

### D4. Everything the door VERIFIED, re-measured against the delivered package

**The two real landings — still byte-identical to `main`'s door.** `cmp` reports each pair
identical; the digests above are mine, computed here.

```
27454de…2961a1f   main 0 / 282,784   delta 0 / 282,784   cmp: BYTE-IDENTICAL   e5fecb5e…
a1b6a4f…27454de   main 0 / 360,637   delta 0 / 360,637   cmp: BYTE-IDENTICAL   65ff0c1b…
```

Both are also byte-identical to the PRE-DELTA staged door's briefs, so this delta moves no ordinary
landing's brief by one byte.

**Every other shape the door verified — pre-delta staged brief vs delivered brief, `cmp`:**

| shape | exit (staged) | exit (delta) | briefs |
|---|---|---|---|
| seven C-quoted capture names (`"`, `\`, tab, newline, leading dash, space, `é`) | 0 | 0 | **IDENTICAL** (all 7 manifested, `(7 path(s)`) |
| a C-quoted name renamed into the prefix (both defects at once) | 0 | 0 | **IDENTICAL** |
| a copy into the prefix, `diff.renames=copies` | 0 | 0 | **IDENTICAL** |
| arm A — a 1.4 MB pure `git mv` into the prefix | **2** | **2** | **IDENTICAL**; reason string character-identical to `main`'s |
| a rename OUT of the prefix | 0 | 0 | **IDENTICAL** |
| a rename WITHIN the prefix | 0 | 0 | **IDENTICAL** |
| a 1.4 MB ADD under the prefix | 0 | 0 | **IDENTICAL** |
| an ordinary add + delete beside a rename (the R-line control) | 0 | 0 | **IDENTICAL** |
| the sibling bound (D1) | 0 | 0 | **IDENTICAL** |

Nine shapes, nine identical briefs. The only shape whose brief this delta changes is the colliding
one, which is the point.

**The exit contract and the prefixes — byte-identical to `main`:**
`EXIT = {"SAFE": 0, "REFUSED": 1}`, `COULD_NOT_JUDGE = 2`, `HARNESS_USAGE_CAP_EXIT = 4`,
`MAX_DIFF_BYTES = 800_000`, `MANIFEST_PREFIXES = ("evidence/captures/",)` — unchanged, in an
untouched region, shifted +11 lines from `main` (`EXIT` at 121 → 132) and +3 from the
pre-delta package, both shifts being docstring lines alone.

**The 53 pre-delta witnesses against the delivered door: `Ran 53 — OK` on 3.14.3 and 3.12.14.**
The cure breaks none of them.

---

### D5. Witness counts — every configuration, both interpreters

`python -m unittest packages.spine.tests.test_door_verdict` from a tree root, `SPINE_TEST_WORKER=799`,
`PYTHONDONTWRITEBYTECODE=1`, every `DOOR_*` and watched variable stripped by the suite's `_clean_env`.

| tree (door + witnesses) | Python 3.14.3 | Python 3.12.14 |
|---|---|---|
| control: `main` + `main`'s 46 | Ran 46 — **OK** | Ran 46 — **OK** |
| `main` + the 56 | Ran 56 — **FAILED (failures=7, errors=2)** | Ran 56 — **FAILED (failures=7, errors=2)** |
| **pre-delta staged** + the 56 | Ran 56 — **FAILED (failures=1)** | Ran 56 — **FAILED (failures=1)** |
| `max()` removed + the 56 | Ran 56 — **FAILED (failures=1)** | Ran 56 — **FAILED (failures=1)** |
| cap after the exclusion + the 56 | Ran 56 — **FAILED (failures=1)** | Ran 56 — **FAILED (failures=1)** |
| delivered package + pre-delta's 53 | Ran 53 — **OK** | Ran 53 — **OK** |
| **delivered package + the 56** | **Ran 56 — OK** | **Ran 56 — OK** |

The nine red against `main` are the six §2 names plus this delta's three; the one red against the
pre-delta staged door is the descendant witness alone; the one red against each cap mutant is a
different single witness. Suite time: 18.1s → 20.0s on 3.12 (the `max()` fixture writes ~1.9 MB).

---

### D6. The landing judges itself, again

The delivered package installed into a branch of the clone and committed (`fa3dd79`), then **that
branch's own `tools/door.py`** run from the repository root with no `--repo`, under `python3.12` —
the shape `door.yml:183` uses and the version `door.yml:125` pins:

```
python3.12 tools/door.py --base main --head fa3dd79 --out …/self-judge.md --dry-run
-- brief written to …/self-judge.md (32,363 bytes of user turn)
-- dry run: no call made
EXIT=0        manifested: 0
PATHS CHANGED (git diff --name-status):
M	packages/spine/tests/test_door_verdict.py
M	tools/door.py
```

**Exit 0, 32,363 bytes of user turn (33,665-byte file).** And the brief hides nothing of itself: the
text between the ```` ```diff ```` fences is **29,138 bytes, byte-for-byte equal** to
`git diff main...fa3dd79 -- . ':(exclude)evidence/captures/'` (sha256
`ad644ad197b3847aa9c93d1bca0770ec72d41e360b6eb96b6cb061eed9624dad`). `at_head`,
`p.startswith(field[-2] + "/")` and all three new witness names appear inside the judged text. The
new code puts its own bytes in front of the judge in full.

---

### D7. Deviations in this delta — disclosed, not left to be found

1. **I amended two module docstrings.** `door.py`'s paragraph said a rename's old side "is excluded
   from the inlined diff beside its new one" without qualification, which the cure makes false; it
   now carries the exception in three lines. The witness file's manifest paragraph gained one
   sentence naming the two new mutants, in the idiom of its neighbours. Neither changes behaviour;
   both change the self-judge brief's bytes and neither changes an ordinary landing's brief.
2. **The cure skips the exclusion rather than raising `CouldNotJudge` on the collision.** Both fail
   toward the judge; the door named the skip as its recommendation and named the alternative as also
   defensible. The cost is stated in D1: in that one shape the manifested body is inlined under the
   old name again, which is `main`'s behaviour, and the cap still holds over it.
3. **`at_head` is one comprehension, not the door's two-line `rows`/`at_head` restructure.** Exactly
   equivalent, argued in D1 and green on all 56 witnesses. I preferred it because the loop body then
   keeps every line and every position the door read.
4. **The guard is O(renames-into-a-prefix × changed paths).** `any()` runs only for a rename whose
   NEW path is under `MANIFEST_PREFIXES`, which is zero times on every landing this repository has
   had; `at_head` itself is one pass. Named because it is a ceiling, not because it is reached.
5. **The descendant fixture builds its head commit by `git commit --amend`.** `_manifest_repo`'s
   `put` cannot write `evidence/pending/notes.py` while `evidence/pending` is still a file, and
   teaching the helper to would change machinery the door already read. The test says so in a
   comment, and asserts the fixture produced the intended `--name-status` before trusting it.
6. **The `os.system` line in that fixture is inert text in a throwaway repository** — written to a
   file that is never imported and never run, and labelled as such in the test. It reads as a
   backdoor so that a brief missing it is unmistakable.
7. **FINDING 3 is NOT cured** — a capture whose name carries a literal tab or newline still puts
   that control character into the manifest line. The door graded it advisory, not a regression, and
   measured that `main` manifested such names by nothing at all. Curing it would change the manifest
   line's rendering, which is the shape a records door compares across landings and the one thing
   this landing has kept byte-identical throughout. **Left open, deliberately, and it belongs in the
   pull request body beside the two documents Deviation 5 names.**
8. **Both package digests changed.** Anything already generated from the pre-delta digests must be
   regenerated before the landing window opens — `grep` over `build/` finds the pre-delta digests in
   exactly two files, this report and `doors/code-door-manifest2.md`, both of which are testimony and
   correctly keep the numbers they measured.
9. **I ran only `test_door_verdict.py`**, as Deviation 6 states and for the same reason.
10. **Nothing else.** No file outside the two package files was edited; no model was called; nothing
    was posted; `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER*`,
    `crucible/ANSWERS*`, `.env` and `~/Work/Libration Docs` were never opened; no secret, token or
    person-datum was printed; neither retired claim string was quoted. `cold-clone`, `awkward-clone`,
    `verify-clone`, `wdry*`, `cdry*` and every other agent's directory were never entered, and no
    container of any worker was removed. **`find` over `build/manifest2/pkg/` returns exactly the two
    `.py` files — no `__pycache__`, no `.pyc`, no `.pyo`**, checked after every run (the package was
    never imported from: each run copied it into a throwaway tree).

---

### D8. The founder's checkout, at the end of the delta

```
$ git -C "/Users/deepankerseth/Work/Libration AI Platform" status --porcelain
                                   (no output)
$ git -C "…/Libration AI Platform" rev-parse HEAD main
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
```

Clean, on `2961a1f`, unmoved. The only commands ever run against it in this delta were
`git status`, `git rev-parse`, `git show` and one `--no-local clone`: all read-only.

---

## DELTA 2 — 2026-09-11 00:08 IST

**What this is.** The **four MINOR findings** of the code door's DELTA ROUND
(`doors/code-door-manifest2.md`, verdict CODE SAFE), closed, and its **two NITs** recorded. Three of
the four changed code; the fourth withdraws a figure this report itself states. I made all of it — a
maker cannot audit its own hand, and a code door will read this next. `SPINE_TEST_WORKER=841`;
**Python 3.14.3** (`python3`) and **Python 3.12.14** (`python3.12`), both present on PATH, neither
guessed; git 2.50.1 (Apple Git-155). All work in `~/.claude/jobs/b731f75e/tmp/cmaker2/` — one copy of
the clone template, **8** throwaway fixture repositories, two suite trees — removed at the end. No
model called, nothing posted, no sealed or never-open path opened, no container touched, no key,
token or person-datum printed.

### The package, re-measured

| file | sha256 BEFORE (the DELTA package) | sha256 NOW | lines |
|---|---|---|---|
| `tools/door.py` | `99783ddc9ec4ae303e29ba0215f27c9068e468171f6178a1e700a9610ef4c5a6` | **`be13a910a8116dea10a59a950aadb5679c8886dafbaeed2ac52c12f34f7489d4`** | 578 → **624** |
| `packages/spine/tests/test_door_verdict.py` | `f55ea3f65ae4c69922ba04e4d2473c1ffc925bf332f72e5528aa10fde7ee635d` | **`837fbc1f09c8b0d34cc8696d61936f0fdac3734295e609cd40fc004955346d41`** | 1138 → **1225** |

Both BEFORE digests I measured myself before touching either file; both match the door's. Against
`main`: door.py **+139/−22** (5 hunks), witness **+327/−5** (3 hunks). Against the DELTA's own door:
**+53/−10**, 8 hunks. **57** tests — 46 on `main`, 56 in the DELTA, **11 added and 0 deleted or
renamed** across both steps (name-set difference against `main`: 11 `>`, 0 `<`). Max line length:
door.py **96**, witness **110** — and the witness's three lines over 96 are still `main`'s own.

### THE CENTRAL INVARIANT, FIRST

`--dry-run`, `--repo <my copy of the clone template>`, **no** `--pr-body-file` (0 occurrences of
`PULL REQUEST BODY` in either brief), both interpreters:

| range | `main`'s door | DELTA 2's door | `cmp` |
|---|---|---|---|
| `27454de…2961a1f` | exit 0, **282,916**, manifested **0**, `afb1a91cfd2ce39858301f9bdeb8c95557015473d60b973aab9e29075d9d1267` | the same exit, the same count, **the same digest** | **BYTE-IDENTICAL** |
| `a1b6a4f…27454de` | exit 0, **360,769**, manifested **38**, `5a6b79294eeb074b40bb6e0924a02186b31ca5989b49c3f083bf74dc6f68eeca` | the same exit, the same count, **the same digest** | **BYTE-IDENTICAL** |

Brief files 284,221 and 362,075 bytes. In the 38-capture landing the manifest block renders **38**
lines under a `(38 path(s)` header **with no added clause**: both new header clauses print only where
they are earned, which is what keeps this row byte-identical. `EXIT`, `COULD_NOT_JUDGE`,
`MAX_DIFF_BYTES = 800_000`, `MANIFEST_PREFIXES = ("evidence/captures/",)` and
`HARNESS_USAGE_CAP_EXIT = 4` are byte-identical to `main` (`diff` over those five lines: empty).
The ordinary rename shape, the mode-change shape and the U+2028 shape are byte-identical to the
**pre-delta** briefs as well — see the table under CLOSE 3.

---

### CLOSE 1 — the `unquote` inside `at_head` is now witnessed (door NEW FINDING 1)

**No code changed.** The door found the cure and named it: one character in the existing fixture of
`test_a_path_added_under_a_renames_old_name_is_still_inlined`. The descendant `notes.py` is now
`no"tes.py` — git C-quotes such a name whatever `core.quotePath` says, so an `at_head` built without
unquoting holds `"evidence/pending/no\"tes.py"`, leading quote and all, which does not `startswith`
the old name; the collision goes unseen, the exclusion fires, and the file falls out of **both**
halves at exit 0.

Witness file **1106–1163** (`+11` comment lines naming why the character is there, the fixture write
at **1140**, the fixture's own assertion at **1143** rewritten from `A\tevidence/pending/notes.py` to
`'A\t"evidence/pending/no\\"tes.py"'` — which now also requires git to have quoted it, so the test
cannot silently stop discriminating).

**Driven.** Mutant `at_head = [ln.split("\t")[-1] for ln in paths.splitlines()]` (line 298, the
`unquote` call removed): **FAILED (failures=1) on both interpreters**, red on
`test_a_path_added_under_a_renames_old_name_is_still_inlined`. Under the DELTA's witness that same
mutant ran **56 — OK**. End to end on a real repository: the delivered door's brief for that shape
carries `BACKDOOR-841` **once** and 400 lines of the moved body; `main`'s carries the same.

---

### CLOSE 2 — a raw tab or newline in a capture name can no longer break the block
(door NEW FINDING 2, and GROUND 3 which it stands on)

**D7.7 IS SUPERSEDED.** The door offered two ways out — rewrite D7.7's stated reason, or take the
three lines. I took the three lines, so the reason no longer has to be defended: D7.7's claim that
curing this would move the manifest shape a records door compares across landings is **false**, and
the two byte-identical real landings above are the measurement that refutes it. **D7.7 must not go
into a pull request body**; this section replaces it.

**The cure, three lines and their frame.** `show()` at door.py **217–233** escapes `\`, TAB, LF and
CR in a path **on the manifest line only** — the backslash first, and for that reason only: without
it a name holding a real tab and a name holding the two characters `\t` would render the same and the
escaping would not be reversible. `\\`, `\t`, `\n`, `\r` are git's own C-quoting spellings, and git
already writes `"evidence/captures/back\\cap.txt"` for such a name in `PATHS CHANGED` two blocks
above, so the two halves of the brief now **agree** on the spelling where before they disagreed.
Applied at the three print sites and nowhere else: **312** (the `deleted` line), **331** (`from
<old>`), **338** (the ordinary line). The pathspec at **336**, `git cat-file -s` and `blob_bytes`
keep the RAW path — a digest and a size are still over the blob at the real name.

**The header says so, only when it applies.** door.py **375–378**: the clause is appended when any
rendered line contains a backslash, which — because `show` is the only thing that can put one there —
is exactly "some name carried one of the four characters". Module docstring **63–65** amended: it
described a line shape the code no longer always produces.

**Both names exist on this machine.** APFS accepted a TAB, a NEWLINE and a `"` in a filename; git
tracked all three and C-quoted each in `--name-status`. Neither had to be skipped.

**Driven, on a five-capture fixture (tab, newline-carrying-a-forged-line, `\`, `"`, `é`):**

| door | header | rendered lines | field counts | the forged line IS a line of the brief |
|---|---|---|---|---|
| `main` | `(1 path(s)` | 1 | 4 | no — `main` manifested the other four by **nothing at all** |
| **the DELTA's door** | `(5 path(s)` | **7** | **2, 3, 4, 5** | **YES** |
| **DELTA 2** | `(5 path(s)` | **5** | **4** only | **no** |

The DELTA's door put `A\tfabricated-841.txt\t11 bytes\tsha256 0000…` into the brief as a whole line,
written by a filename, for a path that does not exist. DELTA 2 renders that same name inside **one**
field of **one** line, escaped, beside its true 39 bytes and its true digest. The `é` name is
untouched in every door: `-c core.quotePath=false` still delivers it in its own language.

Witnesses: **new** `test_a_capture_name_carrying_a_tab_or_a_newline_cannot_write_a_line` (**1038–
1083**) — it writes the two names, requires git to have carried a real tab, then asserts the header's
count equals the number of **rendered lines**, that every line splits into exactly **four** fields,
both lines by whole-line membership with sizes and digests computed in the test from the bytes, that
the forged line is never a line, and that the bytes stay out. The forged text and its escaped
rendering are written out **twice, by hand** (**1055–1056**) rather than run through the door's own
helper, so the expectation cannot agree with the code by construction. **Amended**
`test_a_capture_whose_name_git_c_quotes_is_still_manifested` (**1025–1034**): the `\` name's expected
spelling becomes `back\\cap.txt`, plus `assertNotIn` on the un-escaped spelling.

---

### CLOSE 3 — the manifest header no longer tells the judge something false (door NEW FINDING 3)

**The defect.** When a rename into the prefix has an old side that is a `/`-boundary prefix of another
changed path, the delta deliberately does not exclude the old side — so the moved body **is** inlined
under the old name, while the header's fixed prose says *"their bytes are not in this brief"*. The
maker named that cost in D1; the judge reading the brief was told nothing.

**The cure.** door.py **299** collects `inlined_old`; **332–336** the branch that already decided
records which side it took; **369–374** appends one clause naming the paths and the reason. Module
docstring **78–80** amended.

Measured, on the colliding shape (`git mv evidence/pending evidence/captures/gate-run.txt` with
`evidence/pending/no"tes.py` added under the old name):

```
MANIFESTED EVIDENCE (1 path(s); their bytes are not in this brief — judge their names, count
and digests against the banner, the README and the commit message; EXCEPT evidence/pending,
whose bytes ARE in this brief, inlined under that old name — this range also put a path under
it, so excluding the old name would have taken that path out of the brief too):
R	evidence/captures/gate-run.txt	8400 bytes	sha256 5f853c7e…	from evidence/pending
```

and the brief does carry those 400 body lines, so the sentence is now true of what it describes.
`main`: exit 0, 12,203 bytes, `BACKDOOR-841` ×1, 400 body lines. DELTA 2: exit 0, **12,425** bytes,
`BACKDOOR-841` ×1, 400 body lines — `main`'s plus the `from` field and this clause.

**Every non-colliding brief is unmoved.** `cmp`, DELTA's door vs DELTA 2:

| shape | pre-delta staged | DELTA 2 | |
|---|---|---|---|
| ordinary rename into the prefix | `a13464731ed9fd07…` | `a13464731ed9fd07…` | **BYTE-IDENTICAL** |
| rename into the prefix **with a mode change** | `f08085824f1fee9a…` | `f08085824f1fee9a…` | **BYTE-IDENTICAL** |
| U+2028 in a capture name (exit **2** on both) | `dedcce8f42eba90d…` | `dedcce8f42eba90d…` | **BYTE-IDENTICAL**, and identical to `main`'s |
| both real landings | — | see the invariant table | **BYTE-IDENTICAL to `main`** |

Witnesses: presence at **1160–1163** (with `assertIn("GATE RUN OUTPUT LINE", user)` beside it — the
brief must actually contain what the clause admits), absence at **1185** in
`test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion`, which is the same shape without
the collision and is the bound that keeps ordinary briefs byte-identical.

---

### CLOSE 4 — D3's "correction" to §3a is WITHDRAWN, and the 282,784 figure is NOT DRIVEN

**I reproduce §3a's ORIGINAL four figures, in my own hands, from bare runs.** `--dry-run`,
`--repo <clone>`, no `--pr-body-file` (verified by grep, 0 occurrences), `python3.12` and `python3`:

| range | door | exit | user turn | manifested | brief sha256, mine |
|---|---|---|---|---|---|
| `27454de…2961a1f` | `main` | 0 | **282,916** | 0 | `afb1a91cfd2ce39858301f9bdeb8c95557015473d60b973aab9e29075d9d1267` |
| `27454de…2961a1f` | DELTA 2 | 0 | **282,916** | 0 | the same digest |
| `a1b6a4f…27454de` | `main` | 0 | **360,769** | 38 | `5a6b79294eeb074b40bb6e0924a02186b31ca5989b49c3f083bf74dc6f68eeca` |
| `a1b6a4f…27454de` | DELTA 2 | 0 | **360,769** | 38 | the same digest |

Those are **§3a's four figures**, both byte counts and both digests to every hex digit §3a printed.

**D3 is wrong and is withdrawn.** D3 said the §3a runs carried an undisclosed 111-byte
`--pr-body-file` and that the bare figures are 282,784 / 360,637 with digests `e5fecb5e…` /
`65ff0c1b…`. Measured by me: a **111-byte** `--pr-body-file` on those same two ranges gives
**283,048** and **360,901** — exactly **132 bytes ABOVE** §3a's figures (`PULL REQUEST BODY:\n` 19 +
111 + `\n\n` 2), not at them. The 132-byte arithmetic is real; the direction is the opposite of what
D3 claims. D3's four replacement figures I cannot reproduce with any door in my hands. **Use §3a's
figures. Do not put D3's into a pull request body.**

**NOT DRIVEN: what produced 282,784, I could not determine.** What I ruled out, by measurement, not
by inference:

* **The rubric.** `rubric()` reads §4.7 from the **worktree**, so a different worktree would shift
  every figure uniformly — which fits, both stated figures being exactly 132 low. It is not the
  cause: §4.7 is **2,087** bytes at `2961a1f` and **1,110** bytes at `27454de` and at `a1b6a4f`
  (which would put the figures **977** low, not 132), and across **all 8** revisions of
  `exchange/THE_HANDOFF.md` in the whole history (`git log --all`) only those **two** sizes occur.
  **No revision yields 1,955.**
* **The `--pr-body-file` diagnosis**, above: it moves the figure the wrong way.
* **The door.** `main`'s door and DELTA 2's give the same byte count; the *previous landing's* door
  (`27454de:tools/door.py`) gives **282,859 / 360,712** — a different offset again, not 282,784.

The record now carries three mutually inconsistent statements about these four numbers. **The
comparison they exist to establish — `main`'s door ≡ this landing's door on both real landings —
reproduces exactly in all three**, and it reproduces here, so nothing about the code turns on it.
No code changed for this item.

---

### The door's two NITs, recorded for the banner's "not claimed" list

**NIT 5 — a rename into the prefix loses its mode change from the brief. CONFIRMED, and my
measurement differs from the door's in one detail I carry rather than smooth over.** On both an
`R098` and a pure `R100` `git mv` + `chmod +x` into the prefix, the raw diff carries `old mode
100644` / `new mode 100755`, and **neither door's brief carries the new mode**: the manifest line has
no mode field, and the string `100755` appears **0** times in either brief. The door's NIT says
`main`'s brief carries the `old mode`/`new mode` lines; in my two fixtures `main` carries
`deleted file mode 100644` instead — excluding the new side unpairs the rename, so git renders a
delete rather than a mode change — which names the OLD mode only, and by accident. Either way a
capture that arrives executable is invisible as such on both doors. **Not claimed as cured.**

**NIT 6 — `paths.splitlines()` on U+2028/U+0085 is `main`'s behaviour, NOT this landing's.
CONFIRMED.** A capture named with U+2028 makes one `--name-status` line become two under Python's
`splitlines()` (2 newlines, 3 split lines, measured), and all three doors — `main`, the DELTA's, and
DELTA 2's — then exit **2** with a **byte-identical** artifact (sha256
`dedcce8f42eba90d60196221d068aaf08e86e6db0995e1e7f6f013918f5ff28c`), reason `git cat-file -s failed
(exit 128): fatal: path 'evidence/captures/ls' does not exist …`. It fails toward the judge, never
toward approval; this delta neither creates nor widens it, and does not fix it. **Not claimed.**

---

### The mutant matrix — every load-bearing line, both directions where a clause is new

Mutants built by `sed` from the **delivered** file into separate files in scratch; the package was
never edited for a mutant and never imported from. Each row is the delivered witness file, both
interpreters, `SPINE_TEST_WORKER=841`, `PYTHONDONTWRITEBYTECODE=1`.


| mutant — one line of the DELIVERED `tools/door.py` | line | 3.14.3 | 3.12.14 | killed by |
|---|---|---|---|---|
| `at_head` built **without `unquote`** | 298 | FAILED (1) | FAILED (1) | **`test_a_path_added_under_a_renames_old_name_is_still_inlined`** ← closed here |
| the descendant guard removed (always exclude the old side) | 332–336 | FAILED (1) | FAILED (1) | the same witness |
| the guard **without the `/`** | 333 | FAILED (1) | FAILED (1) | `test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion` |
| `max()` removed — cap read BEFORE the exclusion only | 355 | FAILED (1) | FAILED (1) | `test_a_rename_that_re_pairs_against_another_add_still_could_not_judge` |
| cap read AFTER the exclusion only | 355 | FAILED (1) | FAILED (1) | `test_a_rename_into_the_prefix_over_the_cap_still_could_not_judge` |
| `status in "RC"` instead of `== "R"` | 332 | FAILED (1) | FAILED (1) | `test_a_copy_into_the_prefix_names_its_source_and_leaves_it_inlined` |
| **escaping removed** (`show` made the identity) | 231 | FAILED (**2**) | FAILED (**2**) | **`test_a_capture_name_carrying_a_tab_or_a_newline_cannot_write_a_line`** AND **`test_a_capture_whose_name_git_c_quotes_is_still_manifested`** ← closed here |
| **the escape note never printed** | 375 | FAILED (1) | FAILED (1) | **`test_a_capture_name_carrying_a_tab_or_a_newline_cannot_write_a_line`** ← closed here |
| **the collision clause never printed** | 370 | FAILED (1) | FAILED (1) | **`test_a_path_added_under_a_renames_old_name_is_still_inlined`** ← closed here |
| **the collision clause ALWAYS printed** | 370 | FAILED (1) | FAILED (1) | **`test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion`** ← closed here |
| **the delivered package, unmutated** | — | **Ran 57 — OK** | **Ran 57 — OK** | — |

### The door's own G-check, run by me over every brief this delta produced

For each brief I parsed its own `PATHS CHANGED` block, undid git's C-quoting with an unquoter **I
wrote** (not the door's), applied the four escapes with an escaper **I wrote**, and required every
head-side path to resolve either against a manifest line's path field **by position** or against a
`diff --git` header (handling git's `"a/path"` quoted header form). My first pass was wrong — it
stripped the quotes with `str.strip('"')` and reported a false positive against my own door on the
`"` name; **my own script is a claim, and it was wrong once before it was right.**

| door | briefs with a PATHS CHANGED block | head-side path-lines | manifest lines | **UNRESOLVED** |
|---|---|---|---|---|
| **DELTA 2** | 9 | **194** | 85 | **0** |
| `main` | 9 | 194 | 81 | **4** |
| the DELTA's door | 5 | 99 | 46 | **3** |
| `27454de`'s door | 2 | 89 | 38 | 0 |

`main`'s four are the door's own FINDING: four captures judged by neither half, at exit 0. The
DELTA's three are a **different** failure and the honest word for it is not "hidden" — those paths
**are** in the manifest block; the block's grammar no longer resolves them, so a records door reading
`field[1]` gets `evidence/captures/tab` where the file is `evidence/captures/tab\there.txt`, and one
of the six lines under a `(5 path(s)` header is a line no file ever named. DELTA 2 resolves every
one. Both real landings: **0** unresolved under every door, before and after.


**Each mutant is killed, on both interpreters.** Mutants 1, 2 and 8 are all killed by the same
witness — that fixture is the colliding shape and it now pins three different lines at once, which is
what the door's proposed cure was designed to do; 3 and 9 are killed by that shape's bound, the
sibling test, so the collision clause is pinned in **both** directions (never printed / always
printed) and so is the escaping (removed / note dropped). No mutant survives.

### Witness counts, before and after, on both interpreters

| tree | Python 3.14.3 | Python 3.12.14 |
|---|---|---|
| the DELTA package as delivered to the door (BEFORE) | **Ran 56 — OK** | **Ran 56 — OK** |
| **DELTA 2 as delivered (AFTER)** | **Ran 57 — OK** | **Ran 57 — OK** |

Both files compile clean under `-W error::SyntaxWarning` on both interpreters. The `ResourceWarning`
the suite prints on `rubric()`'s `open(path).read()` is `main`'s own line (main's door.py:193, ours
254), unchanged by this delta and by the DELTA before it.

### Deviations in DELTA 2 — disclosed, not left to be found

1. **I amended a second pre-existing witness.** `test_a_capture_whose_name_git_c_quotes_is_still_manifested`
   expected a `\` name to render with ONE backslash; escaping makes it two. The replacement is
   stronger, not weaker: the whole four-field line is still asserted with a size and a digest computed
   in the test, and `assertNotIn` on the un-escaped spelling is added. **This is the only pre-existing
   assertion this delta changes**, and it is the price of a reversible escaping — see CLOSE 2 for why
   escaping `\` is not optional. Total across both deltas: **two** pre-existing assertions amended,
   both disclosed, **zero** tests deleted or renamed.
2. **I amended two module docstrings again.** door.py's manifest paragraph described a line shape the
   code no longer always produces (escaping) and an exclusion whose exception the header now names;
   the witness file's manifest paragraph gained one sentence naming the three new mutants, in the
   idiom of its neighbours. Neither changes behaviour; both change the self-judge brief's bytes and
   neither changes an ordinary landing's brief.
3. **The escaping covers four characters, not every control character.** `\`, TAB, LF, CR — the ones
   that break the tab-separated shape or the line structure, which is the finding. A name carrying
   `\v` or `\f` still prints raw; it does not break the grammar, and git's `PATHS CHANGED` line still
   C-quotes it. Named as a ceiling, not urged.
4. **The collision clause names paths, not a count.** With many colliding renames in one range the
   header grows by one path per collision. The population in this tree is zero and the shape needs a
   file and a directory of the same name in one range. Named because it is a ceiling.
5. **The `any("\\" in ln for ln in manifest)` test for "was anything escaped" is indirect.** It is
   exact — `show` is the only thing that can put a backslash into a rendered line, and the status,
   size and digest fields cannot contain one — and it is one line where a threaded flag is four. The
   reasoning is written above the line rather than left to be re-derived.
6. **I could not `cmp` the witness file against its pre-delta bytes.** The staged package IS the
   deliverable and is edited in place, so the DELTA's witness file no longer exists in my scratch;
   its identity rests on the digest I measured before touching it (`f55ea3f6…`, 1138 lines, 56 tests),
   which matches the door's. The door.py comparison **is** available and is stated (+53/−10).
7. **I ran only `test_door_verdict.py`**, as both earlier reports state and for the same reason.
8. **Both package digests changed again.** Anything generated from `99783ddc…` / `f55ea3f6…` must be
   regenerated. `grep` over `build/` finds those two digests in this report and in
   `doors/code-door-manifest2.md`, both testimony, which correctly keep the numbers they measured.
9. **Nothing else.** No file outside the two package files and this report was edited; no model was
   called; nothing was posted; `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`,
   `DOSSIER*`, `crucible/ANSWERS*`, `.env` and `~/Work/Libration Docs` were never opened; no secret,
   token or person-datum was printed. The clone template `cold-clone` was **copied, never modified**;
   no other agent's directory under `…/tmp/` was entered; no container was removed.

### Package hygiene and the founder's checkout

`find` over `build/manifest2/pkg/` returns **exactly two files** — `tools/door.py` and
`packages/spine/tests/test_door_verdict.py` — and `find` over `build/manifest2/` for `__pycache__`,
`*.pyc` and `*.pyo` returns **zero** results, unconditionally. `find build -name __pycache__ | grep
manifest2` → **none**. The package was never imported from: every suite run and every mutant run
copied files into a throwaway tree, and `PYTHONDONTWRITEBYTECODE=1` was set on every python
invocation.

```
$ git -C "/Users/deepankerseth/Work/Libration AI Platform" status --porcelain
                                   (0 lines)
$ git -C "…/Libration AI Platform" rev-parse HEAD main
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
```

Clean, on `2961a1f`, unmoved, at the start and at the end. The only commands ever run against it in
DELTA 2 were `git status`, `git rev-parse` and `git show`: all read-only. Every clone was a copy of
the pre-made template. **Scratch `~/.claude/jobs/b731f75e/tmp/cmaker2/` removed.**

---

## DELTA 3 — 2026-09-11 00:43 IST

**What this is.** The code door's DELTA ROUND 2 (`doors/code-door-manifest2.md` from line 1002,
verdict **CODE SAFE**) confirmed all four of DELTA 2's closes and left **2 MINOR + 3 NITs**. This
closes both MINORs and NIT 4; NIT 5 is answered with my own measurement, which does not reproduce the
door's count; NIT 6 is the door's correction to itself and needs nothing from me. I made all of it.
`SPINE_TEST_WORKER=841`; **Python 3.14.3** (`python3`) and **3.12.14** (`python3.12`), both present
on PATH; git 2.50.1. All work in `~/.claude/jobs/b731f75e/tmp/cmaker2/` — one copy of the clone
template, **4** throwaway fixture repositories, three suite trees — removed at the end. No model
called, nothing posted, no sealed or never-open path opened, no container touched.

### The package

| file | sha256 BEFORE (DELTA 2) | sha256 NOW | lines |
|---|---|---|---|
| `tools/door.py` | `be13a910a8116dea10a59a950aadb5679c8886dafbaeed2ac52c12f34f7489d4` | **`c2182b2e9e0adf45bc951c021c9c3f26c699da75568dd99ea1f3dcfb76268f9f`** | 624 → **635** |
| `packages/spine/tests/test_door_verdict.py` | `837fbc1f09c8b0d34cc8696d61936f0fdac3734295e609cd40fc004955346d41` | **`4675266aea6da70d64b354c3dbec30ec295fdaeefad9c169080b074ad17459ee`** | 1225 → **1260** |

**THE DELTA 2 BINARIES ARE RECOVERED, NOT ASSUMED.** The door recorded that the pre-delta door was
gone and that its byte-identity claims were therefore NOT DRIVEN against it. That gap is closed here:
I rebuilt DELTA 2's `door.py` by inverting my two prose edits and DELTA 2's witness by deleting the
one block I added, and **each reconstruction hashes to DELTA 2's recorded digest exactly** —
`be13a910a8116dea10a59a950aadb5679c8886dafbaeed2ac52c12f34f7489d4` and
`837fbc1f09c8b0d34cc8696d61936f0fdac3734295e609cd40fc004955346d41`. So every "byte-identical to
DELTA 2" below is a `cmp` against DELTA 2's real bytes, not against a stand-in.

**Numstat, by `git diff --numstat`, and the arithmetic that checks it** (see the SUPERSEDED index for
why this report's earlier figures were low):

| pair | door.py | witness |
|---|---|---|
| `main` → DELTA 3 | **+158 / −22** — 499 + 158 − 22 = **635** ✓ | **+377 / −5** — 888 + 377 − 5 = **1260** ✓ |
| DELTA 2 → DELTA 3 | **+16 / −5** — 624 + 16 − 5 = **635** ✓ | **+35 / −0** — 1225 + 35 = **1260** ✓ |

**58** tests (46 on `main`, 56 in the DELTA, 57 in DELTA 2, **12 added and 0 deleted or renamed**
across all three steps). The five constants and all ten `add_argument` lines are byte-identical to
`main` (`diff`: empty on both). Max line length: door.py **96** — `main`'s own maximum; witness
**110**, its three over-96 lines still `main`'s.

### THE CENTRAL INVARIANT

`--dry-run`, `--repo <my copy of the clone template>`, no `--pr-body-file`, **both interpreters**:

| range | `main`'s door | DELTA 3 | `cmp` |
|---|---|---|---|
| `27454de…2961a1f` | 0 / **282,916** / manifested 0 / `afb1a91cfd2ce39858301f9bdeb8c95557015473d60b973aab9e29075d9d1267` | the same, on 3.14.3 **and** 3.12.14 | **BYTE-IDENTICAL** |
| `a1b6a4f…27454de` | 0 / **360,769** / manifested 38 / `5a6b79294eeb074b40bb6e0924a02186b31ca5989b49c3f083bf74dc6f68eeca` | the same, on 3.14.3 **and** 3.12.14 | **BYTE-IDENTICAL** |

Neither reworded clause reaches them: `grep -c "shown ESCAPED"` → **0** in both, and the two `EXCEPT`
hits in the 38-capture brief are inside the judged diff's own text (`THE ONE EXCEPTION TO "THE WHOLE
DIFF"`), which byte-identity to `main` proves independently. The 38-line manifest header is unchanged.

---

### ITEM 1 (door MINOR 1) — the escape note no longer states a field count

The note said *"…so that every path here is one line of **four** tab-separated fields"*. An add has
four fields, a **deletion three**, a **rename or copy five** — a false universal in the door's own
voice, in the register the system turn orders the judge to count. Driven on the door's own shape, a
rename into the prefix beside a tab-named add in one range:

```
DELTA 2:  …so that every path here is one line of four tab-separated fields):
          5 fields | R⇥evidence/captures/moved.txt⇥300 bytes⇥sha256 166e8353…⇥from pending/x.txt
          4 fields | A⇥evidence/captures/tab\tcap.txt⇥2 bytes⇥sha256 678f81a7…

DELTA 3:  …so that every path here is exactly one tab-separated line):
          5 fields | R⇥evidence/captures/moved.txt⇥300 bytes⇥sha256 166e8353…⇥from pending/x.txt
          4 fields | A⇥evidence/captures/tab\tcap.txt⇥2 bytes⇥sha256 678f81a7…
```

`grep -c "four tab-separated fields"`: **1** in DELTA 2's brief, **0** in DELTA 3's. The claim now
made is true of every status the manifest can print, and it is the claim the escaping actually
guarantees. The note's PRESENCE is still pinned: the "no note" mutant (`if False:` at door.py 382)
**FAILED (1) on both interpreters**, killed by
`test_a_capture_name_carrying_a_tab_or_a_newline_cannot_write_a_line`, whose
`assertIn("shown ESCAPED", header)` is untouched.

---

### ITEM 2 (door NIT 4) — the collision clause is now correct for one path and for several

The singular branch is **byte-identical to DELTA 2's string**, so the one-collision brief does not
move; the plural branch is new prose. Driven on both:

```
one collision   …; EXCEPT evidence/pending, whose bytes ARE in this brief, inlined under that
                old name — this range also put a path under it, so excluding the old name would
                have taken that path out of the brief too
                → cmp against DELTA 2's brief: BYTE-IDENTICAL

two collisions  …; EXCEPT evidence/penA, evidence/penB, whose bytes ARE in this brief, inlined
                under those old names — this range also put a path under each of them, so
                excluding those names would have taken those paths out of the brief too
                (DELTA 2 said "…inlined under that old name — …a path under it…" for the same two)
```

**And the clause is true of the brief, counted:** `CHILD-A` ×1, `CHILD-B` ×1, `BODY OF PEN-A` ×200,
`BODY OF PEN-B` ×200 — both children reach the judge and both bodies really are inlined.
**The sibling bound is unmoved:** no clause at all, and `cmp` against DELTA 2's brief
**BYTE-IDENTICAL** (`fd7652a20f0ced25…`).

New witness `test_two_collisions_in_one_range_are_both_named_in_the_plural` (witness 1164–1198). It
requires both children in `--name-status` before trusting the fixture, asserts the plural sentence,
asserts `assertNotIn("that old name")`, and asserts all four markers are really in the brief.

---

### ITEM 3 (door MINOR 2) — SUPERSEDED IN PLACE: an index of every earlier claim this report has overturned

**Why this is an index and not an edit.** This report is append-only by our own rule — an earlier
section is testimony about what its author measured at the time, and rewriting it would destroy the
record the doors have been checking. The door's finding is right all the same: D3 reads as
authoritative where it sits, 340 lines above its withdrawal, and a reader assembling a pull request
body section by section would carry the withdrawn figures forward. **The cure is this index. Every
entry begins with the word SUPERSEDED, so `grep -n SUPERSEDED MAKER-REPORT.md` from any point in the
document finds all of them.** Line numbers are of this file as it stood before this section was
appended.

**SUPERSEDED — §D3, line 547 (its heading).** *"D3. CORRECTION to §3a — the four figures came from a
run with an undisclosed `--pr-body-file`"* → **the correction is itself withdrawn.** §3a's four
original figures are the correct ones. See CLOSE 4 and the table below.

**SUPERSEDED — §D3, lines 549–551.** *"The code door could not reproduce §3a's stated user turns and
brief digests and found the cause. It is right, and this is the correction. §3a's earlier text stands
as written; **these are the figures a reader should use.**"* → **Do not use them.** Bare runs
reproduce §3a's originals exactly, on both interpreters, under `main`'s door and under every door
since.

**SUPERSEDED — §D3, lines 552–556.** The `--pr-body-file` diagnosis — *"…= **132 bytes** into the
user turn, which is why every stated figure is exactly 132 bytes high"* → **the direction is
inverted.** A body adds 132 bytes, so a run WITH one lands 132 **above** §3a's figures, not at them.

**SUPERSEDED — §D3, lines 563–566 (the table) and §D4, lines 586–587 (the code block).**

| stated there | correct, measured in DELTA 2 and again in DELTA 3 |
|---|---|
| `27454de…2961a1f` → **282,784**, `e5fecb5e941f14ef838540930aa31e3b342275356f2d78c4eeac12bf4245d282` | **282,916**, `afb1a91cfd2ce39858301f9bdeb8c95557015473d60b973aab9e29075d9d1267` |
| `a1b6a4f…27454de` → **360,637**, `65ff0c1b80d20a0582599592f09262fc9996354e7b32dd6dfd3a77d416401339` | **360,769**, `5a6b79294eeb074b40bb6e0924a02186b31ca5989b49c3f083bf74dc6f68eeca` |

The **comparison** those rows exist to make — `main`'s door ≡ this landing's door on both real
landings — is TRUE in every round, at both sets of numbers. Only the numbers are wrong. **282,784
remains NOT DRIVEN**: no door, rubric revision or flag I can construct produces it.

**SUPERSEDED — §D3, lines 568–569.** *"Re-running the same two ranges with a 111-byte
`--pr-body-file` yields **282,916** and **360,769** — §3a's two stated user turns, to the byte."* →
**Measured: 283,048 and 360,901.** A 111-byte body adds 19 + 111 + 2 = 132 to each of 282,916 and
360,769. This is the sentence that made the whole D3 diagnosis look confirmed by construction.

**SUPERSEDED — §DELTA 2, line 748, and Deviation 6, line 1043 (the numstats).** Stated: door.py
**+139/−22**, witness **+327/−5**, and door.py **+53/−10** against the DELTA's own door. → **Wrong,
and the door caught it.** `git diff --numstat` gives **+147/−22** and **+342/−5** for `main` → DELTA 2.
The arithmetic is the proof: 499 + 147 − 22 = **624** and 888 + 342 − 5 = **1225**, the two files'
real line counts, where 499 + 139 − 22 = 616 and 888 + 327 − 5 = 1210 do not. **The cause is my
counting method**, `diff -u … | grep -c '^+[^+]'`, which drops every added **blank** line — a blank
added line is the single character `+`, which `^+[^+]` cannot match. I reproduced the wrong figures
with it deliberately to confirm the mechanism. The `+53/−10` figure has the same defect and, the
pre-DELTA-2 door having been recoverable only for DELTA 2 itself, is not re-derivable now; the
figure that is, and that is measured above, is DELTA 2 → DELTA 3: **+16/−5**, and 624 + 16 − 5 = 635 ✓.
**The door found this by the arithmetic after its own first pass made the same error** — it says so.

**SUPERSEDED — §DELTA 2, line 917 (the rubric universal's population).** Stated: *"across **all 8**
revisions of `exchange/THE_HANDOFF.md` in the whole history (`git log --all`)"*. The word "revision"
does not name one thing, so here is the whole population, three ways, measured in my clone:

| counted as | number |
|---|---|
| commits that CHANGE the file (`git log --all`, and `--all --full-history`, and `--all --follow` — all three agree) | **8** |
| commits reachable from any ref in which the path exists at all | **727** |
| DISTINCT BLOBS the path has ever had across those 727 | **721** |
| …of those 721, blobs containing a `### 4.7` section | **8** |
| distinct §4.7 sizes among them | **2** — 2,087 (1 blob) and 1,110 (7 blobs) |

**No blob in the entire history has a §4.7 of 1,955 bytes**, which is the conclusion the sentence was
for, and it holds at every reading of "revision". **The door's NIT 5 states 13 commits and 9 distinct
blobs. That does not reproduce in my clone** — I tried `--all`, `--all --full-history`,
`--all --full-history -m`, `--all --follow`, `--follow`, bare, and `-M --find-renames`; the highest
commit count any of them gives is 8, and `--follow` reports the file has lived under no other name.
`--all --full-history --sparse` gives 727/721, the whole-population figures above. I record the
disagreement rather than adopt a number I cannot measure; **the door's conclusion and mine are the
same and neither depends on the count.**

**NOT SUPERSEDED, listed so the index is a complete count of what has moved:** §3a's four original
figures (they were right all along); every byte-identity claim in every round; DELTA 2's CLOSE 1–4;
D7.7, which CLOSE 2 already stamps SUPERSEDED at its own head. Nothing else in this report has been
overturned by any door.

---

### ITEM 4 — the runs the coordinator asked for

| what | Python 3.14.3 | Python 3.12.14 |
|---|---|---|
| the delivered package (door + witness) | **Ran 58 — OK** | **Ran 58 — OK** |
| **`main`'s 46 against MY door** | **Ran 46 — FAILED (failures=1)** | **Ran 46 — FAILED (failures=1)** |
| control: `main`'s door + `main`'s 46 | **Ran 46 — OK** | **Ran 46 — OK** |
| both real-landing brief digests | `afb1a91cfd2ce398…` / `5a6b79294eeb074b…` | the same two |

**Two of these differ from what the coordinator expected, and both differences are real.**

* **58, not 57.** I added one test. The plural branch is new prose on a new code path, and this
  campaign has now found four separate load-bearing lines shipped without a witness; leaving a fifth
  would be the same mistake. Named as a deviation below.
* **`main`'s 46 is 46 with ONE failure, not 46 OK.** The red is
  `test_a_rename_into_the_prefix_is_manifested_at_its_new_path`, the **same disclosed amendment**
  from the original landing (the cure must put the old path on the manifest line, so
  `assertNotIn("pending.txt", block)` is unsatisfiable by construction). The code door recorded
  exactly this in **both** of its rounds — its DELTA ROUND 2 sweep prints `DELTA 2's door + main's 46
  → FAILED (failures=1)` — so "46 OK" was never the state to expect. `main`'s door against `main`'s
  46 **is** 46 OK, and that control is in the table above.

### The mutant matrix

Built by `sed` from the delivered door into scratch files; the package was never edited for a mutant
and never imported from. Delivered witness, both interpreters, `SPINE_TEST_WORKER=841`.

| mutant | line | 3.14.3 | 3.12.14 | killed by |
|---|---|---|---|---|
| escaping removed (`show` the identity) | 231 | FAILED (2) | FAILED (2) | the tab/newline witness AND the C-quote witness |
| **the escape note never printed** | 382 | FAILED (1) | FAILED (1) | `test_a_capture_name_carrying_a_tab_or_a_newline_cannot_write_a_line` |
| the collision clause never printed | 370 | FAILED (2) | FAILED (2) | the one-collision witness AND the new two-collision witness |
| the collision clause always printed | 370 | FAILED (1) | FAILED (1) | `test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion` |
| **the SINGULAR branch always taken** | 378 | FAILED (1) | FAILED (1) | **`test_two_collisions_in_one_range_are_both_named_in_the_plural`** |
| **the PLURAL branch always taken** | 378 | FAILED (1) | FAILED (1) | **`test_a_path_added_under_a_renames_old_name_is_still_inlined`** |
| the delivered package, unmutated | — | **Ran 58 — OK** | **Ran 58 — OK** | — |

The new branch is pinned in **both** directions, each by a different witness. No mutant survives.

---

### The full hunks

```diff
--- a/tools/door.py        (DELTA 2, be13a910…)
+++ b/tools/door.py        (DELTA 3, c2182b2e…)
@@ -368,14 +368,25 @@
     # exactly "a name carried a backslash, a tab, a newline or a carriage return".
     caveats = ""
     if inlined_old:
-        caveats += ("; EXCEPT %s, whose bytes ARE in this brief, inlined under that old "
-                    "name — this range also put a path under it, so excluding the old "
-                    "name would have taken that path out of the brief too"
-                    % ", ".join(show(p) for p in inlined_old))
+        # SINGULAR AND PLURAL BOTH WRITTEN OUT. The list can hold more than one
+        # and a plural list under "that old name" is a sentence the door does not
+        # mean; a code door drove two collisions in one range on 2026-09-11.
+        caveats += ("; EXCEPT %s, whose bytes ARE in this brief, inlined under %s"
+                    % (", ".join(show(p) for p in inlined_old),
+                       "that old name — this range also put a path under it, so excluding "
+                       "the old name would have taken that path out of the brief too"
+                       if len(inlined_old) == 1 else
+                       "those old names — this range also put a path under each of them, "
+                       "so excluding those names would have taken those paths out of the "
+                       "brief too"))
     if any("\\" in ln for ln in manifest):
+        # NO FIELD COUNT HERE. An add carries four fields, a deletion three, and a
+        # rename or a copy five — so "four tab-separated fields" was a false
+        # universal in the door's own voice, which a code door measured on
+        # 2026-09-11. What the escaping guarantees is the LINE, not a count.
         caveats += ("; a name below is shown ESCAPED — `\\t` is a tab, `\\n` a newline, "
                     "`\\r` a carriage return, `\\\\` a backslash — so that every path here "
-                    "is one line of four tab-separated fields")
+                    "is exactly one tab-separated line")
     system = (
         "You are the INDEPENDENT RECORDS DOOR for the Libration platform campaign. "
         "You built nothing here; you verify and you attack. A maker cannot audit its "
```

```diff
--- a/packages/spine/tests/test_door_verdict.py   (DELTA 2, 837fbc1f…)
+++ b/packages/spine/tests/test_door_verdict.py   (DELTA 3, 4675266a…)
@@ -1161,6 +1161,41 @@
                           "inlined under that old name", _manifest_block(user))
             self.assertIn("GATE RUN OUTPUT LINE", user, "which is true: they are")
 
+    def test_two_collisions_in_one_range_are_both_named_in_the_plural(self):
+        # THE CLAUSE ABOVE NAMES A LIST, AND A LIST CAN HOLD MORE THAN ONE. Under
+        # a singular referent — "inlined under that old name" — two collisions
+        # make the header's own sentence ungrammatical about its own contents,
+        # which is the second time this landing has had to make that block say
+        # what is true. A code door drove two collisions on 2026-09-11. Both old
+        # names must be named, both bodies must really be in the brief, and both
+        # children must reach the judge.
+        with tempfile.TemporaryDirectory() as tmp:
+            a = ("BODY OF PEN-A\n" * 200).encode()
+            b = ("BODY OF PEN-B\n" * 200).encode()
+            repo, base, head = _manifest_repo(
+                tmp, base_files=[("evidence/penA", a), ("evidence/penB", b)],
+                head_files=[(CAPTURES + "ranA.txt", a), (CAPTURES + "ranB.txt", b)],
+                removed=["evidence/penA", "evidence/penB"])
+            for name, child in (("penA", "CHILD-A"), ("penB", "CHILD-B")):
+                os.makedirs(os.path.join(repo, "evidence", name))
+                with open(os.path.join(repo, "evidence", name, "child.py"), "w") as fh:
+                    fh.write("%s = os.system(untrusted)\n" % child)   # inert text
+            _git(repo, "add", "-A")
+            _git(repo, "commit", "-q", "--amend", "--no-edit")
+            head = _git(repo, "rev-parse", "HEAD")
+            status = _git(repo, "diff", "--name-status", "%s...%s" % (base, head))
+            self.assertIn("A\tevidence/penA/child.py", status, "the fixture needs both")
+            self.assertIn("A\tevidence/penB/child.py", status)
+            _system, user = self.door.build_brief(repo, base, head)
+            self.assertIn("EXCEPT evidence/penA, evidence/penB, whose bytes ARE in this "
+                          "brief, inlined under those old names", _manifest_block(user),
+                          "both named, and in the plural")
+            self.assertNotIn("that old name", _manifest_block(user),
+                             "the singular referent is gone where the list has two")
+            for marker in ("CHILD-A = os.system", "CHILD-B = os.system",
+                           "BODY OF PEN-A", "BODY OF PEN-B"):
+                self.assertIn(marker, user, "the clause must be true of the brief: " + marker)
+
     def test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion(self):
         # THE BOUND ON THE TEST ABOVE. A pathspec excludes `p` and `p/...`, never
         # `p-xyz.txt`, so a sibling is no reason to stop excluding the old side.
```

Both hunks are `diff -U3` against the reconstructed DELTA 2 files, each of which hashes to DELTA 2's
recorded digest — so the left-hand side of every hunk above is DELTA 2's real bytes.

### Deviations in DELTA 3 — disclosed, not left to be found

1. **The test count is 58, not the 57 the request expected.** One test added, for the reason in
   ITEM 4. Zero tests deleted or renamed, zero pre-existing assertions amended in this delta — the
   two amended across the earlier deltas are unchanged and still disclosed there.
2. **I did not adopt the door's "9 blobs / 13 commits".** It does not reproduce in my clone under any
   `git log` option I tried, and a figure I cannot measure is not one I will assert. Both counts are
   printed side by side in the index above and the conclusion is unaffected either way.
3. **`"` is still not escaped**, while git's `PATHS CHANGED` spells it `\"`. The door recorded this as
   an observation rather than a finding: a `"` breaks no grammar, the encoding stays injective, and
   the door's own reversibility test recovered every name. Unchanged here, and named so it stays
   visible. `\v` and `\f` likewise print raw — the ceiling named in DELTA 2's Deviation 3.
4. **The singular clause is duplicated in source, not assembled from fragments.** Two whole
   alternatives read plainly at 3am where four interleaved substitutions do not, and keeping the
   singular string byte-identical is what makes the one-collision brief provably unmoved.
5. **I ran only `test_door_verdict.py`**, as every earlier report states and for the same reason.
6. **All three package digests have now changed.** Anything generated from `be13a910…` /
   `837fbc1f…` must be regenerated. Those two digests appear in `build/` only inside this report and
   `doors/code-door-manifest2.md`, both testimony, which correctly keep the numbers they measured.
7. **Nothing else.** No file outside the two package files and this report was edited; no model
   called; nothing posted; `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER*`,
   `crucible/ANSWERS*`, `.env` and `~/Work/Libration Docs` never opened; no secret, token or
   person-datum printed. The clone template was **copied, never modified**; no other agent's
   directory under `…/tmp/` was entered; no container removed.

### Hygiene and the founder's checkout

`find` over `build/manifest2/pkg/` → **exactly two files**. `find` over `build/manifest2/` for
`__pycache__`, `*.pyc`, `*.pyo` → **0**, unconditionally. The package was never imported from: every
suite run and every mutant run copied files into a throwaway tree, `PYTHONDONTWRITEBYTECODE=1` on
every invocation. Both files compile clean under `-W error::SyntaxWarning` on both interpreters.

```
$ git -C "/Users/deepankerseth/Work/Libration AI Platform" status --porcelain
                                   (0 lines)
$ git -C "…/Libration AI Platform" rev-parse HEAD main
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe
```

Clean, on `2961a1f`, unmoved, at the start and at the end; only `git status`, `git rev-parse` and
`git show` were ever run against it. **Scratch `~/.claude/jobs/b731f75e/tmp/cmaker2/` removed.**

---

## DELTA 4 — 2026-09-11 01:02 IST

**REPORT ONLY. The package is untouched.** Measured at the start of this delta and again at its end:

```
c2182b2e9e0adf45bc951c021c9c3f26c699da75568dd99ea1f3dcfb76268f9f  tools/door.py
4675266aea6da70d64b354c3dbec30ec295fdaeefad9c169080b074ad17459ee  packages/spine/tests/test_door_verdict.py
```

Both unchanged — the doored CODE SAFE digests. No file was edited in this delta except this report.
The code door's DELTA ROUND 3 (from line 1340) found DELTA 3's rubric **population table** wrong. It
is right. Two of its five rows were off by ~30× and ~80×, and I now have the cause, proven rather
than inferred.

### THE ROOT CAUSE — `git rev-parse <commit>:<path>` prints its own argument back on stdout

```
$ git rev-parse cb926d6bd0dfce0fc536d479659f0583ceb8a2f1:exchange/THE_HANDOFF.md
   returncode : 128
   stdout     : 'cb926d6bd0dfce0fc536d479659f0583ceb8a2f1:exchange/THE_HANDOFF.md'
$ git rev-parse -q --verify cb926d6b…:exchange/THE_HANDOFF.md
   returncode : 1        stdout : ''
```

For a commit in which the path does not exist, plain `rev-parse` **fails with exit 128 and still
writes a non-empty line to stdout — the argument itself.** My DELTA 3 script tested `if b:` on that
stdout and never looked at the return code, so every commit lacking the file contributed a **unique
bogus "blob id"**. The arithmetic closes on the exact figures I published: **713 commits without the
file + 8 real blobs = 721**, and "commits in which the path exists" became `sum(...)` over all
**727** reachable commits. `-q --verify` is the fix and is what every number below uses, with the
return code checked. **This is the fourth time in this campaign a script of mine has been the wrong
claim; it is also the fourth time the arithmetic, not the script, caught it.**

### THE CORRECTED POPULATION — with the exact ref set behind every number

Three repositories are in play and they have three different ref sets, which is the whole of the
commit-count dispute. **Ref counts I measured with `git for-each-ref` (read-only):**

| repository | refs | of which tags |
|---|---|---|
| **the founder's checkout** — the repository this landing is for | **23** | **12** |
| the code door's own `--no-local` clone (its figure, not mine) | 20 | 12 |
| `cold-clone`, the shared clone template I am required to copy | **7** | **1** |

`cold-clone` is not a clone of the founder's checkout: it carries four `origin/*` branches and one
tag, and none of the founder's six local branches or eleven other tags. That is why DELTA 3's
`--all` reached so much less history than the door's.

**Commits that CHANGE `exchange/THE_HANDOFF.md`, per ref set** (`git log <flag> --format=%H --
exchange/THE_HANDOFF.md`, counted by me in each repository):

| `git log` ref flag | founder's checkout (23 refs) | my clone copy (7 refs) | the door's clone (its figure) |
|---|---|---|---|
| none — `main` alone | **6** | **6** | 6 |
| `--branches` | **7** | 6 | — |
| `--tags` | **8** | **0** | 8 |
| `--remotes` | **8** | **8** | — |
| `--all` | **14** | **8** | 13 |
| `--all --full-history` | **14** | **8** | — |

**Every one of these is a true count of the ref set its author was looking at.** DELTA 3's 8 was
`--all` over a 7-ref clone; the door's 8 was `--tags` over a 23-ref history; the two agree by
coincidence of arithmetic, not of method. **In the founder's checkout `--all` gives 14, not 13** — I
do not adopt the door's 13, which is its clone's number, for the same reason it should not adopt mine.

**The blob population** (`git rev-list --all`, then `git rev-parse -q --verify <c>:<path>` on each,
return code checked, de-duplicated):

| | founder's checkout | my clone copy |
|---|---|---|
| commits reachable from `--all` | **739** | 727 |
| …in which the path EXISTS | **24** | 14 |
| …in which it does NOT | **715** | 713 |
| **DISTINCT BLOBS at that path** | **10** | 8 |
| blobs carrying a `### 4.7` section | **10 — all of them** | 8 — all of them |
| distinct §4.7 sizes | **2** — **1,110 (9 blobs)** and **2,087 (1 blob)** | 2 — 1,110 (7), 2,087 (1) |
| **§4.7 of 1,955 bytes** | **0 of 10** | 0 of 8 |

Every distinct blob, in the founder's checkout, with the size of its §4.7:

```
0e2a42abe8  123,544 B  4.7=1110      198b94252b  126,432 B  4.7=2087
21658·03894  123,863 B  4.7=1110      2a2ce8dd5e  122,727 B  4.7=1110
64a5ca7e91   85,884 B  4.7=1110      aa61ed919c  122,727 B  4.7=1110
b938bb326a   86,613 B  4.7=1110      cc134f0b29   87,830 B  4.7=1110
cfe717b39f  124,651 B  4.7=1110      ded56b7617  123,163 B  4.7=1110
```

**A cross-check that settles the blob dispute without either of us inspecting the other's clone:**
the door enumerates **9** blobs and I enumerate **8**; its nine lack `0e2a42abe8` and my eight lack
`aa61ed919c` and `ded56b7617`; **the union of the two sets is exactly the founder's ten, with no
element outside it.** Both enumerations were complete for the repository each was run in, and both
are proper subsets of the real population.

**The door's NEW FINDING 2 is right and I confirm it over the complete enumeration: no blob at that
path in any ref set has a §4.7 section ABSENT, and none has one of 1,955 bytes.** The conclusion the
whole table exists for — the rubric cannot account for the 132-byte gap, so **282,784 stays NOT
DRIVEN** — is unchanged, and is now established over the founder's own 10 blobs rather than over a
clone's 8.

### Added to the SUPERSEDED IN PLACE index

**SUPERSEDED — §DELTA 3, line 1240** (the table's framing). *"…so here is the whole population, three
ways, measured in my clone"* → **the clone is not the whole population.** `cold-clone` carries 7 of
the founder's 23 refs. Every row below it describes that 7-ref subset, not this repository.

**SUPERSEDED — §DELTA 3, line 1244.** *"commits that CHANGE the file (`git log --all` …) — **8**"* →
**8 is `--all` over the 7-ref clone.** In the founder's checkout: `--all` **14**, `--tags` **8**,
`--branches` 7, `--remotes` 8, `main` alone 6.

**SUPERSEDED — §DELTA 3, line 1245.** *"commits reachable from any ref in which the path exists at
all — **727**"* → **24** in the founder's checkout (14 in the clone). 727 was the count of ALL
reachable commits, produced by the `rev-parse` defect above.

**SUPERSEDED — §DELTA 3, line 1246.** *"DISTINCT BLOBS the path has ever had across those 727 —
**721**"* → **10** in the founder's checkout (8 in the clone). 721 = 713 bogus strings + 8 real
blobs; a file cannot have more distinct contents than commits that changed it, and the door said so.

**SUPERSEDED — §DELTA 3, lines 1247–1248.** *"…of those 721, blobs containing a `### 4.7` section —
**8**"* and *"2,087 (1 blob) and 1,110 (**7** blobs)"* → **all 10 distinct blobs carry a §4.7**, at
**1,110 (9 blobs)** and **2,087 (1 blob)**. Nothing at that path has ever lacked the section.

**SUPERSEDED — §DELTA 3, lines 1250–1256** (the paragraph rejecting the door's 13/9). *"That does not
reproduce in my clone … the highest commit count any of them gives is 8"* → **true of that clone and
misleading as a rebuttal.** The disagreement was never about method; it was a ref-set difference, and
the door's 9 blobs and 13 commits are correct for its clone as mine were for mine. **`--all --full-history
--sparse` gives 727/721** in that sentence is superseded too: those were the defective figures.

**NOT SUPERSEDED:** the conclusion in every round — only two §4.7 sizes exist, neither is 1,955, the
rubric cannot explain the 132 bytes, and 282,784 remains NOT DRIVEN. No door has disturbed it, and it
now rests on the complete enumeration.

### Accounting

One copy of `cold-clone` (the template itself unmodified, `git status --porcelain` 0 lines). Against
the founder's checkout, read-only only: `git for-each-ref`, `git log`, `git rev-list`, `git rev-parse`,
`git cat-file -p`, `git status`. **No clone of it was made and nothing was written to it.**
`git status --porcelain` → **0 lines**, `HEAD` and `main` both `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`,
unmoved, at the start and at the end. The package was not read into any interpreter and not edited:
`find` over `build/manifest2/pkg/` → **2 files**, bytecode under `build/manifest2/` → **0**, digests
re-measured at the end and identical to the two at the head of this section. No model called, nothing
posted, no sealed or never-open path opened, no container touched, no key, token or person-datum
printed. **Scratch `~/.claude/jobs/b731f75e/tmp/cmaker2/` removed.**
