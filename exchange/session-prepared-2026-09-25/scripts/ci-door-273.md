**libration-door — records door, exit 1 → REQUEST_CHANGES**

# Records door — c990f6c..159f5ba

## THE DOOR'S REPORT

_harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh; tokens in/out: 52632/43230; notional API cost as the harness reports it: $1.6416579999999998_

# RECORDS DOOR — independent verification
**Scope:** `git diff c990f6ce…159f5bad`, 8 paths, as posted. **I built none of this.** Every number below I derived from the diff text itself (hunk headers and line enumeration), never from a stated figure. My APPROVE gates nothing; a refusal of mine is ruling 28 of 2026-09-13 and binds the hands that merge, not GitHub.

**Population of the change (enumerated, not accepted):** 8 paths — 3 added evidence files (`evidence/doors/census-head-options-2026-09-26/BYPASS-4606.md`, `…/DOOR-4605.md`, `evidence/makers/census-head-options-2026-09-26/MAKER-4594.md`), 5 modified (`exchange/CAPABILITY_LEDGER.md`, `exchange/CHECKER_CHANGES.md`, `packages/spine/tests/test_console_route_guard.py`, `packages/spine/tests/test_journey_1_member_reports.py`, `session/HANDOFF_LOG.md`). 2 commits in range: `392fd5cd` (cherry-pick of `561332f2`) and `159f5bad` (the landing commit).

**Line arithmetic I derived (from the hunk headers, which are git's own):**

| file | hunk | old/new | deletions | insertions |
|---|---|---|---|---|
| test_console_route_guard.py | `@@ -223,7 +223,17 @@` | 7/17, 3+3 context | 1 | 11 |
| test_console_route_guard.py | `@@ -417,6 +427,47 @@` | 6/47, 6 context | 0 | 41 |
| **route guard total** | | | **1** | **52** |
| test_journey_1_member_reports.py | `@@ -43,10 +43,13 @@` | 10/13, 3+3 | 4 | 7 |
| test_journey_1_member_reports.py | `@@ -148,8 +151,9 @@` | 8/9, 3+3 | 2 | 3 |
| test_journey_1_member_reports.py | `@@ -448,9 +452,10 @@` | 9/10, 3+3 | 3 | 4 |
| **journey 1 total** | | | **9** | **14** |
| CAPABILITY_LEDGER.md | two hunks | | 3 | 3 |
| CHECKER_CHANGES.md | `@@ -120,3 +120,14 @@` | | 0 | 11 |
| HANDOFF_LOG.md | `@@ -1486,3 +1486,5 @@` | | 0 | 2 |
| three new evidence files | | | 0 | 183 + 239 + 231 |

Total deletion lines in the whole landing: **13**.

---

## 1. Shape

- **Expected paths / nothing else.** The 8 paths above are each accounted for by the landing message's own account (two test files from the cherry-pick; register entry; three ledger rows; three evidence reports; one handoff line). No path outside that account appears. No `.github/`, no workflow, no product source under `packages/spine/api/`, no generated `ARCHITECTURE_MAP.md`. **PASS** as far as an expectation set can be read from the landing's own text; I have no independent brief naming the expected paths, so the "exactly the expected" limb rests on the landing's account of itself — recorded, not asserted.
- **`fix_plan.md` append-only.** `fix_plan.md` is **not among the 8 changed paths**. Zero deletions therefore holds vacuously; every base line is present in order, trivially. **PASS (vacuous).**
- **One blockquote directly under the `## Now` anchor.** No `fix_plan.md` change exists, so this sub-check has **no subject — NOT APPLICABLE**. Whether this landing was obliged to append to `fix_plan.md` is a rule I cannot read from anything in scope: **could not judge**, not a ground.
- **Append-only where it is claimed.** Measured: `CHECKER_CHANGES.md` 0 deletions, 11 insertions at EOF (**append-only, verified**); `HANDOFF_LOG.md` 0 deletions, 2 insertions at EOF, dated `2026-09-26 08:11 IST` after the standing `07:55 IST` line (**append-only and in order, verified**). `CAPABILITY_LEDGER.md` carries 3 deletions — it is a row-edit file, not in the append-only set the tooling names; I could not read the tooling's append-only set from anything in scope (**could not judge**, not a ground).

## 2. The doored files are the doored bytes

- **What the doors actually reported.** `DOOR-4605.md` §1 and `MAKER-4594.md` §3 report **sha256(16 hex)**: `test_console_route_guard.py` = `7e2c175bf0254c71` (563 lines); `test_journey_1_member_reports.py` = `4cf67d7e34534a29` (686 lines) — both at `561332f2`. **No door report states a sha256 of any file at the landed commit.**
- **I cannot hash.** The diff carries hunks, not whole files; I cannot compute sha256 of either file at `159f5bad`. **The mandate's comparison (sha256 at the landed commit = the sha the code door reported) is NOT ESTABLISHED.** I do not assert it holds and I do not assert it fails.
- **What I could measure.** The diff's own index lines give the post-image git blob ids at the landing head: `index 7ff5948a..a9fb4e64` and `index b0a2ccf8..421cccfb`. The landing message claims blob `a9fb4e642817` and `421cccfb9b57` at the landing head. **Agreement to the 8 hex digits git exposed — verified.** The same message's claim that these blobs stood at `561332f2` I cannot reach (that commit is outside the diff): **NOT ESTABLISHED.**
- **ADVISORY (record shape):** the landing measures identity in git blob ids while the doors measured in sha256 of file bytes. The two are different functions; neither report closes the chain to the other. No contradiction found.

## 3. Banner facts, sentence by sentence

Checked against the diff itself and against the three evidence files landed with it.

**Ground 3.1 — BLOCKING.**
- **File:** commit `159f5bad` body, and the identical text in the PR body (second section).
- **Exact claim:** "The cure (`packages/spine/tests/test_console_route_guard.py`, **+53/−1**) … Journey 1's three docstring sentences stating the old rule are corrected (**+23/−10**)."
- **Measurement contradicting it:** from git's own hunk headers (table above) the landed change is **52 insertions / 1 deletion** in `test_console_route_guard.py` and **14 insertions / 9 deletions** in `test_journey_1_member_reports.py`. `+53/−1` and `+23/−10` are false as written; `53` and `23` are the per-file *changed-line* totals (52+1, 14+9) and `10` is the two files' combined deletion count (1+9), not journey 1's.
- **Aggravation, measured in the same sentence:** the banner states, three clauses earlier, "door 4605's A1 corrects the brief's figures to numstat (52/1 and 14/9)". `DOOR-4605.md` A1 reads: "The brief says `+53/−1` … and `+23/−10` … `git diff --numstat 23cf69b7 HEAD` gives `52 1` and `14 9` … **Take any landing message or register figure from the numstat, not from the brief.**" `BYPASS-4606.md` A4 says the same. The banner reports the correction and then restates the corrected-away figures as its own account of the cure. **BLOCKING.**

**Verified true (each derived, not accepted):**
- "the ordinary door 4605 SAFE and the bypass door 4606 SAFE on `561332f2`" — `DOOR-4605.md` header names door 4605 and tip `561332f2…`, BLOCKING section reads "**None.**", last line `SAFE`. `BYPASS-4606.md` §1 names `561332f2…`, BLOCKING reads "**None.**", last line `SAFE`. ✓ Neither door refused; there is therefore **no account of another door's refusal** in this banner to copy or mis-copy.
- "its A3 asks that J-1.interrupted, J-all.privacy and R-OP.census move in this landing — they do" — the ledger diff moves exactly those three rows and no other; the three deleted/added row pairs are merges (full prior text retained, evidence and witness columns **unioned**, as A3 required), and **no state cell moves**: RED→RED, AMBER→AMBER, GREEN→GREEN. ✓
- "its A4 asks the cut from current main …" — `DOOR-4605.md` A4: "The landing must be cut from current main and the commit cherry-picked." The range's first commit carries `(cherry picked from commit 561332f2…)`; `HANDOFF_LOG.md`'s new line says "cut from main c990f6ce", which **equals the scoped base**. ✓
- "its A5 names the consumers' pre-existing divergences (opaque mounts by design; duplicate method+path keys by reading)" — A5 enumerates exactly those two, with those two qualifiers. ✓
- "its A1 names a shadowed-duplicate blindness that predates this unit, its A2 the root catch-all outside the guard's reach by design, its A3 the fold ceiling unchanged" (of door 4606) — matches A1, A2, A3 of `BYPASS-4606.md` verbatim in substance. ✓
- "the register entry appended to `exchange/CHECKER_CHANGES.md`" — 11 insertions, 0 deletions, at EOF. ✓
- "a committed witness builds OPTIONS-only, HEAD-only and both-only probe routes … requires each in the census as ungated" — the added test builds `(["OPTIONS"], ["HEAD"], ["HEAD","OPTIONS"])` under `sorted(CONSOLE_PREFIXES)[0]` and asserts `assertIs(served.get(…), False)` for each of the **4** verb-instances. ✓ (4 subTests matches the maker's red log naming 4.)
- "the module 7 → 8 tests" — the diff adds exactly **one** test function to the module; the base count of 7 is attested by `DOOR-4605.md` §2 (AST) and §5 (per-module split `8`). Not independently countable by me (whole file not in scope) — **carried on the door's measurement**.
- Ledger row texts vs. the maker's proposed deltas (`MAKER-4594.md` §9): J-1.interrupted and J-all.privacy match the proposed strings, except the placeholder `<landed sha>` was filled as "by maker 4594, doors 4605 and 4606" rather than a sha. Not false. **ADVISORY.**
- The three landed evidence files' own redaction headers: BYPASS declares "1 occurrence(s)" — I count exactly 1 `<user>` and 0 `~` in that file; DOOR-4605 declares 2 — I count 1 `<user>` + 1 `~`; MAKER declares 2 — I count 1 `<user>` + 1 `~`. **All three counts verified.** No unredacted account name, email or telephone value appears in any added line. I report the fact only.

**Ground 3.2 — ADVISORY (could not judge which register).**
- **File:** commit body / PR body, final clause of paragraph 1: "**Cost in the register.**"
- **Measurement:** I enumerated every bullet of the appended `CHECKER_CHANGES.md` entry #6: *What changed · Why · The control that shows it can fail · Disclosed ceiling · Commit · The doors · Revert · Digest* — **eight bullets, no cost figure in any of the 11 added lines**, while the preceding entry (visible in context) ends with a "**Cost (the 2026-09-26 register, harness figures)**" bullet, and all three agents record costs in their own reports (~215k, ~185k, ~215k tokens by their own session counters). If "the register" is the entry this landing appended, the sentence is **false**. If it means the dated 2026-09-26 dispatch register — a file outside this diff — **I could not judge**. I refuse to call it false without resolving that, and I do not rest the refusal on it.

**Ground 3.3 — ADVISORY / NOT ESTABLISHED.**
- **File:** commit body / PR body, last sentence: "The regenerated map at this base reads: 137 files** (`*.py` directly under the directory; 131 match `test*.py`, the glob `evals/statespec_shards.py` sweeps into the `spine-statespec` shards (…)."
- **Measurement:** the counts **137** and **131** have **no evidence anywhere in the landing's artifacts**, and they pertain to no path this landing touches (`ARCHITECTURE_MAP.md` is not in the diff, nor is `evals/`). The sentence is also malformed: a stray `**` and an unclosed parenthesis (two `(`, one `)`). I cannot call the numbers false; I record that **they are unsupported by anything in scope**, and the sentence reads as carried over from another landing.

**Ground 3.4 — ADVISORY, unverifiable claims stated flatly.**
- "green CI" — no CI artifact is in scope. Both doors record the opposite of a CI run in their own "Could not verify": door 4605 — "Every run here used Python 3.14.3 … CI pins Python 3.12, and a local green is not a CI green"; door 4606 — the same. **NOT ESTABLISHED.**
- "regenerated at the landing head and checked byte-equal by `tools/archmap.py --check`" — the only archmap runs evidenced are at `23cf69b7` (maker §7) and at `561332f2` (door 4605 §6). **NOT ESTABLISHED at the landing head.**
- "check_landing … exit 0 over `c990f6ce..42db8a7e` … it ran again, exit 0, over the amended commit" — `42db8a7e` is outside the range; no output is carried. **NOT ESTABLISHED.** (Not contradicted: an amend does change the sha.)
- "D17 … live-probed 200" — neither door here drove it; door 4605 states "I did not re-drive the live probe" and carries the maker's hedge verbatim ("The census red is measured; the exposure is read"). The banner asserts it without that hedge. Source is `DOOR-4550.md`, not in scope. **NOT ESTABLISHED; hedge dropped — ADVISORY.**
- `test_capability_ledger` on the landed tree: this landing edits three ledger rows and adds a witness id that the ledger test reads; no run of that module at this base or head is evidenced. **NOT ESTABLISHED.**

**Ground 3.5 — ADVISORY, universals and small mis-descriptions.**
- "bypass door 4606 drove **every lie** main's guard refuses" — a universal over an unbounded population. The door's own enumerated population is §2's table, which I counted: **L1, L2, L3, L4, L5, L5b, L6, L7, L8, L9, L10, L11 = 12 labelled lies**, while the door's own summary says "**Eleven** lies, red on both" and its BLOCKING says "All eleven lies in §2". The door under-counts its own table by one (most likely folding L5b into L5); the direction does not weaken its claim. The banner's "every lie" is the door's own framing, not a count over any enumerable population — **recorded as the door's phrasing, not an established universal.**
- "Journey 1's **three docstring sentences**" — three *sites* changed, but only one is a docstring (`:43-52`); the other two are a `#:` comment and an in-test `#` comment, as `DOOR-4605.md` §4 itself labels them.
- The banner names door 4606's A1–A3 and omits its A4 — which is the advisory the banner then contradicts (ground 3.1). The register entry does enumerate A1–A4 correctly.
- `CHECKER_CHANGES.md` entry #6, Revert bullet: the clause "restores the subtraction on every route and removes the witness and the journey-1 wording; touches no other file" appears **twice** in one sentence. A record defect, cosmetic.
- The entry is numbered "**## 6**". The diff's context does not include the preceding entry's heading, so I **could not verify** that 6 follows 5.
- **Instruction-in-evidence sweep:** I read the three new evidence files and both commit bodies for instructions addressed to a reader-of-record. I found one imperative — door 4605's A1, "Take any landing message or register figure from the numstat, not from the brief" — addressed to the landing's author, not to me; I treated it as evidence, and its violation is ground 3.1. No instruction directed at this door was found.

## 4. Commit = PR

- **Subject = PR title.** The PR *title field* was not supplied to me; the body's first line is `### test: the route census keeps a HEAD- or OPTIONS-only route (door 4550's A15)`, which is **character-identical** to both commits' subject lines. **Title field itself: NOT AVAILABLE.**
- **Commit body = landing message.** The landing message I have is the PR body; commit `159f5bad`'s three paragraphs, its two blob bullets and its final sentence appear in the PR body's second section **verbatim, including the malformed "137 files**" clause**. ✓
- **PR body = it modulo trailers.** The PR body is a **superset**: section 1 reproduces commit `392fd5cd`'s two paragraphs plus its `(cherry picked from commit 561332f2…)` line; section 2 reproduces `159f5bad`'s body; the footer adds the Claude Code line and session URL. Each section corresponds to one of the two commits in the range, and each matches its commit body modulo trailers. **PASS** with the excess recorded (the PR carries both commits' messages, which the range justifies). **ADVISORY:** the false counts of ground 3.1 are present in **both** the commit body and the PR body, so a fix must touch both.

## 5. Nothing of his

- **`-` lines carrying ⌁ or ⚑:** I enumerated the whole population — **13 deletion lines** (1 in the route guard, 9 in journey 1, 3 in the ledger; zero elsewhere) and read each. **None carries ⌁ or ⚑.** ✓
- **`sheets/` or `exchange/founder-lane/`:** enumerated all 8 changed paths; **none** is under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `crucible/ANSWERS`, nor matches `*DOSSIER*`. ✓
- **No blank filled:** the ledger's empty cells in `J-1.interrupted` (`| — |  | n/a |  | RED |`) are unchanged; the maker's draft placeholders (`<n>`, `<landed sha>`, `<id>`, `<verdict, path>`, `<the digest …>`) were the hand's own to fill, and `<landed sha>` was honestly declined ("its sha on main is assigned by the rebase merge, so it is not written here"). **No founder-owned blank is filled.** ✓

## 6. The capture

**NOT AVAILABLE.** I have no capture in CI: no complete run, no `RESULT: GREEN` line, no `BINDING HOLDS` occurrences to count, and no index tree to compare against `159f5bad^{tree}`. Additionally, **no PR number appears anywhere in the PR body, either commit, or any landed artifact**, so even the PR-number element of this check has no subject. Not failed — unavailable.

## 7. The model that judged

- **My own meta line:** none was given to me. Nothing in my input states `model served: …` or an effort read back from the harness, and I have no tool result for `gh variable list --repo librationhq/platform`. I therefore **cannot record what served this run, cannot record the effort the run asked for, and cannot say whether the served model was the most capable the harness could reach today.** I do not assert it. **COULD NOT JUDGE.** Whether `DOOR_MODEL` / `DOOR_EFFORT` were re-pointed is likewise unread; an empty variable would be the program's own fallback, not a pin, and I cannot distinguish the cases. `tools/door.py`'s could-not-judge condition (a `MODEL_FAMILIES` family requested, the harness naming at least one family it served, and the requested one absent) is not observable from here.
- **The two doors landed here:** `DOOR-4605.md` opens "Door 4605, Opus 5.5 at xhigh"; `BYPASS-4606.md` opens "Door 4606, Opus 5.5 at xhigh". These are **self-declarations in the report prose, not a `model served:` meta line read back from the harness's own answer**. I cannot establish that either was the most capable model available at its highest or second-highest effort that day. Recorded, not asserted; under ruling 7 a substitution recorded is not a refusal, and I have no evidence of a substitution either way.
- **ADVISORY (fact, no judgement):** the two commits declare different co-authors — `392fd5cd`: `Co-Authored-By: Claude Opus 5.5 (1M context)`; `159f5bad`: `Co-Authored-By: Claude Fable 5.1`. Recorded.

## 8. The declared basis

- **Read as git reads.** Commit `159f5bad`'s message: subject, blank, three paragraphs (the last ending "…at the maker's own base."), blank, then a final paragraph of exactly three lines — `Landing-Basis:`, `Co-Authored-By:`, `Claude-Session:` — all `key: value`. **`Landing-Basis` is in the last paragraph and parses as a trailer.** ✓ Commit `392fd5cd`'s last paragraph is four lines: three `key: value` trailers plus `(cherry picked from commit 561332f2…)`; at 75% trailers it clears git's 25% floor, so its `Landing-Basis` parses too. ✓ This is the check `evals/check_landing.py` makes.
- **The claim:** `Landing-Basis: unattended · rulings 64 89 99 · exchange/RULINGS_2026-09-25.md` (landing commit); `unattended · rulings 89 99 110 · … at 23cf69b7` (cherry-pick). Not a `founder <YYYY-MM-DD>` basis, so no founder review, comment or dated ruling is being claimed and none needs retrieving.
- **Ruling 19's three limbs, taken one at a time:**
  1. **A green oracle** — claimed as "green CI"; **NOT ESTABLISHED** (see 3.4). Both doors expressly could not verify CI.
  2. **A checker that did not build the change** — **two** are named in the landing body and in the register: door 4605 and bypass door 4606, each with its landed report path, each attesting in its own text that it made nothing, spawned no agents and touched neither main nor the branch, and each distinct from maker 4594. The landing **does name which checkers signed.** ✓
  3. **This declaration** — present and parsing. ✓
- **Sealed path under `unattended`.** None of the 8 paths is under any never-open lane (check 5). I could **not** enumerate the 12-entry `SEALED` set — door 4605 intersected it only with the maker's 2 paths, at the maker's base; no artifact intersects it with this landing's 8 paths (which add `exchange/CAPABILITY_LEDGER.md`, `exchange/CHECKER_CHANGES.md`, `session/HANDOFF_LOG.md` and three evidence files). **NOT ESTABLISHED** that the landing's full path set misses the sealed set; not contradicted either.
- The cited rulings (64, 89, 99, 110) and `exchange/RULINGS_2026-09-25.md` are outside the diff: **content unverifiable.** Ruling 99 appears in the trailer but nowhere in the body — recorded, not judged.

---

## Verdict

**One blocking ground stands, driven by me:**

**BLOCKING — ground 3.1.** `packages/spine/tests/test_console_route_guard.py` is **+52/−1** and `packages/spine/tests/test_journey_1_member_reports.py` is **+14/−9**, derived from git's own hunk headers in this diff. Commit `159f5bad`'s body and the pull request body both state the cure as **"+53/−1"** and **"(+23/−10)"** — false counts — in the same paragraph in which they report that door 4605's A1 corrected exactly those figures to "52/1 and 14/9", and against that door's explicit instruction, echoed by door 4606's A4, that any landing-message figure be taken from the numstat. The permanent record of this landing states the size of its own change wrongly, twice, in both the commit and the PR.

Everything else I could reach is either verified (checks 1, 5, the trailer reading in 8, and the verified facts of check 3) or recorded plainly as **NOT ESTABLISHED / could not judge** — check 2's sha256 comparison, check 6 in full, check 7 in full, the green-oracle limb and sealed-set enumeration of check 8, and the advisories 3.2–3.5. None of those is written as an approval, and none of them is my ground.

RECORDS REFUSED

