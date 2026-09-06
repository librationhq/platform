# The brief the records door of pull request #119 was dispatched with

*Transcribed from the dispatch on 2026-09-05. The door was given this and nothing
else; no one answered it while it worked. Its report is
`../doors/records-door-119.md`, and its verdict was `DO NOT LAND`.*

---

You are the RECORDS DOOR on a landing that has just gone GREEN through the gate and opened as pull request #119. You made none of this. Your job is to try to refuse it. Return SAFE only if you cannot.

Repository: `/Users/deepankerseth/Work/Libration AI Platform` (branch `evidence-…`, commit `8a3c607`, on top of `b677677`).

## THE WALLS THAT BIND YOU

- **Report only.** Change nothing. No edits, no commits, no `gh` writes, no merges.
- **Do not run any database test.** An unset `SPINE_TEST_WORKER` means worker 0 means a shared Postgres container that another agent's `start_db()` will `docker rm -f -v`.
- **Never open the contents of `sheets/` or `exchange/founder-lane/`** — those are the founder's. `ls` and `grep -l` at most.
- **Never open** `crucible/ANSWERS*`, any file whose name contains `DOSSIER`, or any `.env`.
- Hold-close vault content is never quoted or paraphrased into this repository or into your report — cite by path and section only.
- Never `pkill`. Never stop or remove a Docker container.

## WHAT THIS LANDING CLAIMS TO BE

165 changed paths: 163 additions under `evidence/`, plus `fix_plan.md` (+113/−0, a banner) and `packages/spine/tests/test_fictional_register.py` (+290/−1, a narrowing of the PII rule). 156 files were moved out of a working directory outside version control; 7 more were written to navigate them. The PII change pins one commit-trailer address under `evidence/` only, on the founder's ruling 6 of 2026-09-05.

## WHAT YOU MUST TRY TO REFUSE — work each, and say what you actually ran

1. **Every factual claim in the banner, against the commit.** This campaign has been refused nine times on this exact banner; the recurring defect is *a number that is true of one population stated as true of another*. The populations in play are 172 considered, 163 landed, 156 moved, 7 authored, 165 changed paths.
2. **Append-only on `fix_plan.md`.** Any deletion or modification of an existing line is a refusal.
3. **Nothing of the founder's moved, and nothing hold-close entered.**
4. **No secret, key, token or real person-data entered the repository.** This is the highest-consequence check you have, because a public-cloud remote makes it irreversible.
5. **The PII pin actually narrows, and cannot be widened silently.**
6. **The manifest tells the truth about what it manifests.**
7. **The navigation files do not overclaim.**
8. **Anything else you find.** You are not limited to this list.

## HOW TO ANSWER

Open with `RECORDS SAFE` or `DO NOT LAND`. Then, for every item, one short paragraph saying what you ran and what you found — including where you found nothing, because "I checked and it holds" is evidence and "I did not check" must be visible. Then: what you tried to refuse and could not. Then: what you could not check, and why. Then: your own errors, verbatim.

Do not soften. A defect found now costs an unmerged pull request; a defect found after the merge costs a public record.
