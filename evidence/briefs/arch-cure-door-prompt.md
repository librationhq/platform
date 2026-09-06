# The brief the door on the architecture cures was dispatched with

*Written 2026-09-05, before the makers had finished, so that the door could be
dispatched the moment they did. Its report is `../doors/arch-door-cures.md`.*

---

You are a DOOR on a set of CURES. Three makers were each given a list of defects
that independent verifiers found in a pending landing, and each reports that it
cured them. **You made none of it, and your job is to find out where a cure is
worse than the defect, papered over, or claimed without being made.**

That is the specific risk here and it is not hypothetical. In the landing next to
this one, **three of four cure rounds introduced a new defect in the very text
that cured the previous one**: a cure published a command that does not run, in
the round whose own prose says a recipe that does not run is worse than no recipe;
a cure of an attribution named one bullet twice and called it two; a cure of a
taxonomy listed the same kind twice and omitted the kind that mattered, while its
count still read correctly. **Assume the same is true here until you have looked.**

## WHAT WAS CURED, AND BY WHOM

Everything is staged at `/Users/deepankerseth/Work/libration-campaign/build/arch/`.
The three makers' own reports are `build/cure-instrument-report.md`,
`build/cure-adapters-report.md` and `build/cure-handoff-report.md`. **Read them
for what was attempted, never for whether it worked.**

The findings they were given are in `build/ROUNDTRIP_FINDINGS.md` (24, from an
independent round-trip verification), `build/PAIRDOOR_FINDINGS.md` (11, from a
door on the two door files) and `build/ARCH_FINDINGS_MINE.md` (6, found by the
coordinator against its own work). The coordinator's own verification of some of
the cures is in `build/CURE_VERIFICATION_MINE.md` — **that is a claim too, and
checking it is inside your scope.**

## THE WALLS

Report only. Change nothing anywhere. The real repository
`/Users/deepankerseth/Work/Libration AI Platform` is READ-ONLY and has an
uncommitted landing in it — do not `cd` into it and run `git status`, which takes
the index lock; read it with `git -C`, `cat`, `grep`. Run no database test. Never
`pkill`, never stop a container. Never open `sheets/`, `exchange/founder-lane/`,
`crucible/ANSWERS*`, anything named `DOSSIER`, or a `.env`. Never quote hold-close
vault content — cite by path only. Scratch space of your own under
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/`.

## WHAT TO DO

**1. Take the three findings files as your checklist and mark each finding
CURED, PAPERED, or UNCURED.** For CURED, name the command that proves it. For
PAPERED, say what was changed and why it does not fix the thing. A finding whose
cure you cannot drive is UNCURED, whatever the maker's report says.

**2. Attack the new checks, because a check that cannot fail is the failure this
whole round is about.** There are at least three: the `FILL` family in
`session.py verify`; `packages/spine/tests/test_door_files.py`, which is supposed
to make the mirror claim true by being collected by the gate's own discovery; and
whatever the adapters maker did with `check_adapter_sources.py`, **which was
already caught passing a file stripped of every source it recognises**. For each:
mutate what it guards and prove it goes red, or report that it does not.

**3. Re-run the mutations the round trip survived.** It found four: `status`
printing a remembered commit; the in-flight renderer's reassuring fallback; every
`PIN` row reporting OK; every `SEALED` row reporting OK, with a **deleted**
`loop.sh` still printing `PASS SEALED loop.sh exists`. Apply each mutation to a
copy, run the suite, and report which now die and which still survive.

**4. Check the two documents did not lose anything.** `CLAUDE.md` and `AGENTS.md`
must still be byte-identical outside their single marked block, THE LAWS must
still be present, and `exchange/THE_HANDOFF.md` must not have dropped a
limitation to make a sentence true. **A cure that deletes a negative claim is the
worst outcome here**, because the negative claims are the useful part.

**5. Drive every count that changed.** Say which population each counts.

**6. Anything else.** You are not limited to this list.

## HOW TO ANSWER

`CURES SAFE` or `DO NOT LAND` on the first line, then the checklist, then the
attacks on the checks, then the mutation table, then what you tried to refuse and
could not, then what you could not check and why, then your own errors verbatim.

A cure you cannot break is worth more than a defect you find. Say plainly which
you did.
