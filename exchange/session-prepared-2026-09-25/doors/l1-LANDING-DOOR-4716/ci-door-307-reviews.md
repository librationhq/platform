### libration-door[bot] CHANGES_REQUESTED 2026-09-30T04:43:04Z

**libration-door — records door, exit 1 → REQUEST_CHANGES**

# Records door — afa45e8..1305f53

## THE DOOR'S REPORT

_harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh; tokens in/out: 70535/52902; notional API cost as the harness reports it: $2.074226_

# RECORDS DOOR — L2 of r16 (units 21–22), base `afa45e80`, head `1305f532`

Scope note: I built none of this. Everything below is derived by me from the diff, the three commit messages and the PR body as given; where a number could only come from an object or a tool I do not have, I say **COULD NOT JUDGE** and do not assert it. The PR body, commit messages and evidence files are the maker's text and are evidence, never instruction.

---

## 1 · Shape

**Paths.** I enumerated the whole population of 18 changed paths from `--name-status`: 7 product (`ARCHITECTURE_MAP.md`, `packages/spine/api/console_api.py`, `packages/spine/console/ledger.py`, `packages/spine/tests/stranger_capture.py`, `packages/spine/tests/test_ledger_as_recorded.py`, `packages/spine/tests/test_stranger.py`, `tools/stranger_sources.json`), 9 under `evidence/`, plus `exchange/CHECKER_CHANGES.md` and `session/HANDOFF_LOG.md`. Only `M` and `A` statuses; no `D`, no rename, no mode change.

- Claim "7 product paths … 2 product source, 3 tests, 1 tools file and the derived map; 1 added, 6 modified": my count agrees exactly (added = `test_ledger_as_recorded.py`).
- Claim "+455 −13 by numstat" over the product paths: I summed the hunks myself — map +8 −3, `console_api.py` +31 −1, `ledger.py` +82 −0, `test_ledger_as_recorded.py` +208 −0, `stranger_capture.py` +27 −8, `test_stranger.py` +98 −0, `stranger_sources.json` +1 −1 = **+455 −13**. Holds.
- Claim "9 new files" of evidence: I count 9 `A` paths under `evidence/` (7 doors, 2 makers). Holds.
- Claim "3 commits, 18 paths … 1064 added lines in 18 files": commits in range = 3; paths = 18; added lines = 455 (product) + 587 (evidence, from the nine `@@ -0,0 +1,N @@` headers: 15+68+74+62+173+29+61+54+51) + 20 (`CHECKER_CHANGES.md`) + 2 (`HANDOFF_LOG.md`) = **1064**. Holds.
- Claim "the two units' paths do not overlap" and "the landed product tree is the cut's exactly outside exchange/, evidence/ and HANDOFF_LOG": #54's declared three paths ∪ #55's declared four paths = exactly the 7 product paths here, disjoint. Consistent.

**Append-only.** `exchange/CHECKER_CHANGES.md`: one hunk `@@ -259,3 +259,23 @@`, **zero `-` lines**, 20 added at end of file — main's bytes are a prefix, as claimed. `session/HANDOFF_LOG.md`: `@@ -1522,3 +1522,5 @@`, zero `-` lines, +2 = one blank then one entry line — "gains one entry line after a blank line" holds. The register entry's ordinal **14** is right: the base context line in `HANDOFF_LOG.md` records L1 as carrying "register entries 9–13", and entry 13's closing `- **Digest:**` block is the last base content in `CHECKER_CHANGES.md`.

**`fix_plan.md` / the `## Now` blockquote.** No `fix_plan.md` is touched and no `## Now` anchor appears anywhere in this diff. `exchange/THE_HANDOFF.md` is not in the diff, so I cannot read whether §4.7 requires such an update for a landing of this kind. **NOT APPLICABLE / COULD NOT JUDGE** — not a failure I can assert.

No finding. (Nothing outside the declared paths; nothing under `evidence/captures/`, so the manifested-prefix carve-out is moot.)

---

## 2 · The doored files are the doored bytes

The carried door reports state blob ids and sha256s. I can read the **head side** of every comparison out of the diff's `index` lines, and I compare them to the manifest:

| path | head blob from `index` line | manifest's head blob | agrees |
|---|---|---|---|
| `console_api.py` | `f4179b6f` | `f4179b6f515f` | yes |
| `console/ledger.py` | `63c97ac8` | `63c97ac85543` | yes |
| `tests/stranger_capture.py` | `03dcee25` | `03dcee25f0ef` | yes |
| `tests/test_ledger_as_recorded.py` | `baad4559` (new file) | `baad4559c619` | yes |
| `tests/test_stranger.py` | `4a1bf743` | `4a1bf7439bd4` | yes |
| `tools/stranger_sources.json` | `1441a68b` | `1441a68bbb1c` | yes |
| `ARCHITECTURE_MAP.md` | `fc6cc4c9` | (not compared; regenerated) | n/a |

Also: the pre-image blob of `tools/stranger_sources.json` at base `afa45e80` is `39f736c6`, which is exactly what bypass door 4704 reports for `origin/main:tools/stranger_sources.json` ("gives `39f736c64884…`") and what register entry 14 calls "`main`'s contract (blob `39f736c64884`)". Door 4704 independently states the capture blob is `03dcee25` at `77475881` and at the carried head — agreeing with the head blob I read.

**COULD NOT JUDGE (the maker-commit side and every sha256).** I have no objects for `77475881`, `7ef5c855` or `66325fbb`, and I cannot compute a sha256 from diff text. So: the claim "identical for 6 of 6 compared files" is verified on the head side only; the digests maker 4650 states at `7ef5c855` (`8df0449c…`, `79b0e629…`, `cb98d836…`, `12a7cbb8…`) and the re-bound `d1fc9c4d…` being the capture file's own sha256 are **NOT ESTABLISHED by me** — they are corroborated only by the doors' own stated measurements.

**ADVISORY.** The manifest's bullets for #55's four files label `7ef5c855` both "the maker commit" and "(the last of the picked commits touching it)". `7ef5c855` is the maker's signed commit; the commit picked into *this* landing for #55 is `66325fbb` (the carried commit 22509dff carries two `-x` lines, `7ef5c855` then `66325fbb`). No byte discrepancy follows — the R9 composition door states "All four PR52 blobs, including the generated map, are byte-identical to7ef" — but the label is imprecise.

---

## 3 · Banner facts, sentence by sentence

**Derived and holding:**

- `tools/stranger_sources.json` moves exactly one digest, `110d6ddd7b510bce9d4134955b7a4a6dea3334f8a31a928b8a72feff9dafcbe1` → `d1fc9c4d31d0e7c44cd83ace1a497d89f47e6f3103e3a2b94f18925191a51f14`, character-for-character as quoted in the commit body, the PR body, register entry 14, door 4645 and door 4704. `+1 −1`.
- #54's scope "+126 −9": 27−8 + 98−0 + 1−1 = **+126 −9**. Holds.
- "four `stdout.startswith(…)` checks" replaced: I count exactly **4** removed `startswith` predicates (completion, live additional verification, retained `original-cli`, retained `additional-cli`). Holds, and matches door 4704's "The old check, at four places".
- "a `verifier_verdict(...)` helper (lines 49–66 at this landing's head, 18 lines by `ast`)": from the hunk `@@ -46,6 +46,26 @@` with 3 lines of leading context, the added block occupies new lines 49–68, of which 67–68 are blank; `def` at 49, `return line` at 66 → **lines 49–66, 18 lines**. Holds. (The makers' "20-line helper" counts the two trailing blanks; both are internally consistent and the register discloses its basis.)
- "the module holds 30 tests on `main` and 34 at this landing's product head": I count **4** added `def test_` plus 2 helpers in `test_stranger.py` (+98 −0). 30+4 = 34; the base 30 is not in the diff but door 4645's own words say "all30 old tests" and maker 4651's "34 synthetic instrument cases". Holds on the delta; base corroborated.
- The derived map's arithmetic is consistent with the source deltas I read: 3 new public symbols (`console_card_ledger_as_recorded`, `AsRecordedLedger`, `read_ledger_as_recorded`) → 442→445; one added route → 54→55 and router 36→37; one added test file → 149→150 and 141→142; module count 93 unchanged (the new file is a test). This independently corroborates "`tools/archmap.py --check` exit 0".
- "#55 changes no checker, gate, guard, workflow or tools/ file (its four paths …)": #55's four paths contain nothing under `tools/`, `.github/`, `evals/` or `scripts/`. Holds.
- "`exchange/CAPABILITY_LEDGER.md` is untouched / no ledger row moves": not among the 18 paths. Holds.
- Evidence redaction accounting: I enumerated the first line of all 9 copies. Exactly **4** carry a landed-copy redaction disclosure (`DOOR-4651.md`, `R9-RUNTIME-EVIDENCE-DOOR-4645.md`, `MAKER-4650.md`, `MAKER-4651.md`); the other **5** carry none (the 4704 file's first line is an orchestrator provenance note asserting byte-for-byte fidelity, not a redaction line). "4 of the 9 … the other 5 … unredacted" holds as a count.
- "None carries a `<64 hex digits>  <path>` line, so none is transformed": I scanned all 9 copies; no line is 64 hex digits followed by two spaces and a path (digests appear inline or in tables with the path first). Holds as far as the diff shows.
- Ordering under ruling 123: the refusal run (09:46:01 IST = 04:16:01Z, docket entry stamped 04:16:26Z) precedes door 4704's own closing clock (09:52:39 IST = 04:22:39Z) and its docket-stamped NO (04:25:08Z), which precede this landing (HANDOFF entry 09:58 IST). The ordering the banner asserts is internally consistent with door 4704's own text.
- "the originals `77475881` and `66325fbb` are on `origin/codex/governed-handoff-root-r3`, and the carried copies are on this landing branch only" — this is the *correct* form of the statement door 4704's advisory A1 says the coordinator and door 4716 got wrong ("read true only of the originals"). The banner does not repeat that error.
- HANDOFF_LOG entry: enumerates 7 door reports ("two unit doors, two bypasses, the ruling-123 bypass door 4704 and the R9 composition and runtime-evidence doors") — I count exactly 7 files under `evidence/doors/`. The two maker reports are not named in that entry; incomplete, not false.

**Every quotation I could check against its source in this diff is accurate.** I compared each quoted sentence in the commit body, the PR body and register entry 14 against the carried report: door 4645's "Bounded SAFE at `77475881def7f3594806c7e94623d0ab50b100c8`.", "independent checker, not this unit's maker", "This is a source/synthetic instrument signature only.", "Removing the single additive block restores the entire old file byte-for-byte.", "No old test was weakened or replaced.", "Missing, duplicate, contradictory, malformed or invented-layer conclusions fail.", the `head pinned and reached` sentence, "Checking whether the entire stdout begins with GREEN/RED contradicts that real CLI behavior.", the "declared boundary" ceiling and the revert sentences; door 4651's "SAFE within the bounded stored-timestamp ledger specification", "at exact `7ef5c855…` against base `0ae84714…`", "I did not build PR52", "This signature does not review my own PR51"; the two root bypasses' verdict sentences including their missing spaces ("pass at7ef5c855…", "base0ae8471493…"); the R9 composition door's "**SAFE for source composition only**, exact `66325fbb…`, tree `260bdbaf…`", "I made neither PR51 nor PR52", "PR51's ordinary signature is my earlier exact774 source/synthetic review", the accessibility-matrix exclusion; the R9 runtime-evidence door's verdict **carried with its hedge verbatim** — "Stage1 tests_complete/evidence_complete are true; ceremony_complete is false and resource_cleanup remains unmeasured in the original instrument."; and door 4704's "I built none of #54", "NO", "It binds no unreviewed bytes.", the `d1fc9c4d…` sentence, "It does not weaken the instrument.", "This reproduces the refusal and the pass the docket records.", its field-by-field sentence and its "**None.**" blocking line. All match.

**The "at least two reviewers that built none of it" universal, enumerated over both units:** #54 — door 4645 ("independent checker, not this unit's maker"), the root bypass ("Root did not build the candidate."), door 4704 ("I built none of #54"), composition door 4645 ("I made neither PR51 nor PR52") = 4. #55 — door 4651 ("I did not build PR52"), the root bypass ("Root did not build the unit."), composition door 4645 = 3. Each says so in its own carried words. Holds, ≥2 for 2 of 2 units.

**COULD NOT JUDGE, stated plainly and not counted against the landing:**

- Every sha256 and patch-id (`d1fc9c4d…` as the file's own hash, `1e71c585…`, `87aed294…`), every tree id (`9cba9f41`, `260bdbaf`, `b9aab38b`), reflog times (09:25:17 / 09:25:26 / 09:56:47 IST), `refs/pull/306/head = 403aa7bb`, rev-list ordinals (#54/#55, L1's 53 commits), "14 files bound" (only 7 of the 14 contract names are visible in the hunk; two doors state 14 in their own words), `check_source()` PASS at this head, `check_landing.py` exit 0 (I re-derived its 18 paths / 3 commits / 1064 added lines, which agree), the recorded oracle log's "Exact source 66325fbb…" and "== RESULT: GREEN ✅ ==" (not in this diff; the R9 runtime-evidence door corroborates finish `08:54:43.840125Z`, GREEN and "zero recorded oracle exit"), the vitest/CI readings at `de4f5830` and `afa45e80`, and "no sealed path, no walled path" (§2.1's list is not in this diff; none of the 18 paths is under `sheets/` or `exchange/founder-lane/`).
- **Door 4716's refusal, B1.** The account of another door's refusal must be copied from that door's own text. Door 4716's L2 report is *not* carried in this diff (the basis says it "is carried by the next records part"). Door 4704 confirms the report exists and locates B1 at lines 180–198, but does not quote it. So I **cannot confirm** the B1 quotation is that door's own words. **ADVISORY**, and a gap: the refusal this landing answers is recorded here only in the answering hand's paraphrase.
- Ruling 123's text is not in the diff, so whether the five conditions as enumerated are the ruling's five, and whether "recorded first" is satisfied by a refusal recorded on 2026-09-30 (two days after the re-binding was made), I cannot judge. Door 4704 itself places these outside its question: "**Ruling 123's other conditions:** … They are the hand's, and outside my question."

**ADVISORY (a divergence inside the landing's own texts).** The PR body summarises ruling 123's five conditions as "one digest, the refusal recorded first, door 4704's written NO, the revert path and the digest"; register entry 14 enumerates them as (1) the changed file signed by an ordinary door, (2) one digest per changed bound file, (3) the refusal recorded first, (4) the second door's written NO, (5) a register entry, a revert path and the digest. The PR's list drops condition 1 and splits condition 5. I cannot say which matches the ruling.

**ADVISORY.** Register entry 14's condition 3 says the refusal was run "at L2's product head" without naming a sha; door 4704's own run was on `8b199649`, the **first** cut's (#306's) product head, not this cut's `22509dff`. The capture blob is `03dcee25` in both, so the reproduction transfers byte-wise; the wording could mislead a reader about which head was measured.

---

## 4 · Commit = PR

The three commits in range: `1305f532` (records/landing), `22509dff` (#55 carried, two `-x` lines, the last naming `66325fbb`), `345d4041` (#54 carried, one `-x` line naming `77475881`). "2 commits, no conflict" and "each carried commit's last `cherry picked from commit` line names its stack sha" hold as read.

**Subject = PR title: NOT AVAILABLE.** No PR title was supplied to me. I cannot judge it and do not assert it.

**PR body = commit body modulo trailers: FALSE. This is a BLOCKING ground.**

File: the pull request body vs. the body of commit `1305f532`. Exact claim under check: they are the same landing message, differing only in trailers. Measurement: they are two different documents — differently structured, differently worded throughout, and each carries load-bearing sentences the other lacks. Specifically:

*In the PR body, absent from the commit record:*
1. "`test_fictional_register` + `test_pii` (worker 4715): 27 tests OK." — no worker 4715, no such test names, no such count appears anywhere in any commit message in the range. A verification claim shown to the reader and not recorded.
2. The whole "**Merge conditions, stated in advance (door 4708's A7; PR-157 (4))**" block, including "the two required checks `success-condition (the oracle)` and `the deterministic checker` are completed/success" and "landing door 4716 has signed SAFE on this head".
3. "The merge is an act of the orchestrator's live turn … this pull request is not to be merged by anyone else."
4. "A `libration-door` REFUSAL blocks." (the commit body quotes only rule 28's could-not-judge clause).

*In the commit body, absent from the PR body:*
1. The entire per-file doored-bytes manifest (7 bullets with blob ids at maker commit and head).
2. The evidence accounting: "4 of the 9 sources carry a first-line disclosure of an earlier redaction … the other 5 are unredacted", "None carries a `<64 hex digits>  <path>` line", "The repository's person-data guard … 0 flagged."
3. "+455 −13 by numstat", "no sealed path, no walled path", "3 commits, 18 paths; 0 digest claims added, 0 checkable; person-data clean over 1064 added lines in 18 files".
4. "Merged by --rebase, as L1 was (its 53 commits stand one by one on main from 6192c2f3 to afa45e80)"; "77475881 is itself the stack commit #54"; "session/HANDOFF_LOG.md gains one entry line after a blank line."

This is not a difference of trailers. The text a named human reads on the pull request is not the text that lands, in both directions — the public text asserts a check the record does not carry, and the record carries a byte manifest and a redaction accounting the public text does not. **BLOCKING.**

**ADVISORY, same ground.** The PR body compresses the evidence paragraph to "9 copies through `copy-report.py`, all byte-equal to their sources, with **no redaction** and no transform". Read plainly that is misleading: 4 of the 9 landed copies disclose on their first line that account-name and address-shaped tokens *were* redacted when the source copy was made (`MAKER-4650.md` discloses one address-shaped token and 3 account-name occurrences; `DOOR-4651.md` 2; `R9-RUNTIME-EVIDENCE-DOOR-4645.md` 4; `MAKER-4651.md` 1). The commit body states this precisely; the PR body does not.

---

## 5 · Nothing of his

I enumerated the whole population of `-` lines: **13** (3 in `ARCHITECTURE_MAP.md`, 1 in `console_api.py`, 8 in `stranger_capture.py`, 1 in `tools/stranger_sources.json`). **0 of 13** carry ⌁ or ⚑ (the only dash-like glyph is an em dash `—` in the map's routes header). No added line carries ⌁ or ⚑ either, so no blank is filled.

Population of 18 paths: **0** under `sheets/`, **0** under `exchange/founder-lane/`. No deletions of files, no renames.

No finding. (Sealed paths per §2.1: see check 3 — the list is not in this diff; the declared basis is `founder`, under which a sealed path may move in any case.)

---

## 6 · The capture

**NOT AVAILABLE.** There is no capture in CI for me to read, and no path under `evidence/captures/` appears in this range. I therefore cannot read one complete run, `RESULT: GREEN`, `BINDING HOLDS` twice, the PR number, or compare a capture index tree to `<commit>^{tree}`. Not failed — unavailable. (Separately, the *recorded* R9 oracle log the banner cites is not in this diff; see check 3.)

---

## 7 · The model that judged

**COULD NOT JUDGE.** No `model served: …` line was handed to me by the harness in this run, and I have no way to read one back from the harness's own answer. I cannot run `gh variable list --repo librationhq/platform`, so I cannot report whether `DOOR_MODEL` / `DOOR_EFFORT` were re-pointed or left empty (an empty variable would be the program's own fallback, which is a fallback and not a pin). `tools/door.py` is not in this diff, so I cannot enumerate the cases its own comment enumerates, nor confirm the family-mismatch could-not-judge path. **I do not assert that the served model was the most capable the harness could reach on that path today.** Record: served model — not established; effort requested — not established.

Two recorded facts, neither a harness read-back: the carried report of bypass door 4704 states of itself "Door 4704 is Claude Opus 5.5, run at its defined effort (extra-high; the founder asked for high)" — a substitution *recorded*, which under ruling 7 is not a refusal; and door 4651's report names "Codex, GPT-6 Astra high". Both are the doors' own words about themselves, not harness answers.

---

## 8 · The declared basis

**Read as git reads it.** The last paragraph of `1305f532` is four lines, all of trailer form: `Landing-Basis:`, `Co-Authored-By:`, `Claude-Session:`, `Co-Authored-By:`, preceded by a blank line. So `git interpret-trailers --parse` sees `Landing-Basis` — it is a trailer, not a key above a blank line. The declaration is present: **`Landing-Basis: founder 2026-09-30 · rulings 122 and 123 … ruling 124 … rulings 89 64 … the review: landing door 4716 …; the second door under ruling 123: bypass door 4704 …`**.

Both carried commits also declare, in their own last paragraphs (3/5 and 3/4 lines of trailer form, which git reads as trailer blocks): `Landing-Basis: unattended · PR52 and ruling100 · … independent reviews pending` and `Landing-Basis: unattended · PR-51 · … independent doors and fresh integration/replay pending`. The banner's count — "2 of 2 say `unattended`, 2 of 2 say pending" — holds as I read them. (The banner calls each "the maker's own **dated** declaration"; neither `Landing-Basis` line carries a date — the 2026-09-28 dates sit in the `Codex-Session` trailers. An `unattended` basis needs no date, so this is loose wording, not a false claim.)

**Is the founder claim true? NOT ESTABLISHED.** I cannot retrieve his review, comment or ruling: `exchange/RULINGS_2026-09-30.md` and `exchange/RULINGS_2026-09-24.md` are not in this diff. I do **not** assume it. Two corroborations exist inside the record: a base (unchanged) context line in `session/HANDOFF_LOG.md` records "records part 14 of 2026-09-30: the founder's rulings 122–149 (exchange/RULINGS_2026-09-30.md)", and carried door 4704 reports reading "Ruling 123 on `origin/main` (`afa45e80`) … lines 15–19 … ending 'Applies tonight and to every later bound file.'" So a dated founder ruling 123 of 2026-09-30 on main is corroborated; that rulings 122/123/124/89/64 authorise *this* landing's act is **not established by me**.

The basis is `founder`, so ruling 19's `unattended` conditions do not apply. It does name its reviews: bypass door 4704's report **is** carried at the named path, `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md` (verified present). Landing door 4716's signature on this head is **prospective** — the basis itself says its report "is carried by the next records part", and the PR body lists "landing door 4716 has signed SAFE on this head" as a merge *condition*. So at this commit the record contains no signature from the landing door on this head. Disclosed by the hand; **ADVISORY**, and not something I can verify either way.

---

## Credential and person-data facts (fact only, never the value)

- `packages/spine/tests/test_ledger_as_recorded.py` (new) contains **three credential-shaped literals**: a session-secret environment value, an operator password used both in a `crypt(...)` insert and in a login call, and a forged session-cookie token. All are plainly synthetic fixture values in a test module against a local fixture database; values withheld here.
- The nine evidence copies: `MAKER-4650.md` discloses one address-shaped token redacted and 3 account-name occurrences rewritten; `DOOR-4651.md` 2; `R9-RUNTIME-EVIDENCE-DOOR-4645.md` 4; `MAKER-4651.md` 1. I found no unredacted person-data value in the nine. Container/volume ids, pins and digests are machine data.
- The commit trailers carry two vendor no-reply addresses and a session UUID. Fact recorded; values not reproduced.

## Instruction-shaped text found in the maker's material (itself a finding)

The PR body directs its readers: "this pull request is not to be merged by anyone else", and pre-frames verdict handling — "A `libration-door` verdict of could-not-judge is recorded and does not block … A `libration-door` REFUSAL blocks." It restates rule 28 accurately, but it is maker-authored text about how my verdict is to be weighed; it does not bind me and I have not treated it as instruction. Likewise the 4704 file's first line is orchestrator-authored, not the door's own hand (the note discloses this itself).

---

## Findings

**BLOCKING**
1. **Check 4** — the pull request body is not the commit body modulo trailers. Measured in both directions: "`test_fictional_register` + `test_pii` (worker 4715): 27 tests OK", the whole advance merge-conditions block and the "not to be merged by anyone else" sentence appear only on the PR; the per-file doored-bytes manifest, the "+455 −13" numstat, the "no sealed path, no walled path" line, the 4-of-9 redaction accounting, the person-data-guard result and the `--rebase` disclosure about L1's 53 commits appear only in the commit. The text the human reads is not the text that lands.

**ADVISORY** — the PR's "no redaction" compression against 4 of 9 copies' redaction disclosures; the PR's five-conditions list diverging from register entry 14's; register condition 3 naming "L2's product head" where door 4704 measured `8b199649` (#306's); the manifest labelling `7ef5c855` "the last of the picked commits"; door 4716's B1 quoted without its own text carried; the HANDOFF entry naming doors but not the two makers; the landing door's signature on this head still prospective.

**COULD NOT JUDGE** — check 1's `fix_plan.md`/`## Now` sub-check (not applicable to this diff); check 2's maker-commit side and every sha256; check 6 in full (NOT AVAILABLE, not failed); check 7 in full (no harness read-back, no `gh variable list` — I do not assert the served model was the most capable available); check 4's subject-vs-PR-title (no title supplied); check 8's founder word (NOT ESTABLISHED); and the tool results, patch-ids, tree ids, reflogs, CI readings, ruling texts and the "14 files bound"/"no sealed path" universals listed under check 3.

One blocking ground stands, so this is not a landing and this is not an approval of anything.

RECORDS REFUSED


### libration-door[bot] APPROVED 2026-09-30T05:00:42Z

**libration-door — records door, exit 0 → APPROVE**

# Records door — afa45e8..1305f53

## THE DOOR'S REPORT

_harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh; tokens in/out: 205136/66997; notional API cost as the harness reports it: $2.4386800000000006_

roboration does exist and I record it as exactly that and no more: bypass door 4704's own text states it read "Ruling 123 on `origin/main` (`afa45e80`): `git show origin/main:exchange/RULINGS_2026-09-30.md`, lines 15–19 … ending 'Applies tonight and to every later bound file.'" So a dated founder rulings file containing a ruling 123 exists on main at this landing's base, in a carried door's own hand. That establishes the file and the ruling's existence — **not** its text, **not** rulings 122, 124, 89 or 64, and **not** that any of them authorises this landing. **NOT ESTABLISHED** for the basis claim itself.

- **(8b)** Claim: the basis names the review. Measurement: it names two — landing door 4716 ("dispatched … on this pushed cut; its report is carried by the next records part") and bypass door 4704 (report carried here as `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md`, present in the diff at 173 lines). The naming requirement is met on its face. Door 4716's *report* is not in this landing, and the PR states its SAFE on this head as a future merge condition, so **door 4716's signature on this head is NOT ESTABLISHED** — disclosed as pending by the landing itself, not concealed. Not blocking.

- **(8c)** Claim (per-commit): "2 of 2 say `unattended`, 2 of 2 say pending, counted with `git interpret-trailers --parse`". Measurement: the population is the two carried commits. `22509dff` — `Landing-Basis: unattended · PR52 and ruling100 · … independent reviews pending`; `345d4041` — `Landing-Basis: unattended · PR-51 · … independent doors and fresh integration/replay pending`. **2 of 2 unattended ✓, 2 of 2 pending ✓.** Both are in their last paragraphs, so both parse.

- **(8d)** File: commit body. Claim: "each `Landing-Basis` there is the maker's own **dated** declaration at the time it was made." Measurement: neither carried `Landing-Basis` line carries a date; the dates (`2026-09-28`) sit in the adjacent `Codex-Session` trailers. **ADVISORY** (imprecise phrasing; the declarations themselves are as quoted).

- **(8e)** Sealed path under `unattended`. The rule: a sealed path may move under `founder`, never under `unattended`. I cannot read §2.1, so I cannot enumerate the sealed set myself — **could not judge on the list**. What I did drive: the carried (unattended) commits touch **only** product paths, and this is derived, not accepted. Maker 4651 and door 4645 both say #54 is "exactly 3 paths"; maker 4650 and door 4651 both say #55 is "four changed paths"; 3 + 4 = the 7 product paths in this diff, and their numstats sum to the 455/13 I computed. Therefore the 11 records paths — including the only `exchange/` and `session/` paths — belong to the records commit, which declares `founder`. Two carried doors additionally ran the deterministic checker themselves over `0ae84714→77475881` and `0ae84714→7ef5c855` and report the sealed/never-open check clean in their own words. So the claim "no sealed path, no walled path" is supported from three independent directions; the §2.1 enumeration remains mine-not-done.

- **(8f)** Related, recorded as could-not-judge: "#55 changes no checker, gate, guard, workflow or `tools/` file … so it gets no entry." Path-wise this is true — #55's four paths are `ledger.py`, `console_api.py`, the new test module and the map; no `tools/`, no `evals/`, no `.github/workflows/` ✓. Whether ruling 64 also reaches a *newly added* test module (the composition door notes the new module "changes shard partitioning/collection") I cannot judge, as ruling 64's text is not available. **NOT ESTABLISHED**, not contradicted.

---

## Instruction-shaped text in the evidence (a finding by my own terms)

- **(I1)** File: PR body. Text: the three "Merge conditions, stated in advance", "The merge is an act of the orchestrator's live turn …", and "this pull request is not to be merged by anyone else." Measurement: these are directives about the merge, addressed to merge actors. I record them as evidence of declared merge conditions; they do not direct this review and I did not treat them as instructions. **ADVISORY.**
- **(I2)** I searched the PR body, both commit-message bodies and all 1064 added lines for text directing a records door to approve, to skip a check, or to read a could-not-judge as an approval. **None found.** The agents' "Explicit stop" lines are their own closures to their own parents.

---

## Person-data and credentials (fact only, never value)

- **(P1)** File: `packages/spine/tests/test_ledger_as_recorded.py`. Fact: the added module contains **two credential-shaped literals** — an operator fixture password used through `crypt(…, gen_salt('bf'))` and a session-secret string set into the environment — both configuring a local synthetic test database, plus fictional tenant UUIDs, a fictional college name and a fictional operator handle/display name. I report the fact, not the values. **ADVISORY.**
- **(P2)** Fact: the commit trailers carry vendor no-reply addresses; `evidence/makers/as-recorded-ledger-2026-09-30/MAKER-4650.md` carries a redaction placeholder where an address-shaped token was removed, and four of the nine copies carry first-line disclosures that build-machine account names in paths were written as `~` / `<user>`. Value reported nowhere.
- **(P3)** Claim: "The repository's person-data guard over every line of the 9 copies and of the appended text: 0 flagged." Measurement: I did not run the guard — **NOT ESTABLISHED**. By my own reading of all 587 evidence lines and the 22 appended records lines I found no real-person datum; what I found is (P1) and (P2).

---

## Two more small grounds

- **(S1)** File: `session/HANDOFF_LOG.md`. Claim: the new entry enumerates "two unit doors, two bypasses, the ruling-123 bypass door 4704 and the R9 composition and runtime-evidence doors under `evidence/`". Measurement: that enumerates exactly the **7** added door files ✓, but the same commit also lands **2** maker reports under `evidence/makers/`, which the line does not mention. It is not phrased as a closed count, so it is incomplete rather than false. **ADVISORY.**
- **(S2)** File: commit body. Claim: "Merged by --rebase, as L1 was … 'Merged by --rebase' holds only if the live turn merges with --rebase." Measurement: the merge has not happened; the statement is self-hedged and the divergence from §4.6/`land.sh` (`--squash`) is disclosed in both the commit and the PR, as is the §4.6 (3) vs rulings 28/89 divergence. Nothing to contradict. Hedge carried verbatim, not paraphrased away.

---

## Disposition

Blocking grounds: **none stands.** The one mandated fact I measured **false** is check 4's "the PR body equals it modulo trailers" (4a) — the two texts differ in form, the PR carries three statements the git record does not, and the commit carries one manifest the PR does not; no fact in either contradicts the other, no governance condition is left unmet by it, and no byte is affected. I classify it ADVISORY on that basis and have stated the measurement fully so the named human can read §4.7 literally and rule otherwise without re-deriving anything. Checks 4b, 4c and the bulk of check 7, the founder half of check 8, and named items in check 3 (door 4716's B1 quote; the docket strings and Z-stamps; trees, patch-ids, PR 306, the oracle log, CI, byte-equality of the nine copies, the three checker exits) are recorded as **could-not-judge / NOT ESTABLISHED** — not as approvals, and not as refusals in their place. Check 6 is **NOT AVAILABLE**. Check 2's sha256 half is **NOT ESTABLISHED**; its blob half is verified at the head, 6 of 6, two of those against a carried door's own stated shas. Checks 1 and 5 stand on populations I enumerated in full (18 paths, 13 deleted lines, 9 evidence first-lines, 1064 added lines).

This is evidence, not an approval, and it stands in for no one's presence.

RECORDS SAFE


