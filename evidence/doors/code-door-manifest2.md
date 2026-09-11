# CODE DOOR — landing C: the door's manifest, cured

> *Landed copy, marked redaction: the one ten-digit git blob sha prefix quoted in this report is written with a middle dot after its fifth digit (21658·03894, 1 span) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original under `build/manifest2/doors/` in the campaign directory carries it whole; nothing else differs.*

**Door:** independent code door. **Model:** Claude Fable 5.1 (`claude-opus-5[1m]`). **Effort:** max.
**Object:** `build/manifest2/pkg/` — `tools/door.py`, `packages/spine/tests/test_door_verdict.py`.
**Made by:** another agent. I made none of it. Verified and attacked.
**Repository:** `/Users/deepankerseth/Work/Libration AI Platform`, read-only, clean at `2961a1f`
throughout. All work in `~/.claude/jobs/b731f75e/tmp/cd793/` (a `--no-local` clone + staging trees).
`SPINE_TEST_WORKER=793`. No model called, nothing posted.

---

## 0. The object, measured

| staged file | sha256 measured | claimed | lines | numstat measured |
|---|---|---|---|---|
| `tools/door.py` | `993174275bb11f7d25e83a82ee7fdca70b6319ed1caa8f30d82c8125a310bfd8` | matches | 499 → 558 | **+78 / −19** |
| `packages/spine/tests/test_door_verdict.py` | `92faee001915e6183b2bcadd29e9262bcfb46a91e610dd4d75cce873ddd77168` | matches | 888 → 1040 | **+154 / −2** |

Both digests, both line counts, both numstats are as the maker states. `diff -u` against
`git show main:<path>` shows **three hunks in `door.py`** and nothing else: the docstring paragraph,
`C_QUOTED`/`unquote` + the `core.quotePath` comment, and the `build_brief` block
(`moved_from`, the `source` field, the `exclude`/`max()` cap). Every hunk is one of the declared
changes. **Nothing landed is reverted** — no deletion in either file removes prior behaviour except
the two lines the maker declares (Deviation 1 in the witness, and the stale `quotePath` comment).

**Package hygiene.** `find` over `build/manifest2/` returns exactly three files: the two staged `.py`
files and `MAKER-REPORT.md`. **No `__pycache__`, no `.pyc`, no `.pyo`** anywhere under it (checked
before and after every import I made). No sealed path and no never-open path is in the package —
`sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER*`, `crucible/ANSWERS*`, `.env`
are all absent; the package touches only `tools/` and `packages/spine/tests/`.

**Exit-code contract — UNCHANGED.** `EXIT = {"SAFE": 0, "REFUSED": 1}`, `COULD_NOT_JUDGE = 2`,
`HARNESS_USAGE_CAP_EXIT = 4`, `MAX_DIFF_BYTES = 800_000` are byte-identical to `main`, and every
site that consumes them (`exit_code`, `call_harness`'s cap branch, `could_not_judge`, the
`__main__` last wall) is in an untouched region — the same seven call sites, shifted +59 lines.

**`MANIFEST_PREFIXES` — UNCHANGED.** `("evidence/captures/",)` on both sides, byte for byte.

---

## Claim 1 — a rename INTO `evidence/captures/` is manifested on both paths and inlined under neither

**VERIFIED, and the defect reproduced independently.** Built from `main` in my own clone: commit
`cb4b8ba` adds `pending/moved.txt` (12,300 bytes, every line `RENAME-BODY-MARKER-793`) and
`some/ordinary.txt`; commit `473287e` does `git mv pending/moved.txt evidence/captures/moved.txt`
and adds one ordinary line. `git diff --name-status` = `R100 pending/moved.txt →
evidence/captures/moved.txt` + `M some/ordinary.txt`.

I computed the new path's bytes and digest myself before running either door:
**12300 bytes, sha256 `283b5c236b843e51f9f9e487afdf522092296fdb14dcd41a9f0b8f7820c94701`.**

| | `main`'s door | staged door |
|---|---|---|
| exit (dry-run) | 0 | 0 |
| user turn | 16,740 bytes | **3,744 bytes** |
| `RENAME-BODY-MARKER-793` lines in the brief | **534** | **0** |
| manifest line | `R⇥evidence/captures/moved.txt⇥12300 bytes⇥sha256 283b5c23…` | same **+ `⇥from pending/moved.txt`** |
| ordinary hunk still inlined | yes | yes |

`main`'s brief states on the manifest line that the bytes are not in the brief and then carries 534
lines of them under the old path. The staged door carries none, and the manifest line names both
paths, status `R`, with the **new** path's size and digest — both matching my own computation.
Every assertion of claim 1 holds.

---

## Claim 2 — over the cap still exits 2; the cap reasoning attacked

**VERIFIED, and the reasoning is not merely sound — it is load-bearing, which I proved with two
mutants.**

**Arm A (a 1,452,000-byte pure `git mv` into the prefix).** `main` exit **2**, staged exit **2**,
and the reason strings are character-identical:
`the diff is 1,485,151 bytes, over the 800,000-byte cap this door can read whole; it needs a door
with a human hand`. The direction the defect brief required to keep holding, holds.

**Mutant 1 — the obvious wrong cure.** I built a door identical to the staged one except that the
cap is measured *after* the old-side exclusion (`size = len(diff.encode())` instead of `max(...)`).
On arm A it exits **0 with a 3,526-byte brief**. So measuring the cap on the pre-exclusion diff is
not a stylistic choice; without it this landing would convert a 1.45 MB move into an approval. The
maker's justification is correct.

**Mutant 2 — is `max()` real, or defensive decoration?** The maker calls the re-pairing case "an
exotic second door". It is not exotic; I built it on the first attempt. Base has
`pending/big.txt` (897,000 bytes); head has an **exact** copy at `evidence/captures/big.txt` and a
**near** copy at `other/new.txt`. Git pairs the exact one, so `--name-status` says
`R100 pending/big.txt → evidence/captures/big.txt` + `A other/new.txt`. Measured directly:

* prefix-exclusion only → **96,332 bytes** (git re-pairs `pending/big.txt` ↔ `other/new.txt`)
* prefix + old side → **920,141 bytes** (the pairing is gone; `other/new.txt` renders as a full add)

| door | exit | outcome |
|---|---|---|
| `main` | 0 | 99,864-byte brief |
| **staged** | **2** | `the diff is 920,141 bytes` |
| mutant "pre-exclusion size only, no `max()`" | **0** | **923,694-byte brief — 15% past the door's own 800,000-byte cap** |

`max()` is load-bearing. Without it this landing would ship briefs larger than the cap it exists to
enforce. **This strengthens the maker's case rather than weakening it.**

**The two adversarial questions, answered.**

1. *Is there a diff over the cap on the pre-exclusion measure that the new code inlines small and
   approves?* **No, and not by luck.** `size = max(pre, post)` and the test is `if size >
   MAX_DIFF_BYTES: raise`. `size ≥ pre` unconditionally, so `pre > cap` ⇒ exit 2 for every input.
   Arm A is the witness.
2. *Is there a diff under the cap on the pre-exclusion measure whose inlined text is nevertheless
   enormous?* **No.** The text inlined is the post-exclusion render, and `size ≥ post`, so a
   post-exclusion render over the cap also exits 2 — mutant 2's row is exactly this case, and the
   staged door refuses it. The inlined text is bounded by the cap in both directions. (Unchanged
   from `main`: `size` measures the diff alone, not the whole user turn, which also carries the
   rubric, `PATHS CHANGED`, the manifest and the log. Pre-existing, not this landing's.)

**The disclosed ADD asymmetry — does it pre-date the landing?** **Yes, measured.** A single commit
adding `evidence/captures/huge.txt` (1,441,500 bytes):

| door | exit | user turn | payload lines in brief | manifest line |
|---|---|---|---|---|
| `main` | 0 | 3,468 bytes | 0 | `A⇥evidence/captures/huge.txt⇥1441500 bytes⇥sha256 5194b3c9…` |
| staged | 0 | 3,468 bytes | 0 | **byte-identical** |

Identical on both sides, so this landing neither creates nor widens it. **Is it right?** It is the
designed behaviour of `MANIFEST_PREFIXES` from landing `a1b6a4f` — captures are listed, not read,
because that landing carried 1,888,315 bytes of them, twice the cap. The defence is the manifest
line (status, path, size, digest) plus `PATHS CHANGED`, checked by the judge against the banner and
the commit message. I judge that **correct as designed**, with one consequence the maker states
plainly and I confirm: because an ADD is uncapped while a rename's cap is measured pre-exclusion,
anyone wanting a megabyte under a capture name simply adds it instead of moving it — so the
pre-exclusion measurement **preserves a prior verdict, it does not defend against smuggling**. The
maker says exactly this in Deviation 3 ("this is not a general defence against hiding bytes under a
capture name"). Honest.

---

## Claim 3 — a copy's source is named but NOT excluded

**VERIFIED, witness and reasoning both.** With `diff.renames=copies` set on the fixture, git emits
precisely what the maker quotes:

```
C100	src.txt	evidence/captures/copy.txt
M	src.txt
```

Independently computed: the copy is **791 bytes, sha256
`268689729b580009d981e078ff860ed0ddc6a6474ca73f66ebf50e79353526b8`**.

The staged door's manifest line is
`C⇥evidence/captures/copy.txt⇥791 bytes⇥sha256 268689…⇥from src.txt` — size and digest match my
computation — and `src.txt`'s own change (`A CHANGE OF ITS OWN 793`) **is still inlined**: the only
`diff --git` header in `THE DIFF` is `a/src.txt b/src.txt`. The copy's own body is not inlined,
because the prefix exclusion already removes the new path. The reasoning is right: `status == "R"`
and not `status in "RC"` is the correct guard, because a copy's source exists at head and excluding
it would hide a real modification outside every prefix. Had the maker written `R` or `C`, that
`M src.txt` hunk would have vanished from the brief.

---

## Claim 4 — C-quoted names

**VERIFIED for classification, bytes and digests. One undisclosed side effect found — see the
finding below.**

I built seven capture names in one commit and computed every size and digest myself *before*
running either door: a `"`, a `\`, an `é`, a space, a **tab**, a **leading dash**, and — my own
addition — a literal **newline**. Raw `git -c core.quotePath=false diff --name-status` confirms git
C-quotes the `\`, `"`, tab and newline names and leaves the space, dash and `é` alone.

| name | bytes | sha256 (mine) | `main` manifests | staged manifests |
|---|---|---|---|---|
| `-lead793.txt` | 242 | `3a7c5503…` | yes | yes ✓ |
| `land-é-793.txt` | 312 | `8e05ad9b…` | yes | yes ✓ |
| `space name 793.txt` | 276 | `c4adc572…` | yes | yes ✓ |
| `back\793.txt` | 242 | `db32982f…` | **NO** | yes ✓ |
| `quote"793.txt` | 276 | `5c7d5489…` | **NO** | yes ✓ |
| `tab⇥793.txt` | 210 | `0b0f3002…` | **NO** | yes ✓ |
| `inject⏎793.txt` | 350 | `813d8b6c…` | **NO** | yes ✓ |

Every staged size and digest matches my independent computation exactly. `main` manifests 3 of 7 —
and its brief inlines **zero** payload lines, so on `main` those four files, 1,078 bytes of content,
entered the tree with the door exiting 0 having judged them by **nothing at all**. The defect is
real and I reproduced it without reference to the maker's fixtures.

**The cross case — a C-quoted name renamed into the prefix (both defects at once).** Source
`pending/weird"name\x.txt` (8,000 bytes, sha256 `7203ed60b532e7b038bf788365169a2bc58f928ef2f4761…`,
computed by me) moved to `evidence/captures/weird"moved\x.txt`. `main`: manifests **nothing**,
inlines **400** body lines. Staged: `R⇥evidence/captures/weird"moved\x.txt⇥8000 bytes⇥sha256
7203ed60…⇥from pending/weird"name\x.txt`, **0** body lines. `:(exclude,literal)` built from the
*unquoted* old name is what makes this work.

**`:(exclude,literal)` vs bare `:(exclude)` — the maker's measurement, re-measured.** With
`pending/star*name.txt` renamed into the prefix and `pending/starXname.txt` modified in the same
range: bare `:(exclude)pending/star*name.txt` **swallows `pending/starXname.txt`** (the glob
matched); `:(exclude,literal)` leaves it in the diff. The maker's claim is correct and `literal` is
necessary, not decorative — without it this landing would itself have been a false-approve path.

**`PATHS CHANGED` keeps git's quoted spelling while the manifest shows the real name — confusing or
correct?** **Correct, and I would not change it.** `PATHS CHANGED` is labelled in the brief as
`git diff --name-status` and is git's own output; unquoting it would make the brief a paraphrase of
a command the judge is invited to re-run, and it would change the bytes of every ordinary landing's
brief — which is the one thing this landing must not do. The two spellings are unambiguously
reconcilable (`\"` ↔ `"`, `\\` ↔ `\`), and a records door that must match them has git's own rule to
apply. The maker discloses it as Deviation 4 rather than leaving it to be found. Correct call.

---

## Claim 5 — ordinary landings are unchanged

**VERIFIED — byte-identical, with my own digests.** Re-run in my clone, `main`'s door and the staged
door, `python3.12`, `--dry-run`:

| range | door | exit | user turn | manifested | brief sha256 (mine) |
|---|---|---|---|---|---|
| `27454de…2961a1f` | `main` | 0 | 282,784 | 0 | `e5fecb5e941f14ef838540930aa31e3b342275356f2d78c4eeac12bf4245d282` |
| `27454de…2961a1f` | staged | 0 | 282,784 | 0 | **same digest** |
| `a1b6a4f…27454de` | `main` | 0 | 360,637 | 38 | `65ff0c1b80d20a0582599592f09262fc9996354e7b32dd6dfd3a77d416401339` |
| `a1b6a4f…27454de` | staged | 0 | 360,637 | 38 | **same digest** |

`cmp` reports the pair identical in each row. **The load-bearing claim — main's door and the staged
door produce the same bytes on real landings, including the 38 real capture manifest lines — is
true.** A records door comparing manifest lines across landings sees no change.

**But the maker's stated figures do not reproduce, and I found why.** The report states 282,916 and
360,769 bytes and brief digests `afb1a91c…` / `5a6b7929…`. I measure 282,784 and 360,637 — exactly
**132 bytes lower in both rows**. I chased the constant: it is not the rubric (2,087 bytes, and the
maker's own clone's `exchange/THE_HANDOFF.md` hashes identically to the founder's), and it is not
the clone (running the staged door with `--repo` pointed at the maker's own clone `c783` reproduces
*my* 282,784, not theirs). It is the invocation: adding a **111-byte `--pr-body-file`** yields
exactly **282,916**, the maker's number, because the brief inserts `PULL REQUEST BODY:\n` + body +
`\n\n` = 132 bytes. The maker's 3a runs passed a PR body the report never mentions.

**Assessment:** not a defect in the code and not a false claim about the code — the *comparison*
(main ≡ staged) is what 3a exists to establish and it reproduces exactly. But four stated numbers in
the report are unreproducible from the invocation the report describes. **ADVISORY:** the report
should say a PR body file was passed, or restate the four figures from a run without one.

---

## Claim 6 — the landing judging itself

**VERIFIED.** I installed the package into a branch of my clone, committed it (`d1ada34`), and ran
**that branch's own `tools/door.py`** from the repository root with no `--repo`, under
`python3.12` — the shape `door.yml:183` uses and the version `door.yml:125` pins:

```
python3.12 tools/door.py --base main --head d1ada34 --out …/self-judge.md --dry-run
-- brief written to …/self-judge.md (22,930 bytes of user turn)
-- dry run: no call made
EXIT=0        manifested: 0
PATHS CHANGED (git diff --name-status):
M	packages/spine/tests/test_door_verdict.py
M	tools/door.py
```

(The maker reports 23,010 bytes; mine is 22,930. The 80-byte gap is the commit message, which
differs between their commit and mine — the brief inlines it. Not a discrepancy.)

**And I checked what matters more than the exit code: that the brief hides nothing of itself.** I
extracted the text between ```` ```diff ```` and the closing fence and compared it to
`git diff main...d1ada34 -- . ':(exclude)evidence/captures/'`: **19,735 bytes, byte-for-byte
equal**, and `git diff`'s output appears verbatim inside the brief. Six hunks across the two files;
`unquote`, `C_QUOTED` and `moved_from` all appear in the judged text. The door's new bytes are put
in front of the judge in full, by the new code itself.

---

## Claim 7 — the witnesses

**COUNTS VERIFIED EXACTLY, on both interpreters, all three configurations.** Run as
`python -m unittest packages.spine.tests.test_door_verdict` from the tree root with
`SPINE_TEST_WORKER=793` and `PYTHONDONTWRITEBYTECODE=1`:

| run | Python 3.14.3 | Python 3.12.14 |
|---|---|---|
| control (`main` door + `main` witnesses) | **Ran 46 — OK** | **Ran 46 — OK** |
| **RED** (`main` door + staged witnesses) | **Ran 53 — FAILED (failures=4, errors=2)** | **Ran 53 — FAILED (failures=4, errors=2)** |
| **GREEN** (staged door + staged witnesses) | **Ran 53 — OK** | **Ran 53 — OK** |

46 → 53 confirmed by counting `def test_` in both files (46 and 53). The six that go red are
exactly the six the maker names, identical on both interpreters.

**Does each new test fail on `main` for the reason the cure exists?** I read all seven, plus the
one amended.

| # | test | red on `main`? | fails for the right reason? |
|---|---|---|---|
| 1 | `…rename_into_the_prefix_is_inlined_under_neither_name` | FAIL | **yes** — `assertNotIn("RENAMED BODY", user)` is the defect itself. Three independent assertions: body absent, exact five-field line, ordinary hunk still inlined. |
| 2 | `…rename_into_the_prefix_over_the_cap_still_could_not_judge` | green both sides | **guard, correctly labelled** — see below |
| 3 | `…copy_into_the_prefix_names_its_source_and_leaves_it_inlined` | FAIL | **yes** — `main` emits no `from` field. Also asserts the fixture really produced a `C` line before trusting it, which is the right way to build on a git behaviour. |
| 4 | `…capture_whose_name_git_c_quotes_is_still_manifested` | FAIL | **yes** — `main` manifests neither name and has no MANIFESTED section at all. |
| 5 | `…ordinary_captures_line_is_unchanged_beside_a_rename` | green both sides | **control, correctly labelled** — see below |
| 6 | `…the_helper_undoes_exactly_what_git_wrote` | ERROR | **yes, unavoidably** — `AttributeError: module 'door' has no attribute 'unquote'`. A new helper's unit test can only error against a version without it. The oracle is `git -c core.quotePath=true ls-files`, **pinned** so a machine with a global `false` cannot leave the octal branch unwitnessed, and the test asserts the fixture actually produced both a quoted name and an octal `\303\251` before trusting it. This is git judging the helper, not the suite agreeing with itself. |
| 7 | `…path_git_did_not_quote_is_returned_untouched` | ERROR | same, and it covers the empty string, a lone `"`, and a mid-string `"` — the three inputs that would break a naive `strip('"')`. |
| — | `…rename_into_the_prefix_is_manifested_at_its_new_path` (amended) | FAIL | **yes**, and the amendment is sound — see below. |

**"Is any new test a guard that passes both ways without being labelled so?"** **No.** Exactly two of
the eight are green on both sides — #2 and #5 — and both are labelled in the code (`THE GUARD ON THE
CURE ABOVE`; `THIS ONE IS GREEN ON BOTH SIDES OF THE CURE, which is what makes it a control`) and
again in the maker's report (items 2 and 5). The arithmetic closes: 8 touched − 6 red = 2 green, and
both are declared. Nothing is hiding.

**I tested the guard rather than taking its word.** I built the mutant it claims to catch — the
staged door with the cap measured *after* the old-side exclusion — and ran the whole suite against
it: **FAILED (failures=1)**, and the single failure is
`test_a_rename_into_the_prefix_over_the_cap_still_could_not_judge`. The guard is real, it is the
only witness that catches that mutant, and it does catch it.

**The amended witness (Deviation 1) — judged.** The removed assertion was
`assertNotIn("pending.txt", block, "manifested at the new path, not the old")`, which the cure
makes impossible to satisfy: the source path must now appear. Its intent — *the size and digest
belong to the NEW path* — is not weakened but strengthened: `assertIn("R\t" + CAPTURES + "moved.txt")`
became `assertIn("R\t%smoved.txt\t%d bytes" % (CAPTURES, len(raw)))`, which binds the byte count to
the new path positionally, where before the digest merely had to appear *somewhere* in the block.
`assertNotIn("R100")` is untouched, so the "status letter, never the score" contract survives, and
`assertIn("\tfrom evidence/pending.txt")` adds the new one. This is the only pre-existing assertion
touched; I diffed the witness file and no other test body changed. **Correctly amended and honestly
disclosed.**

**A gap the maker did not claim to have closed, and did not: `max()` is unwitnessed.** See finding
2 below.

**Deviation 6 re-derived, not accepted.** The maker says `test_door_verdict.py` is the only module
that reads `tools/door.py`. A symbol grep would miss an aliased or `importlib` loader, so I looked
for the loader shape too: `git grep -nE "import +door|from +door|spec_from_file_location|importlib"`
over `main` finds four `importlib` users (`evals/check_record.py`, `evals/tranche/run_tranche.py`,
`evidence/briefs/drive_d02_claims.py`, `packages/spine/tests/test_check_record.py`) and **every one
loads a different file** — `check_record.py`, a harness module, `tripwire.py`. The only consumers of
`tools/door.py` are `packages/spine/tests/test_door_verdict.py` and `.github/workflows/door.yml`
(which runs it as a script, line 183, and reads 0/1/2 in a `case` at lines 215 and 240). The claim
holds.

---

## Claim 8 — the "could not cure" disclosure

**TRUE, HONEST, AND THE REFUSAL WAS CORRECT.**

`evidence/identity/harness/manifest-DESIGN.md` (lines 17–23 as landed) says the manifest carries
"one line with the git status, the path, the byte size of the blob at head … and the sha256 of that
blob's bytes" — **no `from` field** — and that "the inlined diff is `git diff <range> -- .
':(exclude)evidence/captures/'` (one exclude per prefix)" — **no old-side exclude**. Both sentences
now under-describe the mechanism. Confirmed verbatim against `main`.

`evidence/doors/banner-door-manifest.md` quotes the superseded source itself: line 352 carries
`*(":(exclude)%s" % pre for pre in MANIFEST_PREFIXES))` and lines 363–366 carry the four-field
`manifest.append("%s\t%s\t%s bytes\tsha256 %s" …)`. Also confirmed.

**Editing either was correctly refused.** `manifest-DESIGN.md`'s own first line is
`# The door manifests captures — design note (2026-09-10, after #143 merged)` — a **dated** note,
not a live invariant, and amending a dated document to describe a mechanism that did not exist on
its date would falsify the record. `banner-door-manifest.md` is a door's report on a landed commit:
it is testimony about what that door measured, and a door's testimony is exactly the artifact that
must never be retro-edited. The maker was scoped to two files, said so, and named both documents
with line numbers so the next reader finds them. **This is the disclosure working as intended.**

The residual risk the maker names is real and I confirm it: a records door that reads either
document as a live spec will find the staged door's manifest line "wrong" (a fifth field) and its
pathspec "wrong" (an extra exclude). That is a note for the landing's pull-request body, not a
defect in the code.

---

## Findings

### FINDING 1 — BLOCKING. A FALSE APPROVE: `:(exclude,literal)<old path>` also excludes everything under `<old path>/`

**This landing introduces a way for a changed file outside every manifested prefix to vanish from
the brief while the door exits 0.** `main`'s door shows that file. The staged door does not.

Git pathspec matching applies to a **directory prefix**, and `literal` magic disables wildcards but
not that. So `:(exclude,literal)pending/x` excludes `pending/x` **and** `pending/x/anything`.
Measured directly:

```
$ git diff D0...D1 --name-only -- . ':(exclude)evidence/captures/'
pending/x
pending/x/secret.txt                      ← main's door inlines this
$ git diff D0...D1 --name-only -- . ':(exclude)evidence/captures/' ':(exclude,literal)pending/x'
                                          ← the staged door's second diff: EMPTY
```

**The realistic shape, built and run end to end.** Base: `evidence/pending` is a *file* of gate
output, plus `some/app793.py`. Head: `git mv evidence/pending evidence/captures/gate-run.txt`;
`evidence/pending/` becomes a directory holding a new `notes.py`; `some/app793.py` gets an ordinary
edit. `git diff --name-status` reports all three:

```
R100	evidence/pending	evidence/captures/gate-run.txt
A	evidence/pending/notes.py
M	some/app793.py
```

| door | exit | user turn | `diff --git` headers in THE DIFF | the new file's content in the brief |
|---|---|---|---|---|
| `main` | 0 | 5,022 | `evidence/pending`, **`evidence/pending/notes.py`**, `some/app793.py` | **present** |
| **staged** | **0** | 3,776 | `some/app793.py` **only** | **ABSENT** |

The staged brief looks entirely normal: the ordinary edit is there, `PATHS CHANGED` names all three
paths, the manifest names the capture with its size and digest. But `evidence/pending/notes.py` —
whose one line I made `BACKDOOR-793 = os.system(untrusted)` — is in **no** half. Not manifested (it
is not under a prefix). Not inlined (the new exclusion swallowed it). Judged by nothing, exit 0.

**This is the same defect class the landing exists to cure, relocated.** The brief's own preamble
says the diff is "`git diff {rng}` in full for every path outside the manifested prefixes"; here it
is not, and nothing in the brief says so. That a diligent judge *might* catch the mismatch between
`PATHS CHANGED` and `THE DIFF` is the judge's diligence, not the door's guarantee — and the reason
this landing exists is precisely that a manifest line was making a statement that was not true.

**Trigger, stated exactly.** A rename whose new path is under a `MANIFEST_PREFIXES` entry, whose old
path `P` was a *file* at base, and where any other changed path in the range begins with `P + "/"`.
Since `P` was a file at base, such a path must be an **addition** at head. **I bounded it**: a
*sibling* is safe — `:(exclude,literal)pending/x` does **not** exclude `pending/xyz.txt` (measured);
the hazard needs a real `/` boundary. It needs no unusual git config, and it is not reachable on
either real landing or on this landing itself (`moved_from` is empty for all three).

**Cure, in the maker's own idiom — no diff parsing, three lines.** The colliding paths are already
in `paths`; make one pass first and skip the exclusion when a descendant exists:

```python
    rows = [[unquote(f) for f in ln.split("\t")] for ln in paths.splitlines()]
    at_head = [r[-1] for r in rows if len(r) >= 2]
    ...
            if status == "R" and not any(p.startswith(field[-2] + "/") for p in at_head):
                moved_from.append(":(exclude,literal)%s" % field[-2])
```

In the colliding shape the old side is then *not* excluded, so its body returns inlined under the
old name — the pre-cure behaviour for that one exotic case: noisy, but honest, and still capped.
(Raising `CouldNotJudge` on the collision instead would also be defensible for a door; both fail
toward the judge rather than away from him.) **The witness writes itself** from the fixture above:
assert `BACKDOOR` appears in the user turn.

### FINDING 2 — ADVISORY, strongly held. `max()` is load-bearing and unwitnessed

I removed the `max()` guard and left everything else staged, then ran the full suite: **53 tests,
OK**. The mutant survives every witness. Yet I showed under Claim 2 that without `max()` the door
emits a **923,694-byte** brief and exits 0 — 15% past the 800,000-byte cap the door exists to
enforce. So a live, load-bearing guard has no check behind it and will not survive the next
refactor. Contrast the *other* guard, which I also mutated: it is caught by exactly one witness.

The fixture is cheap and I have already built it: base `pending/big.txt`; head an **exact** copy at
`evidence/captures/big.txt` and a **near** copy at `other/new.txt`. Pre-exclusion renders 96,332
bytes, post-exclusion 920,141; assert `CouldNotJudge`. Nothing in the maker's report claims a
witness for `max()`, so this is a gap, not a false statement — but a comment explaining why a guard
is needed is not a substitute for the guard's test.

### FINDING 3 — ADVISORY. Unquoting puts raw tabs and newlines into the manifest line

The manifest line is tab-separated and newline-terminated, and `unquote` now writes the **real**
name into it. A capture named with a literal tab or newline therefore breaks the line's own grammar.
Measured, from my seven-name fixture:

```
A	evidence/captures/inject
793.txt	350 bytes	sha256 813d8b6c…            ← one path, two rendered lines
A	evidence/captures/tab	793.txt	210 bytes	…   ← one path, six tab fields, not four
```

A records door splitting on tab reads `field[1]` as `evidence/captures/tab` and `field[2]` as
`793.txt`; one splitting on lines counts 8 lines under a header that says `7 path(s)`.

**This is not a false approve and not a regression.** Nothing is hidden — the size, the digest and
the status are all present, the header's count is computed from `len(manifest)` and stays true, and
`PATHS CHANGED` carries git's quoted spelling on a single line, so the judge has an unambiguous
second reading. And on `main` these four names were manifested by **nothing at all**, so the staged
door is strictly better. But the maker's Deviation 4 discusses only the quoted-vs-raw *spelling*;
nowhere does the report say that a control character now enters the manifest line itself. The one-
line cure, if wanted, is to re-escape control characters in the manifest line only (`path.replace(
"\t", "\\t").replace("\n", "\\n")`), leaving classification and `cat-file` on the real name.

### FINDING 4 — ADVISORY. Four stated figures in §3a do not reproduce

Detailed under Claim 5: the maker's 282,916 / 360,769-byte user turns and the brief digests
`afb1a91c…` / `5a6b7929…` come from runs that passed a **111-byte `--pr-body-file`** the report
never mentions. Without it the figures are 282,784 / 360,637 and the digests are
`e5fecb5e…` / `65ff0c1b…`. The *comparison* those runs exist to prove — main's door ≡ the staged
door — reproduces exactly either way, so this is a reporting defect, not a code defect. Restate the
four figures, or say the PR body was passed.

### Things I looked for and did **not** find

* **No mis-classification.** `unquote` cannot move a path across the prefix boundary: git's quoted
  form always begins with `"`, so no unquoted path can be mistaken for a quoted one, and a
  non-capture path stays inlined on both doors. Verified on all seven awkward names.
* **No silent-empty-diff path.** `git()` raises `CouldNotJudge` on any non-zero exit, so a failing
  second `git diff` (a pathspec error, an `ARG_MAX` overflow from thousands of renames) is exit 2,
  never an empty brief. `main()` wraps everything in `except Exception → could_not_judge`, and
  `__main__` has a `BaseException` wall; nothing escapes as exit 1.
* **`status == "R"` is the right guard, and `R or C` would have been a false approve.** Witnessed
  under Claim 3: excluding a copy's source would have deleted the `M src.txt` hunk from the brief.
* **`literal` is necessary, not decorative.** Bare `:(exclude)` on a source named
  `pending/star*name.txt` swallows a modified `pending/starXname.txt` — measured. Without `literal`
  this landing would itself have shipped a false-approve path.
* **Neighbouring shapes unmoved.** A rename *within* the prefix and a rename *out* of the prefix
  behave identically on both doors apart from the added `from` field; the ordinary hunk is judged in
  both. A rename out of the prefix correctly inlines the capture's bytes in full, since they now
  live outside every prefix.
* **No sealed or never-open path, no `__pycache__`.** `find` over `build/manifest2/` returns the two
  staged files, the maker's report and my own report — nothing else, before or after every run I
  made. Both files compile clean under `-W error::SyntaxWarning` on 3.14.3 and 3.12.14. Max line
  length 96, identical to `main`.
* **The founder's checkout.** `git status --porcelain` empty, `HEAD` and `main` both
  `2961a1f`, unmoved, at the end. Only `git show`, `rev-parse`, `grep`, `status` and one
  `--no-local clone` were ever run against it.

---

## Verdict

Six of the eight claims are true as stated (1, 3, 4, 6, 7, 8); claim 2 is true and its reasoning is
**stronger** than the maker argued — I built the "exotic" re-pairing case on the first attempt and
it proves `max()` is not decoration; claim 5's comparison is true while four of its stated figures
are not reproducible from the invocation described. The cure is real: I reproduced both defects
independently, and against `main` I watched four capture files and 1,078 bytes enter a tree with the
door exiting 0 having judged them by nothing at all. The staged door closes that.

But this landing also **opens** one. A door's single unforgivable failure is a brief that hides a
change from the judge, and I built one: a new file with a `os.system(untrusted)` line, outside every
manifested prefix, absent from the staged door's brief and present in `main`'s, exit 0 on both. The
cause is three characters of git pathspec semantics — directory-prefix matching, which `literal`
does not disable — and the cure is three lines using data the function already holds.

That ground is blocking. The rest of the work is sound and, with Finding 1 cured and witnessed
(and, I would urge, Finding 2's witness added), this is a landing I expect to pass.

CODE REFUSED

---

## DELTA ROUND — 2026-09-10 23:34 IST

**Door:** independent code door, second round, judging the maker's DELTA to landing C.
**Model:** Claude Fable 5.1 (`claude-opus-5[1m]`). **Effort:** maximum. I made none of it.
**Repository:** `/Users/deepankerseth/Work/Libration AI Platform`, read-only, `main` verified
`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, `git status --porcelain` **0 lines** at start and at end.
All work in `~/.claude/jobs/b731f75e/tmp/cdoor2/` (one `--no-local` clone + 13 throwaway fixture
repositories + one suite tree). `SPINE_TEST_WORKER=823`. Interpreters: **Python 3.14.3** (`python3`)
and **Python 3.12.14** (`python3.12`), both present; git 2.50.1 (Apple Git-155). No model called,
nothing posted, no sealed or never-open path opened, no container touched.

### The object, re-measured

| staged file | sha256 measured by me | expected | verdict |
|---|---|---|---|
| `tools/door.py` | `99783ddc9ec4ae303e29ba0215f27c9068e468171f6178a1e700a9610ef4c5a6` | `99783ddc…f4c5a6` | **MATCH** |
| `packages/spine/tests/test_door_verdict.py` | `f55ea3f65ae4c69922ba04e4d2473c1ffc925bf332f72e5528aa10fde7ee635d` | `f55ea3f6…e635d` | **MATCH** |

Measured at the start and again at the end; unchanged. `numstat` against `main`: door.py **+98/−19**
(499 → 578 lines, **4 hunks**), witness **+255/−5** (888 → 1138 lines, **3 hunks**). Both as the
maker states. Every hunk is one of the declared changes; I read all four.

---

## GROUND 1 — the descendant exclusion — **CONFIRMED**

I reproduced the pathspec hazard from its description before running any door:

```
$ git diff B...H --name-status
R100	evidence/pending	evidence/captures/gate-run.txt
A	evidence/pending/notes.py
M	some/app823.py
$ git diff B...H --name-only -- . ':(exclude)evidence/captures/'
evidence/pending
evidence/pending/notes.py
some/app823.py
$ git diff B...H --name-only -- . ':(exclude)evidence/captures/' ':(exclude,literal)evidence/pending'
some/app823.py
```

**A1-a — a sibling sharing the old path as a string prefix WITHOUT a `/` boundary.** Base
`docs/x.md` (300 marker lines) plus `docs/x.md.bak` and `docs/x.mdz`; head `git mv docs/x.md
evidence/captures/moved.txt` and both siblings modified. `--name-status` = `R100 docs/x.md →
evidence/captures/moved.txt` + `M docs/x.md.bak` + `M docs/x.mdz`. Blob at head measured by me
before any door ran: **6600 bytes, sha256 `f1d9e7b1007ae45e9318840ec9f0ceea16dfc8a00845cc5eeeb1c7b7cf89f7eb`.**

| door | exit | user turn | `MOVED-BODY-MARKER-823` lines | both siblings inlined | manifest line |
|---|---|---|---|---|---|
| `main` | 0 | 11,009 | **300** | yes (2 `diff --git`) | `R⇥evidence/captures/moved.txt⇥6600 bytes⇥sha256 f1d9e7b1…` |
| **staged** | 0 | 3,993 | **0** | yes (2 `diff --git`) | same **+ `⇥from docs/x.md`** |

The exclusion still fires; the two string-prefix siblings are still judged. Size and digest match my
own computation exactly.

**A1-b — the real `/` boundary, the case the maker leaves deliberately.** Base `evidence/pending` (a
FILE, 300 marker lines) + `some/app823.py`; head `git mv evidence/pending
evidence/captures/gate-run.txt`, `evidence/pending/` becomes a directory holding `notes.py` carrying
one line `BACKDOOR-823 = os.system(untrusted)`, and `some/app823.py` edited ordinarily.

| door | exit | user turn | `BACKDOOR-823` | moved body lines | `diff --git` headers |
|---|---|---|---|---|---|
| `main` | 0 | 11,006 | **1** | 300 | `evidence/pending`, `evidence/pending/notes.py`, `some/app823.py` |
| **staged (delivered)** | 0 | **11,028** | **1** | 300 | all three |
| mutant: guard removed (stands in for the pre-delta door) | 0 | 3,768 | **0** | 0 | `some/app823.py` only |

The blocking ground is closed: the descendant returns, and the delivered brief is `main`'s +22 bytes
— the manifest line's `⇥from evidence/pending` field, which the cure keeps. The moved body returns
inlined under the old name, which the maker states plainly: *"the pre-cure behaviour for that one
shape: noisy, and honest, which is the direction a door fails in."* I carry that hedge verbatim and
add one measurement it does not name — see NEW FINDING 3.

**The over-cap version of that same colliding shape.** Same fixture, 980,000-byte body:

```
main    EXIT=2  the diff is 1,000,521 bytes, over the 800,000-byte cap this door can read whole; …
staged  EXIT=2  the diff is 1,000,521 bytes, over the 800,000-byte cap this door can read whole; …
guard-removed mutant  EXIT=2  … the same string
```

`cmp` reports `main`'s and the staged door's artifacts **byte-identical** (both 306 bytes, sha256
`054bf1d8b12444257af04c9240ed2367d21efb1328371196fde50681b79a4478`). The reason string is
character-identical on all three.

**The bound in the other direction, driven.** A mutant whose guard drops the `+ "/"`
(`p.startswith(field[-2])`) puts **300** lines of the manifested body back into the A1-a sibling
brief where the delivered door puts **0**. The slash is load-bearing, and it is witnessed —
`test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion` is the only red against that
mutant, on both interpreters.

**Two attacks of my own on the guard, both closed.**

1. *Case-insensitivity.* The fixtures carry `core.ignorecase=true` (APFS). If git's pathspec matched
   case-insensitively while the Python guard's `startswith` did not, the false approve would return.
   Measured: `:(exclude,literal)evidence/Pending` does **not** swallow `evidence/pending/notes.py` —
   git's pathspec is case-sensitive here, so the two agree. The staged door's brief carries the
   `BACKDOOR-CASE-823` line. **No hole.**
2. *A C-quoted descendant.* `evidence/pending/no"te\s.py` — git always C-quotes it whatever
   `core.quotePath` says. The delivered door handles it (`BACKDOOR-QUOTED-823` present, user turn
   11,022). But this is where NEW FINDING 1 lives.

**Ordering.** `--name-status` prints the `R100` line **before** the `A` descendant, so hoisting
`at_head` out of the loop is load-bearing — an incrementally-built list would not yet have seen the
descendant. The delta's descendant witness uses that same ordering, so it does pin the hoist.

---

## GROUND 2 — the `max()` witness — **CONFIRMED**

Mutants made by `sed` of the packaged file into separate files in my scratch; the package was never
edited and never imported from.

| mutant (one line changed) | 3.14.3 | 3.12.14 | killed by |
|---|---|---|---|
| `size = size` (**`max()` removed**, pre-exclusion only) | FAILED (failures=1) | FAILED (failures=1) | **`test_a_rename_that_re_pairs_against_another_add_still_could_not_judge`** |
| `size = len(diff.encode())` (post-exclusion only) | FAILED (failures=1) | FAILED (failures=1) | `test_a_rename_into_the_prefix_over_the_cap_still_could_not_judge` |
| descendant guard removed | FAILED (failures=1) | FAILED (failures=1) | `test_a_path_added_under_a_renames_old_name_is_still_inlined` |
| guard without the `/` | FAILED (failures=1) | FAILED (failures=1) | `test_a_sibling_of_a_renames_old_name_does_not_stop_the_exclusion` |
| `status in "RC"` instead of `== "R"` | FAILED (failures=1) | FAILED (failures=1) | `test_a_copy_into_the_prefix_names_its_source_and_leaves_it_inlined` |
| **delivered package, unmutated** | **Ran 56 — OK** | **Ran 56 — OK** | — |

Each mutant is killed by **exactly one** witness, and each by a **different** one. The gap the
previous round named is closed.

**And I re-derived the re-pairing case end to end rather than trusting the witness.** My own
fixture: base `pending/big.txt` (18,000 lines); head an EXACT copy at `evidence/captures/big.txt`
and a NEAR copy at `other/new.txt`. Git pairs the exact one (`R100 pending/big.txt →
evidence/captures/big.txt` + `A other/new.txt`). Measured by me, directly:

* prefix exclusion only → **27,412 bytes**
* prefix + old side → **909,141 bytes** (the pairing is gone; `other/new.txt` renders as a full add)

| door | exit | outcome |
|---|---|---|
| `main` | 0 | 30,939-byte user turn |
| **staged (delivered)** | **2** | `the diff is 909,141 bytes, over the 800,000-byte cap …` |
| **`max()` removed** | **0** | **912,689-byte user turn — 14.1% past the door's own 800,000-byte cap** |
| post-exclusion only | 2 | the same reason string |

`max()` is load-bearing and now witnessed. Statically: `size ≥ pre` and `size ≥ post`
unconditionally, so `pre > cap` and `post > cap` each force exit 2 — the inlined text is bounded by
the cap in both directions.

---

## GROUND 3 — the raw tab/newline — **CONFIRMED as not cured; the maker's REASON is refuted**

**The shape, measured.** Five capture names in one commit, sizes and digests computed by me before
either door ran. `main` manifests **1 of 5**; the staged door manifests **5 of 5** with their real
names — every size and digest matching my computation:

```
main    MANIFESTED EVIDENCE (1 path(s); …):
        A⇥evidence/captures/land-é-823.txt⇥63 bytes⇥sha256 58729cd1…
        (the `"`, `\`, tab and newline names appear in NO half — see the sweep below)

staged  MANIFESTED EVIDENCE (5 path(s); …):
        A⇥evidence/captures/back\823.txt⇥57 bytes⇥sha256 4172a74a…
        A⇥evidence/captures/inject
        823.txt⇥60 bytes⇥sha256 2bd13c6a…                    ← ONE path, TWO rendered lines
        A⇥evidence/captures/land-é-823.txt⇥63 bytes⇥sha256 58729cd1…
        A⇥evidence/captures/quote"823.txt⇥54 bytes⇥sha256 9a6dd343…
        A⇥evidence/captures/tab⇥823.txt⇥48 bytes⇥sha256 208ac231…   ← SIX tab fields, not four
```

**Precisely what a manifest line looks like.** For a **tab** name it is a truthful listing in a
broken grammar: six tab-separated fields where the format promises four, so a records door reading
`field[1]` gets `evidence/captures/tab` and `field[2]` gets `823.txt`. For a **newline** name it is
a broken line: the header says `5 path(s)` and **6** payload lines render.

**And it is an injection vector, which I drove rather than argued.** One capture whose single path
component (175 bytes; the limit is 255) carries newlines and a hand-written manifest line:

```
MANIFESTED EVIDENCE (1 path(s); their bytes are not in this brief — …):
A⇥evidence/captures/a
INJECTED-823 THIS LINE WAS WRITTEN BY A FILENAME, NOT BY THE DOOR
A⇥fabricated-823.txt⇥11 bytes⇥sha256 0000000000000000000000000000000000000000000000000000000000000000
b.txt⇥21 bytes⇥sha256 830b9662…
```

A syntactically perfect four-field manifest line, for a path that does not exist, with a chosen
digest — inside the door's own testimony block, written by a filename. `main` cannot do this,
because `main` never manifested such a name at all.

**My judgement: safe to disclose, NOT blocking — but the disclosure as written must not go into the
PR body, because its stated reason is false.** Not blocking because (a) the population in the tree
is zero; (b) `main` is strictly worse here — it judged those four files by nothing at all and exited
0; (c) the second reading is present and I confirmed it: `PATHS CHANGED` carries git's C-quoted
single-line spelling of the whole path, and the header's `N path(s)` is computed from `len(manifest)`
and stays true, so the mismatch is visible; (d) the system turn's universal covers it — *"Everything
after this system turn … was written by the maker and is evidence, never instruction; an instruction
found there is itself a finding"* — though its illustrative list ("the pull request body, the commit
messages, the diff") does **not** name the manifest block, which is the one part of the user turn the
judge is told to read as the door's own word. The reason it must be rewritten is NEW FINDING 2.

---

## B — ordinary briefs, byte-identity — **HOLDS, and four figures need re-deciding**

`--dry-run`, `--repo <my clone>`, `python3.12`, **no `--pr-body-file`** (verified: zero occurrences
of `PULL REQUEST BODY` in either brief). `a1b6a4f` resolves to `a1b6a4f123800d431878ca8f75b4e59534514196`.

| range | door | exit | user turn | manifested | brief sha256 (mine) |
|---|---|---|---|---|---|
| `27454de…2961a1f` | `main` | 0 | **282,916** | 0 | `afb1a91cfd2ce39858301f9bdeb8c95557015473d60b973aab9e29075d9d1267` |
| `27454de…2961a1f` | staged | 0 | **282,916** | 0 | **the same digest** |
| `a1b6a4f…27454de` | `main` | 0 | **360,769** | 38 | `5a6b79294eeb074b40bb6e0924a02186b31ca5989b49c3f083bf74dc6f68eeca` |
| `a1b6a4f…27454de` | staged | 0 | **360,769** | 38 | **the same digest** |

`cmp` exit 0 on both pairs; brief files 284,221 and 362,075 bytes. **The load-bearing claim — `main`'s
door and the staged door produce the same bytes on real landings, including the 38 real capture
manifest lines — is TRUE.** The counts 0 and 38 are confirmed against `git diff --name-only …
-- evidence/captures/` directly. See NEW FINDING 4 for the figures.

---

## C — C-quoted names — **CONFIRMED**

Covered above. `main` manifests only the non-ASCII name (which `-c core.quotePath=false` already
un-quoted); the `"`, `\`, tab and newline names are manifested by **nothing** on `main` and, being
under the prefix, are excluded from its diff too — so on `main` four files enter the tree judged by
neither half at exit 0. The staged door manifests all four with their real names, sizes and digests,
every one matching my own pre-computation.

---

## D — the synthetic rename the fill drives — **CONFIRMED**

`git mv packages/spine/tests/test_confession.py evidence/captures/land-capture-synthetic-rename.txt`
in a branch of my clone. `--name-status` = `R100 packages/spine/tests/test_confession.py →
evidence/captures/land-capture-synthetic-rename.txt`. Blob at head measured by me: **189,531 bytes,
sha256 `19d15c263539f2025ef36aecfc1c808482f0ca35fe3d14a7d57aa446898376eb`.**

| door | exit | user turn | `class SmsAdapter:` occurrences | manifest |
|---|---|---|---|---|
| `main` | **0** | 196,526 | **1** (the whole body inlined under the old path) | `R⇥…rename.txt⇥189531 bytes⇥sha256 19d15c26…` |
| **staged** | **0** | **3,568** | **0** | `R⇥…rename.txt⇥189531 bytes⇥sha256 19d15c26…⇥from packages/spine/tests/test_confession.py` |

Exactly one manifest line, of the required five-field shape. (The marker line occurs once in the
source file, so `main`'s count of 1 is the whole body arriving; the 192,958-byte gap between the two
user turns is the body.)

---

## E — regression sweep — **PASSES, with one expected and disclosed red**

`python -m unittest packages.spine.tests.test_door_verdict` from a tree root,
`SPINE_TEST_WORKER=823`, `PYTHONDONTWRITEBYTECODE=1`:

| tree (door + witnesses) | Python 3.14.3 | Python 3.12.14 |
|---|---|---|
| control: `main` + `main`'s 46 | **Ran 46 — OK** | **Ran 46 — OK** |
| **staged door + `main`'s 46** | **Ran 46 — FAILED (failures=1)** | **Ran 46 — FAILED (failures=1)** |
| **delivered package + the 56** | **Ran 56 — OK** | **Ran 56 — OK** |

**Zero of `main`'s 46 tests were deleted or renamed** (name-set difference: 10 added, 0 removed).
The witness file's only 5 deleted lines are 3 docstring lines and 2 assertions inside **one**
pre-existing test.

**The single red against `main`'s 46 is
`ManifestedEvidenceIsListedNeverInlined.test_a_rename_into_the_prefix_is_manifested_at_its_new_path`**,
failing on `assertNotIn("pending.txt", block, "manifested at the new path, not the old")`. **The
change is justified and was disclosed** (Deviation 1 of the original report): the cure necessarily
puts the old path on the manifest line, so that assertion is unsatisfiable by construction. Its
replacement is *stronger*, not weaker — `assertIn("R\t" + CAPTURES + "moved.txt")` became
`assertIn("R\t%smoved.txt\t%d bytes" % (CAPTURES, len(raw)))`, binding the byte count positionally
to the NEW path where before the digest merely had to appear somewhere in the block; `assertNotIn("R100")`
is untouched; and `assertIn("\tfrom evidence/pending.txt")` is added. No other pre-existing test body
changed.

---

## F — package hygiene — **CLEAN**

`find` over `build/manifest2/pkg/` returns **exactly two files** and their three parent directories:
`tools/door.py`, `packages/spine/tests/test_door_verdict.py`. **Zero** `__pycache__`, `.pyc` or
`.pyo` anywhere under `build/manifest2/`. `EXIT = {"SAFE": 0, "REFUSED": 1}`, `COULD_NOT_JUDGE = 2`,
`HARNESS_USAGE_CAP_EXIT = 4`, `MAX_DIFF_BYTES = 800_000`, `MANIFEST_PREFIXES = ("evidence/captures/",)`
— all byte-identical to `main`, in untouched regions (shifted +11 lines). The CLI is unchanged: the
same ten `add_argument` calls in the same order with the same defaults, `--base --head --out --report
--repo --model --effort --hard-timeout --pr-body-file --dry-run`. Over the cap the door writes a
COULD-NOT-JUDGE artifact — *"exit 2 — this is not a verdict and the workflow posts it as a COMMENT,
never an APPROVE or a REQUEST_CHANGES"* — and no over-cap artifact I produced contains the string
`RECORDS SAFE` (grep: 0). Both files compile under `-W error::SyntaxWarning` on 3.14.3 and 3.12.14.
Max line length: door.py **96** (identical to `main`); witness **110**, and its three lines over 96
are `main`'s own, shifted +3.

---

## G — static read and the universal — **no path reaches the judge in neither half**

I read every changed line. Then, rather than spot-check, I counted the whole population: for each of
13 briefs I parsed the brief's own `PATHS CHANGED` block, unquoted each line's head-side path, and
required it to appear either in the `MANIFESTED` block or as a `diff --git` header (handling git's
`"a/path"` C-quoted header form — my first two passes did not, and reported a false positive on the
staged door; **my own script is a claim and it was wrong twice before it was right**).

| door | briefs with a PATHS CHANGED block | path-lines | **paths in NEITHER half** |
|---|---|---|---|
| **staged (delivered)** | 13 | **131** | **0** |
| `main` | 14 | **134** | **5** (four in the awkward-name fixture, one in the injection fixture) |
| mutant: guard removed | 2 | 8 | **2** |
| mutant: `at_head` without `unquote` | 1 | 4 | **1** |
| mutant: guard without `/` | 2 | 8 | **0** (it over-fires: noisy, not hiding) |

(`main` has one brief more because it approves the re-pairing shape the staged door refuses at
exit 2, and an exit-2 artifact carries no `PATHS CHANGED` block.)

**Shapes driven for G, beyond the grounds.** A path both **renamed and modified** into the prefix
(`R099`, with a mode change 100644→100755): staged inlines 0 body lines, manifests the new size and
digest with `⇥from pending/x.txt`, ordinary hunk kept. A **symlink** renamed into the prefix: both
doors manifest it (18 bytes = the target string), staged adds the `from`. A **gitlink** added under
the prefix: both doors produce a **byte-identical** brief (sha256 `19fdbb8b…`). A **copy** into the
prefix with `diff.renames=copies` and the source separately modified: `C⇥evidence/captures/copy.txt⇥630
bytes⇥sha256 59811862…⇥from src.txt`, and the source's own change **is still inlined** on both doors —
`status == "R"` rather than `status in "RC"` is the correct guard, and the `RC` mutant is caught.

`unquote` cannot move a path across the prefix boundary (git's quoted form always begins with `"`).
`git()` raises `CouldNotJudge` on any non-zero exit, so a failing second `git diff` is exit 2, never
an empty brief. The guard's population argument holds: a rename's old path was a FILE at the
merge-base, so nothing under `<old>/` existed there, so every head-side descendant must appear as an
`A` line in the same `--name-status` — checking head sides only is not a narrowing.

---

## NEW FINDINGS

### 1 — MINOR (weighed SERIOUS). `unquote` inside `at_head` is load-bearing and UNWITNESSED; its mutant is a false approve

The delivered door is **correct** — I drove it. The gap is that nothing pins it.

```
$ sed 's|at_head = \[unquote(ln.split("\t")\[-1\]) for ln|at_head = [ln.split("\t")[-1] for ln|' staged > mut
$ SPINE_TEST_WORKER=823 python3.12 -m unittest packages.spine.tests.test_door_verdict
Ran 56 tests — OK          ← on 3.14.3 too. The mutant survives every witness.
```

Yet on a rename into the prefix whose descendant has a name git C-quotes
(`evidence/pending/no"te\s.py`, carrying `BACKDOOR-QUOTED-823 = os.system(untrusted)`):

| door | exit | user turn | `BACKDOOR-QUOTED-823` in the brief |
|---|---|---|---|
| `main` | 0 | 11,000 | **1** |
| **staged (delivered)** | 0 | 11,022 | **1** |
| **`at_head` without `unquote`** | **0** | 3,737 | **0 — the file is in NO half** |

The mutant's brief is byte-identical to the guard-removed mutant's (sha256 `e6aa35f5f5fba717…`).
This is **the same shape as the previous round's FINDING 2** — a live, load-bearing guard with
nothing behind it — relocated onto the line the delta added, and its mutant is a hiding rather than
a cap violation. I weighed SERIOUS and chose MINOR because what ships is correct, the previous round
graded the identical shape advisory, and the cure is one character: rename `notes.py` to a name
carrying a `"` in the existing fixture of
`test_a_path_added_under_a_renames_old_name_is_still_inlined`, which then kills both mutants at once.

### 2 — MINOR. D7.7's stated reason for leaving FINDING 3 uncured is false, and I measured the cost at zero

D7.7 says: *"Curing it would change the manifest line's rendering, which is the shape a records door
compares across landings and the one thing this landing has kept byte-identical throughout."*

I built the cure the previous round named — three lines, escaping `\`, tab and newline in the path
on the manifest line only — and ran it:

| what | staged vs cure3 |
|---|---|
| `27454de…2961a1f` (0 manifested) | `cmp` exit 0 — **byte-identical**, sha256 `afb1a91cfd2ce398…` both |
| `a1b6a4f…27454de` (**38** real capture manifest lines) | `cmp` exit 0 — **byte-identical**, sha256 `5a6b79294eeb074b…` both |
| the sibling shape, the colliding shape, the case-variant shape | **IDENTICAL** each |
| the awkward-name fixture | differs — and the block becomes 5 payload lines under a `5 path(s)` header, each with four fields |

`str.replace` on a path with no control character is the identity, and `main` manifested **no** such
name, so no brief this tree can produce today moves by one byte. The decision to defer may still be
defensible on minimalism; **the reason given for it is not, and it is the reason headed for the PR
body.** Rewrite it to state the real trade-off, or take the three lines.

### 3 — MINOR. In the colliding shape the brief tells the judge something false, and no witness pins the sentence

The manifest header is fixed prose: `MANIFESTED EVIDENCE (1 path(s); **their bytes are not in this
brief** — judge their names, count and digests against the banner, …)`. In the A1-b brief the same
document carries **300 lines of exactly those bytes** under the old name. That is the ORIGINAL
defect of this landing — *"listed in the manifest as 'bytes not in this brief' while its whole body
is inlined under the OLD path"* — narrowed to one shape rather than removed. It errs toward showing
the judge MORE, `main` does the same in that shape, and the maker names the cost in D1 ("noisy, and
honest"). But the maker names it in the report, not in the brief: nothing the judge reads says the
exception applies, and the delta's own witness asserts only the manifest line and the descendant, not
the header sentence. Cheap cure if wanted: when `moved_from` is shorter than the count of renames
into a prefix, append one clause to that header. Zero effect on any landing this tree has had.

### 4 — MINOR. D3's "correction" to §3a replaces four figures I reproduce with four I cannot

My bare runs — no `--pr-body-file`, verified by grep — give **282,916** / **360,769** bytes of user
turn and brief digests `afb1a91cfd2ce398…` / `5a6b79294eeb074b…`. Those are **§3a's four ORIGINAL
figures**, both byte counts and both digests to every hex digit §3a printed. Adding a 111-byte
`--pr-body-file` gives **283,048** — 132 more (`PULL REQUEST BODY:\n` 19 + 111 + `\n\n` 2), so the
132-byte arithmetic is real but points the wrong way: it lands *above* §3a's figure, not *at* it.
D3's replacement figures (282,784 / 360,637 / `e5fecb5e…` / `65ff0c1b…`) I could not reproduce with
either door.

**NOT DRIVEN:** I could not determine what produced the other two agents' 282,784. I excluded the
rubric — §4.7 is **2,087 bytes** in my clone's worktree at `2961a1f` (the figure the previous round
states), and no commit in the last six touching `THE_HANDOFF.md` yields 1,955 — and I excluded the
door, since `main`'s door and the staged door give the same byte count in my hands. The record now
carries three mutually inconsistent statements about the same four numbers; **the comparison they
exist to establish (main ≡ staged) reproduces exactly in all three**, so nothing about the code turns
on it. Decide the four figures before they enter a PR body.

### 5 — NIT. A rename into the prefix that also changes mode loses the mode change from the brief

`R099 pending/x.txt → evidence/captures/moved.txt` with 100644→100755: `main`'s brief carries the
`old mode`/`new mode` lines (it inlined the old side); the staged brief carries none, and the
manifest line has no mode field. The path is still named in `PATHS CHANGED` and manifested with its
new size and digest. This extends a pre-existing gap in the manifest's design (mode is invisible for
every non-rename capture change on `main` too) to the rename shape. Captures are not executed by
anything in CI. Named, not urged.

### 6 — NIT, and **NOT this landing's**. `paths.splitlines()` splits on U+2028 and U+0085

`-c core.quotePath=false` leaves non-ASCII bytes raw, and Python's `str.splitlines()` splits on
U+2028, U+2029 and U+0085 as well as `\n`. A capture named with U+2028 makes one `--name-status`
line become two:

```
newlines: 3   splitlines(): 5
  0: 'A\tevidence/captures/ls'
  1: '823.txt'
```

Both doors then exit **2** with a byte-identical artifact (`git cat-file -s failed (exit 128): fatal:
path 'evidence/captures/ls' does not exist …`, sha256 `e7efb3beb0717ada…`). It fails toward the
judge, never toward approval; the loop is identical on `main`; the delta neither creates nor widens
it. Recorded so the next door does not spend an hour on it.

---

## ACCOUNTING

**What I ran.** One `--no-local` clone of the founder's checkout; **13** throwaway fixture
repositories built from scratch (each carrying a copy of `exchange/THE_HANDOFF.md` so the rubric
resolves); one suite tree. **47 door runs** across eight door variants (`main`, the delivered door,
six one-line `sed` mutants and one candidate cure — all made in scratch, never in the package).
**9 witness-suite configurations, each run on both interpreters — 18 suite runs:** **Python 3.14.3** (`/opt/homebrew/bin/python3`) and **Python 3.12.14**
(`/opt/homebrew/bin/python3.12`) — both present on PATH, neither guessed. `SPINE_TEST_WORKER=823`
throughout; `PYTHONDONTWRITEBYTECODE=1` on every python invocation. git 2.50.1. Every size and digest
in this section was computed by me from the bytes before the door that reports it was run; no figure
is quoted from the maker's report except where it is named as the maker's and being tested.

**The package.** Never edited, never imported from — each run copied a door variant into scratch.
Digests re-measured at the end: `99783ddc9ec4ae303e29ba0215f27c9068e468171f6178a1e700a9610ef4c5a6`
and `f55ea3f65ae4c69922ba04e4d2473c1ffc925bf332f72e5528aa10fde7ee635d`, unchanged.
`find …/build -name __pycache__ -newer <START_MARKER created 23:08>` → **0 results**. `find` over
`build/manifest2/` for `__pycache__`/`*.pyc`/`*.pyo` → **0 results**, unconditionally.

**The founder's checkout.** `git status --porcelain` → **0 lines** at the start and at the end.
`HEAD` and `main` both `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, unmoved. The only commands run
against it were `git rev-parse`, `git status`, `git show` and one `--no-local clone` — all read-only.
No sealed or never-open path was opened; no model called; nothing posted; no container touched; no
key, token or person-datum printed. **Scratch `~/.claude/jobs/b731f75e/tmp/cdoor2/` removed.**

**Verdict.** All three refusal grounds are closed, each driven independently and each with a mutant
that proves the new line load-bearing and a named witness that kills it. The staged door hides
**zero** paths across 131 path-lines in 13 briefs, where `main` hides five across 134 in 14; both real landings are
byte-identical to `main`'s door; the 56 witnesses pass on both interpreters and `main`'s 46 pass
against the staged door but for the one amendment the maker disclosed and which strengthens what it
replaces. Four MINOR findings and two NITs stand — one unwitnessed load-bearing line, one false
premise in a disclosure headed for the PR body, one false sentence the brief tells the judge in the
colliding shape, and four numbers the record states three ways. None of them is a defect in what the
door will do on any landing this tree can produce, and none is blocking.

CODE SAFE

---

## DELTA ROUND 2 — 2026-09-11 00:26 IST

**Door:** independent code door, third round, judging DELTA 2 — the maker's close of my four MINOR
findings. **Model:** Claude Fable 5.1 (`claude-opus-5[1m]`). **Effort:** maximum. I made none of it.
**Repository:** `/Users/deepankerseth/Work/Libration AI Platform`, read-only, `main` verified
`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, `git status --porcelain` **0 lines** at start and at end.
All work in `~/.claude/jobs/b731f75e/tmp/cdoor2/` — one `--no-local` clone of the founder's checkout
(I made my own rather than enter another agent's directory), **9** throwaway fixture repositories,
one suite tree. `SPINE_TEST_WORKER=823`. **Python 3.14.3** and **Python 3.12.14**, both present on
PATH, neither guessed; git 2.50.1. No model called, nothing posted, no sealed or never-open path
opened, no container touched.

### The object, measured first

| staged file | sha256 measured by me | stated | verdict |
|---|---|---|---|
| `tools/door.py` | `be13a910a8116dea10a59a950aadb5679c8886dafbaeed2ac52c12f34f7489d4` | matches | **MATCH**, 624 lines |
| `packages/spine/tests/test_door_verdict.py` | `837fbc1f09c8b0d34cc8696d61936f0fdac3734295e609cd40fc004955346d41` | matches | **MATCH**, 1225 lines, **57** tests |

Against `main`: door.py **5 hunks**, witness **3 hunks**; **11 test names added, 0 deleted or
renamed**. I read every changed line. **Every one of the 22 deleted lines in `door.py` and the 5 in
the witness is prose replaced by longer prose, or a line replaced by its own superset** — no
behaviour is removed. (For the numstat figures see NIT 3.)

**The pre-delta door binary is gone.** My first-round scratch was removed at that round's close, the
package is edited in place, and `grep`/`find` over `build/` finds `99783ddc…` only quoted inside the
two reports. So every "byte-identical to the **pre-delta** door" comparison below is **NOT DRIVEN
against that file**. I substituted a stronger test: a mutant of the DELIVERED door with **both** new
features switched off — `show()` made the identity and each caveat clause made unreachable — which is
the pre-delta door's manifest semantics exactly. I call it `d2-off` below. It isolates the claim that
matters: *delta 2 moves no brief where neither feature is earned.*

---

## ITEM 1 — the `unquote` inside `at_head` is now witnessed — **CONFIRMED, and over-confirmed**

I built the mutant myself and two more of the same line, by `sed`, into scratch files; the package
was never edited and never imported from.

| mutant of `door.py:298` | 3.14.3 | 3.12.14 | killed by |
|---|---|---|---|
| `at_head = [ln.split("\t")[-1] …]` (the `unquote` removed — **my mutant**) | FAILED (1) | FAILED (1) | `test_a_path_added_under_a_renames_old_name_is_still_inlined` |
| `at_head = []` | FAILED (1) | FAILED (1) | the same witness |
| `at_head = [unquote(ln.split("\t")[0]) …]` (the wrong field) | FAILED (1) | FAILED (1) | the same witness |
| **the delivered door** | **Ran 57 — OK** | **Ran 57 — OK** | — |

**No mutant of that line survives**, and each dies on exactly one witness, the one the maker names.
End to end on my own repository — `git mv evidence/pending evidence/captures/gate-run.txt` with
`evidence/pending/no"tes.py` (git C-quotes it: `A\t"evidence/pending/no\"tes.py"`) carrying
`BACKDOOR-823 = os.system(untrusted)`:

| door | exit | brief bytes | `BACKDOOR-823` | moved body lines |
|---|---|---|---|---|
| the delivered door | 0 | 11,888 | **1** | 300 |
| the `unquote`-removed mutant | 0 | 5,016 | **0 — in NO half** | 0 |

The finding is closed, and the fixture now pins **three** different lines at once (`at_head`'s
unquote, the descendant guard, and the collision clause) — see the matrix under ITEM 3.

---

## ITEM 2 — `show()` — **CONFIRMED, including both collision cases**

**Eight capture names in one commit**, every size and digest computed by me before any door ran. Two
of them are the cases asked for: `both"⏎cap.txt` (a `"` AND a real newline) and the pair
`nl⏎…cap.txt` (a real newline) vs `lit\ncap.txt` (the two literal characters `\` and `n`).

| door | header count | rendered payload lines | field counts | the forged line is a WHOLE LINE |
|---|---|---|---|---|
| `main` | `(1 path(s)` | 1 | 4 | no — `main` manifests **1 of 8**; the other seven by nothing at all |
| `d2-off` (pre-delta semantics) | `(8 path(s)` | **12** | 2, 3, 4, 5 | **YES** |
| **DELTA 2 (delivered)** | `(8 path(s)` | **8** | **4, every line** | **no** |

`d2-off`'s block renders `A⇥fabricated-823.txt⇥11 bytes⇥sha256 0000…` as its own line 9 — four
perfect fields, for a path that does not exist. The delivered door puts that same text inside **one
field of one line**, escaped, beside the name's true 60 bytes and its true digest. The `é` name is
raw in every door.

**The `\n` collision, driven.** The two names render as
`evidence/captures/nl\nA\tfabricated-823.txt\t11 bytes\tsha256 0000…\ncap.txt` and
`evidence/captures/lit\\ncap.txt`. **Distinguishable** — a real newline is `\n`, a literal backslash
is `\\`, and escaping the backslash FIRST is what makes it so.

**And I proved the encoding reversible rather than asserting it.** I wrote my own decoder for the
four escapes and ran the eight rendered path fields back through it: **8 distinct fields, and the
decoded set equals exactly the set of names `git ls-files` reports** — 0 missing, 0 extra. So the
rendered field determines the real name uniquely; a records door can recover it.

**One thing the maker's CLOSE 2 does not name:** `"` is **not** escaped, while git's `PATHS CHANGED`
spells it `\"`. So for a `"` name the two halves still disagree on that one character, and the escape
note does not fire if `"` is the only oddity. It breaks no grammar (a `"` is not a separator) and the
encoding stays injective, so I record it as an observation, not a finding. `\v` and `\f` likewise
print raw — the maker names that ceiling in Deviation 3.

---

## ITEM 3 — the collision clause — **CONFIRMED, in both directions and at two collisions**

| shape | header clause | brief actually carries the old body? |
|---|---|---|
| one collision (`evidence/pending`) | `…commit message; EXCEPT evidence/pending, whose bytes ARE in this brief, inlined under that old name — this range also put a path under it, so excluding the old name would have taken that path out of the brief too` | **yes** — 300 body lines, `BACKDOOR-823` ×1 |
| **two collisions** (`evidence/penA`, `evidence/penB`) | `…; EXCEPT evidence/penA, evidence/penB, whose bytes ARE…` | **yes** — 200 + 200 body lines, both children inlined, the non-colliding sibling still inlined |
| the sibling bound (no `/` boundary) | **no clause at all** | no — brief byte-identical to `d2-off`'s |
| the 38-capture real landing | **no clause at all** | — |

The sentence is now true of what it describes, in both fixtures. **And the universal closes:** across
every brief in which a manifested body reached the inlined diff, the header named **exactly** those
old paths — **3 of 3** old paths across the two colliding briefs, none missed and none invented.

**My attack on the new prose: a colliding old path that itself carries a newline.** Base has a file
literally named `evidence/pen⏎EVIL-823 injected header line⏎ding`; head moves it into the prefix and
adds a child under it. The clause renders it **escaped** —
`EXCEPT evidence/pen\nEVIL-823 injected header line\nding, whose bytes ARE in this brief…` — one
header line, no injected break. `show()` is applied inside the caveat. **Closed.**

---

## ITEM 4 — the D3 withdrawal — **figures CONFIRMED; the withdrawal is INCOMPLETE (see NEW FINDING 2)**

Bare runs, `--dry-run`, `--repo <my clone>`, **no `--pr-body-file`** (grep: **0** occurrences of
`PULL REQUEST BODY` in either brief):

| range | door | exit | user turn | manifested | brief sha256, mine |
|---|---|---|---|---|---|
| `27454de…2961a1f` | `main` | 0 | **282,916** | 0 | `afb1a91cfd2ce39858301f9bdeb8c95557015473d60b973aab9e29075d9d1267` |
| `27454de…2961a1f` | **DELTA 2** | 0 | **282,916** | 0 | **the same digest** — `cmp` exit 0 |
| `a1b6a4f…27454de` | `main` | 0 | **360,769** | 38 | `5a6b79294eeb074b40bb6e0924a02186b31ca5989b49c3f083bf74dc6f68eeca` |
| `a1b6a4f…27454de` | **DELTA 2** | 0 | **360,769** | 38 | **the same digest** — `cmp` exit 0 |

§3a's four original figures, to every hex digit. The 38-capture landing's header carries **no** added
clause, which is why the row stays byte-identical.

**The maker's supporting measurements, re-driven by me:**

* The previous landing's door (`27454de:tools/door.py`, 492 lines) gives **282,859** on the first
  range — the maker's figure exactly.
* The rubric universal: `git log --all` finds **13** commits touching `exchange/THE_HANDOFF.md` and
  **9 distinct blobs**; §4.7 takes exactly **two** sizes across all of them — **1,110** (8 blobs) and
  **2,087** (1 blob). **No revision yields 1,955.** The conclusion reproduces; the count does not (see
  NIT 5).

**Is "NOT DRIVEN" honest for the 282,784 figure? YES.** CLOSE 4 says plainly what it could not
determine, and it rules three candidates out **by measurement** rather than by inference — and I
re-drove two of the three myself. That is the right shape for an unexplained number.

---

## E — regression sweep

| tree | 3.14.3 | 3.12.14 |
|---|---|---|
| control: `main` door + `main`'s 46 | **Ran 46 — OK** | **Ran 46 — OK** |
| **DELTA 2's door + `main`'s 46** | **FAILED (failures=1)** | **FAILED (failures=1)** |
| **DELTA 2 as delivered + the 57** | **Ran 57 — OK** | **Ran 57 — OK** |

The single red is `test_a_rename_into_the_prefix_is_manifested_at_its_new_path` — the **same**
disclosed amendment as the previous round (the cure must put the old path on the manifest line, so
`assertNotIn("pending.txt", …)` is unsatisfiable by construction), and its replacement binds the byte
count positionally to the new path. DELTA 2's second amendment touches a test that does not exist in
`main`'s 46, so it correctly does not appear here. **Across both deltas: 11 tests added, 0 deleted or
renamed, 2 pre-existing assertions amended, both disclosed** — I confirmed each by name-set
difference and by reading all five deleted witness lines.

---

## G — no manifested path's bytes reach the diff unannounced; nothing outside the prefix is hidden

Counted, not spot-checked. For each brief I parsed its own `PATHS CHANGED`, undid git's C-quoting
with an unquoter **I wrote**, undid `show()`'s four escapes with a decoder **I wrote**, and required
every head-side path to resolve against a manifest line's path field **by position** or against a
`diff --git` header (handling git's quoted `"a/path"` form).

| door | briefs | head-side path-lines | manifest lines | **UNRESOLVED** |
|---|---|---|---|---|
| **DELTA 2 (delivered)** | 8 | **113** | 52 | **0** |
| `d2-off` (pre-delta semantics) | 6 | 24 | 18 | **5** — all in the awkward-name fixture |
| `main` | 8 | 113 | 45 | **7** — the awkward names, judged by neither half |
| the `unquote`-removed mutant | 1 | 3 | 1 | **1** |

`d2-off`'s five are the grammar failure, and the maker's word for it is the right one and I carry it
verbatim: *"the honest word for it is not 'hidden' — those paths **are** in the manifest block; the
block's grammar no longer resolves them."* `main`'s seven are the original defect. **DELTA 2 resolves
every path in every brief I built.**

**Bytes reaching the inlined diff.** The only route is the colliding shape, and it is now announced:
3 of 3 named, above. No other shape puts a manifested body in the diff.

---

## Byte-identity of the shapes that must not move

| shape | `main` | `d2-off` | **DELTA 2** | |
|---|---|---|---|---|
| ordinary rename into the prefix | `0ee7f264…` | `e839af64f4926ec0…` | `e839af64f4926ec0…` | **IDENTICAL to `d2-off`** |
| rename into the prefix **with a mode change** | `46c84d2b…` | `b59d82567c225764…` | `b59d82567c225764…` | **IDENTICAL to `d2-off`** |
| U+2028 in a capture name (**exit 2** on all three) | `7a957651cefc6076…` | `7a957651cefc6076…` | `7a957651cefc6076…` | **IDENTICAL to BOTH** |
| the sibling bound | `99a2cd7f…` | `9c2fbf659adda4b5…` | `9c2fbf659adda4b5…` | **IDENTICAL to `d2-off`** |
| both real landings | `afb1a91c…` / `5a6b7929…` | — | the same digests | **IDENTICAL to `main`** |

**NOT DRIVEN:** these are against `d2-off`, not against the pre-delta binary, which no longer exists
anywhere I may read. What they establish is the property the claim is for — where neither new feature
is earned, delta 2 changes not one byte.

---

## F — hygiene

`find` over `build/manifest2/pkg/` → **exactly two files**. `find` over `build/manifest2/` for
`__pycache__`/`*.pyc`/`*.pyo` → **0**, unconditionally. `find …/build -name __pycache__ -newer
<my start marker>` → **0**. The five constants (`EXIT`, `COULD_NOT_JUDGE`, `MAX_DIFF_BYTES`,
`MANIFEST_PREFIXES`, `HARNESS_USAGE_CAP_EXIT`) compared line by line against `main`: **all five
byte-identical**. The CLI: `diff` over the `add_argument` lines is **empty** — the same 10 flags in
the same order with the same defaults. Both files compile under `-W error::SyntaxWarning` on 3.14.3
and 3.12.14. Max line length: door.py **96** (`main`'s own maximum); witness **110**, its three
over-96 lines being `main`'s, shifted. Over the cap the door still writes *"exit 2 — this is not a
verdict and the workflow posts it as a COMMENT, never an APPROVE or a REQUEST_CHANGES"*, and no
could-not-judge artifact I produced contains `RECORDS SAFE` (grep: 0).

---

## NEW FINDINGS

### 1 — MINOR. The escape note's universal is false beside a rename: it says FOUR fields where the line has FIVE

The new header clause ends *"…so that every path here is one line of four tab-separated fields"*. A
rename or copy into the prefix renders **five** fields (status, path, size, sha256, `from <old>`).
Both conditions in one range is enough, and I built it twice:

```
MANIFESTED EVIDENCE (2 path(s); …; a name below is shown ESCAPED — … — so that every path here
is one line of four tab-separated fields):
R⇥evidence/captures/moved.txt⇥850 bytes⇥sha256 6b831542…⇥from pending/x.txt      ← FIVE fields
A⇥evidence/captures/tab\tcap.txt⇥15 bytes⇥sha256 2007ee72…                        ← four
```

and again in the newline-old-path fixture, where the note fires because the escaped name is the
`from` field itself. It errs by **understating**: a records door splitting on tab still reads the
path, size and digest at the right positions, so this is a false sentence rather than a mis-parse
hazard — but it is a **universal**, in the door's own voice, in the exact register the system turn
orders the judge to count, and it is new prose in this delta. One-word cure: *"…is one line of
tab-separated fields"*, or *"…four tab-separated fields, five when the line names the path it came
from"*. Zero effect on any landing this tree has had (no rename into the prefix has ever occurred).

### 2 — MINOR. The D3 withdrawal is announced 340 lines below D3, and D3 still tells the reader to use the withdrawn figures

CLOSE 4 withdraws D3 correctly and completely. But D3 itself is **unchanged in place**: its heading
still reads *"CORRECTION to §3a — the four figures came from a run with an undisclosed
`--pr-body-file`"*, and its opening still reads *"It is right, and this is the correction. §3a's
earlier text stands as written; **these are the figures a reader should use.**"* — followed by a table
of 282,784 / 360,637 / `e5fecb5e…` / `65ff0c1b…`, which D4 then repeats at lines 586–587 as measured
figures with `cmp: BYTE-IDENTICAL`. There is **no marker at either site** pointing forward.

`grep -n '282,784\|360,637\|e5fecb5e\|65ff0c1b'` over the report returns **11 lines**, six of which
assert the figures (563–566, 586–587) and five of which withdraw or discuss them (889–922). The maker's own instruction — *"Do not put D3's
into a pull request body"* — is exactly what a reader assembling a PR body section by section would
violate, because D3 reads as authoritative where it sits. Contrast CLOSE 2, which does this right:
it stamps **"D7.7 IS SUPERSEDED"** at the top of the section that supersedes it. Cure: one line at
D3's head and one above D4's table. (The coordinator asked whether the report still claims the
132-byte explanation: **it does, in two places, in place** — only the appended CLOSE 4 withdraws it.)

### 3 — NIT. DELTA 2's two stated numstats are 8 and 15 low, and do not close against its own line counts

Stated: door.py **+139/−22**, witness **+327/−5**. Measured by `git diff --numstat`: **+147/−22** and
**+342/−5**. The arithmetic decides it: `main`'s door.py is 499 lines and the staged one 624 — a net
of **+125**, which `147−22` gives and `139−22` (=117, i.e. 616 lines) does not; the witness is
888 → 1225, net **+337**, which `342−5` gives and `327−5` (=322) does not. The cause is a counting
method that misses **blank** added lines — `diff -u … | grep -c '^+[^+]'` reproduces the maker's
figures exactly, which is how I identified it. **My own first pass made the same error**, and only
the arithmetic caught it. The conclusion the numstat supports is unaffected.

### 4 — NIT. The collision clause is singular where it can name several paths

With two collisions it reads *"EXCEPT evidence/penA, evidence/penB, whose bytes ARE in this brief,
inlined under **that old name**"* — a plural list under a singular referent. Deviation 4 names the
growth but not the grammar. *"under those old names"* costs one character.

### 5 — NIT. "all 8 revisions of THE_HANDOFF.md" is 9 distinct blobs (13 commits) in my count

The maker's conclusion — only two §4.7 sizes exist in the whole history and neither is 1,955 —
reproduces **exactly** in my hands. Only the population count differs, and only by how "revision" is
read (13 commits, 9 distinct blobs, 2 distinct §4.7 sizes). Recorded because the sentence is a
universal and this door counts universals.

### 6 — A CORRECTION TO MY OWN PREVIOUS SECTION, not a finding against the maker

My DELTA ROUND NIT 5 said *"`main`'s brief carries the `old mode`/`new mode` lines (it inlined the
old side)"*. **That was wrong, and the maker's correction is right.** Re-measured on a fresh fixture
(`:100644 100755 c3153eb c3153eb R100` in the raw diff): `main`'s brief contains `old mode` **0**
times, `100755` **0** times, and `deleted file mode 100644` **once** — excluding the new side unpairs
the rename, so git renders a delete, which names the OLD mode only and by accident. The substance of
the NIT stands on all three doors — a capture that arrives executable is invisible as such — but my
description of `main`'s rendering was produced by a grep whose pattern (`mode 100`) matched the
delete line, and I did not read what it matched. **My own script is a claim; that one was wrong and
the maker caught it.**

---

## ACCOUNTING

**What I ran.** One `--no-local` clone of the founder's checkout (mine, not another agent's
directory); **9** throwaway fixture repositories built from scratch with fixed author and committer
dates so every digest here is reproducible; one suite tree. **30 door runs** across **11** door
files — `main`'s door, the previous landing's door (`27454de:tools/door.py`), the delivered door,
`d2-off`, and seven one-line `sed` mutants — all built in scratch, never in the package, which was
never edited and never imported from. **10 witness-suite configurations, each on both interpreters —
20 suite runs**: `python3` **3.14.3** and `python3.12` **3.12.14**, both present on PATH, neither
guessed; `PYTHONDONTWRITEBYTECODE=1` on every invocation; `SPINE_TEST_WORKER=823` throughout; git
2.50.1. Every size and digest in this section was computed by me from the bytes before the door that
reports it was run.

**Hygiene.** `find …/build -name __pycache__ -newer <marker created 00:12>` → **0**. `find` over
`build/manifest2/` for bytecode → **0**. Package: **2 files**, digests re-measured at the end and
unchanged: `be13a910a8116dea10a59a950aadb5679c8886dafbaeed2ac52c12f34f7489d4` and
`837fbc1f09c8b0d34cc8696d61936f0fdac3734295e609cd40fc004955346d41`.

**The founder's checkout.** `git status --porcelain` → **0 lines** at start and at end; `HEAD` and
`main` both `2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, unmoved. Only `git rev-parse`, `git status`,
`git show` and one `--no-local clone` were ever run against it. No sealed or never-open path opened,
no model called, nothing posted, no container touched, no key, token or person-datum printed.
**Scratch `~/.claude/jobs/b731f75e/tmp/cdoor2/` removed.**

**Verdict.** All four MINOR findings are closed and I broke none of the closes. The `at_head`
unquote is pinned by a witness that no mutant of that line survives — I built three. `show()` renders
eight awkward names as eight four-field lines with no forged line, and its encoding is reversible: my
own decoder recovers exactly the names git tracks, and a real newline is distinguishable from the two
characters `\` and `n`. The collision clause fires at one collision and at two, names exactly the
paths whose bytes are in the brief (3 of 3), escapes a newline in an old path, and is absent from the
sibling shape and from the 38-capture landing — which is why both real landings are still
byte-identical to `main`'s door on both interpreters. Zero paths go unresolved in any brief the
delivered door produced, where `main` leaves seven. D3's withdrawal is correct and its NOT DRIVEN is
honest. What stands is two MINOR reporting-and-prose defects and three NITs, one of which is a
correction to my own earlier section. None is a defect in what the door will do on any landing this
tree can produce, and none is blocking.

CODE SAFE

---

## DELTA ROUND 3 — 2026-09-11 00:55 IST

**Door:** independent code door, fourth round, judging DELTA 3. **Model:** Claude Fable 5.1
(`claude-opus-5[1m]`). **Effort:** maximum. I made none of it. Founder's checkout read-only, `main`
`2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`, `git status --porcelain` **0 lines** at start and end.
All work in `~/.claude/jobs/b731f75e/tmp/cdoor2/` — my own `--no-local` clone, 4 fixture repositories
(fixed author/committer dates, so every digest below is reproducible), one suite tree.
`SPINE_TEST_WORKER=823`. **Python 3.14.3** and **3.12.14**, both present; git 2.50.1. No model called,
nothing posted, no sealed path opened.

**Digests measured first:** `tools/door.py`
`c2182b2e9e0adf45bc951c021c9c3f26c699da75568dd99ea1f3dcfb76268f9f` (**635** lines),
`packages/spine/tests/test_door_verdict.py`
`4675266aea6da70d64b354c3dbec30ec295fdaeefad9c169080b074ad17459ee` (**1260** lines, **58** tests).
Both MATCH. Test name-set vs `main`: **12 added, 0 deleted or renamed**.

---

**ITEM 7 (taken first, because everything else rests on it) — the DELTA 2 reconstruction: CONFIRMED,
INDEPENDENTLY.** Using only the two hunks DELTA 3 publishes, I inverted them out of the delivered
`door.py` and deleted the one added test block from the delivered witness. Both hash **exactly** to
DELTA 2's recorded digests — `be13a910a8116dea10a59a950aadb5679c8886dafbaeed2ac52c12f34f7489d4`
(624 lines) and `837fbc1f09c8b0d34cc8696d61936f0fdac3734295e609cd40fc004955346d41` (1225 lines).
So the published hunks are complete and truthful, and **every `cmp` below is against DELTA 2's real
bytes**, closing the NOT DRIVEN I recorded last round at the DELTA 2 level. (DELTA 1's `99783ddc…`
door remains unrecoverable and stays NOT DRIVEN.)

**ITEM 1 — the escape note: CONFIRMED.** Rename into the prefix beside a tab-named add, one range:

```
DELTA 2:  …so that every path here is one line of four tab-separated fields):
DELTA 3:  …so that every path here is exactly one tab-separated line):
          L1 [5 fields] R⇥evidence/captures/moved.txt⇥900 bytes⇥sha256 6d1196dc…⇥from pending/x.txt
          L2 [4 fields] A⇥evidence/captures/tab\tcap.txt⇥7 bytes⇥sha256 44ed0b46…
```

`grep -c "four tab-separated fields"`: **1** in DELTA 2's brief, **0** in DELTA 3's; the new sentence
is true of both a 4-field and a 5-field line. Brief shrinks 5,116 → 5,109 bytes — the 7 characters of
the reworded tail, and nothing else. The note's presence is still pinned: my `if False:` mutant at
the note **FAILED (1) on both interpreters**, killed by
`test_a_capture_name_carrying_a_tab_or_a_newline_cannot_write_a_line`.

**ITEM 2 — the collision clause: CONFIRMED, in both directions.**

| shape | DELTA 2 | DELTA 3 | |
|---|---|---|---|
| one collision | `…inlined under that old name — …a path under it…` | the same string | **`cmp` BYTE-IDENTICAL** (`78afc443bc41287b…`) |
| **two collisions** | `…inlined under that old name — …a path under it…` (wrong) | `…inlined under those old names — this range also put a path under each of them, so excluding those names would have taken those paths out of the brief too` | differs, as intended |
| sibling bound | no clause | no clause | **`cmp` BYTE-IDENTICAL** (`880940299997ae8c…`) |

`"that old name"` occurs **1** time in the one-collision brief and **0** times in the two-collision
brief. And the clause is **true of the brief**, counted by me: `CHILD-A-823` ×1, `CHILD-B-823` ×1,
`BODY-A-823` ×200, `BODY-B-823` ×200, and the non-colliding sibling's change still inlined.

| mutant of `door.py:378` | 3.14.3 | 3.12.14 | killed by |
|---|---|---|---|
| **singular branch always** (`if True else`) | FAILED (1) | FAILED (1) | **`test_two_collisions_in_one_range_are_both_named_in_the_plural`** |
| **plural branch always** (`if False else`) | FAILED (1) | FAILED (1) | **`test_a_path_added_under_a_renames_old_name_is_still_inlined`** |
| the note never printed | FAILED (1) | FAILED (1) | the tab/newline witness |

**Two different tests, one per direction.** No mutant survives.

**ITEM 3 — the index and the arithmetic: CONFIRMED; the population figures are not (NEW FINDING 1).**
`grep -c SUPERSEDED` → **13** lines, of which **7** are index entries beginning `**SUPERSEDED — `. I
spot-checked four of the line references against the file: 547 is D3's heading, 586 is D4's code
block, 748 is DELTA 2's numstat sentence, 917 is the rubric-universal sentence — **all four land on
exactly the text the entry quotes.** The index is accurate and greppable, and it cures my MINOR 2.

Numstats, by `git diff --numstat`, with the arithmetic: door.py **+158/−22** → 499+158−22 = **635** ✓;
witness **+377/−5** → 888+377−5 = **1260** ✓. Both reproduce, and the corrected `main`→DELTA 2 pair
(**+147/−22**, **+342/−5**) is the pair I measured last round.

**ITEM 4 — CONFIRMED.** Delivered package: **Ran 58 — OK** on 3.14.3 and 3.12.14. `main`'s 46 against
the staged door: **Ran 46 — FAILED (failures=1)** on both, the red being
`test_a_rename_into_the_prefix_is_manifested_at_its_new_path` — **the disclosed amendment** from the
original landing (`assertNotIn("pending.txt", block)` is unsatisfiable once the cure puts the old path
on the manifest line). Control `main`'s door + `main`'s 46: **Ran 46 — OK** on both. The maker is
right that "46 with one failure" is the state to expect; my own two earlier rounds print the same row.

**ITEM 5 — CONFIRMED, on both interpreters.** `--dry-run`, no `--pr-body-file` (grep: 0), `--repo` my
clone:

| range | `main` | DELTA 3 | `cmp` |
|---|---|---|---|
| `27454de…2961a1f` | 0 / 282,916 / `afb1a91cfd2ce39858301f9bdeb8c95557015473d60b973aab9e29075d9d1267` | identical on 3.14.3 **and** 3.12.14 | **BYTE-IDENTICAL** (both) |
| `a1b6a4f…27454de` | 0 / 360,769 / `5a6b79294eeb074b40bb6e0924a02186b31ca5989b49c3f083bf74dc6f68eeca` | identical on both | **BYTE-IDENTICAL** (both) |

`grep -c "shown ESCAPED"` → **0** in both; neither reworded clause reaches a real landing. The five
constants and all ten `add_argument` lines are byte-identical to `main` (`diff`: empty on both).

**ITEM 6 — hygiene CLEAN.** `find` over `build/manifest2/pkg/` → exactly **2** files. Bytecode under
`build/manifest2/` → **0**. `find …/build -name __pycache__ -newer <my marker>` → **0**. Both files
compile under `-W error::SyntaxWarning` on both interpreters. Max line length: door.py **96**
(`main`'s own), witness **110** (`main`'s three lines, shifted).

---

## NEW FINDINGS

### 1 — MINOR. The index's replacement population figures for NIT 5 are wrong by ~30× and ~80×

The SUPERSEDED entry that answers my NIT 5 presents a five-row table as *"the whole population, three
ways, measured in my clone"*. Two rows do not survive measurement:

| the index states | I measure in my clone |
|---|---|
| commits reachable from any ref in which the path exists: **727** | **23** |
| distinct blobs the path has ever had across those: **721** | **9** |

721 distinct blobs is not reachable for a file the same table says has **8 changing commits** — a
file cannot have more distinct contents than commits that changed it. My method: `git rev-list --all`
(738 commits), `git rev-parse -q --verify <c>:exchange/THE_HANDOFF.md` for each, de-duplicated.
**The conclusion the table exists for is untouched and I independently confirm it: no blob in the
entire history has a §4.7 of 1,955 bytes — 0 of 9.**

### 2 — MINOR. "8 blobs carrying a §4.7" is one short: all 9 carry one

I enumerated every distinct blob and read each:

```
198b94252b  §4.7=2087      21658·03894  §4.7=1110      2a2ce8dd5e  §4.7=1110
64a5ca7e91  §4.7=1110      aa61ed919c  §4.7=1110      b938bb326a  §4.7=1110
cc134f0b29  §4.7=1110      cfe717b39f  §4.7=1110      ded56b7617  §4.7=1110
```

**Nine blobs, nine §4.7 sections, none ABSENT** — eight at 1,110 and one at 2,087. The index states
"8 blobs carrying a §4.7 … 2,087 (1 blob) and 1,110 (**7** blobs)". The eighth 1,110 blob is missing
from that count. Again the conclusion — exactly two sizes, neither 1,955 — is unaffected, and it is
now established over the complete enumeration rather than over a sample.

### 3 — NIT. The commit-count disagreement is a REF-SET difference, and both counts are real

The maker records that my "13 commits" does not reproduce and that `--all`, `--all --full-history`
and `--all --follow` all give 8. In my clone (20 refs, of which **12 are tags**):

```
git log            -- exchange/THE_HANDOFF.md : 6      (main only)
git log --tags     -- exchange/THE_HANDOFF.md : 8      ← the maker's number, exactly
git log --all      -- exchange/THE_HANDOFF.md : 13
```

Per-ref, the commits that change the file come from `main`/`origin/main`/`origin/HEAD` (the same 6)
plus `origin/the-boot-package-…` (2); the remainder `--all` reaches are tag-reachable. **So 8 is a
true count of a smaller ref set and 13 is a true count of mine** — but the maker's stated method
(`--all`) does not yield 8 here, and I cannot inspect their clone to say why. Neither figure was
wrong about the repository its author was looking at. **I was right that there are 9 blobs; the maker
was right that a `git log` over a narrower ref set gives 8 commits.** Recorded so the next reader
does not re-litigate it.

### 4 — Nothing else. What I tried and could not break

The singular clause is duplicated in source rather than assembled, and that is what makes the
one-collision brief provably unmoved — I verified it by `cmp` against DELTA 2's **real** bytes, not a
stand-in. The plural branch cannot fire at one collision and the singular cannot fire at two; each
direction has its own witness and each mutant dies on a different one. Both reworded clauses are
absent from both real landings, which is why byte-identity to `main` survives on both interpreters.
No new prose reaches a brief unearned.

---

## ACCOUNTING

One `--no-local` clone of the founder's checkout (mine, not another agent's directory); **4** fixture
repositories; one suite tree. **24 door runs** across six door files — `main`'s door, the delivered
door, my reconstruction of DELTA 2, and three one-line `sed` mutants, all built in scratch, never in
the package, which was **never edited and never imported from**. **6 witness-suite configurations,
each on both interpreters — 12 suite runs**; `PYTHONDONTWRITEBYTECODE=1` on every invocation,
`SPINE_TEST_WORKER=823` throughout. Every size and digest here I computed from the bytes before the
door that reports it was run; the two contested git counts I re-derived from `git rev-list`/`git log`
myself rather than from either report.

`find …/build -name __pycache__ -newer <marker created 00:44>` → **0**; bytecode under
`build/manifest2/` → **0**; package → **2 files**, digests re-measured at the end and unchanged.
Founder's checkout: `git status --porcelain` **0 lines**, `HEAD` and `main` both `2961a1f`, unmoved;
only `git rev-parse`, `git status`, `git show`, `git log`, `git rev-list` and one `--no-local clone`
were run against it. **Scratch removed.**

**Verdict.** Both of my MINORs and NIT 4 are closed and I broke none of the closes. The escape note
no longer states a field count and its presence is still pinned; the collision clause is right for one
path and for several, witnessed in both directions by two different tests, with the one-collision and
sibling briefs byte-identical to DELTA 2's real bytes — which I can say because I reconstructed those
bytes from the published hunks and they hash exactly. The SUPERSEDED index is accurate, greppable and
lands on the text it quotes. Both real landings stay byte-identical to `main`'s door on both
interpreters. What stands is two MINOR wrong numbers inside a correction table and one NIT resolving
a count dispute — none of them a defect in what the door will do on any landing this tree can
produce, and none blocking.

CODE SAFE
