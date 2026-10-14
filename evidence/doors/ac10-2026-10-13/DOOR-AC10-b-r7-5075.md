*Saved verbatim by the orchestrating hand from door 5075's round-7 SubagentHandback message (DOOR-AC10-b round 7: rulings 64(b)/89/235 and 123 over AC-10's delta `77b93485c..436acf0de` and its landing package; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:14 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. Its own first disclosure — a scratch extraction made without the wall exclusions, read by a byte-comparison script, never viewed, deleted at once — is a slip of the door's tooling; nothing walled entered any record.*

DOOR 5075, round 7: rulings 64(b)/89/235 and 123 over AC-10's delta `77b93485c..436acf0de` (one commit) on `claude/ac10-crash-5021`, and over its landing package under `<S>/5021/land/`. No module runs, no containers. Report-only.

**Verdict: SAFE.** The one commit changes only header comments in 0130 and appends to the register. I re-did the window's merge and resolve myself at main `659efeedd`: it gives exactly the tree I signed in round 6, plus that commit's two changes. The four advisories are all ways the window checks less than my round-6 reading did; at the base the hand will use, none of them bites.

**A slip of mine, disclosed first.** To re-do the merge I made my own clone (`git clone --shared` of W, checkout `659efeedd`), and to compare against the probe I extracted the probe commit with `git archive d7e6c0bd2` **without the wall exclusions**.
- Both steps wrote the 43 files under `sheets/`, `exchange/founder-lane/` and `exchange/sealed-lane/` into my scratch.
- My byte-equality script then read those files' bytes. It printed only the names of files that differed, and none of those was walled. I never viewed any content.
- I deleted the three walled directories from both copies as soon as I saw it, before any further check (`find` then showed 0 DOSSIER/ANSWERS/.env files), and removed both copies at close.
- The brief rule is "name, never open", and a program reading the bytes breaks it. The fault is mine, not the unit's.

**What I measured first.** I read the clock with `date`: 21:06:37 IST at the start, 21:13:10 IST at the close, 2026-10-13.
- W HEAD was `436acf0de088b2cdb89fe19282585a3f3b969813` at start and close; porcelain plus ignored gave `0` both times.
- The probe's porcelain was `0`, and the package directory's listing was unchanged (no `dry.*` temporary directory left).
- Containers named 5075: `0`.
- I read the maker's round-8 report and round-7 report in full, and my saved round 6 (`DOOR-AC10-b-r6-5075.md`, sha256 `efd9a258…`, equal to the window's pin).
- All my writes went under `…/scratchpad/5075/r7/`.

## 1 — The delta weakens nothing

- **Files touched.** `git diff --name-only 77b93485c..436acf0de` lists 0130 (+4 −2) and `exchange/CHECKER_CHANGES.md` (+20 −0). No test file is in the delta.
- **0130's SQL is unchanged.** `BEGIN;` moves from line 172 to line 174. From `BEGIN;` to the end the file is **byte-equal** before and after: 12,246 bytes, sha256/16 `8403fc2938137160`.
- **Header only.** Every line above `BEGIN;` is a comment or blank, both before and after. The diff is the two sentence lines re-wrapped into four, adding "(numbered 33 at landing, the hand's assignment of 2026-10-13: HARDENER-1 is entry 32 on main)".
- **The register.**
  - 0 lines removed: two lines are inserted inside the unlanded entry (`:731`) and 18 appended at its tail (`:952`).
  - Old main `a2eed0dfb` is still a byte-prefix of the branch's register.
  - Main `659efeedd`'s register is a byte-prefix of the merged one (below).

## 2 — The window weakens no check it replaces

I read `free-tree-window-ac10.sh` (sha256 `969672a6…`) and `resolve_5021.py` (sha256 `c7248203…`) in full. Every pin in the window matches the file on disk: banner `48a4941b…`, entry `4ecdf2f7…`, READMEs `1854b107…` and `06956a48…`, resolver `c7248203…`, message `17e70615…`. The four fixed records in H match their pins. SUMS: all 19 branch-side files match `git show 436acf0de:<path>`.

**The merge and resolve, re-done independently** (my own clone at `659efeedd`, the pinned resolver, the map regenerated, `merge --quit`):
- `git merge --no-ff --no-commit 436acf0de` exits **1**, conflicting in exactly the three files, with hunk counts **1/1/4**.
- The resolver printed exactly what dry run (b) printed:
  - register `34 → 278`;
  - map Total, the unit's row kept;
  - `test_migrations` hunks `18/79→97`, `4/12→16`, `6/22→29`, `5/12→14`;
  - "main's assertion dropped: … stripped), 107,".
- `archmap --check`: byte-equal.
- **Against the probe I signed, `d7e6c0bd2`, all 1,814 files compared:** none is only on one side, and the index equals the working tree. The only files that differ are **0130** (the delta's two header lines becoming four) and **the register** (`764a765,766` and `984a987,1004`, the delta's 20 added lines, none removed). Every other byte is what I signed.

Hunk 4's ours side holds exactly main's two comment lines plus the head of the ALWAYS assertion (`self.assertEqual(` … `for s in stripped), 107,`). The resolver drops only that head and keeps main's comments.

**The window's post-checks, re-done on my merge** (`r7/postcheck.py`):
- 16 of 16 branch-side files outside the three are at the tip's blob, both on disk and in the index.
- The staged set against HEAD is exactly the 19 branch-side files.
- The working tree equals the index (walled paths aside; I had removed them), and the three files hold no conflict marker.
- The register: HEAD's 196,398 bytes are a byte-prefix, and the tail is the branch's entry, 244 lines and 57,594 bytes. Dry run (b) printed the same figures.
- One ALWAYS assertion, `110`, against a measured 110 over 130 migrations, contiguous 1..130, the last being `0130_…`.
- `ALLOWED_WEAKENINGS`: 65 keys, no duplicate.
- **Beyond the window, as in my round 6:**
  - `test_migrations` from main to the merge, by AST: 10 tests and 34 calls on both sides, markers 0 → 0; the only changed call is the anchor `107` → `110`;
  - every main allowlist key keeps its value, and the merged `0130` equals the tip's;
  - main's `KNOWN_WIDENINGS` rows are all kept, and the only addition is `('0130', 'spine.restore_reach_tasks.reason', '0094', ('outcome_unknown',))`.
- `check_source()` on my merge: `PASS`.

**The ANCHOR input.**
- A wrong `ANCHOR` is refused: the assertion's literal, `ANCHOR` and the measured count must all agree, and anything else is `REFUSE: the ALWAYS anchor: …`.
- But the resolver always emits the branch's literal `110`. The window also refuses unless main's last migration is 0129 (`:104`), and a landed migration cannot change. So at any base the window accepts, the merged count is 107 + 3 = 110, and **every `ANCHOR` other than 110 is refused**, including one "corrected" for MB-1. If MB-1 adds a migration, the window refuses at `:104` before `ANCHOR` is even read. It fails closed. See A2.

**The carry step, by reading the code (`:158–177`, `:197–243`).**
- The four fixed records are checked against their pinned sha256 in H before the copy, then each is `cmp`-checked after it.
- The round-7 door reports must end `SAFE` (`tail -n 1`), and each is `cmp`-checked after its copy, as is `MAKER_R8`.
- The README templates (pinned) carry exactly their placeholders, `__R7_A/B_NAME__`, `__R7_A/B_SHA16__`, `__R8_NAME__` and `__R8_SHA16__`. Each must be filled exactly once, and any leftover `__` refuses.
- The person-data guard (the tree's own `pii.py`) must return `[]` for each record once `noreply@anthropic.com` is set aside, and a bare `[]` for each README. The templates themselves return `[]`, as do the banner and the entry.
- **The staged set must be exactly** the 19 branch-side files plus 9 records (`len(evidence) != 9` refuses, as does `staged != want`).
- The banner is insertion-only (`new.replace(b, "", 1) == s`), and the entry is append-only, six lines.
- The read-back requires 0 removed lines in `fix_plan.md` and the log, and the residue must equal the staged set plus those two.
- `DRY_RUN=1` makes the merge in a `mktemp` clone under the package directory, deletes it on EXIT, and exits before the banner write. Nothing is written in `<clone>`.

## 3 — Ruling 123 over the package

- **What I signed in round 6** (`DOOR-AC10-b-r6-5075.md:130`): "RULING 123: `packages/spine/tests/test_journey_3_recipient_guided.py` (`b16876069b4119d7…` → `0d02dd2609c9acc9…`) — NO; `packages/spine/tests/test_journey_4_maintainer_recovers.py` (`32dd9a5c376c0f24…` → `58cf8c9fb3ed6ea2…`) — NO. Both re-bindings signed…"
- **The tip's blobs at `436acf0de`:** journey 3 `0d02dd2609c9acc9185d8ba4a409ddfad44846664c9211720cb0ed474924f1ef`, journey 4 `58cf8c9fb3ed6ea293161a7bf85cb199cf452416bb2bd23a03fc26172c6f95d4`. These are the bytes I signed.
- **The contract.** `tools/stranger_sources.json` at `436acf0de` is byte-identical to `77b93485c`'s (sha256 `e42cce04…`).
- **The window stages all three at the tip's blob.** Its check prints `= tip's blob: …` for journeys 3 and 4 and for the contract (dry run b).
- **Nothing else bound is touched.** Bound ∩ the staged set (19 + 9) is exactly journeys 3 and 4; the contract itself is staged at its tip blob.
- **SEALED** (12 entries, read at `436acf0de` and at `659efeedd`) ∩ (staged + `fix_plan.md` + the log) = `[]`.

## 4 — The dry-run outputs match the window's code

- Every REFUSE string is the code's own:
  - dry run (a): `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)`;
  - wrong SHA: `REFUSE: HEAD 0c39ea2ea != 659efeedd`;
  - not ending SAFE: `REFUSE: the report does not end SAFE: …`;
  - wrong URL: `REFUSE: origin is not the GitHub remote`.
- Dry run (b) prints in the code's formats: `rule 36: 17 cited lines` (the code holds 17 cites), 16 `= tip's blob` lines, the register, anchor and allowlist lines, the 9 `carried:` lines, `staged: 28 paths = 19 branch-side + 9 carried records`, and both DRY RUN lines.
- `evidence-staged.txt` lists 9 paths, with the same sha256/16 values as the `carried:` lines.
- `staged-numstat.txt` has 28 lines (+3946 −43), and `residue.txt` has 30.
- The real run printed `fix_plan: +60 -0   log: +6 -0` and `residue: 30 lines`.
- The resolver lines in dry run (b) equal those of my own run, by reading. I had also written a script check for this, but it compared the file with itself, so I do not cite it.

## BLOCKING

**None.**

## Advisory

- **A1. The window checks the resolved `test_migrations.py` less than my round-6 reading did.**
  - Resolver hunk 4 drops every line of ours from the first `self.assertEqual(` onward, without asserting that what it drops is only the ALWAYS-anchor head. The window then counts only ALWAYS-anchor assertions.
  - If main gained an assertion inside that region before landing while the hunk shape stayed 1/1/4, it would be dropped silently, and the gate would run green with one check fewer.
  - At `659efeedd` (and at #328, which adds only the rulings file) I measured the drop to be exactly the anchor head.
  - Cure: in `mig()`, assert that the dropped text is the single ALWAYS `assertEqual` head; or have the window compare the assertion multiset (AST) from main to the merge, allowing exactly the anchor's value to change.
- **A2. `ANCHOR` cannot do the job it was added for.** Only 110 can pass (item 2). Either drop the input or document it as a cross-check fixed at 110. A base that moves the count needs a new branch commit and a new resolver, not a different `ANCHOR`.
- **A3. The origin check is unanchored** (`github\.com[:/]librationhq/platform(\.git)?$`), as the maker reports: any local path with that suffix passes. I agree with anchoring it (`^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$`). A stand-in dry run could use git's `url.<base>.insteadOf`, so the window itself stays strict.
- **A4. Checks the window leaves to the gate, all loud there.**
  - Allowlist values and `KNOWN_WIDENINGS`: `test_migrations`' L6 and L7 refuse any loss.
  - SEALED: CI's `check_landing.py` check 1; the window's staged-set equality also bounds it.
  - `check_source`: `test_stranger` in the oracle.
  - None of these is silent. Only A1 could lose a check without anything turning red.

## Could not verify

- The window run against the real landing base (main after #328, with the real round-7 door reports and the round-8 maker report). I measured only at `659efeedd`, and read the stand-in `0c39ea2ea` from the maker's outputs.
- The real-run throwaway and dry run (b) themselves: I read their captures and did not re-run the window.
- Door 5074's round-7 verdict.

RULING 123: the package stages `packages/spine/tests/test_journey_3_recipient_guided.py` at `0d02dd2609c9acc9…` and `packages/spine/tests/test_journey_4_maintainer_recovers.py` at `58cf8c9fb3ed6ea2…` (the bytes I signed in round 6) and `tools/stranger_sources.json` at the tip's blob; it touches no other bound file — NO (binds no unreviewed bytes, weakens no instrument).

SAFE
