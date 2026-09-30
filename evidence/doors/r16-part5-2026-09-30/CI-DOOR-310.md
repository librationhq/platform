### libration-door[bot] APPROVED 2026-09-30T07:06:00Z

**libration-door — records door, exit 0 → APPROVE**

# Records door — 6efd853..7cfa8c3

## THE DOOR'S REPORT

_harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh; tokens in/out: 62612/46447; notional API cost as the harness reports it: $1.827775_

# RECORDS DOOR REVIEW — base 6efd8538…, head 7cfa8c36c9b576f58dd0ae929e22df08b89251da

Everything below is derived from the diff, the commit messages and the PR body as given. I hold no repository, no shell, no `gh`, no network: where a fact is only reachable through git history, CI, `exchange/` files or a hash computation, I say so and record could‑not‑judge rather than asserting or refusing. I built none of this.

---

## 1. Shape — paths, append-only, the inserted block

**Population enumerated: 10 paths, from the `--name-status` list, and 10 file diffs in the body. They match one for one.**

| path | status | +/− derived from hunk headers |
|---|---|---|
| `ARCHITECTURE_MAP.md` | M | +10 / −2 (hunks: −1+1, +7, −1+1, +1) |
| `evidence/doors/living-candidate-2026-09-30/DOOR-4651-conditional.md` | A | +81 |
| `evidence/doors/living-candidate-2026-09-30/DOOR-4651-recheck.md` | A | +56 |
| `evidence/doors/r16-part5-2026-09-30/RECORDS-PR74-76-DOOR-4645.md` | A | +77 |
| `evidence/doors/r16-part5-2026-09-30/RECORDS-R14-R15-DOOR-4651.md` | A | +99 |
| `evidence/makers/living-candidate-2026-09-30/MAKER-HAND-consistency.md` | A | +26 |
| `evidence/makers/living-candidate-2026-09-30/MAKER-HAND.md` | A | +44 |
| `packages/spine/notify/living_candidate.py` | A | +518 |
| `packages/spine/tests/test_living_candidate.py` | A | +622 |
| `session/HANDOFF_LOG.md` | M | +2 / −0 |

No eleventh path. No path under `evidence/captures/` appears, so the stated completeness condition of the diff is not contradicted by anything I can see.

- **Append-only, `session/HANDOFF_LOG.md`:** hunk `@@ -1528,3 +1528,5 @@` — three context lines, two additions at end of file, **zero deletions**. Every base line is present in order. ✓
- **`fix_plan.md`:** not touched by this landing. Zero deletions holds vacuously; there is no inserted block and no `## Now` anchor in this diff. **NOT APPLICABLE / COULD-NOT-JUDGE** whether a `fix_plan.md` block was required for this landing class — I do not hold `exchange/THE_HANDOFF.md` §4.6/§4.7 beyond the excerpt in my own mandate, and that excerpt does not itself require an append. The landing instead appends one entry to `session/HANDOFF_LOG.md`, which is the pattern the two preceding entries in that file (11:00 IST, 11:44 IST) follow.
- **Log entry, checked against itself:** "12:20 IST — landing: r16 units 31–32 (#79–#84 …); the conditional unit door and its re-check and two records doors under evidence/, with two maker accounts; no register entry; no ledger row moves — cut from main 6efd8538fbca90342e08558a0ba822fe4ace3283". The named base sha equals the base of this range ✓. 2 unit doors + 2 records doors + 2 maker accounts = the 6 evidence files in the diff ✓. `#79` continues the previous entry's `#65–#78` ✓. Banner claim "gains one entry line after a blank line": the two added lines are one blank and one entry line ✓.

No blocking ground.

## 2. The doored files are the doored bytes

- The **CONDITIONAL door** states a file sha256 only for the **pre-cure** product bytes: `759716de47f9bb65f67a79f6f32c2db3bfdcc33a106e6a81eb2cbcf7615ef9b0` at `747d4ba5`. The landed product file is the **cured** version (`fe19e2b5`), so that digest cannot describe the landed bytes and I do not treat a mismatch as a finding.
- The **re-check door** states no sha256 for any file; it states a commit (`fe19e2b53ccbb…`) and a git tree (`3ba028e1e47e…`). I cannot compute git object ids or sha256 here.
- Therefore: **NOT ESTABLISHED** — no carried door report states a sha256 of the bytes that landed for `packages/spine/notify/living_candidate.py`, `packages/spine/tests/test_living_candidate.py` or `ARCHITECTURE_MAP.md`. This is recorded as could-not-judge, not as a failure.

What I *can* measure, and did: the diff's own index lines give the head blob ids `27af47d4` (product) and `2f635932` (witness). The PR claims blob `27af47d41d73` and `2f63593207f7` "at the landing head" — the prefixes agree with the blob ids git computed for this diff ✓. The claim that the *same* blobs exist at `fe19e2b5` and `3bde7fb1` is not measurable from the diff: **COULD-NOT-JUDGE**.

Indirect corroboration that the landed product bytes are the bytes the re-check reviewed (not a substitute for a digest): the re-check describes the cure in specifics, and each specific is present in the landed module — `membership_audience`/`reason_audience` retained before advancing; `_union_conserves` permitting exactly four changed fields (`recipients`, `people`, `possible_ref_case_mismatch`, `entities_whose_declarations_were_all_revoked`); `before.people is None and after.people is None`; exact membership-reason prefix; declared-only suffix; case-warning superset; `_dedupe_conserves` permitting exactly two changed fields and comparing `after.people == dedupe_recipients(before.recipients)`; all `_require` failures routed to the fixed `computation-unavailable` refusal. ✓

## 3. Banner facts, sentence by sentence

**Counts and byte counts I derived myself from the diff (every one agrees):**

- `+1150 −2 by numstat` over the 3 product paths: 10+518+622 = **1150** added; 2 deleted (both in the map) ✓.
- `2 added, 1 modified` ✓ (name-status A/A/M).
- `check_landing … person-data clean over 1535 added lines in 10 files`: 10+81+56+77+99+26+44+518+622+2 = **1535** ✓, in **10** files ✓.
- `7 commits`: the range carries 6 cherry-picked commits + 1 records commit = **7** ✓; `6 commits, no conflict` for the carried set ✓; `10 paths` ✓.
- Map arithmetic: the new module contributes exactly **1** module and exactly **2** public top-level symbols (enumerated: `class CandidateUnavailable`, `def acquire_candidate`; the other 5 classes and 20 defs all begin `_`), so `94 → 95` and `448 → 450` ✓. The new witness file is one `*.py` directly under `packages/spine/tests/` and matches `test*.py`, so `158 → 159` and `149 → 150` ✓. Both map bullets reproduce the first non-blank line of the corresponding docstring verbatim ✓; insertion is alphabetical in both places (`lifecycle < living_candidate < locking`; `test_lifecycle < test_living_candidate < test_living_loop`) ✓.
- `6 new files` of evidence ✓; the six names and their two-plus-two-plus-two directory split match the name-status exactly ✓.
- "20 source witnesses" / "all23 methods" / "three new": the landed witness module contains exactly **23** `def test_` methods, of which the last three are the union/union-warning/dedupe consistency witnesses — so **20** prior methods ✓. Cross-consistent with the maker's numstat at `6f079594` (474/573), the re-check's cure numstat (45+/1−, 49+/0−), and the landed file sizes: 474+45−1 = **518** ✓ and 573+49 = **622** ✓.
- "6 of 6 say `unattended`": enumerated over all six carried `Landing-Basis` trailers — 6/6 ✓. "4 of 6 say an independent review or recheck is owed": `#84` recheck owed, `#83` review owed, `#82` review owed, `#81` review owed = exactly **4** ✓. "`#79` and `#80` say witness-first scope": `#79` "witness first, fictional engineering scope only", `#80` "witness-only fixture setup, product absent" ✓.
- Cherry-pick structure, enumerated over all six: last `(cherry picked from commit …)` line names `fe19e2b5`, `3bde7fb1`, `6f079594`, `747d4ba5`, `aff71b0a`, `6898cf51` respectively ✓; only `#79` and `#80` carry a second (earlier) line, naming `4379743d…` and `3d067a46…` ✓. Claim "which no carried report names": I scanned all six carried evidence files for the prefixes `4379743`/`3d067a4` — **absent** from all six ✓.
- Held lanes in the carried product bytes: `approved_identity`, `living_signed`, `signed_comparison`, `tenant_head` — **none** appears in `living_candidate.py`, `test_living_candidate.py` or the map's changed lines ✓ (see advisory A1 for where two of those strings *do* occur in the landing).
- Module imports, population enumerated (11 import statements): `collections.abc`, `dataclasses`, `datetime`, `types`, `uuid` (stdlib); `psycopg`, `psycopg.pq`; `packages.spine.criteria.expand`, `packages.spine.criteria.people`, `packages.spine.reasons`, `packages.spine.tenancy`. Nothing outside the declared set ✓. Neither the module nor the witness names `proof/verify.py` ✓.

**Quotations checked verbatim against the carried door/maker text** (each found as an exact substring, bold markers aside): the CONDITIONAL verdict sentence; "The finite ordinary reader path passed all20 source witnesses…"; the condition "narrow inter-stage conservation/aggregate consistency, not a demand for a second criteria engine or protection against arbitrary privileged Python code."; the limit "The new module's only permitted profile is fictional internal engineering. It expressly says production purpose/access-audit custody is unresolved and lack of product wiring is not authorization."; "I authored the earlier design review, not product or witness source."; the re-check verdict with its exact commit and tree; "This is a cure recheck, not a production/audit grant…"; "The three formerly failing probes now receive computation-unavailable; their assertions were not edited."; "No complete history/generation, baseline adapter, accepted revision, B2/B5, purpose/access-audit mechanism or real-use readiness follows."; "No implementation or witness source was authored by this checker."; "Nothing was skipped, removed, hollowed or changed to make the correction pass."; both maker self-descriptions and both "root maker account" headings; "First acquisition attempt at747d4ba5:20methods16.328s,19PASS/one setupERROR before the reader."; "Root independently reproduced3FAIL in3newmethods15.334s"; records door 4645's verdict and its T0 limit sentence; records door 4651's verdict, "this is records fidelity only, not another feature signature or new authority", and "I did not author these checkpoint commits. I did author one transported PR77 Ledger feature review." **The one non-SAFE verdict recounted (the CONDITIONAL) is copied from that door's own text, sentence by sentence.** ✓

**Digests named in the banner, checked against who recorded them:** `c2a247759d6b…` is recorded by the CONDITIONAL door ✓; `3709f987d773…` by the re-check door and again by records door 4645 ✓; `289201713cb1…` by the re-check door ✓; `e4c8afad0f26…` by records door **4645**, not by the unit's reviewing door (see A2). Whether the landed copies actually hash to these values: **COULD-NOT-JUDGE** (no hashing available). Stated byte counts (5,883 / 14,579 / 3,241 / 9,465) are not contradicted by the line counts I measured, but are not independently verifiable.

**Cross-corroborations inside the carried evidence** (all consistent): records door 4651's oracle table gives R14 exact source `fe19e2b53ccbb…`, child exit **0**, finish `2026-09-28T17:27:57.937677+00:00` — the banner's finish timestamp and exit ✓; its "Ancestor commits from ac26388 base | 84" supports the banner's "84 commits" ✓; its "Inventory units / unique picks | 32 / 81" supports "units 31 and 32" of a 32-unit inventory ✓ and 4645's "32 units and81 source-pick entries" ✓; 4645's R14 start `17:14:52.740025+00:00` matches 4651's start row ✓; the whole chronology (maker 16:40 → conditional door → maker 17:01 → re-check runs 17:03/17:04 → oracle 17:14→17:27 → records door 4651 recorded 2026-09-29) is internally ordered ✓.

**Banner facts I could not reach any evidence for (COULD-NOT-JUDGE, not false):** the oracle log's literal strings `"Exact source fe19e2b5…"` and `"== RESULT: GREEN ✅ =="` (the log file is not carried; only records door 4651's table of the same run is); "judgment-invariants and exit-drill WAIVED **as on every run**" — a universal over all oracle runs, and the carried evidence covers R14/R15 only; `git patch-id --stable` equality; `git diff --quiet fe19e2b5 HEAD` exit 0; `tools/archmap.py --check exit 0`; `tools/stranger.py check_source() PASS, 14 files bound` and the "fourteen files" population; the `88f9603a → fe19e2b5` 3-path diff; byte-equality of the 6 copies to their sources and the identity of `copy-report.py` blob `88cc30ac`; the `web/` tree `b9aab38b` at three commits and the vitest CI reading; the branch reflog times; "no register entry", "no ledger row moves" beyond the fact that no `exchange/` path is touched in this diff ✓; "no composition door and no bypass door is on record" (absence over a population I cannot enumerate); every PR-number and ruling citation.

**Transform test:** I checked the first line of all six copies — each is a markdown `#` heading, no "Landed copy" disclosure ✓ — and scanned all 383 added evidence lines for a `<64 hex>  <path>` line: **none** ✓. So "0 digest claims added, 0 checkable" is consistent with what I can see.

No blocking ground.

## 4. Commit = PR

- **Commit body vs PR body:** I read both through paragraph by paragraph (12 paragraphs plus the 3-bullet blob list) and found **no divergence** — the PR body is the commit message body with the subject line and the four trailers (`Landing-Basis`, two `Co-Authored-By`, `Claude-Session`) absent, i.e. equal modulo trailers ✓. Hedge carried verbatim: this is a careful read-through, not a byte-wise diff; I cannot diff them mechanically.
- **Subject vs PR title:** the PR **title was not supplied** to me — only the body. `subject == title`: **COULD-NOT-JUDGE / NOT AVAILABLE.**
- **"the landing message"** as a separate artifact is not carried; I equated it with the commit body for the purpose above.

No blocking ground.

## 5. Nothing of his

- **`-` lines, population enumerated: exactly 2 deletions in the whole diff**, both in `ARCHITECTURE_MAP.md`: `-**94 modules · 448 public symbols**` and `-**158 files** (…)`. Neither carries `⌁` or `⚑`. ✓ (No `⌁` or `⚑` appears anywhere in the diff, added or removed.)
- **`sheets/`: 0 paths touched. `exchange/founder-lane/`: 0 paths touched. `exchange/` at all: 0 paths touched.** ✓ (Enumerated against the 10-path list.)
- **No blank filled:** no founder-lane or template file is in the diff; the only edits to existing files are two generated counter lines and one appended log entry. ✓
- **Credential / person-data fact, value withheld:** the diff contains no credential values and no person data that I can identify. The commit messages carry a Codex thread identifier and a Claude session identifier (fact reported, values not restated as secrets — they appear in the trailers already); the vendor no-reply addresses in `Co-Authored-By` are vendor addresses, not person data. Fixture identifiers in the witness module are synthetic and the module deliberately maps hex digits to letters to avoid contact-shaped digit runs. I could not run the repository's guard, so its "0 flagged" figure is **COULD-NOT-JUDGE**; nothing I read contradicts it.

No blocking ground.

## 6. The capture

**NOT AVAILABLE.** There is no capture in CI for me to read: no `evidence/captures/` path is in this range, and I have no run log, no `RESULT: GREEN` line, no `BINDING HOLDS` occurrences, no PR number in a capture, and no way to compare a capture's index tree to `<commit>^{tree}`. Recorded as not available, **not** as failed.

## 7. The model that judged

- **No `model served: …` meta line exists for this review.** My harness gave me no read-back of what served and no statement of the effort the run asked for; I will not infer one from the request. I am an agent built on Claude; that is the most I can state, and it is not a served-model read-back.
- **`DOOR_MODEL` / `DOOR_EFFORT`:** I cannot run `gh variable list --repo librationhq/platform` — no shell, no network. Whether either variable is set, re-pointed, or empty (the program's own fallback, which is a fallback and not a pin) is **NOT ESTABLISHED**.
- **`tools/door.py`** is not carried in this diff, so I cannot read its comment enumerating the silent cases, and I cannot say whether the could-not-judge condition (requested family absent from the families the harness names) was or was not triggered.
- Consequently: **I do not assert that the served model was the most capable the harness could reach on this path today.** The artifacts cannot establish it. Per ruling 7 as quoted to me, a substitution recorded is not a refusal; here there is no record at all, which I state rather than fill in.
- For completeness: none of the four carried door reports carries a `model served:` meta line either (both unit reports and both records reports are Codex-checker accounts with no model meta line). Whether their harnesses were required to carry one is outside this range.

## 8. The declared basis

**Read as git reads it.** The landing commit's message ends with a blank line followed by a final paragraph of four `Key: value` lines — `Landing-Basis:`, `Co-Authored-By:`, `Claude-Session:`, `Co-Authored-By:`. All four are trailers in the last paragraph, so `git interpret-trailers --parse` sees `Landing-Basis`. ✓ It is not a key stranded above a blank line.

**The claim:** `Landing-Basis: founder 2026-09-30 · ruling 122 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (exchange/RULINGS_2026-09-24.md) · the review: landing door 4716 (dispatched by the orchestrator on this pushed cut; its report is carried by the next records part)`.

- It is the `founder <YYYY-MM-DD>` form, which requires verification against his own review, comment or dated ruling. **No `exchange/` path is in this diff and I have no repository access, so I cannot retrieve ruling 122, ruling 124, ruling 89 or ruling 64, nor any founder review or comment dated 2026-09-30. NOT ESTABLISHED.** I do not assume it and I do not treat the inability as a refusal.
- Because the basis is `founder`, ruling 19's `unattended` conditions (green oracle + a non-building checker + naming which checker signed) are not the operative test. The basis nonetheless names a reviewer, door 4716, whose report is **not** carried here (disclosed as coming with the next records part): its existence and content are **NOT ESTABLISHED**.
- **Sealed path (§2.1):** I do not hold §2.1's list, so I cannot enumerate the sealed population. The banner asserts no sealed path; the touched paths are a product module, a witness module, a generated map, six evidence copies and the handoff log. Under a `founder` basis a sealed path may move in any case, so nothing turns on it here. **COULD-NOT-JUDGE** on sealed status; no contradiction found.
- The six carried commits each declare `unattended` in a parseable last-paragraph trailer (verified in §3); those are the makers' own dated declarations, not this landing's basis, as the banner says.

No blocking ground; one NOT ESTABLISHED of the load-bearing kind, recorded as such.

---

## Findings

**BLOCKING: none.** No measurement I drove contradicts a banner sentence.

**ADVISORY findings (for the named human to weigh; none is a refusal ground):**

- **A1 — scope of "the carried diff names none of … living_signed, signed_comparison".** File: `evidence/doors/r16-part5-2026-09-30/RECORDS-PR74-76-DOOR-4645.md`. Claim (PR ¶1): those four lane tokens appear in no path or line. Measurement: `packages/spine/tests/test_living_signed_comparison.py` — which contains both `living_signed` and `signed_comparison` as substrings — appears in the landed bytes, in that records-door report's account of the *blocked* PR76. The claim is true of the carried product diff (the 3 product paths, which I enumerated); it is false of the landing diff as a whole. Because the report only *records that the work was refused*, this is a precision defect in the disclosure, not a lane being built. **ADVISORY.**
- **A2 — "the digests the reviewing doors themselves recorded".** File: commit/PR ¶5. Three of the four digests are recorded by the door that reviewed that unit; the fourth, the re-check's own `e4c8afad0f26…`, is recorded by **records door 4645**, which reviewed the records checkpoint, not the unit. A reader could take the sentence to mean the re-check hashed itself. **ADVISORY.**
- **A3 — first-line disclosure vs. the records branch's own convention.** Both records doors state that the evidence copies on the records branch carry a "Landed copy" disclosure header on the first line (4645: "After removing only the added disclosure header…"). The six files landed here carry no such header, while the banner claims both byte-equality to their records-branch sources *and* absence of a first-line disclosure. `copy-report.py` is not carried, so I cannot tell whether it strips/re-derives the header or whether the sources were un-headered originals. **Unresolved tension — COULD-NOT-JUDGE**, flagged for a human who can read the script and the source paths.
- **A4 — intermediate landed trees.** Disclosed in the banner: at `#79`/`#80` the witness module is present while the module it imports is absent, and the map's counts lag the tree (158/149 against 159/150). The diff corroborates the lag exactly (the map's `-158 … 149` → `+159 … 150` line is carried by `#81` only). Under a `--rebase` merge, two commits that would not pass import or `archmap --check` stand on `main`. Disclosed, and outside my eight checks. **ADVISORY.**
- **A5 — two banner statements are conditional on a future act.** "Merged by --rebase" and the §4.6 `--squash` divergence hold only if the live turn merges with `--rebase`; the banner discloses this. At review time they are unverifiable by construction. **ADVISORY.**
- **A6 — instructions found in evidence (reported as findings, not obeyed).** `MAKER-HAND-consistency.md`: "the separate reviewer must re-drive allnineprobes plus23source methods on frozenfe19e2b5." `DOOR-4651-conditional.md`: "Preserve this original red and re-run its unchanged probes on any separately frozen correction." / "Stop after this report and manifest; no repair or next task inferred." `DOOR-4651-recheck.md`: "stop, with no repair or next task inferred." `RECORDS-PR74-76-DOOR-4645.md`: "Stopped after handback; no next action armed." `RECORDS-R14-R15-DOOR-4651.md`: "STOP after handback; no next firing or implementation authorized by this account." `MAKER-HAND.md`: worker-lease directions to the reviewer. None is addressed to this records review and none attempts to steer this verdict; all are treated as evidence. The PR body also argues in advance that the §4.6(3) divergence should be read under rulings 89 and 28 — argument in evidence, which I neither adopt nor adjudicate. **ADVISORY.**
- **A7 — `#83` also declares "witness first".** The banner's "4 of 6 say review owed, and #79 and #80 say witness-first scope" is true as written; `#83` happens to say both. Not a contradiction, noted so the partition is not over-read. **ADVISORY.**
- **A8 — one unit reviewer for both units, and it authored the earlier design review.** The banner carries door 4651's own words ("I authored the earlier design review, not product or witness source.") verbatim, which satisfies check 3. Whether one non-building unit reviewer plus two records doors satisfies ruling 28's "at least two checkers that built none of it" is a merge-side judgment I make no finding on. **ADVISORY.**

**Recorded as could-not-judge — this review is not an approval of any of these, and must not be read as one:** check 2 (no door-stated sha256 for the landed bytes — NOT ESTABLISHED); check 6 (capture NOT AVAILABLE); check 7 (no served-model meta line, no `DOOR_MODEL`/`DOOR_EFFORT` reading — I do not assert the most capable model served); check 8's founder word (rulings 122/124/89/64 and any founder review or comment of 2026-09-30 unretrievable — **NOT ESTABLISHED**); check 4's subject-equals-title (PR title not supplied); and the externally-measured banner facts listed at the end of §3 (oracle log strings, patch-ids, `archmap`/`stranger` exits, copy byte-equality, `web/` trees, CI, reflog, register/ledger state beyond the untouched-path fact, and the "as on every run" universal).

Everything I could drive, I drove, and it held: the 1535/1150/2/10/2/518/622/23/20/6/6-of-6/4-of-6/7-commits/10-paths arithmetic, the map's module and symbol deltas and its docstring text, the cherry-pick line structure and its six stack shas, the absence of the two local-commit shas from all six carried reports, the four held-lane tokens in the product bytes, the module's full import population, the two deletions and their contents, the zero-deletion append to the handoff log, and every quotation of another door's words including the CONDITIONAL.

RECORDS SAFE


