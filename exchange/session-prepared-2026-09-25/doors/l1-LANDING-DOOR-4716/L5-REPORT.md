*Saved by the orchestrator from door 4716 (L5, pull request 310)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 7 of 7 in that transcript.*

# DOOR 4716 on pull request #310 (L5: r16 units 31–32)

I am Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined and cannot observe the effort that served.

I landed, pushed, merged, commented, reviewed and cured nothing, and spawned no agents. The harness refused none of my commands.

**Clock:** 12:26:38 IST at the start and 12:29:46 IST at the end (`date`).

## Basis

**The pins**
- **Head:** `7cfa8c36c9b576f58dd0ae929e22df08b89251da`, tree `d342bcf8`.
- **Product head:** `db62e721`.
- **Base:** `6efd8538`.
  - `ls-remote` reads `main` there.
  - Its tree is `9e3fbc15`, #309's exactly: L4 landed the bytes I doored.
- **C:**
  - my read pin is `1720bec237dd6128bad6f31aefbcfcf4321621bb`;
  - the pin the copies name, `f6184649`, is an ancestor of the remote records branch;
  - the brief `l5-LANDING-MAKER-4715.md` (20 lines) and `REPORT-L5.md` (169 lines) were read whole.
- **Where I worked:** my own detached worktree `S/4716/wt`, made from W2's store at `7cfa8c36`. My scripts are `S/4716/scripts/*_l5.py`.

**The maker's report:** every figure I checked is true.

## 1. The carry is exact

- **Counts:**
  - `rev-list --count 6efd8538..db62e721` = **6**;
  - `..7cfa8c36` = **7**, with 0 merges;
  - `7cfa8c36^` = `db62e721`.
- **The `-x` lines:** every last one is the stack sha (`6898cf51`, `aff71b0a`, `747d4ba5`, `6f079594`, `3bde7fb1`, `fe19e2b5`).
  - Patch-id equal to the stack's for 6 of 6.
  - Counts per commit: 2, 2, 1, 1, 1, 1.
  - #79 and #80 name `4379743d` and `3d067a46` first.
- **Where each lives:** every stack sha is an ancestor of the remote `codex/governed-handoff-root-r3`; no carried copy is.
- **The two invariants:**
  - `git diff --quiet fe19e2b5 db62e721 -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` gives rc=0;
  - `db62e721`→`7cfa8c36` gives rc=0.
- **What is absent:** of #85 onward plus the newer stack commits (73 in all), none is present. My script's label still read "#79 onward", stale text from my `sed`; the population is #85–#152 plus five newer commits. No earlier stack sha is re-carried.

**Rule 38 and the two first local commits: not required.**
- `4379743d` and `3d067a46` are **patch-equal** to the stack commits `6898cf51` and `aff71b0a` (patch-ids `aa7f03758f78…` and `de2f60171c01…`). They are built on #77 rather than #78.
- They sit only on local `codex/living-candidate-acquisition-root` and on no remote ref.
- No carried report names them (0 files), and no message sentence names them. The message says the line "names the maker's first local commit, which no carried report names and this landing does not push".
- Door 4651 signed the stack commits: "the four exact commits the door names", all on the remote. So the landing rests on nothing unretrievable. Only a provenance reference in two carried `-x` lines dangles, and its patch is retrievable as `6898cf51` and `aff71b0a` (A1).

## 2. The manifest and the copies

**The manifest** (paired by `-x` line)
- It gives **2 identical, 1 generated, 3 in all**, with 6 of 6 picks paired.
- `living_candidate.py` is touched by 2 picks in 2 units, and `test_living_candidate.py` by 4 picks in 2 units.
- Per-pick hunk identity outside the map: 0 mismatches.
- All 3 message rows match.
- **The `web/` tree** is `b9aab38b` at `fe19e2b5`, `6efd8538` and `7cfa8c36`.

**The copies**
- **All 6 are byte-equal to their sources at `f6184649`**, mapped by blob. None has a first-line disclosure.
- **Scans:** 0 account-name, 0 co-founder, 0 refused addresses, 0 non-fictional lines, 0 digest-shape lines; marker hits are walls or waiver wording only.
- All six stack commits are on the remote stack ref, so no backup was needed.

## 3. Quotations, the CONDITIONAL and its closing, and independence

The message's 26 quotations: 24 are verbatim in the copies, the r14 records, the carried messages or rule 28's file. The other 2 are a check-run name and a self-quote. That includes both makers' intermediate-red sentences.

**The makers of both units**
- `MAKER-HAND.md:3`: "Maker account only; independent source/runtime review remains owed.";
- `MAKER-HAND-consistency.md:3`: "Independent recheck remains owed.";
- both headed "root maker account" (line 1 of each).

**Door 4651**
- On the CONDITIONAL (`DOOR-4651-conditional.md:3`): "CONDITIONAL against the reviewed C3 inconsistent-primitive-output refusal contract."
- Its condition, same line: "narrow inter-stage conservation/aggregate consistency, not a demand for a second criteria engine…".
- Its independence (`:5`): "I authored the earlier design review, not product or witness source."
- The re-check (`DOOR-4651-recheck.md:3`): "SAFE within the existing fictional engineering acquisition profile. The three bounded C3 conditions are closed on exact `fe19e2b5…`", and "No implementation or witness source was authored by this checker."
- At `:14`: "Nothing was skipped, removed, hollowed or changed to make the correction pass."

**Ruling 89 and ruling 28**
- One non-builder reviewer, door 4651, for both units. **Ruling 89's letter is met.**
- For ruling 28's proviso on a CI-door could-not-judge: **I am the second checker that built none of it.** I built none of L5, and this report signs it.

**The two records doors**
- They review records, not these bytes, each saying so: "records fidelity only, not another feature signature or new authority".
- Records door 4651: "I did not author these checkpoint commits." (`RECORDS-R14-R15-DOOR-4651.md:7`).
- Carrying them is disclosed as the maker's reading.

## 4. The holds

- **The four held names** in the carried diff `6efd8538..db62e721`: **0 hits**.
- **The candidate module's imports:** the stdlib, `psycopg`, `criteria.expand`, `criteria.people`, `reasons`, `tenancy`. No `proof/verify.py` and no verifier.
- **Its substance** (I read `_context` and `_result`):
  - It reads the approved notice's snapshot and the release refs pinned by that snapshot (`signed_snapshot_id`, `graph_release_ref`, `ontology_release_ref`) as context, under tenant-predicated queries.
  - It runs the ordinary primitives and returns a frozen observation. Its result declares `"signed_to_executed_criteria_continuity": "unknown"`, B2 and B5 `"unevaluated"`, and `"live_purpose_audit_custody": "unresolved"`.
  - It computes **no living-against-signed comparison, no tenant head and no per-card verification**.
- **Conclusion:** the held PR-76 comparison, whose rejected witness was to be made on a fresh branch from this very cut `fe19e2b5`, is not in these bytes in substance. The module's docstring says: "Nothing here seals an assessment, writes an event, reconstructs history, or decides B2/B5."

## 5. No register entry is owed

- Both modules have 0 scanner-shaped calls (no `os.walk`, `glob`, `ast.parse` or `open`).
- `living_candidate.py` is a product module with no product caller.
- `test_living_candidate.py` is its behaviour witness.
- There is no `tools/`, `evals/`, gate or workflow path.

## 6. The red intermediate trees: disclosed and true of the bytes

- **The product module:** absent at #79 (`f9a76bc2`) and #80 (`adfcbb57`), which carry only the witness; present from #81.
- **The map census:** 158/149 at #79–#80 against an actual 159/150, and 159/150 from #81, matching the tree.
- **#81's setup ERROR** and **#83's three reds** are the makers' own recorded words, quoted verbatim, cured by #82 and #84. They are not re-run by me.
- No oracle was recorded at any intermediate tree, as the message says.

## 7. `check_landing`, the basis, holds and walls

`python3 -B evals/check_landing.py --base 6efd8538 --head 7cfa8c36…` exited **0**:

```
check_landing: base 6efd8538  head 7cfa8c36c9b5  7 commit(s)  10 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 7 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 1535 added line(s) in 10 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```

**The basis**
- It cites rulings 122 and 124, 89 and 64, and names landing door 4716. It is lawful.
- **No 123 is right:** my own intersection of `git diff --name-only 88f9603a fe19e2b5` (3 paths) with `main`'s 14 bound names plus the contract is `[]`.
- The first-made `8bd0b547` (12:22:51) and the amended `7cfa8c36` (12:23:32) both have tree `d342bcf8`. The push was at 12:23:49. The carry was at 12:19:36, and the log line reads "12:20 IST".

**Holds and walls**
- The 10 paths: none sealed, none walled, no `exchange/` or `web/` path.
- `CHECKER_CHANGES.md` and `CAPABILITY_LEDGER.md` are byte-equal.
- The log keeps `main`'s bytes as a prefix (125,937 → 126,245).
- `archmap --check`: "byte-equal to regeneration", exit 0.
- `check_source()`: PASS, 14 files, 6 ids.
- **§4.7 (4):** the title equals the subject, and the PR body equals the message minus its subject and trailer paragraph plus one final newline.

## 8. The r14 oracle, the web tree, rule 28

- **The r14 log at `f6184649`:**
  - line 1: "Exact source fe19e2b53ccbb58cced41d2210ed5adbc4c1ce56 …";
  - lines 15–16: the two standing waivers;
  - line 25: "== RESULT: GREEN ✅ ==".
- **The invocation result:** `source fe19e2b5…`, `exit 0`, finished `2026-09-28T17:27:57.937677+00:00`.
- **The web tree:** `b9aab38b`, unchanged.
- **Rule 28** is quoted whole with its proviso, verbatim with the file apart from its line wraps.

## 9. CI on `7cfa8c36` (raw API, read at 12:29:36 IST)

| Run | State at my read |
|---|---|
| `the deterministic checker` (required) | `completed|success` |
| `console witnesses (vitest)` | `completed|success` |
| shards 1–6 | `in_progress` |
| `success-condition (the oracle)` (required) | not yet listed |
| `the door (libration-door)` | `in_progress`, no review posted |

- `gh pr view 310`: OPEN, MERGEABLE, BLOCKED.
- I did not wait.

## 10. Anything new: see A1

## BLOCKING

**None.**

## Advisory

- **A1. The two first local commits could be pushed for provenance completeness, though rule 38 does not require it.**
  - Pushing `codex/living-candidate-acquisition-root` would make `4379743d` and `3d067a46`, named in the carried #79 and #80 `-x` lines, resolvable from the remote.
  - That would be consistent with L4's push of its first cut.
  - Their patches are already retrievable as the patch-equal stack commits, and nothing the landing rests on needs them. The orchestrator's call.
- **A2. Read the CI door and `success-condition` on #310 at merge time.**
  - A judging REFUSAL binds under ruling 28.
  - A could-not-judge is recorded, and its proviso is met by door 4651 and this door.
- **A3. The landing's base is also the held lane's future base.** `fe19e2b5` is the base the held PR-76 comparison witness was to be written on. L5 lands it with no held byte, but the next hand should know that the held lane's base is now on `main`.

## Could not verify

- **The makers' and door's own runs** (#81's setup error, #83's reds, door 4651's probes, the r14 oracle): read, not re-run.
- **The CI door's verdict and `success-condition` on #310.**
- **Whether reused ids are one agent;** hold-close by paraphrase.
- **Slips, disclosed:**
  - one `sed | python3 - <<EOF` construction fed the heredoc, not `sed`'s output, to Python, so it wrote an empty script. I re-wrote the checker directly.
  - one loop hit zsh's `:A` modifier (`$c:ARCHITECTURE…`), and I re-ran it with braces.
  - Neither changed any result.

## Closure

- **The scratch worktree is removed.** `git -C W2 worktree remove S/4716/wt` returned rc 0 on a clean tree (0 porcelain lines), and `worktree list` shows 0 entries for `4716`.
- **Nothing of mine is on disk outside `S/4716/`.** I created no ref and pushed nothing.
- **Untouched:** the landing worktree, W2's tree and C.
- **Walls:** I opened no walled path and no vault path.

SAFE
