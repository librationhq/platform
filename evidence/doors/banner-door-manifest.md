# BANNER DOOR — "the door manifests captures" (L4-manifest)

**Door:** banner door for the manifest landing. Independent of the maker, of the
code door and of the coordinator: I wrote none of this package, none of the
banner, and did not speak with the maker.
**Model:** Opus 5, 1M context (`claude-opus-5[1m]`), read from this session's own
system prompt. **Effort:** maximum, as launched by the coordinator.
**Date:** 2026-09-10.
**Clone:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/banner-door-manifest-clone`,
`git clone` of `/Users/deepankerseth/Work/Libration AI Platform`, `git reset --hard
d859d82` (= `main`, "#143"), the package's five files copied over it. The founder's
checkout was read once, by `git clone`, and never written.

**The object, measured by me:**

```
58e39858059df617446b615ff0284f25121c70b8d430930558e5a4bb9a8540c2  build/banner-manifest.txt
3786 bytes

0f6453fa946b969b5638469e4af6b285338c3bbf86288a3336b26eb4fa78a4b0  build/land-msg-manifest.txt
2738 bytes
```

Both match the shas the charge states.

**The package I judge the banner against, measured by me:**

```
80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278  pkg/tools/door.py
a8bc3c0b94b024e321319c213f7b8bb2a364487991856854dcf647abfda8c315  pkg/packages/spine/tests/test_door_verdict.py
621c4b8a474f0e69e76dcd95a7846e3024917c683af67573247c218a1cc37ccd  pkg/evidence/doors/banner-door-model.md
9744f843d2d4b81ee76b5885d6db3601c702ad3e78c288e7ac7a7be73080146a  pkg/evidence/doors/code-door-harness.md
4d6177ed7c4adced422104c95063a1abbccd64571284ba1d3859a71d627caf75  pkg/evidence/doors/records-door-143.md
```

The first two match the shas the charge states for the current (post-delta)
package. `pkg/` holds those five files and no sixth (`find pkg -type f`).

**What I read before judging:** the brief; `build/manifest/DESIGN.md`;
`build/manifest/MAKER-REPORT.md`; `build/manifest/doors/code-door-manifest.md`
in full, both rounds (last line **CODE SAFE**); `build/banner-manifest-draft.md`;
`build/fill-banner-manifest.py` (run WITHOUT `--write`); `build/free-tree-window-manifest.sh`.

---

## CHARGE 1 — EVERY NUMBER

I enumerated every numeral in the banner (26 numeral tokens, 7 number-words,
counted by regex). They reduce to **18 distinct claims**: the 15 in the ledger
table at the end of this charge, plus three enumeration claims — that the two
rewritten files are the two named, that the three carried reports are the three
named, and that the three remaining paths are the three the window writes. Each is
driven below against a measurement I made, not against the fill's output.
(I did run the fill without `--write` afterwards, as a second opinion — it agrees
with me on every one. Where I quote the fill it is corroboration, never my source.)

### The path arithmetic — banner ¶1

> "2 tracked files are rewritten (`packages/spine/tests/test_door_verdict.py`,
> `tools/door.py`), 3 door reports land under `evidence/doors/`
> (`banner-door-model.md`, `code-door-harness.md`, `records-door-143.md`),
> `session/HANDOFF_LOG.md` gains an entry, `evidence/doors/README.md` is
> re-derived, and this banner is appended — **8 paths in all.**"

`git status --porcelain` in my clone, package applied:

```
 M packages/spine/tests/test_door_verdict.py
 M tools/door.py
?? evidence/doors/banner-door-model.md
?? evidence/doors/code-door-harness.md
?? evidence/doors/records-door-143.md
```

Exactly two `M` and three `??`. **2 tracked files rewritten** ✓ — and they are
those two, by name ✓. **3 door reports under `evidence/doors/`** ✓, those three,
by name ✓; both `M` paths exist at `d859d82` and all three `??` do not
(`git cat-file -e d859d82:evidence/doors/<name>` → non-zero for each).

The remaining three are the window's own work, not in the package: `fix_plan.md`
(this banner appended), `session/HANDOFF_LOG.md` (one entry), and
`evidence/doors/README.md` (re-derived). I confirmed all three exist at `d859d82`
and that `free-tree-window-manifest.sh` writes exactly those three and no fourth
(the `PY2` heredoc appends to `fix_plan.md` and `session/HANDOFF_LOG.md`; the
README re-derivation is the `evidence/doors/README.md` step). **2 + 3 + 3 = 8.**
The count is right and the enumeration beneath it is complete — the banner names
all eight, so the headline count has its split.

### The diff arithmetic — banner ¶1

> "In the rewritten files: 12 hunks, 299 lines added, 9 removed."

```
$ git diff --numstat
230	0	packages/spine/tests/test_door_verdict.py
69	9	tools/door.py
→ added 299, removed 9

$ git diff --stat
 2 files changed, 299 insertions(+), 9 deletions(-)
```

**299 added, 9 removed** ✓, and the sentence's scope — "in the rewritten files" —
is exactly `git diff`'s scope, the two tracked files, excluding the three
untracked ADDs. That scoping is correct and it is the honest one: the three
carried reports add 259,251 bytes that these numbers do not cover, and the banner
does not pretend otherwise (¶6 carries them separately).

**12 hunks** — measured `git diff | grep -c '^@@'` = **12** (door.py 8, the test
file 4). ✓ At zero context the count is 14 (door.py 10); the banner's figure is
the default-context one, which is the convention the fill states for itself
("diff -u hunks") and the one the code door used in round 1. I checked that this
is not a coincidence of a favourable convention: the code door's round-1 table
enumerated 8 hunks in `door.py` at default context, and the round-2 delta added
no hunk to `door.py` (it edited two existing ones: the docstring clause and the
name-status call), so 8 + 4 = 12 is stable across both rounds. ✓

### The test counts — banner ¶4

> "`test_door_verdict.py` goes from 32 to 42 tests"

```
$ git show d859d82:packages/spine/tests/test_door_verdict.py | grep -c '    def test_'
32
$ grep -c '    def test_' packages/spine/tests/test_door_verdict.py     # staged
42
```

**32 → 42** ✓ by static count, and confirmed dynamically under charge 5 below
(`Ran 32` on the clean clone, `Ran 42` with the package). Both numbers are the
current package's, not round 1's 41 — the fill was re-run after the delta, and
the banner carries the post-delta figure.

### The cap — banner ¶2

> "`tools/door.py` refuses a diff over 800,000 bytes"

On `main`: `tools/door.py:124` is `MAX_DIFF_BYTES = 800_000`. ✓ The banner writes
the literal with thousands separators; the source writes it with an underscore.
Same number. The staged file carries the same literal, unchanged, at line 131 —
so "refuses a diff over 800,000 bytes" is true both before and after, which is
what the sentence needs (it is describing the standing constraint the change
exists for).

> "(exit 2, a COMMENT, a red job)"

`tools/door.py` on `main`: the over-cap branch raises `CouldNotJudge`, `main`
returns `exit_code(None)`, and `exit_code` maps a `None` verdict to **2**. The
workflow posts exit 2 as a COMMENT and fails the job. ✓ (I did not re-derive the
workflow's mapping from scratch — the code door drove it in round 1, check 2, and
I confirmed the three links in `door.py` and `door.yml` myself.)

### THE NEED — banner ¶2

> "The next landing, the proof's evidence, was measured on 2026-09-10 at
> 2,348,777 bytes, of which 1,888,315 bytes are 35 gate captures under
> `evidence/captures/`"

I re-summed the five groups myself, from the staged tree, with `find`/`wc -c`,
before running the fill:

| group | source | files | bytes |
|---|---|---|---|
| gate captures | `build/proof/pkg/evidence/captures/` | **35** | **1,888,315** |
| identity proof | `build/proof/pkg/evidence/identity/` | 7 | 9,922 |
| the three carried reports, **as landed** | `build/manifest/pkg/evidence/doors/` | 3 | 259,251 |
| harness design + research | `build/harness/DESIGN.md` + `research/*.md` | 8 | 138,543 |
| this landing's capture | `captures/land-capture-model.txt` | 1 | 52,746 |
| | | **54** | **2,348,777** |

```
1,888,315 + 9,922 + 259,251 + 138,543 + 52,746 = 2,348,777
```

**The banner's figure IS that sum.** ✓ Exactly, to the byte, and it is the sum of
the *landed* groups — in particular the carried reports enter at **259,251**, the
post-redaction figure, not the 258,861 of `build/model/doors/`. That was the code
door's Advisory 1/6; the coordinator cured `DESIGN.md`, and I confirm the banner
never carried the stale number: 2,348,777 − 259,251 + 258,861 = 2,348,387, which
appears nowhere in the banner or the message.

**35 captures, 1,888,315 bytes** ✓ — independently `find | wc -l` = 35 and the
`wc -c` sum = 1,888,315. The date "2026-09-10" is today, and the fill's `LANDDATE`
is the date it ran. ✓

The message's ¶2 carries the same three figures (`2,348,777`, `1,888,315`, `35`,
`2026-09-10`, `800,000`) and I checked each against the same measurements. No
contradiction between banner and message on any number.

### The one number the banner does NOT claim

The code door measured L4b's inlined remainder at **~466 KB** with captures
manifested, against the 800,000 cap. **The banner nowhere claims L4b fits.** It
claims only that inlining "trips the cap" — which is the *need*, and is true
(2,348,777 is 2.94× the cap). I record this as correct restraint rather than an
omission: the fit is the code door's measurement of a landing that does not exist
yet, and a banner that claimed it would be claiming a future landing's diff.

### Numbers ledger, charge 1

| claim | banner's figure | my measurement | verdict |
|---|---|---|---|
| tracked files rewritten | 2 | 2 (`git status`) | ✓ |
| door reports carried | 3 | 3 | ✓ |
| total paths | 8 | 2+3+3 | ✓ |
| hunks | 12 | 12 (default context) | ✓ |
| lines added | 299 | 299 (`numstat`) | ✓ |
| lines removed | 9 | 9 (`numstat`) | ✓ |
| tests before | 32 | 32 (`def test_` at `d859d82`) | ✓ |
| tests after | 42 | 42 (`def test_` staged) | ✓ |
| the cap | 800,000 | `MAX_DIFF_BYTES = 800_000` | ✓ |
| exit code | 2 | `exit_code(None)` → 2 | ✓ |
| the measured need | 2,348,777 | re-summed: 2,348,777 | ✓ |
| capture bytes | 1,888,315 | re-summed: 1,888,315 | ✓ |
| capture count | 35 | 35 | ✓ |
| redaction spans | seven | driven under charge 7 | ✓ |
| the date | 2026-09-10 | today | ✓ |

**CHARGE 1: PASS.** No refusal. Every number in the banner is a number I measured.

---

## CHARGE 2 — THE §4.6 SENTENCE, IN BOTH STATES OF THE PROTECTION

> "`tools/door.py` refuses a diff over 800,000 bytes (exit 2, a COMMENT, a red
> job), and the door's job is one of the ten check runs §4.6 requires, so a
> landing whose diff exceeds the cap cannot merge whether or not the reviews rule
> is on."

Three links. I drove each from `main`, not from memory.

### Link 1 — over the cap ⇒ exit 2 ⇒ COMMENT ⇒ red job

`tools/door.py` (`main` and staged, the same code):

```python
    if size > MAX_DIFF_BYTES:
        raise CouldNotJudge("the diff is %s bytes, over the %s-byte cap this door can "
                            "read whole; it needs a door with a human hand" …)
```

`CouldNotJudge` → `main` returns `exit_code(None)`; `exit_code` is
`return EXIT.get(verdict, COULD_NOT_JUDGE)` with `EXIT = {"SAFE": 0, "REFUSED": 1}`
and `COULD_NOT_JUDGE = 2`, so a `None` verdict is **2**. ✓

`.github/workflows/door.yml`, the "Post the verdict" step:

```bash
          case "$CODE" in
            0) EVENT=APPROVE ;;
            1) EVENT=REQUEST_CHANGES ;;
            *) EVENT=COMMENT ;;
          esac
```

Exit 2 falls to `*)` → **COMMENT**. ✓ And `door.yml`'s **last step**, "The job is
green only on SAFE":

```bash
          case "$CODE" in
            0) echo "RECORDS SAFE" ;;
            1) echo "RECORDS REFUSED — see the review"; exit 1 ;;
            *) echo "the door could not judge (exit $CODE) — never approves"; exit 1 ;;
          esac
```

Exit 2 → `*)` → `exit 1` → **red job**. ✓ All three of the banner's parenthetical
("exit 2, a COMMENT, a red job") are the measured chain.

### Link 2 — "one of the ten check runs §4.6 requires"

`exchange/THE_HANDOFF.md` at `d859d82`, §4.5:

> "**All ten runs must read `completed|success`.** The ten, by name:"

and the list carries, on its own line, `the door (libration-door)`. `door.yml`
line 101 is `name: the door (libration-door)` — the same string, character for
character. §4.6 condition 2 is:

> "The raw API shows **ten check runs, every one `completed|success`** (§4.5)."

So the door's job **is** one of the ten, and §4.6 **does** require all ten. ✓ Both
halves of the clause are literal.

### Link 3 — "whether or not the reviews rule is on"

This is the load-bearing half, and §4.6 answers it in its own words. §4.6
condition 3 is the only place the protection's state enters:

> "Whether that approval is also *required* is read from `gh api
> repos/librationhq/platform/branches/main/protection`: while it carries no
> `required_pull_request_reviews`, no review and the door's `APPROVE` both pass
> (the door posts whenever its secrets exist, rule or no rule); once it does, the
> door's `APPROVE` is required. … a `REQUEST_CHANGES` or `COMMENT` as the door's
> most recent review is a refusal in every state."

"the reviews rule" in the banner = `required_pull_request_reviews` in §4.6. Taking
the two states:

| | reviews rule OFF | reviews rule ON |
|---|---|---|
| §4.6 cond. 1 — door returned SAFE | **fails** (verdict is could-not-judge) | **fails** |
| §4.6 cond. 2 — ten runs `completed\|success` | **fails** (the door's job is red) | **fails** |
| §4.6 cond. 3 — door's latest review is APPROVE | **fails** — a COMMENT "is a refusal in every state" | **fails** (and the APPROVE is required) |

**All three of §4.6's conditions fail in both states**, and the banner's sentence
only needs one of them. The banner picks condition 2 — the check-run one — which
is the correct pick, because it is the condition that does *not* depend on the
protection's state. Condition 3 would not have carried the claim on its own in the
OFF state without §4.6's "in every state" clause; condition 2 never depended on
the state at all. **The sentence is true in both states.** ✓

**One thing the sentence claims and one it does not, stated so the record is
exact.** Its warrant is §4.6 — the ceremony the lander executes — and §4.6 is
binding on the lander in both states. Whether GitHub's *own* required-status-check
list mechanically contains `the door (libration-door)` is a branch-protection
setting I did not read (I made no network call, per my charge). The sentence does
not claim that it does; it says "§4.6 requires", and §4.6 does. I record the
distinction rather than let "cannot merge" be read as a claim about GitHub's
enforcement that I did not verify. Under the ceremony, which is the frame the
sentence names, it is true.

**One antecedent worth naming.** The chain presupposes the door actually ran:
`door.yml` gates every judging step on `env.DOOR_CONFIGURED == 'true'`, and while
the founder's three secrets do not exist the job is green with no verdict. But in
that state `door.py` never runs and so never trips the cap, so the banner's
conditional ("a landing whose diff exceeds the cap") is never satisfied there. The
antecedent is not a hole in the sentence.

**CHARGE 2: PASS.** No refusal.

---

## CHARGE 3 — EVERY MECHANISM SENTENCE, AGAINST THE STAGED `door.py`

Nine mechanism claims in banner ¶3. Each is quoted, then the code that settles it.

**(1) The constant.** Banner: "`tools/door.py` carries `MANIFEST_PREFIXES = …`".
`tools/door.py:138`:

```python
MANIFEST_PREFIXES = ("evidence/captures/",)
```

The tuple, the trailing comma, the trailing slash — as the banner states. ✓
(But see **ADVISORY 1** below on how the banner *renders* it.)

**(2) "A changed path under a manifested prefix is never inlined".**

```python
    diff = git(root, "diff", diff_range, "--", ".",
               *(":(exclude)%s" % pre for pre in MANIFEST_PREFIXES))
```

One `:(exclude)` element per prefix, star-unpacked, passed through `argv` (`git()`
is `subprocess.run(["git", "-C", root, *args], …)`, a list — no shell). ✓

**(3) The manifest line's fields.** Banner: "the brief carries one line for it —
the git status, the path, the byte size of the blob at head, and the sha256 of
that blob's bytes".

```python
        manifest.append("%s\t%s\t%s bytes\tsha256 %s"
                        % (status, path,
                           git(root, "cat-file", "-s", "%s:%s" % (head, path)).strip(),
                           hashlib.sha256(blob_bytes(root, head, path)).hexdigest()))
```

Four fields in the banner's order: status, path, size, digest. ✓ "of the blob at
**head**" — both git calls are `"%s:%s" % (head, path)`. ✓ "the sha256 of that
blob's **bytes**" — `blob_bytes` runs `subprocess.run(…)` with **no `text=True`**,
so it returns `bytes`; its docstring says why ("a manifested digest must be over
what git stores, not over a decoding of it"). The banner's word "bytes" is
load-bearing and the code earns it. ✓

**(4) "a deletion carries "deleted" and no size or digest".**

```python
        if status.startswith("D"):        # nothing at head to size or digest
            manifest.append("%s\t%s\tdeleted" % (status, path))
            continue
```

The `continue` is before either subprocess, so neither a size nor a digest is
computed, let alone emitted. ✓ The banner's quoted token `"deleted"` is the literal
in the format string. ✓

**(5) "a rename is manifested at its new path".**

```python
        status, path = (field[0][0], field[-1]) if len(field) > 2 else (field[0], field[1])
```

A rename line is `R<score>\t<old>\t<new>`, three fields, so `field[-1]` is the new
path and `field[0][0]` is `R` rather than the similarity score. ✓ Witnessed by
`test_a_rename_into_the_prefix_is_manifested_at_its_new_path` (green).

**(6) "the 800,000-byte cap applies to the inlined diff alone".**

```python
    size = len(diff.encode())
    if size > MAX_DIFF_BYTES:
```

`diff` at that point is already the excluded one, and the `manifest` list is built
above and never added to `size`. ✓ The code's own comment says the same ("THE CAP
IS ON THE INLINED DIFF ALONE").

**(7) "The user turn gains a section after the changed paths … present only when N
is not zero".**

```python
        f"PATHS CHANGED (git diff --name-status):\n{paths}\n"
        + (f"MANIFESTED EVIDENCE ({len(manifest)} path(s); their bytes are not in this "
           "brief — judge their names, count and digests against the banner, the README "
           "and the commit message):\n" + "\n".join(manifest) + "\n\n" if manifest else "")
        + f"COMMIT(S) IN THE RANGE (sha then full message):\n{log}\n"
```

**After the changed paths** ✓ (spliced between `PATHS CHANGED` and `COMMIT(S)`).
**Present only when N is not zero** ✓ — the conditional expression yields `""` on
an empty `manifest`, witnessed by `test_with_nothing_manifested_the_section_is_absent`.
On the quoted *text* of the section, see **ADVISORY 2**.

**(8) The "in full" sentence.** Banner: it "now says "in full for every path
outside the manifested prefixes"".

```python
        f"`git diff {rng}` in full for every path outside the manifested prefixes "
        f"({prefixes}); if it is not, refuse.\n\n"
```

with `prefixes = ", ".join("`%s`" % pre for pre in MANIFEST_PREFIXES)`. I tested
the banner's quoted fragment for literal membership in `tools/door.py`: **HIT**,
byte-exact. ✓ And the prefixes are rendered *from the constant*, so the sentence
cannot fall out of step with a future prefix.

**(9) "the transcript header records the manifested count".**

```python
        n = re.search(r"^MANIFESTED EVIDENCE \((\d+) ", user, re.M)
        write(a.out, head_line
              + f"_model: {a.model}; effort: {a.effort}; brief written before the call, "
                f"per §4.10; manifested: {n.group(1) if n else 0}_\n\n"
```

✓ — and it records it by reading back the brief it wrote, not by counting twice,
so the header cannot claim a manifest the user turn lacks.

### ADVISORY 1 — the banner mis-renders the constant it quotes (markdown)

`build/banner-manifest.txt`, ¶3, the exact bytes:

```
`tools/door.py` carries `MANIFEST_PREFIXES = `("evidence/captures/",)``.
```

The draft (`build/banner-manifest-draft.md:19`) is
``> **THE MECHANISM.** `tools/door.py` carries `MANIFEST_PREFIXES = __PREFIXES__`.``
and the fill substitutes `__PREFIXES__` with a value that *already carries its own
backticks* (`fill-banner-manifest.py`'s `PREFIXES` token, whose printed value is
`` `("evidence/captures/",)` ``). The two pairs nest, and the result is not the
code span the draft intended.

Measured, over the whole banner: **42 backtick runs of length 1, and one run of
length 2** — the doubled run at offset 1266, immediately after `,)`. Under
CommonMark a run of two backticks closes only on the next run of exactly two;
there is none, so it renders as two literal backtick characters, and
`("evidence/captures/",)` — the actual value of the constant, the thing the
sentence exists to state — renders as **plain prose, not code**, followed by two
stray backticks. `build/land-msg-manifest.txt` has the same sentence correct
(18 runs, all length 1: ``MANIFEST_PREFIXES = `("evidence/captures/",)` ``), so the
banner and the message disagree in rendering while agreeing in substance.

**Not a refusal:** the claim is true — `door.py:138` carries exactly that tuple.
This is a rendering defect in the artefact that lands in `fix_plan.md`, not a false
statement. *Cure, in the draft:* `MANIFEST_PREFIXES = __PREFIXES__` without the
surrounding backticks, since the token supplies its own.

### ADVISORY 2 — the quoted section header differs from the code's literal in one token

Banner ¶3 puts the section header in quotation marks:

> "MANIFESTED EVIDENCE (N paths; their bytes are not in this brief — judge their
> names, count and digests against the banner, the README and the commit message)"

The code emits:

```
MANIFESTED EVIDENCE (3 path(s); their bytes are not in this brief — judge their names, count and digests against the banner, the README and the commit message):
```

Two differences, measured by literal string test: the banner writes **`paths`**
where the code writes **`path(s)`**, and the banner drops the trailing **colon**.
Everything else — all 118 characters from "their bytes" to "commit message" — is
byte-exact against the source literal (I tested each fragment for membership in
`tools/door.py`: HIT on all). `build/land-msg-manifest.txt` carries the identical
paraphrase, so the two agree with each other and differ from the code in the same
one token.

**Not a refusal:** `N` is plainly the banner's placeholder for the count, and no
claim about behaviour is wrong. But this is a sentence in quotation marks about a
string a records door can read out of the diff, and §4.7 check 3 has that door
comparing quoted text against its source. *Cure:* quote `path(s)` and keep the
colon, or drop the quotation marks and paraphrase openly.

### ADVISORY 3 — "no manifested byte enters the brief" has a measured exception

Banner ¶3: "The inlined diff is `git diff` with each prefix excluded, **so no
manifested byte enters the brief**, and the 800,000-byte cap applies to the inlined
diff alone."

I built the case myself rather than relay it (`…/tmp/bd-rename`, real `git`):
`evidence/pending.txt` (50 lines of `MANIFESTEDBODYLINE`) renamed to
`evidence/captures/moved.txt`, plus one ordinary edit. Measured:

```
name-status: R100  evidence/pending.txt  evidence/captures/moved.txt
full  git diff                              :   261 bytes
git diff -- . ':(exclude)evidence/captures/':  1267 bytes      ← LARGER
occurrences of the manifested blob's body in the excluded diff: 50
```

The pathspec removes the new path, which destroys git's rename pairing, so the old
path returns as a whole-file deletion and every line of the body is inlined —
while the new path is *also* manifested with its size and digest. This
independently reproduces the code door's **open Advisory 3**, which its round-2
ledger leaves "open, untouched".

**Why this is an advisory and not a refusal, and the competing reading named.**
The sentence turns on what "a manifested byte" means. *Path-scoped* — "a byte of a
path that is manifested" — it is **true**: no path under `evidence/captures/` has a
hunk in the inlined diff, ever; the pathspec matches on the path git *stores* and
cannot miss. *Content-scoped* — "a byte of a blob that is manifested" — it is
**false**, by the 50 occurrences above. The antecedent clause ("the inlined diff is
`git diff` with each prefix excluded") is exactly true under both readings, and a
sentence about a pathspec most naturally takes the path-scoped reading. Weighing
with it: the reach in this landing is **zero** — I re-derived it, `comm -12` of the
35 staged capture basenames against the 54 under `evidence/captures/` at `d859d82`
gives **0 overlap**, so all 35 are adds and no rename-in exists; and the failure
direction is toward a *larger* diff, i.e. toward the cap and exit 2, never toward a
false approve. I record the falsifying measurement here so the ambiguity is on the
record rather than resolved silently in the banner's favour.

**CHARGE 3: PASS**, with Advisories 1, 2 and 3.

---

## CHARGE 4 — "NOTHING ELSE IN THE PROGRAM MOVES"

> "Nothing else in the program moves: the harness call, the verdict grammar, the
> exit codes."

The sentence names three things. I tested all three **byte-exactly**, by extracting
each top-level region from `git show d859d82:tools/door.py` and from the staged
file and comparing the strings — not by reading hunk headers:

| the banner's term | region(s) in `door.py` | main vs staged |
|---|---|---|
| the harness call | `call_harness` | **IDENTICAL** |
| the verdict grammar | `parse_verdict`; `SAFE, REFUSED = "RECORDS SAFE", "RECORDS REFUSED"` | **IDENTICAL** |
| the exit codes | `exit_code`; `EXIT = {"SAFE": 0, "REFUSED": 1}`; `COULD_NOT_JUDGE = 2` | **IDENTICAL** |

And, unclaimed but checked: `git`, `rubric`, `commit_exists`, `write` and
`HARNESS_USAGE_CAP_EXIT` are all **IDENTICAL**; `MAX_DIFF_BYTES = 800_000` is the
same line in both files. **The sentence is true on its own terms.** ✓

### Every hunk, placed

`git diff -U0 -- tools/door.py`, ten hunks (twelve at default context across both
files; `door.py` merges to eight):

| # | hunk | what it is | claimed by the banner where |
|---|---|---|---|
| 1 | `@@ -60,4 +60,10 @@` | the docstring's MANIFEST_PREFIXES exception, incl. the deletion carve-out | ¶3 (the whole mechanism) |
| 2 | `@@ -92,0 +99 @@` | `import hashlib` | ¶3 "the sha256 of that blob's bytes" |
| 3 | `@@ -124,0 +132,7 @@` | `MANIFEST_PREFIXES` + its six-line comment | ¶3 "carries `MANIFEST_PREFIXES = …`" |
| 4 | `@@ -147,0 +162,12 @@` | `def blob_bytes(root, rev, path) -> bytes` | ¶3 "the sha256 of that blob's **bytes**" |
| 5 | `@@ -193,2 +219,27 @@` | `build_brief`: the `-c core.quotePath=false` name-status call, the manifest loop, the `:(exclude)` diff | ¶3 (fields, deletion, rename, exclusion) |
| 6 | `@@ -201,0 +253 @@` | `prefixes = ", ".join(…)` | ¶3 the "in full" sentence's material |
| 7 | `@@ -221 +273,2 @@` | the "in full" sentence reworded | ¶3 "now says "in full for every path outside…"" |
| 8 | `@@ -227 +280,4 @@` | the MANIFESTED EVIDENCE section | ¶3 "The user turn gains a section…" |
| 9 | `@@ -398,0 +455,3 @@` | `main`: the read-back comment + `n = re.search(…)` | ¶3 "the transcript header records the manifested count" |
| 10 | `@@ -400 +459,2 @@` | `main`: `; manifested: {…}` in the header | ¶3, same clause |

`git diff -U0 -- packages/spine/tests/test_door_verdict.py`, four hunks
(`@@ -36,0 +37,11 @@`, `@@ -43,0 +55 @@`, `@@ -97,0 +110,57 @@`, `@@ -586,0 +656,161 @@`):
a docstring paragraph, `import hashlib`, the `CAPTURES`/`_manifest_repo`/
`_manifest_block` helpers, and the one new class — 230 added lines, **0 removed**.

**Every one of the fourteen hunks is claimed by the banner's own ¶3.** None is
undisclosed.

### Where my charge's proxy and the banner's sentence disagree, and how I ruled

My brief tests this sentence with a proxy: "any hunk outside `build_brief`, the
constant and the docstring is a refusal of that sentence." Applied literally, four
hunks fall outside that set — **2** (`import hashlib`), **4** (`blob_bytes`, a new
module-level function) and **9**/**10** (both in `main`).

I do not refuse on it, and I say why rather than pass over it. The banner's
sentence does not say "only `build_brief`, the constant and the docstring move";
it names three specific invariants, and all three are byte-identical. The four
hunks outside the proxy's set are each the machinery of something the banner
*explicitly claims* one paragraph earlier: `import hashlib` and `blob_bytes` are
how "the sha256 of that blob's bytes" is computed, and hunks 9–10 are the
"transcript header records the manifested count" the banner states in the very same
paragraph. A hunk the banner announces is not a hunk the banner conceals. The
proxy's three-region list is simply narrower than the banner's own disclosures —
it omits the transcript header, which ¶3 names — so the proxy, not the banner, is
what is incomplete here. Recording the disagreement so the coordinator can see I
applied the proxy and then measured past it, rather than not applying it.

**CHARGE 4: PASS.** No refusal.

---

## CHARGE 5 — THE WITNESSES

`SPINE_TEST_WORKER=733` (mine; the maker used 738, the code door 734), `PYTHON_COLORS=0`.

```
$ SPINE_TEST_WORKER=733 python3 -m unittest packages.spine.tests.test_door_verdict -v
Ran 42 tests in 15.277s
OK
```

42 green, matching the banner's "42". The clean clone at `d859d82` carries 32
`def test_`. ✓

### Every property the banner lists is a named test

Banner ¶4 lists seven properties. Each maps to exactly one test in the new class
`ManifestedEvidenceIsListedNeverInlined` (10 tests), and I read each test's body:

| # | the banner's property | the named test | the assertion that carries it |
|---|---|---|---|
| a | "a changed file outside the prefixes is inlined **and** an added capture's bytes are absent from the brief" | `test_a_capture_is_manifested_while_an_ordinary_file_is_inlined` | `assertIn("+changed", user, …)` **and** `assertNotIn("GATE CAPTURE BYTES", user, …)` — both halves |
| b | "the capture appears once in the manifest with its exact size and digest, both computed by the test itself" | `test_the_manifest_carries_the_exact_size_and_digest_once` | size and sha256 recomputed in the test from the fixture bytes; `_manifest_block` bounds the search to the section |
| c | "a capture larger than the cap does not trip it" | `test_a_capture_over_the_cap_on_its_own_does_not_trip_it` | no raise; `"800001 bytes"` present; body absent; whole turn under the cap |
| d | "a change larger than the cap outside the prefixes still refuses with the cap's reason" | `test_a_non_manifested_change_over_the_cap_still_could_not_judge` | `assertRaises(CouldNotJudge)`, `assertIn("over the 800,000-byte cap", reason)`, `assertIn("a door with a human hand", reason)` |
| e | "a deleted capture is manifested as deleted" | `test_a_deleted_capture_is_manifested_as_deleted` | green |
| f | "a file outside the prefixes is never manifested" | `test_a_path_outside_the_prefixes_is_never_manifested` | green |
| g | "with nothing manifested the section is absent **and** the "in full" sentence still names the prefixes" | `test_with_nothing_manifested_the_section_is_absent` | `assertNotIn("MANIFESTED EVIDENCE", user)`; `assertIn("in full for every path outside the manifested prefixes", user)`; **and** a loop `for prefix in MANIFEST_PREFIXES: assertIn(prefix, user, …)` |

**Seven for seven, each a named test, and the two compound properties (a and g)
have an assertion for each half** — g's second half is witnessed by a loop over the
constant, not by a hard-coded string, which is the stronger form. The three tests in
the class the banner does *not* list (`…rename_into_the_prefix…`,
`…non_ascii_capture…`, `…transcript_header…`) are extra coverage, not unclaimed
properties: the rename and the header are both claimed in ¶3 and both witnessed.

### The mutation the charge requires

Pristine copy kept at `/tmp/bd-pristine-733.py`
(`80fb1cf6…`, the package's own sha). Mutation: the exclude pathspec removed —

```python
-    diff = git(root, "diff", diff_range, "--", ".",
-               *(":(exclude)%s" % pre for pre in MANIFEST_PREFIXES))
+    diff = git(root, "diff", diff_range)
```

```
Ran 42 tests in 16.944s
FAILED (failures=2, errors=2)
  FAIL:  test_a_capture_is_manifested_while_an_ordinary_file_is_inlined
  FAIL:  test_a_non_ascii_capture_is_still_manifested
  ERROR: test_a_capture_over_the_cap_on_its_own_does_not_trip_it
  ERROR: test_the_manifest_carries_the_exact_size_and_digest_once
```

**Four witnesses go red**, including property (a) by name. **Restored** and
verified `cmp`-identical to the pristine copy; the final `tools/door.py` in my
clone hashes to `80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278`,
the package's sha. ✓

### ADVISORY 4 — "each building a temporary git repository" is a loose universal

Banner ¶4 opens: "`test_door_verdict.py` goes from 32 to 42 tests, **each building
a temporary git repository**: …". Counted over the whole population, by `ast`:

```
tests that build a temp dir/repo : 35 of 42
tests that do NOT                :  7 of 42
  VerdictIsTheLastLineExactly.*        (5 — parse_verdict on strings)
  TheExitMapIsTheProgramsOwn.*         (2 — exit_code on a verdict)
```

All **10 of 10** new tests build one (`_manifest_repo` + `tempfile`, every one).
So "each" is **true of the ten it introduces and false of the 42 it names**.

**Not a refusal:** the colon immediately after makes the referent the list of new
properties, and every listed member checks out; no number in the sentence is wrong.
But this is the one sentence in the banner most likely to draw a records door's
refusal at merge time — that door is instructed that "A UNIVERSAL IS A COUNT OVER
THE WHOLE POPULATION", and counting this one over 42 finds 7 counterexamples.
*Cure, three words:* "…goes from 32 to 42 tests; **the ten new ones**, each
building a temporary git repository: …". I would change this before landing.

**CHARGE 5: PASS**, with Advisory 4.

---

## CHARGE 6 — "WHAT THIS DOES NOT CHANGE"

> "**WHAT THIS DOES NOT CHANGE.** `.github/workflows/door.yml`; §4.5–§4.7 of
> `exchange/THE_HANDOFF.md`, whose rubric the door reads at run time; the
> ceremony; the flip. A judge without tools judged captures by nothing before this
> landing and judges their names, count and digests after it."

**`.github/workflows/door.yml`** — `git diff --stat` for that path is **empty**,
and the stronger test, sha of the working file against sha of the blob at
`d859d82`:

```
.github/workflows/door.yml  main=0ee7d784…  work=0ee7d784…  SAME
```

✓ Untouched.

**`exchange/THE_HANDOFF.md`** — the banner names §4.5–§4.7; I checked the **whole
file**, which is the stronger claim:

```
exchange/THE_HANDOFF.md     main=58802297…  work=58802297…  SAME
```

✓ Untouched, so §4.5–§4.7 are untouched a fortiori.

**"whose rubric the door reads at run time"** — the user turn is
`f"YOUR MANDATE, read from exchange/THE_HANDOFF.md §4.7 at head:\n\n{rubric(root)}\n\n"`,
and `rubric` is one of the regions I measured **IDENTICAL** between `main` and the
staged file. So the rubric is still read at run time, from the file, by unchanged
code. ✓

**"the ceremony; the flip"** — `git status --porcelain` in my clone shows exactly
the two `M` and the three `??`. No ceremony file, no `RUNBOOK.md`, no protection
script is in the change. ✓

**The before/after sentence.** "A judge without tools judged captures by nothing
before this landing" — on `main`, `build_brief` inlines every changed path with no
manifest, so a capture reached the judge as raw diff bytes with nothing to check
them against; there is no digest, no size, no manifest section anywhere in `main`'s
`door.py` (`grep MANIFEST main-door.py` → no match). "and judges their names,
count and digests after it" — the manifest line carries status, path, size and
sha256, and the section header carries the count. ✓ Both halves true.

**"the campaign's own records doors, which have tools, read them whole"** (¶2) —
drivable, and I drove it: `exchange/THE_HANDOFF.md` §4.7 check 6 is "**The
capture** — one complete run, `RESULT: GREEN`, `BINDING HOLDS` twice, the PR
number, and the capture's index tree equal to `<commit>^{tree}`", which is a local
records door reading a capture whole. The contrast the banner draws is the canon's
own. ✓

**CHARGE 6: PASS.** No refusal.

---

## CHARGE 7 — UNIVERSALS, THE STRIP RULE, THE CARRIED REPORTS, THE RETIRED STRINGS

### Every universal in the banner, counted over its population

| # | the universal | population | count | verdict |
|---|---|---|---|---|
| 1 | "**8 paths in all**" | the paths the landing writes | 2 M + 3 ?? + 3 window paths = 8, **all eight named in the same sentence** | ✓ |
| 2 | "A changed path under a manifested prefix is **never** inlined" | changed paths under the prefix | the `:(exclude)` pathspec matches on the path git *stores*; no path under the prefix can appear | ✓ |
| 3 | "so **no manifested byte** enters the brief" | bytes of manifested blobs | path-scoped: true. content-scoped: **50 counterexamples measured** (rename-in) | **Advisory 3** |
| 4 | "present **only when** N is not zero" | briefs with an empty manifest | `… if manifest else ""`; witnessed green | ✓ |
| 5 | "**Nothing else** in the program moves: the harness call, the verdict grammar, the exit codes" | those three regions | all three byte-**IDENTICAL** to `main`; plus `git`, `rubric`, `commit_exists`, `write` also identical | ✓ |
| 6 | "42 tests, **each** building a temporary git repository" | the 42 tests | 35 of 42 do; **10 of 10 new** do | **Advisory 4** |
| 7 | "a file outside the prefixes is **never** manifested" | non-prefix paths | `if not any(path.startswith(pre) …): continue`; witnessed by a named test | ✓ |
| 8 | "**nothing else** in it differs" (`records-door-143.md`) | the diff against the model copy | proven by reconstruction, below | ✓ |

Six of eight hold as stated. Two are the advisories already raised. **No universal
in the banner is asserted without a population I counted.**

### The carried reports — the WHAT IS CARRIED sentence, driven to the byte

> "The landed copy of `records-door-143.md` differs from the door's original by a
> marked redaction: the two GitHub review ids it quotes are written with a middle
> dot after their fifth digit (seven spans) and a note under its title says so,
> because the tree's fictional-register guard reads a ten-digit run as a telephone
> number; nothing else in it differs."

**The other two, first.** `cmp` against `build/model/doors/`:
`banner-door-model.md` **BYTE-IDENTICAL**, `code-door-harness.md`
**BYTE-IDENTICAL**. ✓ (Digests `621c4b8a…` and `9744f843…` in both places.)

**`records-door-143.md`.** `diff -u` is 54 lines: 6 changed lines and 1 added line.
I did not judge "nothing else differs" by reading the diff — I **reconstructed the
original**: take the landed copy, substitute every `\d{5}·\d{5}` back to
`\d{10}`, delete the one note line, and compare to the model copy.

```
residual differing lines: 1
    '+'          ← the blank line that separates the note from the title
model 58,472 bytes → reconstruction 58,473 bytes
```

**One blank line, which is part of the note's own insertion.** Nothing else in the
file differs. ✓ Byte accounting closes independently:

```
58,862 − 58,472 = 390
       = 376 (the note line + its blank line)  +  7 × 2 (the UTF-8 middle dot)
```

**"two GitHub review ids"** — exactly two distinct ids, measured
(`sorted(set(...))` gives two). ✓
**"a middle dot after their fifth digit"** — every span matches `\d{5}·\d{5}`. ✓
**"a note under its title"** — line 1 is the title, line 3 is the note. ✓ And the
note does say so. ✓
**"because the tree's fictional-register guard reads a ten-digit run as a telephone
number"** — driven under the guard itself, below. ✓

### ADVISORY 5 — "(seven spans)" is seven in the body and nine in the file

Counted mechanically over the landed copy:

```
total \d{5}·\d{5} spans in records-door-143.md : 9
   inside the note                             : 2
   in the body (the report's own quotations)   : 7
```

The banner's "seven" is the **body** count, and its sentence structure separates
the two ("(seven spans) **and** a note under its title says so"), so the reading is
available and correct. But a records door at merge time counting middle-dot spans
in that file finds **nine**, and the note's own parenthesis says "7 spans in all",
which under a whole-file count is also short by its own two. **Not a refusal** —
the banner's count is right for the population its sentence names. *Cure, two
words:* "(seven spans in the body)". This is the second-most likely sentence in the
banner to draw a records-door question at merge, after Advisory 4.

### The strip rule

Scanned mechanically for the three forbidden classes — sentences about drafts,
about doors' refusals as process, and about the coordinator's conduct — over both
artefacts. Hits for `draft`, `coordinator`, `maker`, `advisory`/`advisories`,
`cure`/`cured`, `round 1`/`round 2`, `re-doored`, `iteration`, `revision`,
`rework`, and first-person `I `/`we `: **zero in both files.**

The only hits for `refus` are two, and both are the **program's** behaviour, not a
door's: "`tools/door.py` **refuses** a diff over 800,000 bytes" (¶2) and "a change
larger than the cap outside the prefixes still **refuses** with the cap's reason"
(¶4, a test property). Neither narrates a door's refusal of this landing as
process. ✓

Nothing in the banner mentions that this package was doored twice, that advisories
were raised, or that anything was cured — which is exactly what the strip rule
requires, and it is the harder discipline given how much of that history exists.
**The banner is clean.** ✓

### The two retired claim strings

I did not write either of them, and I did not verify by eye. I read the `stale`
tuple out of `packages/spine/tests/test_corpus.py` with `ast` — **without printing
it** — and counted occurrences of each of its two members in six artefacts:

| artefact | count of retired strings |
|---|---|
| `build/banner-manifest.txt` | **0** |
| `build/land-msg-manifest.txt` | **0** |
| carried `banner-door-model.md` | **0** |
| carried `code-door-harness.md` | **0** |
| carried `records-door-143.md` | **0** |
| **this report** | **0** |

**Zero in all six.** ✓ The banner, the message, the three carried reports and my
own report are clean of both.

### The repo's own guards, on the landed tree

Not a regex of mine — the tree's own tests, in my clone, with the package applied
**and my own report staged at `evidence/doors/banner-door-manifest.md`**,
`SPINE_TEST_WORKER=733`:

```
packages.spine.tests.test_fictional_register   Ran 12 tests in 4.565s   OK
packages.spine.tests.test_corpus               Ran 53 tests in 26.014s  OK
packages.spine.tests.test_door_verdict         Ran 42 tests in 15.277s  OK
```

`test_fictional_register` is the guard whose telephone pattern forced
`records-door-143.md`'s redaction in the first place — so the banner's *reason*
for the redaction is confirmed by the same oracle that caused it, and the landed
tree, including this report, passes it. ✓

**CHARGE 7: PASS**, with Advisory 5.

---

## THE CLAIM LEDGER

Every claim I drove, by charge. **70 claims**, enumerated, none sampled.

| charge | claims driven | refusals | advisories |
|---|---|---|---|
| 1 — every number | 18 | 0 | 0 |
| 2 — the §4.6 sentence, both states | 5 | 0 | 0 |
| 3 — every mechanism sentence | 9 | 0 | 3 (1, 2, 3) |
| 4 — "nothing else moves" | 4 | 0 | 0 |
| 5 — the witnesses | 9 | 0 | 1 (4) |
| 6 — "what this does not change" | 5 | 0 | 0 |
| 7 — universals, strip, carried, strings | 20 | 0 | 1 (5) |
| **total** | **70** | **0** | **5** |

---

## FINDINGS

**REFUSALS (blocking): none.**

**ADVISORIES (true but improvable), five:**

1. **The banner mis-renders the constant it quotes.** ``MANIFEST_PREFIXES =
   `("evidence/captures/",)` `` nests two backtick pairs, so the tuple renders as
   plain prose followed by two stray backticks. Measured: 42 backtick runs of
   length 1 and one orphaned run of length 2. The message renders it correctly.
   *Cure in `banner-manifest-draft.md:19`:* drop the backticks around
   `__PREFIXES__`, which supplies its own.
2. **The quoted section header differs from the code's literal in one token.**
   The banner quotes "N paths"; `door.py:280` emits "`{N} path(s)`", and the
   banner drops the trailing colon. Every other character of the quoted string is
   byte-exact.
3. **"no manifested byte enters the brief" has a measured exception.** A rename
   *into* the prefix makes the excluded diff larger than the full one (measured
   1,267 vs 261 bytes; the manifested blob's body appears 50 times). True under
   the path-scoped reading, false under the content-scoped one. Reach in this
   landing re-derived as **zero** (all 35 captures are adds; `comm -12` overlap
   with `main`'s 54 = 0). Fails toward the cap and exit 2, never a false approve.
   This is the code door's open Advisory 3, reproduced independently.
4. **"42 tests, each building a temporary git repository" is a loose universal.**
   35 of 42 do; 10 of 10 new ones do. *Cure, three words:* "the ten new ones,
   each…". The sentence most likely to draw a records-door refusal at merge.
5. **"(seven spans)" is seven in the body, nine in the file.** The note under the
   title carries the two ids a second time. The banner's count is right for the
   population its sentence names. *Cure:* "(seven spans in the body)".

None is blocking. Advisories 1, 2, 4 and 5 are wording or rendering in artefacts
the campaign controls and can be cured in the draft without re-dooring the code.
Advisory 3 is a property of git's pathspec-versus-rename-detection that the code
door already ruled non-blocking and left open.

**The four open code-door advisories are not falsified by anything the banner
claims.** I checked each against the banner's text: advisory 3 (rename-in) is
Advisory 3 above and I have recorded the competing readings rather than resolve it
silently; advisory 5 (the pre-existing `ResourceWarning` at `door.py:192`) — the
banner says nothing about warnings or about the suite's output, and I observed the
warnings in my own run without any banner sentence contradicted; advisory 8 (the
`git()` failure string no longer naming the subcommand) — the banner says nothing
about error text; advisory 9 (a name containing `\`, `"` or a control character is
neither manifested nor inlined) — the banner's ¶3 claims a path under a prefix is
"never inlined", which advisory 9 **confirms** rather than falsifies (the
inlining half never misses; only the manifest half can), and the banner makes no
claim that every such path is manifested. Reach for advisory 9 is measured zero.

## WHAT I VERIFIED, IN ONE PARAGRAPH

The banner is six paragraphs and 3,786 bytes, and every number in it is a number I
measured myself: 2 files, 3 carried reports, 8 paths with all eight named, 12 hunks
at default context, +299/−9, 32 → 42 tests, the 800,000-byte cap as the literal on
`main`, and the measured need at **2,348,777 bytes — which is exactly the sum I
re-derived from the five groups**, carrying the reports at their landed 259,251
rather than the model's 258,861. The §4.6 sentence is true in both states of the
protection, and true for the right reason: the door's job is named in §4.5's ten
by the same string `door.yml` gives it, and condition 2 is the one condition that
never depended on the reviews rule. Every mechanism sentence is the code, quotation
for quotation — the four manifest fields, `deleted` with no size or digest, the
rename at its new path, one `:(exclude)` per prefix through argv, the cap on the
inlined diff alone, the section only when N > 0, the "in full" sentence byte-exact
and rendered from the constant, the header counting by reading its own brief back.
"Nothing else in the program moves" is true byte-exactly: `call_harness`,
`parse_verdict`, `exit_code`, `EXIT`, the verdict strings, and four more regions
besides are IDENTICAL to `main`, and all fourteen hunks are claimed by the banner's
own ¶3. All seven witness properties are named tests, both compound ones have an
assertion per half, 42 green under worker 733, and removing the exclude pathspec
turns four of them red — restored `cmp`-identical to `80fb1cf6…`. `door.yml` and
`THE_HANDOFF.md` are sha-identical to `d859d82` in whole, not merely in the named
sections. The carried redaction is exactly what the banner says: the other two
reports byte-identical, and `records-door-143.md` reconstructed back to its model
by un-redacting seven spans and deleting one note — residual, one blank line.
Neither retired string appears in any of the six artefacts, counted with `ast`
without printing them, and the tree's own guards — not a regex of mine — pass on
the landed tree with this report in it: `test_fictional_register` 12 OK,
`test_corpus` 53 OK.

## HYGIENE

- No token, key, secret or person's data appears anywhere in this report. The
  never-open set was not opened.
- Every ten-digit id in this report is written with a middle dot after its fifth
  digit; the `records-door-143.md` ids appear only in that redacted form, and the
  repo's own `test_fictional_register` passes with this report staged.
- `/Users/deepankerseth/Work/Libration AI Platform` was read once, by `git clone`,
  and never written. No `git stash`, no `pkill`, no branch touched.
- `SPINE_TEST_WORKER=733` throughout — mine, distinct from the maker's 738 and the
  code door's 734. No DB suites run.
- I edited exactly one file: this report. No `__pycache__` and no `.pyc` under
  `build/`.
- Scratch, all outside the campaign tree:
  `…/tmp/banner-door-manifest-clone`, `…/tmp/bd-rename`, `/tmp/bd-pristine-733.py`,
  `/tmp/bd-main-door.py`, `/tmp/bd-rd143.diff`, `/tmp/bd-main-caps.txt`,
  `/tmp/bd-new-caps.txt`.

---

**The banner states 70 claims. I drove all 70. None is false. Five are true and
improvable, and the two I would cure before the window opens are Advisory 4 (the
loose "each") and Advisory 1 (the backticks), because the first is the kind of
universal a records door counts and the second lands mis-rendered in `fix_plan.md`
where it stays.**

BANNER SAFE

---

# ROUND 2 — the delta (2026-09-10)

Same door, same model (`claude-opus-5[1m]`), same effort, same clone, same worker
id `733`. Resumed by the coordinator to judge the cure of my round-1 advisories
**1**, **2**, **4** and **5**. Delta-only; round 1's findings stand except where
this section says otherwise.

**The regenerated objects, measured by me:**

```
cd5b6f88a3106417263ba620654cfa887e5ee550655d8374b23d55437ea1d856  build/banner-manifest.txt      3,821 bytes
f8496c0204bf357c41c4d7504710844031db58ed9a9af3e629c3c10f4104f06f  build/land-msg-manifest.txt    2,767 bytes
```

Both match the shas the resume states. Round 1's were `58e39858…` / 3,786 and
`0f6453fa…` / 2,738.

**Unchanged, re-measured:** `pkg/tools/door.py` `80fb1cf6…`,
`pkg/packages/spine/tests/test_door_verdict.py` `a8bc3c0b…`, the three carried
reports `621c4b8a…` / `9744f843…` / `4d6177ed…`, `build/manifest/DESIGN.md`
`fd41b9cd…`. `git status --porcelain` in my clone is still exactly two `M` and
three `??`. The package is the one I judged. ✓

## (a) PROOF BY REVERSAL — nothing else moved

I kept no copy of round 1's bytes, so I did not diff; I did the stronger thing.
I took the round-2 file, **undid exactly the four declared cures and nothing
else**, and hashed the result. Each cured string was asserted unique before
substitution.

**The banner:**

| cure reversed | delta |
|---|---|
| "42 tests; the 10 new ones each build a temporary git repository:" → "42 tests, each building a temporary git repository:" | +13 |
| ``carries `MANIFEST_PREFIXES = ("evidence/captures/",)`.`` → ``carries `MANIFEST_PREFIXES = `("evidence/captures/",)``.`` | −2 |
| "MANIFESTED EVIDENCE (N path(s);" → "(N paths;" | +2 |
| "(seven spans in its body, and the note under its title names both ids)," → "(seven spans) and a note under its title says so," | +22 |

```
reversed bytes : 3786          round-1 bytes : 3786
reversed sha256: 58e39858059df617446b615ff0284f25121c70b8d430930558e5a4bb9a8540c2
round-1 sha256 : 58e39858059df617446b615ff0284f25121c70b8d430930558e5a4bb9a8540c2
REVERSAL EXACT : True
```

**Undoing those four cures reproduces round 1 byte for byte.** Therefore the four
cures are the *only* changes in the banner — not "the only ones I found", the only
ones there are. +13 − 2 + 2 + 22 = +35, and 3,786 + 35 = 3,821. ✓

**The land message** — same method, and it does **not** carry four cures:

| change reversed | delta |
|---|---|
| ``MANIFEST_PREFIXES = ("evidence/captures/",).`` → ``MANIFEST_PREFIXES = `("evidence/captures/",)`.`` | **−2** |
| "MANIFESTED EVIDENCE (N path(s); their" → "(N paths; their" | +2 |
| "(seven spans in its body, and\nthe note under its title names both ids), because" → "(seven spans) plus a note under\nits title, because" | +29 |

```
reversed bytes : 2738          round-1 bytes : 2738
reversed sha256: 0f6453fa946b969b5638469e4af6b285338c3bbf86288a3336b26eb4fa78a4b0
REVERSAL EXACT : True
```

**Three changes, not four**, and the first is in the wrong direction. See
Advisories 6 and 7.

## (b) THE FOUR CURED SENTENCES, EACH AGAINST ITS SOURCE

**Cure 1 — the loose universal.** The banner now reads:

> "`test_door_verdict.py` goes from 32 to 42 tests; **the 10 new ones each build a
> temporary git repository**: …"

Driven three ways, not one. The marker `NEWTESTS = DOORTESTS − DOORTESTSOLD` is
arithmetic (42 − 32 = 10); arithmetic alone would not establish that the ten *new*
tests are the ten that build repos, so I compared the **name sets**:

```
main: 32 tests   staged: 42 tests   NEWTESTS = 10
added: 10        removed: 0
classes of the added: ['ManifestedEvidenceIsListedNeverInlined']
all 10 added build a temp repo: True
```

Nothing was removed, so the count-delta and the name-delta agree; all ten added
names live in the one new class; and all ten call `_manifest_repo` + `tempfile`.
**The universal is now true over its own population, 10 of 10.** ✓ Round-1
**Advisory 4 CURED**, and cured on the right axis — the derived marker cannot drift
if a future test is added, because it is a difference of two measured counts.

**Cure 2 — the backtick run.** The banner now reads
``carries `MANIFEST_PREFIXES = ("evidence/captures/",)`.`` Measured over the whole
banner:

```
backtick runs: 42 of length 1, 0 of length 2   (round 1: 42 of length 1 + 1 of length 2)
code spans parsed: 21        stray backticks after pairing: 0
the tuple is ONE code span: True   → 'MANIFEST_PREFIXES = ("evidence/captures/",)'
```

**Answering the question directly: yes — `fix_plan.md` would now render the tuple
as one code span.** Every backtick in the banner pairs; nothing is left over to
open an unterminated span or to print as a literal. Round-1 **Advisory 1 CURED.** ✓

**Cure 3 — the quoted section header.** The banner now quotes
"MANIFESTED EVIDENCE (N path(s); …". Tested against the source, not by eye: the
banner's quoted string equals `door.py`'s rendered header with `N` put back for the
count and the trailing colon removed — `True` — and all three literal fragments of
`door.py:280–282` are present in the file. Round-1 **Advisory 2 CURED** on the
token that mattered (`paths` → `path(s)`). *Residue, trivial:* the quotation still
omits the header's trailing colon. I do not raise it again as a numbered advisory;
it is one character and the substance is now exact.

**Cure 4 — the span count.** The banner now reads "(seven spans in its body, and
the note under its title names both ids)". Measured on the landed
`records-door-143.md`:

```
spans in the body                  : 7
distinct ids in the file           : 2
ids named in the note              : 2      note names BOTH ids: True
```

Both halves are now stated and both are true, and a records door counting spans
whole-file finds 7 + 2 and reads a sentence that accounts for both. Round-1
**Advisory 5 CURED.** ✓

## (c) THE CROSS-SWEEP, RE-RUN

| artefact | retired strings | bare ten-digit runs |
|---|---|---|
| `build/banner-manifest.txt` | **0** | 0 |
| `build/land-msg-manifest.txt` | **0** | 0 |
| carried `banner-door-model.md` | **0** | 2 |
| carried `code-door-harness.md` | **0** | 0 |
| carried `records-door-143.md` | **0** | 0 |
| this report | **0** | 0 |

**Zero retired strings in all six**, read out of `test_corpus.py`'s `stale` tuple
with `ast` and never printed. The two bare ten-digit runs in `banner-door-model.md`
are pre-existing in a carried report I do not edit, and they are **not** telephone
matches — the tree's own guard passes on them, which is the oracle that governs, not
my regex.

Strip rule, re-scanned on both round-2 artefacts for `draft`, `coordinator`,
`maker`, `advisor*`, `cured`, `round 1`, `round 2`, `re-doored`: **no hits in
either.** ✓ The cures added no process narration.

The tree's own guards, with the package applied, the three carried reports staged,
and this report staged at `evidence/doors/banner-door-manifest.md`,
`SPINE_TEST_WORKER=733`:

```
packages.spine.tests.test_fictional_register   Ran 12   OK
packages.spine.tests.test_corpus               Ran 53   OK
packages.spine.tests.test_door_verdict         Ran 42   OK
```

## (d) TWO NEW FINDINGS, BOTH IN THE LAND MESSAGE

The resume states: "The land message took the same four cures in its own wording."
**Measured, it took two.** The reversal in (a) is the proof — three changes, and
one is a regression.

### ADVISORY 6 (new, non-blocking) — the message LOST a code span it already had

Round 1's message line 16 read ``MANIFEST_PREFIXES = `("evidence/captures/",)`.``
— **already correct, one code span.** Round 2's reads
`MANIFEST_PREFIXES = ("evidence/captures/",).` — no backticks at all. Measured:
the message's backtick runs go **18 → 16**, all length 1 in both, so exactly one
pair was lost, and my reversal restoring that pair reproduces round 1's sha exactly.

The cause is structural and worth naming so it does not recur: the fix removed the
backticks from the fill's `PREFIXES` **value**, which was right for the banner
draft (which supplies its own) and wrong for the message draft (which relied on the
value's). One token feeds two drafts with opposite conventions; changing the token
cured one and broke the other.

**Not a refusal:** nothing is false, and the tuple still reads correctly as plain
text. It is a cosmetic loss in a body GitHub renders as markdown. *Cure:* put the
backticks back in the message draft, around `__PREFIXES__`, as the banner draft
now does.

### ADVISORY 7 (new, non-blocking) — cure 1 was not applied to the message

The message's witnesses paragraph is **byte-identical to round 1**:

> "WITNESSES. test_door_verdict.py 32 → 42 tests on temporary git repositories: …"

This carries the same loose universal the banner just cured — read strictly, "42
tests on temporary git repositories" claims all 42, and 35 of 42 build one. The
banner and the message now **diverge in precision** on the same fact: the banner
says "the 10 new ones", the message still says "42 tests on".

**Not a refusal, and not a contradiction** — the two do not assert incompatible
facts, and I ruled this same sentence class an advisory in round 1 rather than a
refusal; consistency requires the same ruling here. But the brief's standard is
that banner, message and log entry "may not contradict another", and a records door
reading both will see the precise form beside the loose one. *Cure, in the message
draft:* "32 → 42 tests; the 10 new ones on temporary git repositories:".

## (e) WHAT ROUND 2 DID NOT TOUCH

Round-1 **Advisory 3** (a rename *into* the prefix inlines the old body, so "no
manifested byte enters the brief" is false under the content-scoped reading) is
**open and untouched** — the sentence is byte-identical in both rounds, which the
reversal proves. That is as expected: it is the code door's open advisory 3, ruled
non-blocking there, reach re-derived by me as zero, and failing toward exit 2.
Nothing in the round-2 cures bears on it.

The code door's other open advisories (5, 8, 9) are likewise untouched and,
re-checked against the round-2 text, still falsify nothing the banner claims — the
four cures changed no sentence they bear on.

## ROUND-2 LEDGER

**Round-2 refusals: none.** 26 claims driven in this round.

| round-1 advisory | state after the delta |
|---|---|
| **1** — orphaned backtick run in the banner | **CURED**; 0 stray backticks, the tuple is one code span, `fix_plan.md` renders it correctly |
| **2** — quoted header said "N paths" | **CURED**; now "(N path(s);", equal to the code's rendered header modulo N and the colon |
| **4** — "each building a temporary git repository" over 42 | **CURED**; "the 10 new ones", and 10/10 verified by name-set delta, not by arithmetic alone |
| **5** — "(seven spans)" was 7 in the body, 9 in the file | **CURED**; both populations now stated, both measured true |
| **3** — rename-into-the-prefix | **open, untouched**, as expected; reach zero, fails toward refusal |

**New round-2 advisories: 6** (the message lost the tuple's code span — a
regression from round 1, caused by one fill token serving two drafts with opposite
backtick conventions) and **7** (cure 1 was not applied to the message, which still
carries the loose universal).

Both are in the land message, both are cosmetic or wording, neither makes any
statement false, and neither touches the banner — which is the object of this door
and which is now clean of all four findings I raised against it.

**Hygiene, re-affirmed:** the founder's checkout is clean and on `main` at
`d859d82`; no `git stash`, no `pkill`, no sealed path opened; no `__pycache__` or
`.pyc` under `build/manifest/`; I edited exactly one file, this report; every
ten-digit id here carries a middle dot after its fifth digit.

*One thing recorded for a later reader, because a naive scan will find it.* A
`\d{10}` scan of this report returns exactly **one** hit, at the round-2 identity
block, and it is a ten-digit substring **inside the 64-character sha256
`cd5b6f88…` of the regenerated banner** — a measured digest, not an id. I checked
its surrounding hex run: 64 characters. I have **not** inserted a middle dot into
it; altering a measured digest to satisfy a regex of my own would corrupt the one
thing in this report that must be reproducible byte for byte. The tree's own
guard is the oracle that governs, and `test_fictional_register` passes with this
report staged (**Ran 12 … OK**), so the repo does not read it as a telephone
number either.

BANNER SAFE
