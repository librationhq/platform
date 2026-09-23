# CODE DOOR — P0 · "a shreddable home for AI prose" · migration 0124

**Model and effort:** requested `claude-opus-5[1m]` at `maximum`; **neither is read back from
the harness and neither is asserted.** **Date read:** 2026-09-19 (IST). **Tree judged against:**
`92c19335ccf7de54af46fecd016e62138631d1cd`. **Worker:** `SPINE_TEST_WORKER=3021`.
**Built none of this.** Read-only throughout; every drive in a clone under my own scratch, named
by that worker id, and every window drive from a copy of the package directory.

---

## MANIFEST

Every file under `build/p0/pkg/` outside `evidence/doors/`, by full sha256, repository-relative,
computed by me. Nothing else is signed — not `fix_plan.md`, not `session/HANDOFF_LOG.md`, not
this report's siblings — because those are written after this door ran, so carrying this report
changes nothing it signs.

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

---

## 1 · THE TEN PACKAGE FILES — CARRIED FORWARD, AND I SAY SO

**No package byte moved.** I re-measured all ten against the manifest my previous report signs,
reading that manifest off that report on disk rather than from memory: **10 of 10 unmoved, 0
moved.** The package is still ten files and still carries nothing under `evidence/doors/`.

**For these ten I am carrying my previous derivations forward rather than re-deriving them, and
this is that statement.** Those derivations were made against the same bytes, most recently
re-driven in full against this same tree — `92c1933`, which is unmoved since — and they covered:
the database built from migration zero and its census (RLS live 52 | 52 of 66; governed
foreign-key floor 35; internal RI triggers 348 with none non-`ALWAYS`; `ALWAYS` triggers live
57; corpus `ENABLE ROW LEVEL SECURITY` 55 → 56, `ENABLE ALWAYS TRIGGER` 62 unmoved,
`ENABLE REPLICA TRIGGER` 0); the composite `(tenant_id, run_id)` edge made to bite with a second
campus; a real `NOSUPERUSER NOBYPASSRLS` role seeing 1 row in its own campus and 0 in another
and 0 with the GUC unset; the one guard refusing a mismatched, an unset and a malformed
`app.tenant_id` on both new set-computing readers; the erased member's single act leaving
`prose` `{}` and `content_text` `''` with two registry rows shredded; the second U-step
withholding rather than crashing while a different reporter on the same card still stores; the
card-less slice and the unregistered class refusing by name; and the six suites green.

**I did not re-run them this round and I do not present them as re-run.** What I did re-measure
is that the bytes they were made against are the bytes here.

## 2 · THE DELTA, JUDGED WHOLE

Nine files moved or arrived; I measured every one against the digests I was sent and **all nine
match**: the three texts, the window, `gen/source.md`, `gen/build-p0.py`, the new
`build/resolve-citations.py`, and `build/doors-provenance.py` (`gen/facts.py` unmoved, as
stated).

**Both of my previous findings are cured, and cured in the single source.**

- The residual that cited a file which does not exist now reads
  `packages/spine/worker.py::_pending_cards` — the real module, where `_pending_cards` is
  defined at line 332 — at `gen/source.md:99`. The substance was always true and is now
  retrievable.
- The edges sentence now reads: *"It carries three foreign keys: `tenant_id` into the tenant
  registry `spine.tenants`, and two COMPOSITE edges — `(tenant_id, card_id)` into `spine.cards`
  and `(tenant_id, run_id)` into `spine.ai_runs`."* That is exactly what I measured on the live
  schema: three foreign keys, one single-column into the tenancy root, two composite. The count
  a reader takes from the sentence and the count the catalog gives are now the same.

**The provenance is round-free**: the three previous round-named rows are gone and
`code-door-p0-0124.md` is declared, which is the name this report is written under. My previous
report stays on disk as that round's record and is no longer declared, so it cannot be carried.

**The generator still renders all three texts from one source** — `--check` reports all three
agree, nine blocks into each — and it wrote nothing: the three digests are identical before and
after.

## 3 · THE RESOLVER — TREATED AS A CHECKER

`build/resolve-citations.py` is new code that gates a landing, so I asked of it the only question
worth asking: **can it pass what it should refuse?**

Its own `--self-test` passes (13 assertions). I then drove **fourteen cases** of my own
construction against the real repository and the real package:

| case | result |
|---|---|
| the wrong-directory path my previous round refused over | **refused**, exit 1 |
| correct path + `::symbol` | resolved, symbol located at its line |
| miscased path whose file is only in the tree-ish | **refused** (git is case-sensitive) |
| **miscased path whose file is under a package root** | **RESOLVED — see F-1** |
| miscased `::symbol` | **refused** |
| `:line` beyond end of file | **refused**, with the file's real length |
| `:line` in range | resolved |
| bare file name | **refused** — "landed text cites full repository-relative paths" |
| partial path | **refused** |
| parent traversal `..` | **refused** — "not repository-relative" |
| absolute path | **refused** |
| directory with trailing slash | resolved as a directory |
| `.sql` symbol via `CONSTRAINT` | resolved |
| non-citations (`spine.ai_prose`, `jsonb`, `0007`) | correctly not treated as citations |

Thirteen of fourteen are right, including the regression case. Its de-wrapping is span-aware,
which matters because the banner is one line that the window re-wraps into a blockquote; a wrap
that lands mid-path yields a span with a space, which fails the path shape and refuses — failing
closed.

**And the window really gates on it.** I drove the window from inside a clone whose resolved
`--show-toplevel` I checked against my own path before every run, from a copy of the package
directory, never `cd`-ing into the founder's checkout. Six drives:

| drive | outcome |
|---|---|
| unmutated | reaches `READY` |
| a citation broken to a wrong directory | **exit 1, no `READY`**, and it prints the exact restore command |
| a `:line` beyond the file | **refused**, no `READY` |
| a `::symbol` not defined | **refused**, no `READY` |
| the resolver file removed | **REFUSE: the citation resolver is missing** |
| the resolver sabotaged to pass everything | **REFUSE: the citation resolver fails its own self-test** |
| restored | reaches `READY` again |

That fifth and sixth pair is the part I want on the record: the window does not merely *call* the
resolver, it requires the resolver to pass its own self-test first, so a resolver quietly
neutered into approving everything blocks the landing instead of waving it through.

**On today's bytes the resolver is not doing the work alone.** I checked every path citation in
the three texts myself, case-exactly, against `git ls-tree` at `92c1933` plus the package set —
**13 distinct citations, all present case-exactly, none missing.** So F-1 below is a hole in the
instrument, not a defect in what lands today.

## 4 · THE CARRY ARM AND THE PRECONDITION CHECKER

The carry arm accepts this report's manifest: **1 carried report signs all 10 package files
outside `evidence/doors/`, by full sha256.** Read-back on the drive: `fix_plan.md` and
`session/HANDOFF_LOG.md` both **`−0`**, markers left **0**, residue as expected.

I also drove my own report in with a `NOT SAFE TO LAND` last line and the arm refused on the
verdict — so if I had held, the hold would have been a judgement and not a malformation.

`check_landing.py` (not in the tree at `92c1933`; I ran the restraint package's copy from
`evals/` inside my clone) on the window's **filled** commit message — 0 markers left, 14 landed
paths: **`✓ all five checks clean`, exit 0, under `python3.14` and `python3.12` alike.** Its
digest check is no longer vacuous: **10 claims added, 10 checkable against the tree**, each
verified against my manifest.

---

## 5 · FINDING

### F-1 · THE RESOLVER PASSES A MISCASED PATH UNDER A PACKAGE ROOT — instrument, not landing.

`Tree.read` asks the package roots first, and it asks them with a plain `open()`. This
filesystem folds case. So a citation to `packages/spine/understand/RUNS.py` — a file that does
not exist under that name — **resolves**, and the resolver exits 0. The same miscasing against
the tree-ish is correctly refused, because `git cat-file` is case-sensitive. I drove both.

**Why it matters even though nothing is miscased today.** The asymmetry is exactly backwards
from where the risk lies: the package root holds the files the landing *adds*, so a miscased
citation to a file this landing introduces is the one kind the tree-ish fallback can never
catch. Once landed, that path is read on GitHub and in CI, both case-sensitive, where it
resolves to nothing — which is the defect this instrument exists to prevent, arriving through
the instrument.

**Scope, stated plainly so this is not read wider than it is.** `build/resolve-citations.py` is
campaign tooling; it does **not** land — 0 occurrences inside the package. Today's three texts
carry 13 path citations and I verified every one case-exactly by `git ls-tree` independently of
the resolver: **none is miscased.** So this is a hole in a gate, not a flaw in the bytes, and I
do not hold the landing for it.

**Exact cure, which I tested on this filesystem before proposing it.** In the package-root
branch of `Tree.read`, require the path to be case-exact rather than merely openable: walk the
segments and require each to appear verbatim in its parent's `os.listdir`. Measured here:

```
packages/spine/understand/runs.py    open()=True   case-exact=True
packages/spine/understand/RUNS.py    open()=True   case-exact=False
packages/spine/UNDERSTAND/runs.py    open()=True   case-exact=False
```

A per-segment listing check separates them; `open()` alone does not. The tree-ish branch needs
nothing — git already does this.

## 6 · THE SIX CLASSES

1. **A measurement attached to a tree it was not made in — CLEAN.** `main` is unmoved at
   `92c1933`; the ten package files are unmoved; and I say explicitly which derivations I carried
   rather than re-ran.
2. **A universal spanning populations measured in different trees — CLEAN.**
3. **A closed count whose members I can enumerate and whose count is wrong — CLEAN, and one
   was cured:** the edges sentence now states three foreign keys and identifies the two that are
   composite, which is what the catalog shows.
4. **A false attribution — CLEAN.**
5. **A claim the artifact contradicts — CLEAN, and the previous instance is cured:** the
   residual's path now opens, and an instrument now refuses before `READY` if any citation does
   not.
6. **A dangling referent created by a reorder — CLEAN.** The texts are rendered whole from one
   source and `--check` proves the three agree.

## 7 · NOT ESTABLISHED

- **The model and effort** that built and judged this. The texts assert neither, which is right.
- **The oracle on these bytes.** The texts claim no run; the runs in this report are mine, not
  the gate's, and I am barred from every `gate-*` and `*capture*` file.
- **The state of the four landings ahead of P0.** A fact I was given and did not open.
- **The doors README split** the window printed. The total I can derive; the per-file
  attribution comes from a provenance file that does not land.

## FOR THE FOUNDER

Both things I held for last time are fixed, and fixed in the one source the three texts are
rendered from, so they are fixed in all three. The residual now names `packages/spine/worker.py`,
which exists and where the function really is; the edges sentence now says three foreign keys and
names the two that are composite, which is what the database actually has.

The interesting work this round was the new resolver, because it is a gate, and a gate deserves
the same suspicion as the thing it guards. It is good. I put fourteen cases through it and
thirteen are right, including the exact mistake I refused over last time — it catches it. Better
than that, the window will not run at all if the resolver is missing, and it will not run if the
resolver has been quietly changed into something that approves everything: it makes the resolver
pass its own self-test first. I sabotaged it to prove that, and the landing blocked.

I found one hole and I am not holding for it. The resolver looks for a cited file in the package
before it looks in the repository, and it looks with an ordinary file open, which on this machine
ignores capitalisation. So a citation that miscapitalises a file the landing is *adding* would be
waved through here and then fail to open for anyone reading it on GitHub or in CI. Nothing in
today's texts is miscapitalised — I checked all thirteen citations myself against git, which does
care about case — so the bytes landing are sound. The fix is small and I tested it before
proposing it. It belongs to the instrument, and the instrument does not land.

Everything else I drove, and it held.

## ACCOUNTING

- **Founder's checkout** — `main`, `92c19335ccf7de54af46fecd016e62138631d1cd`, **0 dirty**, at
  open and at close. I never `cd`-ed into it; I read it only through `git -C` and cloned from it.
  No write, no branch change, no pull, no stash, no freeze.
- **Nothing posted, merged, pushed, or re-run.** No `gh` call, no model call. Every commit I made
  was a throwaway in my own scratch clone and went with it.
- **The real package directory was never written**: still exactly ten files, none under
  `evidence/doors/`. Every window drive used a copy.
- **Window drives** only from inside a clone whose resolved `--show-toplevel` I compared against
  my own path first.
- **No whole-oracle run.** `evals/run_evals.py` and `evals/statespec_shards.py` never executed.
- **Container** `spine-intake-test-pg-3021` — none created this round; none of mine left behind.
  No other worker's container touched.
- **Scratch** — under this session's temporary directory, named by worker id `3021`; removed.
- **Never entered** `~/.codex/`, `~/Work/.libration-platform-worktrees/`, or
  `~/Work/libration-campaign/execution/`.
- **No absolute home-directory path appears anywhere in this report.**
- **The maker's claim was given to me to drive, not to believe, and I drove it**: fourteen
  resolver cases and seven window drives of my own construction, plus an independent case-exact
  check of every citation in the three texts that does not use the resolver at all.

CODE DOOR: SAFE TO LAND
