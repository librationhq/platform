# CODE DOOR — "the door manifests captures" (L4-manifest)

**Door:** code door for the manifest landing. Independent of the maker and of the
coordinator: I made none of this package and did not speak with the maker.
**Model:** Opus 5, 1M context (`claude-opus-5[1m]`), read from this session's own
system prompt. **Effort:** maximum, as launched by the coordinator.
**Date:** 2026-09-10.
**Clone:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/code-door-manifest-clone`,
`git reset --hard d859d82` (= `main`, "#143"), package copied over it. The checkout at
`/Users/deepankerseth/Work/Libration AI Platform` was read once, for the clone, and
never written.
**Package identity, measured by me:**

```
a8c7cd7426d97bcbd266d68b1ed6a7a24b280c867116e175957eb2dd798f7455  pkg/tools/door.py
c02ac808818ac364cdf008840acaa3ec7b895ff9bd2e6f47179138bc8bb41ed4  pkg/packages/spine/tests/test_door_verdict.py
```

Both match the shas the charge states.

---

## CHECK 1 — NOTHING ELSE MOVED

`git diff --stat` in my clone, package applied:

```
 packages/spine/tests/test_door_verdict.py | 199 ++++++++++++++++++++++++++++++
 tools/door.py                             |  71 +++++++++--
 2 files changed, 262 insertions(+), 8 deletions(-)
```

`git status --porcelain`: exactly two `M` and three `??` under `evidence/doors/`.
Nothing else in the tree.

### The eight hunks in `tools/door.py`, each placed

| # | hunk | what it is | design's list |
|---|---|---|---|
| 1 | `@@ -57,10 +57,15 @@` | one docstring sentence — "THE ONE EXCEPTION TO "THE WHOLE DIFF" is MANIFEST_PREFIXES: …" — plus the re-wrap of the four existing lines it displaces | "one docstring sentence" ✓ |
| 2 | `@@ -90,6 +95,7 @@` | `import hashlib` | implied by "the sha256"; nothing else added to the imports |
| 3 | `@@ -122,6 +128,13 @@` | `MANIFEST_PREFIXES = ("evidence/captures/",)` and its six-line comment | "the constant and its comment" ✓ |
| 4 | `@@ -145,6 +158,18 @@` | `def blob_bytes(root, rev, path) -> bytes` | "the `blob_bytes` helper" ✓ |
| 5 | `@@ -191,7 +216,28 @@` | `build_brief`'s split: the name-status loop that builds `manifest`, and `diff = git(... "--", ".", *(":(exclude)%s" ...))` | "`build_brief`'s split", "the `:(exclude)` diff" ✓ |
| 6 | `@@ -199,6 +245,7 @@` | `prefixes = ", ".join("`%s`" % pre for pre in MANIFEST_PREFIXES)` | the material for the reworded sentence ✓ |
| 7 | `@@ -218,13 +265,17 @@` | the "in full" sentence reworded, and the MANIFESTED EVIDENCE section spliced between PATHS CHANGED and COMMIT(S) | "the MANIFESTED EVIDENCE section", "the reworded 'in full' sentence" ✓ |
| 8 | `@@ -396,8 +447,12 @@` | `n = re.search(r"^MANIFESTED EVIDENCE \((\d+) ", user, re.M)` and `; manifested: {…}` in the transcript header | "the transcript header's `; manifested: N`" ✓ |

No hunk is outside that list.

### And nothing in the four named regions

Line arithmetic on the modified file, against the eight hunk positions
(`git diff -U0` gives new-file spans 60–68, 98, 131–137, 161–172, 219–240, 248,
268–278, 450–455):

- `parse_verdict` — line 288. No hunk.
- `exit_code` — line 301. No hunk.
- `call_harness` — line 306. No hunk.
- the argparse — lines 409–423 (`--base` … `--dry-run`). No hunk; the only hunk
  inside `main` is at 450–455, inside the `try:`, twenty-seven lines after the
  last `add_argument`.
- `main`'s exit map — I read lines 440–487 whole: `verdict = parse_verdict(text)`,
  `code = exit_code(verdict)`, the `COULD_NOT_JUDGE` re-route, the `except
  BaseException` last wall. Byte-identical to `main`; no hunk touches it.

`import re` was already imported at head; only `hashlib` is new.

### The test file

199 added lines, 0 removed, in four places: a docstring paragraph ("THE MANIFEST
IS THE SIXTH THING IT DECIDES…"), `import hashlib`, the two helpers `CAPTURES` /
`_manifest_repo` / `_manifest_block`, and one new class
`ManifestedEvidenceIsListedNeverInlined` with nine tests. Nothing in the eleven
existing classes changed — `git diff` shows no deletion anywhere in the file.

### The three carried ADDs

`banner-door-model.md` (135,312 bytes) and `code-door-harness.md` (65,077) are
sha256-identical to `build/model/doors/`:

```
621c4b8a…  banner-door-model.md    (both copies)
9744f843…  code-door-harness.md    (both copies)
```

`records-door-143.md` differs from its model copy by **exactly** the marked
redaction and nothing else. `diff -u` is 54 lines; I read every one:

1. One added block after the title: a blank line and one italic note beginning
   *"Landed copy, marked redaction: the two GitHub review ids in this report are
   written with a middle dot after their fifth digit…"*, which names both ids in
   redacted form and says the original under `build/model/doors/` carries them
   whole.
2. Seven spans, in five changed lines, each a ten-digit id rewritten with a
   middle dot after the fifth digit: two in the reviews table row cells, one in
   *"the most recent is …"*, two in the "review posted" comparison row, one in
   *"is contained in review …'s body"*, one in *"reproduced whole in review …'s
   body"*. Seven, counted one at a time.

Size delta 58,472 → 58,862 = +390 bytes = the note (376) plus 7 × 2 bytes for the
UTF-8 middle dot. No third kind of change.

**ADVISORY 1 (non-blocking, DESIGN.md).** DESIGN.md line 40 states the three
carried reports are "258,861 bytes". That is the *pre-redaction* sum
(135,312 + 65,077 + 58,472). The bytes this landing actually carries are
**259,251**. The banner should quote the landed number, not the model's.

**CHECK 1: PASS.**

---

## CHECK 2 — THE MECHANISM IS THE SPEC

Every quotation below is from `tools/door.py` in my clone, package applied.

### The manifest line

```python
        status, path = (field[0][0], field[-1]) if len(field) > 2 else (field[0], field[1])
        if not any(path.startswith(pre) for pre in MANIFEST_PREFIXES):
            continue
        if status.startswith("D"):        # nothing at head to size or digest
            manifest.append("%s\t%s\tdeleted" % (status, path))
            continue
        manifest.append("%s\t%s\t%s bytes\tsha256 %s"
                        % (status, path,
                           git(root, "cat-file", "-s", "%s:%s" % (head, path)).strip(),
                           hashlib.sha256(blob_bytes(root, head, path)).hexdigest()))
```

- **status, path, `<bytes> bytes`, `sha256 <hex>`** — the format string is literally
  that, tab-separated. ✓
- **the blob at HEAD read as bytes, not decoded** — `blob_bytes` runs
  `subprocess.run([...], capture_output=True)` with **no `text=True`**, so
  `p.stdout` is `bytes`, and its docstring says why: *"`git()` decodes its output;
  a manifested digest must be over what git stores, not over a decoding of it."*
  `git()` above it is the decoded one (`text=True`); the two are different
  functions on purpose. ✓
- **a deletion carries `deleted` and no size/digest** — the `status.startswith("D")`
  branch `continue`s before either subprocess. ✓
- **a rename is manifested at the new path** — for a 3-field line
  (`R<score>\told\tnew`) the code takes `field[0][0]` (the letter, not the score)
  and `field[-1]` (the path that exists at head). ✓

### The inlined diff, the cap, the section, the sentence, the header

```python
    diff = git(root, "diff", diff_range, "--", ".",
               *(":(exclude)%s" % pre for pre in MANIFEST_PREFIXES))
    size = len(diff.encode())
    if size > MAX_DIFF_BYTES:
```

- **`git diff <range> -- . ':(exclude)<prefix>'` per prefix** — one `":(exclude)%s"`
  element per prefix, generated by a star-unpacked genexp. ✓
- **the cap is measured on the inlined diff only** — `size = len(diff.encode())`
  and `diff` is already the excluded one; the manifest strings are built *before*
  and never enter `size`. ✓

```python
        + (f"MANIFESTED EVIDENCE ({len(manifest)} path(s); their bytes are not in this "
           "brief — judge their names, count and digests against the banner, the README "
           "and the commit message):\n" + "\n".join(manifest) + "\n\n" if manifest else "")
```

- **present only when N > 0** — the conditional expression yields `""` on an empty
  `manifest`. ✓

```python
        f"`git diff {rng}` in full for every path outside the manifested prefixes "
        f"({prefixes}); if it is not, refuse.\n\n"
```
with `prefixes = ", ".join("`%s`" % pre for pre in MANIFEST_PREFIXES)`.

- **the "in full" sentence names the prefixes** — and names them from the constant,
  so a future prefix cannot be added without the sentence following. ✓

```python
        n = re.search(r"^MANIFESTED EVIDENCE \((\d+) ", user, re.M)
        ... f"per §4.10; manifested: {n.group(1) if n else 0}_\n\n"
```

- **the header records N** — and records it by *reading the brief that was written*,
  not by counting a second time, so the header cannot claim a manifest the user
  turn does not carry. That is stronger than the design asked for. ✓

### THE ATTACKS

I built four throwaway repositories under
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/atk*` and ran real `git`.

**(a) A path that merely STARTS with the prefix string.**
`evidence/captures-old/x.txt`. Measured: `startswith("evidence/captures/")` is
**False** — the prefix carries its trailing slash, and `captures-old` breaks at
the `-`. It is **not** manifested. And git's `':(exclude)evidence/captures/'`
agrees: my measured diff carries the full hunk

```
+++ b/evidence/captures-old/x.txt
@@ -0,0 +1 @@
+CAPTURESOLDBYTES
```

The Python prefix test and the git pathspec draw the same boundary. Because git
paths in `--name-status` are always slash-normalised with no `.` or `..`
component, "begins with `evidence/captures/`" *is* "under `evidence/captures/`".
**Should it be manifested? No** — it is not a gate capture. **Not a defect.**

**(b) A path with a space, and a path with a non-ASCII character.**
Measured, one repository, four files added under the prefix:

```
A	evidence/captures-old/x.txt
A	"evidence/captures/caf\303\251.txt"
A	"evidence/captures/quo\"te.txt"
A	evidence/captures/with space.txt
```

- **A space survives.** `--name-status` does not quote it (the field separator is
  a tab), `startswith` matches, it is manifested. ✓
- **A non-ASCII character does NOT.** Git's default `core.quotePath=true`
  C-quotes it, so the parsed `path` is the 30-character string
  `"evidence/captures/caf\303\251.txt"` — leading double quote — and
  `startswith("evidence/captures/")` is **False**. It is not manifested. But
  `':(exclude)evidence/captures/'` operates on the *real* path, so git **does**
  exclude it: I measured its absence from the diff. Net effect: the file's bytes
  are out of the brief **and** there is no manifest line for it. Same for a `"` or
  a `\` in the name.

  **ADVISORY 2 (non-blocking).** *Reach, measured:* zero paths in the whole tree at
  `d859d82` contain a non-ASCII byte (`git ls-files -z | grep '[^ -~]'` → empty),
  and zero of L4b's 35 staged captures do (all `land-capture-*.txt` /
  `replay-*.txt`). So this is unreachable for this landing and for `main` as it
  stands. *Direction of failure:* toward refusal, never toward a false approve —
  the path still appears in PATHS CHANGED, so the brief shows a captures path that
  is in neither the diff nor the manifest, and a judge doing check 2 sees the
  count fall short. *Cure, one word:* `git(root, "-c", "core.quotePath=false",
  "diff", "--name-status", diff_range)`. The maker did not disclose this case; I
  raise it so a future capture named in a language with accents does not find it.

**(c) A manifested path that is added AND over the cap.**
`test_a_capture_over_the_cap_on_its_own_does_not_trip_it` writes
`"c" * (MAX_DIFF_BYTES + 1)` under the prefix and asserts `build_brief` returns
(no raise), that `"800001 bytes"` is in the manifest block, that `"c" * 200` is
**not** anywhere in the user turn, and that the whole user turn is under the cap.
**Confirmed — it covers it**, and it covers it at all four corners (no raise, the
exact size, no bytes, the total). Run green below.

**(d) `git cat-file -s` on a symlink or a submodule under the prefix.**
Measured, one repository, both entries added under `evidence/captures/`:

| entry | `ls-tree` mode | `cat-file -s` | `git show` |
|---|---|---|---|
| `link.txt` → `/etc/hosts` | `120000 blob` | `10`, exit 0 | the 10 bytes `/etc/hosts` |
| `submod` | `160000 commit` | `fatal: git cat-file: could not get object info`, **exit 128** | `fatal: bad object …`, exit 128 |

- **Symlink:** works, and works *correctly* — git's blob for a symlink is its
  target path, so `10 bytes` and the sha256 of `/etc/hosts` are exactly what
  `git hash-object` would give. A reader could misread "10 bytes" as a 10-byte
  regular file; the mode is not in the manifest line. Cosmetic; no action.
- **Submodule:** `git()` raises on any non-zero exit —
  `raise CouldNotJudge("git %s failed (exit %d): %s" ...)` — so `build_brief`
  raises `CouldNotJudge`, `main` returns `exit_code(None)` = **2**, which the
  workflow posts as COMMENT: *"it needs a door with a human hand."* Loud, safe,
  never exit 1, never a false SAFE. **Not a defect** — a gitlink under a captures
  directory is not evidence and refusing to judge it is right.

**(e) `:(exclude)` through argv, no shell.** `subprocess.run(["git", "-C", root,
*args], ...)` — a list, so `execve`, so no shell ever sees the `:` or the
parentheses and there is nothing to quote wrong. I re-measured the reduction
myself on two real ranges in `main`'s own history:

| head | base | full `git diff` | with `':(exclude)evidence/captures/'` | removed | `diff --git` headers |
|---|---|---|---|---|---|
| `574902c` (#124, 51 captures) | `b677677` | **3,396,449** | **1,087,805** | 2,308,644 | 165 → 114 |
| `3bf4f8a` (#136, 4 captures) | `574902c` | **1,961,568** | **1,823,900** | 137,668 | 92 → 88 |

The magic word is spelled so git reads it. My numbers reproduce the maker's two
(3,396,449 → 1,087,805; four capture hunks → zero) to the byte. Note that **both
ranges remain over the cap after exclusion** — the maker says so too; the
exclusion is necessary, not sufficient, and that is check 4's question.

**(f) My own attack, not on the charge's list: a rename INTO the prefix.**
`git mv evidence/pending.txt evidence/captures/moved.txt`, 1,050 bytes of body:

```
=== bytes: full vs excluded ===
     261        <- git diff BASE...HEAD
    1367        <- git diff BASE...HEAD -- . ':(exclude)evidence/captures/'
```

**The excluded diff is five times LARGER than the full one.** The pathspec removes
the new path from the diff, which destroys git's rename pairing, so the old path
comes back as a whole-file deletion and every byte of the body is inlined —
*while the new path is also manifested with its size and digest.* The bytes are
counted against the cap after all.

**ADVISORY 3 (non-blocking).** The code is exactly what the design specifies
(`':(exclude)<prefix>'`, cap on the inlined diff, rename manifested at the new
path); this is a property of git's pathspec-versus-rename-detection, not a
deviation. *Reach, measured:* L4b **adds** its 35 captures — none of the 35
basenames exists anywhere under `evidence/captures/` at `d859d82` (`comm -12` of
the two sorted lists → **0**), so there is no rename-in in the landing this change
exists for. *Direction of failure:* toward exit 2 / COMMENT, never toward a false
approve. The maker's rename witness uses a 630-byte body, so it is green either
way and does not cover this. Worth one sentence in `door.py`'s comment on a
future landing, or `--find-renames` off inside the pathspec'd call.

**CHECK 2: PASS**, with Advisories 2 and 3.

---

## CHECK 3 — THE WITNESSES

`SPINE_TEST_WORKER=734` throughout (a worker id of my own; the maker used 738).
Colour off (`PYTHON_COLORS=0`) so nothing is hidden behind an escape.

### Both interpreters

| run | interpreter | tree | result |
|---|---|---|---|
| baseline | 3.14.3 (the job venv) | `d859d82`, clean clone, `SPINE_TEST_WORKER=735` | **Ran 32 tests … OK** |
| after | 3.14.3 (the job venv) | package applied | **Ran 41 tests in 14.5 s … OK** |
| after | **3.12.14** (`/opt/homebrew/bin/python3.12`, the CI pin) | package applied | **Ran 41 tests in 15.0 s … OK** |

32 → 41 as the charge states, and green on the interpreter CI actually runs, not
only on the one this machine defaults to.

### The nine new tests

All in one class, `ManifestedEvidenceIsListedNeverInlined`, each against a real
two-commit git repository built by `_manifest_repo` — which pins `core.autocrlf
false` and `diff.renames true` so a stray global config cannot make the digest or
the rename case lie. `_manifest_block` bounds the assertion between
`MANIFESTED EVIDENCE` and `COMMIT(S) IN THE RANGE`, so no assertion about the
manifest can be satisfied by PATHS CHANGED one section above. That is the right
shape.

### MUTATION TESTING — eight mutants, each restored cmp-identical

Pristine sanity run first: **Ran 41 … OK**. After every mutant the file was
restored from a pristine copy and `cmp`-checked; the final `tools/door.py` in my
clone is `a8c7cd7426d97bcbd266d68b1ed6a7a24b280c867116e175957eb2dd798f7455` —
the package's own sha.

| # | mutation | result | tests that went red |
|---|---|---|---|
| i | drop the `:(exclude)` pathspec (`diff = git(root, "diff", diff_range)`) | **RED** | FAIL `test_a_capture_is_manifested_while_an_ordinary_file_is_inlined`; ERROR `test_a_capture_over_the_cap_on_its_own_does_not_trip_it` |
| ii-a | digest over the **decoded** text (`git(...).encode()` in place of `blob_bytes`) | **GREEN — see Advisory 4** | none |
| ii-b | digest over the **wrong object** (`blob_bytes(root, base, path)`) | **RED** | 5 ERROR + FAIL `test_the_transcript_header_says_how_many_were_manifested` |
| iii | `MANIFEST_PREFIXES = ("evidence/",)` — the wrong prefix | **RED** | FAIL `test_a_path_outside_the_prefixes_is_never_manifested` |
| iv | cap on the whole diff (`size = len(git(root, "diff", diff_range).encode())`) | **RED** | ERROR `test_a_capture_over_the_cap_on_its_own_does_not_trip_it` |
| v | drop the `status.startswith("D")` branch | **RED** | ERROR `test_a_deleted_capture_is_manifested_as_deleted` |
| vi | emit the section even when `manifest` is empty | **RED** | FAIL `test_with_nothing_manifested_the_section_is_absent` |
| vii | `status, path = field[0], field[1]` — manifest a rename at its old path | **RED** | FAIL `test_a_rename_into_the_prefix_is_manifested_at_its_new_path` |
| viii | drop `; manifested: {…}` from the transcript header | **RED** | FAIL `test_the_transcript_header_says_how_many_were_manifested` |

**The seven properties DESIGN.md's test list names, each with a red mutant:**

1. the ordinary file's hunk is still inlined — mutant **i** (FAIL on `assertIn("+changed")`'s sibling assertion in the same test).
2. the capture is manifested once with its exact size and sha256 and is NOT in the diff — mutants **i**, **ii-b**, **iii**.
3. a capture over the cap on its own does not trip the cap — mutants **i**, **iv** (both ERROR: `CouldNotJudge` raised where the test expects none).
4. a non-manifest diff over the cap still refuses with the same reason — this one has no red mutant among the eight; it is witnessed positively by `test_a_non_manifested_change_over_the_cap_still_could_not_judge`, which asserts both the byte count phrasing and the exact tail *"a door with a human hand"*, and it is the pre-existing `main` behaviour that mutant **iv** shows is still reachable. Adequate.
5. a deleted capture is manifested as deleted — mutant **v**.
6. a file outside the prefixes is never manifested — mutant **iii**.
7. the section is absent when nothing is manifested — mutant **vi**.

No property in that list is unwitnessed.

**ADVISORY 4 (non-blocking).** Mutant **ii-a** stays green. `blob_bytes`'s
docstring claims *"a manifested digest must be over what git stores, not over a
decoding of it"* — a true claim about the code, and the code is right, but no
fixture distinguishes the two, because every capture body in the suite is ASCII
with LF endings, for which `git(...).encode()` and `blob_bytes(...)` are the same
bytes. I measured that the gap is real, on a CRLF capture:

```
bytes   len=27 sha=ef341cc3cca4d89ec9c9008c7e060e63de4ea395e64122b9673a6779fe1b5739
decoded len=25 sha=38e9456243457c1d4f03475097f8493d08b855640884bdcc6cd33bf1a412a0a7
cat-file -s = 27
DIFFERENT
```

— note the decoded mutant would print `27 bytes` beside a digest over 25 bytes,
i.e. an internally inconsistent manifest line. *Cure, one line:* give
`_manifest_repo` one body of `b"gate capture\r\nsecond line\r\n"` in
`test_the_manifest_carries_the_exact_size_and_digest_once` (the helper already
takes `bytes` and already pins `core.autocrlf false`, so nothing else changes) and
mutant **ii-a** goes red. *Reach:* gate captures are test-runner stdout on a POSIX
runner, so LF; this is a witness gap, not a live wrong digest. It is **not** one
of DESIGN.md's seven, so it does not meet the charge's DEFECT bar.

**ADVISORY 5 (non-blocking), and it is the maker's own disclosure confirmed.**
The `ResourceWarning` from `rubric()`'s unclosed `open()` at `tools/door.py:191`
goes from **1** on `main` to **8** with the package (measured, `-W
always::ResourceWarning`, 3.14). It is `main`'s line, unchanged in this diff, and
both runs are `OK` on both interpreters. The maker disclosed it accurately as a
visibility change. A `with` on a future landing closes it.

**CHECK 3: PASS**, with Advisories 4 and 5.

---

## CHECK 4 — FIT: DOES L4b NOW GET UNDER THE CAP?

The maker could not measure this ("WHAT I COULD NOT VERIFY", item 2: *"I did not
build the L4b diff — that landing is not committed anywhere I can reach"*). I
built it.

### How I measured it

A third clone, `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/l4b`, reset to
`d859d82`; **this** landing committed first (L4b lands after it); then a
second commit carrying L4b's tree as it stands today:

| what | source | files | file bytes |
|---|---|---|---|
| `evidence/captures/` | `build/proof/pkg/evidence/captures/` | 35 | **1,888,315** (manifested) |
| `evidence/identity/` | `build/proof/pkg/evidence/identity/` | 7 | 9,922 |
| `evidence/identity/harness/` | `build/harness/DESIGN.md` + `build/harness/research/*.md` | 8 | 138,543 |
| `evidence/doors/` | this landing's three reports — **stand-in** at the charge's upper bound, the three real reports from `build/model/doors/` | 3 | 258,861 |

53 paths, `git commit`, then the two measurements that matter:

```
=== full diff bytes ===            2331155
=== inlined (captures excluded) ==  416662
=== per-group inlined bytes ===
evidence/identity/harness           141363
evidence/identity  (incl. harness)  153026
evidence/doors                      263636
```

Diff bytes exceed file bytes by about 1.8 % (the `+` on every line and ~120 bytes
of header per file), which is why I measured a real commit rather than summing
`wc -c`.

### The remainder the charge names

`fix_plan` banner, a log entry, README re-derivations. Rather than budget these I
measured the same class of change on the last evidence landing, **#124**
(`574902c`), whose non-`evidence/` footprint was:

```
 fix_plan.md                                     | 377 ++++++++++++++++++++++++
 packages/spine/tests/test_fictional_register.py | 300 ++++++++++++++++++-
 → 49,341 diff bytes  (fix_plan.md alone: 29,525)
```

### THE ANSWER

```
  416,662   identity + harness + the three door reports, inlined
 + 49,341   a #124-scale fix_plan banner, log entry and re-derivations
 ─────────
  466,003   bytes of inlined diff
  800,000   MAX_DIFF_BYTES
 ─────────
  333,997   headroom
```

**L4b fits, with 42 % of the cap to spare.** Without the manifest it would be
2,331,155 + 49,341 ≈ 2.38 MB — **2.98× the cap**, unmergeable under the flipped
protection. That is the measured need in DESIGN.md, and this change meets it.

### The one number that could still break it, bounded

The door-report figure is an estimate (the three reports for *this* landing do not
exist yet; mine is one of them). Solving for the ceiling:

```
800,000 − 153,026 (identity+harness) − 49,341 (banner/log/README) = 597,633 diff bytes for evidence/doors
597,633 ÷ 1.018446 (measured diff/file ratio) ≈ 586,800 file bytes
```

**This landing's three door reports may total up to ≈ 586,800 bytes — 2.27× the
258,861 estimate — before L4b trips the cap.** For scale, the largest single
report in the previous set is 135,312 bytes. The margin is real, not marginal.

Two things a future L4b maker should not do, because either would eat it:
rewrite `fix_plan.md` wholesale rather than appending (it is **1,370,823 bytes**
at `d859d82`, so a whole-file rewrite is 1.7× the cap on its own), or land a
fourth and fifth door report of banner size.

**CHECK 4: PASS — it fits. No defect of the design.**

**ADVISORY 6 (non-blocking), two stale figures in DESIGN.md.** Neither changes the
answer above.
- "the identity proof files (9,774)" — I measured **9,922** across the 7 files in
  `build/proof/pkg/evidence/identity/`.
- "the previous landing's three door reports (258,861)" — that is the
  `build/model/doors/` sum; the bytes this landing actually carries are
  **259,251**, because `records-door-143.md` grew by 390 with the marked
  redaction. (Same as Advisory 1.)
The two figures DESIGN.md gets exactly right are the ones that carry the argument:
**1,888,315** bytes of captures in **35** files, and **138,543** for the harness
design and research. I re-measured both.

---

## THE STANDING ITEMS

### The docstring's new sentence, against what the code does

`tools/door.py` lines 60–64:

> THE ONE EXCEPTION TO "THE WHOLE DIFF" is
> MANIFEST_PREFIXES: a changed path under one of them is MANIFESTED — one line
> carrying its status, its byte size and the sha256 of its blob — and its bytes
> never enter the brief, because a gate capture is test-runner output that a judge
> with no tools cannot verify against anything and 1.9 MB of them would only trip
> the cap.

Clause by clause:

- *"a changed path under one of them is MANIFESTED"* — true, with the C-quoting
  exception of Advisory 2.
- *"one line carrying its status, its byte size and the sha256 of its blob"* —
  **this claims slightly more than the code does.** A deletion is manifested as
  `D\t<path>\tdeleted`: status, yes; byte size and sha256, no — there is nothing
  at head to size. DESIGN.md is explicit about the carve-out ("a deletion carries
  'deleted' and no size"); the docstring is not. The code's own inline comment
  (`# nothing at head to size or digest`) and a dedicated green test
  (`test_a_deleted_capture_is_manifested_as_deleted`) both state it correctly.

  **ADVISORY 7 (non-blocking).** *Cure, five words:* "…the sha256 of its blob, or
  `deleted` if it is gone —". I rule this an advisory and not a defect because the
  mechanism is right, the design note and the code comment and the test all carry
  the carve-out, and nothing downstream reads this docstring as a contract.
- *"its bytes never enter the brief"* — true for adds, modifies and deletes; the
  rename-into-the-prefix case of Advisory 3 is the exception, and the docstring
  does not know about it.
- *"1.9 MB of them"* — I measured 1,888,315 bytes. True.

The constant's comment claims *"1,888,315 bytes of them in 35 files, over twice the
cap above"* — I measured 35 files and 1,888,315 bytes; 2.36×. True.

### The two retired claim strings

I did not write either of them. Verified mechanically rather than by eye: I read
the `stale` tuple out of `packages/spine/tests/test_corpus.py` with `ast`, without
printing it, and tested membership of each of its two strings in (a) this report,
(b) `tools/door.py`, (c) `packages/spine/tests/test_door_verdict.py`. All six
answers **False**. So the two retired strings are absent from my report and from
both package files.

### Secrets, person-data, hygiene

- No token, key, secret or person-datum appears anywhere in this report. The
  suite's `TheCredentialIsRequiredAndNeverPrinted` class ran green on both
  interpreters.
- Every ten-digit id in this report is written with a middle dot after its fifth
  digit; the `records-door-143.md` ids appear only in that redacted form.
- `/Users/deepankerseth/Work/Libration AI Platform` was read once, by `git clone`,
  and never written: `git status --porcelain` there is **empty** and it is on
  `main`. No `git stash`. No `pkill`. No sealed path opened.
- No `__pycache__` and no `.pyc` under `build/manifest/`. The three that exist
  elsewhere under `build/` (`build/harness/`, `build/arch/tools/`,
  `build/arch/packages/spine/tests/`) predate this session — every run of mine was
  in a clone under `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/` or in `/tmp`.
- Scratch used, all outside the campaign tree:
  `…/tmp/code-door-manifest-clone`, `…/tmp/baseline-clone`, `…/tmp/l4b`,
  `…/tmp/atk`, `…/tmp/atk2`, `…/tmp/crlf`, `/tmp/door-pristine-734.py`,
  `/tmp/mut734.sh`, `/tmp/rd143.diff`, `/tmp/atk.env`, `/tmp/l4b.env`.
  Worker id `734` (and `735` for the baseline clone) — mine, not the maker's 738.

---

## FINDINGS

**DEFECTS (blocking): none.**

**ADVISORIES (true but improvable), seven:**

1. DESIGN.md line 40 states the carried reports at 258,861 bytes; the landed bytes
   are 259,251 (the redaction adds 390). Quote the landed number in the banner.
2. A path under the prefix whose name git C-quotes (non-ASCII, `"`, `\`, control)
   is excluded from the diff by the pathspec but **not** matched by `startswith`,
   so it gets no manifest line. Measured; zero such paths exist in the tree at
   `d859d82` or in L4b's 35 captures. Cure: `git(root, "-c",
   "core.quotePath=false", "diff", "--name-status", diff_range)`.
3. A rename **into** the prefix makes the excluded diff *larger* than the full one
   (measured 1,367 vs 261 bytes): the pathspec breaks rename pairing and the old
   path's whole body is inlined as a deletion. Not in L4b's path (all 35 captures
   are adds; `comm -12` overlap with `main` is 0). Fails toward exit 2, never a
   false approve.
4. Mutant ii-a — digest over the decoded text instead of the bytes — stays green:
   every fixture body is ASCII/LF. One `b"…\r\n…"` body makes it red. The gap is
   real (measured: 27 bytes vs 25, different digests), the code is right, only the
   witness is missing.
5. `rubric()`'s unclosed `open()` at `door.py:191` goes from 1 `ResourceWarning`
   to 8. Pre-existing `main` code; the maker disclosed it accurately.
6. Two stale figures in DESIGN.md: identity proof files are 9,922, not 9,774; the
   door reports as carried are 259,251, not 258,861.
7. The new docstring sentence omits the deletion carve-out ("byte size and the
   sha256 of its blob" is not what a deleted path's line carries).

None of the seven is blocking. Three of them (2, 3, 4) are cases I constructed and
measured that the maker did not disclose; all three fail toward refusal, never
toward a false SAFE, and all three are unreachable in the landing this change
exists for.

## WHAT I VERIFIED, IN ONE PARAGRAPH

The package is two edited files and three carried reports, and nothing else moved:
eight hunks in `door.py`, every one on DESIGN.md's list, none in `call_harness`,
`parse_verdict`, `exit_code`, the exit map or the argparse. The mechanism is the
spec quotation for quotation: status, path, size, digest of the blob at head read
as **bytes** by a helper that exists for exactly that reason; `deleted` with no
digest; a rename at its new path; `':(exclude)'` per prefix through argv with no
shell; the cap on the inlined diff alone; the section only when N > 0; the
sentence naming the prefixes from the constant; the header counting by reading
back the brief it wrote. 41 tests green on Python 3.14.3 **and** on 3.12.14, the
version CI pins, against 32 on `main`. Eight mutants, each restored
`cmp`-identical, and every one of DESIGN.md's seven claimed properties has a red
mutant behind it. The exclusion is real on `main`'s own history: 3,396,449 →
1,087,805 bytes on `574902c`, re-measured by me, not relayed. And the landing this
change exists for now fits: I built L4b's tree as a commit and measured
**416,662** bytes of inlined diff, **466,003** with a #124-scale banner and log,
against a cap of 800,000 — where without the manifest it is 2.38 MB, three times
the cap.

### This report screened with the repo's own guards, not with a regex of mine

Staged at its landing path (`evidence/doors/code-door-manifest.md`) in my clone,
`SPINE_TEST_WORKER=734`:

- `packages/spine/tests/test_fictional_register.py` — **Ran 12 tests … OK**. That
  is the test whose telephone pattern forced `records-door-143.md`'s marked
  redaction, so this report is screened by the same oracle that refused the
  unredacted one, not by my own judgement of what looks like a phone number.
- `packages/spine/tests/test_corpus.py` — **Ran 53 tests … OK**, with this report
  in the tree.

One thing worth recording for a later reader: a naive `\d{10}` scan of this report
finds one hit, and it is a ten-digit substring **inside a sha256 digest** in
Advisory 4, not an id. `test_fictional_register` passes on the report as staged, so
the repo's own guard — the one that refused the unredacted `records-door-143.md` —
does not read it as a telephone number, and I have not altered a measured digest to
satisfy a regex of my own.

---

# ROUND 2 — the delta (2026-09-10)

Same door, same model (`claude-opus-5[1m]`), same clone, same worker id `734`.
Resumed once by the coordinator to judge the cure of my advisories **2**, **4**
and **7**. I kept round 1's exact bytes at `/tmp/r1-door-734.py` and
`/tmp/r1-test-734.py` (re-hashed: `a8c7cd74…` and `c02ac808…`, the shas I judged),
copied the current package over them and diffed. **No `git stash`.**

**Identity of the delta, measured by me:**

```
80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278  pkg/tools/door.py
a8bc3c0b94b024e321319c213f7b8bb2a364487991856854dcf647abfda8c315  pkg/packages/spine/tests/test_door_verdict.py
```

Both match the shas the resume states. The three carried reports are byte-identical
to round 1 (`621c4b8a…`, `9744f843…`, `4d6177ed…`) and `pkg/` holds the same five
files and no sixth.

## (a) The diff against round 1 — exactly the hunks named

**`tools/door.py`, two hunks, nothing else.**

1. The docstring's manifest sentence gains the carve-out — *"…the sha256 of its
   blob, **and a deletion carries `deleted` and no size or digest** — and its
   bytes never enter the brief…"* — and the four following lines re-wrap because
   the clause displaces them. That is Advisory 7's cure, and it is exactly what
   DESIGN.md said and the docstring had omitted.
2. The name-status call:

   ```python
       paths = git(root, "-c", "core.quotePath=false", "diff", "--name-status", diff_range)
   ```

   with a four-line comment above it naming what it closes (*"the path would fall
   out of both halves and be judged by neither"*). Advisory 2's cure. The comment
   was not itemised in the resume; it is inside the same hunk, it is accurate, and
   it is the right place for it.

**`packages/spine/tests/test_door_verdict.py`, two hunks, nothing else.**

3. `test_the_manifest_carries_the_exact_size_and_digest_once`'s body becomes
   `b"gate capture\r\nsecond line\r\n\xff\r\n" + b"capture line\r\n" * 97` — I
   counted it: 30 + 14 × 97 = **1,388 bytes**, as the resume states — with a
   seven-line comment and the two guard assertions
   `assertIn(b"\r\n", raw, …)` and `assertRaises(UnicodeDecodeError, raw.decode,
   "utf-8")`. Advisory 4's cure.
4. `test_a_non_ascii_capture_is_still_manifested`, new, on
   `evidence/captures/land-capture-é.txt`: manifested once, exact size, exact
   sha256, `assertNotIn("\\303", block, "the path is raw, not C-quoted")`, and the
   body absent from the brief.

No hunk outside those four. Nothing added to `call_harness`, `parse_verdict`,
`exit_code`, `main` or the argparse; `git()`, `blob_bytes` and `commit_exists` are
byte-identical to round 1.

## (b) The suite

| interpreter | result |
|---|---|
| 3.14.3 (job venv) | **Ran 42 tests … OK** |
| 3.12.14 (the CI pin) | **Ran 42 tests … OK** |

42, was 41, was 32 on `main`. Green on both.

## (c) The mutants re-run

Pristine sanity first (**42 … OK**); every mutant restored from a pristine copy and
`cmp`-checked, and the final `tools/door.py` in my clone is
`80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278` — the new
package's own sha.

| # | mutation | round 1 | round 2 |
|---|---|---|---|
| ii-a | digest over the **decoded** text (`git(...).encode()` for `blob_bytes`) | **GREEN** (Advisory 4) | **RED** |
| iii | `MANIFEST_PREFIXES = ("evidence/",)` | RED | **RED**, unchanged: FAIL `test_a_path_outside_the_prefixes_is_never_manifested` |
| ii-c | *my own, new:* a decode that **never raises** (`latin-1`, CRLF folded) — isolates which half of the fixture does the work | — | **RED** |
| ix | *my own, new:* revert the `-c core.quotePath=false` pair | — | **RED** |

**The failure mutant ii-a now produces**, exactly:

```
ERROR: test_the_manifest_carries_the_exact_size_and_digest_once
  File ".../tools/door.py", line 155, in git
    p = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
  ...
  File ".../subprocess.py", line 1098, in _translate_newlines
    data = data.decode(encoding, errors)
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 27: invalid start byte
```

An ERROR, not a FAIL: the mutant cannot even read the blob. Position 27 is the
`\xff` the fixture places there, so the kill is the fixture's, not an accident.

**And the fixture discriminates on both axes, which I checked because one axis
would have been enough to look cured without being cured.** Mutant **ii-c** decodes
with `latin-1` — which never raises — and folds CRLF the way `subprocess`'s
universal-newline translation does. It goes **RED as a FAIL**, on the digest
assertion, not on a decode error. So the `\xff` kills "decode at all" and the
`\r\n` kills "decode lossily but successfully". Advisory 4 is closed properly,
not merely papered.

**Mutant ix** (reverting the `-c` pair) fails
`test_a_non_ascii_capture_is_still_manifested`. The cure has its own witness.

I did not re-run mutants i, iv, v, vi, vii, viii: the delta's only executable
change is the two-element `-c` prefix on one call, and those six bear on lines
byte-identical to round 1, where they were each red.

## (d) The `-c` pair is on the name-status call ALONE

Every invocation of git in `tools/door.py`, grepped, not eyeballed:

```
155:    p = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)   # git()
165:    p = subprocess.run(["git", "-C", root, "show", "%s:%s" % (rev, path)], ...)      # blob_bytes
178:    p = subprocess.run(["git", "-C", root, "cat-file", "-e", sha + "^{commit}"], ...)
223:    paths = git(root, "-c", "core.quotePath=false", "diff", "--name-status", diff_range)
240:                           git(root, "cat-file", "-s", "%s:%s" % (head, path)).strip(),
244:    diff = git(root, "diff", diff_range, "--", ".",
251:    log = git(root, "log", "--format=%H%n%B", log_range)
```

**Line 223 is the only one carrying it.** The inlined `git diff` (244), the size
`cat-file -s` (240), `blob_bytes`'s `git show` (165), `commit_exists` (178) and
`git log` (251) are all byte-identical to round 1. `core.quotePath` governs output
quoting only and none of those four reads a path back out of git's output, so the
narrow placement is not just minimal — it is the correct scope.

**The maker's cosmetic disclosure, confirmed by measurement.** `git()` builds its
failure text from `" ".join(args[:2])`, so I drove a failure of each shape:

```
MEASURED: git -c core.quotePath=false failed (exit 128): fatal: ambiguous argument 'nosuchref...alsono': …
round 1 : git diff --name-status failed (exit 128): fatal: ambiguous argument 'nosuchref...alsono': …
```

**ADVISORY 8 (non-blocking, and the maker disclosed it).** A failure of the
name-status call no longer names the subcommand in the door's own message. It is
cosmetic in the way that matters: git's own `fatal:` text is appended (300 chars)
and still names the range and the fault, so nothing needed for diagnosis is lost,
and the exit code is unchanged at 2. The maker declined to fix it because the fix
moves `git()`, a helper shared by five callers that the charge froze. **I agree
with that call** — widening a shared helper's contract to improve one error string
is exactly the trade a door should refuse.

## (e) The residue — and it is the better of the two failure directions

The maker discloses that `core.quotePath=false` covers non-ASCII bytes only, and
that a name containing `\`, `"` or a control character is still C-quoted and still
missed. **Confirmed, and I measured which way it fails.** One repository, four
captures added under the prefix, run through exactly what the door now runs:

```
=== name-status WITH -c core.quotePath=false (what the door now runs) ===
M	a.md
A	"evidence/captures/back\\slash.txt"
A	evidence/captures/café.txt              <- the cure: raw, matched, MANIFESTED
A	"evidence/captures/ctrl\ttab.txt"
A	"evidence/captures/quo\"te.txt"

=== the inlined diff the door builds (pathspec excluded) ===
diff --git a/a.md b/a.md
@@ -1 +1 @@
-base
+changed

=== capture bytes present in that inlined diff ===
0
```

**The answer to the charge's question: "not manifested and not inlined". Not the
worse case.** Zero capture bytes reach the inlined diff — grep count 0 across all
four names, the three still-quoted ones included. The `:(exclude)evidence/captures/`
pathspec matches on the path git stores, which is unaffected by how git *prints*
it, so the inlining half never misses. Only the `startswith` half, which reads
printed output, can.

**Why "inlined AND unmanifested" is unreachable by this mechanism, not merely
unobserved:** the two halves are keyed on different things — the manifest on git's
*rendered* name-status output, the exclusion on git's *stored* path — and it is
the stored-path half that governs whether bytes enter the brief. A quoting change
can only ever move a path out of the manifest, never into the diff. So the residue
costs a digest, never the cap.

Consequence in the brief: such a path appears in PATHS CHANGED in its quoted form,
is absent from MANIFESTED EVIDENCE, absent from THE DIFF, and the section's `N`
undercounts by one. A judge running §4.7 check 2 sees a captures path in neither
half and refuses. **Fails toward refusal, as before.**

**ADVISORY 9 (non-blocking) — supersedes and narrows Advisory 2, which is
otherwise closed.** *Reach, measured:* zero paths in the tree at `d859d82` contain
`\`, `"` or a control character (`git ls-files -z | grep -E '[\\"]|[[:cntrl:]]'` →
empty), and zero of L4b's 35 staged captures do. *The structural cure, if anyone
wants it later, is one flag and a re-shaped parse, not a second special case:*
`--name-status -z` prints every path raw for every character class, which I
measured —

```
M|a.md|A|evidence/captures/back\slash.txt|A|evidence/captures/café.txt|A|evidence/captures/ctrl<TAB>tab.txt|A|evidence/captures/quo"te.txt|
M|a.md|R100|evidence/pending.txt|evidence/captures/moved.txt|          (NUL shown as |)
```

— NUL-separated, nothing quoted, and the rename still legible as
`R<score>`, old, new. That would retire `core.quotePath` and the whole quoting
question in one move. It is **not** required for this landing: the reach is zero
and the failure direction is safe. Naming it so the next maker does not add a
third special case instead.

## Round-2 ledger

**Round-2 defects: none.**

| round-1 advisory | state after the delta |
|---|---|
| **2** — C-quoted path missed by `startswith` | **CURED for non-ASCII**, with its own test and its own red mutant; narrowed to **Advisory 9** (`\`, `"`, control chars), reach measured zero, fails toward refusal |
| **4** — bytes-vs-decoded-text unwitnessed | **CURED**, and cured on both axes (mutants ii-a RED as ERROR, ii-c RED as FAIL) |
| **7** — docstring omits the deletion carve-out | **CURED**, prose now matches the code |
| **1** and **6** — stale figures in DESIGN.md | **CURED by the coordinator**; I re-read the file: identity **9,922**, carried reports **259,251 as landed**, and line 10 now names the redaction |
| **3** — rename into the prefix inflates the inlined diff | **open, untouched**, as the maker says. Unreachable in L4b (all 35 captures are adds) |
| **5** — `rubric()`'s `ResourceWarning` | **open, untouched**, `main`'s line |

**New round-2 advisories: 8** (the `git()` failure string, disclosed by the maker,
and I endorse not fixing it) and **9** (the narrowed quoting residue).

Check 4's arithmetic is unchanged by the delta — `tools/door.py` grew by 61 bytes
and the test file by 1,674, neither in L4b's diff — so **L4b still fits**:
416,662 inlined, 466,003 with a #124-scale banner and log, against 800,000.

The maker's DELTA section is accurate everywhere I checked it, including the part
that reports its own error: its first guard assertion
(`len(raw) != len(raw.decode("utf-8", "replace"))`) is indeed false at 1,388 ==
1,388, and the suite caught it. A maker that publishes the assertion it got wrong
is a maker whose other claims cost me less to check.

Re-screened at its landing path with the repo's own guards, not a regex of mine:
`test_fictional_register` **Ran 12 … OK**, with this round-2 section in the file.
No `__pycache__` or `.pyc` under `build/manifest/`. The founder's checkout is
clean and on `main`. No `git stash`, no `pkill`, no sealed path opened. Neither
retired string appears in this report (re-checked with `ast` after writing this
section).

CODE SAFE
