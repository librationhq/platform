# INDEPENDENT SCRIPTS DOOR — the cure landing's ceremony tooling

**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`. **Effort:** maximum.
**Date:** 2026-09-10. **Worker id:** `SPINE_TEST_WORKER=775` (mine alone; no container was
started — nothing here needed Postgres).

**Scope.** `build/fill-banner-cure.py`, `build/free-tree-window-cure.sh`,
`build/banner-cure-draft.md`, `build/land-msg-cure-draft.txt`. **Not** the package's code —
a separate code door holds that.

**Scratch.** `/tmp/sd775/`: a `--no-hardlinks` clone of the founder's checkout, `git show
main:` exports of the six files in play, and 40-odd per-case `--shared` clones. The founder's
checkout at `/Users/deepankerseth/Work/Libration AI Platform` was READ-ONLY throughout and is
**verified clean at `2961a1f` on `main`** at the foot of this report. No sealed path, no
founder lane, no sealed lane, no `DOSSIER`, no `.env`, no `~/Work/Libration Docs` was opened;
every walled case used a decoy I created. `build/banner-cure.txt` and
`build/banner-cure-as-doored.txt` were **not** written — the coordinator's `--write` and its
doored snapshot are its own act, so the renders below live in `/tmp/sd775/`.

**Method note.** For the fill I built `/tmp/sd775/g/fill.py`, the real script with only its
six path constants read from the environment, and **proved its output byte-identical to the
real fill** before driving a single case. For the window I used a copy whose only difference
from the original is line 11 (`W=`), verified by `diff` to be a one-line change.

---

## THE VERDICT IN ONE PARAGRAPH

The fill is sound: **all 28 markers re-derive correctly and every description matches what it
measures** — the two the coordinator already fixed stayed fixed, and I found no third. **All
19 of its refusals fire.** The window is **not** sound. Driven end to end on the real inputs
it **REFUSES on the happy path** — a false positive in its own duplication-splice guard, on
two ordinary consecutive sentences — and it does so *after* it has rewritten four files,
appended the log entry and inserted the banner. Worse: **`python3 -m py_compile` is not a
guard.** Under `set -e` a failing first command in an `&&` chain is exempt, so a
`tools/session.py` that does not parse is written into the tree, the log entry is appended,
the banner is inserted, and all three read-back assertions pass. I drove it and it did. The
banner-present check is likewise **echo-only** and refuses nothing. And two sentences in the
drafts do not survive contact with the campaign's own evidence: the "seven defects = these
five + the other two" partition, and the land message's silent upgrade of an elided quotation
into a verbatim one.

---

## §1 — EVERY MARKER, RE-DERIVED

`python3 build/fill-banner-cure.py` (no `--write`) exits 0 and prints **28 markers**. Every
value below was re-derived by a command I wrote, against `main` or against the staged bytes —
never by re-running the fill's own expression.

| marker | value | value correct? | description correct? | used truthfully? |
|---|---|---|---|---|
| `SEALEDCOUNT` | 12 | ✅ `SEALED` on main is lines 95–106, 12 entries, no comments inside the block | ✅ | ⚠️ see N-1 |
| `EDITED` | 4 | ✅ all four staged paths appear in `git ls-tree -r main` | ✅ | ✅ |
| `EDITEDNAMES` | the four paths | ✅ | ✅ | ✅ |
| `TOTALPATHS` | 6 | ✅ 4 + `fix_plan.md` + `session/HANDOFF_LOG.md`; the window produced exactly 6 dirty paths | ✅ | ✅ |
| `HUNKS` | 10 | ✅ re-ran `diff -u` per file: 1 + 1 + 7 + 1 = 10 | ✅ names `diff -u` | ✅ |
| `ADDLINES` | 448 | ✅ per-file numstat 11 + 4 + 127 + 306 = 448 | ✅ | ✅ |
| `DELLINES` | 11 | ✅ 5 + 0 + 6 + 0 = 11 | ✅ | ✅ |
| `LOGTYPESOLD` | `pause`, `resume` | ✅ main line 2346 | ✅ | ⚠️ see N-2 |
| `LOGTYPESNEW` | `pause`, `resume`, `landing` | ✅ staged line 2384 | ✅ | ✅ |
| `LANDINGENTRIES` | 8 | ✅ 9 headers on main, `Counter` = {landing: 8, pause: 1}; all 9 `## ` lines match the header regex, none unmatched | ✅ | ✅ |
| `PAUSEENTRIES` | 1 | ✅ | ✅ | ⚠️ see N-2 |
| `NEWESTPAUSE` | 2026-09-07T01:54:44+0530 | ✅ log line 21, the only pause | ✅ | ✅ |
| `ENTRIESAFTER` | 8 | ✅ the pause is entry index 0 of 9 | ✅ | ✅ |
| `GUARDCALLS` | 9 | ✅ 10 occurrences of `guard_path(` in the staged file, 1 of which is the `def`; **I read all nine and each is a real call**, none in a string or comment. Main has 8, so the cure adds exactly one | ✅ the description states the subtraction | ✅ — **but the window contradicts it, see W-3** |
| `TESTSOLD` | 116 | ✅ | ✅ | ✅ |
| `TESTS` | 136 | ✅ | ✅ | ✅ |
| `SEALEDLANEOLD` | 0 | ✅ | ✅ | ✅ |
| `SEALEDLANENEW` | 1 | ✅ | ✅ | ✅ |
| `LOGLINES` | 312 | ✅ `wc -l` agrees; the file ends `0x0a`, so `splitlines()` and `wc -l` cannot diverge | ✅ | ✅ |
| `NEWESTHDRLINE` | 266 | ✅ | ✅ | ✅ |
| `ENTRYLINES` | 47 | ✅ 312 − 266 + 1 | ✅ | ✅ |
| `TAILSHORTBY` | 7 | ✅ `tail -40` shows lines 273–312; 273 − 266 = 7. **Driven**: `tail -40` on main's log contains no `## ` header, no timestamp and no `commit` line | ✅ — this is the marker whose predecessor `TAILMISS` was wrong; the replacement is right, and its wording ("how many lines BELOW that header `tail -40` begins") is exactly what 7 means | ✅ |
| `MAINSHA` | 2961a1f | ✅ | ✅ | unused — see F-6 |
| `LANDDATE` | 2026-09-10 | ✅ | ⚠️ see N-3 | ✅ |
| `SHA_*` ×4 | 16-hex prefixes | ✅ recomputed all four | ✅ | unused — see F-6 |

**No marker's value is wrong. No marker's description misstates what it measures.** The two
the coordinator repaired (`TAILMISS`→`TAILSHORTBY`, `GUARDCALLS` minus its own definition) are
both correct now. I looked specifically for a third and did not find one.

Three **nits**, none rising to a defect:

- **N-1.** The banner says the package "was checked against all 12 entries of `SEALED`
  **before it was staged**." The check runs at fill time and again at window time — both
  *after* staging. "before it was landed" would be true.
- **N-2.** "The log on `main` carries 8 entries of the type it did not name and **1 of the
  type it did**." Main's `LOG_TYPES` named *two* types (`pause` **and** `resume`); the log
  carries 1 of one of them and 0 of the other. The singular reads as if only one type was
  named.
- **N-3.** `LANDDATE`'s description — "the date the fill ran, **which is the day the window
  opens**" — is an assumption, not a measurement. The window stamps the log entry with
  `datetime.now()` at *its* run time. It is 21:15 IST as I write; if the fill runs tonight and
  the window opens after midnight, the banner will say 2026-09-10 while the log entry it
  installs says 2026-09-11. Re-run the fill immediately before the window, or derive the date
  in the window.

---

## §2 — FALSIFYING THE FILL'S GUARDS

The fill has **19** `sys.exit("REFUSE: …")` sites. **I drove all 19. All 19 fired**, each with
the message it advertises, each on a copy of the package (or a `--shared` clone of my own
clone) — never on the real one.

| # | guard | how I drove it | fired |
|---|---|---|---|
| G1 | staged package is empty | emptied the pkg copy | ✅ |
| G2 | **edits only; it adds** | added `NEW_FILE.md` to the pkg copy | ✅ `it adds ['NEW_FILE.md']` |
| G3 | **package touches a sealed path** | staged a modified `Dockerfile` (in `SEALED`, tracked) | ✅ |
| G4 | could not read `SEALED` from main | renamed the constant on a clone's `main` | ✅ |
| G5 | numstat gave no counts | made a staged file binary (`\x00…`) so numstat prints `-` | ✅ |
| G6 | **main already carries `landing`** | added it to `LOG_TYPES` on a clone's `main` | ✅ |
| G7 | **staged `LOG_TYPES` lacks `landing`** | removed it from the pkg copy | ✅ |
| G8 | no pause entry on main | retyped the one pause as a landing on a clone's `main` | ✅ |
| G9 | staged file has no `guard_path` call | renamed the symbol throughout the pkg copy | ✅ |
| G10 | not exactly one `guard_path` def | duplicated the `def` | ✅ `found 2` |
| G11 | **witness adds no test** | replaced the staged test file with main's + a comment | ✅ |
| G12 | main already names the sealed lane | inserted the bullet on a clone's `main` | ✅ |
| G13 | **staged `THE_HANDOFF.md` has no `sealed-lane`** | s/sealed-lane/sealedXlane/ in the pkg copy | ✅ |
| G14 | main's `START_HERE.md` has no `tail -40` | changed it to `tail -60` on a clone's `main` | ✅ |
| G15 | **staged `START_HERE.md` still carries `tail -40`** | re-inserted the line in the pkg copy | ✅ |
| G16 | **`ENTRYLINES` ≤ 40** (the new guard) | truncated a clone's log so the newest entry is 21 lines | ✅ `the newest entry is 21 lines, so tail -40 would still show its header` |
| G17 | **a marker with no measurement** | put `__NO_SUCH_MARKER__` in a draft copy | ✅ |
| G18 | **a surviving placeholder** | made a *value* carry one: retyped the pause header on a clone's `main` as `## __LEFTOVER__ · claude-code · pause`, so `NEWESTPAUSE` substitutes a placeholder into the draft | ✅ `placeholders survive in the banner draft: ['LEFTOVER']` |
| G19 | banner does not open with its own head (`--write` only) | prepended a stray line to a draft copy | ✅ |

**The `ENTRYLINES` guard is real and correctly bounded.** It is `<= 40`, not `< 40`: at
exactly 40 lines `tail -40` starts *on* the header and the banner's claim would be false, and
the guard refuses that case. Correct.

**One degradation, not a guard failure.** If a file the fill reads unconditionally is absent
on `main`, `main_text` returns `None` and the fill dies with a Python `TypeError` traceback
instead of a `REFUSE:` line (driven: removed `session/HANDOFF_LOG.md` on a clone's `main`). It
still exits non-zero, and it is unreachable against the real `main`. Cosmetic; worth one
`if … is None: sys.exit("REFUSE: …")` if the file is ever touched again.

---

## §3 — DRIVING THE WINDOW

`LIBRATION_REPO=<my clone> LIBRATION_DRYRUN=1 SHA=2961a1f`, against fresh `--shared` clones,
one per case. The window has **30 distinct refusal conditions**. I drove **28**. **26 fired.
Two cannot fire.**

### F-1 (BLOCKING) — the happy path REFUSES, on a false positive, after mutating everything

Driven on the real banner, the real package and a clean clone at `2961a1f`, the window runs
all the way to the last check and then:

```
   banner present whole and wrap-safe: 1
REFUSE: the banner says ['it'] twice in a row -- the shape a duplication splice leaves
WINDOW rc=1
```

The offending text is:

> …with 8 entries recorded after **it. It** refused loudly when a checkpoint was absent…

Two ordinary consecutive sentences. `PY4` strips trailing punctuation and lowercases before
comparing adjacent tokens, so `it.` and `It` collapse to the same word and read as a splice.
**The guard has no sentence-boundary awareness.**

Two consequences, and the second is the worse one:

1. **The coordinator cannot land as drafted.** The fill's `--write` succeeds; the window then
   refuses. Nothing in the fill runs this check, so the defect is invisible until the window is
   already open on the founder's tree.
2. **It refuses a tree it has already rewritten.** At the moment of refusal the clone held:

   ```
    M START_HERE.md          M packages/spine/tests/test_session_tool.py
    M exchange/THE_HANDOFF.md  M session/HANDOFF_LOG.md
    M fix_plan.md             M tools/session.py
   ```

   All four package files copied, the log entry appended, the banner inserted. The banner file
   exists and is unchanged before the window opens — this check is a pure function of an input
   and belongs at the top, beside the placeholder check on line 38, not at line 191.

The same ordering flaw is in `PY2`: the log entry is **written to disk on line 149** and the
duplication and word-floor checks run on lines 150–158. A refusal there leaves a half-applied
landing too.

**Fix:** either exempt a token whose raw form ends in sentence punctuation (`.!?`), or compare
the raw tokens rather than the stripped ones, or reword the banner. Then move both duplication
checks ahead of the first write. To confirm nothing else is wrong I neutralised *only* this
sentence in a banner copy and re-drove: **the window then completes cleanly, rc=0**, 6 dirty
paths, `banner prose: no duplication splice (724 words, 0 repeated)`, and it prints `READY`.

### F-2 (BLOCKING) — `py_compile` is not a guard

Line 85–87:

```bash
python3 -m py_compile tools/session.py \
  && rm -rf tools/__pycache__ packages/spine/tests/__pycache__ \
  && echo "-- tools/session.py compiles"
```

Under `set -e`, a command that is **not the last in an `&&` list is exempt from the errexit
rule**. Proven minimally:

```
$ bash -c 'set -euo pipefail; false && echo "never"; echo "SCRIPT CONTINUED..."'
SCRIPT CONTINUED after the failed && chain
```

**Driven for real.** I staged a `tools/session.py` with a syntax error appended and ran the
window. It sailed straight through:

```
   overwrote tools/session.py                      <- the broken file is now in the tree
-- LOG_TYPES carries 'landing'; guard_path has 10 call sites
-- HANDOFF_LOG: one entry appended (367 words), type `landing`
-- banner inserted at the top of ## Now
=== read-back ===
   fix_plan: +69 -0  (removed must be 0)
   dirty paths: 6  (expected 6 = package + fix_plan + HANDOFF_LOG)
   banner present whole and wrap-safe: 1
```

The `-- tools/session.py compiles` line is simply **absent** and nothing notices. `PYCURE`
does not catch it — it regexes text, not syntax. All three read-back assertions passed over a
program that does not parse. The only reason the run exited non-zero was F-1's unrelated false
positive; **without F-1 this window would have printed `READY — gate with: …` over a broken
`tools/session.py`.**

**Fix:** `python3 -m py_compile tools/session.py || { echo "REFUSE: …"; exit 1; }`, then the
`rm -rf` and the echo as separate statements.

### F-3 (SERIOUS) — the banner-present check refuses nothing

Line 190 is an `echo`, not an assertion:

```bash
echo "   banner present whole and wrap-safe: $(sed -E 's/^[[:space:]]*> ?//' fix_plan.md | tr '\n' ' ' | grep -c '…')"
```

**Driven:** I replaced the sentinel phrase in the banner and its doored snapshot. The window
printed `banner present whole and wrap-safe: 0` **and kept going**. No refusal, and none
possible — `grep -c` returning 1 inside `$( )` inside an `echo` argument cannot trip `set -e`
or `pipefail`. Add `[ "$(…)" = 1 ] || { echo "REFUSE: …"; exit 1; }`.

**But the wrap-safety itself is correct, and I proved it.** The banner is wrapped into a
blockquote at 76 columns by `textwrap.wrap`. On the landed `fix_plan.md`:

| phrase | naive line-wise `grep -c` | the window's unwrapped check |
|---|---|---|
| `THE INSTRUMENT LEARNS THE LANDING TYPE` (the sentinel) | 1 | 1 |
| `THE WALL HOLDS AGAINST` (wraps 19→20) | **0** | **1** |
| `AND TWO DOCUMENTS SAY WHAT THEY MEANT` (wraps 20→21) | **0** | **1** |

The sentinel happens to land whole on line 19 today, so it is not itself a test of
wrap-safety — but the mechanism (`sed` strips `> `, `tr` joins on spaces) **is** wrap-safe, and
two phrases that genuinely wrap prove it. A naive grep would have missed both. One caveat:
after `tr` the file is a single line, so `grep -c` can only ever return 0 or 1 — a banner
inserted twice would still read as 1.

### F-4 (minor) — `PYSEAL` claims a check it did not run

`PYSEAL` reads `NEVER_OPEN` but **not `NEVER_OPEN_SUBSTR`** (`("DOSSIER", ".env")`). Driven: I
put a decoy `DOSSIER-decoy.md` in a package copy. `PYSEAL` printed

```
-- no sealed path (12 checked) and no never-open path in the package
```

— which is false for that package. The landing still refuses, one stage later, via the
allowed-set `case` (`REFUSE: DOSSIER-decoy.md is outside what this landing may touch`), so
nothing walled can actually land. The defect is that the window **asserts a check it did not
perform**. Add `NEVER_OPEN_SUBSTR` to the walls list on line 52–53.

`NEVER_OPEN`'s single-line regex (`^NEVER_OPEN = \((.*)\)$`, no `re.S`) is correct against
main today — line 115 is one line. It would silently degrade to `walls = []` if that
declaration is ever wrapped.

### The 26 that fired

| # | condition | how driven | fired |
|---|---|---|---|
| W1 | not on `main` | `checkout -b side` | ✅ |
| W2 | `HEAD != SHA` | `SHA=deadbee` | ✅ `HEAD 2961a1f != deadbee` |
| W3 | tree not clean | dropped an untracked file | ✅ |
| W4 | staged package dir absent | removed it | ✅ |
| W5 | banner not written | removed it | ✅ |
| W6 | land message not generated | removed it | ✅ |
| W7 | **doored snapshot missing** | removed it | ✅ |
| W8 | **banner ≠ doored snapshot** | appended a sentence to the banner only | ✅ |
| W9 | **placeholder in banner/msg** | restored `__TOTALPATHS__` in both copies | ✅ |
| W10 | `PYSEAL` cannot read `SEALED` | renamed the constant in the tree, committed | ✅ |
| W11 | **sealed path in the package** | staged `Dockerfile` | ✅ |
| W12 | **never-open path in the package** | staged `exchange/sealed-lane/decoy.md` (my decoy — the real lane was never opened) | ✅ |
| W13 | an allowed path missing from the tree | deleted `START_HERE.md`, committed | ✅ |
| W14 | **package file byte-identical to the tree** | copied the tree's `START_HERE.md` into the package | ✅ |
| W15 | **a fifth file in the package** | added `EXTRA.md` | ✅ `outside what this landing may touch` |
| W16 | fewer than 4 edits | removed one package file | ✅ `expected at least 4 edits; got 3` |
| W17 | `PYCURE` `LOG_TYPES` lacks `landing` | staged a reverted `LOG_TYPES` | ✅ |
| W18 | `PYCURE` `guard_path` < 2 call sites | renamed the calls, kept the def | ✅ |
| W19 | `START_HERE.md` still carries `tail -40` | re-inserted it | ✅ |
| W20 | `THE_HANDOFF.md` lacks `sealed-lane` | s/sealed-lane/sealedXlane/ | ✅ |
| W21 | **doubled word in the generated log entry** | injected `and and` into the `PY2` heredoc | ✅ `the generated log entry says ['and'] twice in a row` |
| W22 | **log entry below the word floor** | raised `FLOOR` to 400 against the real 367 | ✅ |
| W23 | `## Now` anchor count ≠ 1 | renamed the heading in the tree, committed | ✅ `anchor occurs 0 times, not once` |
| W24 | `fix_plan.md` deletions ≠ 0 | direct harness (see below) | ✅ |
| W25 | dirty ≠ expected | direct harness (see below) | ✅ |
| W26 | banner duplication splice | fires — see F-1 | ✅ (falsely) |

W24 and W25 are read-back assertions over a code path that is **additive by construction** —
the banner insert is `s[:i] + block + s[i:]` and the log write is `s + entry`, so nothing in
the window can delete a `fix_plan.md` line or create a seventh dirty path. They guard a
*concurrent* hand. I extracted the read-back stanza verbatim into `/tmp/sd775/w/readback.sh`
and drove it against three copies of the landed tree: one line deleted from `fix_plan.md` →
`REFUSE: this landing deleted 1 line(s) … it is APPEND-ONLY`; one stray untracked file →
`REFUSE: dirty paths 7 != expected 6`; control → both assertions held. **Both fire.**

**Not driven (2):** the open-pull-request check (line 27) is skipped by `LIBRATION_DRYRUN=1`
by design and needs a real `gh` against `librationhq/platform`; and `PY2`'s "could not measure
HEAD" is unreachable behind the earlier `git branch --show-current` / `rev-parse` checks.

---

## §4 — THE LOG ENTRY AND ITS FLOOR

**The floor is vacuous.** The generated entry is **367 words**. `FLOOR = 250`.

- **117 words of headroom — 47% above the bar.**
- The entry is a **static f-string**: the only substitutions are one timestamp token and the
  same 7-hex sha twice. **The count is 367 on every run, forever**, until someone edits the
  literal. So the floor cannot fire on any input the window will ever see; it can only fire if
  a future hand deletes a third of the prose.
- **The right value is 360.** That is just under the real 367 — it leaves room for a word or
  two of honest editing and refuses a gutting. (Even better: assert the exact 367 and force
  whoever edits the entry to update the number deliberately. A floor 32% below the only value
  the expression can produce is not a check.)

Everything else about the entry is correct, and I verified each on the landed clone:

- **Type is `landing`** — the header reads `## 2026-09-10T21:10:06+0530 · claude-code ·
  landing`. Apt: this is the landing that teaches `LOG_TYPES` that word, and the entry is the
  first one the instrument could name.
- **Real commit sha** — `- **commit** \`2961a1f\``, taken by `git rev-parse --short HEAD` in
  the target repo at write time, and cross-checked against the clone's actual HEAD. The
  `- **tree** \`clean at 2961a1f …\`` line carries the same sha.
- **Append-only** — `git diff --numstat -- session/HANDOFF_LOG.md` = **`34  0`**. Zero
  deletions. The write is `s + entry` with a trailing-newline normalisation, so the original
  bytes are preserved by construction. (Note: unlike `fix_plan.md`, the log's `-0` is never
  *asserted* in the read-back. Cheap to add.)
- **The duplication-splice guard works** — I injected `and and` into the entry's own prose and
  it refused: `REFUSE: the generated log entry says ['and'] twice in a row`. Note the entry's
  real prose survives the same tokenizer that F-1 trips over on the banner, so the guard is
  correctly calibrated for *this* text and merely unlucky on the banner's.
- **Ordering caveat:** as noted in F-1, the entry is written to disk *before* the duplication
  and floor checks run.

---

## §5 — THE READ-BACK AND THE DIRTY COUNT

**`EXPECTED_DIRTY = n + 2` is right, and I measured it.** With `n = 4` the window expects 6.
On the completed run the tree held exactly six modified paths — the four package files,
`fix_plan.md` and `session/HANDOFF_LOG.md` — and the read-back printed
`dirty paths: 6  (expected 6 = package + fix_plan + HANDOFF_LOG)`. This agrees with the fill's
independently-derived `TOTALPATHS = 6` and with the banner's "**6 paths in all.**"

**No stray paths are left behind.** `py_compile`'s `__pycache__` is removed inside the `&&`
chain, and `python3 tools/session.py verify` on line 201 — which runs *after* the dirty count —
creates none: the post-run tree was still exactly 6 paths with `find … -name __pycache__`
empty. `session/STATE.toml` is untouched.

**The banner-present check is wrap-safe but toothless** — see F-3 for both halves, with the
measurements.

**One informational line worth not misreading.** Line 201 prints, on my clone,
`62 of 64 checks hold; 2 FAILED`. Both failures are **artifacts of running in a clone, not of
the cure**: (1) `campaign.repo names <the founder's checkout> … and is NOT the repository being
verified`, and (2) `in_flight.status = "none" but … the tree is dirty` — which is precisely
what the window just made true. A pristine clone at the same sha shows `63 of 64 … 1 FAILED`
with only the first. Neither is caused by the package.

---

## §6 — THE DRAFTS

### F-5 (SERIOUS) — "seven defects … these five … the other two are his" does not sum

Both drafts say, in the same words:

> …and returned **seven defects**. These are the **five** that touch no sealed path and collide
> with no ruling of his. The **other two** are his — the boot ritual that routes a cold hand out
> of the repository, and the role that no code enforces.

Against the campaign's own evidence the partition fails three ways.

`build/verify/MATRIX.md` § "THE FINDINGS, classified" numbers **seven DEFECTS**:

| # | defect | cured here? |
|---|---|---|
| 1 | `verify --selftest` exits 0 over a red tree | ✅ |
| 2 | `--state` reads through the never-open wall | ✅ |
| 3 | a manifested prefix under the cap inlines the bytes it excluded | ❌ **not cured, not his** |
| 4 | `sealed-lane` absent from `THE_HANDOFF`'s wall list | ✅ |
| 5 | `START_HERE.md`'s `tail -40` | ✅ |
| 6 | the gstack preflight | ❌ **not cured** |
| 7 | one clock record wrong with a consequence | ❌ **not cured, not his** |

So this landing cures **four** of the seven, not five. The **fifth** cure — the stale
checkpoint and `LOG_TYPES` — is not among the seven at all: `MATRIX.md` classifies it
separately, under "THE CONTINUITY QUESTION, ADJUDICATED", as **"THE UNCOVERED RISK, WHICH IS
REAL AND UNDISCLOSED"**.

And "the other two are his" names two items that `MATRIX.md` lists under **FORKS**, not
defects — and there are **four** forks (report-only, the two boot paths, the gstack
dependency, the emergency lexicon), of which `READINESS.md` puts **three** to the founder.

The banner then contradicts itself two paragraphs later: "It does not touch … the boot ritual
or **the gstack preflight**" — naming defect 6 as untouched, which the partition had just
implied was either cured or his.

This is the campaign's own named defect: *a headline that must enumerate its members*. **The
"five" itself is well-sourced** — `build/verify/READINESS.md` item 5 names exactly these five
("the selftest that passes over red, the `--state` wall bypass, the stale-checkpoint
selection, `START_HERE`'s `tail -40`, and the missing `sealed-lane` line in §2.2"). It is the
arithmetic wrapped around them that is wrong.

**Suggested repair, which asserts only what the evidence carries:** *"…and returned seven
defects and four forks. This lands the five findings that touch no sealed path and collide
with no ruling of his — four of the seven defects, plus the undisclosed stale-checkpoint risk
the matrix records separately. Three defects are not fixed here (the manifested prefix, the
gstack preflight, one clock record), and the two forks nearest this work are his: the boot
ritual … and the role that no code enforces."*

### F-6 (SERIOUS, land message only) — an elided quotation presented as verbatim

The program prints **two separate lines** (`tools/session.py` on main, 2674–2675):

```
WHERE THE PEN WENT DOWN — the newest `pause` entry in <path>, verbatim.
This is the one thing in this program nobody can re-derive from the tree.
```

The **banner** quotes it honestly, with an ellipsis marking the elision:

> *"WHERE THE PEN WENT DOWN **…** the one thing in this program nobody can re-derive from the tree"*

The **land message** replaces that ellipsis with an **em dash**:

> "WHERE THE PEN WENT DOWN **—** the one thing in this program nobody can re-derive from the tree"

An em dash is not an elision mark. The land message therefore presents as one continuous
printed string a splice of two lines with "the newest `pause` entry in …, verbatim. / This is"
silently removed — and the real em dash in the source is followed by entirely different words.
**Restore the `…`.**

### F-7 (minor, land message only) — the wrong two are called forks

> "The self-source hole, the report-only role, the boot ritual and the gstack preflight are
> untouched; **the first two are the founder's forks.**"

The first two are *the self-source hole* and *the report-only role*. `MATRIX.md` lists the
self-source hole under **DISCLOSED LIMITS** ("named unsolved in `door.yml`'s own header"), not
under FORKS. The two that are forks are **the report-only role and the boot ritual** — the
second and third. The banner's own wording avoids this trap.

### F-8 (minor) — the four `SHA_*` markers are measured and thrown away

The fill computes a sha256 prefix of each staged file and prints
`-- measured but unused in either draft: ['MAINSHA', 'SHA_EXCHANGE_THE_HANDOFF_MD',
'SHA_PACKAGES_SPINE_TESTS_TEST_SESSION_TOOL_PY', 'SHA_START_HERE_MD', 'SHA_TOOLS_SESSION_PY']`.
The doored snapshot binds the **banner** bytes between the door and the window; **nothing binds
the package bytes.** A door that reads `build/cure/pkg/` now has no mechanism to prove the
window copied the same bytes later. Either put the four shas in the banner (they are already
measured) or drop them. `MAINSHA` is genuinely redundant — `SHA=` in the window's environment
carries it.

### F-9 (cosmetic) — the land message is not re-wrapped

The fill re-wraps the banner (paragraph-joining in the `--write` block) but substitutes the
land message's markers into a hand-wrapped file. The result: **subject line 169 characters**,
body line 8 at **167**, and eight more between 80 and 96. Git will take it; a `git log --oneline`
will not read well. Wrap the land message the way the banner is wrapped, or shorten the
subject.

### The mechanical checks, all clean

- **Strip rule — PASS.** No sentence in either draft is about drafts, about doors' refusals as
  process, or about the coordinator's own conduct. `grep -inE 'draft|door|refus|coordinat|maker|this hand|I (found|drove|ran|wrote)'`
  over both rendered files returns only sentences about the *instrument's* refusals ("It
  refused loudly when a checkpoint was absent"), which are findings, not process.
- **The two retired claim strings — PASS.** Extracted programmatically from
  `packages/spine/tests/test_corpus.py` (the `A40-RETIRED-CLAIM` sentinels) and counted without
  printing. **Both are 0 occurrences in both drafts, raw and unwrapped.**
- **Ten-digit ids — PASS.** No digit run of 8 or more appears anywhere in either rendered file.
- **Every disclaimer verified.** The cross-machine gap: the diff touches no commit path, and
  `fix_plan.md` does carry *"Across machines a resume is exact only as of the last landing: a
  pause writes into the working tree and is deliberately not committed on its own"* — the
  banner's clause is accurate. The self-source hole, the report-only role, the boot ritual and
  the gstack preflight: none is touched by any of the ten hunks, which I read in full.
  Cursor/Windsurf/cloud: `READINESS.md`'s harness table marks Cursor and Windsurf **NOT
  VERIFIED** ("neither application was ever driven") and every cloud harness **NOT VERIFIED**
  — the disclaimer matches its source exactly.
- **Every quoted string checked against its source.** `session/harness/bare-terminal.md` **does**
  carry *"A check that cannot fail is not a check"* — trap 6, **wrapped across lines 132–133**,
  which a line-wise grep misses (my own first grep did; I re-read it joined). Attribution
  correct. `exchange/RULINGS_2026-09-08.md` ruling 6 **does** read *"RULED: HIS, IN THE §2.2
  SENSE. NAME IT, NEVER OPEN IT."*
- **Every mechanism claim checked in the staged bytes.** "exits 2 naming §2.2, with no content
  printed" — `guard_path` raises `RuntimeError("REFUSED: … (§2.2)")`, the new call sits *before*
  `World()` is constructed, and `except RuntimeError` prints only the message and returns 2. ✅
  "states the staleness above the entry … how many entries followed, of what type, and how long
  ago" — all three are in the prepended `STALE —` block via `entry_kinds()` and `hours_since()`. ✅
  "Which entry it selects is deliberately unchanged" — still the newest `pause`. ✅ "Both
  falsifications still run and the broken-instrument exit is untouched" — the `return 2` path is
  above and unmodified; only `return 0` became `return 0 if real_bad == 0 else 1`. ✅ "nothing
  else in it reworded or reordered" — the `THE_HANDOFF.md` diff is `+4 −0`, one bullet inserted
  in the list's own form. ✅

---

## WHAT MUST CHANGE BEFORE THE WINDOW OPENS

1. **F-1** — the banner's `it. It` trips the window's own duplication guard. Reword the banner
   or teach `PY4` about sentence boundaries. **The landing cannot complete as it stands.**
2. **F-2** — make `py_compile` refuse. It currently does not.
3. **F-5** — the "seven defects = five + two" partition, in both drafts.
4. **F-6** — restore the ellipsis in the land message's quotation.
5. **F-3** — make the banner-present check assert rather than echo.
6. **F-7** — "the first two are the founder's forks" names the wrong two.
7. Move both duplication checks (banner and log entry) ahead of the first write.
8. Raise `FLOOR` from 250 to 360, or assert 367.
9. **F-4** — add `NEVER_OPEN_SUBSTR` to `PYSEAL`, so its printed claim is true.
10. **N-3** — re-run the fill immediately before the window, or the banner's date and the log
    entry's stamp will disagree across midnight IST.

---

## ACCOUNTING

- **Guards falsified: 47 driven** (19 in the fill, 28 in the window). **45 fired correctly.**
  **2 cannot fire** — `py_compile` (F-2) and the banner-present check (F-3). One additional
  window check, `PY4`, fires *incorrectly* on the real banner (F-1). Two window conditions were
  not driveable (the dry-run PR check; `PY2`'s unreachable HEAD check). One fill path degrades
  to a traceback instead of a `REFUSE:` line.
- **Log entry: 367 words against a floor of 250** — 47% headroom, and the count is constant
  because the entry is a static literal. The floor is vacuous. **360 is the right value.**
- **Markers: 28 measured, 28 correct in value, 28 correct in description.** No third wrong
  marker beyond the two the coordinator already fixed. Three nits (N-1, N-2, N-3) and one
  cross-tool inconsistency: the window's line 97 prints `guard_path has 10 call sites` — the
  raw occurrence count, definition included — while the banner correctly says **9**. That is
  the exact bug the coordinator fixed in the fill, still standing in the window.
- **The founder's checkout:** `git status --porcelain --untracked-files=all` → **0 lines**,
  `HEAD` → **`2961a1f`**, branch → **`main`**. Untouched. All work in `/tmp/sd775/`.
  `cold-clone`, `awkward-clone` and `verify-clone` were never touched. No `__pycache__` under
  `build/` is mine — the two under `build/arch/` are dated Sep 5 and Sep 6. `build/banner-cure.txt`
  and `build/banner-cure-as-doored.txt` were deliberately **not** created.

SCRIPTS REFUSED

---

## ROUND 2 — THE DELTA ROUND

**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`. **Effort:** maximum.
**Date:** 2026-09-10. **Worker id:** `SPINE_TEST_WORKER=777` (mine alone; no container was
started). **Scratch:** `/tmp/sd777/` — a `--no-hardlinks` clone of the founder's checkout, a
mirror of `build/` under `/tmp/sd777/W/`, and 20-odd per-case `--shared` clones.

**What actually changed, and how I know.** `build/fill-banner-cure.py` has mtime **20:59:07**,
which is *before* round 1's report (21:19:13) — **the fill was not touched in the cure round.**
Its output is byte-for-byte what I verified in round 1: 28 markers, all values unchanged. Only
`free-tree-window-cure.sh` (21:21:29), `banner-cure-draft.md` (21:21:59) and
`land-msg-cure-draft.txt` (21:22:15) were edited. All six declared cures are in the window.

**"Nothing else changed" — the structural proof.** The window now carries **30 `REFUSE` strings**
in 227 lines. Round 1 counted **30 distinct refusal conditions**, of which 28 had a `REFUSE`
string and **2 were toothless** (`py_compile`, the banner-present echo). The two cures turned
exactly those two into real refusals. **30 conditions before, 30 after; two gained a string; none
was added, removed or renumbered.** I then re-drove five round-1 guards chosen to straddle the
edited regions — sealed path in the package, byte-identical package file, surviving placeholder,
banner-drifted-from-doored, `## Now` anchor — and **all five still fire** with their round-1
messages. No regression.

**Method.** For the fill I rebuilt `/tmp/sd777/g/fill.py` — the real script with only its seven
path constants read from the environment — and **proved its stdout and stderr byte-identical to
the real fill** before using it. Rendering with `X_REPO` pointed at my clone gives markers
identical to rendering against the founder's checkout. For the window I used a copy whose **only**
difference from the original is line 11 (`W=`), verified by `diff`. `build/banner-cure.txt`,
`build/banner-cure-as-doored.txt` and `build/land-msg-cure.txt` were **not** created — the doored
snapshot the happy path needs lives at `/tmp/sd777/W/build/`, and the real `build/` is confirmed
free of all three at the foot of this report.

---

## THE ROUND-2 VERDICT IN ONE PARAGRAPH

**All six declared cures are real, and I drove every one of them rather than reading them.** The
window **now completes the happy path — `rc=0`, 6 dirty paths, `fix_plan.md` deletions 0, the
banner present — reproduced on three independent fresh clones.** The `it. It` false positive that
blocked round 1 is gone and the sentence that caused it is still in the banner, untouched. Two of
the three rewritten draft claims are now true and verified against their sources; **the third is
still wrong**: the banner asserts "**the two questions that are his to rule**" where the
campaign's own `READINESS.md` names **three** and asks for "*your rulings on the three decisions
above*". And driving found **a third dead guard** — `PYSEAL`'s never-open check silently becomes
vacuous, while still printing the claim it did not check — plus one ordering flaw round 1 named
that was fixed on one side and left standing on the other.

---

## §7 — THE SIX CURES, EACH DRIVEN

| # | declared cure | verdict |
|---|---|---|
| 1 | `py_compile` is now a guard | ✅ **confirmed** — with a caveat on "the tree is NOT rewritten" |
| 2 | banner-present is an assertion | ✅ **confirmed**, and `\|\| true` masks nothing |
| 3 | duplication guard knows sentence boundaries | ✅ **confirmed both ways, both guards** |
| 4 | `PY2` checks before it writes | ✅ **confirmed** — the log is byte-identical after every refusal |
| 5 | `FLOOR` 250 → 360 | ✅ **confirmed**, and 367 independently re-measured |
| 6 | the window prints 9, not 10 | ✅ **confirmed** — window, fill and both rendered drafts agree |

### C-1 — `py_compile` refuses now. It did not before.

Line 88 is `python3 -m py_compile tools/session.py || { echo "REFUSE: …"; exit 1; }`, with the
`rm -rf` (89) and the echo (90) on their own lines. **I re-drove the round-1 attack**: appended
`this is not python(((` to the staged `tools/session.py` and opened the window. Round 1 sailed
through to every read-back assertion. Round 2:

```
   overwrote packages/spine/tests/test_session_tool.py
-- package: 4 file(s) copied (all edits)
  File "tools/session.py", line 2974
SyntaxError: '(' was never closed
REFUSE: the staged tools/session.py does not compile
WINDOW rc=1
```

**One correction to the cure's own claim.** "The tree is NOT rewritten" is not true as written.
The copy loop is lines 68–79 and the compile check is line 88, so at the moment of refusal the
tree held **4 modified paths** — the whole package, the broken `session.py` among them. What is
true, and is the part that matters: `session/HANDOFF_LOG.md` and `fix_plan.md` are **untouched**
(`git diff --numstat` on both is empty), the banner is never inserted, and the run never reaches
`READY`. State the cure that way. No `__pycache__` is left behind in either outcome — line 89
removes it on the passing path, and a file that does not parse never produces one.

### C-2 — the banner-present check asserts, and its `|| true` masks nothing.

Lines 207–209 capture into `present=` and assert `[ "$present" -ge 1 ]`. **Driven:** I replaced
the sentinel phrase in both the banner and its doored snapshot (so `cmp` passes and the run
reaches the assertion). Round 1 printed `0` and carried on to `READY`. Round 2:

```
   banner present whole and wrap-safe: 0
REFUSE: the banner's sentinel is absent from fix_plan.md after insertion
```

**The `|| true` cannot mask a real grep failure**, and I drove both branches rather than reasoning
about them:

| what happens to grep | `present` becomes | result |
|---|---|---|
| no match (exit 1) | `0` (grep prints it) | `[ 0 -ge 1 ]` false → **REFUSE** |
| a real failure (nothing on stdout) | `""` | `[: : integer expression expected`, rc 2 → `\|\|` fires → **REFUSE** |
| match | `1` | passes |

So `|| true` swallows only the *pipeline's* status; the value the assertion reads still carries
the outcome, and the empty case fails the `[` itself. Nothing is masked.

**The wrap-safe mechanism still works**, re-proved on the landed `fix_plan.md` rather than assumed:

| phrase | naive line-wise `grep -c` | the window's unwrapped check |
|---|---|---|
| `THE INSTRUMENT LEARNS THE LANDING TYPE` (the sentinel) | 1 | 1 |
| `THE WALL HOLDS AGAINST` (wraps line 19→20) | **0** | **1** |
| `AND TWO DOCUMENTS SAY WHAT THEY MEANT` (wraps 20→21) | **0** | **1** |

The round-1 caveat is unchanged and is not a regression: after `tr` the file is one line, so
`grep -c` can only return 0 or 1, and a banner inserted **twice** would still read as 1. `-ge 1`
now says only "present at least once", which is what the check claims.

### C-3 — the duplication guard fires on a splice and is silent on a boundary.

The `pairs` construction records, per token, whether it ends a sentence or clause
(`.!?:;` after stripping trailing `*_`"')]}`), and flags a repeat only where the **first** token
of the pair does not. `PY2`'s and `PY4`'s blocks are **code-identical** (I stripped comments and
compared; only `PY2` carries the explanatory comment).

**Silent where it must be silent** — and note the sentence that broke round 1 is still in the
banner, unedited. `after it. It refused loudly` is present in the rendered banner (I located it
with a boundary-repeat regex), and the window now prints
`banner prose: no duplication splice (749 words, 0 repeated)`.

| case | how driven | result |
|---|---|---|
| `it. It` — a full stop | the **real** banner, unmodified | ✅ silent, rc=0 |
| `untouched; untouched` — a `;` clause boundary | injected into the banner | ✅ silent, rc=0 |
| `banner: banner` — a `:` clause boundary | injected into the banner | ✅ silent, rc=0 |

**Fires where it must fire** — injected into the entry template and the banner themselves, not
into a test string:

| case | site | result |
|---|---|---|
| `and and` in the `PY2` heredoc's own prose | `PY2` | ✅ `REFUSE: the generated log entry says ['and'] twice in a row` |
| `the the` in the `PY2` heredoc's own prose | `PY2` | ✅ `REFUSE: the generated log entry says ['the'] twice in a row` |
| `and and` in the rendered banner | `PY4` | ✅ `REFUSE: the banner says ['and'] twice in a row -- the shape a duplication splice leaves` |
| `the the` in the rendered banner | `PY4` | ✅ `REFUSE: the banner says ['the'] twice in a row …` |

**The guard can fire. It is a guard.** Two limits, neither a regression: a comma is *not* a
boundary, so `…followed it, it refused…` would still be refused (correctly — that is a splice
shape); and a duplicated whole *sentence* has no adjacent repeated pair at its seam and was
invisible to the round-1 guard too.

### C-4 — `PY2` checks before it writes.

Lines 155–171 run the flattening, the duplication check and the floor; the write is line 174.
**Driven on five separate refusals** — `and and`, `the the`, a 359-word entry, a 231-word entry,
and the floor boundary — and in **every one** `shasum -a 256 session/HANDOFF_LOG.md` is
**identical before and after**, with `git diff --numstat -- session/HANDOFF_LOG.md fix_plan.md`
empty. The refusal leaves 4 dirty paths (the package, copied earlier), not 6.

### C-5 — the floor is 360, the entry is 367, and I measured both.

**367 confirmed twice, independently.** I reconstructed the `entry` literal out of the `PY2`
heredoc, decoded its escapes and substituted each `%s` with a single whitespace-free token (which
is what a timestamp and a 7-hex sha are): **367 words**. The window itself prints
`HANDOFF_LOG: one entry appended (367 words)`. Two derivations, one number.

**Is 360 right? I drove the exact boundary.** The guard is `n < FLOOR`, so 360 is the last
passing value:

| entry | how | result |
|---|---|---|
| 367 (real) | the happy path | ✅ passes |
| 360 (−7 words) | shortened the last sentence of the final bullet | ✅ **passes** — 7 words of honest editing survive |
| 359 (−8 words) | one word further | ✅ `REFUSE: the generated log entry is 359 words; well-formed is at least 360` |
| 231 (11 literal lines of the `what was done` bullet deleted) | a real gutting | ✅ `REFUSE: … is 231 words; well-formed is at least 360` |

**360 is right.** It refuses a materially shortened entry, it passes the real one, and the comment
beside it carries the measurement and says to re-measure if the template changes. Round 1's
objection — a floor 32% below the only value the expression can produce — is answered. The one
thing a floor cannot do is catch text that is *added*; that is the duplication guard's job, and
C-3 shows it works.

### C-6 — the window and the fill now agree, and both say 9.

`PYCURE` line 100 is `src.count("guard_path(") - len(re.findall(r"^\s*def guard_path\(", src, re.M))`.
Four independent readings agree:

| source | says |
|---|---|
| the window, happy path | `-- LOG_TYPES carries 'landing'; guard_path has 9 call sites` |
| the fill, `GUARDCALLS` | `9` |
| the rendered banner | `9 call sites now` |
| the rendered land message | `(9 call sites)` |

Round 1 verified the underlying fact directly — 10 occurrences of `guard_path(` in the staged
file, one of them the `def`, and all nine remaining are real calls, none in a string or comment.
The window no longer contradicts the banner.

---

## §8 — THE HAPPY PATH, END TO END

`LIBRATION_REPO=<clone> LIBRATION_DRYRUN=1 SHA=2961a1f`, against a `--no-hardlinks` clone of the
founder's checkout at `2961a1f`, with the banner and land message rendered by
`fill-banner-cure.py --write` into my scratch and a doored snapshot made there. **Reproduced on
three separate fresh clones, `rc=0` each time.**

```
-- no sealed path (12 checked) and no never-open path in the package
-- package: 4 file(s) copied (all edits)
-- tools/session.py compiles
-- LOG_TYPES carries 'landing'; guard_path has 9 call sites
-- START_HERE no longer carries tail -40; THE_HANDOFF names the sealed lane
-- HANDOFF_LOG: one entry appended (367 words), type `landing`
-- banner inserted at the top of ## Now
=== read-back ===
   fix_plan: +72 -0  (removed must be 0)
   dirty paths: 6  (expected 6 = package + fix_plan + HANDOFF_LOG)
   banner present whole and wrap-safe: 1
   banner prose: no duplication splice (749 words, 0 repeated)
READY — gate with: …
WINDOW rc=0
```

| what was asked | measured |
|---|---|
| `rc=0` | ✅ **0**, three times |
| 6 dirty paths | ✅ **6** — `START_HERE.md`, `exchange/THE_HANDOFF.md`, `fix_plan.md`, `packages/spine/tests/test_session_tool.py`, `session/HANDOFF_LOG.md`, `tools/session.py` |
| `fix_plan.md` deletions 0 | ✅ **`72 0`** |
| the banner present | ✅ **1**, whole and wrap-safe |

`session/HANDOFF_LOG.md` is `34 0` — append-only, zero deletions. No `__pycache__` anywhere in
the landed tree. `session/STATE.toml` untouched. The informational
`62 of 64 checks hold; 2 FAILED` line is the same clone artifact round 1 characterised (the
`campaign.repo` row and `in_flight.status`), not a consequence of the cure.

---

## §9 — LOOKING AGAIN, WIDER

I scanned every check in both scripts for the four shapes: a check whose failure cannot stop the
run, a `$(…)` whose non-zero exit is swallowed, a `grep` used as an assertion without a test, and
a refusal that fires after a write. **The window contains only two `|| true`** — line 207, driven
above and masking nothing, and line 224, which the line above it declares informational. **No bare
`grep` is used as an assertion any more.** The only two remaining `&&` lists (73, 105) are the
*opposite* shape from round 1's F-2: their guard fires when the first command **succeeds**, which
`set -e` does not exempt. Both were driven in round 1 and both fire.

### F-10 (SERIOUS) — the third dead guard: `PYSEAL`'s never-open check can go silent

Lines 48–53 read two constants out of `tools/session.py`, and they are **asymmetric**:

```python
m = re.search(r'^SEALED = \[(.*?)^\]$', src, re.M | re.S)
if not m:
    sys.exit("REFUSE: could not read SEALED from tools/session.py")   # <- refuses
n = re.search(r'^NEVER_OPEN = \((.*)\)$', src, re.M)
walls = re.findall(r'"([^"]+)"', n.group(1)) if n else []             # <- defaults to nothing
```

`SEALED`'s regex failing is a refusal. **`NEVER_OPEN`'s regex failing is an empty wall list** — and
line 63 then prints `-- no sealed path (%d checked) and no never-open path in the package`
regardless. The regex has no `re.S` and is anchored `^…$`, so it matches only while the
declaration is one line. **Driven, not read:**

| case | `NEVER_OPEN` on the tree | package contains a decoy under a walled prefix | result |
|---|---|---|---|
| control | one line, as on `main` | yes | ✅ `REFUSE: the package touches never-open path(s): ['sheets/decoy.md']` |
| wrapped | reformatted across three lines — **still compiles, identical at run time** | yes | ❌ `-- no sealed path (12 checked) and no never-open path in the package`, **no refusal** |

The decoy was a file I created in my own scratch package; the real walled paths were never opened.
The landing still stops one stage later at the allowed-set `case`
(`REFUSE: sheets/decoy.md is outside what this landing may touch`), so nothing walled can land —
but **the window prints a check it did not perform**, and a check whose failure cannot stop the run
is the shape this campaign refuses. One line fixes it:
`if not n: sys.exit("REFUSE: could not read NEVER_OPEN from tools/session.py")`.

This compounds round 1's **F-4, which is unfixed**: `PYSEAL` still never reads `NEVER_OPEN_SUBSTR`
(`("DOSSIER", ".env")`), so those two are outside the wall check entirely while the same line
claims otherwise.

### F-11 (SERIOUS) — the ordering flaw was fixed on one side and left on the other

Round 1's recommendation 7 was "move **both** duplication checks (banner and log entry) ahead of
the first write." `PY2`'s moved (C-4). **`PY4`'s did not.** It is still at line 210, in the
read-back, after the package is copied, the log entry appended and the banner inserted — and the
banner is a **pure function of an input that exists and is unchanged before the window opens**.
Driven: with a splice injected into the banner, the window refuses **with the entire landing
applied**:

```
dirty = 6      fix_plan.md  +72 -0      session/HANDOFF_LOG.md  +34 -0
REFUSE: the banner says ['and'] twice in a row …
```

The comment the coordinator wrote above `PY2` states the principle exactly — *"a refusal that
leaves the tree changed is not a refusal"* — and `PY4` is the case it does not apply to. Both
`PY4` and the `sed | tr | grep` presence check read only `$BANNER` and belong beside the
placeholder check at line 38. This is latent for *this* landing (the real banner is clean, driven
above), so it is not blocking; it is the same defect one file away.

### The two soft spots, named and not counted as findings

- Line 23 is `[ -z "$(git status --porcelain --untracked-files=all)" ]`. A git that *fails* prints
  nothing, so a failure reads as **clean**. Lines 21–22 already exercised git successfully, so this
  is unreachable in practice. Every other command substitution used as a test word (21, 22, 27,
  106, 200, 203) fails **safe** — I checked each: an empty capture makes the comparison false and
  the refusal fire.
- Line 38's `if grep -qE …; then` reads a grep *error* (exit 2) as "no placeholder survives",
  because `-q`'s 1 and 2 are indistinguishable to `if`. Both files were `test -f`'d two lines
  earlier.

---

## §10 — THE THREE REWRITTEN DRAFT CLAIMS

### The partition — **repaired**, but it left a new numeral behind (F-12)

`build/verify/MATRIX.md` § "THE FINDINGS, classified" numbers **seven DEFECTS**. This landing cures
**1, 2, 4, 5**; **3** (the manifested prefix), **6** (the gstack preflight) and **7** (the clock
record) are not cured. The stale checkpoint is **not** in that list — `MATRIX.md` carries it under
"THE CONTINUITY QUESTION, ADJUDICATED" as **"THE UNCOVERED RISK, WHICH IS REAL AND UNDISCLOSED."**

Both drafts now avoid a total, and **both are true**:

> banner: *"…the **four defects named below**, and the stale checkpoint its continuity finding
> named separately."*
> land message: *"…**four of the defects it returned**, and the stale checkpoint its continuity
> finding named separately."*

The four defects named below map cleanly: **THE WALL** = defect 2, **A CHECK THAT COULD NOT FAIL**
= defect 1, **TWO DOCUMENTS** = defects 5 and 4. **THE CHECKPOINT** is the fifth cure and is the
separately-classified continuity finding, exactly as the sentence says. The heading **WHY THESE
FIVE** is therefore consistent, and matches `READINESS.md` item 5's own list of five. The round-1
arithmetic error is gone.

**The round-1 self-contradiction is also gone.** "Everything else it found is left alone here …
**including** the two questions that are his to rule" is non-exhaustive, so naming the gstack
preflight as untouched two paragraphs later no longer contradicts it.

**But the sentence introduced a new count, and the campaign's own evidence refuses it.**

> banner: *"…including **the two questions that are his to rule**, the boot ritual that routes a
> cold hand out of the repository and the role that no code enforces."*

`build/verify/READINESS.md` § **"The three things you should decide"** names **three**:
1. the two boot paths, 2. **gstack**, 3. report-only. And "What I need from you, in order" item 4
is *"**Your rulings** on the three decisions above."* `MATRIX.md`'s FORKS section carries the same
three as open (its fourth, the emergency lexicon, is "already ruled Q11 (B)"). **There are three
questions that are his to rule, not two** — and the third is the gstack preflight, which this same
banner names 40 lines later among the things it does not touch, without saying it is his.

This is round 1's F-5 in a smaller sentence: a definite numeral the campaign's own readiness
document contradicts. The land message got the fix right and the banner did not — the land message
uses no count at all (*"The report-only role and the boot ritual are the founder's to rule"*),
which is a true statement that omits gstack rather than a false one that excludes it. **The banner
should do the same**: drop "the two questions that are his to rule" for "questions that are his to
rule", or name all three.

### The forks sentence — **repaired and verified**

> land message: *"The self-source hole, the report-only role, the boot ritual and the gstack
> preflight are untouched. The report-only role and the boot ritual are the founder's to rule; the
> self-source hole is a limit `door.yml` discloses in its own header."*

Checked against both sources:

| claim | source | verdict |
|---|---|---|
| report-only is his | `MATRIX.md` FORKS: *"Report-only is enforced by nothing … changing it from covenant to mechanism is your call"*; `READINESS.md` decision 3 | ✅ |
| the boot ritual is his | `MATRIX.md` FORKS: *"The two boot paths … `AGENTS.md` is sealed, so I may not touch it"*; `READINESS.md` decision 1 | ✅ |
| the self-source hole is a limit `door.yml` discloses in its own header | `MATRIX.md` DISCLOSED LIMITS: *"The self-source hole, named unsolved in `door.yml`'s own header"* — and `.github/workflows/door.yml` line 39, inside its header comment, reads *"THE SELF-SOURCE HOLE IS UNCHANGED IN CLASS"* and spends 15 lines on what it does not defend against | ✅ |

Round 1's F-7 is fully cured. The sentence no longer calls the self-source hole a fork, it does not
miscount, and it leaves the gstack preflight unclassified rather than misclassified.

### The elided quotation — **repaired, and the elision is honest**

The source is two consecutive `print()` calls, `tools/session.py` on `main`, lines 2674–2675:

```
WHERE THE PEN WENT DOWN — the newest `pause` entry in %s, verbatim.
This is the one thing in this program nobody can re-derive from the tree.
```

The land message now reads:

> *"WHERE THE PEN WENT DOWN **...** the one thing in this program nobody can re-derive from the
> tree" — the ellipsis is an elision, not the source's own punctuation —*

**Honest, and I checked every part.** "WHERE THE PEN WENT DOWN" is verbatim; the elided span is
"— the newest `pause` entry in %s, verbatim. / This is"; "the one thing in this program nobody can
re-derive from the tree" is verbatim to the closing period. The round-1 defect — an **em dash**
standing where an elision mark belonged, in a source whose real em dash is followed by entirely
different words — is gone: **there is no em dash inside the quotation marks any more**, the two
that remain are parenthetical punctuation outside them, and the in-line clause states the elision
rather than leaving it to convention. The banner's version (`…`) is unchanged and was already
honest in round 1. **`exchange/THE_HANDOFF.md` line 2179 elides the same span in the canon's own
voice** — *"WHERE THE PEN WENT DOWN … This is the one thing in this program nobody can re-derive
from the tree"* — so both drafts are eliding where the canon elides, the land message one clause
deeper and saying so.

### The mechanical checks, re-run on the rendered files — all clean

- **Strip rule — PASS.** `grep -inE 'draft|door|refus|coordinat|maker|this hand|I (found|drove|ran|wrote)'`
  over both rendered files returns three lines: two about the *instrument's* refusals ("It refused
  loudly on an absent checkpoint"), which are findings, and one containing `door.yml` as a
  filename. No sentence is about drafts, doors as process, or the coordinator's conduct.
- **The two retired claim strings — PASS.** Extracted programmatically from the
  `A40-RETIRED-CLAIM` sentinels in `packages/spine/tests/test_corpus.py` and counted without
  printing: **0 occurrences in both files, raw and unwrapped.**
- **Ten-digit ids — PASS.** No digit run of 8 or more in either rendered file.
- **The quoted law — PASS.** `session/harness/bare-terminal.md` carries *"A check that cannot fail
  is not a check"*, **wrapped across two lines** (unwrapped count 1; a line-wise grep finds 0 — the
  same trap round 1 fell into and corrected).
- **Round 1's F-8 and F-9 stand, both cosmetic.** The fill still prints `-- measured but unused in
  either draft: ['MAINSHA', 'SHA_…' ×4]` — nothing binds the package bytes between door and window.
  And the land message is still not re-wrapped: **subject line 169 characters**, body line 10 at
  **167**, and 26 lines over 80 in all.

---

## §11 — WHAT MUST CHANGE BEFORE THE WINDOW OPENS

1. **F-12 (blocking)** — the banner's *"the two questions that are his to rule"*. `READINESS.md`
   names three and asks for rulings on three. Drop the numeral or name gstack as the third.
2. **F-10** — `PYSEAL` must refuse when it cannot read `NEVER_OPEN`, the way it already does for
   `SEALED`. One line. It currently prints a check it did not run.
3. **F-4 (carried)** — add `NEVER_OPEN_SUBSTR` to the same walls list, for the same reason.
4. **F-11** — move `PY4` and the presence check ahead of the first write, beside the placeholder
   check at line 38. Latent for this landing; the principle is the coordinator's own.
5. **C-1's wording** — a `py_compile` refusal leaves the 4 package files in the tree. Say "the log
   and `fix_plan.md` are untouched", not "the tree is not rewritten".
6. **N-3 (carried)** — `LANDDATE` is the fill's date; the log entry is stamped at window time. It
   is past 21:30 IST. Re-run the fill immediately before the window or the two will disagree.
7. **F-8, F-9 (carried, cosmetic)** — bind the package shas or drop them; re-wrap the land message.

---

## ACCOUNTING — ROUND 2

- **The six declared cures: all six confirmed, all six driven.** 1 ✅ (with a wording correction),
  2 ✅, 3 ✅, 4 ✅, 5 ✅, 6 ✅.
- **The happy path completes: `rc=0`, reproduced on three fresh clones.** 6 dirty paths,
  `fix_plan.md` `+72 −0`, `session/HANDOFF_LOG.md` `+34 −0`, banner present = 1, entry 367 words,
  banner 749 words with 0 repeated, `guard_path has 9 call sites`, no `__pycache__`.
- **Guards driven this round: 22.** 6 cure-confirmations, 5 round-1 regression spot-checks, 4
  boundary-exemption cases, 4 splice injections, 2 floor-boundary cases, 1 dead-guard pair. **21
  behaved correctly. 1 did not — F-10.**
- **Nothing else changed in the window:** 30 refusal conditions before and after; the two
  previously toothless checks gained strings; five round-1 guards re-driven and all fire. **The
  fill was not touched** (mtime 20:59:07, before round 1's report) and its 28 markers are
  bit-identical to round 1's.
- **New findings: three.** F-10 (the third dead guard, driven), F-11 (the ordering flaw fixed on
  one side only, driven), F-12 (the banner's new false count, checked against `READINESS.md` and
  `MATRIX.md`). **Carried unfixed from round 1:** F-4, F-8, F-9, N-1, N-2, N-3.
- **The founder's checkout:** `git status --porcelain --untracked-files=all` → **0 lines**, `HEAD`
  → **`2961a1f`**, branch → **`main`**. Untouched. All work in `/tmp/sd777/`. `cold-clone`,
  `awkward-clone`, `verify-clone` and `cure-dry` were never touched. No sealed path, founder lane,
  sealed lane, `DOSSIER`, `crucible/ANSWERS`, `.env` or `~/Work/Libration Docs` was opened — every
  walled case used a decoy I created in my own scratch. **`build/banner-cure.txt`,
  `build/banner-cure-as-doored.txt` and `build/land-msg-cure.txt` do not exist**; my renders and my
  doored snapshot live at `/tmp/sd777/W/build/`, reached by a one-line `W=` edit to my own copy of
  the window. No `__pycache__` under `build/` is mine — every one predates 21:23 and belongs to the
  maker's `cure/work/` trees. The four artifacts' sha256s are unchanged from the moment I copied
  them.

**The window is now sound enough to open and the six cures hold. The banner is not: it tells the
founder he has two questions to rule where his own readiness document gives him three.**

SCRIPTS REFUSED

---

## ROUND 3 — THE DELTA ROUND

**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`. **Effort:** maximum.
**Date:** 2026-09-10. **Worker id:** `SPINE_TEST_WORKER=785` (mine alone; no container was
started). **Scratch:** `/tmp/sd785/` — a `--no-hardlinks` clone of the founder's checkout, three
mirrors of the tooling under `/tmp/sd785/W/`, `W2/`, `W3/`, and 40-odd per-case `--shared`
clones and package copies.

**What changed since round 2, measured not assumed.** Round 2's report was written at
**21:40:16**. Exactly two files under test have an mtime after it: `banner-cure-draft.md`
(**21:42:24**) and `free-tree-window-cure.sh` (**21:44:03**). `fill-banner-cure.py` is still
**20:59:07** and `land-msg-cure-draft.txt` still **21:22:15** — **neither the fill nor the land
message was touched this round**, and the fill's output is byte-identical to the parity run I
made at the top of this round.

**Method.** For the fill I rebuilt `/tmp/sd785/g/fill.py` — the real script with only its seven
path constants read from the environment — and **proved its stdout and stderr byte-identical to
the real fill** before using it; rendering with `X_REPO` at my clone gives markers identical to
rendering against the founder's checkout (`diff` clean). For the window I used copies whose
**only** difference from the original is line 11 (`W=`), and the per-case builder **aborts unless
`diff` reports exactly two changed lines** — it did, every time. `build/banner-cure.txt`,
`build/banner-cure-as-doored.txt` and `build/land-msg-cure.txt` **did not exist when I started
and do not exist now**; my renders and doored snapshots live under `/tmp/sd785/`.

---

## THE ROUND-3 VERDICT IN ONE PARAGRAPH

**All three declared cures are real, and I drove every one of them.** F-12 is repaired and the
three questions the banner now names match `READINESS.md`'s three word for word; F-10's
asymmetry is gone and my round-2 attack now refuses; the restructure is genuine — five checks
moved onto the staged bytes, the post-copy duplicates are gone, and **every one of the five
refuses with the clone byte-identical to how it was found**. The happy path completes, `rc=0`,
on four fresh clones. **And then the staged package changed under me at 21:57:43, mid-round —
and that accident drove round 1's F-8 for real.** With a banner rendered ten minutes before the
package moved, the window `cmp`s banner against doored (they match), copies the *new* bytes, and
prints `READY` over a `fix_plan.md` whose banner asserts **607 lines added** where the landing
added **625**. Nothing refuses. Three further holes: the staged **witness** is never
syntax-checked, so the window prints `READY` over a `test_session_tool.py` that does not parse;
line 93's `grep -q … &&` reads grep's *error* exit as "the check passed" and line 95 then prints
the claim — the fourth dead guard, and the exact asymmetry the F-10 cure removed one block
above; and the `## Now` anchor check still fires with five of the six paths already written.

---

## §12 — THE THREE DECLARED CURES, EACH DRIVEN

| # | declared cure | verdict |
|---|---|---|
| F-12 | the banner names the questions, no numeral | ✅ **confirmed** — three named, each verbatim from `READINESS.md`; no contradiction remains |
| F-10 | `PYSEAL` refuses on an unreadable or empty `NEVER_OPEN` | ✅ **confirmed** — my round-2 attack now refuses; control unchanged |
| F-11 | every package check runs on the staged bytes, before the copy | ✅ **confirmed** — five refusals, all pre-write, tree byte-identical each time |

### F-12 — repaired, and each of the three is sourced

The banner now reads:

> *"Everything else it found is left alone here and recorded in the campaign's own report, which
> rides a later landing — **including the questions that are his to rule: the boot ritual that
> routes a cold hand out of the repository, the preflight that depends on a harness's own
> directory, and the role that no code enforces.**"*

**Three named, no numeral.** Against `build/verify/READINESS.md` § **"The three things you should
decide"**, each maps to its own item, and the second is nearly the source's own words:

| banner | `READINESS.md` § "The three things you should decide" | ✓ |
|---|---|---|
| the boot ritual that routes a cold hand out of the repository | 1. *"The two boot paths. `START_HERE.md` is self-contained. `CLAUDE.md` and `AGENTS.md` … put an external vault file first."* | ✅ |
| the preflight that depends on a harness's own directory | 2. *"gstack. `AGENTS.md:261` makes it a mandatory **preflight at a path inside the harness's own configuration directory**."* | ✅ |
| the role that no code enforces | 3. *"Report-only. **It is enforced by nothing** …"* | ✅ |

`READINESS.md`'s "What I need from you, in order" item 4 is *"Your rulings on the three decisions
above."* **The banner now names all three.** `MATRIX.md`'s **FORKS** carries the same three as
open; its fourth (the emergency lexicon) is *"already ruled Q11 (B)"*. The banner's "**including**"
is non-exhaustive, so omitting an already-ruled fork asserts nothing false. Round 2's F-12 is cured.

**The self-contradiction is gone, and I checked the exact sentence named.** Seven paragraphs
later: *"It does not touch the self-source hole, the report-only role, the boot ritual or the
gstack preflight."* All four untouched; three of them the earlier paragraph names as his. "Left
alone here" and "does not touch" agree. Round 2's collision — gstack named as untouched while
excluded from "the two questions that are his" — cannot occur, because gstack is now inside the
list of his.

**One nit (N-4), not a defect.** The same item is named twice under two different descriptions:
"the preflight that depends on a harness's own directory" in ¶2 and "the gstack preflight" in ¶7.
Both are accurate and sourced; a reader who does not know they are the same item could count five
untouched things where there are four. One word fixes it ("the gstack preflight, which depends on
a harness's own directory").

**One carried asymmetry (N-5).** The land message still says *"The report-only role and the boot
ritual are the founder's to rule"* — two, leaving gstack unclassified. That is a true statement
about a subset, not a false one, and round 2 passed it. But the banner now says three and the
commit message says two, and the commit message is the one that lives in the history forever.

### F-10 — the asymmetry is gone; my round-2 attack refuses

Lines 55–60 now refuse on an unreadable `NEVER_OPEN` and on one that parses empty. **Five cases,
all driven against my own clones, every walled case using a decoy I created in my own scratch —
the real walled paths were never opened:**

| case | `NEVER_OPEN` on the tree | decoy in the package | round 2 | **round 3** |
|---|---|---|---|---|
| control | one line, as on `main` | `sheets/decoy.md` | REFUSE | ✅ `REFUSE: the package touches never-open path(s): ['sheets/decoy.md']` |
| **the round-2 attack** | reformatted across five lines — still parses to the identical tuple, which I printed | `sheets/decoy.md` | ❌ *silently passed* | ✅ **`REFUSE: could not read NEVER_OPEN from tools/session.py`** |
| reformatted, honest package | reformatted | none | — | ✅ same refusal — it fires on the regex, not on the package |
| emptied | `NEVER_OPEN = ()` | none | — | ✅ `REFUSE: NEVER_OPEN parsed to an empty set; the wall check would run on nothing` |
| symmetry control | `SEALED` renamed | none | REFUSE | ✅ `REFUSE: could not read SEALED from tools/session.py` |

**The tree is untouched after every one** — `git status --porcelain --untracked-files=all` zero
lines, both numstats empty. `PYSEAL` runs before any write and always did.

**F-4 is still standing, and the restructure made its cost worse.** `PYSEAL` still never reads
`NEVER_OPEN_SUBSTR` (`("DOSSIER", ".env")`). Driven: a `DOSSIER-decoy.md` I created in a package
copy still draws `-- no sealed path (12 checked) and no never-open path in the package`, and the
only refusal is the allowed-set `case` **inside the copy loop** — which fired with **3 files
already written**. One line, in the list the F-10 cure just hardened.

### F-11 — the restructure is real, and all five refuse pre-write

The window is now 239 lines with **32 refusal sites** (round 2: 30). The two new ones are lines 57
and 60 — F-10's. **Every other round-1/round-2 condition is still present and none was renumbered
away**; I matched all 30 by message. `py_compile`, `PYCURE`, the two greps and `PY4` each appear
**once**, all above the copy loop (lines 77–110); the copy loop is 113–125; lines 130–131 are a
comment saying so. **The post-copy duplicates are gone.**

Each refusal driven on its own fresh clone, fingerprinting `git status` and the sha256 of all six
paths in play before and after:

| # | staged-bytes refusal | message | tree after |
|---|---|---|---|
| 1 | `$A/tools/session.py` does not parse | `REFUSE: the staged tools/session.py does not compile` | **0 dirty, byte-identical** |
| 2 | staged `LOG_TYPES` lacks `landing` | `REFUSE: the staged LOG_TYPES does not carry 'landing'` | **0 dirty, byte-identical** |
| 3 | `guard_path` under 2 call sites | `REFUSE: guard_path has 1 call site(s) in the staged file; --state is not guarded` | **0 dirty, byte-identical** |
| 4 | staged `START_HERE.md` carries `tail -40` | `REFUSE: the staged START_HERE.md still carries tail -40` | **0 dirty, byte-identical** |
| 5 | staged `THE_HANDOFF.md` lacks `sealed-lane` | `REFUSE: the staged THE_HANDOFF.md still does not name the sealed lane` | **0 dirty, byte-identical** |
| 6 | `PY4` splice in the banner | `REFUSE: the banner says ['with'] twice in a row …` | **0 dirty, byte-identical** |

`session/HANDOFF_LOG.md` and `fix_plan.md` numstat empty in all six. All six re-driven against the
**post-delta** package bytes as well; same result.

**`__pycache__`: none is left, and the check is not vacuous.** `PYTHONDONTWRITEBYTECODE` is unset
and `sys.dont_write_bytecode` is `False` — I confirmed `python3 -m py_compile` on a package copy
really does create `tools/__pycache__/session.cpython-314.pyc`, so line 78's `rm -rf` is doing
work. After **every** run, pass or refuse, `find "$A" -name __pycache__` is **0**. The landed tree
is 0. The real `build/` `__pycache__` set is byte-identical to the baseline I took before starting.

**The round-2 `--selftest` wording correction is moot by construction — confirmed.** The compile
check is line 77 and the copy loop begins at line 113, so a compile refusal genuinely leaves the
tree untouched: `git status --porcelain --untracked-files=all` printed **zero lines**, not four
modified paths. The round-2 sentence "the log and `fix_plan.md` are untouched" can now be the
stronger "the tree is not rewritten," and it is true.

---

## §13 — WHICH REFUSALS CAN STILL FIRE AFTER A WRITE

The first write to the repository is **line 124** (`cp "$f" "$D/$rel"`). Of 32 refusal sites,
**21 are pre-write** and **11 are post-write**. I drove **10 of the 11** and measured, for each,
exactly how much of the landing was already applied.

**Three are inherently post-write** — they are read-backs of the write itself, and could not be
anywhere else:

| line | refusal | driven |
|---|---|---|
| 226 | `fix_plan.md` deletions ≠ 0 | ✅ read-back stanza extracted verbatim, one line deleted → `REFUSE: this landing deleted 1 line(s) … it is APPEND-ONLY` |
| 229 | dirty count ≠ expected | ✅ one stray untracked file → `REFUSE: dirty paths 7 != expected 6` |
| 233 | banner sentinel present | ✅ sentinel replaced in banner **and** doored → refuses with **all 6 paths written** |

**Eight OTHERS can still fire after a write.** This is the answer to the question asked:

| line | refusal | applied when it fired |
|---|---|---|
| 118 | an allowed path missing from the tree | **2 files copied** |
| 119 | a package file byte-identical to the tree | **3 files copied** |
| 121 | a fifth file in the package | **4 files copied** |
| 127 | fewer than 4 edits | **3 files copied** |
| 142 | could not measure `HEAD` | not driven — unreachable behind lines 21–22, but positioned after the copy loop |
| 190 | duplication splice in the log entry | **4 files copied** |
| 195 | the log entry is below the floor | **4 files copied** |
| **210** | **the `## Now` anchor** | **5 of 6 paths written** — package **and** the log entry |

### F-16 — the ordering flaw, third instance: the anchor check

`s.count(anchor) != 1` at line 209 reads `$D/fix_plan.md`, **an input that exists and is unchanged
before the window opens** — exactly the property that got `PY4` hoisted this round. Driven: the
`## Now` heading renamed on a clone, committed, window opened:

```
-- package: 4 file(s) copied (all edits)
-- HANDOFF_LOG: one entry appended (367 words), type `landing`
REFUSE: the ## Now anchor occurs 0 times, not once
   dirty: 5   HANDOFF_LOG +34 −0
```

The coordinator's own comment above `PY2` states the principle — *"a refusal that leaves the tree
changed is not a refusal"* — and this is now the file it does not apply to. Latent for this
landing (the anchor is present and unique), and one `grep -c` beside the placeholder check at
line 38 removes it.

**A second, smaller instance in the same shape.** `PY2`'s duplication and floor checks (190, 195)
are pure functions of a static literal plus a timestamp and a sha, and need nothing the copy loop
produces — yet they refuse with the whole package in the tree. Round 2's C-4 established that they
check before the **log** write; they do not check before the **first** write. The comment directly
above them is now literally untrue of its own block.

**One refinement on line 233.** Its subject is genuinely post-write. But the only failure mode
that is not a concurrent hand — the sentinel missing from the banner — is a pre-write condition,
and a `grep -q SENTINEL "$BANNER"` at line 38 would catch it before four files, a log entry and a
banner insert. I confirmed the check is **not** vacuous: `main`'s `fix_plan.md` carries the
sentinel **0** times, so it can only be there because the insert put it there.

---

## §14 — THE HAPPY PATH

`LIBRATION_REPO=<clone> LIBRATION_DRYRUN=1 SHA=2961a1f`, doored snapshot and `fill --write` in my
own scratch. **Four fresh clones, `rc=0` every time** — three against the package as I copied it at
21:48, one against the package as the maker left it at 21:58.

```
-- no sealed path (12 checked) and no never-open path in the package
-- staged tools/session.py compiles
-- staged LOG_TYPES carries 'landing'; guard_path has 9 call sites
-- staged START_HERE no longer carries tail -40; staged THE_HANDOFF names the sealed lane
-- banner prose: no duplication splice (757 words, 0 repeated)
   overwrote … × 4
-- package: 4 file(s) copied (all edits)
-- HANDOFF_LOG: one entry appended (367 words), type `landing`
-- banner inserted at the top of ## Now
=== read-back ===
   fix_plan: +72 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY — gate with: …
WINDOW rc=0
```

| asked | measured |
|---|---|
| `rc=0` | ✅ **0**, four clones |
| 6 dirty | ✅ **6** — `START_HERE.md`, `exchange/THE_HANDOFF.md`, `fix_plan.md`, `packages/spine/tests/test_session_tool.py`, `session/HANDOFF_LOG.md`, `tools/session.py` |
| `fix_plan +72 −0` | ✅ **`72 0`** |
| log `+34 −0` | ✅ **`34 0`** |
| banner present 1 | ✅ **1** |
| 367 words | ✅ **367**, and the floor is still 360 |
| no `__pycache__` under `build/` | ✅ **none created** — the real `build/` set is byte-identical to my baseline; the package is 0; the landed tree is 0 |

**Mechanical checks on the re-rendered files — all clean.** Strip rule: three hits, two about the
*instrument's* refusals and one containing `door.yml` as a filename. Ten-digit ids: **0**. The two
retired claim strings: extracted from the two `A40-RETIRED-CLAIM` declaration lines in
`packages/spine/tests/test_corpus.py` — **23 and 24 characters**, which my first extraction's
25-character floor would have missed, so I re-ran it — **0 occurrences in both drafts and both
renders, raw and unwrapped**, and 0 in the staged package. `main`'s own `fix_plan.md` carries 2 and
the landing adds none; that file is explicitly exempt in the test's own walk.

**The maker delta is already in the package and the fill tracks it.** Between round 1 and now the
staged bytes moved twice: `HUNKS` 10 → **11**, `ADDLINES` 448 → 607 → **625**, `DELLINES` 11 → **13**,
`TESTS` 136 → 141 → **142**. `GUARDCALLS` is **9** in all of them — the `--state` hardening did not
add a call site — and the window's `PYCURE` prints 9 to match. Both derive at run time, so they
cannot drift from each other. The banner's wall paragraph is the banner door's to re-judge.

---

## §15 — WHAT DRIVING FOUND

### F-13 (BLOCKING) — the banner's numbers are not bound to the package, and I watched them go stale

**I did not construct this. I observed it.** I copied the staged package at **21:48:15** and
rendered the banner from it. At **21:57:43** and **21:58:55** the maker's delta rewrote
`cure/pkg/tools/session.py` and `cure/pkg/packages/spine/tests/test_session_tool.py` — sha
`4de17e2f…` → `d4f78faa…` and `5110408d…` → `37b10dfe…`. Nothing in the window notices.

Driven, with the 21:48 banner, its own doored snapshot, and the 21:58 package:

```
-- package: 4 file(s) copied (all edits)
   fix_plan: +72 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY — gate with: …                                     WINDOW rc=0
```

and the inserted block in `fix_plan.md` asserts **`11 hunks, 607 lines added, 13 removed`** while
`git diff --numstat` over the four files the window had just copied says **625**. `cmp` passed
because the banner and its doored snapshot are the same stale bytes; the doored snapshot binds the
**banner** and **nothing binds the package**.

This is round 1's **F-8**, which both earlier rounds recorded as cosmetic. It is not cosmetic. The
landing exists to put a paragraph into `fix_plan.md`, and `READINESS.md` describes the instrument's
own discipline as *"NONE of them is asserted anywhere: no document carries a count, so none can go
stale."* This window will write a stale count into that document and print `READY`.

**The fix is already measured and thrown away.** The fill computes all four `SHA_*` prefixes and
prints `-- measured but unused in either draft`. Either put them in the banner and have the window
recompute and compare, or write a `pkg-as-doored.sha256` at door time and `shasum -c` it beside the
`cmp` on line 34. Operationally, re-rendering and re-dooring immediately before the window closes
this and **N-3** at the same time.

### F-14 (SERIOUS) — half the Python this landing writes is never compiled

Line 77 guards `$A/tools/session.py`. The package also carries
`packages/spine/tests/test_session_tool.py` — **the witness**, the evidentiary point of the whole
landing — and **nothing anywhere checks that it parses**. The fill counts `def test_` with a regex,
which a broken file still satisfies.

Driven, twice (pre- and post-delta package): appended `this is not python(((` to the staged witness.

```
   rc=0   READY lines: 1   REFUSE lines: 0
```

The tree afterwards carries a `packages/spine/tests/test_session_tool.py` that raises
`SyntaxError: '(' was never closed`, and the window declared it READY. This is round 1's F-2 in
class — *"`py_compile` is not a guard"* — cured on one file and left on the other. I have **not**
driven `scripts/land.sh`, and a pytest collection error would very likely stop it there; the defect
is that **the window says READY**, not that a broken witness reaches `main`. One word fixes it: add
the second path to line 77.

### F-15 (SERIOUS) — the fourth dead guard: line 93 reads a grep *error* as "the check passed"

```bash
grep -q 'tail -40 session/HANDOFF_LOG.md' "$A/START_HERE.md" && { echo "REFUSE: …"; exit 1; }
```

`grep -q` exits **0** on a match, **1** on no match, **2** on a read error. Only 0 fires the guard.
Bare mechanics first, then the real thing:

```
$ grep -q 'x' /no/such/file; echo $?          -> 2
$ bash -c "set -euo pipefail; grep -q x /no/such/file && { echo REFUSE; exit 1; }; echo CONTINUED"
CONTINUED
```

Driven on the window: I removed `$A/START_HERE.md` entirely. The window printed

```
grep: …/cure/pkg/START_HERE.md: No such file or directory
-- staged START_HERE no longer carries tail -40; staged THE_HANDOFF names the sealed lane
```

— **a claim about a file it could not read** — then copied 3 files and refused at line 127. It does
stop, but via a downstream guard and **with three files already in the tree**.

**Its own sibling one line below fails safe.** `[ "$(grep -c 'sealed-lane' "$A/exchange/THE_HANDOFF.md")" -ge 1 ] || REFUSE`
with the file removed gives an empty capture, `[: : integer expression expected`, and the `||`
fires — `REFUSE: the staged THE_HANDOFF.md still does not name the sealed lane`, **0 dirty**. Lines
93 and 94 are asymmetric in **exactly** the way `SEALED` and `NEVER_OPEN` were before this round's
own cure, whose comment reads *"a regex that fails must REFUSE, not yield an empty set and then
print that the check passed."* Line 95 prints that the check passed. `test -f "$A/START_HERE.md"`
beside line 30, or `grep -q … ; case $? in 0) REFUSE;; 2) REFUSE;; esac`.

### Two soft spots, named and not counted as findings

- Line 119's `cmp -s … && REFUSE` has the same exit-2 shape, but line 118's `[ -f "$D/$rel" ]`
  two lines above makes the error case unreachable.
- **Symlinks in the package are handled asymmetrically, in the safe direction.** `PYSEAL`'s
  `os.walk` lists a symlink-to-file (5 entries) while the copy loop's `find -type f` does not (4).
  Driven with a symlink named `sheets-link.md`: `PYSEAL` refused it as a walled path and the copy
  loop would never have copied it. The converse — an unwalled stray symlink — is silently ignored
  rather than refused by the allowed-set `case`. Given the maker delta is itself about symlinks,
  worth knowing; not a hole.

### Carried unfixed

**F-4** (`NEVER_OPEN_SUBSTR` outside the wall check — now backstopped only after 3 files are
written), **F-8** (promoted to F-13 above), **F-9** (the land message is still not re-wrapped:
**subject 169 characters**, longest body line **167**, **27 lines over 80**), **N-1**, **N-2**, and
**N-3**, which is now acute: `LANDDATE` is `2026-09-10` and it is **21:58 IST** as I write. The log
entry is stamped by `datetime.now()` at window time. Re-run the fill immediately before the window
— which also closes F-13.

---

## §16 — WHAT MUST CHANGE BEFORE THE WINDOW OPENS

1. **F-13 (blocking)** — bind the package bytes to the banner. The four `SHA_*` prefixes are
   already measured and discarded. **Driven: the window prints `READY` over a banner asserting 607
   where the tree says 625.**
2. **F-14** — `py_compile` the staged witness too. One word. The window currently prints `READY`
   over a test file that does not parse.
3. **F-15** — line 93 must refuse on grep's exit 2, and line 95 must not print a claim it did not
   check. Its own sibling on line 94 already does this correctly.
4. **F-16** — hoist the `## Now` anchor check to line 38. It is the third instance of the ordering
   flaw and the last one that reads a pure pre-existing input. Latent for this landing.
5. **F-4 (carried)** — add `NEVER_OPEN_SUBSTR` to the walls list the F-10 cure just hardened.
6. **N-3 (carried, acute)** — re-run the fill immediately before the window; it is 21:58 IST.
7. **N-4, N-5, F-9 (cosmetic)** — the gstack preflight named twice under two descriptions; the land
   message naming two of the three forks where the banner names three; the unwrapped land message.

---

## ACCOUNTING — ROUND 3

- **The three declared cures: all three confirmed, all three driven.** F-12 ✅ (three named, each
  matched to `READINESS.md` and `MATRIX.md`, contradiction gone), F-10 ✅ (round-2 attack refuses;
  five cases), F-11 ✅ (five staged checks + `PY4`, all pre-write, tree byte-identical each time,
  post-copy duplicates gone, no `__pycache__` left). The round-2 `--selftest` wording correction is
  **moot by construction** — a compile refusal leaves `git status` at zero lines.
- **44 window runs across 4 happy-path clones and 40 falsification cases.** **32 refusal sites; 30
  driven; all 30 fired** with the message they advertise. The 2 not driven: line 28 (the open-PR
  check, skipped by `LIBRATION_DRYRUN=1` by design) and line 142 (unreachable behind lines 21–22).
- **Refusals by position: 21 pre-write, 11 post-write.** Three of the eleven are inherently
  post-write read-backs (226, 229, 233). **Eight others can still fire after a write** — 118, 119,
  121, 127, 142, 190, 195 and **210**, which fires with five of the six paths already applied.
- **The happy path: `rc=0` on four fresh clones**, three on the pre-delta package and one on the
  post-delta package. 6 dirty, `fix_plan +72 −0`, `HANDOFF_LOG +34 −0`, banner present 1, entry 367
  words, banner 757 words 0 repeated, `guard_path has 9 call sites`, no `__pycache__` anywhere.
- **New findings: four.** F-13 (blocking; the banner's numbers unbound from the package — driven on
  a real drift I observed, not one I constructed), F-14 (the witness is never compiled), F-15 (the
  fourth dead guard: line 93/95), F-16 (the anchor check, the third instance of the ordering flaw).
  Two nits: N-4, N-5. **Carried unfixed:** F-4, F-8→F-13, F-9, N-1, N-2, N-3.
- **The founder's checkout:** `git status --porcelain --untracked-files=all` → **0 lines**, `HEAD` →
  **`2961a1f`**, branch → **`main`**. Untouched. All work in `/tmp/sd785/`. `cold-clone`,
  `awkward-clone`, `verify-clone`, `wdry` and `wdry-clone` were never touched, and no other agent's
  directory was entered. No sealed path, founder lane, sealed lane, `DOSSIER`, `crucible/ANSWERS`,
  `.env` or `~/Work/Libration Docs` was opened — **every walled case used a decoy I created in my
  own scratch**. No secret, token or person-datum was printed; the two retired strings were counted
  by sha, never quoted. **`build/banner-cure.txt`, `build/banner-cure-as-doored.txt` and
  `build/land-msg-cure.txt` did not exist when I began and do not exist now.** The four tooling
  artifacts' sha256s are unchanged from the moment I copied them. The `__pycache__` set under the
  real `build/` is byte-identical to the baseline I took before starting — **58 directories, none
  under `cure/pkg`, every one predating 20:53**. The staged package's two shas changed at 21:57:43
  and 21:58:55; **that was the maker, not me** — I never wrote to `build/cure/pkg`, and F-13 is the
  finding that accident produced.

**The three cures hold and the landing will complete correctly as drafted. The tooling will also
write a number into `fix_plan.md` that the tree does not support, and say `READY` over a witness
that does not parse — and I did not have to invent the drift to prove the first one.**

SCRIPTS REFUSED

---

## ROUND 4 — THE RESTRUCTURE ROUND

**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`. **Effort:** maximum.
**Date:** 2026-09-10. **Worker id:** `SPINE_TEST_WORKER=791` (mine alone; no container was
started — nothing here needed Postgres). **Scratch:** `/tmp/sd791/` — a `--no-hardlinks` clone
of the founder's checkout, one mirror of the tooling at `/tmp/sd791/W/`, **38 per-case copies of
that mirror**, and **56 fresh `--shared` clones**.

**What changed since round 3, measured not assumed.** Round 3's report was written at
**22:05**. Exactly two files under test have an mtime after it: `fill-banner-cure.py`
(**22:06:30**) and `free-tree-window-cure.sh` (**22:07:46**). `banner-cure-draft.md` is still
**21:42:24** and `land-msg-cure-draft.txt` still **21:22:15** — **neither draft was touched this
round**, so every carried draft item stands as round 3 left it. The staged package is unmoved
since the maker delta: `d4f78faa…` (21:57:43) and `37b10dfe…` (21:58:55), the same two shas
round 3 recorded.

**Method.** For the fill I rebuilt `/tmp/sd791/g/fill.py` — the real script with only its `W`
and `REPO` constants read from the environment, a **two-line** `diff` — and **proved its stdout
and stderr byte-identical to the real fill** before using it; rendering with `X_W`/`X_REPO` at
my scratch gives markers `cmp`-identical to rendering against the founder's checkout. For the
window I used copies whose **only** difference from the original is line 16 (`W=`), and the
per-case builder **aborts unless `diff` reports exactly two changed lines** — it did, every
time. Two cases needed a second, declared edit (`FLOOR = 400`; `which which` inside the entry
literal); those used a separate builder that asserts a **four**-line diff and the diff is
printed in full below. `build/banner-cure.txt`, `build/banner-cure-as-doored.txt`,
`build/cure-package-pins.txt` and `build/land-msg-cure.txt` **did not exist when I began and do
not exist now**; my renders, my pins and my doored snapshot live under `/tmp/sd791/W/build/`.

---

## THE ROUND-4 VERDICT IN ONE PARAGRAPH

**All four declared cures are real and I drove every one of them.** The pins refuse my round-3
attack in PHASE 1 with the clone byte-identical afterwards; both Python files are compiled; the
two document checks now read grep's exit explicitly and refuse on a deleted file where round 3
watched them pass; and the restructure is genuine — **39 exit sites, 36 of them before the
first copy, ZERO in PHASE 2, and only the three read-backs after**, with all 36 driven except
two that are not driveable and every one of them leaving `git status` empty and both
`HANDOFF_LOG.md` and `fix_plan.md` byte-identical. The happy path completes `rc=0` on fresh
clones. **And the pins bind one of the two inputs the banner's numbers come from.** Sixteen of
the twenty-eight markers are measured against `main`, not against the package; the fill measures
`MAINSHA` and throws it away; the window takes `$SHA` from a hand and never compares the two.
**Driven: with the package untouched and its pins passing, a `main` that moved after the fill
takes the window to `READY` over a `fix_plan.md` banner asserting `13 removed` where the tree it
just wrote says `53`.** That is round 3's F-13 exactly, on the other input, and the cure does not
reach it. Three more: **the fifth dead guard** — line 49 reads grep's *error* exit as "no
placeholder survives", and an unreadable land message rides all the way to `READY` with the whole
landing applied; the F-14 cure **leaks `__pycache__` into `build/cure/pkg/` on the very path it
was written for**, because `exit 1` sits above the `rm -rf`; and PHASE 2 **re-enumerates the
package instead of copying the list PHASE 1 validated** — driven, an unvalidated file reached the
tree while the window printed a count that was not what it had copied.

---

## §17 — THE FOUR DECLARED CURES, EACH DRIVEN

| # | declared cure | verdict |
|---|---|---|
| F-13 | the pins bind the package to the banner | ✅ **confirmed for the package** — and see F-17 for the half it does not reach |
| F-14 | both Python files compile | ✅ **confirmed** — with a `__pycache__` leak on the witness path (F-19) |
| F-15 | grep's exit read explicitly | ✅ **confirmed, five ways** |
| F-16 | validate-then-write | ✅ **confirmed** — 0 exit sites in PHASE 2, 36 pre-write, 3 post-write |

### F-13 — the pins. My round-3 attack now refuses, in PHASE 1, on an untouched tree.

The fill's `--write` block writes one `sha256  path` line per staged file. `PYPIN` (lines 58–78)
rebuilds the staged set with **the same walk and the same filter the fill used** — I compared the
two comprehensions token for token: `os.walk`, `!= ".DS_Store"`, `not endswith(".pyc")`,
`"__pycache__" not in r`, both sorted. It refuses on a set difference and on any moved byte.

**The round-3 attack, re-driven.** Fill `--write`, then a maker delta appended to the staged
`tools/session.py`:

```
new sha: 3d1341b117dc4722   pinned: d4f78faa216d780b
REFUSE: staged file(s) moved since the banner was filled: ['tools/session.py']
        — re-fill, re-door the banner, re-snapshot
```

`rc=1`, **0 dirty, the six paths byte-identical**. Round 3's run of the same shape printed
`READY` over a banner asserting 607 where the tree said 625. It cannot now.

**Every case the brief named, and two more:**

| case | how driven | result | tree after |
|---|---|---|---|
| a staged file's bytes moved | appended a line to the staged `tools/session.py` | ✅ `REFUSE: staged file(s) moved since the banner was filled: ['tools/session.py']` | **0 dirty, byte-identical** |
| the pins file missing | removed it | ✅ `REFUSE: …/cure-package-pins.txt is missing — the fill did not pin the package it described` | **0 dirty** |
| the pins name a file no longer staged | added a `GHOST.md` line | ✅ `REFUSE: the pinned set […'GHOST.md'…] is not the staged set […] — re-fill` | **0 dirty** |
| a staged file not in the pins | deleted the `START_HERE.md` line | ✅ same refusal, sets printed | **0 dirty** |
| an empty pins file | truncated it | ✅ `REFUSE: the pinned set [] is not the staged set […] — re-fill` | **0 dirty** |
| **a malformed pins line** | `deadbeef START_HERE.md` (one space, not two) | ⚠️ **`ValueError: not enough values to unpack` — a traceback, not a `REFUSE:` line** (N-6) | **0 dirty** |
| the honest package | the happy path, three clones | ✅ `-- pins: all 4 staged file(s) are the bytes the banner was filled from` | 6 dirty, correct |

**The `--write` ordering is right and I checked it rather than read it.** The banner-head check
(line 186) precedes every write; on a refusal **neither the banner nor the pins is created** —
driven on three fill refusals (broken head, an added package file, an unmeasured marker), each
leaving `banner-cure.txt` and `cure-package-pins.txt` absent. A fill run **without** `--write`
writes no pins at all. And the fill still carries **exactly the 19 `sys.exit` sites** round 1
enumerated — none added, none removed; the PINS block is the only change.

### F-14 — both files compile. The witness is caught. The cleanup is not.

Line 111 loops over `tools/session.py` **and** `packages/spine/tests/test_session_tool.py`.

| case | result | tree after | `__pycache__` under `$A` after |
|---|---|---|---|
| the **witness** does not parse | ✅ `SyntaxError: '(' was never closed` / `REFUSE: the staged packages/spine/tests/test_session_tool.py does not compile` | **0 dirty, byte-identical** | ❌ **`tools/__pycache__/session.cpython-314.pyc` LEFT BEHIND** |
| `tools/session.py` does not parse | ✅ `REFUSE: the staged tools/session.py does not compile` | **0 dirty, byte-identical** | ✅ 0 — a file that does not parse produces none |
| both parse | ✅ `-- staged tools/session.py and its witness compile` | 6 dirty, correct | ✅ 0 — line 114 runs |

**The refusal is before any copy — confirmed.** The compile loop is lines 111–113 and the copy
loop is 249; `git status --porcelain --untracked-files=all` printed **zero lines** in both
failing cases. **The "no `__pycache__` left" half of the cure is not true on the path the cure
was written for** — see F-19.

### F-15 — grep's exit is read, and every one of the five cases behaves

Lines 134–140 `test -r`, then `grep -q` under `set +e`, capture `rc`, and accept **only** `rc=1`
for `START_HERE.md` and **only** `rc=0` for `THE_HANDOFF.md`.

| case | result | tree after |
|---|---|---|
| staged `START_HERE.md` **deleted** (round 3: silently passed, then refused with 3 files written) | ✅ `REFUSE: the staged START_HERE.md is unreadable` | **0 dirty** |
| staged `START_HERE.md` present **with** `tail -40` | ✅ `REFUSE: … still carries tail -40, or could not be read (grep rc=0)` | **0 dirty** |
| staged `START_HERE.md` present and correct | ✅ passes — the happy path | 6 dirty |
| staged `START_HERE.md` is a **directory** (`test -r` true, grep exits 2) | ✅ `REFUSE: … (grep rc=2)` | **0 dirty** |
| staged `THE_HANDOFF.md` **deleted** | ✅ `REFUSE: the staged THE_HANDOFF.md is unreadable` | **0 dirty** |
| staged `THE_HANDOFF.md` without `sealed-lane` | ✅ `REFUSE: … does not name the sealed lane (grep rc=1)` | **0 dirty** |
| staged `THE_HANDOFF.md` is a **directory** | ✅ `REFUSE: … (grep rc=2)` | **0 dirty** |

The message carries the rc, so a hand can tell "the string is there" from "the file could not be
read" — which is the whole of round 3's F-15. Line 140's claim is now true of what was checked.

### F-16 — validate, then write. PHASE 2 has no exit at all.

The window is **302 lines** with **39 exit sites** (round 3: 239 lines, 32). The two new blocks
are `PYPIN` (58–78) and the second half of the compile loop; `PYANCHOR` and `PYENTRY` moved up
into PHASE 1; the copy loop moved down to 249. I matched every round-1/2/3 refusal by message —
**none was renumbered away.** `EXPECTED_DIRTY` is computed from `n` inside a `while … done < <(…)`
process substitution, so it survives into PHASE 3; the happy path's `expected 6` proves it.

**Six of the PHASE 1 refusals the brief asked for, and thirty more.** Every case below
fingerprints `git status --porcelain --untracked-files=all` and the sha256 of all six paths in
play before and after. **Every one: `git status` empty, `HANDOFF_LOG.md` and `fix_plan.md`
byte-identical.**

| site | refusal | driven as | tree after |
|---|---|---|---|
| 76 | a staged file moved | appended a line to staged `session.py` | 0 dirty, identical |
| 103 | a sealed path in the package | a `Dockerfile` I wrote in my own copy | 0 dirty, identical |
| 106 | a never-open path in the package | `sheets/decoy791.md`, **my decoy** | 0 dirty, identical |
| 112 | the staged witness does not compile | `this is not python(((` | 0 dirty, identical |
| 123 | staged `LOG_TYPES` lacks `landing` | `LOG_TYPES = ("pause", "resume")` | 0 dirty, identical |
| 127 | `guard_path` under 2 call sites | renamed all but one call | 0 dirty, identical |
| 136 | staged `START_HERE.md` carries `tail -40` | re-inserted the line | 0 dirty, identical |
| 155 | a duplication splice in the banner | injected `the the` into banner + doored | 0 dirty, identical |
| 165 | an allowed path missing from the tree | `git rm START_HERE.md`, committed | 0 dirty, identical |
| 166 | a package file byte-identical to the tree | copied the tree's witness into the package | 0 dirty, identical |
| 168 | a fifth file in the package | `EXTRA.md` | 0 dirty, identical |
| 171 | fewer than 4 edits | see below — reachable only by symlink | 0 dirty, identical |
| 181 | the `## Now` anchor | renamed the heading, committed | 0 dirty, identical |
| **236** | **a duplication splice in the log entry** | `which which` in the entry literal | **0 dirty** — round 3: 4 files copied |
| **240** | **the log entry below the floor** | `FLOOR = 400` against the real 367 | **0 dirty** — round 3: 4 files copied |

The two `FLOOR`/`which which` cases used the declared four-line builder; its diff, printed in
full at run time, is line 16 (`W=`) plus the single intended line and nothing else.

**Line 171 is reachable only through the symlink asymmetry, and I found the one input that
reaches it.** All four allowed names are read upstream — `py_compile` opens two of them,
`test -r` the other two — so **no deletion can reach line 171**. What can: `PYSEAL`/`PYPIN` walk
with `os.walk`, which lists a symlink-to-file, while the allowed-set loop and the copy loop use
`find -type f`, which does not. Replacing the staged witness with a symlink gives
`REFUSE: expected at least 4 edits; got 3` — **the guard is live, and it is the thing that
catches the case the copy loop would silently under-copy.** Worth knowing it is one input wide.

---

## §18 — EVERY EXIT SITE, AND WHICH CAN FIRE AFTER A WRITE

**39 exit sites. 36 before the first write, 0 in PHASE 2, 3 after.** The first write to the
repository is **line 252** (`cp "$f" "$D/$rel"`). I read every line of PHASE 1 for a write: the
only two are `python3 -m py_compile`, which writes bytecode under `$A` (the campaign's build
directory, not the repository), and `mktemp`, which writes the log entry into `$TMPDIR`. Nothing
in PHASE 1 touches `$D`.

| line | refusal | phase | can fire after a write? | driven |
|---|---|---|---|---|
| 23 | `SHA` unset | setup | no | ✅ rc=1, 0 dirty |
| 31 | not on `main` | 1 | no | ✅ |
| 32 | `HEAD != SHA` | 1 | no | ✅ |
| 33 | the tree is not clean | 1 | no | ✅ |
| 38 | a pull request is open | 1 | no | ⛔ skipped by `LIBRATION_DRYRUN=1` by design |
| 40 | the staged package is not there | 1 | no | ✅ |
| 41 | the banner is not written | 1 | no | ✅ |
| 42 | the land message is not generated | 1 | no | ✅ |
| 43 | the pins are missing | 1 | no | ✅ |
| 44 | the doored snapshot is missing | 1 | no | ✅ |
| 48 | banner ≠ doored | 1 | no | ✅ (and see F-21) |
| 51 | a placeholder survives | 1 | no | ✅ — **but dead on an unreadable file, F-18** |
| 72 | the pinned set ≠ the staged set | 1 | no | ✅ ×3 |
| 76 | a staged file moved | 1 | no | ✅ |
| 87 | could not read `SEALED` | 1 | no | ✅ |
| 90 | `SEALED` empty | 1 | no | ✅ |
| 94 | could not read `NEVER_OPEN` | 1 | no | ✅ |
| 97 | `NEVER_OPEN` empty | 1 | no | ✅ |
| 103 | a sealed path in the package | 1 | no | ✅ |
| 106 | a never-open path in the package | 1 | no | ✅ |
| 112 | a staged file does not compile | 1 | no | ✅ ×2 |
| 123 | staged `LOG_TYPES` lacks `landing` | 1 | no | ✅ |
| 127 | `guard_path` under 2 call sites | 1 | no | ✅ |
| 134 | staged `START_HERE.md` unreadable | 1 | no | ✅ |
| 136 | grep rc ≠ 1 on `START_HERE.md` | 1 | no | ✅ ×2 |
| 137 | staged `THE_HANDOFF.md` unreadable | 1 | no | ✅ |
| 139 | grep rc ≠ 0 on `THE_HANDOFF.md` | 1 | no | ✅ ×2 |
| 155 | a duplication splice in the banner | 1 | no | ✅ |
| 165 | an allowed path missing from the tree | 1 | no | ✅ |
| 166 | a package file byte-identical to the tree | 1 | no | ✅ |
| 168 | a file outside the allowed set | 1 | no | ✅ ×2 |
| 171 | fewer than 4 edits | 1 | no | ✅ (symlink) |
| 181 | the `## Now` anchor ≠ 1 | 1 | no | ✅ |
| 193 | could not measure `HEAD` | 1 | no | ⛔ unreachable behind lines 31–32 |
| 236 | a duplication splice in the log entry | 1 | no | ✅ |
| 240 | the log entry below the floor | 1 | no | ✅ |
| — | *(PHASE 2, lines 245–283)* | 2 | **no exit site exists** | — |
| 291 | `fix_plan.md` deletions ≠ 0 | 3 | **YES — inherently** | ✅ read-back stanza extracted verbatim, one line deleted → `REFUSE: this landing deleted 1 line(s) … it is APPEND-ONLY` |
| 294 | dirty ≠ expected | 3 | **YES — inherently** | ✅ `REFUSE: dirty paths 7 != expected 6` |
| 297 | the banner sentinel absent | 3 | **YES — inherently** | ✅ fires with all 6 paths written (and see F-21) |

**The claim holds: only the three read-backs can fire after a write.** 37 of 39 driven; the two
not driven are the open-PR check (skipped by the dry run by design, and it needs a real `gh`
against `librationhq/platform`) and line 193, which sits behind two earlier `git` calls that have
already succeeded.

**PHASE 2 has no refusal, but it is not incapable of failing.** Under `set -e` a failing `cp`,
`mkdir -p`, or either of the two Python heredocs aborts mid-landing with a traceback and no
`REFUSE:` line. All four require an environment fault rather than a bad input — `PYANCHOR`
already proved the anchor exists on the untouched tree, and nothing between there and line 280
touches `fix_plan.md`. The one *input*-driven way into PHASE 2's blind spot is F-20 below.

---

## §19 — THE HAPPY PATH

`LIBRATION_REPO=<clone> LIBRATION_DRYRUN=1 SHA=2961a1f`, against fresh `--shared` clones of a
`--no-hardlinks` clone of the founder's checkout at `2961a1f`, with `fill --write` and the
doored snapshot made in my own scratch by a one-line `W=` edit to my own copies.

```
-- pins: all 4 staged file(s) are the bytes the banner was filled from
-- no sealed path (12 checked) and no never-open path (4 walls) in the package
-- staged tools/session.py and its witness compile
-- staged LOG_TYPES carries 'landing'; guard_path has 9 call sites
-- staged START_HERE no longer carries tail -40; staged THE_HANDOFF names the sealed lane
-- banner prose: no duplication splice (757 words, 0 repeated)
-- package validated: 4 edit(s), every one in the allowed set, present in the tree, and different
-- fix_plan anchor: present once
-- log entry generated and checked (367 words), type `landing`; not yet written
   overwrote … × 4
-- package: 4 file(s) copied (all edits)
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
=== read-back ===
   fix_plan: +72 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY — gate with: …                                          WINDOW rc=0
```

| asked | measured |
|---|---|
| `rc=0` | ✅ **0**, three fresh clones |
| 6 dirty | ✅ **6** — `START_HERE.md`, `exchange/THE_HANDOFF.md`, `fix_plan.md`, `packages/spine/tests/test_session_tool.py`, `session/HANDOFF_LOG.md`, `tools/session.py` |
| `fix_plan +72 −0` | ✅ **`72 0`** |
| log `+34 −0` | ✅ **`34 0`** |
| 367 words | ✅ **367**, floor 360 |
| banner present 1 | ✅ **1**, whole and wrap-safe |
| no `__pycache__` under `build/` | ✅ **0** in my scratch `build/`, **0** in the landed clone, and the real `build/` set is **58 directories, none under `cure/pkg`, every one predating 20:53** — byte-for-byte what round 3 recorded |

`session/STATE.toml` untouched. `python3 tools/session.py verify` (line 299, after the dirty
count) creates nothing — I checked for `__pycache__` and for a seventh path after it ran; the
clone was still exactly six. The informational `62 of 64 checks hold; 2 FAILED` is the same clone
artifact rounds 1–3 characterised.

**The banner's own numbers match the tree it made.** `git diff --numstat` over the four package
files sums to **`+625 −13`**, and the inserted block says *"11 hunks, 625 lines added, 13
removed."* That agreement is the thing the pins are for — and §20 is about the input it does not
cover.

**`PY4` is not passing vacuously.** The rendered banner contains exactly one adjacent same-word
pair — `it.` / `It` — and its first token ends a full stop, so the boundary exemption is
exercised on every happy-path run. An injected `the the` refuses.

**Mechanical checks on the fresh renders — all clean.** Ten-digit ids: **0** in both files. The
two retired claim strings, extracted programmatically from the `A40-RETIRED-CLAIM` sentinels in
`packages/spine/tests/test_corpus.py` (**23 and 24 characters**) and counted without printing:
**0 in both files, raw and unwrapped.** Strip rule: three hits, two about the *instrument's*
refusals and one containing `door.yml` as a filename.

---

## §20 — WHAT DRIVING FOUND

### F-17 (BLOCKING) — the pins bind the package. Sixteen of the banner's numbers are about `main`.

**Twenty-eight markers, two sources.** Thirteen are read only from `main` (`SEALEDCOUNT`,
`LOGTYPESOLD`, `LANDINGENTRIES`, `PAUSEENTRIES`, `NEWESTPAUSE`, `ENTRIESAFTER`, `TESTSOLD`,
`SEALEDLANEOLD`, `LOGLINES`, `NEWESTHDRLINE`, `ENTRYLINES`, `TAILSHORTBY`, `MAINSHA`); three
more — `HUNKS`, `ADDLINES`, `DELLINES` — are a **diff between `main` and the package**, so they
move if either side moves. The pins cover the package side of those three and **none of the other
thirteen.** The fill measures `MAINSHA = 2961a1f` and prints it under
`-- measured but unused in either draft`. The window takes `$SHA` from a hand's environment and
**never compares it to what the fill measured.**

**Driven, on a clone, package untouched:** commit 40 lines onto `main`'s `tools/session.py`, then
open the window with `SHA=` the new head.

```
-- pins: all 4 staged file(s) are the bytes the banner was filled from
   fix_plan: +72 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY — gate with: …                                          WINDOW rc=0
```

The landed `fix_plan.md` line 24 reads *"In the rewritten files: 11 hunks, 625 lines added, 13
removed"*; `git diff --numstat` over the four files the window had just copied says **`+625
−53`**. HEAD was `160763c`; the fill had measured `2961a1f`. **Nothing refused.**

This is round 3's F-13 with the two inputs swapped, and it has the same consequence round 3
called blocking: *"this window will write a stale count into `fix_plan.md` and print `READY`"*,
against a document whose own discipline `READINESS.md` describes as *"NONE of them is asserted
anywhere: no document carries a count, so none can go stale."* It is not hypothetical for this
campaign — the log carries **8 landings**, so `main` moving between a fill and a window is the
ordinary case, and the window's `HEAD == $SHA` check binds the tree to whatever the hand typed,
not to what the banner was measured against.

**The fix is two lines and the material is already measured.** Write `MAINSHA` into the pins file
(a `main  <sha>` line `PYPIN` reads and skips out of the path set) and compare it to
`git rev-parse --short HEAD` — or have the fill write it beside the banner and let the window
`[ "$SHA" = "$(cat …)" ]`. Either turns "re-run the fill immediately before the window" from a
discipline back into a mechanism, which is what the F-13 cure exists to do.

### F-18 (SERIOUS) — the fifth dead guard: line 49 reads grep's error as "no placeholder survives"

```bash
if grep -qE '__[A-Z][A-Z0-9_]*__' "$BANNER" "$MSG"; then … exit 1; fi
```

`grep -q` exits 0 on a match, 1 on no match, **2 on a read error** — and `if` cannot tell 1 from
2. Lines 41–42 are `test -f`, which does not imply readable; the F-15 cure's own `test -r` sits
85 lines below and was not applied here.

**Driven:** `chmod 000` on the land message.

```
grep: …/build/land-msg-cure.txt: Permission denied
…
READY — gate with:
  nohup env SPINE_SHARDS=2 scripts/land.sh …/land-msg-cure.txt …          WINDOW rc=0
```

**`rc=0`, all six paths written, and the `READY` line hands the hand a `scripts/land.sh`
invocation pointed at a file it has just proved it cannot read.** Unlike round 3's F-15 there is
no downstream guard: nothing else in the window opens `$MSG`. This is the shape the F-10 cure's
own comment names — *"a regex that fails must REFUSE, not yield an empty set and then print that
the check passed"* — with `grep` in place of the regex. `test -r "$BANNER"` and `test -r "$MSG"`
at lines 41–42 is the whole fix.

### F-19 (SERIOUS) — the F-14 cure leaks `__pycache__` into `build/` on the path it was written for

```bash
for py in tools/session.py packages/spine/tests/test_session_tool.py; do
  python3 -m py_compile "$A/$py" || { echo "REFUSE: …"; exit 1; }
done
find "$A" -name __pycache__ -type d -prune -exec rm -rf {} +
```

`exit 1` is **above** the `rm -rf`. When the **witness** is the file that fails, `tools/session.py`
has already compiled and written its bytecode. **Driven:** after the refusal,

```
build/cure/pkg/tools/__pycache__
build/cure/pkg/tools/__pycache__/session.cpython-314.pyc
```

— inside the staged package, under `build/`. The declared cure says it "removes any `__pycache__`
under `$A`"; on the ordering that matters it does not. The `PYTHONDONTWRITEBYTECODE` route does
not help: `py_compile` writes the `.pyc` unconditionally. **The lazy fix removes both the leak and
line 114:**

```bash
python3 -c 'import ast,sys; ast.parse(open(sys.argv[1]).read(), sys.argv[1])' "$A/$py" \
  || { echo "REFUSE: the staged $py does not compile"; exit 1; }
```

Driven on both a broken and a good copy: identical `SyntaxError: '(' was never closed`
diagnosis, correct exit status, **and zero bytes written anywhere.**

### F-20 (SERIOUS) — PHASE 2 re-enumerates the package instead of copying what PHASE 1 validated

Lines 161–170 validate `find "$A" -type f …`; lines 249–254 run **the same `find` again** and copy
whatever it returns now. Nothing carries the validated list across the phase boundary, and the
copy loop re-checks nothing — not the allowed set, not the pins, not `SEALED`, not `NEVER_OPEN`.

**Driven**, with a watcher that dropped a file into the package the instant PHASE 1 printed its
last-but-one line:

```
-- fix_plan anchor: present once
-- log entry generated and checked (367 words), type `landing`; not yet written
   overwrote exchange/THE_HANDOFF.md … tools/session.py … START_HERE.md … test_session_tool.py
   overwrote SNEAK791.md                    <-- never validated by anything
-- package: 4 file(s) copied (all edits)    <-- five were copied
…
REFUSE: dirty paths 7 != expected 6
```

Two defects in one run. **An unvalidated file reached the tree** — and a walled or sealed one
would have reached it the same way, since `PYSEAL` and the allowed-set `case` are both behind it.
**And line 255 printed a claim about a write it had not measured**: `$n` is PHASE 1's count, not
the copy loop's. Only the read-back dirty count caught it, after the write — which is the one
thing the restructure exists to prevent. The window is short (the copy begins milliseconds after
PHASE 1's last line) and it needs a concurrent hand — but a concurrent hand rewriting
`build/cure/pkg` is not hypothetical in this campaign; it is what produced round 3's F-13. **The
fix is smaller than the bug:** capture the list once in PHASE 1 (`find … > "$LIST"`), iterate
`"$LIST"` in PHASE 2, and print the number of `cp`s actually made.

### F-21 (minor) — two refusals whose message sends a hand the wrong way

**Line 45.** `cmp` exits 2 on a read error, and the `||` branch says the same thing it says for a
drift. **Driven** with `chmod 000` on the banner:

```
REFUSE: the banner has changed since it was doored.
        banner   bytes
        doored  4549 bytes
```

The banner has *not* changed. A hand told this re-doors the banner — which cannot fix a
permission fault, and which would itself fail. The blank byte count is the only clue. The same
`test -r` that fixes F-18 fixes this.

**Line 297.** `REFUSE: the banner's sentinel is absent from fix_plan.md after insertion` names the
file the window wrote and the act it performed. **Driven** with the sentinel changed in the banner
and its doored snapshot: the refusal fires **with all six paths written**, and the fault is in the
banner, which was decidable before the first copy. This is now the *only* remaining case where a
pre-write condition is diagnosed post-write; one `grep -q 'THE INSTRUMENT LEARNS THE LANDING TYPE'
"$BANNER"` beside line 41 moves it and makes the message true.

### Three nits

- **N-6.** A malformed pins line (`sha path`, one space) is a `ValueError` traceback, not a
  `REFUSE:` line. It still exits non-zero with the tree untouched. One `if "  " not in line:
  sys.exit("REFUSE: …")`.
- **N-7.** The fill's usage docstring (line 10) still says `--write` writes
  `banner-cure.txt and land-msg-cure.txt`. It now writes a third file. The comment inside the
  block says so; the line a hand reads first does not.
- **N-8.** The fill reads each staged file's bytes **three times** in one run — once for the
  `diff`/numstat that produces the banner's numbers, once for the `SHA_*` markers, once for the
  pins. The pins should be taken from the same read the numbers were, or the pins can certify a
  banner rendered from earlier bytes. Millisecond window; one dict. With the pins in place the
  four `SHA_*` markers are now genuinely redundant and can go.

### Two soft spots, measured and not counted as findings

- **Line 166's `cmp -s … && REFUSE`** has F-15's exit-2 shape. **Measured unreachable:** the only
  way to make a tracked file unreadable is to change its mode, and `git status` reports it as
  modified, so line 33 refuses first. Driven: `chmod 000 START_HERE.md` → `REFUSE: the tree is not
  clean`.
- **Line 33's `[ -z "$(git status …)" ]`** reads a *failing* git as clean. Unreachable behind lines
  31–32, which have already exercised git successfully. Carried from round 2, unchanged.

---

## §21 — THE CARRIED ITEMS

| item | closed by the restructure? | does it still matter? |
|---|---|---|
| **F-4** — `NEVER_OPEN_SUBSTR` (`"DOSSIER"`, `".env"`) outside `PYSEAL`'s walls | **No.** Driven: a `DOSSIER-decoy791.md` **I created in my own copy** still draws `-- no sealed path (12 checked) and no never-open path (4 walls) in the package` | **Less than it did.** The restructure moved the backstop — the allowed-set `case` — **into PHASE 1**, so the refusal now fires with **0 dirty** where round 3 measured it firing with **3 files already written**. What remains is a printed claim broader than the check performed. Still one line, in the list the F-10 cure hardened |
| **F-9** — the land message is not re-wrapped | **No** — `land-msg-cure-draft.txt` was not touched (21:22:15). Re-measured on today's render: **subject 169 characters**, longest body line **167**, **27 lines over 80** | Cosmetic, and it is the text that lives in the history forever |
| **N-1** — "checked against all 12 entries of `SEALED` **before it was staged**" | **No** — draft untouched; the sentence is verbatim in today's render | Minor, and it is the banner door's. The check runs at fill time and again at window time, both after staging |
| **N-2** — "8 entries of the type it did not name and **1 of the type it did**", where `main`'s `LOG_TYPES` named **two** | **No** — draft untouched; verbatim in today's render | Minor, banner door's |
| **N-3** — `LANDDATE` is the fill's date; the log entry is stamped `datetime.now()` at window time | **No** — neither script changed on this point | **Acute.** It is **22:2x IST**. Today's render says `2026-09-10`; a window that opens after midnight stamps the entry `2026-09-11`. Re-running the fill immediately before the window closes this **and** F-17 — but F-17 should have a mechanism, not a habit |
| **N-4** — the gstack preflight named twice under two descriptions | **No** — draft untouched | Cosmetic, banner door's |
| **N-5** — the land message names **two** forks as his where the banner names **three** | **No** — draft untouched; re-confirmed in today's render | Minor; the commit message is the copy that persists |

---

## §22 — WHAT MUST CHANGE BEFORE THE WINDOW OPENS

1. **F-17 (blocking)** — bind `MAINSHA` the way the package is now bound. **Driven: the window
   prints `READY` over a banner asserting `13 removed` where the tree it just wrote says `53`.**
   The fill already measures the sha and discards it.
2. **F-18** — `test -r "$BANNER"` and `test -r "$MSG"` at lines 41–42. The fifth dead guard takes
   an unreadable land message all the way to `READY`.
3. **F-19** — replace `py_compile` with `ast.parse` (driven: same diagnosis, no bytecode), or move
   the `rm -rf` into the failure branch. The cure currently leaves a `__pycache__` in
   `build/cure/pkg/`.
4. **F-20** — copy the list PHASE 1 validated, and count the `cp`s. Driven: an unvalidated file
   reached the tree while line 255 printed a number that was not what it copied.
5. **F-21** — `test -r` fixes line 45's message; a `grep -q` on `$BANNER` at line 41 moves line
   297's condition to where it is decidable.
6. **F-4 (carried)** — add `NEVER_OPEN_SUBSTR` to the walls list, so line 107's claim is true.
7. **N-3 (carried, acute)** — re-run the fill immediately before the window; it is past 22:20 IST.
8. **N-6, N-7, N-8, F-9, N-1, N-2, N-4, N-5 (cosmetic / the banner door's)**.

---

## ACCOUNTING — ROUND 4

- **The four declared cures: all four confirmed, all four driven.** F-13 ✅ (seven pin cases; the
  round-3 attack refuses in PHASE 1 with the clone byte-identical), F-14 ✅ (both files compiled;
  the witness caught pre-copy — with the `__pycache__` leak of F-19), F-15 ✅ (seven cases, rc=0,
  rc=1 and rc=2 all read correctly), F-16 ✅ (**39 exit sites: 36 pre-write, 0 in PHASE 2, 3 in the
  read-back**).
- **56 fresh clones; 52 cases through the runner and 4 driven directly.** **39 exit sites, 37
  driven, all 37 fired** with the message they advertise. The 2 not driven: line 38 (the open-PR
  check, skipped by `LIBRATION_DRYRUN=1` by design) and line 193 (unreachable behind lines 31–32).
- **Refusals that can fire after a write: exactly three** — lines 291, 294 and 297, all in the
  read-back, all inherently post-write. **Every one of the 36 pre-write refusals I drove left
  `git status --porcelain --untracked-files=all` empty and both `HANDOFF_LOG.md` and `fix_plan.md`
  byte-identical.** Round 3's eight post-write refusals are all gone.
- **The happy path: `rc=0` on three fresh clones.** 6 dirty, `fix_plan +72 −0`,
  `HANDOFF_LOG +34 −0`, entry **367** words against a floor of 360, banner **757** words 0
  repeated, `guard_path has 9 call sites`, banner present 1, **no `__pycache__` anywhere**, and the
  banner's `+625 −13` matches the tree it made.
- **The fill is unchanged apart from the pins.** **19 `sys.exit` sites** — round 1's exact list,
  none added or removed. Three of its guards re-driven around the new write path; on every fill
  refusal **neither the banner nor the pins is created**, and a run without `--write` writes no
  pins. Its stdout and stderr are `cmp`-identical between the real script and my parameterised
  copy, and between rendering against the founder's checkout and against my clone.
- **New findings: five.** **F-17 (blocking** — the pins bind the package and not `main`; driven to
  `READY` over a number the tree does not support), **F-18** (the fifth dead guard — line 49 reads
  grep's error as a pass; driven to `READY` over an unreadable land message), **F-19** (the F-14
  cure leaks `__pycache__` into `build/` on the witness path), **F-20** (PHASE 2 re-enumerates;
  driven, an unvalidated file reached the tree and the copy count was false), **F-21** (two
  misleading refusal messages, both driven). Three nits: **N-6, N-7, N-8**. **Carried unfixed:**
  F-4 (cost reduced), F-9, N-1, N-2, N-3 (acute), N-4, N-5.
- **The founder's checkout:** `git status --porcelain --untracked-files=all` → **0 lines**, `HEAD`
  → **`2961a1f`**, branch → **`main`**. Untouched. All work in `/tmp/sd791/`. `cold-clone`,
  `awkward-clone`, `verify-clone`, `wdry`, `wdry-clone` and `cure-dry` were never touched, and no
  other agent's directory was entered. No sealed path, founder lane, sealed lane, `DOSSIER`,
  `crucible/ANSWERS`, `.env` or `~/Work/Libration Docs` was opened — **every walled case used a
  decoy I created in my own scratch copy**. No secret, token or person-datum was printed; the two
  retired strings were extracted by sentinel and counted, never quoted. **`build/banner-cure.txt`,
  `build/banner-cure-as-doored.txt`, `build/cure-package-pins.txt` and `build/land-msg-cure.txt`
  did not exist when I began and do not exist now.** The four tooling artifacts' sha256s and the
  staged package's four sha256s are unchanged from the moment I copied them. The `__pycache__` set
  under the real `build/` is **58 directories, none under `cure/pkg`, every one predating
  20:52:16** — byte-for-byte what round 3 recorded.

**The restructure is the real thing: the window now decides everything it can before it touches
the tree, and thirty-six refusals prove it on an untouched clone. The pins close the drift round 3
watched happen — on the package. The banner's numbers come from two places, and a `main` that
moves still takes this window to `READY` over a count the tree it just wrote does not support.**

SCRIPTS REFUSED

---

## ROUND 5 — THE BINDING ROUND

**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`. **Effort:** maximum.
**Date:** 2026-09-10. **Worker id:** `SPINE_TEST_WORKER=797` (mine alone; no container was
started — nothing here needed Postgres). **Scratch:** `/tmp/sd797/` — one `--no-hardlinks`
clone of the founder's checkout, one mirror of the tooling at `/tmp/sd797/W/`, **60 per-case
copies of that mirror**, **5 fill-case roots**, and **66 fresh `--shared` clones**.

**What changed since round 4, measured not assumed.** Round 4's report was written at **22:30**.
Both scripts under test have an mtime after it: `fill-banner-cure.py` (**22:31:51**) and
`free-tree-window-cure.sh` (**22:33:18**). The window is now **324 lines** (round 4: 302); the
fill still carries **exactly 19 `sys.exit` sites** — round 1's list, none added, none removed.
`banner-cure-draft.md` is still **21:42:24** and `land-msg-cure-draft.txt` still **21:22:15** —
**neither draft was touched**, so every carried draft item stands as rounds 3 and 4 left it.

**The staged package moved DURING this round, and I can date it.** When I began (22:37) the
package was round 4's: `d4f78faa…`/`37b10dfe…`. When I finished it was
`f7b5b138…` (`tools/session.py`, mtime **22:51:04**) and `e45e1a39…`
(`test_session_tool.py`, mtime **22:52:34**); `START_HERE.md` and `exchange/THE_HANDOFF.md`
are unmoved. The fill against the new bytes reads **`ADDLINES 717`, `DELLINES 14`, `TESTS
145`** where the old bytes read **625 / 13 / 142**. Everything below was driven against the
bytes I copied at 22:37 and pinned consistently; **the scripts I am doored on are byte-identical
to when I began** (`baac9e3c…`, `371ad54b…`, both re-verified at the foot of this report).
The consequence for the hand is the finding F-13 and F-17 exist for: **any banner filled before
22:51 is now stale, and the pins are what catches it.** A package rewritten mid-flight is not
hypothetical in this campaign — it happened inside a single door round.

**Method.** For the fill I rebuilt `/tmp/sd797/g/fill.py` — the real script with only its `W`
and `REPO` constants read from the environment, a **two-line** diff, printed in full at build
time — and **proved its stdout and stderr `cmp`-identical to the real fill** before using it;
rendering with `X_W`/`X_REPO` at my scratch gives markers `cmp`-identical to rendering against
the founder's checkout. For the window I used copies whose **only** difference from the original
is line 16 (`W=`), built by a script that **aborts unless `diff` reports exactly two changed
lines** — it did, every time. Two cases needed a second, declared edit (`FLOOR = 400`;
`clean clean` inside the entry literal); those asserted a **four**-line diff and the diff is
printed in full below. Where a case needed a pins file the fill would itself refuse to write, I
say so in the case line and used `/tmp/sd797/g/repin.sh`, **my own** six-line script that mimics
the fill's pin format with the same walk and filter. `build/banner-cure.txt`,
`build/banner-cure-as-doored.txt`, `build/cure-package-pins.txt` and `build/land-msg-cure.txt`
**did not exist when I began and do not exist now**; my renders, my pins and my doored snapshot
live under `/tmp/sd797/`.

---

## THE ROUND-5 VERDICT IN ONE PARAGRAPH

**All six declared cures are real, and I drove every one of them.** The pins now bind **`main`
as well as the package**: round 4's attack — fill, then move `main` — refuses in PHASE 1 with the
clone byte-identical, and so does the 40-line content version that took round 4 to `READY` over a
banner asserting `13 removed` where the tree said `53`. A malformed pins line is a `REFUSE:` line
and no longer a `ValueError`. Every input file is proved present, readable and non-empty before
anything reads it, so round 4's unreadable land message refuses at line 46 instead of riding to
`READY`. `ast.parse` replaces `py_compile` and writes **zero** bytes on the failure path — the
round-4 leak into `build/cure/pkg/tools/__pycache__/` is gone. PHASE 2 copies the list PHASE 1
captured: I re-drove the timed attack and **the sneak file stayed out of the tree while the count
line read "the 4 validated in PHASE 1 and no other."** The banner's date must be today, and four
date cases refuse. **The census holds: 46 exit sites — 1 in setup, 42 in PHASE 1, ZERO in PHASE
2, 3 in the read-back — with the first write to the repository at line 272.** 43 of the 46 are
driven and all 43 fired. **Nothing I found this round is blocking.** But two of the six declared
cures have a hole in the property they claim. **The temp files are NOT removed on every refusal**
— five PHASE-1 exits and every PHASE-2 abort leak the list, and two of them leak the entry too;
the `rm -f "$LIST"` guards only the four exits inside the validation loop. **The pre-write
sentinel check is not the post-write one**: a sentinel that straddles a paragraph break passes
PY4 and refuses at line 319 **with all six paths written**, under a message that blames the
insertion when the banner is at fault. **And there is a sixth dead guard**: PYPIN's unguarded
`open()` reads every staged file before the four `test -r` guards that are supposed to diagnose
an unreadable one, so all four are dead for the case they were written for — an unreadable
staged file is a bare `PermissionError` traceback, not a `REFUSE:` line. One more: **PHASE 2 can
abort mid-landing with no `REFUSE:` line at all** on two conditions PHASE 1 could decide with
`test -w`; driven, a read-only `fix_plan.md` leaves five dirty paths and a traceback.

---

## §23 — THE SIX DECLARED CURES, EACH DRIVEN

| # | declared cure | verdict |
|---|---|---|
| F-17 | `main` is pinned | ✅ **confirmed, seven ways** — the banner's numbers are now bound on both sides |
| F-18 | every input proved readable, grep's exit read | ✅ **confirmed, seven ways** |
| F-19 | `ast.parse` replaces `py_compile` | ✅ **confirmed** — zero bytes written, same diagnosis |
| F-20 | PHASE 2 copies the validated list | ✅ **confirmed** — the timed attack now fails; ⚠️ the cleanup half is false (F-24) |
| F-21 | the two misleading messages | ✅ **confirmed** for line 45; ⚠️ the sentinel half is not equivalent (F-22) |
| N-3 | the banner's date must be today | ✅ **confirmed, four ways** — with a sub-second residual, below |

### F-17 — the pins bind `main`. My round-4 attack refuses in PHASE 1 on an untouched tree.

`fill-banner-cure.py --write` now writes a first line `main  <sha40>`; `PYPIN` (lines 71–96)
splits on the two-space separator, treats `main` as the key rather than a path, refuses a line
that is neither shape, refuses a pins file with no `main` line, and compares
`git -C "$D" rev-parse main` to the pinned value **before** it compares the file sets.

| case | how driven | result | tree after |
|---|---|---|---|
| **`main` moved by an empty commit** (round 4's attack, re-driven) | `git commit --allow-empty` on the clone, `SHA` = the new head | ✅ `REFUSE: main is ea6bcbe but the banner was filled against 2961a1f — re-fill, re-door the banner, re-snapshot` | **0 dirty, byte-identical** |
| **`main` moved by 40 real lines onto `tools/session.py`** (round 4's exact content attack) | commit, `SHA` = `d553afd` | ✅ same refusal | **0 dirty, byte-identical** |
| pins with **no `main` line** | stripped it | ✅ `REFUSE: the pins carry no `main  <sha>` line — sixteen banner numbers are measured against main and nothing binds it` | **0 dirty** |
| **a malformed pins line** (one space, not two) | `…  START_HERE.md` → `… START_HERE.md` | ✅ `REFUSE: pins line 2 is not `<sha>  <path>` or `main  <sha>`: '…'` — **a `REFUSE:`, not round 4's `ValueError` traceback (N-6 closed)** | **0 dirty** |
| **`main` pinned and correct, the package moved** | appended a maker delta to the staged `tools/session.py` | ✅ `REFUSE: staged file(s) moved since the banner was filled: ['tools/session.py']` | **0 dirty** |
| the pins name a file no longer staged | added a `GHOST797.md` line | ✅ `REFUSE: the pinned set […] is not the staged set […] — re-fill` | **0 dirty** |
| a staged file not in the pins | deleted the `START_HERE.md` line | ✅ same refusal, both sets printed | **0 dirty** |

**Round 4's blocking finding is closed at the root, not narrowed.** The window's line 31 forces
the branch to be `main`, so `HEAD ≡ main`; line 32 binds `HEAD` to `$SHA`; `PYPIN` binds `main`
to the sha the fill measured. The hand's `$SHA` can no longer float free of the banner. Every one
of the twenty-eight markers is now bound: sixteen to `main` through the new line, the package
side through the four content hashes, and `LANDDATE` through the date check below. The happy path
prints `-- pins: main is 2961a1f and all 4 staged file(s) are the bytes the banner was filled
from` — a claim I re-derived rather than read.

### F-18 — every input proved readable first; the fifth dead guard is dead

Lines 44–48 loop over the banner, the land message, the pins and the doored snapshot with
`test -f`, `test -r`, `test -s` **before** `cmp`, before the placeholder grep, before the date
check. Lines 53–59 then capture grep's exit and accept only 0 (refuse, print the lines) and 1
(pass), refusing anything else with the rc in the message.

| case | result | tree after |
|---|---|---|
| **the land message unreadable** (round 4: rode to `READY` with all six paths written) | ✅ `REFUSE: …/land-msg-cure.txt is unreadable` | **0 dirty** |
| **the banner empty** | ✅ `REFUSE: …/banner-cure.txt is empty` | **0 dirty** |
| **the pins missing** | ✅ `REFUSE: …/cure-package-pins.txt is missing` | **0 dirty** |
| the pins unreadable | ✅ `REFUSE: … is unreadable` | **0 dirty** |
| the doored snapshot unreadable | ✅ `REFUSE: … is unreadable` | **0 dirty** |
| **a placeholder in the banner** | ✅ `REFUSE: a placeholder survives …` then `…/banner-cure.txt:15:__LEFTOVER__` | **0 dirty** |
| **a placeholder in the land message** | ✅ same, `…/land-msg-cure.txt:57:__STRAY_MARKER__` | **0 dirty** |

The offending lines are printed with file, line number and match, exactly as advertised.

**A note on the tool.** My interactive shell's `grep` is a `ugrep` wrapper carrying `-I`
(skip binary). The window runs under `bash`, which resolves `/usr/bin/grep`; I verified this from
inside a script (`command -v grep` → `/usr/bin/grep`) and re-ran every count that mattered
through `/usr/bin/grep` before quoting it. `/usr/bin/grep -q` matches through NUL bytes, so the
placeholder check cannot be blinded by a binary-looking banner.

### F-19 — `ast.parse`. Same diagnosis, zero bytes.

Lines 131–135 `test -r` each file, then run `python3 -c 'import ast, sys; ast.parse(…)'`.

| case | result | tree after | `__pycache__` under `$A` after |
|---|---|---|---|
| **the witness does not parse** (round 4: left a `.pyc` inside the package) | ✅ `SyntaxError: invalid syntax` at the right line, then `REFUSE: the staged packages/spine/tests/test_session_tool.py does not parse` | **0 dirty, byte-identical** | ✅ **0** |
| `tools/session.py` does not parse | ✅ `REFUSE: the staged tools/session.py does not parse` | **0 dirty, byte-identical** | ✅ **0** |
| both parse | ✅ `-- staged tools/session.py and its witness parse` | 6 dirty, correct | ✅ **0** |

**Zero `__pycache__` anywhere under my scratch `build/`, on every path, including the witness
path the cure was written for.** The declared cure is true as written.

### F-20 — PHASE 2 copies the list. The timed attack no longer reaches the tree.

Line 180 `mktemp`s `$LIST`; the validation loop appends each validated `$rel`; line 270 iterates
`< "$LIST"`; line 276 removes it; line 277 prints both counts.

**The round-4 attack, re-driven** with a watcher that dropped `SNEAK797.md` into the package the
instant PHASE 1 printed `-- package validated`:

```
-- package validated: 4 edits, every one in the allowed set, present in the tree, and different
   [watcher] dropped SNEAK797.md into $A
   overwrote exchange/THE_HANDOFF.md … tools/session.py … START_HERE.md … test_session_tool.py
-- package: 4 file(s) copied, the 4 validated in PHASE 1 and no other
   dirty paths: 6  (expected 6 …)
READY                                                          WINDOW rc=0
```

**`SNEAK797.md` was in the package throughout PHASE 2 and never reached the tree.** Round 4's
identical run copied five files, printed "4", and was caught only by the post-write dirty count.
The count line reads exactly the sentence the brief specifies, with N = 4.

The `rm -f "$LIST"` before each `exit 1` in the validation loop **does** fire — lines 186, 187,
189 and 192 all left `$TMPDIR` empty when driven. **The wider claim does not hold: see F-24.**

### F-21 — the unreadable banner, and the sentinel

**Line 45 (the `cmp` message).** Driven with `chmod 000` on the banner: the refusal is now
`REFUSE: …/banner-cure.txt is unreadable`, at line 46, **before `cmp` runs**. Round 4's
`REFUSE: the banner has changed since it was doored.` with a blank byte count is gone. A real
drift still reports both counts: `banner 4593 bytes / doored 4549 bytes`.

**Line 173 (the sentinel, checked in the banner).** Driven with the sentinel phrase altered in
both the banner and its doored snapshot:
`REFUSE: the banner does not carry its own sentinel phrase; the read-back would have nothing to
find`, at PY4, **0 dirty**. The guard is live. **But it does not make the post-write refusal mean
what its message says — see F-22.**

### N-3 — the banner's date

Lines 62–64 extract `YYYY-MM-DD` from the banner's first line and compare it to `date +%F`.

| case | result | tree after |
|---|---|---|
| **a banner dated yesterday** | ✅ `REFUSE: the banner is dated 2026-09-09 but today is 2026-09-10 — re-fill so the banner and the log entry share a day` | **0 dirty** |
| a banner dated tomorrow | ✅ same shape | **0 dirty** |
| **a first line with no date form** | ✅ `REFUSE: the banner's first line does not carry its date in the ⟢ YYYY-MM-DD · form` | **0 dirty** |
| the date present but pushed off line 1 | ✅ same refusal — the `sed` is anchored to line 1 | **0 dirty** |

**Can the check itself go wrong at midnight? No — the refusal is the right outcome, and I would
keep it.** A fill at 23:59 stamps `LANDDATE 2026-09-10`; a window at 00:01 computes
`date +%F = 2026-09-11` and refuses. That is correct, because `PYENTRY` stamps the log entry with
`datetime.now()` at *its* run time: without the check the banner in `fix_plan.md` would say one
day and the entry in `HANDOFF_LOG.md` the next, which is precisely what round 1's N-3 warned
about. The re-fill it demands costs three files and re-pins `main` as a side effect. Refusing a
correct-in-every-other-way landing at 00:01 is cheap; landing two dates is not.

**What it does not do is make the pair atomic.** The check reads the clock at line 64; `PYENTRY`
reads it again around line 215. **Measured on three fresh clones: process start to the entry's
stamp was the same second twice and one second once** — so the exposure is under a second rather
than the hours it was, but it is not zero. A window entered at 23:59:59.7 can still stamp
`2026-09-11` under a banner that said `2026-09-10`, and nothing downstream would catch it. **The
lazy close is one line in `PYENTRY`**: pass `$bdate` in and `if stamp[:10] != bdate: sys.exit(…)`
— the comparison then uses the very stamp that gets written, and the race disappears. Two smaller
notes: `date +%F` and `datetime.now().astimezone()` read the same local zone in the same process
environment, so they cannot disagree on the machine; and the fill's `datetime.date.today()` is
the *fill machine's* date, which matters only if the two ever run on different hosts.

---

## §24 — EVERY EXIT SITE, AND WHICH CAN FIRE AFTER A WRITE

**46 exit sites: 1 in setup, 42 in PHASE 1, ZERO in PHASE 2, 3 in PHASE 3.** Enumerated
programmatically against the phase headers (PHASE 1 at line 27, PHASE 2 at 267, PHASE 3 at 308).
The **first write to the repository is line 272** (`cp "$A/$rel" "$D/$rel"`). I read every line
of PHASE 1 for a write: the only two are the two `mktemp`s, which write into `$TMPDIR`. With
`py_compile` gone, **PHASE 1 no longer writes a byte anywhere but `$TMPDIR`** — and I verified
zero `__pycache__` under my scratch `build/` after every case.

| lines | block | count | can fire after a write? | driven |
|---|---|---|---|---|
| 23 | `${SHA:?…}` | 1 | no | ✅ |
| 31, 32, 33, 38, 40 | the world | 5 | no | ✅ ×4, ⛔ 38 (open-PR, skipped by `LIBRATION_DRYRUN=1` by design) |
| 45, 46, 47 | the four inputs | 3 | no | ✅ ×6 runs |
| 52 | banner ≠ doored | 1 | no | ✅ |
| 56, 58 | the placeholder grep | 2 | no | ✅ 56 ×2; **⛔ 58 now unreachable — see the note below** |
| 63, 64 | the banner's date | 2 | no | ✅ ×4 |
| 76, 83, 86, 91, 95 | `PYPIN` | 5 | no | ✅ ×7 |
| 106, 109, 112, 115, 121, 124 | `PYSEAL` | 6 | no | ✅ ×6 |
| 132, 134 | the parse loop | 2 | no | ✅ ×3 (**132 dead for an unreadable file — F-25**) |
| 144, 147 | `PYCURE` | 2 | no | ✅ ×2 |
| 152, 154, 155, 157 | the two documents | 4 | no | ✅ ×6 (**152 and 155 dead for an unreadable file — F-25**) |
| 171, 173 | `PY4` | 2 | no | ✅ ×2 |
| 186, 187, 189, 192 | the validation loop | 4 | no | ✅ ×5 |
| 202 | `PYANCHOR` | 1 | no | ✅ |
| 214, 257, 261 | `PYENTRY` | 3 | no | ✅ ×2; ⛔ 214 unreachable behind 31–32 |
| — | **PHASE 2, lines 267–306** | **0** | **no exit site exists** | — |
| 313, 316, 319 | the read-back | 3 | **YES — inherently** | ✅ ×3 |

**The claim holds. 43 of 46 driven, all 43 fired** with the message they advertise. The three not
driven: line 38 (skipped by the dry run by design; it needs a real `gh` against
`librationhq/platform`), line 214 (behind two `git` calls that have already succeeded), and line
58 — which is now **unreachable, and fails closed**: `grep` returns 2 only on a read error or an
invalid regex, the regex is a constant, and lines 45–47 have already proved both files present,
readable and non-empty. I tried to produce an exit 2 on a file that passes those three and could
not. It costs nothing and I would leave it.

**Every one of the 39 PHASE-1 refusals I drove left `git status --porcelain
--untracked-files=all` empty and all six paths byte-identical** — measured before and after each
run by a runner that fingerprints `git status` and the sha256 of `START_HERE.md`,
`exchange/THE_HANDOFF.md`, `fix_plan.md`, `packages/spine/tests/test_session_tool.py`,
`session/HANDOFF_LOG.md` and `tools/session.py`. The one exception is the `tree-dirty` case,
where the single pre-existing dirty path was unchanged.

**Two of the four PHASE-1 exits below line 193 now leak. And PHASE 2 is not incapable of
failing** — see F-23 and F-24.

**A structural consequence of the F-17 cure worth stating.** With `main` pinned to what the fill
measured and the tree required clean, several PHASE-1 refusals can no longer be reached by any
input the fill would produce: lines 186 and 187 both require a `main` the fill itself refuses
(a removed allowed path becomes an `added` file; a package file identical to `main`'s makes
`git diff --no-index --numstat` print nothing, which the fill refuses). I drove both with
**hand-written pins, declared**, to prove the guards are live: `REFUSE: START_HERE.md should
exist — this landing EDITS it` and `REFUSE: packages/spine/tests/test_session_tool.py is
byte-identical to the tree — an edit that changes nothing`, each **0 dirty**. They fail closed
and cost nothing; they are redundant now, not dead.

---

## §25 — THE HAPPY PATH

`LIBRATION_REPO=<clone> LIBRATION_DRYRUN=1 SHA=2961a1f`, against three fresh `--shared` clones of
a `--no-hardlinks` clone of the founder's checkout at `2961a1f`, with `fill --write` and the
doored snapshot made in my own scratch by a one-line `W=` edit to my own copies.

```
-- pins: main is 2961a1f and all 4 staged file(s) are the bytes the banner was filled from
-- no sealed path (12 checked) and no never-open path (4 walls) in the package
-- staged tools/session.py and its witness parse
-- staged LOG_TYPES carries 'landing'; guard_path has 9 call sites
-- staged START_HERE no longer carries tail -40; staged THE_HANDOFF names the sealed lane
-- banner prose: no duplication splice (757 words, 0 repeated); sentinel present
-- package validated: 4 edits, every one in the allowed set, present in the tree, and different
-- fix_plan anchor: present once
-- log entry generated and checked (367 words), type `landing`; not yet written
   overwrote … × 4
-- package: 4 file(s) copied, the 4 validated in PHASE 1 and no other
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
=== read-back ===
   fix_plan: +72 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY — gate with: …                                          WINDOW rc=0
```

| asked | measured |
|---|---|
| `rc=0` | ✅ **0**, three fresh clones (plus four more incidental clean runs on other cases) |
| 6 dirty | ✅ **6** — `START_HERE.md`, `exchange/THE_HANDOFF.md`, `fix_plan.md`, `packages/spine/tests/test_session_tool.py`, `session/HANDOFF_LOG.md`, `tools/session.py` |
| `fix_plan +72 −0` | ✅ **`72 0`** on all three |
| log `+34 −0` | ✅ **`34 0`** on all three |
| 367 words | ✅ **367**, floor 360 |
| banner present 1 | ✅ **1**, whole and wrap-safe |
| no `__pycache__` anywhere under `build/` | ✅ **0** in my scratch `build/`, **0** in every landed clone |

`session/STATE.toml` untouched. `python3 tools/session.py verify` (line 321, after the dirty
count) creates nothing. The informational `62 of 64 checks hold; 2 FAILED` is the same clone
artifact rounds 1–4 characterised. `$TMPDIR` was **empty after every happy-path run** — the list
and the entry are removed on the success path.

**The banner's own numbers still match the tree it made.** `git diff --numstat` over the four
package files sums to **`+625 −13`**, and the inserted block says *"In the rewritten files: 11
hunks, 625 lines added, 13 removed."* — measured on all three clones. **Against the package as it
stands at 22:52 those numbers are 717 and 14**, which is what the pins now refuse.

**`PY4` is not passing vacuously.** The rendered banner contains exactly one adjacent same-word
pair — `it.` / `It` — whose first token ends a full stop, so the boundary exemption is exercised
on every happy-path run; an injected `the the` refuses.

**Mechanical checks on the fresh renders — all clean.** Ten-digit ids: **0** in both files. The
two retired claim strings, extracted programmatically from the `A40-RETIRED-CLAIM` sentinels in
`packages/spine/tests/test_corpus.py` (5 sentinel occurrences; the three candidate literals of 23, 23 and 24 characters
beside them) and counted without printing: **0 of any of them in either file, raw and
unwrapped.** Strip rule: one
hit in each file, both about the *instrument's* refusals; the land message's one `door.yml` is a
filename.

**The fill's `--write` ordering is right, and I checked it rather than read it.** On three fill
refusals (an added package file, an unmeasured marker, a broken banner head) **none of the three
outputs is created** — banner, land message and pins all absent afterwards. A run **without**
`--write` writes nothing. The pins are written last, after both texts, so a failure there leaves a
banner with no pins, which the window refuses at line 45.

---

## §26 — WHAT DRIVING FOUND

### F-22 (SERIOUS) — the pre-write sentinel check is not the post-write one, and the post-write message says it is

`PY4` (line 172) tests the sentinel against `flat = " ".join(read().split())`, which collapses
**all** whitespace, paragraph breaks included. The read-back (line 317) unwraps with
`sed -E 's/^[[:space:]]*> ?//' | tr '\n' ' '`, which joins lines inside a paragraph with one
space but turns the `\n>\n` between two paragraphs into **two** spaces. The two checks are
therefore not the same predicate, and the pre-write one is the weaker.

**Driven** with the sentinel split across a paragraph break in the banner and its doored snapshot:

```
-- banner prose: no duplication splice (757 words, 0 repeated); sentinel present
…
   banner present whole and wrap-safe: 0
REFUSE: the banner was inserted but its sentinel phrase cannot be found in fix_plan.md when the
        blockquote is unwrapped — the insertion, not the banner, is at fault; all 6 paths are
        written, inspect before re-running
```

**Six dirty paths, and the message names the wrong culprit.** The insertion was faultless; the
banner was at fault, and it was decidable before the first copy. I confirmed the mechanism to the
byte: the unwrapped text reads `INSTRUMENT LEARNS<SP><SP>THE LANDING TYPE`, and adding `tr -s ' '`
to line 317 makes the count 1. **The fix is one flag** — `| tr -s ' '` — or, equivalently, have
`PY4` test the same unwrap the read-back uses. Today's banner does not have this shape (the
sentinel sits inside line 1), so this is a latent trap rather than a live one; but the declared
cure's claim — *"the post-write sentinel refusal can only mean the insertion failed"* — is false
as it stands, and the message asserts it to a hand looking at a half-written tree.

### F-23 (SERIOUS) — PHASE 2 can abort mid-landing with no `REFUSE:` line, on a condition PHASE 1 could decide

The window proves four files **readable** before it reads them (the F-18 cure) and proves nothing
**writable** before it writes. `fix_plan.md` is read by `PYANCHOR` and written by the insertion;
`session/HANDOFF_LOG.md` is **never touched in PHASE 1 at all** — not `test -f`, not `test -r`.
`chmod 444` on a tracked file does not dirty `git status` (measured: mode 444 → clean; mode 000 →
` M <path>`, which line 33 refuses).

**Driven, `chmod 444 fix_plan.md`:**

```
   overwrote … × 4
-- package: 4 file(s) copied, the 4 validated in PHASE 1 and no other
-- HANDOFF_LOG: one entry appended
PermissionError: [Errno 13] Permission denied: '…/fix_plan.md'
```

**Five dirty paths, no `REFUSE:` line, no read-back, and both temp files left behind.**

**Driven, `chmod 444 session/HANDOFF_LOG.md`:** four files copied, then `PermissionError` on the
append. **Four dirty paths.**

Round 4 wrote that PHASE 2's failure modes "all require an environment fault rather than a bad
input". That is true, and it is also true of a full disk, which would abort the `cp` loop the same
way. The point is narrower and sharper: **two of the four are decidable in PHASE 1 with the same
one-word test the F-18 cure already applies to the read side.** `test -w "$D/fix_plan.md"` and
`test -f`/`test -w "$D/session/HANDOFF_LOG.md"` beside `PYANCHOR` turn both into PHASE-1 refusals
on an untouched tree. As it stands, the restructure's headline property — *only the read-back can
fire after a write* — is true of the **exit sites** and not of the **failure modes**.

### F-24 (SERIOUS) — the temp files are not removed on every path; the declared cure covers four exits of nine

`rm -f "$LIST"` appears before the `exit 1` at lines 186, 187, 189 and 192 — the four inside the
validation loop — and nowhere else. There is **no `trap`**. `$LIST` is created at line 180 and
removed at line 276; `$ENTRY` is created at 207 and removed at 288. Every exit between 193 and
276 therefore leaks.

| refusal | driven as | `$TMPDIR` after |
|---|---|---|
| line 202, the `## Now` anchor | duplicated the anchor on `main`, re-filled against it | **1 leftover** — `cure-list.XXXXXX`, 97 bytes, mode 600 |
| line 257, a splice in the log entry | declared four-line edit (`clean clean`) | **2 leftovers** — the list **and** an empty `cure-entry.XXXXXX` |
| line 261, the entry below the floor | declared four-line edit (`FLOOR = 400`) | **2 leftovers** |
| F-23's two PHASE-2 aborts | `chmod 444` | **2 and 1 leftovers** |
| lines 186/187/189/192 | five cases | ✅ **0** — the declared `rm -f` does fire |
| the happy path | three clones | ✅ **0** |

Four exit sites can leak — 202, 214, 257, 261 — and so can every PHASE-2 abort. It is litter, not damage — the
files are mode 600, one holds four repository-relative paths and the other is empty or holds the
log entry text — but the brief's claim that they are "removed on every path, including refusals"
is **not true**. **The lazy fix is one line**, and it replaces all five existing `rm -f`s:
`trap 'rm -f "$LIST" "$ENTRY"' EXIT` immediately after line 180 (with `ENTRY=` pre-declared
empty), which covers the exits that exist and every one added later.

### F-25 (SERIOUS) — the sixth dead guard: four `test -r` on the package, all dead for the case they name

`PYPIN` computes `hashlib.sha256(open(os.path.join(A, p), "rb").read())` for **every** staged file
at line 93, unguarded, at line 67 of the script. The four `test -r` guards on package files —
line 132 (twice, for `tools/session.py` and the witness), line 152 (`START_HERE.md`) and line 155
(`exchange/THE_HANDOFF.md`) — all sit **below** it, at lines 131–157.

| case | round 4 | round 5, driven |
|---|---|---|
| staged `START_HERE.md` **unreadable** | `REFUSE: the staged START_HERE.md is unreadable` | ❌ `PermissionError: [Errno 13] Permission denied: '…/START_HERE.md'` — **a traceback, from `PYPIN` line 26 of the heredoc** |
| staged `THE_HANDOFF.md` **unreadable** | `REFUSE: … is unreadable` | ❌ `PermissionError` traceback |
| staged `tools/session.py` **unreadable** | — | ❌ `PermissionError` traceback |
| staged `START_HERE.md` **missing** (pins regenerated) | — | ✅ `REFUSE: the staged START_HERE.md is unreadable` |
| staged witness **missing** | — | ✅ `REFUSE: the staged packages/spine/tests/test_session_tool.py is missing or unreadable` |
| staged `THE_HANDOFF.md` **missing** | — | ✅ `REFUSE: the staged THE_HANDOFF.md is unreadable` |

So each of the four still fires on a **missing** file and none of them can fire on an
**unreadable** one — which is the word in their own message. Every case exits non-zero with the
tree byte-identical, so it **fails closed**; what is lost is the diagnosis, which is exactly what
F-15, F-18 and F-21 were written to protect. This is the same shape as those three, arriving by a
new route: the block added for F-13/F-17 reads the files before the block that checks they can be
read. **Two ways to fix it, both small:** move the `test -r` loop above `PYPIN`, or wrap
`PYPIN`'s read — `try: … except OSError as e: sys.exit("REFUSE: cannot read the staged %s: %s")`.

### Four nits

- **N-9.** Line 152's message says `the staged START_HERE.md is unreadable` for a file that is
  **absent**; line 132's says `is missing or unreadable`, which is right. Line 155 has the same
  wording as 152. Three words.
- **N-10.** Line 277 prints `$copied` and `$n` and never compares them. Under `set -e` they can
  only diverge if `$LIST` is truncated mid-loop, so it is not reachable today — but a line that
  asserts two numbers should refuse when they disagree rather than print a contradiction.
- **N-7 (carried).** The fill's usage docstring (line 10) still says `--write` writes
  `banner-cure.txt and land-msg-cure.txt`. It writes a third file, and now that third file
  carries `main`. The comment inside the block says so; the line a hand reads first does not.
- **N-8 (carried).** The fill still reads each staged file's bytes **three times** in one run —
  for the diff that produces the numbers, for the four `SHA_*` markers, and for the pins. The pins
  should come from the same read the numbers did, or they can certify a banner rendered from
  earlier bytes. Millisecond window; one dict. With `main` and the four hashes both pinned, the
  four `SHA_*` markers are wholly redundant and can go — the fill still prints them under
  `-- measured but unused in either draft`.

### Two scope statements, not findings

- **Nothing binds the banner's *text* to the drafts or to the fill.** The pins bind its
  *numbers*; the doored snapshot is the banner door's attestation of its *prose*. A banner edited
  after the fill and re-doored together passes — as several of my cases did, deliberately. That is
  the trust model, not a defect, but it is the reason the banner door and the scripts door are
  two doors.
- **The land message is never validated beyond the placeholder scan.** No duplication check, no
  word floor, no sentinel — and the `READY` line hands a hand `scripts/land.sh $MSG`. The drafts
  are the banner door's; F-9 below is the one that rides into the history forever.

---

## §27 — THE CARRIED ITEMS

| item | status | does it still matter? |
|---|---|---|
| **F-4** — `NEVER_OPEN_SUBSTR` (`"DOSSIER"`, `".env"`) outside `PYSEAL`'s walls | **STILL OPEN, cost unchanged from round 4.** Driven twice with decoys **I created in my own package copy**: a `DOSSIER-decoy797.md` and a `decoy797.env` both pass `-- no sealed path (12 checked) and no never-open path (4 walls) in the package` and are caught one block later by the allowed-set `case`: `REFUSE: … is outside what this landing may touch`, **0 dirty** | **Yes, but small.** `main`'s `tools/session.py` line 116 carries `NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")` beside the four `NEVER_OPEN` prefixes; the window reads only the four. The refusal happens in PHASE 1 on an untouched tree either way. What remains is a printed claim broader than the check performed — one line, in the list the F-10 cure hardened |
| **F-9** — the land message is not re-wrapped | **STILL OPEN.** `land-msg-cure-draft.txt` untouched (21:22:15). Re-measured on today's render: **subject 169 characters**, longest body line **167**, **27 lines over 80** — identical to round 4's measurement | Cosmetic, and it is the text that lives in the history forever. Unchanged from round 4 |
| **N-1** — "checked against all 12 entries of `SEALED` **before it was staged**" | **STILL OPEN.** Draft untouched; the phrase is verbatim in today's render, 1 occurrence | Minor, and it is the banner door's. The check runs at fill time and again at window time, both after staging |
| **N-2** — "8 entries of the type it did not name and **1 of the type it did**" | **STILL OPEN.** Verbatim in today's render: *"8 entries of the type it did not name and 1 of the type it did"*, where `main`'s `LOG_TYPES` named **two** (`pause` and `resume`) and the log carries 1 of one and 0 of the other | Minor, banner door's |
| **N-3** — the banner's date | **CLOSED as a mechanism**, with a sub-second residual and a one-line close for it (see §23) | Was acute; now a nit |
| **N-4** — the gstack preflight named twice under two descriptions | **STILL OPEN, and I can now quote both.** The banner calls it *"the preflight that depends on a harness's own directory"* among *"the questions that are his to rule"*, and five paragraphs later *"the gstack preflight"* among the four things the landing does not touch. Nothing tells a reader they are one defect | Cosmetic, banner door's |
| **N-5** — the count of the founder's forks | **STILL OPEN, and it is now a THREE-way disagreement inside one landing.** The banner names **three** as his (*"the boot ritual …, the preflight that depends on a harness's own directory, and the role that no code enforces"*); the land message names **two** (*"The report-only role and the boot ritual are the founder's to rule"*); and **the window's own log-entry literal, lines 244–247, names two** (*"Two defects are his forks …"*). The banner is the odd one out, and it is the copy that goes into `fix_plan.md` | **More than it did.** Round 4 had this as a two-artifact draft nit. One of the three parties is now generated by the window itself, so it is no longer only the banner door's to settle |
| **N-6** — a malformed pins line was a `ValueError` | **CLOSED.** Driven: `REFUSE: pins line 2 is not …` | — |

---

## §28 — WHAT MUST CHANGE BEFORE THE WINDOW OPENS

**Nothing found this round is blocking.** The honest happy path completes `rc=0` with every
number correct, and no input I could construct took this window to `READY` over a claim the tree
does not support. In order of what I would fix:

1. **Re-fill.** The staged package moved at **22:51:04** and **22:52:34**, mid-round; the numbers
   are now 717/14/145 where the banner I drove says 625/13/142. This is not a script defect — the
   pins refuse exactly this — but it is the state of the world as I close.
2. **F-25** — move the `test -r` loop above `PYPIN`, or wrap `PYPIN`'s `open()`. Four guards are
   dead for the word in their own message.
3. **F-23** — `test -w "$D/fix_plan.md"` and `test -f`/`test -w "$D/session/HANDOFF_LOG.md"`
   beside `PYANCHOR`. Driven: a read-only `fix_plan.md` leaves five dirty paths and a traceback
   with no `REFUSE:` line.
4. **F-24** — `trap 'rm -f "$LIST" "$ENTRY"' EXIT` after line 180, replacing all five `rm -f`s.
5. **F-22** — `| tr -s ' '` at line 317, so the pre-write and post-write sentinel checks are the
   same predicate and line 319's message is true when it fires.
6. **N-3 residual** — pass `$bdate` into `PYENTRY` and compare it to `stamp[:10]`, so the day is
   bound to the stamp that is written rather than to a clock read a second earlier.
7. **F-4 (carried)** — add `NEVER_OPEN_SUBSTR` to the walls list so line 125's claim is true.
8. **N-5 (carried, promoted)** — three artifacts of one landing, two counts. The window's own log
   entry is one of them.
9. **N-9, N-10, N-7, N-8, F-9, N-1, N-2, N-4 (cosmetic / the banner door's).**

---

## ACCOUNTING — ROUND 5

- **The six declared cures: all six confirmed, all six driven.** F-17 ✅ (seven pin cases; both
  round-4 `main`-moves refuse in PHASE 1 with the clone byte-identical; N-6 closed), F-18 ✅ (seven
  cases; the unreadable land message refuses at line 46 where round 4 watched it reach `READY`),
  F-19 ✅ (both broken-file cases refuse pre-copy with **zero** bytes written; the round-4
  `__pycache__` leak into `build/cure/pkg/` is gone), F-20 ✅ (the timed attack's sneak file never
  reached the tree; the count line reads *"the 4 validated in PHASE 1 and no other"*), F-21 ✅ (the
  unreadable banner is refused as unreadable before `cmp`; the sentinel is checked in the banner
  pre-write), N-3 ✅ (four date cases refuse; the refusal is the right outcome at midnight).
- **66 fresh clones, 60 per-case copies of the tooling, 5 fill-case roots.** **46 exit sites: 1
  setup, 42 PHASE 1, 0 PHASE 2, 3 read-back.** First write to the repository: line 272. **43 of 46
  driven, all 43 fired.** The three not driven: line 38 (open-PR, skipped by the dry run by
  design), line 214 (unreachable behind 31–32) and line 58 (unreachable, fails closed — I tried
  and could not produce a `grep` exit 2 on a file that passes `-f`, `-r` and `-s`).
- **Refusals that can fire after a write: exactly three** — lines 313, 316 and 319, all in the
  read-back, all inherently post-write, all driven. **Every one of the PHASE-1 refusals I drove
  left `git status --porcelain --untracked-files=all` empty and all six paths byte-identical.**
- **The happy path: `rc=0` on three fresh clones.** 6 dirty, `fix_plan +72 −0`,
  `HANDOFF_LOG +34 −0`, entry **367** words against a floor of 360, banner **757** words 0
  repeated, `guard_path has 9 call sites`, banner present 1, **no `__pycache__` anywhere**, `$TMPDIR`
  empty afterwards, and the banner's `+625 −13` matches the tree it made.
- **The fill is unchanged apart from the `main` line.** **19 `sys.exit` sites** — round 1's exact
  list. On every fill refusal **none of the banner, the land message or the pins is created**; a run
  without `--write` writes nothing. Its stdout and stderr are `cmp`-identical between the real
  script and my parameterised copy, and between rendering against the founder's checkout and
  against my clone.
- **New findings: four, none blocking.** **F-22** (the pre-write sentinel check is weaker than the
  post-write one; driven to a six-path write under a message that blames the wrong thing),
  **F-23** (PHASE 2 aborts mid-landing with no `REFUSE:` line on a condition `test -w` decides;
  driven twice, four and five dirty paths), **F-24** (the temp files leak on nine exits; the
  declared cure covers four), **F-25 — the sixth dead guard** (`PYPIN`'s unguarded read makes all
  four `test -r` guards on the package dead for an unreadable file; driven three times, each a
  bare traceback). Two nits: **N-9, N-10**. **Carried unfixed:** F-4 (cost unchanged), F-9, N-1,
  N-2, N-4, N-5 (promoted — the window's own log entry is now one of the disagreeing parties),
  N-7, N-8. **Closed:** N-6, and N-3 as a mechanism.
- **The founder's checkout:** `git status --porcelain --untracked-files=all` → **0 lines**, `HEAD`
  → **`2961a1f`**, branch → **`main`**. Untouched. All work in `/tmp/sd797/`. `cold-clone`,
  `awkward-clone`, `verify-clone`, `wdry*`, `cure-dry` and every other agent's `/tmp/sd*`
  directory were never entered. No sealed path, founder lane, sealed lane, `DOSSIER`,
  `crucible/ANSWERS`, `.env` or `~/Work/Libration Docs` was opened — **every walled and sealed case
  used a decoy I wrote in my own scratch copy**, including the `Dockerfile`, the `sheets/`
  decoy and both `NEVER_OPEN_SUBSTR` decoys. No secret, token or person-datum was printed; the two
  retired strings were extracted by sentinel and counted, never quoted.
  **`build/banner-cure.txt`, `build/banner-cure-as-doored.txt`, `build/cure-package-pins.txt` and
  `build/land-msg-cure.txt` did not exist when I began and do not exist now.**
  `fill-banner-cure.py` (`baac9e3c…`) and `free-tree-window-cure.sh` (`371ad54b…`) are
  **byte-identical to when I began**, as are `banner-cure-draft.md` and `land-msg-cure-draft.txt`.
  **The staged package is not:** `tools/session.py` and `test_session_tool.py` were rewritten by
  another hand at 22:51:04 and 22:52:34, recorded above. The `__pycache__` set under the real
  `build/` is **59 directories — 58 under `cure/work/*`, every one predating 20:52:16, and one new
  one at `build/__pycache__/doors-provenance.cpython-314.pyc` stamped 22:54:14, which is another
  tool's and not the cure tooling's. `build/cure/pkg` holds none.**

**The binding is finished: the banner's twenty-eight numbers are now tied to `main` and to the
package on both sides, and the attack that took round 4 to `READY` over a false count refuses in
PHASE 1 on an untouched clone. Forty-two exit sites decide everything they can before the first
copy, and PHASE 2 still has no exit of its own. What it has instead is two ways to die in the
middle without saying `REFUSE:`, and four guards that read the file before checking they may —
so the sixth dead guard is the one the fifth cure walked past on its way in.**

SCRIPTS REFUSED

---

## ROUND 6 — 2026-09-10 23:42 IST

**Model:** Claude Opus 5 (1M context) — `claude-opus-5[1m]`. **Effort:** maximum.
**Worker id:** `SPINE_TEST_WORKER=829` (mine alone; nothing here needed Postgres, so no
container was started). **Scratch:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sd6/` —
one mirror of the tooling at `sd6/W0/`, **81 per-case copies of that mirror**, **4 fill-case
roots**, and **82 fresh clones** copied from the template `…/tmp/cold-clone` (never modified).
Everything was driven on copies; the four tooling files, the drafts and the staged package were
never written to.

### The digests I measured

| file | sha256 (measured) | pinned prefix |
|---|---|---|
| `build/free-tree-window-cure.sh` | `de9ead9d53f6d67258807b00a472062f248af1f427cc9eb1240332b02ab6bfd2` | `de9ead9d53f62…` |
| `build/fill-banner-cure.py` | `5a736b9ea61c1d8307516f4f2282e6fbe8798d0184b59c89c6bce5c60a738705` | `5a736b9ea61c5…` |
| `build/banner-cure-draft.md` | `27953143b95d66d70c898f5ae04efc68fa49e53b74e8dd3f74e5c0f776fc9f31` | `27953143b95d1…` |
| `build/land-msg-cure-draft.txt` | `8569f16fe9e44a40a9ab4d92361bc6681b90dda5bee2efdc677504c235b58901` | `8569f16fe9e41…` |

**All four match the pinned prefix on its first twelve characters.** The coordinator's correction
— that the thirteenth character of each pinned prefix is the digest's **64th** character, from a
bad `cut` — **checks out on all four**, and I verified it rather than accepting it: the 64th
characters are `2`, `5`, `1`, `1`, which are exactly the four thirteenth characters as pinned.
So the four files are the ones the coordinator meant, and no digest is a mismatch.

**Staged package at start (and, unchanged, at end):** `f7b5b138…` `tools/session.py`,
`13b6694c…` `packages/spine/tests/test_session_tool.py`, `a1db347c…` `START_HERE.md`,
`a4b31ff3…` `exchange/THE_HANDOFF.md`. **No package file moved while I worked**, so every marker
I quote was measured on those bytes. For the record the witness *had* moved since round 5 closed
(round 5 ended on `e45e1a39…`, mtime 22:52:34; mine is `13b6694c…`, mtime **23:07:56**), and both
drafts were rewritten at **23:12:10** — round 5 saw them untouched at 21:42/21:22. The window is
now **347 lines** (round 5: 324); the fill is **208**.

### Method

The fill was driven through `sd6/g/fill.py` — the real script with only its `W` and `REPO`
constants read from the environment, a **two-line** diff printed in full — proved **`cmp`-identical
in stdout and stderr** to the real fill before use. The window was driven through per-case copies
whose only difference from the original is line 16 (`W=`), built by a maker script that **aborts
unless `diff` reports exactly one changed line**; it did, every time. Four cases needed a second,
**declared** edit (`FLOOR = 400`; `clean clean` in the entry literal; `bdate=2026-09-09` after
line 64; `tr -s ' '` removed from line 340) and each such diff is printed in full below. Where a
case needed pins the fill would itself refuse to write, I used **my own** `repin.sh` (a `find`
walk) or `repin.py` (the fill's own `os.walk`), and I say which in the case line.
`build/banner-cure.txt`, `build/banner-cure-as-doored.txt`, `build/cure-package-pins.txt` and
`build/land-msg-cure.txt` **did not exist when I began and do not exist now**; every render, pin
and doored snapshot of mine lives under `sd6/`.

---

## THE ROUND-6 VERDICT IN ONE PARAGRAPH

**Eleven of the thirteen declared cures are real and I drove every one of them; two are partial.**
F-25 is closed four ways with the advertised `REFUSE: staged <p> cannot be read (Permission
denied)` and round 5's bare `PermissionError` traceback is gone. F-4 is closed at the root, not
narrowed: `NEVER_OPEN_SUBSTR` is parsed symmetrically, both a `DOSSIER` decoy and a `.env`-named
decoy now refuse **inside `PYSEAL`** as never-open paths rather than one block later, and the
print line reads `(4 walls, 2 name substrings)`. F-22 is closed and I proved the mechanism both
ways: the same straddling banner reaches `rc=0`/6 dirty/`present: 1` on the shipped window and
reproduces round 5's six-path write when I remove `tr -s ' '` from line 340 in a declared copy.
F-23's `test -w` fires on `chmod 444` for both files it covers, 0 dirty. F-24's `trap` is the
window's **only** `rm -f` and it cleared `$TMPDIR` on all four refusals below the `mktemp` and on
every abort I could force. N-3's residual, N-9, N-10, N-5, N-1, N-2, N-7 and the FLOOR comment
all confirm; **N-10 I drove for real**, with a fork-free watcher that cut the list mid-landing:
`REFUSE: copied 2 file(s) but PHASE 1 validated 4`. **N-4 is partial** — the banner names the
preflight twice and only the first carries the qualifier, though both now say "gstack preflight",
which is the disagreement round 5 actually raised. **F-9 is partial** — the re-wrap works, the
subject and trailer are untouched, but two body lines are 81 and 82 **bytes** (80 characters).
**The census grew to 54 exit sites — 1 setup, 49 PHASE 1, ONE in PHASE 2, 3 in the read-back —
with the first repository write at line 296. 49 of 54 driven, all 49 fired with the message they
advertise.** The new PHASE-2 site is N-10's own assertion, and it is now **a fourth refusal that
can fire after a write**. **And round 5's F-23 is only half cured: PHASE 2 can still abort
mid-landing with no `REFUSE:` line**, because the writability loop guards two of the six paths the
window writes and none of the four package targets — driven, a read-only `START_HERE.md` in the
tree leaves two dirty paths and a bare `cp: … Permission denied`. One more: **the window checks
the package against the tree's wall list and never against the staged one**, so a staged
`tools/session.py` that cuts `NEVER_OPEN` from four walls to one rides to `READY` — under a line
that prints "4 walls".

---

## §29 — THE THIRTEEN DECLARED CURES, EACH DRIVEN

| # | declared cure | verdict |
|---|---|---|
| 1 | **F-25** — `PYPIN` hashes inside `try/except OSError` | ✅ **CONFIRMED**, four ways |
| 2 | **F-4** — `NEVER_OPEN_SUBSTR` parsed symmetrically; walls include the substrings | ✅ **CONFIRMED**, five ways |
| 3 | **F-22** — the read-back's unwrap gains `tr -s ' '` | ✅ **CONFIRMED**, and the counterfactual proves the mechanism |
| 4 | **F-23** — `-f`/`-r`/`-w` on `fix_plan.md` and `session/HANDOFF_LOG.md` | ✅ **CONFIRMED for the two files named** — ⚠️ the property it claims is still false for the other four (F-26) |
| 5 | **F-24** — `ENTRY=""`, one `trap`, the five inline `rm -f` gone | ✅ **CONFIRMED**, four refusals + two aborts, `$TMPDIR` clean every time |
| 6 | **N-3 residual** — `PYENTRY` refuses `stamp[:10] != BDATE` | ✅ **CONFIRMED**, pre-write, 0 dirty |
| 7 | **N-9** — the two `test -r` messages say `missing or unreadable` | ✅ **CONFIRMED**, three ways |
| 8 | **N-10** — `[ "$copied" -eq "$n" ]` | ✅ **CONFIRMED, DRIVEN FOR REAL** (not a declared edit) |
| 9 | **N-5** — three artifacts, three forks | ✅ **CONFIRMED** — all three quoted below |
| 10 | **N-1 / N-2 / N-4 / N-7** | ✅ N-1, ✅ N-2, ⚠️ **N-4 PARTIAL**, ✅ N-7 |
| 11 | **F-9** — the land message re-wrapped at 80 | ⚠️ **PARTIAL** — 80 characters, but 82 bytes on two lines |
| 12 | **FLOOR** — the comment says the entry "runs 377 words" | ✅ **CONFIRMED** — measured **377** on three fresh clones |
| 13 | **N-8** — carried, not fixed | ✅ still three reads; carried, cosmetic |

### 1. F-25 — `PYPIN`'s guarded read. Four unreadable staged files, four `REFUSE:` lines.

`chmod 000` on each staged file in my package copy, one at a time. Round 5 got a bare
`PermissionError` traceback from heredoc line 26 on three of these.

```
REFUSE: staged tools/session.py cannot be read (Permission denied)
REFUSE: staged packages/spine/tests/test_session_tool.py cannot be read (Permission denied)
REFUSE: staged START_HERE.md cannot be read (Permission denied)
REFUSE: staged exchange/THE_HANDOFF.md cannot be read (Permission denied)
```

**All four: `rc=1`, 0 dirty, `$TMPDIR` clean.** The message is the one advertised, with the
`strerror` interpolated. The four `test -r` guards below `PYPIN` are still dead for an unreadable
file — they can no longer be *reached* by one — but that no longer costs a diagnosis, which is
what F-25 was about. They remain live for a **missing** file (N-9, below).

### 2. F-4 — the substrings are now walls, and the parse is symmetric

`main`'s and the staged `tools/session.py` both carry `NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")`
beside the four `NEVER_OPEN` prefixes; `PYSEAL` now reads all three constants and refuses on an
absent or empty one, and line 134 tests `any(w in p for w in substr)` as well as the walls.

| case | driven as | result | tree |
|---|---|---|---|
| a `DOSSIER` decoy, **pins not regenerated** | `DOSSIER-decoy806.md` written by me in my own package copy | ⚠️ **the pins-set check fires first**: `REFUSE: the pinned set […] is not the staged set ['DOSSIER-decoy806.md', …] — re-fill` | 0 dirty |
| the same decoy, **pins regenerated** (`repin.sh`, mine) | — | ✅ `-- pins: main is 2961a1f and all 5 staged file(s) are…` then **`REFUSE: the package touches never-open path(s): ['DOSSIER-decoy806.md']`** | 0 dirty |
| a `.env`-named decoy, pins regenerated | `decoy806.env`, mine | ✅ `REFUSE: the package touches never-open path(s): ['decoy806.env']` | 0 dirty |
| `NEVER_OPEN_SUBSTR` **absent** from the tree's `tools/session.py` | committed on the clone, repinned | ✅ `REFUSE: could not read NEVER_OPEN_SUBSTR from tools/session.py` | 0 dirty |
| `NEVER_OPEN_SUBSTR = ()` | same | ✅ `REFUSE: NEVER_OPEN_SUBSTR parsed to an empty set` | 0 dirty |

**So: the pins-set check does fire first, and the substring check IS reachable once the pins are
regenerated for the decoy package.** Round 5's cost is paid — the decoys used to slip past
`PYSEAL` and get caught one block later by the allowed-set `case`. Every walled and sealed case
here used a decoy **I wrote in my own scratch copy**; I opened no `DOSSIER`, no `.env`, no sealed
lane, no founder lane, no `sheets/`, no `crucible/ANSWERS`.

### 3. F-22 — the two predicates are now the same, and I proved it both ways

Line 340 now reads `sed -E 's/^[[:space:]]*> ?//' fix_plan.md | tr '\n' ' ' | tr -s ' ' | grep -c …`.

**Straddling banner, shipped window.** I split the sentinel across a paragraph break in my
rendered banner and its doored snapshot, so line 1 ends `…THE INSTRUMENT LEARNS THE` and the next
paragraph opens `LANDING TYPE, THE WALL HOLDS AGAINST…`:

```
-- banner prose: no duplication splice (763 words, 0 repeated); sentinel present
   fix_plan: +76 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY                                                                   rc=0
```

**The same banner, `tr -s ' '` removed** (declared four-line diff, printed in full):

```
340c340
< present=$(sed -E 's/^[[:space:]]*> ?//' fix_plan.md | tr '\n' ' ' | tr -s ' ' | grep -c 'THE INSTRUMENT LEARNS THE LANDING TYPE' || true)
---
> present=$(sed -E 's/^[[:space:]]*> ?//' fix_plan.md | tr '\n' ' ' | grep -c 'THE INSTRUMENT LEARNS THE LANDING TYPE' || true)
```
```
   banner present whole and wrap-safe: 0
REFUSE: the banner was inserted but its sentinel phrase cannot be found in fix_plan.md when the
blockquote is unwrapped — the insertion, not the banner, is at fault; all 6 paths are written
                                                        rc=1, SIX dirty paths
```

**Round 5's exact failure, reproduced by removing the one flag, and gone with it.**

**The opposite direction.** Sentinel altered in banner *and* doored snapshot: `REFUSE: the banner
does not carry its own sentinel phrase; the read-back would have nothing to find` — at `PY4`,
**0 dirty**, pre-write.

**One more probe, because the two predicates are not textually identical.** `PY4` uses Python's
`str.split()`, which collapses **Unicode** whitespace; `tr -s ' '` squeezes only ASCII spaces.
I put a **U+00A0** inside the sentinel in the banner and its snapshot — so the ASCII sentinel is
**not** in the banner at all (`raw ASCII sentinel present: False`, 1 NBSP). `PY4` said `sentinel
present`; the insertion's own `" ".join(para.split())` normalised the NBSP to a space, so
`fix_plan.md` holds **0** NBSPs and the read-back counted **1**. **The two agree**, because the
insertion can only ever put ASCII spaces and newlines into the block. I could not construct an
input on which they disagree.

### 4. F-23 — `test -w` fires for the two files it covers

```
REFUSE: fix_plan.md is not writable — PHASE 2 would abort after the package is copied
REFUSE: session/HANDOFF_LOG.md is not writable — PHASE 2 would abort after the package is copied
```
Both on `chmod 444`, both **0 dirty**, both **before** the first copy — where round 5 measured
five and four dirty paths and a `PermissionError` with no `REFUSE:` line.

**And the two the brief asked me to note.** `chmod 000 fix_plan.md` shows ` M fix_plan.md` in
`git status`, so **line 33 fires first**: `REFUSE: the tree is not clean:`. A deleted
`session/HANDOFF_LOG.md` shows ` D`, and **line 33 fires first** likewise. So lines 214 (`test -f`)
and 215 (`test -r`) are **unreachable behind the clean-tree check** on any tree line 33 admits.
They fail closed and cost nothing; they are redundant, not dead. **See F-26 for the half of this
cure that is missing.**

### 5. F-24 — one `trap`, and it fires on every path I could reach

```
192  ENTRY=""
193  LIST="$(mktemp "${TMPDIR:-/tmp}/cure-list.XXXXXX")"
194  trap 'rm -f "$LIST" "$ENTRY"' EXIT
```
`rm -f` occurs **exactly once in the whole window** — inside the trap. The five inline `rm -f`s
round 5 counted are gone.

| refusal | driven as | `$TMPDIR` after |
|---|---|---|
| line 223, the `## Now` anchor | anchor duplicated and **committed** on the clone, then **re-filled against it** | ✅ **0** |
| line 281, a splice in the entry | declared 4-line diff: `"- **tree** \`clean clean at %s…\`"` → `REFUSE: the generated log entry says ['clean'] twice in a row` | ✅ **0** |
| line 285, the floor | declared 4-line diff: `FLOOR = 400` → `REFUSE: the generated log entry is 377 words; well-formed is at least 400` | ✅ **0** |
| line 238, the midnight guard | declared 3-line diff (below) | ✅ **0** |
| **a PHASE-2 abort** (F-26's `cp` failure, two paths already written) | `chmod 444` on a package target in the tree | ✅ **0** |
| line 300, the list cut mid-copy | the real race (N-10, below) | ✅ **0** |
| the happy path | three fresh clones | ✅ **0** |

**Round 5's nine leaking exits are all covered.** `$TMPDIR` held no `cure-list.*` or
`cure-entry.*` before or after **any** window run in this round, and `/tmp` held none after
the `TMPDIR`-unset run.

### 6. N-3 residual — the day is now bound to the stamp that gets written

Declared 3-line diff (`bdate` forced after the check that would otherwise refuse it):
```
64a65
> bdate=2026-09-09   # DECLARED scripts-door edit: drive PYENTRY's midnight guard
```
```
REFUSE: the log entry would be stamped 2026-09-10 but the banner is dated 2026-09-09 — midnight
passed between the two checks; re-fill                       rc=1, 0 dirty, pre-write
```
`PYENTRY` compares the very stamp it is about to write. Round 5's sub-second race is closed.

### 7. N-9 — `missing or unreadable`

Lines 144, 164 and 167 all carry the new wording; driven with the staged file **removed** and the
pins regenerated by `repin.py` (the fill's own walk):

```
REFUSE: the staged START_HERE.md is missing or unreadable
REFUSE: the staged THE_HANDOFF.md is missing or unreadable
REFUSE: the staged packages/spine/tests/test_session_tool.py is missing or unreadable
```
All **0 dirty**.

### 8. N-10 — DRIVEN FOR REAL, not by a declared edit

I set `TMPDIR` to a directory of my own so no other agent's temp file could be touched, and ran a
**fork-free** bash watcher that polled for the window's own `cure-list.*` and truncated that same
inode to two lines the instant it held four:

```
   [watcher 23:24:50.949219000] cut the list from 4 lines to 2
-- log entry generated and checked (377 words), type `landing`; not yet written
   overwrote exchange/THE_HANDOFF.md
   overwrote tools/session.py
REFUSE: copied 2 file(s) but PHASE 1 validated 4 — the list was cut mid-copy; 2 path(s) are
written, inspect before re-running                    rc=1, 2 dirty, $TMPDIR clean
```

**The guard is real, the count and the path count in the message are both right, and the trap
still cleaned up.** Round 5's N-10 said the line "asserts two numbers and never compares them";
it compares them now, and I did not need a declared edit to see it. **Note for the census:
this is a refusal that fires AFTER a write and is not one of the read-back's three.**

### 9. N-5 — three artifacts, three forks. All three quoted.

- **banner:** *"…including the questions that are his to rule: the boot ritual that routes a cold
  hand out of the repository, the gstack preflight that depends on a harness's own directory, and
  the role that no code enforces."*
- **land message:** *"The report-only role, the boot ritual and the gstack preflight are the
  founder's to rule; the self-source hole is a limit door.yml discloses in its own header."*
- **the window's log-entry literal, read back out of a landed clone's `session/HANDOFF_LOG.md`:**
  *"Three defects are his forks and are not fixed here: the boot ritual that routes a cold hand
  out of the repository, the gstack preflight that depends on a harness's own directory, and the
  report-only role that no code enforces."*

**Three, three and three.** Round 5's three-way disagreement is settled.

### 10. N-1, N-2, N-4, N-7

- **N-1 — CONFIRMED.** The banner now reads *"No sealed path is touched: the fill checks the
  package against all 12 entries of `tools/session.py`'s own `SEALED`, and the window checks
  again."* Both halves are true of the code: the fill checks at line 48, `PYSEAL` checks again.
  Round 5's *"before it was staged"* is gone.
- **N-2 — CONFIRMED, and I re-derived it against `main` rather than reading it.** The banner and
  the land message both read *"…carries 8 entries of the one type it did not name, `landing`, and
  1 of a type it did, `pause`…"*. Measured on `main`: `LOG_TYPES` = `['pause', 'resume']`; the
  log's real header types are **`{'pause': 1, 'landing': 8}`** over 9 headers. So `landing` is
  indeed **the one** type it did not name, `pause` is **a** type it did (`resume` has zero
  entries, which is why "a" and not "the" is the right article), and both numbers are the fill's
  own `LANDINGENTRIES`/`PAUSEENTRIES`/`LOGTYPESOLD`.
- **N-4 — PARTIAL.** The banner names the preflight **twice** and only the first carries the
  qualifier: *"…the gstack preflight that depends on a harness's own directory…"* and, five
  paragraphs later, *"It does not touch the self-source hole, the report-only role, the boot
  ritual or the gstack preflight."* So the declared cure as worded — *"in both places the banner
  names it"* — **is not true of the second place**. What round 5's N-4 actually complained of
  *is* cured: the two mentions no longer carry **two different descriptions**, both now say
  "gstack preflight", and a reader can tell they are one defect. Cosmetic, and the banner
  door's.
- **N-7 — CONFIRMED.** The fill's usage line now reads `# write banner-cure.txt,
  land-msg-cure.txt and cure-package-pins.txt`.

### 11. F-9 — the re-wrap, measured

| asked | measured |
|---|---|
| body lines ≤ 80 | ⚠️ **≤ 80 characters — yes**, max 80. **In bytes: two lines over** — line 23 is **82 bytes / 80 chars**, line 42 is **81 / 79**. Both carry an em dash (3 bytes in UTF-8); `textwrap.fill(…, 80)` counts characters |
| subject unchanged | ✅ **`diff` against the draft's line 1: identical**, 169 characters. House style confirmed independently: the six most recent subjects on `main` run 131–217 |
| trailer two lines intact | ✅ paragraph 8 of 9 is `Co-Authored-By: …` + `Claude-Session: …`, unwrapped, two lines |
| no placeholder | ✅ `grep -conE '__[A-Z][A-Z0-9_]*__'` → **0** in both rendered files |
| the window's splice check still passes | ✅ `-- banner prose: no duplication splice (763 words, 0 repeated); sentinel present` on every clean run |

Round 5's *"longest body line 167, 27 lines over 80"* is gone. The re-wrap produced **9
paragraphs**: subject (1 line, untouched), seven body paragraphs re-wrapped, trailer (2 lines,
untouched). **I also ran `PY4`'s exact duplication predicate over the land message myself, which
the window never does: 608 words, 0 duplicates, the same `it.`/`It` boundary-exempt pair the
banner has.** The re-wrap introduced no splice.

### 12. FLOOR — the comment is true

`FLOOR = 360   # MEASURED, not guessed: the entry is a static literal and runs 377 words.`
Measured on three fresh clones: **`-- log entry generated and checked (377 words)`**, all three.
The comment's number is the number.

### 13. N-8 — carried, cosmetic

The fill still opens each staged file's bytes at three separate sites (lines 74/114/131 for the
text, 152 for the `SHA_*` markers, 206 for the pins). Unchanged; carried; the pins and the numbers
can still, in principle, come from two different reads a millisecond apart. Round 5's note that
the four `SHA_*` markers are now wholly redundant stands — the fill still prints them under
`-- measured but unused in either draft`.

---

## §30 — EVERY EXIT SITE, AND WHICH CAN FIRE AFTER A WRITE

**54 exit sites: 1 in setup, 49 in PHASE 1, ONE in PHASE 2, 3 in the read-back.** Enumerated
programmatically against the phase headers (PHASE 1 at line 27, PHASE 2 at 291, PHASE 3 at 331),
counting `exit 1`, `sys.exit(` and the `${SHA:?…}`. Round 5 counted 46; the eight new sites are
line 97 (F-25), 124 and 127 (F-4), 214/215/216 (F-23), 238 (N-3 residual) and **300 (N-10)**.
**The first write to the repository is line 296** (`cp "$A/$rel" "$D/$rel"`). PHASE 1 writes
nothing anywhere but `$TMPDIR` — the two `mktemp`s — and I measured **zero `__pycache__`** under
my scratch `build/` after every run.

| lines | block | count | after a write? | driven |
|---|---|---|---|---|
| 23 | `${SHA:?…}` | 1 | no | ✅ |
| 31, 32, 33, 38, 40 | the world | 5 | no | ✅ ×4, ⛔ **38** (open PR — skipped by `LIBRATION_DRYRUN=1` by design; **NOT DRIVEN, it needs the network** against `librationhq/platform`) |
| 45, 46, 47 | the four inputs | 3 | no | ✅ ×3 |
| 52 | banner ≠ doored | 1 | no | ✅ |
| 56, 58 | the placeholder grep | 2 | no | ✅ 56; ⛔ **58 not driven** — round 5's characterisation carried verbatim: *"unreachable, and fails closed"* |
| 63, 64 | the banner's date | 2 | no | ✅ ×2 |
| 76, 83, 86, 91, 97, 101 | `PYPIN` | 6 | no | ✅ ×9 (97 ×4) |
| 112, 115, 118, 121, 124, 127, 133, 136 | `PYSEAL` | 8 | no | ✅ ×9 |
| 144, 146 | the parse loop | 2 | no | ✅ ×2 |
| 156, 159 | `PYCURE` | 2 | no | ✅ ×2 |
| 164, 166, 167, 169 | the two documents | 4 | no | ✅ ×5 |
| 183, 185 | `PY4` | 2 | no | ✅ ×2 |
| 200, 201, 203, 206 | the validation loop | 4 | no | ✅ ×4 |
| 214, 215, 216 | the writability loop | 3 | no | ✅ **216 ×2**; ⛔ **214 and 215 unreachable behind line 33** (driven: both conditions show ` M`/` D` and line 33 fires first) |
| 223 | `PYANCHOR` | 1 | no | ✅ |
| 235, 238 | `PYENTRY` (head, day) | 2 | no | ✅ **238**; ⛔ **235 unreachable behind 31–32** |
| 281, 285 | `PYENTRY` (splice, floor) | 2 | no | ✅ ×2 |
| **300** | **PHASE 2 — `copied` ≠ `n`** | **1** | **YES** | ✅ **driven for real; 2 paths written** |
| 336, 339, 342 | the read-back | 3 | **YES — inherently** | ✅ ×3, **all three on the shipped window** |

**49 of 54 driven, all 49 fired with the message they advertise.** The five not driven: **38**
(needs the network), **58** (round 5: unreachable, fails closed — carried, I did not re-attempt),
**214** and **215** (unreachable behind the clean-tree check — I drove both conditions and line 33
fires first), and **235** (unreachable behind lines 31–32).

**Refusals that can fire AFTER a write: FOUR, not three.** Lines 336, 339 and 342 in the
read-back, and **line 300 in PHASE 2** — new this round with the N-10 cure. Round 5's headline
*"PHASE 2 has no exit of its own"* is no longer true, and the change is an improvement: what used
to be a printed contradiction is now a refusal that names how many paths are written. All four
driven:

- **line 336** — a concurrent writer truncated `fix_plan.md` mid-landing:
  `REFUSE: this landing deleted 17615 line(s) from fix_plan.md; it is APPEND-ONLY` (rc=1, 6 dirty).
- **line 339** — a watcher created an untracked file during PHASE 2:
  `dirty paths: 7  (expected 6 …)` → `REFUSE: dirty paths 7 != expected 6` (rc=1, 7 dirty).
- **line 342 — driven on the SHIPPED window**, no declared edit: a Python watcher altered one
  letter of the sentinel in `fix_plan.md` between the insertion and the grep. `fix_plan: +74 -0`,
  `dirty paths: 6`, `banner present whole and wrap-safe: 0`, then the refusal. (Two earlier,
  slower watchers lost the race; the third won.) **On the shipped bytes I could not reach 342
  with any banner `PY4` admits — which is exactly what the F-22 cure claims.**
- **line 300** — above.

**Every PHASE-1 refusal I drove left the clone at 0 dirty** except the two where the tree was
deliberately dirty first (`chmod 000`, deleted log), where the single pre-existing path was
unchanged.

---

## §31 — THE HAPPY PATH

Three fresh clones of the template at `2961a1f`, `LIBRATION_DRYRUN=1 SHA=2961a1f`, with the fill
and the doored snapshot made in my own scratch by the one-line `W=` edit.

```
-- DRY RUN: skipping the open-pull-request check
-- pins: main is 2961a1f and all 4 staged file(s) are the bytes the banner was filled from
-- no sealed path (12 checked) and no never-open path (4 walls, 2 name substrings) in the package
-- staged tools/session.py and its witness parse
-- staged LOG_TYPES carries 'landing'; guard_path has 9 call sites
-- staged START_HERE no longer carries tail -40; staged THE_HANDOFF names the sealed lane
-- banner prose: no duplication splice (763 words, 0 repeated); sentinel present
-- package validated: 4 edits, every one in the allowed set, present in the tree, and different
-- fix_plan anchor: present once
-- log entry generated and checked (377 words), type `landing`; not yet written
   overwrote exchange/THE_HANDOFF.md … tools/session.py … START_HERE.md … test_session_tool.py
-- package: 4 file(s) copied, the 4 validated in PHASE 1 and no other
-- HANDOFF_LOG: one entry appended
-- banner inserted at the top of ## Now
=== read-back ===
   fix_plan: +74 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY — gate with: …                                                    WINDOW rc=0
```

| asked | measured |
|---|---|
| `rc=0` | ✅ **0**, three fresh clones (plus a dozen more incidental clean runs) |
| 6 dirty | ✅ **6** — `START_HERE.md`, `exchange/THE_HANDOFF.md`, `fix_plan.md`, `packages/spine/tests/test_session_tool.py`, `session/HANDOFF_LOG.md`, `tools/session.py` |
| `fix_plan +N −0` | ✅ **`+74 −0`** on all three |
| `HANDOFF_LOG +M −0` | ✅ **`+35 −0`** on all three |
| banner present 1 | ✅ **1**, whole and wrap-safe |
| no `__pycache__` | ✅ **0** under my scratch `build/`, **0** under the real `build/cure/pkg`, **0** new anywhere under the real `build/` |
| `$TMPDIR` free of `cure-*` | ✅ **0** before and after every run, and `/tmp` **0** after the `TMPDIR`-unset run |
| the package numbers match the banner | ✅ `git diff --numstat` over the four package files sums to **`+717 −14`** on all three clones, and the inserted block reads *"In the rewritten files: 11 hunks, **717** lines added, **14** removed."* |

Entry **377** words against a floor of 360. Banner **763** words, 0 repeated — `PY4` is not
passing vacuously: the render carries exactly one adjacent same-word pair, `it.` / `It`, whose
first token ends a full stop, so the boundary exemption is exercised on every run, and an injected
`the the` refuses. `session/STATE.toml` untouched. The informational
`62 of 64 checks hold; 2 FAILED` at line 344 is the clone artifact rounds 1–5 characterised (the
`STATE` row about `campaign.repo` naming another checkout, plus the ordinary post-landing dirty
tree).

**Mechanical checks on the fresh renders — all clean.**
- **Strip rule** — `grep -inE 'draft|door|refus|coordinat|maker|this hand|I (found|drove|ran|wrote)'`
  over both rendered files returns **three** lines: banner line 5 and land-message line 24, both
  the *instrument's* own refusal (*"It refused loudly when a checkpoint was absent"*), which is a
  finding, and land-message line 54, where `door.yml` is a filename. **No sentence is about
  drafts, about doors as process, or about the coordinator's conduct.**
- **The two retired claim strings** — extracted programmatically from the `A40-RETIRED-CLAIM`
  sentinels in `packages/spine/tests/test_corpus.py` (**5** sentinel occurrences; six candidate
  literals of 12, 13, 23, 24, 57 and 60 characters beside them) and counted **without printing**:
  **0 occurrences of any of them in either file, raw and unwrapped.**
- **Ten-digit ids** — `grep -coE '[0-9]{8,}'`: **0** in both files.

**The fill is deterministic.** Three consecutive `--write` runs against the same package and the
same `main` produced **byte-identical** `banner-cure.txt`, `land-msg-cure.txt` and
`cure-package-pins.txt`, and all three are byte-identical to the render the happy path used.

---

## §32 — WHAT DRIVING FOUND

### F-26 (SERIOUS) — PHASE 2 still aborts mid-landing with no `REFUSE:` line. The F-23 cure guards two of the six paths the window writes.

Lines 213–217 test `-f`, `-r`, `-w` on `fix_plan.md` and `session/HANDOFF_LOG.md`. The window
writes **six** paths. The other four — `tools/session.py`,
`packages/spine/tests/test_session_tool.py`, `START_HERE.md`, `exchange/THE_HANDOFF.md` — are
tested for existence (`[ -f "$D/$rel" ]`, line 200) and difference (`cmp -s`, line 201) and
**never for writability**. `chmod 444` on a tracked file does not dirty `git status`, so line 33
admits it.

**Driven, `chmod 444 START_HERE.md` in the clone (git status clean beforehand: `[]`):**

```
-- fix_plan anchor: present once
-- log entry generated and checked (377 words), type `landing`; not yet written
   overwrote exchange/THE_HANDOFF.md
   overwrote tools/session.py
cp: /…/clones/newa/START_HERE.md: Permission denied
                                          rc=1, TWO dirty paths, no REFUSE: line, no read-back
```

**Two paths written, a bare `cp` error, no `REFUSE:`, no read-back, and the hand is left with a
half-copied package.** This is F-23's shape exactly — round 5 graded it SERIOUS and the
coordinator cured it for the two files it named. **The `trap` did fire** (`$TMPDIR` clean), so
F-24 covers this abort; what is missing is the refusal.

**The lazy fix is one line, inside a loop that already exists.** Line 200 already runs
`[ -f "$D/$rel" ]` over exactly the four paths PHASE 2 will copy: add `[ -w "$D/$rel" ] || {
echo "REFUSE: $rel is not writable — PHASE 2 would abort after the package is copied"; exit 1; }`
beside it. That makes the restructure's headline property — *only the read-back can fire after a
write* — true of the **failure modes** and not only of the exit sites, for every path but the
environment faults (a full disk aborts the `cp` loop the same way, and always will).

### F-27 (SERIOUS) — the wall check reads the tree's `tools/session.py`; this landing **rewrites** `tools/session.py`. A staged file that guts `NEVER_OPEN` rides to `READY` under a line that prints "4 walls".

`PYSEAL` line 109 reads `os.path.join(D, "tools", "session.py")` — **`$D` is the repository**, not
`$A`. All nine references to `SEALED`, `NEVER_OPEN` and `NEVER_OPEN_SUBSTR` in the window read the
tree's copy. Nothing anywhere compares the **staged** copy's three constants to `main`'s.

**Driven.** I cut the staged `tools/session.py`'s wall list from four prefixes to one
(`NEVER_OPEN = ("/sheets/",)`), repinned with the fill's own walk, and ran the shipped window:

```
-- no sealed path (12 checked) and no never-open path (4 walls, 2 name substrings) in the package
-- staged LOG_TYPES carries 'landing'; guard_path has 9 call sites
READY — gate with: …                                        rc=0, 6 dirty
```
```
wall list in the tree AFTER the run:
  116:NEVER_OPEN = ("/sheets/",)
```

**The "4 walls" it printed are the walls it was about to replace.** No refusal, no warning, and
the tree afterwards names one wall where it named four.

**What backstops it, measured rather than assumed.** The staged witness
`packages/spine/tests/test_session_tool.py` mentions `SEALED` **18** times — including
`self.assertEqual(len(session.SEALED), 12)` — and mentions `NEVER_OPEN` **0** times and
`NEVER_OPEN_SUBSTR` **0** times. So a package that gutted `SEALED` would be caught by the gate;
a package that guts `NEVER_OPEN` has **no assertion in the witness this very landing stages**.
And the window's own informational `verify` at line 344 does **not** see it: measured side by side
just now, the honest landed clone and the gutted landed clone **both** read
`62 of 64 checks hold; 2 FAILED`.

**Two hedges I am carrying deliberately.** *First:* **the live package does not have this shape.**
I read all three constants out of the staged `tools/session.py` and they are identical to `main`'s
— `SEALED` 12 entries, `NEVER_OPEN` four prefixes, `NEVER_OPEN_SUBSTR` `("DOSSIER", ".env")`.
This is a latent trap, not a live one, exactly as round 5 said of F-22 before grading it SERIOUS.
*Second:* **I did not drive `scripts/land.sh`.** The window hands off to the gate and the gate is
out of my scope; I can say only that nothing I could measure catches it — not the window, not the
staged witness, not `session.py verify`. If the gate asserts over `NEVER_OPEN` somewhere I did not
look, the cost drops to the printed claim being broader than the check.

**The lazy fix is four lines in `PYCURE`**, which already reads the staged file: parse the three
constants out of `$A/tools/session.py` as well and refuse unless each is a superset of the tree's.

### Seven nits

- **N-11 (NIT).** A pins file that names the same path **twice** is silently accepted — `pinned[right] = left`, last line wins. **Driven:** an all-zeros hash for `tools/session.py` inserted *above* the real one, and the window reached `READY`, rc=0, 6 dirty. The **binding is not weakened** (the line that binds is always the last one, so a decoy above the truth changes nothing, and a decoy below it refuses as `moved`), and the fill never emits a duplicate. What is missing is a word: a malformed pins file passes without one.
- **N-12 (NIT).** The date check binds only the **first** `⟢ YYYY-MM-DD ·` on line 1. **Driven:** a banner whose first line reads `**⟢ 2026-09-10 · ⟢ 2026-01-01 · THE INSTRUMENT LEARNS…` reached `READY`, rc=0, 6 dirty, with the second, contradictory date inserted into `fix_plan.md` verbatim. The banner door's, and cosmetic.
- **N-13 (NIT).** The staged package is enumerated by **two different rules**: `os.walk` (the fill, `PYPIN`, `PYSEAL`) counts symlinks-to-files; `find "$A" -type f` (the validation loop, and therefore PHASE 2's list) does not. **Driven both ways.** With a `find`-shaped pins file the mismatch surfaces as `REFUSE: the pinned set […3 paths…] is not the staged set […4 paths…]`; with pins from the fill's own walk it surfaces as **`REFUSE: expected exactly 4 edits; got 3`** — the right outcome (0 dirty, nothing copied) under a message that names the wrong cause. Nothing says "a package entry is a symlink". Fails closed on every route I found; a symlink can never reach the tree, because the copy loop only ever iterates `find`'s list.
- **N-14 (NIT).** If `mktemp` cannot create the list — `TMPDIR` unwritable or absent — the window dies under `set -e` with `mktemp`'s own message and **no `REFUSE:` line**. Driven twice: `mktemp: mkstemp failed on …/roTMP/cure-list.CsWeeE: Permission denied` and `… No such file or directory`. **0 dirty, pre-write, fails closed.** With `TMPDIR` **unset** the `${TMPDIR:-/tmp}` fallback works and the happy path completes with `/tmp` left clean.
- **N-15 (NIT).** Two consequences of `textwrap.fill(…, 80)` counting characters: the two land-message lines noted under F-9 are 81 and 82 **bytes**; and the trailer test is `"Co-Authored-By:" in p`, so a body paragraph that merely quoted that string would be left unwrapped.
- **N-16 (NIT).** Line 342's message still asserts *"the insertion, not the banner, is at fault"*. **Driven on the shipped window by a concurrent third party**, where neither the banner nor the insertion was at fault. With F-22 in place the banner is now correctly exonerated (`PY4` proved it carried the sentinel); what remains over-claimed is the other half of the sentence.
- **N-17 (NIT).** A `*.pyc` dropped into the staged package is invisible to **every** check — both walks filter it — and is never copied. **Driven:** `junk806.pyc` in the package, `rc=0`, 6 dirty, and the file did not reach the tree. It is the one file type that can sit in the staged package wholly unexamined. Harmless as it stands.

### Four probes that refused my premise, recorded because I predicted a break

- **CRLF drafts.** I expected the land message's `mtext.strip("\n").split("\n\n")` to see one giant paragraph under CRLF and silently skip the F-9 re-wrap. **Wrong:** Python opens the drafts in text mode with universal newlines, so `\r\n` is already `\n` by the time the fill sees it. Driven for **both** drafts: the renders are **byte-identical** to the LF renders.
- **A CRLF pins file.** Same reason — `open(PINS, encoding="utf-8")` is text mode. `rc=0`, 6 dirty, nothing to report.
- **U+00A0 inside the sentinel.** Handled; the two predicates agree (see F-22 above).
- **`$D` and `$A` with a space in the path.** The founder's real checkout is `…/Libration AI Platform`. Driven both: a clone at `…/clones/space clone` and a campaign mirror at `…/cases/space case` each reached `READY` with 6 dirty. `${f#$A/}` survives a space.

### Two more, driven, no finding

- **`SHA` given as the full 40-char sha:** `REFUSE: HEAD 2961a1f != 2961a1fc765f772e78a2f90fc3c31dd2ec3be7fe`. Fails closed; the usage line says `SHA=<7hex of main>`.
- **A clone on a detached `HEAD`:** `git branch --show-current` is empty, `REFUSE: not on main`. 0 dirty.
- **A staged file replaced by a DIRECTORY.** `START_HERE.md` as a directory: `REFUSE: the staged START_HERE.md still carries tail -40, or could not be read (grep rc=2)` — the F-18 rc capture earns its keep. `tools/session.py` as a directory: an `IsADirectoryError` on stderr followed by `REFUSE: the staged tools/session.py does not parse` — fails closed, message slightly wrong.

### One correction to my own conduct, recorded because it changes what I can claim

My case-builder named its clones after the case, and cases `c1`, `c2`, `c3` **overwrote the three
happy-path clones of the same name**, resetting them to the template. I caught it when a
`verify` comparison came out impossible. **Everything I quote for the happy path was re-measured
afterwards on three freshly named clones (`hp1`, `hp2`, `hp3`)** and is what is tabulated in §31.
One intermediate claim died with it: I had briefly read a `1 FAILED` vs `2 FAILED` delta as
evidence that `verify` notices a gutted `NEVER_OPEN`. **It does not** — measured properly, the
honest landed clone and the gutted landed clone both read `62 of 64 checks hold; 2 FAILED`, which
is why F-27 is graded as it is.

---

## §33 — THE CARRIED ITEMS

| item | status |
|---|---|
| **F-4** | **CLOSED.** Substrings are walls; both decoys refuse inside `PYSEAL`; the parse is symmetric both ways |
| **F-9** | **PARTIAL.** Body re-wrapped to 80 **characters**; two lines are 81/82 bytes; subject deliberately unshortened (house style, 131–217 on `main`); trailer intact |
| **F-22** | **CLOSED**, and the counterfactual reproduces round 5's six-path write |
| **F-23** | **HALF CLOSED.** True of the two files it names; false of the four package targets — **F-26** |
| **F-24** | **CLOSED.** One `trap`, zero leaks on every run |
| **F-25** | **CLOSED**, four ways |
| **N-1, N-2, N-5, N-7, N-9, N-10** | **CLOSED**, each driven or re-derived against `main` |
| **N-3 residual** | **CLOSED.** The day is bound to the stamp that is written |
| **N-4** | **PARTIAL** — cured in substance, not in the words the brief claims |
| **N-8** | **CARRIED**, cosmetic, unchanged |
| **Nothing binds the banner's *text* to the drafts** | **CARRIED scope statement**, unchanged. The pins bind its numbers; the doored snapshot is the banner door's attestation of its prose |
| **The land message is never validated beyond the placeholder scan** | **CARRIED scope statement.** No duplication check, no word floor, no sentinel — I ran `PY4`'s predicate over it myself and it is clean, but the window does not |

---

## §34 — WHAT I WOULD FIX BEFORE THE WINDOW OPENS

1. **F-26** — one line beside line 200: `[ -w "$D/$rel" ] || REFUSE`. Driven: two dirty paths and a bare `cp:` error today.
2. **F-27** — four lines in `PYCURE`: parse the **staged** `SEALED`/`NEVER_OPEN`/`NEVER_OPEN_SUBSTR` and refuse unless each is a superset of the tree's. Driven: a one-wall package reaches `READY` under a line that prints "4 walls".
3. **N-4** — three words in the banner's last paragraph, if the coordinator meant the claim literally.
4. **N-15** — `textwrap.fill(…, 78)` if bytes are what matter; otherwise nothing.
5. **N-11 through N-17** — cosmetic, each one line or none.

---

## ACCOUNTING — ROUND 6

- **The thirteen declared cures: eleven CONFIRMED, two PARTIAL, every one driven.** F-25 ✅ (four
  unreadable staged files, four `REFUSE:` lines, 0 dirty), F-4 ✅ (five cases; both decoys refuse
  inside `PYSEAL`; the pins-set check does fire first and the substring check **is** reachable once
  the pins are regenerated), F-22 ✅ (straddling banner `rc=0`/`present: 1`; the same banner with
  `tr -s ' '` removed reproduces round 5's six-path write; absent sentinel refuses pre-write),
  F-23 ✅ **for the two files named** (both `chmod 444` cases, 0 dirty) — and the clean-tree check
  fires first on `chmod 000` and on a deleted log, as the brief anticipated, F-24 ✅ (one `trap`,
  the only `rm -f` in the file; four refusals below the `mktemp` plus two aborts, `$TMPDIR` clean
  every time), N-3 residual ✅ (pre-write, 0 dirty), N-9 ✅ ×3, N-10 ✅ **driven for real**, N-5 ✅
  (three artifacts, three forks, all quoted), N-1 ✅, N-2 ✅ (re-derived against `main`: types
  `{'pause': 1, 'landing': 8}`, `LOG_TYPES = ['pause','resume']`), N-4 ⚠️ **PARTIAL**, N-7 ✅,
  F-9 ⚠️ **PARTIAL** (80 characters, 82 bytes), FLOOR ✅ (**377**, comment says 377), N-8 carried.
- **81 per-case tooling copies, 82 fresh clones, 4 fill-case roots.** **54 exit sites: 1 setup,
  49 PHASE 1, 1 PHASE 2, 3 read-back.** First repository write: **line 296**. **49 of 54 driven,
  all 49 fired.** Not driven: **38** (needs the network — `LIBRATION_DRYRUN=1` with an open PR is
  **NOT DRIVEN** for that reason), **58** (round 5: unreachable, fails closed — carried verbatim,
  not re-attempted), **214** and **215** (unreachable behind the clean-tree check — I drove both
  conditions and line 33 fired first), **235** (unreachable behind 31–32).
- **Refusals that fire after a write: FOUR** — 336, 339, 342 in the read-back and **300 in
  PHASE 2**, new this round. All four driven, and **342 was driven on the shipped window** by a
  concurrent third-party edit; with the F-22 cure I could not reach it with any banner `PY4`
  admits. **One failure mode still aborts after a write with no `REFUSE:` line at all — F-26.**
- **The happy path: `rc=0` on three fresh clones.** 6 dirty, `fix_plan +74 −0`,
  `HANDOFF_LOG +35 −0`, entry **377** words against a floor of 360, banner **763** words 0
  repeated, `guard_path has 9 call sites`, `(4 walls, 2 name substrings)`, banner present 1,
  `$TMPDIR` and `/tmp` free of `cure-*`, **no `__pycache__` anywhere**, and the banner's
  `+717 −14` matches `git diff --numstat` over the four package files on all three clones. Strip
  rule: three hits, two the instrument's own refusal, one the filename `door.yml`. Retired claim
  strings: **0** of any candidate in either file, raw and unwrapped, counted without printing.
  Ten-digit ids: **0**. The fill is byte-deterministic across three runs.
- **New findings: two SERIOUS, seven NITs, none blocking.** **F-26** (PHASE 2 aborts mid-landing
  with no `REFUSE:` line on the four package targets the F-23 cure did not cover; driven, two
  dirty paths and a bare `cp:` error), **F-27** (the wall check reads the tree's
  `tools/session.py` while the landing rewrites it; a staged file cutting `NEVER_OPEN` from four
  walls to one reaches `READY` — hedged twice: **the live package does not have this shape**, and
  **I did not drive the gate**). Nits **N-11** … **N-17**, each driven.
- **The founder's checkout:** `git status --porcelain` → **0 lines** (and `--untracked-files=all`
  → **0**), `HEAD` → **`2961a1f`**, branch → **`main`**. Untouched: every command against it was
  `git -C … rev-parse/show/ls-tree/status` or a read. No sealed path, founder lane, sealed lane,
  `DOSSIER`, `crucible/ANSWERS`, `.env`, `sheets/` or `~/Work/Libration Docs` was opened —
  **every walled and sealed case used a decoy I wrote in my own scratch copy**, including the
  `Dockerfile` decoy and both `NEVER_OPEN_SUBSTR` decoys. No secret, token or person-datum was
  printed; the retired strings were extracted by sentinel and counted, never quoted. No model
  call, no GitHub post, no network.
  **`build/banner-cure.txt`, `build/banner-cure-as-doored.txt`, `build/cure-package-pins.txt` and
  `build/land-msg-cure.txt` did not exist when I began and do not exist now.**
  `free-tree-window-cure.sh` (`de9ead9d…`), `fill-banner-cure.py` (`5a736b9e…`),
  `banner-cure-draft.md` (`27953143…`) and `land-msg-cure-draft.txt` (`8569f16f…`) are
  **byte-identical at end to what I measured at start**, and so is the whole staged package —
  `f7b5b138…`, `13b6694c…`, `a1db347c…`, `a4b31ff3…` at both ends. **No maker delta landed while
  I worked**, so every marker I quote was measured on those bytes.
  **`__pycache__` census:** `find build -name __pycache__ -newer <my start marker>` → **0**;
  **59** in total under `build/`, all predating my marker, and **0** under `build/cure/pkg`.
  Measured before I appended this section, **six** files under the real
  `build/` were newer than my marker and **none was mine** — `free-tree-window-evidence2.sh`,
  two `evidence2/doors/*`, `manifest2/doors/*`, `evidence2/pkg/evidence/verify/README.md`
  and `cure/MAKER-REPORT.md`, all other hands'. **This file is the seventh, and it is mine** —
  the one write this round makes, and the only one it is permitted. That census is a
  timestamp, not a final count: other hands were writing under `build/` throughout my round
  (ten files were newer than my marker by the time I closed), which is why the digests above,
  measured at both ends, are the claim and the file count is not.
  **Scratch `…/tmp/sd6/` removed at the close of this round.** I entered no other directory under
  `…/tmp/` except to copy `cold-clone`, which I never modified.

**The cures are real: five findings and eight notes closed in one pass, and the two the
coordinator only half-fixed are half-fixed in the same direction — outward from the file the fix
was written for. F-23 taught the window to ask whether it may write, and it asks about two of the
six paths it writes. `PYSEAL` learned to read three constants instead of two, and reads all three
out of the copy this landing is about to overwrite. Both cures are correct where they look; both
stop looking one file short.**

SCRIPTS REFUSED

---

## ROUND 7 — 2026-09-11 00:00 IST

**Model:** Claude Opus 5 (1M context). **Effort:** maximum. **Worker id:** `SPINE_TEST_WORKER=829`
(mine alone; no Postgres container was started). **Scratch:**
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/sd7/` — one mirror of the tooling at `sd7/W0/`,
**72 per-case copies**, **2 fill-case roots**, and **76 fresh clones** copied from
`…/tmp/cold-clone` (never modified). Everything driven on copies.

### Digests (sha256, first 16)

| file | start | end | coordinator's pin |
|---|---|---|---|
| `free-tree-window-cure.sh` | `891b421d996b2ffb` | `891b421d996b2ffb` | `891b421d996b2ffb` ✅ |
| `fill-banner-cure.py` | `07752afce157c26b` | `07752afce157c26b` | `07752afce157c26b` ✅ |
| `banner-cure-draft.md` | `27953143b95d66d7` | `27953143b95d66d7` | `27953143b95d66d7` ✅ |
| `land-msg-cure-draft.txt` | `8569f16fe9e44a40` | `8569f16fe9e44a40` | `8569f16fe9e44a40` ✅ |

**All four match, at both ends.** Window **386** lines (round 6: 347); fill **208** (same count,
different bytes).

**The staged package, start and end:** `f7b5b13847323801` `tools/session.py` (22:51:04),
`13b6694cc0ebdbc1` `packages/spine/tests/test_session_tool.py` (23:07:56),
`a1db347c82c67872` `START_HERE.md`, `a4b31ff3b9c17107` `exchange/THE_HANDOFF.md`.
**Maker delta 3 did not land while I worked — no package file moved**, so every marker I quote
was measured on those bytes. (A moved package is the pins' business, as the brief says; I drove
that guard anyway at line 121.)

**Method** unchanged from round 6: the fill through a copy differing only in its `W`/`REPO`
constants, **proved `cmp`-identical in stdout AND stderr** to the real fill before use; the window
through per-case copies built by a script that **aborts unless `diff` reports exactly one changed
line**. Four cases needed a second, **declared** edit (`bdate=2026-09-09` inserted after line 82;
`clean clean` in the entry literal; `FLOOR = 400`; and one botched first attempt at the midnight
guard, discarded and redone) — each diff printed below. Pins the fill would refuse to write came
from my own `repin.py`, which mimics the fill's `os.walk`. **The five render inputs —
`banner-cure.txt`, `land-msg-cure.txt`, `cure-package-pins.txt`, `banner-cure-as-doored.txt` and
the new `land-msg-cure-as-doored.txt` — did not exist when I began and do not exist now.**

---

## THE ROUND-7 VERDICT IN ONE PARAGRAPH

**All ten declared cures are real and I drove every one of them, both ways.** F-26 refuses on
`chmod 444` for **all four** staged destinations, 0 dirty, where round 6 got two dirty paths and a
bare `cp:` error. F-27 refuses a staged `tools/session.py` that guts `NEVER_OPEN`, `SEALED` **or**
`NEVER_OPEN_SUBSTR`, and **passes a list that is reordered but equal** — `triple()` sorts, so the
check binds the set and not the spelling. N-11, N-13, N-17, N-14, N-16, N-12 and both halves of
M-15 all fire with the advertised message and 0 dirty; M-13's `break_on_hyphens=False` leaves
**zero** lines ending in a hyphen and every path and hyphenated name intact on one line; M-14's
PHASE 2 header names its one refusal. **The census grew to 63 sites — 1 setup, 58 PHASE 1, 1
PHASE 2, 3 read-back — first repository write at line 335; 57 of 63 driven, all 57 fired.** The
six not driven are the open-PR check (network) and five I proved **unreachable**, including line
244, whose every route is now caught earlier. **Nothing new is blocking or serious.** Two MINOR:
the F-27 block's own unguarded `open()` takes a directory-shaped `tools/session.py` to a bare
traceback where round 6 printed a `REFUSE:` — the fifth time in this campaign a new block has read
a file above the block that diagnoses it — and a **relative** `$TMPDIR` passes the new N-14 check
and puts the window's temporaries **inside the repository**, driven to a post-write
`REFUSE: dirty paths 8 != expected 6` whose number the tree no longer shows by the time an
operator looks. Three nits.

---

## §35 — THE TEN DECLARED CURES, EACH DRIVEN

| # | cure | verdict |
|---|---|---|
| 1 | **F-26** — `[ -w "$D/$rel" ]` in the validation loop | ✅ **CONFIRMED**, four ways |
| 2 | **F-27** — the staged triple must equal the tree's | ✅ **CONFIRMED**, four ways (three gut, one reorder) |
| 3 | **N-11** — a path pinned twice | ✅ **CONFIRMED** |
| 4 | **N-13 + N-17** — symlink / bytecode refuse by name | ✅ **CONFIRMED**, three ways |
| 5 | **N-14** — `$TMPDIR` must be a writable directory | ✅ **CONFIRMED**, three ways — ⚠️ see N-18 |
| 6 | **N-16** — the read-back's message | ✅ **CONFIRMED**, driven on the shipped window |
| 7 | **N-12** — exactly one `⟢`-date | ✅ **CONFIRMED**, both positions |
| 8 | **M-15** — the land message bound + the trailer | ✅ **CONFIRMED**, both halves |
| 9 | **M-13 / N-15** — hyphen-safe re-wrap, `startswith` | ✅ **CONFIRMED** on the render |
| 10 | **M-14** — the PHASE 2 header | ✅ **CONFIRMED** |

### 1. F-26 — four destinations, four refusals, 0 dirty

`chmod 444` on each staged destination **in the clone** (`git status` clean beforehand — a
non-exec mode change does not dirty the tree, so line 34 admits it):

```
REFUSE: START_HERE.md is not writable — PHASE 2 would abort after the package is copied
REFUSE: exchange/THE_HANDOFF.md is not writable — …
REFUSE: tools/session.py is not writable — …
REFUSE: packages/spine/tests/test_session_tool.py is not writable — …
```
**All four rc=1, 0 dirty, `$TMPDIR` clean.** Round 6's `cp: … Permission denied` with two paths
already written is gone. Line 254 still covers `fix_plan.md` and `session/HANDOFF_LOG.md`
(driven: `REFUSE: session/HANDOFF_LOG.md is not writable …`, 0 dirty), so **all six paths the
window writes are now proved writable before the first copy.**

### 2. F-27 — the staged walls must be the tree's walls, as a SET

| staged `tools/session.py` | result |
|---|---|
| `NEVER_OPEN` cut to one prefix | ✅ `REFUSE: the staged tools/session.py changes SEALED, NEVER_OPEN or NEVER_OPEN_SUBSTR; this landing does not touch the walls (tree …, staged …)` — 0 dirty |
| `SEALED` cut to one entry | ✅ same refusal, 0 dirty |
| `NEVER_OPEN_SUBSTR` cut to one substring | ✅ same refusal, 0 dirty |
| **`NEVER_OPEN` reordered, same four members** | ✅ **PASSES** — `-- the staged tools/session.py carries the tree's SEALED, NEVER_OPEN and NEVER_OPEN_SUBSTR unchanged`, then `rc=0`, 6 dirty |
| `SEALED` present but written `SEALED=[` (regex miss) | ✅ refuses — `triple()` yields `None` for that slot, which is not the tree's list |

**Round 6's F-27 is closed at the root.** The exact package that reached `READY` in round 6 —
and left `NEVER_OPEN = ("/sheets/",)` in the tree — refuses in PHASE 1 on an untouched clone. The
happy-path print line is new and true: I re-derived all three lists from both copies and they are
identical. **The reorder case is the one that proves the check binds the set, not the spelling**;
it is what a real maker delta would look like if it touched formatting.

### 3. N-11 — `REFUSE: the pins name tools/session.py twice — a malformed pins file`

Driven with an all-zeros decoy hash inserted **above** the real line — the ordering that passed
silently in round 6. rc=1, 0 dirty.

### 4. N-13 + N-17 — by name, right after `test -d "$A"`

```
REFUSE: a package entry is a symlink: …/build/cure/pkg/exchange/THE_HANDOFF.md
REFUSE: the package carries bytecode: …/build/cure/pkg/junk829.pyc
REFUSE: the package carries bytecode: …/tools/__pycache__ …/tools/__pycache__/session.cpython-314.pyc
```
All three rc=1, 0 dirty, and all three fire **before** `PYPIN`, so no repin is needed to reach
them. Round 6's confusing `expected exactly 4 edits; got 3` for a symlink is gone, and the
`__pycache__` case names both the directory and the file inside it.

### 5. N-14 — `$TMPDIR`

```
REFUSE: …/roTMP is not a writable directory; the window needs it for its temporaries
REFUSE: …/no-such-829 is not a writable directory; …
REFUSE: …/notadir is not a writable directory; …            (a regular file, not a directory)
```
Three shapes — unwritable, absent, not-a-directory — all named, all pre-write. Round 6's bare
`mktemp: mkstemp failed …` is gone. **The check has one gap: see N-18.**

### 6. N-16 — driven on the shipped window, by a concurrent writer

A Python watcher altered one letter of the sentinel in `fix_plan.md` between the insertion and
the grep:
```
   banner present whole and wrap-safe: 0
REFUSE: the banner was inserted but its sentinel phrase cannot be found in fix_plan.md when the
blockquote is unwrapped — PY4 proved the banner carried it, so the insertion or a concurrent
writer is at fault; all 6 paths are written, inspect before re-running
```
**The message is now true of the case I drove**, which is precisely the case round 6's wording
mis-attributed. rc=1, 6 dirty.

### 7. N-12 — exactly one `⟢`-date

| banner | result |
|---|---|
| a second `⟢ 2026-01-01 ·` **on line 1** | ✅ `REFUSE: the banner carries 2 ⟢-dates; exactly one, on line 1, is the head's` |
| a second `⟢ 2026-01-01` **below line 1** (inside `**WHY THESE FIVE …**`) | ✅ same refusal |

Both 0 dirty. **Scope, stated exactly:** the count binds the literal form `⟢ YYYY-MM-DD`; a
contradictory date written without the `⟢` mark is prose like any other number and is not
counted — which is what the cure claims and all it claims.

### 8. M-15 — the land message is bound at both ends

```
REFUSE: the land message has changed since it was doored.
        message 3797 bytes
        doored  3786 bytes
```
(one line appended to the render after the snapshot), and, with the trailer paragraph deleted
from **both** the render and its snapshot so the `cmp` cannot fire first:
```
REFUSE: the land message does not end with the two attribution lines
```
Both 0 dirty. The new input is also proved present/readable/non-empty at lines 50–52 (driven:
`REFUSE: …/land-msg-cure-as-doored.txt is missing`). **Scope, carried from round 6:** the doored
copy is a `cp` of the render, so it attests *when* the render was frozen, not *that a door read
it* — the same trust model the banner snapshot has, and the reason the banner door and the
scripts door are two doors.

### 9. M-13 / N-15 — the re-wrap is hyphen-safe

On the fresh render: **lines ending in a hyphen: `[]`** (none). Every one of these is intact on a
single line — `session/harness/bare-terminal.md`, `packages/spine/tests/test_session_tool.py`,
`exchange/THE_HANDOFF.md`, `tools/session.py`, `--selftest`, `never-open`, `cross-machine`,
`report-only`, `self-source`, `Co-Authored-By:`. Max body line **80 characters / 82 bytes**.
`tail -2` is exactly the two attribution lines. The trailer test is now
`p.startswith("Co-Authored-By:")`, so a body paragraph that merely quoted the string would be
re-wrapped rather than skipped — round 6's N-15 second half.

### 10. M-14 — the PHASE 2 header

```
# PHASE 2 — WRITE exactly what PHASE 1 validated. The only refusal here is the copy-count
# check after the loop, and it names the paths it wrote.
```
True as written: PHASE 2 holds exactly one exit site (line 339) and I drove it (below).

### 11. F-9, N-4, N-8 — I do not disagree

**F-9 PARTIAL by design: agreed.** `textwrap` counts characters, git and every reader counts
columns, and the two lines over 80 bytes are 80 and 79 characters carrying an em dash. The
169-character subject is house style — I re-measured `main`'s six most recent subjects at
**131–217** characters. **N-8: agreed, carried** — three reads of each staged file, cosmetic, and
the four `SHA_*` markers remain redundant now that `main` and the four hashes are both pinned.
**N-4: agreed it can carry**, with one note for the record rather than the banner: the banner
names the preflight twice and only the first carries "that depends on a harness's own directory".
Round 6's actual complaint — *two different descriptions* — is cured; it is the round-6 brief's
wording ("in both places") that overstates what shipped, not the banner that is wrong.

---

## §36 — EVERY EXIT SITE

**63 exit sites: 1 setup, 58 PHASE 1, 1 PHASE 2, 3 read-back.** Enumerated programmatically
against the phase headers (28 / 329 / 370). Round 6 had 54; the **nine** new ones are exactly the
nine cures: 44, 45 (N-13/N-17), 59 (M-15 `cmp`), 76 (M-15 trailer), 79 (N-12), 100 (N-11), 160
(F-27), 229 (N-14), 238 (F-26). **The first write to the repository is line 335.** PHASE 1 writes
nothing outside `$TMPDIR`; **zero `__pycache__`** under my scratch `build/` after every run.

| lines | block | n | after a write? | driven |
|---|---|---|---|---|
| 24 | `${SHA:?…}` | 1 | no | ✅ |
| 32, 33, 34, 39, 41 | the world | 5 | no | ✅ ×4; ⛔ **39** open-PR — **NOT DRIVEN, needs the network** |
| **44, 45** | **symlink / bytecode** | **2** | no | ✅ ×3 |
| 50, 51, 52 | the **five** inputs | 3 | no | ✅ ×3 |
| **59** | **land message ≠ doored** | **1** | no | ✅ |
| 63 | banner ≠ doored | 1 | no | ✅ |
| 67, 69 | the placeholder grep | 2 | no | ✅ 67; ⛔ **69 unreachable** (carried from round 5 verbatim: *"unreachable, and fails closed"*) |
| **76** | **the trailer** | **1** | no | ✅ |
| **79**, 81, 82 | the banner's date | 3 | no | ✅ ×4 |
| 94, **100**, 103, 106, 111, 117, 121 | `PYPIN` | 7 | no | ✅ ×7 |
| 132, 135, 138, 141, 144, 147, **160**, 167, 170 | `PYSEAL` | 9 | no | ✅ ×10 |
| 178, 180 | the parse loop | 2 | no | ✅ ×2 |
| 190, 193 | `PYCURE` | 2 | no | ✅ ×2 |
| 198, 200, 201, 203 | the two documents | 4 | no | ✅ ×4 |
| 217, 219 | `PY4` | 2 | no | ✅ ×2 |
| **229** | **`$TMPDIR`** | **1** | no | ✅ ×3 |
| 237, **238**, 239, 241, 244 | the validation loop | 5 | no | ✅ ×4; ⛔ **244 unreachable** — see below |
| 252, 253, 254 | the writability loop | 3 | no | ✅ **254**; ⛔ **252, 253 unreachable behind line 34** |
| 261 | `PYANCHOR` | 1 | no | ✅ |
| 273, 276 | `PYENTRY` (head, day) | 2 | no | ✅ **276**; ⛔ **273 unreachable behind 32–33** |
| 319, 323 | `PYENTRY` (splice, floor) | 2 | no | ✅ ×2 |
| **339** | **PHASE 2 — copy count** | **1** | **YES** | ✅ **driven for real**, 2 paths written |
| 375, 378, 381 | the read-back | 3 | **YES — inherently** | ✅ ×3, all on the shipped window |

**57 of 63 driven, all 57 fired with the message they advertise.** The six not driven: **39**
(network), **69** (unreachable, fails closed — carried), **252/253** (a missing or unreadable
`fix_plan.md`/`HANDOFF_LOG.md` shows ` D`/` M` and line 34 fires first — driven both conditions
in round 6), **273** (behind two `git` calls that have already succeeded), and **244**.

**Line 244 (`expected exactly 4 edits`) is now unreachable, and I tried every route.** The
symlink route round 6 used is caught at line 44. A directory in place of an allowed file is caught
earlier every time: `START_HERE.md` → `REFUSE: … still carries tail -40, or could not be read
(grep rc=2)`; `exchange/THE_HANDOFF.md` → `REFUSE: … does not name the sealed lane (grep rc=2)`;
the witness → `REFUSE: … does not parse`; `tools/session.py` → **a traceback (F-28, below)**. A
fifth file at an allowed path is impossible — the four names are distinct. It fails closed and
costs nothing.

**Refusals that fire after a write: four** — 339 in PHASE 2 and 375/378/381 in the read-back, all
driven for real with concurrent writers:
- **339** — a fork-free watcher cut the list to two lines mid-copy: `REFUSE: copied 2 file(s) but PHASE 1 validated 4 — … 2 path(s) are written`. 2 dirty, `$TMPDIR` clean (the trap fired).
- **375** — a watcher dropped four lines from `fix_plan.md` before the insertion: `fix_plan: +74 -4` → `REFUSE: this landing deleted 4 line(s) from fix_plan.md; it is APPEND-ONLY`.
- **378** — a watcher created an untracked file during PHASE 2: `dirty paths: 7` → `REFUSE: dirty paths 7 != expected 6`.
- **381** — N-16 above.

**Every PHASE-1 refusal I drove left the clone at 0 dirty**, the one exception being the
deliberately-dirty tree case at line 34.

---

## §37 — THE HAPPY PATH

Three fresh clones at `2961a1f`, `LIBRATION_DRYRUN=1 SHA=2961a1f`, with the **two-snapshot**
ceremony: `fill --write`, then `cp banner-cure.txt banner-cure-as-doored.txt` **and**
`cp land-msg-cure.txt land-msg-cure-as-doored.txt`.

```
-- pins: main is 2961a1f and all 4 staged file(s) are the bytes the banner was filled from
-- the staged tools/session.py carries the tree's SEALED, NEVER_OPEN and NEVER_OPEN_SUBSTR unchanged
-- no sealed path (12 checked) and no never-open path (4 walls, 2 name substrings) in the package
-- staged tools/session.py and its witness parse
-- staged LOG_TYPES carries 'landing'; guard_path has 9 call sites
-- staged START_HERE no longer carries tail -40; staged THE_HANDOFF names the sealed lane
-- banner prose: no duplication splice (763 words, 0 repeated); sentinel present
-- package validated: 4 edits, every one in the allowed set, present in the tree, and different
-- fix_plan anchor: present once
-- log entry generated and checked (377 words), type `landing`; not yet written
   overwrote … × 4
-- package: 4 file(s) copied, the 4 validated in PHASE 1 and no other
-- HANDOFF_LOG: one entry appended        -- banner inserted at the top of ## Now
=== read-back ===
   fix_plan: +74 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY                                                                   rc=0
```

| asked | measured |
|---|---|
| `rc=0` | ✅ **0** on all three |
| 6 dirty | ✅ **6**, the same six paths on all three |
| `+N −0` | ✅ `fix_plan +74 −0`, `HANDOFF_LOG +35 −0` on all three |
| entry 377 words | ✅ **377**, floor 360 — the `FLOOR` comment's number is the number |
| no `__pycache__` | ✅ **0** in my scratch `build/`, **0** new under the real `build/` |
| `$TMPDIR` clean | ✅ **0** `cure-*` before and after every run |
| package numbers match the banner | ✅ `git diff --numstat` sums to **`+717 −14`** on all three; the block reads *"11 hunks, 717 lines added, 14 removed"* |

Banner **763** words, 0 repeated — `PY4` is not vacuous: the one adjacent same-word pair is
`it.`/`It`, whose first token ends a full stop, and an injected `the the` refuses (line 217).
The informational `62 of 64 checks hold; 2 FAILED` is the clone artifact rounds 1–6
characterised.

**Mechanical checks on the fresh renders — all clean.**
- **Strip rule** — the standard grep returns **three** lines: banner line 5 and land-message line 24, both the *instrument's* own refusal (*"It refused loudly when a checkpoint was absent"*), which is a finding, and land-message line 54, where `door.yml` is a filename. **No sentence is about drafts, doors as process, or the coordinator's conduct.**
- **The two retired claim strings** — extracted programmatically from the `A40-RETIRED-CLAIM` sentinels in `packages/spine/tests/test_corpus.py` (**5** sentinels; six candidate literals of 12, 13, 23, 24, 57, 60 characters) and counted **without printing**: **0 occurrences of any of them in either file, raw and unwrapped.**
- **Ten-digit ids** — **0** in both files.

### Midnight passed while I worked, and the date cure fired on the real clock

My happy path ran at **23:5x on 2026-09-10**; this report is appended after **00:00 on
2026-09-11**. I re-ran the **same** banner, doored snapshot and pins that had reached `READY`
an hour earlier, on a fresh clone, changing nothing:

```
REFUSE: the banner is dated 2026-09-10 but today is 2026-09-11 — re-fill so the banner and the
log entry share a day                                              rc=1, 0 dirty
```

**Round 5's N-3 and round 6's N-3 residual were driven against a simulated clock; this is the
mechanism firing against the real one, unprompted.** It is the right outcome and I would keep it
— but it is also a live instruction for the hand: **every render made on 2026-09-10 is now stale.
Re-fill, re-door both snapshots, re-run.** Nothing in this round's evidence depends on it; the
numbers above were all measured before midnight and are true of the bytes they name.

---

## §38 — WHAT DRIVING FOUND

### F-28 (MINOR) — the F-27 block reads the staged file above the block that diagnoses it. Fifth time in this campaign.

`PYSEAL` line 152 tests `os.path.exists(staged_sess)` — **true for a directory** — and line 158
does an unguarded `open(staged_sess)`.

**Driven**, staged `tools/session.py` replaced by a directory (repinned so `PYPIN` passes):

```
-- pins: main is 2961a1f and all 4 staged file(s) are the bytes the banner was filled from
Traceback (most recent call last):
  File "<stdin>", line 32, in <module>
IsADirectoryError: [Errno 21] Is a directory: '…/build/cure/pkg/tools/session.py'
                                                               rc=1, 0 dirty
```

**Round 6's window printed `REFUSE: the staged tools/session.py does not parse` for exactly this
input**, because the parse loop's `||` caught it. The F-27 block now runs above that loop, so the
diagnosis is lost. **It fails closed** — non-zero exit, 0 dirty, nothing copied — and the
traceback names the path and the reason, so the cost is smaller than F-25's was. **The other
three package files are unaffected:** a directory-shaped witness still prints
`REFUSE: … does not parse` (I checked, rather than assumed), and `START_HERE.md` and
`exchange/THE_HANDOFF.md` still refuse through their `grep rc=2` guards.

This is the same shape as round 5's F-25, round 5's F-18, and round 6's F-27 itself: **a block
added to fix one thing reads a file above the block that was written to diagnose that file.**
**The lazy fix is one line** — wrap line 158 in the `try/except OSError` that `PYPIN` already
uses at line 114, and the message writes itself: `REFUSE: staged tools/session.py cannot be read
(%s)`.

### N-18 (MINOR) — a relative `$TMPDIR` passes the new check and puts the window's temporaries inside the repository

Line 25 is `cd "$D"`. Line 228's new check is `[ -d "${TMPDIR:-/tmp}" ] && [ -w … ]` — **a
relative path resolves against the repository**, and passes.

**Driven, `TMPDIR=.`:**
```
-- HANDOFF_LOG: one entry appended        -- banner inserted at the top of ## Now
=== read-back ===
   fix_plan: +74 -0  (removed must be 0)
   dirty paths: 8  (expected 6 = package + fix_plan + HANDOFF_LOG)
REFUSE: dirty paths 8 != expected 6
```
```
tree after:  6 paths        (the two cure-*.XXXXXX files are gone — the EXIT trap removed them)
```

**All six paths are written, the landing refuses, and the number the refusal names is not the
number the operator will find.** The trap does its job a moment too late to keep the message true.
It is a misconfiguration, not an input — but `$TMPDIR` is the one variable this window reads from
the environment besides `SHA` and `LIBRATION_REPO`, and the N-14 cure was written precisely to
stop `$TMPDIR` from surprising it. **The lazy fix is one clause** on line 228:
`case "${TMPDIR:-/tmp}" in /*) ;; *) REFUSE ;; esac` — or resolve `$TMPDIR` to an absolute path
before line 25's `cd`.

### Three nits

- **N-19 (NIT).** `.DS_Store` is now the **only** package entry still silently filtered — by
  `PYPIN`'s walk, by `PYSEAL`'s walk and by the validation loop's `find`. The N-13/N-17 cure names
  symlinks and bytecode explicitly; this one name is the residue of the class it closed.
  **Driven:** a `.DS_Store` in the package reaches `READY`, rc=0, 6 dirty, and does **not** reach
  the tree. Harmless; one more `-o -name .DS_Store` on line 45 would finish the set.
- **N-20 (NIT).** The M-15 trailer check was inserted **between** the comment about the banner's
  date (lines 71–72) and the date check it describes (lines 78–82, which has its own comment at
  line 77). A reader now meets *"The banner's own date is the day the window opens…"* immediately
  above a check about the attribution lines. Two lines, moved.
- **N-21 (NIT).** F-27's refusal is **857 characters on one line** and does not say **which** of
  the three lists changed — it prints both full triples and leaves the operator to diff twelve
  sealed paths, four walls and two substrings by eye, twice. Driven on all three gut cases: the
  message is byte-identical apart from the tuples. Naming the differing list would be one
  comprehension. (`triple(src)` is also computed twice, at lines 159 and 160 — free to hoist.)

### Two probes that refused my premise

- **A staged `session.py` whose `SEALED` misses the regex** (`SEALED=[`, no spaces). I expected a silent pass, since `triple()` would return `None` for that slot on the staged side only. **Wrong, and right:** `None` is not the tree's list, so it refuses — the comparison is symmetric by construction.
- **A directory-shaped witness.** I expected the same traceback as F-28. **Wrong:** the parse loop's `||` still catches it and prints `REFUSE: the staged packages/spine/tests/test_session_tool.py does not parse`. F-28 is scoped to `tools/session.py` alone, and I say so because I checked rather than generalised.

---

## §39 — CARRIED

| item | status |
|---|---|
| **F-26, F-27, N-11, N-12, N-13, N-14, N-16, N-17** | **CLOSED**, each driven |
| **M-13, M-14, M-15, N-15** (ported from landing C) | **CLOSED**, each driven or read on the render |
| **F-9** | **PARTIAL by design — agreed.** 80 characters, 82 bytes on two em-dash lines; the subject is house style at 131–217 on `main` |
| **N-4** | **CARRIED — agreed.** Cured in substance; the round-6 brief's wording overstated it, not the banner |
| **N-8** | **CARRIED**, cosmetic, unchanged |
| **Nothing binds the banner's or the land message's *text* to the drafts** | **CARRIED scope statement.** The pins bind the numbers; the two snapshots freeze the prose at door time. M-15 closes the *drift after doorng* half, not the *who attested* half |
| **The land message still gets no duplication check, word floor or sentinel** | **CARRIED.** I ran `PY4`'s exact predicate over it myself: 608 words, 0 duplicates, the same `it.`/`It` boundary pair. The window does not |

---

## ACCOUNTING — ROUND 7

- **The ten declared cures: all ten CONFIRMED, every one driven both ways.** F-26 ✅ ×4 (0 dirty
  each), F-27 ✅ ×4 (three guts refuse; **the reordered-but-equal list passes**, rc=0/6 dirty),
  N-11 ✅, N-13+N-17 ✅ ×3 (all before `PYPIN`), N-14 ✅ ×3 (unwritable / absent / not-a-directory),
  N-16 ✅ (driven on the shipped window by a concurrent writer), N-12 ✅ ×2 (on line 1 and below
  it), M-15 ✅ ×2 (`cmp` drift and a deleted trailer) plus the fifth input proved at lines 50–52,
  M-13/N-15 ✅ (zero hyphen-split lines; ten paths and hyphenated names intact), M-14 ✅.
  F-9 PARTIAL **by design and I agree**; N-4 and N-8 carried and **I agree**.
- **72 per-case tooling copies, 76 fresh clones, 2 fill-case roots.** (Counted at the close, not estimated.) **63 exit sites: 1 setup,
  58 PHASE 1, 1 PHASE 2, 3 read-back.** First repository write **line 335**. **57 of 63 driven,
  all 57 fired.** Not driven: **39** (open PR — needs the network), **69**, **244**, **252**,
  **253**, **273** — all five proved or carried as **unreachable, failing closed**; for 244 I
  drove every route I could construct and each is caught earlier.
- **Refusals that fire after a write: four** (339, 375, 378, 381), all driven for real with
  concurrent writers, none by a declared edit. **No failure mode aborts after a write without a
  `REFUSE:` line** — round 6's F-26 is closed and I could not construct a replacement.
- **The happy path: `rc=0` on three fresh clones.** 6 dirty, `fix_plan +74 −0`,
  `HANDOFF_LOG +35 −0`, entry **377** words, banner **763** words 0 repeated, `(4 walls, 2 name
  substrings)`, the new `carries the tree's … unchanged` line, banner present 1, `$TMPDIR` clean,
  **no `__pycache__` anywhere**, `+717 −14` matching the banner on all three. Strip rule three
  hits (two the instrument's own refusal, one the filename `door.yml`); retired claim strings
  **0** of any candidate, raw and unwrapped, counted without printing; ten-digit ids **0**.
- **New findings: two MINOR, three NITs, nothing BLOCKING or SERIOUS.** **F-28** (the F-27 block's
  unguarded `open()` turns a directory-shaped `tools/session.py` into a bare traceback where round
  6 printed a `REFUSE:`; scoped by measurement to that one file), **N-18** (a relative `$TMPDIR`
  passes the N-14 check and writes the temporaries into the repository; driven to a post-write
  `dirty paths 8 != expected 6` whose number the tree no longer shows). Nits **N-19** (`.DS_Store`
  is the last silently-filtered name), **N-20** (a comment orphaned by the M-15 insertion),
  **N-21** (F-27's 857-character refusal never says which list changed).
- **The founder's checkout:** `git status --porcelain` → **0 lines**, `--untracked-files=all` →
  **0**, `HEAD` → **`2961a1f`**, branch → **`main`**. Every command against it was a read
  (`rev-parse`, `show`, `ls-tree`, `status`). No sealed path, founder lane, sealed lane,
  `DOSSIER`, `crucible/ANSWERS`, `.env`, `sheets/` or `~/Work/Libration Docs` was opened —
  **every walled and sealed case used a decoy I wrote in my own scratch copy** (`Dockerfile`,
  `DOSSIER-decoy829.md`). No secret, token or person-datum printed; the retired strings were
  extracted by sentinel and counted, never quoted. No model call, no GitHub post, no network.
- **`banner-cure.txt`, `land-msg-cure.txt`, `cure-package-pins.txt`, `banner-cure-as-doored.txt`
  and `land-msg-cure-as-doored.txt` did not exist when I began and do not exist now.** The four
  tooling files are **byte-identical at both ends** and match the coordinator's sixteen-character
  pins exactly. **The staged package is byte-identical at both ends too** — `f7b5b138…`,
  `13b6694c…`, `a1db347c…`, `a4b31ff3…` — so **maker delta 3 did not land during my round** and
  every marker above was measured on those bytes. **`__pycache__` newer than my start marker
  under the real `build/`: 0**; **0** under `build/cure/pkg`. **Scratch `…/tmp/sd7/` removed at
  the close.** I entered no other directory under `…/tmp/` except to copy `cold-clone`, which I
  never modified. This report is the one write this round makes.

**Nine cures, nine new exit sites, and every one of them fires. The window now proves all six
paths writable before it writes any, binds the land message the way it binds the banner, and
refuses a package that would narrow the walls it just checked against — the hole round 6 walked
through is filled from the inside. What the round leaves is smaller and older than what it
closed: a new block that reads a file one line above the guard written to diagnose it, and an
environment variable that is checked for the right property in the wrong directory.**

SCRIPTS SAFE

---

## ROUND 8 — 2026-09-11 00:54 IST

**Model:** Claude Opus 5 (1M context). **Effort:** maximum. **Worker id:** `SPINE_TEST_WORKER=829`,
mine alone; no container started. **Scratch:** `…/tmp/sd7/` — one tooling mirror at `sd7/W0/`,
66 per-case copies, 67 fresh clones from `…/tmp/cold-clone` (never modified),
removed at the close.

### Digests (sha256, first 16)

| file | measured | pinned in the brief |
|---|---|---|
| `free-tree-window-cure.sh` | `4e316a85bc20612e` | `4e316a85bc20612e` ✅ |
| `fill-banner-cure.py` | **`31f111c749c0067d` at 00:41, `75c5d1eece549ec4` at 01:0x** | brief `31f111c749c0067d`, addendum `75c5d1eece549ec4` ✅ both |
| `banner-cure-draft.md` | `2e1008e9fa4c1799` | `2e1008e9fa4c1799` ✅ |
| `land-msg-cure-draft.txt` | `6da819d0ac80d478` | `6da819d0ac80d478` ✅ |

**Package at start and at end, unmoved:** `2019d45a46083935` `tools/session.py`,
`d5919baceb540d95` `packages/spine/tests/test_session_tool.py` (both 00:22:48),
`a1db347c82c67872` `START_HERE.md`, `a4b31ff3b9c17107` `exchange/THE_HANDOFF.md`. **155
`def test_`.** DELTA 3 did not move under me.

**The fill moved mid-round and I verified the coordinator's account rather than accepting it.**
The diff is **one added line** — `print(...)` of the `MSGDIGEST` marker at line 184 — and I proved
the claim "no behaviour change" by measurement: re-rendering with the new fill into a fresh root
gives `banner-cure.txt`, `land-msg-cure.txt` and `cure-package-pins.txt` **byte-identical** to the
render my happy path used. So the happy-path numbers below stand on the old copy and are true of
the new one. **I had found this defect independently before the addendum arrived** — `MSGDIGEST`
was `note()`d after the print loop, so the one marker binding the land message was the one a
banner door could not re-run — and C's scripts door reached it first. It is cured: `MSGDIGEST
5819a5895daf672e` now prints with its derivation.

**Method** as rounds 6–7: the fill through a copy differing only in `W`/`REPO`, proved
`cmp`-identical in stdout **and** stderr to the real fill (re-proved after the move); the window
through per-case copies built by a script that aborts unless `diff` reports exactly one changed
line. Three cases needed a declared second edit (`clean clean`; `FLOOR = 420`; `bdate=2026-09-09`
inserted after line 83) — each printed below. Where a case needed pins the fill would refuse to
write I used my own `repin.py` (the fill's own `os.walk`), and where the **new digest binding**
would fire first I substituted the new 16-hex digest into **both** banner copies and say so in the
case line. **All five render inputs were absent when I began and are absent now.**

---

## THE ROUND-8 VERDICT IN ONE PARAGRAPH

**Every declared tooling change is real and I drove each one.** F-28, N-18, N-19, N-20 and N-21
are closed. The three new bindings to the doored banner all fire, each under the exact attack
named: a staged byte moved with the pins hand-regenerated refuses *"the doored banner does not
carry the pinned digest of ['tools/session.py']"*; `main` moved with the pins' main line
hand-rewritten refuses *"does not carry the pinned main 2243b6e"*; and the land message swapped
**together with its snapshot** — so the `cmp` cannot fire — refuses *"does not carry the land
message's digest 45aa658e66e37dec"*. The happy path is `rc=0` on three fresh clones, 6 dirty,
`+86 −0`, the entry **400 words** against a floor of 394, `guard_path has 11 call sites`.
**But two sentences the drafts absorbed from DELTA 3 are not true of DELTA 3, and both ride into
`fix_plan.md` and into the commit message.** The banner and the land message say *"Every read and
every write now passes the guard first"*; the maker's own report, in the section headed WHAT THIS
DELTA DOES NOT COVER, says `--work` is unguarded, `--repo` itself is not guarded, the hard link
into a wall is allowed, and a not-yet-existing leaf whose name case-varies a substring wall is
allowed. And both say *"eight legitimate spellings behave byte-for-byte as on `main`"*; the maker
measured, against `main`, **64 of 96 cells byte-identical and 32 differing**, and wrote that the
64 are "**exactly** the eight subcommands this landing does not change". The 0-difference figure
is DELTA 3 **beside DELTA 2**, not beside `main`. **Two SERIOUS findings, both in the artifacts,
both decidable from the maker's own text.**

---

## §40 — THE DECLARED CHANGES, EACH DRIVEN

| # | change | verdict |
|---|---|---|
| 1a | **F-28** — the staged `session.py` `open` inside `try/except` | ✅ **CONFIRMED as a backstop** — no bare traceback survives; ⚠️ its own message is now unreachable (N-22) |
| 1b | **N-18** — `TMPDIR` must be absolute | ✅ **CONFIRMED**, two ways |
| 1c | **N-19** — `.DS_Store` refused by name | ✅ **CONFIRMED** |
| 1d | **N-20** — the date comment back above `bdate=` | ✅ **CONFIRMED** by reading lines 79–83 |
| 1e | **N-21** — the F-27 refusal names which list | ✅ **CONFIRMED**, three ways |
| 2a | **PKGDIGESTS** binding | ✅ **CONFIRMED** |
| 2b | **MAINSHA** binding | ✅ **CONFIRMED** |
| 2c | **MSGDIGEST** binding | ✅ **CONFIRMED** |
| 3 | the drafts and the entry absorbed DELTA 3 | ❌ **TWO SENTENCES NOT SUPPORTED — F-29, F-30** |
| 3b | the entry runs 400 words, `FLOOR = 394` | ✅ **CONFIRMED** — measured **400** on three clones |
| 4 | happy path, census, mechanical checks | ✅ **CONFIRMED** |

### 1. The four round-7 findings and the nit

```
REFUSE: TMPDIR must be an absolute path (it is '.'); the window has cd'd into the repository
        and a relative one would put temporaries in the tree            [also 'relative/sub']
REFUSE: the package carries a .DS_Store: …/build/cure/pkg/.DS_Store
REFUSE: the staged tools/session.py changes NEVER_OPEN; this landing does not touch the walls:
        NEVER_OPEN tree [...] vs staged [...]
REFUSE: the staged tools/session.py changes SEALED; …
REFUSE: the staged tools/session.py changes NEVER_OPEN_SUBSTR; NEVER_OPEN_SUBSTR tree [...] vs staged [...]
```
All **0 dirty, pre-write**. **N-21 is exactly right**: each refusal names only the list that
changed and prints only that list's two values — round 7's 857-character message printing all
three, twice, is gone. **N-20** confirmed by reading: lines 79–80 carry the date comment and lines
81–83 the date check; the trailer comment sits at 72–73 above its own check. **N-18** covers the
round-7 case that wrote temporaries into the repository and the `-w`/`-d` case still fires
(`REFUSE: …/roT is not a writable directory`).

**F-28 is closed, but not by its own line.** Both routes to an unreadable staged `session.py` are
now caught **earlier**: `chmod 000` by `PYPIN`'s guarded hash (`REFUSE: staged tools/session.py
cannot be read (Permission denied)`), and a directory-shaped one by the **new digest binding**
(`REFUSE: the doored banner does not carry the pinned digest of ['tools/session.py/inner.py']`).
**I could not construct an input that reaches PYSEAL's new `try/except`.** The round-7 defect —
a bare traceback — is gone; the cure is a backstop, and I would keep it. See N-22 and N-23.

### 2. The three bindings — each under the exact attack

| binding | attack | result |
|---|---|---|
| **PKGDIGESTS** | a staged byte appended to `tools/session.py`, pins hand-regenerated by my `repin.py`, banner and **both** snapshots untouched | ✅ `REFUSE: the doored banner does not carry the pinned digest of ['tools/session.py'] — the pins were regenerated after the banner was doored; re-fill, re-door the banner, re-snapshot` — 0 dirty |
| **MAINSHA** | an empty commit on the clone, then the pins' first line hand-rewritten to the new 40-hex `main` | ✅ `REFUSE: the doored banner does not carry the pinned main 2243b6e — the pins' main line was rewritten after the banner was doored; …` — 0 dirty |
| **MSGDIGEST** | one word changed in the body of the land message **and its snapshot together**, so `cmp -s "$MSG" "$MSGDOORED"` passes (I verified they are byte-identical to each other before running) | ✅ `REFUSE: the doored banner does not carry the land message's digest 45aa658e66e37dec — the message was replaced after the banner was doored; …` — 0 dirty |

On the happy path all three are present in the banner's first paragraph and I re-derived each
rather than reading it: the four staged digests `a1db347c82c67872`, `a4b31ff3b9c17107`,
`d5919baceb540d95`, `2019d45a46083935`; `on `main` at `2961a1f``; `land message
`5819a5895daf672e`` — every one recomputed from the bytes and found in the banner.

**Is every input the window reads now bound to the doored banner? Every FILE, yes — directly or
transitively. Three environment variables are not, and one of them disables a check.**

- **bound directly:** the banner (`cmp` to the doored copy), the land message (`cmp` to its
  snapshot **and** its sha256 in the doored banner), the pins (`main` line and every digest must
  appear in the doored banner), the four staged files (sha256 = pin, pin[:16] in the doored banner).
- **bound transitively:** the whole repository. Line 32 forces `main`, 33 binds `HEAD` to `$SHA`,
  34 forces a clean tree, and `PYPIN` binds `main` to the pinned sha which must appear in the
  doored banner — so `tools/session.py` as PYSEAL reads it, `fix_plan.md` and
  `session/HANDOFF_LOG.md` are all determined by a commit the banner names.
- **not bound:** `LIBRATION_REPO` (which repository), `TMPDIR` (checked for absoluteness and
  writability, not bound), **`LIBRATION_DRYRUN`** — and this last one is the only unbound input
  that *removes* a check: `LIBRATION_DRYRUN=1` skips the open-pull-request check entirely, and
  nothing in the banner records that it was skipped. The `W` constant (which banner, which
  package) is likewise the script's own identity, not an input it binds.
- **and the anchor itself is bound to nothing.** The doored banner's *prose* is the banner door's
  attestation; the scripts door binds everything else to it. Carried scope statement, unchanged
  since round 5.

### 3b. The entry

`FLOOR = 394   # MEASURED, not guessed: the entry is a static literal and runs 400 words; floor
= that minus six.` Measured on three fresh clones: **`-- log entry generated and checked (400
words)`**. The comment's number is the number, and `394 = 400 − 6`. Driven both ways: `FLOOR = 420`
(declared edit) → `REFUSE: the generated log entry is 400 words; well-formed is at least 420`;
`clean clean` in the literal → `REFUSE: the generated log entry says ['clean'] twice in a row`.
The entry's "what was done" carries the three openings and the case-folded whole path, and I
checked each against the staged bytes (below).

---

## §41 — DELTA 3 IN THE DRAFTS, SENTENCE BY SENTENCE

I read every sentence of the wall paragraph against the **staged** `tools/session.py` and against
`## DELTA 3` in `build/cure/MAKER-REPORT.md` (which begins at line 1800 — everything earlier is an
older delta and I checked the boundary before citing).

| sentence | verdict |
|---|---|
| *"three more openings sat outside the guard — the state file at its default path, the log that `pause` and `resume` append to, and `status` on a repository that lacks its engineering file"* | ✅ **TRUE of the staged bytes.** Staged line 3086 `state = guard_path(os.path.abspath(...) if args.state else os.path.join(repo, "session", "STATE.toml"))` — the ternary is **inside** the call, so the default branch is guarded too; line 2558 `log = guard_path(os.path.join(w.repo, HANDOFF_LOG))`; line 852 `open(guard_path(eng), …)` in the engineering-file read. (An earlier delta's line 245, *"The default path is deliberately not guarded"*, is at line 245 — **before** DELTA 3's start at 1800 — and is superseded.) |
| *"— 11 call sites —"* | ✅ **TRUE, re-derived.** `grep -c 'guard_path('` = 12, minus one `def` = **11**, and the fill's `GUARDCALLS` reads 11 by the same subtraction. |
| *"Every read and every write now passes the guard first"* | ❌ **NOT SUPPORTED — F-29** |
| *"The wall is tested on the case-folded whole path, so a symlinked wall component, a case variant and a spelling that folds to a wall (`Doßier`, `İ`) refuse **wherever the filesystem treats them as the wall**"* | ✅ **TRUE and correctly hedged.** The staged guard folds (`casefold()` at 605/607/639) and resolves (`realpath` at 658). The trailing clause is the hedge, and it is the right one. **Carry the maker's own limit verbatim:** *"I did not build a case-sensitive volume for this round. DELTA 2 did, and its result stands … but **I did not run them on a case-sensitive volume and I do not claim to have.**"* |
| *"the `.env` rule is a substring rule and refuses `.envrc`, `.env.example` and any name containing `.env`, by `main`'s own constant"* | ✅ **TRUE.** Staged line 117 `NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")`, line 591 `walls = NEVER_OPEN + NEVER_OPEN_SUBSTR`, and the maker's own disclosure (b): *"the `.env` wall is a SUBSTRING rule, so any path containing `.env` is refused, `.envrc` included."* |
| *"eight legitimate spellings behave byte-for-byte as on `main`"* | ❌ **NOT SUPPORTED — F-30** |

---

## §42 — EVERY EXIT SITE

**69 exit sites: 1 setup, 64 PHASE 1, 1 PHASE 2, 3 read-back.** Phase headers at 28 / 345 / 386;
**the first write to the repository is line 356.** Round 7 had 63; the **six** new ones are exactly
the six changes: 46 (`.DS_Store`), 128 / 131 / 134 (the three bindings), 174 (F-28's `try/except`)
and 246 (`TMPDIR` absolute).

**I fired 58 distinct advertised refusals this round** — I count *messages fired*, not sites,
because a few sites share a message (the three-input `-f`/`-r`/`-s` loop, the PYSEAL triple).
Every one printed the text it advertises, and **every PHASE-1 refusal left the clone at 0 dirty**
except the deliberately-dirty-tree case. What I did **not** reach:

| site | why |
|---|---|
| 39 — the open-PR check | **NOT DRIVEN: needs the network** against `librationhq/platform`; `LIBRATION_DRYRUN=1` skips it by design |
| 70 — `grep rc` neither 0 nor 1 | unreachable, fails closed — round 5's characterisation carried verbatim |
| 82 — the banner's first line carries no date form | driven in round 7 on the same code; **not re-driven this round** |
| 174 — F-28's `cannot be read` | **shadowed** — both routes now refuse earlier (N-22) |
| 256, 257 — `test -f`/`test -r` on `fix_plan.md`, `HANDOFF_LOG.md` | unreachable behind the clean-tree check at 34 |
| 260 — `expected exactly 4 edits` | unreachable: every route is caught earlier (round 7 §36) |
| 263 — `outside what this landing may touch` | **shadowed** by the digest binding (N-22); driven, it refuses at 134 instead |
| 292 — `could not measure HEAD` | unreachable behind 32–33 |

**Refusals that fire after a write: four**, all driven for real with concurrent writers, none by a
declared edit — 360 (`copied 2 file(s) but PHASE 1 validated 4`, 2 dirty, `$TMPDIR` clean), 396
(`deleted 4 line(s) … APPEND-ONLY`), 399 (`dirty paths 7 != expected 6`), 402 (the sentinel, with
the N-16 wording). **No failure mode aborts after a write without a `REFUSE:` line.**

---

## §43 — THE HAPPY PATH

Three fresh clones, `LIBRATION_DRYRUN=1 SHA=2961a1f`, ceremony `fill --write` → `cp` banner
snapshot → `cp` land-message snapshot → window.

```
-- pins: main is 2961a1f and all 4 staged file(s) are the bytes the banner was filled from
-- the staged tools/session.py carries the tree's SEALED, NEVER_OPEN and NEVER_OPEN_SUBSTR unchanged
-- no sealed path (12 checked) and no never-open path (4 walls, 2 name substrings) in the package
-- staged LOG_TYPES carries 'landing'; guard_path has 11 call sites
-- banner prose: no duplication splice (874 words, 0 repeated); sentinel present
-- log entry generated and checked (400 words), type `landing`; not yet written
   fix_plan: +86 -0     dirty paths: 6     banner present whole and wrap-safe: 1
READY                                                                   rc=0
```

| asked | measured |
|---|---|
| `rc=0` | ✅ **0** ×3 |
| 6 dirty | ✅ **6**, same six paths ×3 |
| `+N −0` | ✅ `fix_plan +86 −0`, `HANDOFF_LOG +37 −0` ×3 |
| no `__pycache__` | ✅ **0** in my scratch `build/`, **0** new under the real `build/` |
| `$TMPDIR` clean | ✅ **0** `cure-*` before and after every run |
| package matches the banner | ✅ `git diff --numstat` sums to **`+1001 −15`** ×3; the block reads *"13 hunks, 1001 lines added, 15 removed"*; witnesses **116 → 155** |

**Mechanical checks.** **Strip rule — PASS, six hits, every one accounted:** banner 5 and 7 and
land message 24, 36 and 37 are the *instrument's* own refusals (a stale checkpoint, a walled path,
`.envrc`), which are findings; land message 61 is `door.yml` as a filename. No sentence is about
drafts, doors as process, or the coordinator's conduct. **Retired claim strings — PASS:** the five
`A40-RETIRED-CLAIM` sentinels in `packages/spine/tests/test_corpus.py` yield six candidate literals
(12, 13, 23, 24, 57, 60 characters); **0 occurrences of any of them in either file, raw and
unwrapped**, counted without printing. **Ten-digit ids — one hit, and it is benign: see N-24.**

---

## §44 — WHAT DRIVING FOUND

### F-29 (SERIOUS) — *"Every read and every write now passes the guard first"* is broader than the delta, and the maker says so in his own report

The sentence is in **both** artifacts — the banner that goes into `fix_plan.md` and the land
message that becomes the commit. The maker's `## DELTA 3`, section **WHAT THIS DELTA DOES NOT
COVER**, verbatim:

> Carried forward, unclaimed, and still true: `--work` is unguarded (round 1's finding 5);
> `--repo` **itself** is still not guarded — this delta guards the state path, the log and the
> narrow rewrite that `--repo` steers, **and every read that goes through `guard_path`**, but the
> git subprocesses still run with `cwd` inside a walled clone; the hard link into a wall is
> allowed by every tool (inode identical); a not-yet-existing leaf whose own name case-varies a
> substring wall is allowed; the check-to-use race; Windows; and the refusal sentence that does
> not say which branch refused.

**The maker's formulation is "every read that goes through `guard_path`". The drafts dropped the
qualifier and universalised it.** Five named openings remain outside the guard, one of which
(`--work`) is a round-1 finding still open. This is the same species the campaign exists to catch:
a careful measurement flattened by one relay into a claim the measurement does not support — and
it lands in the permanent record. **The fix is the maker's own words**, six of them: *"Every read
that goes through the guard now passes it first"*, or the banner's WHAT THIS DOES NOT CLAIM
paragraph gains `--work` and `--repo`.

### F-30 (SERIOUS) — *"eight legitimate spellings behave byte-for-byte as on `main`"* is the wrong comparison

The maker ran eight spellings × twelve subcommands = 96 cells, twice, on two interpreters. **Two
comparisons, and the drafts quote the wrong one.**

- **DELTA 3 beside DELTA 2** (the comparison that isolates his change): `cells that GENUINELY differ 0`.
- **DELTA 3 beside `main`** — which is what the sentence says:
  ```
    cells byte-identical                           64               64
    cells that differ                              32               32
  ```
  and his own gloss: *"The 64 byte-identical cells are **exactly** the eight subcommands this
  landing does not change — `status`, `verify`, `doctor`, `docket`, each in prose and `--json` —
  across all eight spellings. The 32 that differ are **exactly** `resume` and `verify --selftest`
  … **round 1's own two cures and MUST differ**."*

**So one third of the cells differ from `main`, by design, and the banner says none do.** The
sentence is defensible only under a reading narrowed to the guard — "a lawful state file is
unaffected" — which the preceding clause already states; as written it asserts a parity the maker
explicitly measured otherwise. Both artifacts carry it. **The fix is his own clause:** *"…behave
byte-for-byte as on `main` in the eight subcommands this landing does not change."* I note in
fairness that the maker's report is scrupulous here — it prints both tables, bolds the
qualifier, and volunteers that the 32 must differ; **nothing was hidden, it was flattened
downstream**, and `REFUSED:` occurs **0 times in all 768 runs**, which is the claim the paragraph
is really reaching for.

### Three nits

- **N-22 (NIT).** The three new bindings **shadow two older guards.** An extra file in the package
  now refuses at line 134 (`does not carry the pinned digest of ['notes.md']`) rather than at 263
  (`notes.md is outside what this landing may touch`); a directory-shaped staged `tools/session.py`
  refuses at 134 rather than reaching F-28's new `try/except` at 174. **Both drove; both still
  fail closed with a `REFUSE:` and 0 dirty** — only the diagnosis moves, and the new one is less
  specific about what is actually wrong with the package. Cheap to leave; worth knowing when
  reading a refusal.
- **N-23 (NIT).** `UnicodeDecodeError` is **not** an `OSError`. F-28's `except OSError` therefore
  does not cover invalid UTF-8 in the staged `tools/session.py`. **Driven** (declared: the new
  digest substituted into both banner copies so the binding passes): a bare
  `UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 161246` from PYSEAL, rc=1,
  **0 dirty**. The **fill** dies the same way on the same bytes, rc=1, and — I checked rather than
  assumed — **writes none of its three outputs**. Fails closed both times; `except (OSError,
  UnicodeDecodeError)` would finish the cure.
- **N-24 (NIT) — my own screen's first false positive in eight rounds, recorded so the next door
  does not read it as a regression.** The ten-digit-id check now returns **1** hit in the banner:
  `46083935`, which is a substring of the staged `tools/session.py` digest `2019d45a46083935`
  introduced by the PKGDIGESTS marker. It is a hex digest, not an identifier. **A fresh hit here
  is expected from now on and is not evidence of anything**; a door should identify the run before
  reporting it.

### One probe that refused my premise

I expected `chmod 000` on the staged `tools/session.py` to reach F-28's new `try/except`, because
that is the case it was written for. **Wrong:** `PYPIN`'s own guarded hash gets there first and
refuses with `staged tools/session.py cannot be read (Permission denied)`. I could reach the new
handler with no input at all — which is why F-28 is graded a confirmed backstop rather than a
confirmed live guard.

---

## §45 — CARRIED

| item | status |
|---|---|
| **F-28, N-18, N-19, N-20, N-21** | **CLOSED**, each driven |
| **MSGDIGEST not printed** | found independently, **closed by the 01:0x fill move before I reported it**; verified, and the render is byte-identical either way |
| **F-9** | **PARTIAL by design — agreed**, unchanged |
| **N-4, N-8** | **CARRIED — agreed.** The four `SHA_*` markers are now doubly redundant: `PKGDIGESTS` supersedes them and the fill still prints them under *"measured but unused in either draft"* |
| **The doored banner's prose is bound to nothing** | **CARRIED scope statement.** Everything else is now bound to it; it is the banner door's attestation and the reason there are two doors |
| **`LIBRATION_DRYRUN=1` is an unbound input that removes a check** | **NEW scope statement**, not a finding: the window prints `-- DRY RUN: skipping the open-pull-request check`, but nothing in the landed artifacts records that the check was skipped |

---

## ACCOUNTING — ROUND 8

- **Every declared tooling change CONFIRMED and driven:** F-28 (a backstop — no traceback
  survives; both routes caught earlier), N-18 ×2, N-19, N-20 (read), N-21 ×3, and the **three new
  bindings ×1 each under the exact named attack**, all 0 dirty and pre-write. Entry **400** words,
  `FLOOR = 394`, comment true. **The prose is where it fails: F-29 and F-30.**
- **69 exit sites: 1 setup, 64 PHASE 1, 1 PHASE 2, 3 read-back.** First repository write **line
  356**. **58 distinct advertised refusals fired this round**, every one with its advertised text;
  the nine sites I did not reach are tabled above with reasons (one needs the network, five are
  unreachable, two are shadowed, one was driven in round 7 and not re-driven). Four refusals fire
  after a write, all driven for real with concurrent writers.
- **Happy path `rc=0` ×3 fresh clones:** 6 dirty, `+86 −0` / `+37 −0`, banner 874 words 0 repeated,
  `11 call sites`, `+1001 −15` matching the banner, 116→155 witnesses, no `__pycache__`, `$TMPDIR`
  clean. Strip rule six hits all accounted; retired claims **0**; ten-digit ids **1**, identified
  and benign (N-24).
- **New findings: two SERIOUS, three NITs.** **F-29** — *"Every read and every write now passes the
  guard first"*, in both artifacts, against the maker's own *"every read that goes through
  `guard_path`"* and five named openings still outside it. **F-30** — *"eight legitimate spellings
  behave byte-for-byte as on `main`"*, against the maker's own 64/96 with 32 deliberate
  differences. Nits **N-22** (the bindings shadow two older guards), **N-23**
  (`UnicodeDecodeError` is not an `OSError`), **N-24** (my own screen's first benign hit).
- **The founder's checkout:** `git status --porcelain` → **0 lines**, `HEAD` → **`2961a1f`**,
  branch → **`main`**; every command against it a read. No sealed path, founder lane, sealed lane,
  `DOSSIER`, `crucible/ANSWERS`, `.env`, `sheets/` or `~/Work/Libration Docs` opened. No secret,
  token or person-datum printed. No model call, no GitHub post, no network.
- **All five render inputs absent at both ends.** Window `4e316a85bc20612e`, drafts
  `2e1008e9fa4c1799` / `6da819d0ac80d478` byte-identical at both ends; the fill moved once by one
  `print` line, **both digests recorded**, and I proved the render byte-identical across the move.
  **The staged package is byte-identical at both ends** — `2019d45a46083935`, `d5919baceb540d95`,
  `a1db347c82c67872`, `a4b31ff3b9c17107` — so DELTA 3 did not move under me and every marker above
  was measured on those bytes. `__pycache__` newer than my start marker under the real `build/`:
  **0**. **Scratch removed.** This report is the one write this round makes.

**The binding is finished: the banner's numbers, the package's bytes, the message's digest and
`main` itself are now tied to one doored artifact, and every attack that used to slip between them
refuses in PHASE 1 on an untouched clone. What is loose is no longer in the scripts — it is in the
sentences. Two claims about the wall were true of the maker's report and became false on the way
into the banner, and the banner is the copy that lands. The tooling is safe; the prose it renders
is not yet true.**

SCRIPTS REFUSED

---

## ROUND 9 — 2026-09-11 01:00 IST

**Model:** Claude Opus 5 (1M context). **Effort:** maximum. **Worker `SPINE_TEST_WORKER=829`**, no
container. **Scratch:** `…/tmp/sd7/`, removed at the close.

**Digests, all four matched:** window `9884bd91fcc6c24b`, fill `75c5d1eece549ec4` (unchanged),
banner draft `b592fe77900e1572`, land draft `4ca974f2141249b6`. **Package unchanged at DELTA 3**
at both ends: `2019d45a46083935`, `d5919baceb540d95`, `a1db347c82c67872`, `a4b31ff3b9c17107`.
All five render inputs absent at both ends. Fill copy re-proved `cmp`-identical (stdout **and**
stderr). Window now **410** lines.

**Happy path ×2 fresh clones: `rc=0`, 6 dirty, `fix_plan +92 −0`, `HANDOFF_LOG +37 −0`**, banner
945 words 0 repeated, `guard_path has 11 call sites`, entry **400 words** against `FLOOR = 394`,
`$TMPDIR` clean, no `__pycache__`. The dry-run line now names its target:
`-- DRY RUN on …/clones/hp1: skipping the open-pull-request check (clone only)`.

---

## §46 — THE FIVE CURES

| # | cure | verdict |
|---|---|---|
| 1 | **F-29** — "Every opening that goes through the guard now passes it first" + the not-covered list | ✅ **CONFIRMED** |
| 2 | **F-30** — the 64/32 split stated correctly | ✅ **CONFIRMED**, arithmetic re-derived |
| 3 | **N-23** — `(OSError, UnicodeDecodeError)` | ✅ **CONFIRMED**, driven |
| 4 | **the dry-run guard** | ⚠️ **PARTIAL — F-31: a trailing slash walks straight through it** |
| 5 | the log entry consistent with the reworded banner | ✅ **CONFIRMED** |

### 1. F-29 — every clause checked against the maker's text AND the staged bytes

The banner and the land message now read *"Every opening that goes through the guard now passes it
first — 11 call sites —"*. The universal is gone; the qualifier is the maker's own. Then:

> Not guarded, by the maker's own account: the repository root given as `--repo` and the directory
> given as `--work` are not themselves tested against the wall, a hard link into a wall is not
> seen, and a case-varying leaf that does not yet exist is allowed.

| clause | check |
|---|---|
| `--repo` root not itself tested | ✅ **staged bytes**: `guard_path` is called **0** times with `repo`/`args.repo` as its argument; line 3057 is `repo, repo_how = resolve_repo(args.repo)`, unguarded. Maker: *"`--repo` **itself** is still not guarded … the git subprocesses still run with `cwd` inside a walled clone"* |
| `--work` directory not itself tested | ✅ **staged bytes**: line 3063 `work = os.path.abspath(os.path.expanduser(args.work))`, unguarded, no `guard_path`. Maker: *"`--work` is unguarded (round 1's finding 5)"* |
| a hard link into a wall is not seen | ✅ maker, verbatim: *"the hard link into a wall is allowed by every tool (inode identical)"*. **Not driven by me** — it is his disclosure and the code door's to test |
| a case-varying leaf that does not yet exist is allowed | ✅ maker, verbatim: *"a not-yet-existing leaf whose own name case-varies a substring wall is allowed"*. Not driven by me, same reason |

**Three items of the maker's list are not carried, and I judge the omission fair:** *"the
check-to-use race; Windows; and the refusal sentence that does not say which branch refused."*
None is an unguarded opening — two are environmental and one is a diagnostic nit — and the
banner's sentence is scoped *"Not guarded"*. **The four it does carry are exactly the four
unguarded openings in his list.** F-29 is closed.

### 2. F-30 — the split is now stated correctly, and "exactly" is the maker's own word

Both artifacts now read: *"Across eight legitimate spellings and twelve subcommands, the eight
subcommands this landing does not change behave byte-for-byte as on `main`; the 32 runs that
differ are exactly the four subcommands this landing changes."*

Against the maker's table: `cells byte-identical 64`, `cells that differ 32`, and his gloss —
*"The 64 byte-identical cells are **exactly** the eight subcommands this landing does not change
— `status`, `verify`, `doctor`, `docket`, each in prose and `--json` — across all eight
spellings. The 32 that differ are **exactly** `resume` and `verify --selftest`, prose and
`--json`, across all eight."*

**The four subcommands are `resume`, `resume --json`, `verify --selftest`, and `verify --selftest
--json`.** The arithmetic re-derived: 8 + 4 = **12**; 12 × 8 spellings = **96**; 64 + 32 = **96**;
4 × 8 = **32**. ✅ **The maker's table does support "exactly"** — he writes the word himself, in
bold, for both halves, and adds *"`diff` clean: 3.14 and 3.12 name the same 32 cells"*.

**One note on the counting convention, so a reader is not misled:** a "subcommand" here means a
command **in one output mode** — the maker counts `status`/`verify`/`doctor`/`docket` × prose and
`--json` as *eight*, so `resume` and `verify --selftest` × two modes are *four*. Two commands,
four cells. The banner uses his convention consistently in both halves of the sentence, and 8+4=12
only works under it. Round 8's F-30 is closed.

### 3. N-23 — driven

Invalid UTF-8 appended to the staged `tools/session.py`, re-pinned with my own `repin.py`, and the
new digest `14ad46b7e5a94fa1` substituted into **both** banner copies (declared) so the round-8
digest binding does not fire first:

```
REFUSE: the staged tools/session.py cannot be read as UTF-8 text ('utf-8' codec can't decode
byte 0xff in position 161246: invalid start byte)                       rc=1, 0 dirty
```
Round 8's bare traceback is gone.

### 5. The log entry is consistent with the reworded banner

Read back out of a landed clone, the entry's *what was done* says: *"`--state`, the state file at
its default path, the log that `pause` and `resume` append to, and `status` now all pass the
never-open guard before anything is read or written, and the wall is tested on the case-folded
whole path."* **Four named openings, and `all` is scoped to them.** Programmatic check for a
universal over the *what was done* block — `every read`, `every write`, `all readers` — returns
**none**. **400 words**, floor 394. ✅ No universal survives in any of the three artifacts.

---

## §47 — F-31 (SERIOUS): the dry-run guard compares a string, and a trailing slash walks through it

Line 37 is `[ "$D" != "/Users/deepankerseth/Work/Libration AI Platform" ]`. It is an **exact string
equality**, and `$D` comes straight from `LIBRATION_REPO` with no normalisation.

**I drove this on a stand-in and never pointed anything at the real checkout.** Declared two-line
copy: line 16 (`W=`) and line 37's literal repointed at **my own clone**, so the clone plays the
part of the protected path. Diff printed in full:

```
37c37
<   [ "$D" != "/Users/deepankerseth/Work/Libration AI Platform" ] \
---
>   [ "$D" != "/Users/…/sd7/clones/case-slash" ] \
```

| `LIBRATION_REPO` | result |
|---|---|
| `…/clones/case-slash` (exact) | ✅ `REFUSE: LIBRATION_DRYRUN=1 on the founder's checkout — a dry run skips the open-pull-request check and belongs on a clone` |
| `…/clones/case-slash/` (**one trailing slash**) | ❌ `-- DRY RUN on …/clones/case-slash/: skipping the open-pull-request check (clone only)` — and **the landing ran to completion, 6 dirty** |

**The cure's stated purpose is that the one unbound input which removes a check can no longer act
on the real tree. It still can, through a one-character variation.** Everything downstream is
path-based and tolerates the trailing slash — `cd "$D"`, `git -C "$D"`, `"$D/$rel"` — so the run
proceeds normally and writes all six paths. The same hole is open to any other spelling of the
same directory: a symlink, `/Users/…/Work/./Libration AI Platform`, a `~` expansion, or a
case-variant on this case-insensitive volume. **The lazy fix is one substitution**, before line 25's
`cd`: resolve `$D` once — `D="$(cd "$D" 2>/dev/null && pwd -P)"` — and compare the resolved value,
which closes the slash, the `./`, the symlink and the case variant together.

## §48 — the founder's checkout was DIRTY, and it masked the guard I was asked to drive

**Measured before I ran anything and again after: 4 dirty paths, HEAD `2961a1f`, branch `main`.**

```
 M fix_plan.md
 M packages/spine/tests/test_door_verdict.py
 M session/HANDOFF_LOG.md
 M tools/door.py
```

**None of this is mine** — I ran only `git status`, `rev-parse`, `show` and `ls-tree` against it,
the count was already 4 when I first looked, and it was unchanged when I finished. Another hand is
working there now. **Two consequences, both reportable.** First, rounds 6–8 closed on
`0 lines`; this round cannot, and the difference is not the tooling's. Second, and sharper:
**I could not drive cure 4 against the real path at all.** With `LIBRATION_REPO` set to the
founder's checkout — and with it unset, where `$D` defaults to that path — the run refuses at
**line 34, the clean-tree check**, which sits *above* the dry-run guard at 37. So the guard is
masked whenever the target tree is dirty, and what I verified is its *logic*, on the stand-in
above, not its firing against the path it names. **`REFUSE: the tree is not clean` is the right
outcome and the tree stayed at 4 dirty across both attempts** — but the coordinator's "verify
before/after" is answered as: unchanged, and unchanged because a different check stopped the run.

---

## ACCOUNTING — ROUND 9

- **Cures 1, 2, 3 and 5 CONFIRMED and driven or re-derived; cure 4 PARTIAL (F-31).** F-29's four
  clauses each checked against the maker's `## DELTA 3` **and**, for the two that are checkable in
  code, against the staged bytes (`guard_path` is called **0** times with `repo`/`work`); the three
  omitted items named and judged fair. F-30's arithmetic re-derived (8+4=12, 12×8=96, 64+32=96,
  4×8=32) and the four subcommands named; **the maker's table does support "exactly"** — it is his
  word, bolded, for both halves — with the counting convention stated so no reader is misled.
  N-23 driven to its advertised message, 0 dirty. The entry carries **no universal** and runs
  **400** words.
- **Happy path `rc=0` on two fresh clones**, 6 dirty, `+92 −0` / `+37 −0`, `$TMPDIR` clean, **no
  `__pycache__`** anywhere, and the dry-run line names its clone.
- **New finding: one, SERIOUS. F-31** — the dry-run guard is an exact string comparison; a trailing
  slash on `LIBRATION_REPO` bypasses it and the landing completes (driven on a stand-in, 6 dirty).
  The symlink, `./`, `~` and case variants follow from the same root and the same one-line fix.
- **The founder's checkout: 4 dirty paths, HEAD `2961a1f`, `main`, before and after — another
  hand's work, not mine**, and the reason cure 4 could not be driven against the real path (line
  34 fires first). No sealed path, founder lane, sealed lane, `DOSSIER`, `crucible/ANSWERS`,
  `.env`, `sheets/` or `~/Work/Libration Docs` was opened. No secret printed. No model call, no
  network. **All five render inputs absent at both ends; the four tooling digests and all four
  package digests byte-identical at both ends. Scratch removed.** This report is the one write.

**The prose is now true: every universal is gone, the not-covered list is carried in the banner
that lands, and the 64/32 split is stated the way the maker measured it. What is left is the guard
written this round to stop the one input that removes a check — it stops the spelling it was
written against and not the same directory named with one more character.**

SCRIPTS REFUSED

---

## ROUND 10 — 2026-09-11 01:06 IST

**Worker `SPINE_TEST_WORKER=829`**, no container. Scratch `…/tmp/sd7/`, removed at the close.
**Digests all four matched:** window `a1788dd5da0d2493`, fill `75c5d1eece549ec4` (unchanged),
banner draft `8dbe6aa3817d4540`, land draft `35ae67f51d0544a7`. **Package unchanged at DELTA 3**
both ends. Five render inputs absent both ends. Founder's checkout **0 dirty at start and at end**,
HEAD `2961a1f` — and **nothing in this round was ever aimed at it**, by any spelling.

**Happy path ×2 fresh clones: `rc=0`, 6 dirty**, banner 955 words 0 repeated, entry **400 words**,
`$TMPDIR` clean, no `__pycache__`; the dry-run line prints the canonical clone path
(`-- DRY RUN on /Users/…/sd7/clones/hp1: …`) with no trailing slash, which is the cure working on
the happy path as well as the refusal path.

### Cure 1 (F-31) — eight of nine spellings close. **The ninth does not.**

Driven on a **stand-in only**: a scratch copy whose `FOUNDER=` line is repointed at my own clone,
so the clone plays the protected path. Declared two-line diff, printed in full in my scratch; the
only changes are line 16 (`W=`) and line 27 (`FOUNDER=`).

| `LIBRATION_REPO` | result |
|---|---|
| `<stand-in>` exact | ✅ REFUSE — dry run on the founder's checkout |
| `<stand-in>/` | ✅ REFUSE — **round 9's F-31 is closed** |
| `<stand-in>//` | ✅ REFUSE |
| `<stand-in>/.` | ✅ REFUSE |
| `<stand-in>/./` | ✅ REFUSE |
| `<stand-in>/../<stand-in basename>` | ✅ REFUSE |
| `~/../..<stand-in>` | ✅ `REFUSE: LIBRATION_REPO is not a directory that can be entered: ~/../…` — the shell does not expand `~` from the environment, `cd` fails, and the new guard catches it |
| a **symlink** to the stand-in | ✅ REFUSE — `pwd -P` resolves it |
| a **case variant** (`…/clones/SI` for `…/clones/si`) | ❌ **`-- DRY RUN on …/clones/SI: skipping the open-pull-request check` — and the landing ran to completion, 6 dirty** |

**Unset `LIBRATION_REPO`**, in a scratch copy whose default I `sed`'d to `/nonexistent`:
`REFUSE: LIBRATION_REPO is not a directory that can be entered: <unset>`. ✅

### F-32 (SERIOUS) — `pwd -P` resolves symlinks; it does not fold case

The mechanism, measured directly on this volume:

```
  cd .../clones/si  && pwd -P  ->  .../clones/si
  cd .../clones/SI  && pwd -P  ->  .../clones/SI      <- same directory, different canonical string
  cd .../CLONES/si  && pwd -P  ->  .../CLONES/si
```

On a case-insensitive volume `cd` succeeds for every case variant and `pwd -P` returns **the
spelling it was given**. So `[ "$D" != "$FOUNDER" ]` still compares two strings that can name one
directory, and `LIBRATION_REPO=/Users/deepankerseth/work/Libration AI Platform` (or any other
case variant) would take a dry run onto the founder's checkout exactly as the trailing slash did
in round 9. **This is the one spelling the brief listed as covered that is not.** I proved it on
the stand-in and never aimed a variant at the real path — which matters this round, because the
brief records that the founder's tree was touched twice tonight by exactly this kind of test.

**The lazy fix is one comparison, and it is spelling-proof rather than spelling-by-spelling:**
compare the directory's identity instead of its name —
`[ "$(stat -f '%d:%i' "$D")" != "$(stat -f '%d:%i' "$FOUNDER")" ]`. Device-plus-inode is immune to
case, slashes, `.`, `..`, symlinks, hard links and bind mounts in one line, and it fails closed if
either `stat` fails. Case-folding both sides (`tr '[:upper:]' '[:lower:]'`) would also close today's
case but not the others, and would be wrong on a case-sensitive volume.

### Cure 2 — the hard-link clause matches the code door's own wording

Banner and land message now read: *"…a hard link into a wall is still read and echoed at exit 0
(the inode is the wall's)…"* — inside the *"Not guarded, by the maker's own account"* list.
`build/cure/doors/code-door-cure.md`, `## DELTA ROUND 3` (three rounds, last line **`CODE SAFE`**),
says: *"a **hard link** into a wall is still read and…"*, measures it as **`hard link e0 r0 L2`**
— exit 0, zero refusals, **two leaks** — and its own §2 nit is *"the hard link into a wall still
discloses, and the maker's summary reads as if only writes remain."* **The drafts now carry the
door's sharper reading, `exit 0` and the inode both.** ✅ CONFIRMED, and the clause is stronger
than round 9's *"is not seen"*.

---

## ACCOUNTING — ROUND 10

- **Cure 1 PARTIAL, cure 2 CONFIRMED, cure 3 (happy path) CONFIRMED.** Eight of the nine spellings
  the brief named now refuse; the case variant does not, and the landing completes under it.
- **New finding: one, SERIOUS — F-32**, driven on a stand-in, with the `pwd -P` mechanism measured
  rather than inferred, and a one-line device-plus-inode fix that closes the whole family.
- **The founder's checkout: 0 dirty, HEAD `2961a1f`, `main`, at start and at end**; every command
  against it a read. No wall opened, no secret printed, no model call, no network. All five render
  inputs absent at both ends; the four tooling digests and all four package digests byte-identical
  at both ends; `__pycache__` newer than my start marker: **0**; `$TMPDIR` clean. Scratch removed.
  This report is the one write.

**The canonicalisation is right and it closes the hole round 9 found, plus six more spellings I
tried. It closes them by normalising the name. A name is not what makes two paths the same
directory on this filesystem, and the one variant that proves it is the one the fix was written
to cover.**

SCRIPTS REFUSED

---

## ROUND 11 — 2026-09-11 01:10 IST

**Worker `SPINE_TEST_WORKER=829`**, no container. Scratch `…/tmp/sd7/`, removed at the close.
**Digests all four matched:** window `3a60318b2c528a5b`, fill `75c5d1eece549ec4`, banner draft
`8dbe6aa3817d4540`, land draft `35ae67f51d0544a7`. **Package unchanged at DELTA 3** both ends
(`2019d45a46083935`, `d5919baceb540d95`). Five render inputs absent both ends. **Founder's
checkout 0 dirty, HEAD `2961a1f`, at start and at end — and no spelling of it was used at any
point.** Happy path on one fresh clone: **`rc=0`, 6 dirty**, `fix_plan +92 −0`, entry **400 words**,
`-- DRY RUN on …/clones/hp1` (canonical, no slash).

### F-32 is closed. **No spelling of the founder's directory can still walk through.**

Stand-in only: a scratch copy with **three** declared changes — line 16 `W=`, the default in
`D="${LIBRATION_REPO:-…}"` sed to `/nonexistent`, and `FOUNDER=` repointed at my own clone — the
full diff printed in my scratch. Every row below was run against that copy; the real path was
never named.

| `LIBRATION_REPO` | result | stand-in dirty |
|---|---|---|
| exact | ✅ REFUSE — dry run on the founder's checkout | 0 |
| trailing `/` · `//` · `/.` · `/./` · `..` round-trip | ✅ REFUSE ×5 | 0 |
| **case variant of the leaf** (`…/SI`) | ✅ **REFUSE — round 10's F-32 is closed** | 0 |
| **case variant of a parent** (`…/CLONES/si`) | ✅ REFUSE | 0 |
| **symlink to the directory** | ✅ REFUSE | 0 |
| **symlinked parent** (`…/clonelink/si`) | ✅ REFUSE | 0 |
| `~`-prefixed | ✅ `REFUSE: LIBRATION_REPO is not a directory that can be entered: ~/x/Users/…` | 0 |
| **unset**, default `/nonexistent` | ✅ `REFUSE: … is not a directory that can be entered: <unset>` | — |
| **a different clone** | ✅ **ADMITTED — `rc=0`, 6 dirty on that clone**, stand-in untouched | 0 |

**Ten refusals, one admission, and the admission is the one that should be admitted.** The
mechanism, measured rather than inferred — every name that reaches the same directory now reaches
the same pair:

```
  C/si        16777232:40431098      C/si-link   16777232:40433452  (the symlink's own inode…
  C/si/       16777232:40431098                                      …but `pwd -P` resolves it
  C/SI        16777232:40431098                                      before `stat` runs, so the
  C/other     16777232:40432274                                      guard still refused)
```

**The comparison no longer looks at the name at all**, so the whole family of spellings collapses
to one identity: case, slashes, `.`, `..`, symlinks on the leaf and on a parent, and any
combination. The canonicalisation the window kept and the inode test compose correctly — the
symlink row proves it, since its own inode differs and it refused anyway. **My answer to the
coordinator's question is: no.** Short of a filesystem that reports the same device and inode for
two different directories, I could not construct a spelling that names the founder's directory and
is admitted.

### N-25 (NIT) — a *subdirectory* is admitted, and dies without a `REFUSE:`

`LIBRATION_REPO=<clone>/tools` is a **different** directory, so the guard admits it, correctly —
it is not a spelling of the repository. But `git` resolves upward, so `branch --show-current`,
`rev-parse HEAD` and `status --porcelain` all pass on the parent repo, and the run continues to
`PYSEAL`, whose **tree-side** read is still unguarded:

```
FileNotFoundError: [Errno 2] No such file or directory: '…/clones/si/tools/tools/session.py'
                                                   rc=1, 0 dirty, nothing written
```

**Fails closed, pre-write, nothing copied** — but with a traceback rather than a diagnosis. This is
the fifth appearance of one shape in this campaign: a read that happens above the guard written to
diagnose it. Round 9 gave the **staged** open in `PYSEAL` its
`except (OSError, UnicodeDecodeError)`; the **tree** open four lines above it never got one. **The
lazy fix is to reuse the handler that already exists in the same heredoc**, which would print
`REFUSE: the tree's tools/session.py cannot be read (No such file or directory)` and name the real
mistake.

---

## ACCOUNTING — ROUND 11

- **F-32 CLOSED, ten spellings driven, all on a stand-in; a different clone admitted at `rc=0`;
  happy path `rc=0`/6 dirty on one fresh clone.** The coordinator's stand-in claim is confirmed by
  my own drive, and extended: the case variant of a *parent* directory and a *symlinked parent*
  also refuse, and the unset default refuses by name.
- **New finding: one, NIT — N-25**, driven, 0 dirty, pre-write; a one-line reuse of the handler
  already present in the same block.
- **The founder's checkout: 0 dirty, HEAD `2961a1f`, `main`, before and after**; every command
  against it a read; **no spelling of its path was passed to anything**. No wall opened, no secret
  printed, no model call, no network. All five render inputs absent at both ends; four tooling
  digests and four package digests byte-identical at both ends; `__pycache__` newer than my start
  marker: **0**; `$TMPDIR` clean. Scratch removed. This report is the one write.

**Two rounds ago this guard compared a string and a trailing slash walked through it; one round ago
it compared a canonical string and a capital letter walked through it. It now compares the thing
itself, and there is nothing left to spell differently.**

SCRIPTS SAFE

---

## ROUND 12 — 2026-09-11 01:13 IST — FINAL, ON FROZEN BYTES

**Worker `SPINE_TEST_WORKER=829`**, no container. Scratch `…/tmp/sd7/`, stand-in only, removed at
the close.

### The bytes I judged

| file | measured, start = end | pinned |
|---|---|---|
| `build/free-tree-window-cure.sh` | **`f647e623550e7314`** | `f647e623550e7314` ✅ |
| `build/fill-banner-cure.py` | `75c5d1eece549ec4` | unchanged ✅ |
| `build/banner-cure-draft.md` | `8dbe6aa3817d4540` | unchanged ✅ |
| `build/land-msg-cure-draft.txt` | `35ae67f51d0544a7` | unchanged ✅ |

**The package moved before I copied it, exactly as the brief foretold.** `tools/session.py`
`2019d45a46083935` and the two documents are unchanged; the witness reads
**`ade0af585421f6be`** with **156** `def test_` — **maker DELTA 4 had already landed when I took my
copy**, and it did not move again while I worked (same digest at start and at end). My fill pinned
the bytes I copied, so every number below is self-consistent with them; **the pins are what bind
this, and they are not my subject.** A door reading this later should expect the witness digest to
differ from round 11's `d5919baceb540d95` and should treat that as DELTA 4, not drift.

**Five render inputs absent at both ends. Founder's checkout 0 dirty, HEAD `2961a1f`, at start and
at end; no spelling of its path was passed to anything.**

### Change 1 — N-25's handler on the tree-side read: CONFIRMED

Invalid UTF-8 committed into a clone's `tools/session.py`, pins regenerated and the new `main` sha
substituted into both banner copies (declared):

```
-- pins: main is a98ecee and all 4 staged file(s) are the bytes the banner was filled from
REFUSE: the tree's tools/session.py cannot be read as UTF-8 text ('utf-8' codec can't decode
byte 0xff in position 145288: invalid start byte)                        rc=1, 0 dirty
```
Round 11's bare traceback is gone. **Both `open()`s in `PYSEAL` now carry the same handler** — the
tree's at line 155 and the staged one at 187 — which is what closes the shape this campaign met
five times: a read above the guard written to diagnose it.

### Change 2 — the repository-root check: CONFIRMED, three ways

```
REFUSE: …/clones/sub/tools is not the repository root (git resolves upward from a subdirectory;
        the window must open at the root)
REFUSE: …/clones/sub/packages/spine is not the repository root (…)
REFUSE: …/notarepo is not the repository root (…)
```
All three **rc=1, 0 dirty**, and all three fire at line 36 — **before the branch check, before the
clean-tree check, before anything reads a file.** N-25 is closed at its cause rather than at its
symptom: the subdirectory no longer reaches `PYSEAL` at all.

**And it is not a false-refusal trap.** A fresh clone reached through a **symlinked parent**
(`$S/clonelink/link1`) runs to `READY`, `rc=0`, 6 dirty — because `D="$(cd "$D" && pwd -P)"`
canonicalises before `git rev-parse --show-toplevel` is compared to it, so the two agree on the
physical path. The canonicalisation, the device+inode guard and the new root check compose.

**One NIT, recorded not demanded, on bytes that are frozen:** the same message's parenthetical —
*"git resolves upward from a subdirectory"* — is printed for a directory that is **not a git
repository at all**, where nothing resolved upward and `git rev-parse` simply failed. It names the
path and fails closed, so the hand is not misled about *what* to fix, only about *why*. Not worth
unfreezing for.

### Happy path — one fresh clone

`rc=0`, **6 dirty**, `fix_plan +92 −0`, `HANDOFF_LOG +37 −0`, entry **400 words** against
`FLOOR = 394`, banner present whole and wrap-safe **1**, `-- DRY RUN on …/clones/hp1` canonical,
`$TMPDIR` clean, **no `__pycache__`** anywhere.

### The census, on the final bytes

**420 lines. 73 exit sites: 2 in setup, 67 in PHASE 1, 1 in PHASE 2 (line 373), 3 in the read-back
(409, 412, 415). The first write to the repository is line 369.** Phase headers at 32 / 363 / 404.

Setup now carries **two** sites, not one — `${SHA:?…}` and the new `D="$(cd …)" ||` refusal, which
sits above the PHASE 1 header because it must run before `cd`. **PHASE 2 still has exactly one exit
site**, the copy-count assertion, and the read-back still has three. The trajectory across six
rounds: 54 → 63 → 69 → 73 sites, **every one of them added in PHASE 1 or in setup**, and the number
that never moved is the one that matters — **PHASE 2 has never had more than one, and the first
repository write has never been anything but the `cp` in the copy loop.**

---

## ACCOUNTING — ROUND 12

- **Both declared changes CONFIRMED and driven, each 0 dirty and pre-write.** N-25's handler fires
  with its advertised text; the root check fires three ways at line 36, ahead of every other world
  check; and neither is a false-refusal trap — a symlinked-parent clone still reaches `READY`.
- **Happy path `rc=0` / 6 dirty on a fresh clone.** Census re-run on the final bytes: **73 sites,
  2 / 67 / 1 / 3, first write line 369.**
- **New findings: none of any severity.** One NIT noted above about a message's parenthetical on a
  non-repository path, explicitly not worth unfreezing the bytes for.
- **The founder's checkout: 0 dirty, HEAD `2961a1f`, `main`, before and after**; every command
  against it a read. No wall opened, no secret printed, no model call, no network. All five render
  inputs absent at both ends. The four tooling digests are byte-identical at both ends; the package
  is byte-identical at both ends at **DELTA 4** (`2019d45a46083935`, `ade0af585421f6be`,
  `a1db347c82c67872`, `a4b31ff3b9c17107`, 156 witnesses). `__pycache__` newer than my start marker:
  **0**. `$TMPDIR` clean. Scratch removed. This report is the one write.

**Seven rounds ago this window could be walked to `READY` over a count the tree did not support,
could abort half-way through a landing without saying `REFUSE:`, and left its temporary files
behind on nine paths. It now binds the banner's numbers, the package's bytes, the land message's
digest and `main` itself to one doored artifact; proves all six paths writable before it writes
any; refuses a package that would narrow the walls it just checked against; and cannot be aimed at
the founder's checkout by any spelling, because it stopped comparing names. The last two rounds
found nothing in the scripts — only in the sentences they render, and those are now true too. On
the bytes I measured, `f647e623550e7314`, I have nothing left to break.**

SCRIPTS SAFE

---

## ROUND 13 — 2026-09-11 01:55 IST — THE REWORD, AGAINST THE CHECKS ONLY

**Worker `SPINE_TEST_WORKER=829`**. Scratch `…/tmp/sd7/`, removed at the close. **Subject: only
what the reword could break in the tooling's checks.** The prose itself is the banner door's, and I
did not judge it.

**Digests.** Window **`f647e623550e7314`** and fill **`75c5d1eece549ec4`** — **unchanged from round
12, so the entry literal and every check are the same bytes I already doored.** Drafts moved as
declared: banner **`4c46645b225e39f6`**, land **`bb4e892f2c6ab0cc`**. Package unchanged at DELTA 4
(`2019d45a46083935`, `ade0af585421f6be`, 156 witnesses).

**The real fill, run WITHOUT `--write`: `rc=0`, stderr empty**, every marker measured, and it wrote
nothing. **I touched none of the real render files.** For the record, measured not modified:
`banner-cure.txt` 6014 bytes `ad2a719c69bc4e17`, `land-msg-cure.txt` 4800 bytes
`b6d896c6961d8b52`, `cure-package-pins.txt` 408 bytes — and **the two `-as-doored` snapshots do not
exist yet**, which is correct at this point in the ceremony (they are copied after the banner door,
and the window refuses without them: driven in round 8 at line 51).

**My scratch render is byte-identical to the real one**, banner and message both — so every check
below ran on the bytes that will land. `MSGDIGEST` `b6d896c6961d8b52` matches the real message's own
sha256.

### The eight checks

| check | result |
|---|---|
| no placeholder survives (the window's own regex) | ✅ **0** in both |
| `PY4`'s splice guard, run verbatim on **both** renders | ✅ banner **972 words, 0 duplicates**; message **781 words, 0 duplicates**. The one adjacent same-word pair in each is `it.`/`It`, whose first token ends a full stop — the boundary exemption is still exercised, so the guard is not passing vacuously |
| the sentinel | ✅ present in the banner **and on line 1**; correctly **absent** from the message, which `PY4` never reads |
| exactly one `⟢`-date | ✅ **1** in the whole banner, and line 1 opens `**⟢ ` |
| the subject is the first line | ✅ line 1, **178 characters**, **byte-identical to the draft's line 1** (the re-wrap left it alone), line 2 blank |
| the 80-column re-wrap | ✅ **max body line 80 characters** (82 bytes — the em-dash arithmetic of F-9, PARTIAL by design); **no line >80**; **no line ends in a hyphen**, so no path or hyphenated name was split |
| the trailer | ✅ **9 paragraphs, the last is the two attribution lines**, and the window's own `tail -2` test passes verbatim |
| the entry literal | ✅ **400 words**, `FLOOR = 394` — and the window's digest is unchanged from round 12, so the literal is the same bytes |

**End to end on a clone** (declared two-line copy: `W=`, and the default in `D=` sed to
`/nonexistent` so nothing can fall back to the founder's path): **`rc=0`, 6 dirty**,
`fix_plan +94 −0`, `banner present whole and wrap-safe: 1`.

**Mechanical checks on the reworded renders — all clean.** **Strip rule: seven hits, every one
accounted** — five are the *instrument's* own refusals (a stale checkpoint, a walled path, `.envrc`),
one is `door.yml` as a filename, and one is the clause *"by the maker's own account"*, which cites
the source of a disclosure rather than describing anyone's conduct; that citation is the honest form
and is what round 9 asked for. **Retired claim strings: 0** of any of the six candidates in either
file, raw and unwrapped, counted without printing. **8+ digit runs: one**, `46083935`, inside the
staged `tools/session.py` digest — **N-24, expected and benign**, not a fresh hit.

---

## ACCOUNTING — ROUND 13

- **Every check the reword could have broken holds.** No placeholder, no splice, the sentinel on
  line 1, one `⟢`-date, the subject untouched at 178 characters, the re-wrap inside 80 columns with
  no hyphen split, the trailer intact and passing the window's own test, and the entry at 400 words
  against a floor of 394.
- **New findings: none.** Nothing in this round is mine to grade beyond the checks; the two clauses
  the banner door refused and the two it named are prose, and prose is its door, not mine.
- **The founder's checkout was not opened at all this round** beyond the fill's own read-only
  `git show`/`ls-tree` against `main`. **I did not touch the real render files**; their digests are
  recorded above as measurements. No wall opened, no secret printed, no model call, no network.
  `__pycache__` newer than my start marker: **0**. `$TMPDIR` clean. Scratch removed. This report is
  the one write.

**The reword changed 972 words of banner and 781 of message and moved nothing the tooling tests.
That is the outcome the last seven rounds were for: the checks are now indifferent to the prose,
and the prose is answerable to a different door.**

SCRIPTS SAFE
