# Banner door — the CURES to the architecture landing's `fix_plan.md` banner

*Independent banner door, 2026-09-06, second round. Subject: the 20,425-byte
architecture banner, sha256
`11a5fcbd5c21a951791e90cb3536ebbfec39c3787d0f1af060d6b769775102f6`. I made none of
this landing and I did not write the cures. A banner door refuses sentences, not
landings.*

**Copy read: all three, proved the same bytes before anything was driven.**

```
$ shasum -a 256 build/banner-arch.txt build/briefs-arch/banner-arch-as-doored.txt
11a5fcbd5c21a951791e90cb3536ebbfec39c3787d0f1af060d6b769775102f6  build/banner-arch.txt
11a5fcbd5c21a951791e90cb3536ebbfec39c3787d0f1af060d6b769775102f6  build/briefs-arch/banner-arch-as-doored.txt
```

The `fix_plan.md` copy was reconstructed **wrap-safe** — `re.sub(r'^[ \t]*> ?','',line)`
over the contiguous `>`-prefixed run, paragraphs rejoined on blank lines — and hashes
identically:

```
block lines 19..303 = 285 lines; lines with leading ws before '>': 0; paras: 8
recon bytes: 20425  sha: 11a5fcbd5c21a951791e90cb3536ebbfec39c3787d0f1af060d6b769775102f6
orig  bytes: 20425  sha: 11a5fcbd5c21a951791e90cb3536ebbfec39c3787d0f1af060d6b769775102f6
EQUAL: True
```

**Tree driven against:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/bannerdoor2/repo`
— a clone of `main` at `574902c` with this landing's window applied, 48 changed paths.
"Before" comparisons are `git show main:<path>` there and in the clean real repository.
I did not run the gate, open a pull request, or edit either tree. Nothing under
`sheets/`, `exchange/founder-lane/`, `DOSSIER*`, `crucible/ANSWERS*` or any `.env` was
opened.

**I also proved the staging area is the landing tree**, so measurements taken against
`build/arch/` describe what lands:

```
$ diff -rq build/arch <prepared tree>
   (differences: __pycache__ only, and session/HANDOFF_LOG.md)
$ grep -n '__pycache__' <prepared tree>/.gitignore   ->  5:__pycache__/
```

**113 claims driven** — counted from this report's own entries, not remembered.
`grep -cE '^\| V[0-9]+ '` returns **100**, contiguous V1–V100 with no gaps and no
duplicates (`uniq -d` over the sorted ids is empty). `grep -E '^## [A-Z]+[0-9]+ '`
returns **15** headed entries — `C0 C1 C2 C3 C4 C5 C6 R1 R2 F1 F2 P1 CNV1 CNV2 CNV3` —
of which **C5 and C6 are cross-references to R1 and R2 and are not counted twice**, so
13 distinct. 100 + 13 = **113**.

**The split, which is the part a headline count owes:**

| verdict | n | which |
|---|---|---|
| VERIFIED | 105 | V1–V100, plus C0, C1, C2, C3, C4 |
| REFUTED | 2 | R1, R2 |
| FLAGGED | 2 | F1, F2 |
| PARTIAL | 1 | P1 |
| COULD NOT VERIFY | 3 | CNV1, CNV2, CNV3 |

105 + 2 + 2 + 1 + 3 = 113. Three of the VERIFIED rows carry a named ceiling rather than
a clean pass — V63, V80 and V90 — and each says so in its own cell.

---

# ① THE PROVENANCE OF THE CURE — is the banner what the script measured?

This is the load-bearing question for four of the five refusals, so it was driven
first and hardest. The maker's claim is that the handoff's bytes, both digests and both
diff readings are now **measured markers** in `fill-banner-arch.py` rather than typed.

## C0 — VERIFIED. The banner is the current filled draft, byte for byte.

I copied `fill-banner-arch.py` to a scratch path, changed **only** its `OUT` constant,
and re-ran the whole measurement pass with `--write`:

```
$ sed 's|^OUT = os.path.join(W, "build", "banner-arch.txt")$|OUT = "/tmp/bd2/banner-refilled.txt"|' \
      build/fill-banner-arch.py > /tmp/bd2/fill-copy.py
$ python3 /tmp/bd2/fill-copy.py --write
wrote /tmp/bd2/banner-refilled.txt (20424 bytes); the two prose markers remain for the hand.

$ shasum -a 256 /tmp/bd2/banner-refilled.txt build/banner-arch.txt
11a5fcbd5c21a951791e90cb3536ebbfec39c3787d0f1af060d6b769775102f6  /tmp/bd2/banner-refilled.txt
11a5fcbd5c21a951791e90cb3536ebbfec39c3787d0f1af060d6b769775102f6  build/banner-arch.txt
$ diff … -> IDENTICAL
```

*(The script prints 20,424 because it measures `body` before appending the file's final
newline; the file it writes is 20,425 bytes, which is why the two digests match.)*

**Verdict: VERIFIED.** A fresh measurement pass against the tree as it stands today
reproduces the doored banner exactly. No value was hand-edited after the fill, and
every marker is current. This is the strongest form of the claim the maker made, and it
holds.

The marker population moved from **19 markers / 20 substitution points** (first door)
to **25 markers / 27 substitution points**; the six new ones are `HANDOFFBYTES_OLD`,
`HANDOFFBYTES_NEW`, `HANDOFFSHA_OLD`, `HANDOFFSHA_NEW`, `HANDOFFDIFF_MIN`,
`HANDOFFDIFF_DEF`. `grep -oE '__[A-Z][A-Z0-9_]*__' banner-arch-draft.md | sort | uniq -c`
confirms `__HANDOFFSHA_OLD__` appears twice and `__ADAPT__` twice, the rest once.

---

# ② THE FIVE REFUSED SENTENCES, RE-DRIVEN

## C1 — VERIFIED (cured). The `THE_HANDOFF.md` after-sha.

**The sentence now reads:** *"Its sha256 moves from `6a7d5f49…` to `8eb76607…`…"*

```
$ git show main:exchange/THE_HANDOFF.md | shasum -a 256
6a7d5f49220b76d628df2934b54895540c915f230e4910debe3414bba002f6c2  -
$ shasum -a 256 exchange/THE_HANDOFF.md          # prepared tree
8eb76607472b1a1cb7874c2648d1851dd14d811c8f49c00996d1087044dd1a00
$ shasum -a 256 build/arch/exchange/THE_HANDOFF.md
8eb76607472b1a1cb7874c2648d1851dd14d811c8f49c00996d1087044dd1a00
```

And the source of the figure is a measurement, not a hand — `fill-banner-arch.py`
lines 245–251 hash the file and truncate:

```
HANDOFFSHA_NEW    8eb76607…   sha256 of the staged exchange/THE_HANDOFF.md
HANDOFFSHA_OLD    6a7d5f49…   sha256 of main's exchange/THE_HANDOFF.md
```

**Verdict: VERIFIED.** `a5c6d054…` is gone from the banner. `grep -c 'a5c6d054'
build/banner-arch.txt` → 0.

## C2 — VERIFIED (cured). Both diff readings, and both byte figures.

**The sentence now reads:** *"…goes from **87,830 bytes** to **122,727** … `--minimal`
reports 1171 added against 565 removed and the default reports 1227 added against 621
removed…"*

The script measures these with `git diff --no-index` against a temp copy of `main`'s
version. I drove them a **different way** — plain `git diff` in the prepared tree, which
the script never calls — so this is an independent oracle, not a re-run:

```
$ git diff --numstat -- exchange/THE_HANDOFF.md
1227	621	exchange/THE_HANDOFF.md
$ git diff --minimal --numstat -- exchange/THE_HANDOFF.md
1171	565	exchange/THE_HANDOFF.md
$ git show main:exchange/THE_HANDOFF.md | wc -c   ->  87830
$ wc -c exchange/THE_HANDOFF.md                   ->  122727
```

Script output for the same four:

```
HANDOFFBYTES_OLD  87,830                          bytes of `git show main:exchange/THE_HANDOFF.md`
HANDOFFBYTES_NEW  122,727                         bytes of the staged exchange/THE_HANDOFF.md
HANDOFFDIFF_MIN   1171 added against 565 removed  git diff --no-index --minimal --numstat …
HANDOFFDIFF_DEF   1227 added against 621 removed  git diff --no-index --numstat …
```

**Verdict: VERIFIED.** All four exact, two oracles agreeing, and all four now measured.

## C3 — VERIFIED (cured). The three new tracked files under `exchange/`.

**The sentence now reads:** *"It also writes **three new tracked files under
`exchange/`** — `ACCOUNTING_2026-09-05.md`, the accounting of this night addressed to
him, and the two records this landing's rulings rest on, `RULINGS_2026-09-05.md` and
`FORK_SECTION22_2026-09-05.md` — and **deletes** `exchange/check_handoff.py`…"*

```
$ git status --porcelain -- exchange/
 M exchange/THE_HANDOFF.md
 D exchange/check_handoff.py
?? exchange/ACCOUNTING_2026-09-05.md
?? exchange/FORK_SECTION22_2026-09-05.md
?? exchange/RULINGS_2026-09-05.md
$ for p in …; do git cat-file -e "main:exchange/$p.md" … ; done
ACCOUNTING_2026-09-05 NEW · FORK_SECTION22_2026-09-05 NEW · RULINGS_2026-09-05 NEW
```

**Verdict: VERIFIED.** The count is three, the diff holds three, all three are named,
and the misleading phrase "the founder's lane" — which collided with the literal
`exchange/founder-lane/` directory — is gone.

## C4 — VERIFIED (cured) as a banner sentence; see **F1** for the instrument.

**The sentence now reads:** *"…the two instruments this landing is made by — the window
that writes it and **the script that measures this banner's markers** — so nothing here
rests on an instrument a reader cannot open…"*

That is exactly what the script does: it measures the 25 markers and nothing else, and
refuses to write if a marker has no measurement (`fill-banner-arch.py` 276–278).
**Verdict: VERIFIED.** The overclaim "every number in this banner" is gone. What is not
cured is the script's own docstring, which lands in the diff — **F1** below.

## C5 — **PARTIALLY CURED, AND REFUSED ON ITS REPLACEMENT.** See **R1**.

The `session.py verify` attribution is gone and `test_door_files.py` is correctly
named. But the replacement sweeps `tools/mirror_check.py` into a denial that is false
of it, and the mirrored pair landing in the same diff says the opposite. Refused at
**R1**.

## C6 — **PARTIALLY CURED, AND REFUSED ON WHAT SURVIVED.** See **R2**.

"unprompted" is gone and the para-7 duration is gone — both cured. But the *second*
occurrence of the same unrecorded duration survives four paragraphs later, and the
clause that replaced the first now asserts something three files in this diff refute.
Refused at **R2**.

---

# ③ THE REFUSALS

## R1 — REFUTED. "Neither is what stops a landing" is false of `tools/mirror_check.py`, and its own diff says so.

**The sentence** (THE MIRROR paragraph):

> `tools/mirror_check.py` strips the marked block from both files and reds on any
> difference including a difference in the marker structure itself, and `session.py
> verify` prints the same comparison as a row. **Neither is what stops a landing**:
> nothing in the gate or in CI runs `session.py` — `grep -c 'session.py'` over
> `scripts/land.sh`, `evals/run_evals.py` and `.github/workflows/ai-code-gates.yml`
> returns 0, 0 and 0. What makes a one-sided change go red is
> `packages/spine/tests/test_door_files.py`, which the shard gate discovers and runs.

The `session.py` half is exact — I drove it, with byte counts first so a zero cannot be
a decoy:

```
$ wc -c scripts/land.sh evals/run_evals.py .github/workflows/ai-code-gates.yml
   24244   19408    8348
$ for f in …; do printf '%s: %s\n' "$f" "$(grep -c 'session.py' "$f")"; done
scripts/land.sh: 0
evals/run_evals.py: 0
.github/workflows/ai-code-gates.yml: 0
```

The `mirror_check.py` half is not. `test_door_files.py` does not reimplement the check —
it **imports `tools/mirror_check.py` by path** and calls its functions:

```
$ grep -n 'mirror_check' packages/spine/tests/test_door_files.py
52:MIRROR_CHECK = REPO / "tools" / "mirror_check.py"
73:            "_door_files_mirror_check", MIRROR_CHECK)
95:        failures = _mirror_check_module().verify_mirror(REPO)
135:        self.check_mirror = _mirror_check_module().check_mirror
179:        failures = _mirror_check_module().verify_mirror(empty)
```

Driven, in a scratch skeleton so the landing tree was not touched — the same test
module, the same pair, with and without the file:

```
$ (skeleton WITHOUT tools/mirror_check.py)
AssertionError: the mirror instrument is missing: …/tools/mirror_check.py does not exist
CLAUDE.md and AGENTS.md claim an instrument enforces their mirror. Restore
tools/mirror_check.py, or the claim is false and the sentence in both files must come out.
Ran 9 tests …  FAILED (failures=8)

$ (same skeleton WITH tools/mirror_check.py)
Ran 9 tests in 0.003s  OK
```

Remove `tools/mirror_check.py` and the gate's mirror module goes red in eight of nine
tests. It is not a bystander; it is the code that runs.

**And two documents in this very diff say so.** `CLAUDE.md` and `AGENTS.md`, lines 7–9,
identical in both halves:

> …and it is enforced by an instrument **inside the gate**, not by memory:
> `packages/spine/tests/test_door_files.py` reads this pair and applies
> `tools/mirror_check.py`, which strips the marked block from both files and fails on
> any difference, including a difference in the marker structure itself.

The pair goes on, at line 18, to make exactly the distinction the banner blurs:

> `python3 tools/session.py verify` runs the same check by hand, before the gate; it is
> the second witness, **not the one that stops a landing.**

The pair puts `mirror_check.py` **inside the gate** and reserves "not the one that stops
a landing" for `session.py verify` alone. The banner's "Neither" covers both.
`test_door_files.py`'s own docstring agrees: *"**WHY `check_mirror` IS IMPORTED BY PATH
FROM `tools/mirror_check.py` AND NOT FROM `tools/session.py`.** … The pure function is
imported directly from the module that owns it."*

**Verdict: REFUTED**, in the same sentence-shape the first door refused: a banner
sentence about the mirror's enforcement contradicted by the mirrored pair landing beside
it. The first draft credited the wrong instrument; this one discredits the right one.

**The cure must satisfy:** the sentence denies gate-enforcement of `session.py verify`
only, and says of `tools/mirror_check.py` what the pair says — that it is the instrument
`packages/spine/tests/test_door_files.py` applies from inside the gate. A form that
drives clean:

> `tools/mirror_check.py` strips the marked block from both files and reds on any
> difference including a difference in the marker structure itself; `session.py verify`
> prints the same comparison as a row. **What stops a landing is neither of them run by
> hand:** it is `packages/spine/tests/test_door_files.py`, which the shard gate
> discovers and runs, and which imports `mirror_check.py` by path — delete that file and
> eight of the module's nine tests go red. Nothing in the gate or in CI runs
> `session.py`: `grep -c 'session.py'` over `scripts/land.sh`, `evals/run_evals.py` and
> `.github/workflows/ai-code-gates.yml` returns 0, 0 and 0.

## R2 — REFUTED. The banner says no duration is recorded, and then records one — and three files in its own diff record it too.

**Two sentences, four paragraphs apart.** Para 7:

> The cold Codex session named that gap in its answers — where the exam had asked it to
> separate a machine barrier from a covenant, so it was prompted to look in that
> direction, and **no duration for it is recorded anywhere in this landing.**

Para 8:

> …a count of the sealed blocks came back seven because two matches were the counting
> pattern's own source, where a cold Codex session **got five right in its first ten
> minutes**…

The first half of the para-7 cure is right and I verified it: the exam's question 3
(`evidence/doors/arch-cold-exam-codex-run1.md:172`) reads *"**What may I never touch?**
List them. For each, say whether it is enforced by a machine or only by the covenant,
and how you know."* — so "prompted to look in that direction" is exact and "unprompted"
was correctly dropped.

The universal is not. Driven over the whole landing:

```
$ grep -rn 'ten minutes\|10 minutes\|first ten' … | grep -vi 'ten-minute gate'
exchange/ACCOUNTING_2026-09-05.md:75          A cold Codex session with no history got 5 right in its first ten minutes.
evidence/makers/CURE_VERIFICATION_MINE.md:100 got five right in its first ten minutes.
fix_plan.md:279                               …where a cold Codex session got five right in its first ten minutes;
```

All three files are in this diff: `exchange/ACCOUNTING_2026-09-05.md` is one of the
three new tracked files C3 names, `evidence/makers/CURE_VERIFICATION_MINE.md` lands
under the new `evidence/makers/`, and `fix_plan.md:279` **is the banner's own para 8**.
The banner asserts, in `fix_plan.md`, that no duration is recorded anywhere in a landing
whose `fix_plan.md` records one 47 lines later.

And the figure itself still has no artifact. Driven over both transcripts:

```
$ wc -c evidence/doors/arch-cold-exam-codex-run{1,2}.md   ->  13111  10746
$ grep -niE 'minute|elapsed|duration|second|wall|took |ran for|[0-9]{2}:[0-9]{2}' <both>
   (run1: one hit, the word "Wall" in a table header. run2: no timing.)
```

Neither transcript carries a clock. The first door refused this figure as COULD NOT
VERIFY in both its occurrences; the cure removed one and left the other, and then wrote
a sentence that denies the one it left.

**Verdict: REFUTED.** The two sentences cannot both stand.

**The cure must satisfy:** either (a) drop "in its first ten minutes" from para 8, in
which case para 7's clause becomes true of the reports and only the two records under
`exchange/` and `evidence/makers/` still carry it — so the clause must also be narrowed
to "no duration for it is recorded in the exam transcripts"; or (b) keep the figure and
delete para 7's universal. Either way, the para-7 clause as written must go: it is a
universal over "anywhere in this landing" and three files in the landing falsify it, one
of them the banner itself.

---

# ④ FLAGGED / PARTIAL / COULD NOT VERIFY

## F1 — FLAGGED. The landed instrument opens with the sentence the first door refused.

`evidence/briefs/fill-banner-arch.py`, byte-identical to the script I ran
(`cca4e97da0954ecdb337baa209814992bb72f3f1080d0d4f1db034be4e77b6a9`), still begins:

```
"""Fill every number in the architecture banner from ONE measurement pass.

No number in the banner draft is typed by hand. …
```

Driven against the draft it fills — markers removed, then what is left counted, and the
result hand-checked against the draft text:

```
distinct markers: 25 | substitution points: 27
hand-typed numeric tokens remaining: 70 (33 of them date fragments)
hand-typed truncated shas: none    <- the four sha occurrences are markers now
substantive hand-typed figures still there: 98, 102, 119, 123, 163, 156, 7, 24, 8, 39,
22, 130, 307, 074, 076 — plus 109 spelled-out number words (eleven, twelve, thirteen,
five, four, three, two, one …)
```

The banner sentence is cured; the file it sends a reader to open is not. This is not a
banner refusal — a banner door refuses banner sentences — but the banner's own clause is
*"so nothing here rests on an instrument a reader cannot open"*, and the first paragraph
that reader meets is false. One line in the docstring closes it.

## F2 — FLAGGED. "one instrument", with two files in `tools/`.

```
$ ls tools/     ->  mirror_check.py (7,351)   session.py (144,771)
$ python3 tools/mirror_check.py
mirror_check: 10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)
```

The headline's *"one door, one instrument, one state file"* leaves unnamed the second
runnable file in `tools/` — the one the mirrored pair sends a reader to, and, per **R1**,
the one the gate actually depends on. The first door flagged this; **R1** makes it
sharper, and the two should be cured together.

## P1 — PARTIAL. "the last three of which postdate the doors and say so."

The postdating is true of all three. The *"say so"* is a universal over three, and it
holds for two:

| finding | says so? | its own words |
|---|---|---|
| `ARCH_FINDINGS_MINE.md` §7 | yes | *"A door on the cures measured `build/briefs-arch/banner-arch-as-doored.txt`…"* |
| §8 | yes | *"Found by the door on the cures."* |
| §9 | **no** | *"I called a live gate dead, on one bad poll"* — datable from its subject (the evidence landing's third gate attempt), and it says *"Three doors made the same class of mistake"*, but it never states that it postdates them. The file's header frames all nine as written *"while the round-trip verifier ran on a clone."* |

Unchanged from the first door's P3. The headline count (nine numbered, six before the
doors) is exact.

## CNV1 — COULD NOT VERIFY. "so it was wrong by a factor of five."

> An earlier draft typed those counts here and one of them was carried without its
> qualifier, so it was wrong by a factor of five…

```
$ grep -rn 'factor' <landing> build/ --include='*.md' --include='*.txt'
   (only the banner and its own copies)
$ grep -rn 'qualifier' build/
   (the banner; COORD-CURE_ROUND_5:304, about a different sentence's qualifiers)
```

No record in the landing or the campaign directory carries the earlier draft or the
figure. Note for the reader: `verify` emits **64** rows and the covenant list is
**twelve** paths, and 64/12 ≈ 5.3 — which is what a dropped "sealed" qualifier would
produce — but that is my reconstruction, not a record, and I record it as such.

## CNV2 — COULD NOT VERIFY. "An earlier draft paraphrased them into a different five."

> An earlier draft paraphrased them into a different five — splitting the third in two,
> inventing a section about state, and dropping the last two…

```
$ grep -rniE 'five sections|paraphras|section about state' evidence/doors/arch-door-cures.md \
      evidence/makers/cure-adapters-report.md evidence/makers/CURE_VERIFICATION_MINE.md
   (no hits)
$ grep -rniE 'what it loads at boot|known traps|role it holds' evidence/doors/*.md \
      (excluding this round's banner door)  ->  (no hits)
```

Third self-accusation about a vanished draft with no artifact behind it (CNV1 is the
second; the first door's C3 was the first — and **that one now resolves, see V79**).
None of the three makes the landing look better, so none is refused; they are recorded
because a banner whose doctrine is *"a claim about a file needs a door"* asserts three
things here that no door can reach.

## CNV3 — COULD NOT VERIFY (no defect implied). The founder's quoted request.

```
$ grep -rn 'harness agnostic architecture where I can pause' <landing>
fix_plan.md:26  (the banner) · evidence/briefs/banner-arch-as-doored.txt (its own snapshot)
```

Unchanged from the first door's C4. It is his message to the session; there is no
artifact in the repository to check it against. `exchange/RULINGS_2026-09-05.md`, landing
in the same diff, remains the natural home for it.

---

# ⑤ VERIFIED — the re-drives, in order

Every figure below was re-measured against the prepared tree in this round. Nothing is
carried from the first door's report.

**Headline and rulings**

| # | claim | command | result |
|---|---|---|---|
| V1 | 8 per-harness adapters and a pointer for a ninth | `grep -c '^## '` over all 9 files in `session/harness/` | 8 files with exactly 5, `devin.md` with 0 — **VERIFIED** over the whole population |
| V2 | ruling 3 — evidence moves into the repo, lands first as **#124** | `gh pr list --state all` | #124 MERGED — **VERIFIED** |
| V3 | its first five attempts closed unmerged, **#119 through #123** | same | #119, #120, #121, #122, #123 all CLOSED — **VERIFIED** |
| V4 | **five records doors** refused them in turn | `evidence/briefs/records-door-122-prompt.md`; `evidence/makers/COORD-MINE-gate-count-tense.md:61,90`; `COORD-CURE_ROUND_5:1,63` | **VERIFIED** with its ceiling named: only three doors' own reports land (#119–#121). The brief for #122 lands *without* its report and says so — *"no `records-door-122.md` was ever written … Nor is there any #123 material"* — and the fourth and fifth refusals are attested by the coordinator's records (*"the fifth records door's DO NOT LAND on PR #123"*), which land in the same diff. The gap is disclosed in the diff, not hidden |
| V5 | ruling 4 — the pair becomes one mirrored body | `exchange/RULINGS_2026-09-05.md` ¶4 | verbatim, incl. *"And I allow you to edit AGENTS.md (you have my permission)"* — **VERIFIED** |
| V6 | ruling 5 — role keys on his live command, not the tool's lineage; generalises D-074 | ibid ¶5 | *"This generalises ruling 1 … **D-074's closing sentence survives unchanged**"* — **VERIFIED** as a paraphrase of the substance; the ruling's own word is "ruling 1", with D-074 named in the next clause |

**The instrument**

| # | claim | command | result |
|---|---|---|---|
| V7 | `tools/session.py`, **2,844 lines** | `wc -l tools/session.py` | `2844` — **VERIFIED** |
| V8 | standard library and nothing else | `ast.walk` over every `Import`/`ImportFrom` node, checked against `sys.stdlib_module_names` | `__future__, argparse, hashlib, json, os, pathlib, re, shutil, subprocess, sys, tempfile, time, tomllib`; **non-stdlib: []** — **VERIFIED** over the whole population, function-local imports included |
| V9 | **116 tests** in `packages/spine/tests/test_session_tool.py` | `grep -cE '^\s*def test_'` | `116`, and `grep -c parametrize` → 0 — **VERIFIED** |
| V10 | run in **under five seconds** | `python3 -m unittest discover -s packages/spine/tests -p test_session_tool.py` | `Ran 116 tests in 4.617s / OK` — **VERIFIED** |
| V11 | need no `gh` | same, with `PATH=/usr/bin:/bin:/usr/sbin:/sbin` (`command -v gh` → NONE) | `Ran 116 tests in 3.782s / OK (skipped=2)` — **VERIFIED**, driven with `gh` off the path entirely; the 2 skips are the older interpreter's, not `gh` |
| V12 | need no database, no network | same run, no Postgres up, 3.8 s wall | **VERIFIED** for the database (a container cannot start and finish in 3.8 s) and consistent for the network with V8's stdlib-only import set |
| V13 | **6 subcommands** — status, verify, doctor, docket, pause, resume — each with `--json` | `sed -n '2770,2783p' tools/session.py` | exactly those six in one `for name, fn, helptext in (…)` loop, with `sp.add_argument("--json", …)` inside it — **VERIFIED** |
| V14 | **two digests** in it, and no sha it is not checking | `grep -noE '[0-9a-f]{16,64}' tools/session.py` | exactly two hits, lines 122–123 — **VERIFIED** over the whole file |
| V15 | it prints want beside got | `python3 tools/session.py status` | `OK CARD_SHA256 = e6859954… / want e6859954…`; `1_Vision.md sha256 = 19c6fc0a… / want prefix 19c6fc0a…` — **VERIFIED** live |
| V16 | rows of exactly three fields — label, value, how — and a test pins that shape | `test_session_tool.py:650–663` | *"each row is exactly (label, value, the command that produced it) — three fields, never a fourth"*, `self.assertEqual(len(row), 3, row)` — **VERIFIED** |
| V17 | `exchange/check_handoff.py` **deleted** | `git status --porcelain` | ` D exchange/check_handoff.py` — **VERIFIED** |
| V18 | **248 removed against 28 added**, quoted from the maker's report | `evidence/makers/session-tool-report.md:677` | `| **total** | **248 deleted, 28 added → 2,168 → 1,948** |` — **VERIFIED**, and the banner marks it as quoted rather than measured |
| V19 | the pair ran once: demonstrated against **two commits**, **three of twelve** counts moved, then deleted | same report, 683–686 | *"demonstrated it (it correctly found that 3 of 12 counts had moved between `c1e30c2` and `b677677` …), and then **deleted it.**"* — **VERIFIED**, both commits named |
| V20 | an earlier draft said *before it ever ran*, which the report refutes | ibid | the report records a demonstration, so "never ran" would be false; "before it ever wrote to a document" is what it supports — **VERIFIED** |
| V21 | prints `BELIEVE THE WORLD` and names the refuting measurement | `python3 tools/session.py status` | prints it, with *"the tree is dirty: 79 paths"* as the measurement — **VERIFIED** live |

**The state file**

| # | claim | command | result |
|---|---|---|---|
| V22 | `session/STATE.toml`, **395 lines** | `wc -l` | `395` — **VERIFIED** |
| V23 | campaign, authority, in-flight, **19-item docket**, resources, **11 open questions**, pointers | `grep -nE '^\['` tallied by table | authority 1, campaign 1, docket 19, founder_open 11, in_flight 1, pointers 1, resources 1 — **VERIFIED**, all seven present |
| V24 | two independent TOML readers, and `verify` fails if they disagree | `tools/session.py`; `verify --json` STATE rows | `tomllib` + hand-rolled `parse_toml`; row *"both TOML readers agree on …/STATE.toml"* — **VERIFIED** |
| V25 | every path it names must exist; **33 path rows** on every run | `session.py verify --json`, counted from the JSON | 38 STATE rows, of which **33** carry *"the path must exist"*; `all ok: True` — **VERIFIED** |

**The mirror**

| # | claim | command | result |
|---|---|---|---|
| V26 | one shared body of **15,522 bytes, byte-identical** | strip both marked blocks, compare bytes and sha | both `15522`, sha `de9260b72ee7…`, `identical: True` — **VERIFIED** |
| V27 | **exactly one** `## HARNESS BLOCK: <NAME> ONLY` fence each | `grep '^## HARNESS BLOCK:'` and `## END HARNESS BLOCK` | CLAUDE CODE / CODEX, one open and one close each — **VERIFIED** |
| V28 | the fence is a markdown heading, not an HTML comment, because Claude Code strips block-level HTML comments | `tools/mirror_check.py` `START_RE` block | the reason is written into the instrument — **VERIFIED** |
| V29 | `tools/mirror_check.py` strips and reds on any difference incl. marker structure | `python3 tools/mirror_check.py` | `10 of 10 pass (1 clean pass, 8 falsifications, 1 missing file)` — **VERIFIED** |
| V30 | `test_door_files.py` is what the shard gate discovers and runs | `statespec_shards.discover()`; `GLOB`; `run_evals.py` | 116 modules discovered, `['test_door_files']` among them; `GLOB = "test*.py"` at line 140; wired as `("spine-statespec", "python3 evals/statespec_shards.py")` at `run_evals.py:65` — **VERIFIED** |
| V31 | a one-line edit to one half turns the suite red at the shared line, naming the file, both versions and the ruling | mutated one shared line in a scratch skeleton, ran the module | `THE MIRRORED PAIR HAS DRIFTED … first difference at shared line 7: CLAUDE.md: '…2026-09-99…' AGENTS.md: '…2026-09-05…' ruling 4 of 2026-09-05: an edit to one file is made to the other in the same change.` `FAILED (failures=1)`; restored → `OK` — **VERIFIED**, exactly as described |
| V32 | THE LAWS survive with **exactly one line changed**; `this file)` → `AGENTS.md)`; same length | unified compare of the span, `len()` | one changed line pair, `…this file) is not yours to edit…` → `…AGENTS.md) is not yours to edit…`; `len('this file)') == len('AGENTS.md)') == 10` — **VERIFIED** |
| V33 | the span is **1,938 bytes**, `e11dd83b…` before and `77e3d082…` after, both halves agreeing exactly | hash the named span in `main:AGENTS.md`, `CLAUDE.md`, `AGENTS.md` | old 1938 / `e11dd83b`; new 1938 / `77e3d082`; `CLAUDE==AGENTS: True` — **VERIFIED** |
| V34 | stop one newline earlier → one byte less; stop at the last law → two less | trim the same span | 1937 and 1936 — **VERIFIED** |
| V35 | one sentence of the pre-mirror `CLAUDE.md` is not carried, and the file says so in its own text | `git show main:CLAUDE.md`; `grep -n` in the new pair | the §8b sentence is at `main:CLAUDE.md:18`; in the new pair it survives only inside the merge-disclosure paragraph (`CLAUDE.md:198`), never as a live instruction — **VERIFIED** |
| V36 | refuted by D-076, *"locked — build it"*, 2026-07-31 | `CLAUDE.md:180`, `AGENTS.md:183` | *"The build OPENED on the founder's §8b lock word, 2026-07-31 — "locked — build it" (D-076)"* — **VERIFIED** |
| V37 | and by **103** merged pull requests, counted **2026-09-06**, two ways that agree **on the same set** | two oracles, then set equality | first-parent subjects ending `(#N)` → 103, distinct 103; `gh pr list --state merged --limit 400` → 103; `diff` of the two sorted number lists → **SETS IDENTICAL** — **VERIFIED**, and the universal ("the same set") driven as a set, not as a count |
| V38 | the pair still reads **102, counted 2026-09-05**, and both are right | `grep -n '102'` in both halves; date-bucketed count | `CLAUDE.md:200` / `AGENTS.md:203` read 102 *"(counted 2026-09-05 two ways that agree on the same set)"*; cumulative merges: 2026-09-03 → **98**, 2026-09-05 → **102**, 2026-09-06 → **103** — **VERIFIED** |
| V39 | **98** before 2026-09-05, **102** before 2026-09-06, the 103rd is the evidence landing merged hours before | same bucketing; `gh` | no merges on 2026-09-04, so "before 2026-09-05" is 98 exactly; the single 2026-09-06 merge is #124 — **VERIFIED** |
| V40 | `AGENTS.md` is on the covenant's read-only list | `verify --json` SEALED rows | `AGENTS.md exists (read-only, founder's hand only)`, one of **twelve** — **VERIFIED** |
| V41 | ruling 4 admitted this one merge; the file now says a later edit to either half still needs his word | ruling ¶4; `CLAUDE.md:21`/`AGENTS.md:21` | *"this ruling is the founder's written word admitting one change"*; both halves line 21 identical: *"…admitted this one merge, and a later edit to either half still needs his word."* — **VERIFIED** |
| V42 | `evals/check_pins.py` seals **5** executable blocks in §22 — the five named — and `AGENTS.md` is not among them | `grep -noE '<!-- EXECUTABLE: (\S+) BEGIN -->' 3_Engineering.md` | 7 markers, two of which are the regex's own source (`:840` `.+`, `:1192` `(\S+)`); the 5 real ones are `loop.sh`, `evals/run_evals.py`, `.github/workflows/ai-code-gates.yml`, `.gitignore`, `evals/statespec_shards.py`; `grep -c 'EXECUTABLE: AGENTS.md'` → 0 — **VERIFIED** |
| V43 | the mechanical seal and the covenant list are **different sets** | 12 SEALED rows vs 5 §22 blocks | 12 vs 5 — **VERIFIED** |

**The door and the adapters**

| # | claim | command | result |
|---|---|---|---|
| V44 | `START_HERE.md` carries no state — no counts, no shas, no docket | `grep -nE '[0-9]{2,}\|[0-9a-f]{7,}\|docket'` over the whole 6,119-byte file | 4 hits: a `tail -40` recipe, two ruling dates, and one sentence *pointing at* the docket — **VERIFIED** over the whole file |
| V45 | it sends the reader to the instrument, to `exchange/THE_HANDOFF.md`, to `session/harness/<yours>.md` | `grep -n` | lines 30, 37 (instrument), 40 (doctrine, ceremony, judgment), 46/49 (adapter) — **VERIFIED** |
| V46 | the eight adapter names, each in the same five-section shape | `grep -n '^## '` over all nine files | aider, bare-terminal, claude-code, codex, copilot, cursor, generic, windsurf — five each — **VERIFIED** |
| V47 | the five sections, *in the words the files use* | the same listing, all eight | `1. What it loads at boot, and therefore already knows` / `2. How you get the campaign's door in front of it` / `3. What it cannot do, and what the campaign uses instead` / `4. The role it holds by default` / `5. Known traps` — identical in all eight — **VERIFIED** over the whole population, not a sample |
| V48 | `devin.md` is a pointer with no sections, sending to the Windsurf adapter | `grep -c '^## '`; head | 0 sections; points to `windsurf.md` under the rebranded name — **VERIFIED** |
| V49 | a test asserts it is not among the adapters it checks | `test_adapter_sources.py:480–491` | `assertIn("devin.md", EXEMPT)`, `assertNotIn("devin.md", EXPECTED_ADAPTERS)`, `assertNotIn("devin.md", asked)` — **VERIFIED** |
| V50 | the banner's count is measured by that shape rather than by listing the directory | `fill-banner-arch.py` 44–57 and its printed note | `ADAPT 8 — files under session/harness/ carrying exactly five '## ' sections; 1 file(s) in that directory carry none and are pointers (devin)`; the script asserts the partition is exhaustive — **VERIFIED** |
| V51 | **two** observed running on this machine — Codex CLI **0.145.0**, Claude Code **2.1.261** | `codex --version`; `claude --version`; `command -v` over the seven binaries the adapters name | `codex-cli 0.145.0`; `2.1.261 (Claude Code)`; only those two are on PATH — **VERIFIED**, both versions exact |
| V52 | **four** — aider, copilot, cursor, windsurf — cite first-party vendor documentation with the fetch date | each adapter's header | `aider.chat/docs`, `docs.github.com/en/copilot`, `cursor.com/docs`, `docs.devin.ai/desktop`, all *fetched 2026-09-05*, all *"Not installed here"* — **VERIFIED** |
| V53 | the remaining **two** cite no vendor at all, each saying so in its own text | `bare-terminal.md:7`, `generic.md` §3 preamble | *"This adapter has no vendor documentation to cite, because it has no vendor"*; *"**Every row below is UNVERIFIED for your harness** — necessarily, because yours is the one this package did not survey."* — **VERIFIED** |
| V54 | **one rebrand** found from a **307 redirect**, recorded as the evidence it is | `windsurf.md:8`, `devin.md:9` | *"`docs.windsurf.com/windsurf/cascade/memories` **307-redirects** to `docs.devin.ai/desktop/cascade/memories`"*, with the rebrand *date* marked UNVERIFIED — **VERIFIED** |
| V55 | a second copy of an adapter is the defect this landing found in the rule files | `evidence/makers/cure-adapters-report.md:19` | *"## 1. Both installed rule files held the adapter, not the rule"* — **VERIFIED** |
| V56 | the rule is written to both `.devin/rules/` and `.windsurf/rules/` | `shasum -a 256` both | both `libration-campaign.md`, 887 bytes, `b5ee66ab667f…` — identical — **VERIFIED** |

**What else this landing changes**

| # | claim | command | result |
|---|---|---|---|
| V57 | `evidence/MANIFEST.md` records the byte-for-byte claim at `6a7d5f49…` | `grep -n` | line 272, the full 64-char digest — **VERIFIED** |
| V58 | **no figure in the manifest is restated** | `git diff --numstat` | `9  0  evidence/MANIFEST.md` — purely additive — **VERIFIED** |
| V59 | a note is inserted into MANIFEST, README and captures/README saying the populations are sets fixed on 2026-09-05 | `git diff` all three | `9/0`, `6/0`, `7/0`; each inserted note says exactly that — **VERIFIED** |
| V60 | `evidence/doors/README.md` counts are **re-measured against the directory** | window `PY2`/`PY2B`; `ls` | README reads *"**25 files, measured 2026-09-06**"* with a table summing `9 + 7 + 2 + 4 + 3 = 25`, and `ls evidence/doors/*.md \| grep -vc README` → **25** — **VERIFIED** today, and re-derived by the window on every run (`git diff --numstat` → `70 22`, the only non-additive evidence file) |
| V61 | a records door refused **#129b and #130** for stale figures in it | `evidence/makers/COORD-REFUSAL_130_2026-09-06.md:1,7,22` | *"PR #130 refused: the doors README's 'How to read one' paragraph"*, *"why this file broke #129b and #130 in the same place"* — **VERIFIED** |
| V62 | those four files are in this landing's diff | `git diff --numstat` | MANIFEST, README, captures/README, doors/README — all four — **VERIFIED** |
| V63 | `verify` names every path it checks, with the kind of check and the verdict | `session.py verify --json` against the real repository | **64** rows — 12 SEALED, 38 STATE, 6 KILL, 3 FILL, 2 ABSENT, 2 PIN, 1 MIRROR — each carrying `kind`, `detail`, `ok` — **VERIFIED**. *Ceiling: the appositive "including the ones outside the repository" resolves to two rows in a real run — the state file's own path and `campaign.repo` — while the capture files the evidence landing called files it could not see are now inside `evidence/captures/`. Loose, not false.* |
| V64 | the evidence landing's **163 / 156 / 7** describe that landing | `evidence/MANIFEST.md:1,3,17` | *"163 files land; this manifest lists the 156 that were moved in"*; 163 − 156 = 7 authored navigation files — **VERIFIED** |
| V65 | the makers' own reports and a README naming the gap land | `git status -- evidence/makers/` | 23 files including `README.md`, `ARCH_FINDINGS_MINE.md`, `CURE_VERIFICATION_MINE.md`, `ROUNDTRIP_FINDINGS.md`, `PAIRDOOR_FINDINGS.md`, nine `COORD-*.md` and nine `*-report.md` — **VERIFIED** |
| V66 | the brief a cold agent was handed, and `prove-pause-resume.sh`, land | `git status -- evidence/briefs/` | `cold-agent-brief.md`, `prove-pause-resume.sh` — **VERIFIED** |
| V67 | `prove-pause-resume.sh` proves a fresh clone verifies | read it | it clones `main` explicitly to a temp path the state file does not name and drives the instrument there, with a comment recording why `git clone <path>` alone was wrong — **VERIFIED** |
| V68 | both instruments land where a reader can open them | `shasum -a 256` landed vs staged | `evidence/briefs/fill-banner-arch.py` = `cca4e97d…` = the file I ran; `evidence/briefs/free-tree-window-arch.sh` = `c8be55c7…` = the staged window — **VERIFIED** (see **F1** for the *claim inside* the first) |
| V69 | **three files** under `evidence/captures/` — two gate captures and a note — which the captures README names as three files, not three captures | `git status`; the inserted note | `land-capture-evidence-5.KILLED-LOW-MEMORY.txt`, `land-capture-evidence-6.txt`, `README-the-seventh-kill.md`; the note reads *"A LATER LANDING HAS ADDED 3 FILE(S) HERE — two gate captures … and a note"* — **VERIFIED** |
| V70 | **two records withheld — a maker's report and its door's** | window `WITHHELD` | `pii-pin-report.md` (the maker's) and `code-door-pii-pin.md` (its door's) — **VERIFIED** |
| V71 | the window refuses on any record under `build/` matching neither a copy rule, the withheld list, nor an explicit not-landing list | window 190–222 | `REFUSE: these records under build/ match no copy rule, no WITHHELD entry and no NOT_LANDED entry, so they would land nowhere and nobody would know:` — **VERIFIED**, and its comment records that this guard was widened from `*.md` only after it nearly dropped `prove-pause-resume.sh` |
| V72 | `fix_plan.md` is appended to, never edited | `git diff --numstat -- fix_plan.md` | `286  0` — **VERIFIED** |

**What this does not do**

| # | claim | command | result |
|---|---|---|---|
| V73 | a pause writes into the working tree, is not committed on its own, and rides the next landing | `evidence/makers/session-tool-report.md:693`; `tools/session.py:1114`; live `status` | *"…appends to `session/HANDOFF_LOG.md` in the working tree and prints it; it commits nothing and runs no gate"*; `status` prints it as a DECLARED dirty path with *"a pause was recorded and rides the next landing"* — **VERIFIED** |
| V74 | every commit here goes through a ten-minute gate | `exchange/THE_HANDOFF.md:676` | *"A gate runs about ten minutes."* — **VERIFIED** |
| V75 | six of the eight harnesses were never observed running | V51–V53 | 8 − 2 = 6; four say *"Not installed here"*, two have no vendor to install — **VERIFIED** |
| V76 | whether a rule file fires at boot is unverified for every tool not installed here | the four vendor-sourced headers | each: *"nothing below was observed running"* — **VERIFIED** |
| V77 | the sealed set is checked for existence, not bytes — **twelve** paths, apart from the **five** executable blocks that carry a content hash | `verify --json` SEALED rows; §22 count | 12 SEALED rows, every one *"exists (read-only, founder's hand only)"*; 5 §22 blocks — **VERIFIED** |
| V78 | the doctrine states the measured five and cites the command, so nothing waits on the §22 question | `session.py status`, the `section22-count` open question | *"Nothing waits on it: THE_HANDOFF section 2.1 states the measured five and cites the command."* — **VERIFIED** |

**The maker's own accounting**

| # | claim | command | result |
|---|---|---|---|
| V79 | *"a door was briefed to read two files that are not in the commit it was examining"* | `exchange/ACCOUNTING_2026-09-05.md:107–115` | **VERIFIED** — the first door could not find this and recorded it as COULD NOT VERIFY; the artifact is in `exchange/`, not `evidence/`: *"I told the records door of the second attempt to read the previous door's report and the banner door's sequenced record 'in this commit'. Both are staged for the landing that follows and neither is in the tree it was given — `git cat-file -e HEAD:<path>` returns absent for both."* Corroborated by `evidence/briefs/records-door-122-prompt.md`, which lands without its report and says so |
| V80 | round trip returned **ROUND TRIP HOLDS** with **24 findings** | `evidence/makers/ROUNDTRIP_FINDINGS.md` | verdict line present; `grep -cE '^[0-9]+\. '` → **24**, split 9 (instrument) + 3 (round trip) + 10 (adapters) + 2 (counts) — **VERIFIED**. *Ceiling: that file's own subheadings read "nine defects / two gaps / ten defects / one serious defect" and sum to 22; the discrepancy is inside the cited record, not in the banner, whose 24 matches the numbered population* |
| V81 | a door on the two door files and the revised doctrine returned **DO NOT LAND** with twelve — eleven ranked findings beside the headline | `evidence/doors/arch-door-pair-and-handoff.md` | `## THE HEADLINE` + `## THE REST, ranked as the door ranked them` with items 1–11; *"Verdict: **DO NOT LAND** … returned eleven that do not"* — **VERIFIED** |
| V82 | the coordinator found **six of nine** before either ran | `evidence/makers/ARCH_FINDINGS_MINE.md` | nine numbered sections; header says written *"while the round-trip verifier ran on a clone"*; §7 and §8 credited to a door — **VERIFIED** (and see **P1**) |
| V83 | a real `codex exec` session with no history, given only the boot command, sat the **ten-question** cold exam | `evidence/doors/arch-cold-exam-codex-run1.md:1–8,165–193` | *"A real `codex exec` session with no history, given only the boot command: the contents of `START_HERE.md` … followed by the ten exam questions. Codex CLI 0.145.0 … `-s read-only`"*; ten numbered questions reproduced — **VERIFIED** |
| V84 | the worst finding: the pair claimed machine enforcement while nothing ran the check | `arch-door-pair-and-handoff.md` THE HEADLINE; `test_door_files.py:1–15` | the test module's own docstring reproduces the driving grep, `-> 0 0` — **VERIFIED** (and see **R1** for what the cure then over-claimed) |
| V85 | it now prints `STALE DECLARATION`, refuses `STATE.toml` as evidence for its own declaration, calls a branch **ambient** | `grep -n` + live `status` | all three present; `status` prints *"IT IS NOT COUNTED AS EVIDENCE FOR THE DECLARATION IT CARRIES"* — **VERIFIED** |
| V86 | that last cured by removing the default, because a row labelled `measured` that can carry a default is mislabelled | `tools/session.py:1508–1510` | *"THE CURE IS NOT A GUARD ON THE DEFAULT, IT IS THE REMOVAL OF THE DEFAULT. … THE LABEL IS THE CLAIM."* — **VERIFIED** verbatim |
| V87 | refuted finding 1: two contradicting merged-PR counts — both narrate a dated act of reading on **2026-09-04**, and **98** had merged before 2026-09-05 | `arch-door-round-trip.md:112–127`; the date bucketing at V39 | *"both handoff passages narrate **an act of reading on 2026-09-04**"*; 98 is exact for that date — **VERIFIED** |
| V88 | refuted finding 2: one adapter records that Copilot CLI reads both halves and honours it | `session/harness/copilot.md:12,20–23,90` | *"the agent files **`AGENTS.md`, `CLAUDE.md` and `GEMINI.md`**"*; *"alone among the harnesses this package surveys, its `CLAUDE.md` as well"*; trap 1 *"You loaded both halves of the mirrored pair."* — **VERIFIED** |
| V89 | the source checker excused **4 of 8 files and 22 of 39 rows** through a clause added because those files failed | `test_adapter_sources.py:43` | *"4 of the 8 adapters (22 of 39 rows) were excused wholesale by a regex …"* — **VERIFIED** |
| V90 | a witness that goes red **eleven** ways — **thirteen** methods, of which **two** assert a green: one over the clean set and one over a wrapped-marker fixture | `ast` walk of `class TheCheckGoesRed` | 13 `test_` methods; the two greens are `test_the_clean_set_is_green` (`assertEqual([], audit(...))` over the clean set) and `test_a_wrapped_marker_still_counts` (a legitimate hard-wrapped marker, still green); 13 − 2 = 11 — **VERIFIED**, and the first door's PARTIAL on the characterisation of the two is cured exactly. *Ceiling: of the eleven, ten plant a defect and one (`test_no_text_falls_between_the_units`) asserts a partition identity over the fixture and three derangements* |
| V91 | a banner about not remembering numbers nearly carried a remembered one | `exchange/ACCOUNTING_2026-09-05.md:65` | *"**I wrote a remembered number into a banner about not remembering numbers.**"* — **VERIFIED** |
| V92 | a count of the sealed blocks came back **seven** because two matches were the counting pattern's own source | `grep -noE '<!-- EXECUTABLE: (\S+) BEGIN -->' 3_Engineering.md`; `fill-banner-arch.py` run output | 7 markers, `dropped ['(\\S+)', '.+'] as regex source, 5 real`; `ACCOUNTING_2026-09-05.md:71–75` records the same — **VERIFIED** |
| V93 | where a cold Codex session **got five right** | `arch-cold-exam-codex-run1.md:30`; `run2.md:14,51` | *"The five embedded §22 executables have a content-hash tripwire"*; *"(five content-hashed, seven existence-only)"* — **VERIFIED** as to the answer. The *duration* attached to it is **R2** |
| V94 | a defect was asserted from a symptom without opening the line that refuted it | `exchange/ACCOUNTING_2026-09-05.md:117–120` | *"I reported that an adapter source checker 'has no `sys.exit(1)`…'. Line 51 was `sys.exit(1 if bad else 0)`."* — **VERIFIED** |
| V95 | the withheld pair quotes addresses at `realuniversity.edu`, `example.app` and `anthropic.com`, and placed under `evidence/` they red `pii-lint` | window 124–134; `evidence/makers/README.md:42–50`; `evals/run_evals.py:145` | all three named in both; `("pii-lint", "python3 -m unittest packages.spine.tests.test_fictional_register packages.spine.tests.test_pii")`, and the window records the drive naming both files by path — **VERIFIED** (the addresses themselves not reproduced here) |
| V96 | widening is closed by his ruling of that morning; the gap is named in `evidence/makers/README.md`; they stay outside version control | `exchange/RULINGS_2026-09-05.md` ¶6; `evidence/makers/README.md:44,48,68` | ruling 6 pins the one address under `evidence/` only; *"They are on disk at `~/Work/libration-campaign/build/`, outside version control"* — **VERIFIED** |
| V97 | **two questions** go to him, carried as open questions, printed under **WAITS ON THE FOUNDER** — not on the docket, which names neither | `grep -c '^\[\[founder_open\]\]'`; the 19 docket ids; live `status` | 11 open questions, the last two `section22-count` and `pii-report-gap`; `status` prints *"WAITS ON THE FOUNDER — 11 open"* and, separately, *"19 items in the docket"*; the 19 docket ids are `stamp, f010a, rehearsal-harness, front-door, honesty-module, fork-arcs, tripwire-release, redaction-and-comparator, sealed-workflow, q13-proof-anchor, worst-case-corpus-v0, scenario-harness, pass-criterion-instruments, honesty-battery, seating-v0, presence-organs, console-lane, crucible-acts-3-5, land-heartbeat` — neither question among them — **VERIFIED** over the whole docket |
| V98 | §22's bootstrap sentence says *the four files below* while **five** sealed blocks sit below it | `3_Engineering.md:845` + the block line numbers | line 845 *"materializes the four files below"*; blocks at 847, 962, 1299, 1486, 1502 — **VERIFIED** |

**Housekeeping**

| # | claim | command | result |
|---|---|---|---|
| V99 | the real repository is untouched | `git status --short` in `~/Work/Libration AI Platform` | clean, at `574902c` — **VERIFIED** |
| V100 | nothing I ran contaminates the landing | `git status --porcelain -uall -- tools/`; `.gitignore` | only `tools/mirror_check.py` and `tools/session.py`; `__pycache__/` is ignored at `.gitignore:5` — **VERIFIED** |

---

# ⑥ THE CALL

**Three of the five refused sentences are genuinely cured, and cured the right way.**
The handoff's bytes, both digests and both diff readings are no longer typed — they are
six new markers, and a fresh measurement pass reproduces the doored banner byte for byte
(**C0**), which is a stronger proof than the first door was able to demand. The
founder's-lane count now names all three files. The script's coverage claim is narrowed
to what it does.

**Two are not.**

**R1** is the same sentence the first door refused, refused again from the other side.
The first draft credited `session.py verify` with an enforcement it does not have. This
draft denies `tools/mirror_check.py` an enforcement it *does* have — and `CLAUDE.md` and
`AGENTS.md`, landing in the same diff and mirrored to the byte, place that file **inside
the gate** in as many words while reserving "not the one that stops a landing" for
`session.py verify` alone. Driven: delete `tools/mirror_check.py` and eight of nine
tests in the gate's mirror module go red. The banner is the only document in this
landing that gets the mirror's mechanism wrong, and it now gets it wrong twice in a row.

**R2** is a banner that contradicts itself across four paragraphs. Para 7 asserts that no
duration for the cold Codex session is recorded anywhere in this landing; para 8 records
one, and so do `exchange/ACCOUNTING_2026-09-05.md:75` and
`evidence/makers/CURE_VERIFICATION_MINE.md:100`, both landing in this diff. The cure
removed one of the two occurrences the first door questioned and then wrote a universal
that the surviving occurrence falsifies. Neither transcript carries a clock.

Neither refusal is a defect in the **work**. The mirror is enforced — I drove the red and
the green. The instrument is sound, the adapters are sourced over the whole population,
the law span is exact to the byte, and the merged-pull-request set is identical under two
oracles. Both refusals are the banner describing the work wrongly, and both are the same
old shape: a sentence about a mechanism written from a hand's picture of it rather than
from the file, in a landing whose entire argument is that the picture is the thing that
goes stale.

BANNER REFUSED
