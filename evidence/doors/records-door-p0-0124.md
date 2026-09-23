# RECORDS DOOR — P0 "a shreddable home for AI prose" · migration 0124

**Date:** 2026-09-19 · **Base:** `92c19335ccf7de54af46fecd016e62138631d1cd` · **Worker:** `SPINE_TEST_WORKER=3024`
**Model:** claude-opus-5 · **Effort:** maximum — **both REQUESTED, NOT MEASURED.** Nothing in my
harness reported back what served or at what effort. §4.7(7)'s read-back distinction is **unmet by
this door**, and I assert nothing about what judged.

**Vantage.** The landed commit alone, as the repository's records door in CI and as the next hand
will read it. I built none of this.

**How I built the commit.** I cloned `main` into my own scratch (named by worker id `3024`),
confirmed `git rev-parse --show-toplevel` pointed at that clone, and ran the window from inside it
with `LIBRATION_DRYRUN=1 BASE=92c19335ccf7de54af46fecd016e62138631d1cd`. The founder's checkout was
never entered and never written. Because the window refuses to open without a carried report, I ran
it against a **copy** of the package directory into which I placed one synthetic stub at
`pkg/evidence/doors/records-door-p0-0124.md` — a file whose entire content is a header line marking
it a rehearsal stub, the word MANIFEST, the ten rows reproduced below, and a last line reading
`RECORDS DOOR: SAFE TO LAND`. **The real package was never written to.** The arm was exercised
against a file I made, not against a report I am vouching for.

---

## MANIFEST

Every file under `build/p0/pkg/` except those under `evidence/doors/`, by full sha256, computed by
me from the package. These, and only these, are the bytes this signature covers. I sign nothing
under `evidence/doors/`, and neither `fix_plan.md` nor `session/HANDOFF_LOG.md`.

f2dde030a643d9bfb2e93baf76689be74966fd245c030317ea788b988de1078b  db/apply_harness.py
05a476134d44a3fd93e7edf448f43ff492308dcf6f1b330dfb22c68120bf11eb  db/migrations/0124_a_shreddable_home_for_ai_prose.sql
ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382  packages/spine/store/envelope.py
e2682042f0f77f7b6f4e4f8b4a4e6697424139f36ecb766c8dd4168dfac18e39  packages/spine/tests/test_access_matrix.py
a64ecb6c3171e2b8522a38bb012b0481b0cfc2243d96aefe254d1ba3d0acb99f  packages/spine/tests/test_console.py
8e24f17dfd4397c667b02c173d1ef01951545bda3fcafb4b486600fd5608221a  packages/spine/tests/test_migrations.py
5a88a54f1013bb34fa33213627992f7c261ebe9953a572902199b0a482ac5b22  packages/spine/tests/test_tenant_coherence.py
bea007c5c0df8514a7b82d699bd63411f6cd4c4f5a7f1297306fddff69bb196a  packages/spine/tests/test_understand.py
9a73b8bf7c251ff05bc252ca76ecd4e5cca5389ea0cb7e3fc5cdae6c76dc428e  packages/spine/understand/pipeline.py
1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac  packages/spine/understand/runs.py

Ten rows, ten package files, nothing uncovered. Verified in both directions after the window ran:
**every row recomputes against the landed tree**, and every path the commit changes outside
`evidence/doors/` and outside the two paperwork files is one of these ten.

**These ten digests are byte-for-byte the ten I signed in my previous report.** I diffed my previous
manifest against a fresh computation over the package: identical, all ten rows. No package byte
moved. That is the premise the carry-forward in section 3 rests on, and I measured it rather than
accepting it.

---

## 1 · THE FINDING I REFUSED ON — CURED, AND CURED STRUCTURALLY

I refused the previous attempt because all three landed texts named
`packages/spine/understand/worker.py::_pending_cards` in a disclosed residual, and no such file
exists. I said the cure was one word.

**The maker did not take the one word. It built the instrument that makes the whole class
impossible**, and then used it to find and fix the instance. `build/resolve-citations.py` takes a
text, a repository, a tree-ish and zero or more package roots, de-wraps blockquotes and line wraps,
and requires of every path-shaped code span: a full repository-relative path that exists; for
`path::symbol`, an actual definition of that symbol in that file; for `path:N-M`, that the file has
those lines. A bare file name is refused outright, because landed text cites full paths.

**I drove it rather than reading it.**

| what I fed it | its answer |
|---|---|
| its own `--self-test` | ✓ all 13 assertions hold |
| the three texts, at the base plus the package | ✓ all resolved, 13 citations each |
| **the exact defect I refused on**, re-inserted | **UNRESOLVED** — *"no such path in the tree-ish or under a package root"*, exit 1 |
| the shorthand `understand/runs.py::record_step` I flagged as cosmetic | **UNRESOLVED**, exit 1 |
| a real file with a symbol that does not exist | **UNRESOLVED** — *"no definition of record_stepx in packages/spine/understand/runs.py"* |

So the instrument catches the precise error I found, catches the lesser one I noted beside it, and
catches a third shape neither of us hit. **A finding answered with a checker is worth more than a
finding answered with an edit**, and this is that.

**It is wired where it has to be.** The window proves the resolver exists and **passes its own
self-test before any byte is written**; it then resolves the *filled* texts — the ones a reader
actually opens — against the target tree plus the package, and a failure sets the read-back's
failure flag, which blocks READY. I confirmed the wiring by reading both call sites and by driving
the failure end to end.

**And from my own vantage, which is the one that counts:** I extracted the commit message, this
landing's blockquote from `fix_plan.md`, and the handoff entry from the landed commit, and resolved
them **against the landed commit alone, with no package root at all**. Thirteen citations in each
of the three texts. **All 39 resolve. Exit 0.** That is the next hand's position exactly, and every
path, symbol and locator in the permanent record opens.

The cured sentence is also *true*, which is a separate question from resolvable: `_pending_cards` is
defined at `packages/spine/worker.py:332`, its body is 76 lines, and it contains **zero** mentions
of `shredded` and **zero** of `dek_registry` — so it does carry no shredded-card exclusion, as the
residual says. `packages/spine/understand/worker.py` returns zero entries at the commit.

---

## 2 · THE OTHER THINGS I RAISED

**The manifest form — CURED, and I drove the mechanism it describes.** The basis paragraph used to
say the rows were `<sha256> <path>`, one space, while the window requires two. It now reads *"a full
sha256, TWO SPACES and a repository-relative path."* I checked that this is true of the mechanism
rather than merely clearer: the window's row pattern demands exactly two spaces, and when I changed
one row to a single space the window stopped recognising it as a manifest row and refused the
landing — *"the carried report(s) sign only part of the package; unsigned:"*. The sentence now
describes what the code does.

**The shorthand — CURED.** The WHY section writes the full `packages/spine/understand/runs.py`.

**`fix_plan.md` still takes two inserted blocks — UNCHANGED, still advisory, still not refusing.**
The diff carries the banner as one contiguous blockquote of 78 lines under the anchor, and a
separate seven-line docket close appended above the base entry. I carry the earlier door's hedge
rather than restating it in stronger words: it judged the clause's referent **ambiguous**, found a
conforming shape was available, and **did not refuse**. Nor do I, and nor did I last time. The
appended line carries its own one-sentence justification. **Exact cure, if the founder wants the
clause satisfied literally:** narrate the close inside the blockquote and append nothing; otherwise
amend the clause to admit an appended close, under rule 34, in the landing that makes the change.

---

## 3 · WHAT DID NOT MOVE — CARRIED FORWARD EXPLICITLY

**This is a carry-forward, and I am naming it as one.** The ten package files are byte-identical to
the ones I signed before, and the base is the same commit. Every derivation I made over that pair
therefore still holds, and I am not re-deriving each from scratch; I am carrying these forward:

- `0124` is the next free number over 123 gapless migrations at the base; the file is 233 lines.
- `ENABLE ROW LEVEL SECURITY` over the comment-stripped corpus moves 55 → 56; `ENABLE ALWAYS
  TRIGGER` stays at 62.
- The four pinned assertions move in the diff exactly as the texts say: 55→56, 75→76, 33→35,
  336→348.
- The `CASE … END AS withheld` block is byte-identical between `0030` and `0124` at 1468 characters.
- Live, on a database built from migration zero: `spine.ai_prose` RLS-enabled and RLS-forced, no
  immutability trigger while `spine.ai_runs` keeps `ai_runs_insert_only`, both edges composite,
  `ai_runs_tenant_run_key UNIQUE (tenant_id, run_id)` present, console-owner column SELECT on
  exactly `{run_id, tenant_id, prose}`, and the disclosed array residual reproduced.
- The founder's rulings 44 and 48 are RULED, quoted verbatim, and present at the base, so rule 36
  holds for both citations.

**I did not leave the carry-forward on assumption.** I re-drove the package's own five test modules
at the rebuilt commit: **`Ran 119 tests … OK`, zero failures** — the same 119 as before, which is
what a byte-identical package against an unmoved base should produce. `python3.12` still has no
`psycopg` here, confirmed by import, so **3.12: NOT RUN locally (no psycopg)** for every module that
imports it, and the landing claims no run.

**What I re-derived fresh rather than carried**, because it depends on the texts or the window, both
of which moved: append-only (**22,262** base lines of `fix_plan.md` and **1,090** of
`session/HANDOFF_LOG.md`, all present in order, `−0` each, by my own line-by-line walk); the banner
being one contiguous blockquote; the citation resolution above; the three texts being one source;
and every sweep in section 4.

---

## 4 · THE GROUNDS THE EARLIER ATTEMPT WAS REFUSED ON

**No signature covered the landed bytes — still cured.** The carry arm holds: the manifest above
recomputes against the landed tree and covers all ten package paths with none left over. I had
previously broken the arm six ways and watched it refuse each time; this round I broke it once more,
on the two-space rule, and it refused again.

**Accounts of other doors' refusals with no text to copy from — still cured.** I re-swept all three
landed texts for eight patterns: `refus`, `round-[0-9]`, `third door`, `door measured`, `another
door`, `banner door`, `code door`, `records door`. **Every count is zero in every text.**

**Person data — still cured.** The landed diff adds **zero** lines containing an absolute
home-directory path. The session identifier appears at exactly one site, the trailer §4.9 requires.
Every landed file screens clean under the repository's own guard.

**Nothing of his.** Zero removed lines carry ⌁ or ⚑; zero paths under `sheets/`,
`exchange/founder-lane/` or `exchange/sealed-lane/` are touched.

**One source, now mechanically proven rather than asserted.** The generator's `--check` regenerates
all three texts from `gen/source.md` and reports *"agrees with the source"* for each, over nine
shared blocks, and runs the citation resolver in the same pass. My own independent measure
corroborates it: word-sequence similarity of 0.985 between commit message and banner, 0.992 between
commit message and handoff entry. A reader cannot be told three different stories.

---

## 5 · FINDINGS

### 1 · The citation check runs after the writes, not before them · **INFORMATIONAL — mitigation driven**

The window's own header states that every refusal is above the first write. The citation check is
not: it sits in the read-back, so an unresolved citation leaves fourteen dirty paths behind. The
texts are fully known before section 2 runs, so the check could be hoisted.

**I drove the mitigation rather than assuming it.** I broke a citation, let the window write, and it
refused at the read-back with fourteen dirty paths and printed a restore command. I ran that command
verbatim: **the tree returned to zero dirty paths.** The recovery path is exact and it works, which
is why this is informational and not advisory. **Exact cure, if wanted:** resolve the unfilled
templates in section 1 as well; the marker fills cannot change a citation.

### 2 · The resolver reads only backticked spans · **ADVISORY, latent not live**

Every citation is found inside a code span, so a repository path written as plain prose is invisible
to the instrument. In these texts that gap is **latent, not live**: the only un-backticked
repository paths are the two in the `Landing-Basis` trailer, `exchange/STANDING_AUTHORITY.md` and
`evidence/doors/`, and I confirmed both also appear backticked in the body, so both are in fact
resolved. A future text that cited a path *only* in the trailer would escape the check. **Exact
cure:** pass the trailer through the resolver too, or require every trailer path to appear in the
body.

### 3 · The commit message trips the repository's own person-data guard · **INFORMATIONAL, PRE-EXISTING**

The guard returns `email` on the commit message, because the §4.9 attribution trailer carries an
address outside its reserved-domain allow-list. This is a property of the mandated trailer, not of
this landing; the same trailer trips identically on almost every preceding landing. The guard is
wired to prompts and to the source tree, not to commit messages, so nothing goes red. Every landed
file screens clean. I name no address.

---

## NOT ESTABLISHED, AND WHAT WOULD SETTLE EACH

- **The gate's verdict on these bytes.** No capture exists at the commit; the gate has not run. The
  landing claims no oracle run, which is the honest form. Settled by running the gate.
- **The model and effort that built or judged this**, mine included. Settled only by a harness that
  reports what served.
- **`python3.12` behaviour** for every module importing `psycopg`, absent on this machine.
- **That a real carried report will contain what mine contained.** I exercised the carry arm with a
  stub I wrote. What I establish is that the arm and the resolver **enforce** their properties, not
  that any future report satisfies them honestly — a manifest proves which bytes were signed, never
  that the signer read them.
- **Anything about the earlier attempt's gate run or the review that refused it.** Those artifacts
  are not in this repository and I have rested no finding on them: everything in section 4 describes
  what the *current* texts and the *current* window do, measured by me.

---

## FOR THE FOUNDER

**The finding I refused on is fixed, and fixed better than I asked.** I said the cure was one word
in three texts. What came back is a shared instrument that treats a citation as a claim the way the
generators already treat a number: every path, every `::symbol`, every `:line` in the landed text
has to open against the tree it lands in, or nothing lands. I fed it the exact defect I had refused
on and it refused; I fed it the lesser shorthand I had waved through as cosmetic and it refused that
too; I fed it a symbol that does not exist and it named the file and the symbol. Then I took the
position that actually matters — a reader holding nothing but the commit — and resolved all
thirty-nine citations across the three texts against the commit alone, with no package root.
All thirty-nine open.

**That is the difference between a landing that is correct and one that stays correct.** A word I
caught this round is a word someone must catch every round; a checker wired above the first write
and again before READY is caught once. The generators derive the numbers, the carry arm binds the
bytes, and now the resolver binds the paths. The three classes of claim this landing makes — counts,
bytes, citations — each have an instrument behind them, and I have now driven all three to refusal.

**Nothing else moved, and I checked that rather than trusting it.** The ten package files are
byte-for-byte the ones I signed last time, so my earlier derivations carry forward and I have said
plainly which ones I carried rather than re-derived. I re-drove the package's own suites anyway:
119 for 119 green. Append-only holds at 22,262 and 1,090 base lines, all in order, nothing removed.

**What is left is one thing you may want to rule on and two that need nothing.** The docket close
still adds a second block to `fix_plan.md` alongside the banner, which is either fine or a
clause-conformance question depending on how the clause's referent is read; two doors have now
declined to refuse on it, and it is yours to settle if you want it settled. The citation check runs
after the writes rather than before, but I broke it deliberately and the printed restore command
returned the tree to clean, so the late placement costs a re-run and nothing else. And the resolver
only reads backticked spans, which in these texts changes nothing — the two plain-prose paths in the
trailer also appear backticked in the body, so both are checked — but a future text could slip a
path past it in a trailer.

**I sign.**

---

## ACCOUNTING

- **The founder's checkout** — at start: `92c19335ccf7de54af46fecd016e62138631d1cd`, branch `main`,
  zero dirty paths. At end: **identical**. I never `cd`-ed into it, never wrote to it, never changed
  its branch, pulled, stashed or froze it. Every window run targeted a clone, and I confirmed
  `git rev-parse --show-toplevel` before each one.
- **The real package was never written.** Every rehearsal ran against a copy. Where I mutated a text
  or a manifest row to drive a refusal, I restored the copy immediately and verified the restore.
- **Nothing posted, merged, pushed or re-run.** No `gh` call, no push, no PR touched, no model call,
  no network call.
- **No whole-oracle run.** The evaluation runner and the shard partitioner were never invoked. Every
  test was `python3 -m unittest` on named modules, serially, foreground.
- **Container:** one worker id, `3024`, mine alone; reaped, and none of mine remains. Two containers
  belonging to other hands were live throughout; I touched neither.
- **Walls honoured.** I entered none of the excluded trees — not the Codex directory, not the
  platform worktrees, not the campaign's execution directory. I opened no `sheets/`, no
  founder-lane, no sealed-lane, no `.env`.
- **Person data.** No span printed, no token printed, and no absolute home-directory path anywhere
  in this report — my scratch is named by its worker id. Screened with the repository's own guard
  before delivery: **clean, nothing flagged.** One note for whoever screens it next: a bare `\d{10}`
  regex hits **once**, inside the sha256 digest on the manifest row for
  `packages/spine/tests/test_access_matrix.py`. It is a false positive — the repository's guard does
  not read a hex digest as a telephone number, and the digest is a measured fact I will not alter,
  because changing one character would falsify the manifest. Screen with the repository's guard, not
  a bare pattern.
- **Corrections I made to myself.** My first extraction of this landing's blockquote from
  `fix_plan.md` did not stop at the end of the block and swept in every prior landing's banner —
  10,528 lines instead of 78 — which produced 407 spurious unresolved citations belonging to other
  landings. The instrument was mine and it was wrong; I fixed the stop condition, re-ran, and the
  true figure is 13 citations in each of the three texts, all resolving. I record it because a count
  my own script produced needs checking like any other claim, and because an uncorrected version of
  that mistake would have been a false accusation against this landing.
- **What I could not verify** is the section above, each with what would settle it.

RECORDS DOOR: SAFE TO LAND
