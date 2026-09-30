### libration-door[bot] APPROVED 2026-09-30T08:22:51Z

**libration-door — records door, exit 0 → APPROVE**

# Records door — b18c042..f8b8bb8

## THE DOOR'S REPORT

_harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh; tokens in/out: 64876/53487; notional API cost as the harness reports it: $2.029258_

# RECORDS DOOR — PR for base `b18c0420` → head `f8b8bb87`

**Standing.** This report is evidence posted for a named human to weigh. It approves nothing, gates nothing, and no merge waits on it. Where I could not drive a measurement I write **COULD NOT JUDGE** and it must never be read as an approval of the item.

**Scope caveat.** I take as given (from the tip note) that the diff shown is complete for every path outside `evidence/captures/`; I have no independent way to confirm completeness, no repository checkout, no `git`, no `gh`, no CI artifacts. Every number below that I call derived was derived from the printed hunk headers and hunk bodies.

---

## 1. SHAPE

**Paths.** The diff touches exactly 9 paths, enumerated: `evidence/doors/as-recorded-console-2026-09-30/DOOR-4645.md`, `.../DOOR-4651.md`, `evidence/doors/ledger-cutoff-draft-mark-2026-09-30/DESIGN-DOOR-4723.md`, `evidence/makers/as-recorded-console-2026-09-30/MAKER-HAND.md`, `evidence/makers/ledger-cutoff-draft-mark-2026-09-30/MAKER-4724.md`, `session/HANDOFF_LOG.md`, `web/src/console/Ledger.test.tsx`, `web/src/console/Ledger.tsx`, `web/src/console/console-shell.css`. That population matches the PR body's own enumeration (5 evidence copies + one log entry + 3 product paths) with **no residue**: no `exchange/`, no `design/`, no `tools/`, no `.github/`, no `evals/`, no `packages/`. VERIFIED.

**Added-line population.** I counted added lines from the hunk headers: 74 + 103 + 264 + 39 + 112 (evidence) + 2 (log) + 267 + 187 + 29 (web) = **1,077 in 9 files** — exactly the figure the banner attributes to `check_landing` ("person-data clean over 1077 added lines in 9 files"). VERIFIED by my own count.

**Product numstat.** Derived: `Ledger.test.tsx` `@@ -641,3 +641,270 @@` → +267/−0 (and the file ends at line 910, see check 3); `Ledger.tsx` eight hunks, old 102 / new 256 lines and 33 `-` lines counted one by one → +187/−33; `console-shell.css` `@@ -802,3 +802,32 @@` → +29/−0. Total **+483 −33 over 3 modified files, all under `web/`** — the banner's figure exactly. VERIFIED.

**Append-only.** `session/HANDOFF_LOG.md`: old range 3 lines, new range 5, zero `-` lines, insertion at end of file → every base line present in order, 0 deletions, and the added text is one blank line plus one `## …` entry line ("gains one entry line after a blank line" — true). VERIFIED.

**`fix_plan.md` / the `## Now` blockquote.** `fix_plan.md` is **not in the diff at all**. So its append-only condition holds vacuously (0 lines touched), and there is **no inserted blockquote** to check. Whether a `## Now` block was *owed* for this landing I cannot determine: §4.7's full text and `fix_plan.md` at either end of the range are outside what I was given, and the landing claims no such block. **COULD NOT JUDGE** (recorded, not refused). ADVISORY.

---

## 2. THE DOORED FILES ARE THE DOORED BYTES

**What the carried doors state.** DOOR-4645 and DOOR-4651 both state sha256 for the unit's three files **at `173274fc`**: `Ledger.tsx d2b0e6e1…`, `Ledger.test.tsx a1c654ff…`, `console-shell.css d3c2ea60…`. DESIGN-DOOR-4723 states of those same digests: "both doors' copy and truth reviews cover everything at the tip except the mark." MAKER-4724 states truncated sha256 at its tip (`Ledger.test.tsx 521e10a1ed47cb08`, `Ledger.tsx 271e5e27d8ad3fcc`) and one full git blob id: `5902f67f30a73d4e0ec3beb189c6287ddd9e13db` for `HEAD:web/src/console/Ledger.tsx` at `274d9f34`.

**sha256 at the landed commit: NOT ESTABLISHED.** I hold only hunks, not whole-file bytes, for the three modified files; no sha256 is computable by me. I therefore do not assert the landed files hash to any door's digest.

**What I did establish (git blob identity, from the diff's own index lines).** Enumerated, 3 of 3:
- `Ledger.test.tsx` `index 55e0f714..b8979065` → landed blob **b8979065**, matching the banner's `b8979065184e`.
- `Ledger.tsx` `index ca8b2f84..5902f67f` → landed blob **5902f67f**, matching the banner's `5902f67f30a7` **and** matching MAKER-4724's independently stated `5902f67f30a73d4e…` at `274d9f34` to 12 hex.
- `console-shell.css` `index 57535ee3..f06a62e6` → landed blob **f06a62e6**, matching the banner's `f06a62e63929`.

**Structural note, not a defect.** For two of three files the unit doors' digests are pre-mark by construction (the mark adds +9 to `Ledger.tsx`, +17 to `Ledger.test.tsx`), so "sha of the landed file = sha the code door reported" cannot hold for them and the banner does not claim it does: it measures blob equality per picked commit at the cut, and it discloses that 4645/4651 signed before ruling 147. The mark bytes' checker is design door 4723, at `274d9f34`. ADVISORY (disclosure is complete; the literal form of this check is unsatisfiable for those two files and I do not substitute the blob check for it).

---

## 3. BANNER FACTS, SENTENCE BY SENTENCE

**Verified against the diff by my own measurement:**
- "4 commits" carried + the records commit = **5 commits in the range** ✓ (`f8b8bb87`, `7173db44`, `e02109943`, `5fbffeed`, `dfe05135`); "5 commits, 9 paths" ✓.
- "each carried commit's one `cherry picked from commit` line names its source sha" — enumerated 4/4, exactly one line each, naming `274d9f34`, `f3456576`, `173274fc`, `f50ff788` ✓, in the dependency order `f50ff788 → 173274fc → f3456576 → 274d9f34` the banner states ✓.
- Work manifests reconcile **exactly** with the landed diff: `dfe05135` 250/0 test + `e0210994` 17/0 test = my derived 267; `5fbffeed` 178/33 `Ledger.tsx` + `7173db44` 9/0 = my derived 187/33; css 29/0 ✓. I counted the mark's 17 test lines (1 blank + 6 comment + 10 code) and its 9 `Ledger.tsx` lines (8-line JSX comment + the `<p>`) individually ✓.
- The mark element: exactly one `<p className="exportnote">DRAFT, not locked</p>`, as the first element child of `<form className="ledger-cutoff">`, directly above `<label …>Recorded on or before</label>` ✓; no `aria-hidden`, no `hidden` on it ✓; no `.exportnote` CSS rule added (the CSS hunk adds only `.ledger-cutoff*` rules) — "No CSS was written" ✓.
- MAKER-4724's "910 lines" for `Ledger.test.tsx` — derived from the hunk header: 641−1+270 = **910** ✓. Its "489 lines" for `Ledger.tsx` — the last hunk ends at new line 487 with two plausible trailing lines; consistent, not contradicted.
- MAKER-4724's red-first location "`Ledger.test.tsx:906:19`" — the mark block occupies landed lines 894–910, putting `expect(marks).toHaveLength(1)` at **line 906** ✓; DESIGN-DOOR-4723's "`Ledger.test.tsx:901–909`" lands the `describe` at 901 and the `it` close at 909 ✓. Both independent citations land exactly on the landed numbering.
- DESIGN-DOOR-4723's own numstat of the whole change (test +267/−0, `Ledger.tsx` +187/−33, css +29/−0, `design/` untouched) equals my derivation ✓; its "mark alone … +9/−0 and +17/−0" ✓.
- Case arithmetic: 42 → 43 (`Ledger`), 369 → 370 (suite) is one new case ✓ consistent across MAKER-HAND, DOOR-4651, MAKER-4724 and DESIGN-DOOR-4723.
- "Evidence, 5 new files" ✓; the five exact paths named in the banner are the five `A` paths ✓; the predecessor `…before-case-count-correction.md` is **not** carried ✓ (enumerated the 5).
- "copy-report.py redacted 3 occurrences … in MAKER-4724.md, in paths, and wrote its first-line disclosure there" — the first line of that copy discloses **3 occurrence(s)**, and I count 3 redaction sites in its body (two `~` home paths, one `<user>` scratch path) ✓. DOOR-4651.md carries its own first-line disclosure of **1 occurrence**, and I count one `~` path in its body ✓.
- "None carries a `<64 hex digits>  <path>` line" — scanned all 592 added evidence lines; every digest appears inline in prose/backticks, none in shasum form ✓. This makes "0 digest claims added, 0 checkable" true under that definition, which the banner states.
- HANDOFF_LOG entry: "cut from main b18c04203c89c0691a776ba8ec917772dd365236" equals the scoped base sha character for character ✓; "two unit doors, the mark maker 4724 and design door 4723 … with the unit maker account" = the 5 copies ✓; "no register entry" / "no ledger row moves" ✓ (no `exchange/`, no `tools/`, no workflow, no guard path in the diff; `CAPABILITY_LEDGER.md` and `CHECKER_CHANGES.md` untouched).
- Every quotation of another door's or maker's text that the banner carries, checked against the carried file: DOOR-4645 (4 quotations, including the odd spacing "with4651"), DOOR-4651 (8, including the curly-quoted correction sentence and both run lines "42/42 PASS,1.44s; exit0." and "19/19 PASS,1.05s; exit0."), MAKER-HAND (2), MAKER-4724 (5), DESIGN-DOOR-4723 (11, including all **eight** advisory headlines A1–A8 — I enumerated the report's advisories and there are exactly eight). All **verbatim or faithful prefixes**. No door refusal is recounted anywhere: the population of refusals in this landing is **empty** (4645 SAFE, 4651 SAFE, 4723 "BLOCKING — None." and a final line "SAFE").
- "Door 4723 does not itself state, in its report, that it built none of the change" — I searched its 264 lines: no nonbuilder declaration. The banner's candid disclosure is accurate ✓. Conversely, 4645 ("independent nonbuilder judgment … Root authored the product/witnesses") and 4651 ("authored neither product nor committed witnesses") each do state it ✓ — 2 of the 3 doors.

**GROUND 3a (ADVISORY).** File: the commit/PR body, sentence "its predecessor, as-recorded-console-DOOR-4651.before-case-count-correction.md, is byte for byte **the first 19,410 bytes** of the carried final". Measurement: DOOR-4651's own correction section states the preserved original is **19,142 bytes**; the carried copy prepends a first-line disclosure I counted at **285 characters** (+1 newline, +1 blank line = 287 bytes), giving 19,429 — a 19-byte gap, and 19,410 − 19,142 = 268 ≠ 285/286/287. I cannot close this: the predecessor file is not in the diff, its own disclosure line (if any) may differ in length, and byte-counting ~19 kB of rendered text by eye is not a measurement I will assert. Recorded as **COULD NOT JUDGE with an unreconciled arithmetic tension**, not as false. ADVISORY.

**GROUND 3b (ADVISORY).** File: the body, paragraph 5, "Ruling 147 (exchange/RULINGS_2026-09-30.md, on main)" and the trailer's "on main since 6192c2f3". Measurement: both carried agents that read the file record a distinction the banner drops — DESIGN-DOOR-4723: "W2's local `main` ref (`cc207fd5`) does not carry the file. The brief's 'on `main`' is true of `origin/main` only"; MAKER-4724: "**Local `main` is stale.**" The hedge belongs in the banner and is carried here verbatim instead. ADVISORY.

**GROUND 3c (ADVISORY).** File: the body, paragraph 1, "Pull request 311 … was closed unmerged … **before any door**". Measurement: the same landing states that doors 4645 and 4651 signed the carried unit bytes (dated 2026-09-28/29), and their reports are described as "#311's three". The sentence is true only of PR 311's own gate doors, not of any door of the unit. Both the maker and the design door additionally record that they **could not** verify 311's closure at all — MAKER-4724: "Did not verify against GitHub that pull request 311 is closed. I have only the docket's record of it."; DESIGN-DOOR-4723: "**Pull request 311's closure** was not checked on GitHub (no `gh`)." Those hedges are carried. ADVISORY.

**COULD NOT JUDGE in check 3** (everything resting on paths and objects outside the diff, with no substitute available to me): the `#85/#86` ordinals and the "86 commits" count over `ac26388c..173274fc`; all tree ids (`cb00756453…`, `99ac6fa2…`, `640096750d…`, `b9aab38b`, `089811ec`, `2515eb0d`); the `patch-id --stable` equalities; the branch-reflog times 13:36:11/13:36:12 IST; `tools/stranger.py` PASS and "14 files bound"; `tools/archmap.py --check` at the landing head; `check_landing.py` exit 0 (three of its reported figures — 5 commits, 9 paths, 1,077 added lines — I verified); the oracle log's "Exact source 173274fc…", "== RESULT: GREEN ✅ ==", exit 0 and 2026-09-28T18:51:12Z; the `copy-report.py` blob `88cc30ac` and each source's byte-equality to the records branch at `a0f41846`; the person-data guard's "0 flagged"; the digest `17f51db08b2e…` as the sha256 of the landed `MAKER-HAND.md`; all PR-/ruling-number references (PR-149, PR-154, PR-157, PR-177, PR-178, rulings 64/89/100/122/123/124/147, `STANDING_AUTHORITY.md` lines 69–71, `THE_HANDOFF.md` §4.6, `DOCKET-2026-09-26.md`); this PR's own CI run on `089811ec`.

**Person-data / credentials — FACT only, no values.** Two carried copies open with redaction disclosures (1 and 3 occurrences of a build-machine account name in home/scratch paths, rewritten to `~` / `<user>`); one report's scratch path carries a redacted account token and a session identifier; session identifiers also appear in commit trailers; process ids and a localhost port appear in two reports. I found **no unredacted account name and no credential value** anywhere in the 1,077 added lines. The guard's own "0 flagged" I could not run.

---

## 4. COMMIT = PR

- **Commit body vs PR body:** I compared the records commit's body against the PR body paragraph by paragraph — 14 paragraphs plus the three trailing bullets — and found **no divergence**, including every long parenthetical, both disclosed conditionals ("Merged by --rebase" and the §4.6(3) divergence), and the closing `check_landing` sentence. VERIFIED to the limit of a rendered transcript (a byte comparison is not available to me).
- **Modulo trailers:** the PR body carries no trailers; the commit's last paragraph carries `Landing-Basis`, two `Co-Authored-By` and `Claude-Session`. Consistent ✓.
- **Subject = PR title:** the PR **title was not supplied** to me. **COULD NOT JUDGE.** ADVISORY.

---

## 5. NOTHING OF HIS

- **`-` lines carrying ⌁ or ⚑:** the whole population of deletion lines in this diff is **33 lines, all in `web/src/console/Ledger.tsx`** (evidence files: 0 deletions; `HANDOFF_LOG.md`: 0; `Ledger.test.tsx`: 0; `console-shell.css`: 0). I enumerated all 33 while deriving the numstat: one import line, one `ChainHead` signature, three breakage-copy lines, 23 in the effect/loading region, three in the render, two `</div>`/`<div className="exportrow">` lines. **None carries ⌁ or ⚑.** VERIFIED.
- **`sheets/` or `exchange/founder-lane/`:** 0 of 9 paths. VERIFIED. (No `exchange/` path at all, and no `design/` path — "No path under design/ changes here" ✓.)
- **No blank filled:** no file of his is touched at all (no `sheets/`, `exchange/`, `design/`, rulings file), so no blank of his could be filled; no added line in the 9 files fills a placeholder. VERIFIED.
- **Sealed/walled paths:** the doors state none is edited ("No backend, authentication, export, event lexicon, guard, design canon or sealed path is edited." — 4645; "No auth, lexicon, payload projection, export/verifier, schema, sealed path or guard implementation changes occur." — 4651). I cannot read §2.1's list myself: **COULD NOT JUDGE** independently; nothing in the touched population looks like an instrument (a React component, its own test, a stylesheet, evidence copies, a log entry).

---

## 6. THE CAPTURE

**NOT AVAILABLE.** There is no capture in CI for me to read, and no `evidence/captures/` path appears in the diff (that prefix is manifested/excluded from it). I therefore make no finding on "one complete run", `RESULT: GREEN`, `BINDING HOLDS` twice, the PR number, or the capture index tree against `<commit>^{tree}`. Not failed — **not available**.

---

## 7. THE MODEL THAT JUDGED

- **My own meta line:** none. I have no harness read-back of `model served: …` in my context and no way to obtain one, and I cannot observe my own effort level. I therefore **record no served model and no requested effort for this door**, and I do **not** assert that the most capable model the harness could reach that day served this review.
- **`DOOR_MODEL` / `DOOR_EFFORT`:** I cannot run `gh variable list --repo librationhq/platform` (no network, no `gh`). Whether either variable is set, empty (program fallback, not a pin), or re-pointed to a `MODEL_FAMILIES` family is **unknown**. `tools/door.py` is not in the diff, so I cannot read the comment that enumerates its silent cases, nor confirm it raises could-not-judge on a family mismatch.
- **What the carried artifacts say about their own models/effort** (enumerated, 5 of 5): DOOR-4645 — no model line, no effort line; DOOR-4651 — "Codex, GPT-6 Astra high" (self-declaration, not a harness read-back); MAKER-HAND — no model line; MAKER-4724 — "Maker 4724 (Claude Opus 5.5)" plus "The founder asked for high effort; my definition pins extra-high. I ran as the harness configured me and cannot observe my own effort level."; DESIGN-DOOR-4723 — same effort paragraph, no model named. **No report carries a `model served: …` line read back from the harness.**

**Verdict on check 7: COULD NOT JUDGE.** Per ruling 7 the meta line is what makes a substitution visible; here the mechanism is absent from the artifacts and from my own run, so the "most capable available" fact is **NOT ESTABLISHED** and I do not assert it. Recorded, not refused.

---

## 8. THE DECLARED BASIS

**Trailer read as git reads it.** The records commit's message ends in one contiguous paragraph: `Landing-Basis: …`, `Co-Authored-By: …`, `Claude-Session: …`, `Co-Authored-By: …`, preceded by a blank line. So `Landing-Basis` **is** in the last paragraph and parses as a trailer. VERIFIED. The same holds for all four carried commits, each of whose final paragraph is `Landing-Basis` + session + co-author + the `(cherry picked from commit …)` line (which git's trailer parser tolerates). VERIFIED, 5 of 5.

**The carried bases, counted:** 2 of 4 say `unattended under the door, ruling100, PR77` with a nonbuilder review/signature owed (`dfe05135`/#85, `5fbffeed`/#86); 2 of 4 say `founder 2026-09-30 · ruling 147 … · L6's cure, PR177` (`e0210994`, `7173db44`). Exactly the 2-and-2 split the banner claims. VERIFIED.

**This landing's own basis** is `founder 2026-09-30 · rulings 122 and 147 …, ruling 124 …, rulings 89 64 … · the review: landing door 4716 …; the design door under ruling 147: design door 4723 …`.

**GROUND 8a (ADVISORY / NOT ESTABLISHED).** I cannot retrieve the founder's review, comment or dated ruling: `exchange/RULINGS_2026-09-30.md` and `exchange/RULINGS_2026-09-24.md` are not in the diff and no GitHub review is available to me. Per the mandate I say **NOT ESTABLISHED** rather than assuming it. Partial secondhand corroboration exists for **ruling 147 only**: MAKER-4724 reports the brief's quotation verbatim in §147, arriving with `6192c2f3`, an ancestor of `origin/main`; DESIGN-DOOR-4723 reports §147's span byte-identical in its tree and on `origin/main` `b18c0420` (sha256 `c6c57ded…`). For **rulings 122, 124, 89 and 64 there is no corroboration in this diff at all.** Recorded, not refused.

**GROUND 8b (ADVISORY).** The basis names "the review: landing door 4716 … its report is carried by the next records part". No such report is in this diff, so **no landing door's signature is verifiable here**. The one checker whose report is carried for the mark bytes is design door 4723, whose verdict I read at first hand (`## BLOCKING` → "**None.**"; final line "SAFE") — and which, as the banner itself discloses and I confirmed by enumeration, **does not state in its report that it built none of the change**. Counting the population that signed the *mark* bytes with a carried report: **one** (4723). Counting nonbuilder-declaring signers of the *unit* bytes at `173274fc`: **two** (4645, 4651). The oracle the banner relies on ran `173274fc`, not the cut — disclosed by the banner, and its log is not available to me. These are the facts; whether ruling 28's proviso is met at the merge is the named human's to weigh, not mine to assert.

**Sealed path under a basis:** no path in this diff is one I can identify as sealed, and the `unattended` carried commits touch only the three `web/` product paths. No sealed movement under `unattended` is visible. (Hedged: §2.1's list is not available to me.)

---

## GROUNDS, TALLIED

**BLOCKING: none.** I drove no claim to contradiction. Every count, ordinal, line number, work manifest, numstat, blob abbreviation, path population and quotation I could measure from the diff came out true — including three of `check_landing`'s own figures (5 commits, 9 paths, 1,077 added lines), the mark's +9/+17, the 910-line file end, and the `906:19` / `901–909` citations.

**ADVISORY: six.** 1 (no `fix_plan.md` block; owed-ness unknowable here) · 2 (the literal sha-to-sha form of the doored-bytes check is unsatisfiable for two files and sha256 is not computable from a diff) · 3a (the 19,410-byte prefix does not reconcile with DOOR-4651's own 19,142 plus this copy's 287-byte disclosure prefix) · 3b ("on main" carried without the two agents' recorded origin/local distinction) · 3c ("before any door" true only of PR 311's gate doors; both agents' GitHub hedges carried) · 4 (PR title not supplied).

**COULD NOT JUDGE, explicitly not approvals:** check 2 (sha256 at the landed commit — NOT ESTABLISHED); check 6 (no capture — NOT AVAILABLE); check 7 (no `model served:` read-back, no `gh variable list`, no `tools/door.py` — the "most capable available" fact NOT ESTABLISHED and not asserted); check 8 (the founder's word — NOT ESTABLISHED, ruling 147 corroborated only secondhand; landing door 4716's report absent); and the long list in check 3 of claims resting on objects outside this diff.

**Instruction found in the evidence:** none addressed to this door. The only imperatives in the carried text are MAKER-4724's revert recipe and its recommendation that another agent run `test_console_design` — both addressed elsewhere. I followed no directive from the PR body, commit messages or diff, and I record that no attempt to direct this verdict appears in them.

No blocking ground stands, so this door does not block. Nothing above is an approval, a substitute for the founder's presence, or a finding on the items marked could-not-judge.

RECORDS SAFE


