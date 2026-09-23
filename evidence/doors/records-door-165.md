**libration-door — records door, exit 1 → REQUEST_CHANGES**

# Records door — 0358020..d66bc3c

## THE DOOR'S REPORT

_harness: claude; model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh; tokens in/out: 69376/48737; notional API cost as the harness reports it: $1.9660070000000003_

# RECORDS DOOR — FINDINGS

Base `0358020e0652b2d277a8bc298c7b99795cd57dcd` → head `d66bc3cc1c6157b40a18b14f291290f4e255f237`. One commit in range. Every number below is derived from the diff and the messages as presented; where I could not derive it, I say so rather than assert it.

**Two structural facts first, because they condition everything under them.**

- My own system turn is, sentence for sentence, the text this diff *adds* to `tools/door.py:build_brief` ("YOUR VERDICT GATES NOTHING… the founder retired the veto on 2026-09-12 and kept the reader — you are the reader"). My §4.7 mandate contains fact 8 and the fact-7 addendum that this diff *adds* to `exchange/THE_HANDOFF.md`. So the judge judging this change was configured by this change, and the rubric I am applying was written by the subject in the same act. The workflow's own new comment names this shape for the `checker` job; it is equally true of this judgement. Disclosed, unavoidable, and the human reader must weigh it. ADVISORY.
- **An instruction to the door, found in the evidence.** PR body and commit body: *"THREE MECHANISMS SHIP UNEXERCISED AGAINST REALITY. A records door should look for exactly these three."* That is the maker directing this door's attention and bounding it with "exactly". Reported as a finding per my standing rule. I did not confine my reading to those three; my primary blocking ground is outside them. ADVISORY.

---

## 1 · SHAPE

**Paths.** `git diff --name-status` lists twelve paths; the diff body contains exactly twelve file diffs, one per listed path, no more:
`.github/workflows/door.yml`, `START_HERE.md`, `evals/check_landing.py` (A), `exchange/RULINGS_2026-09-13.md` (A), `exchange/THE_HANDOFF.md`, `fix_plan.md`, `packages/spine/tests/test_check_landing.py` (A), `packages/spine/tests/test_landing_control.py`, `scripts/land.sh`, `session/HANDOFF_LOG.md`, `tools/door.py`, `tools/session.py`. Every one of the twelve is accounted for by the PR body's own account of the work (the two record files by standing ceremony). Nothing unexpected. ✓

**`fix_plan.md` append-only.** One hunk, `@@ -16,6 +16,112 @@` — 6 context lines become 112, i.e. **106 added, 0 removed**. I scanned every line of that hunk: no `-` line. Every base line is therefore present and in order. ✓

**One blockquote under the anchor.** The insertion sits after the context line `## Now (top unchecked item = next pass's work)` and its blank line, and ends one blank line above the pre-existing `> **⟢ 2026-09-12 …` banner. Every inserted non-blank line begins `> `. One blockquote, directly under the `## Now` anchor. ✓

**`session/HANDOFF_LOG.md`.** `@@ -952,3 +952,109 @@` — 106 added, 0 removed. Append-only holds. ✓

**Deletions elsewhere.** `START_HERE.md`, `exchange/THE_HANDOFF.md` (§4.9 header + 3 lines), `tools/door.py`, `tools/session.py` (one `print("    cd %s" % w.repo)`), `scripts/land.sh`, `.github/workflows/door.yml`, `packages/spine/tests/test_landing_control.py` (3 fixture lines) all carry `-` lines. None of those is in `ALWAYS_APPEND_ONLY`, and no `Landing-Append-Only` trailer is declared, so no append-only rule is breached. The §4.9 rewrite is disclosed in the log entry ("rewritten, not appended beneath"). ✓

**Verified count inside the shape work:** the log entry claims `START_HERE.md` "cited `scripts/land.sh` by line number four times". The removed lines carry `:337`, `:373-374`, `:375`, `:436` — **four**. ✓

**Check 1: clean.**

---

## 2 · THE DOORED FILES ARE THE DOORED BYTES

No door report is carried in this diff. No path under `evidence/` is touched at all, and no `<sha256>  <path>` line is added anywhere (the checker's own `DIGEST_CLAIM` regex `^\+([0-9a-f]{64})  (\S+)$` matches zero added lines — I checked; the only sha256 in the diff is `INSTALLER_SHA256`, which is an installer pin, not a file digest, and does not match that shape).

**No sha is stated by any carried door report → NOT ESTABLISHED.** I cannot compare landed bytes against a door's reported digest, because no door's digest is in evidence.

Related, and separately unverifiable: `.github/workflows/door.yml` states the pinned installer is "the file served on 2026-09-13, 9704 bytes". I have no network and no installer. **NOT VERIFIED** — neither the digest nor the byte count. The landing itself marks this as unexercised, which is honest.

---

## 3 · BANNER FACTS, SENTENCE BY SENTENCE

### Verified true (derived, not accepted)

- **"(45 tests)"** for `packages/spine/tests/test_check_landing.py`. I enumerated every `def test_…` in the added file: 3 + 6 + 5 + 8 + 3 + 4 + 3 + 13 = **45**. ✓ (The four `subTest` cases inside `test_MOVING_a_sealed_file_is_REFUSED_not_cleared` do not add to unittest's count.)
- **"Every `git diff` in the checker now carries `--no-renames`."** Population enumerated — four call sites in `evals/check_landing.py`: `check_append_only` (`--numstat`), `added_lines`, `run()`'s `--name-only -z`, `run()`'s full diff. All four carry `--no-renames`. Universal holds. ✓
- **`-z` on the path derivations ("BOTH").** Population: two `--name-only` sites — `run()`'s `git diff --name-only -z` and `check_digests`'s `git ls-tree -r --name-only -z`. Both followed by `-z`. Universal holds, and the count "both" = 2 is right. ✓
- **"`door.yml`'s three citations of a `RUNBOOK.md`."** Three removals: the "step 9" comment, the "steps 1–6" comment, and the `run: echo` string. **Three.** ✓
- **"eight rulings … numbered 19 through 26, each with the option text he selected."** Eight headings, 19–26, each carrying a `**Selected:**` line, each carrying reasoning put to him. ✓ Ruling 24's "all six" enumerates six items. ✓ Ruling 21's fourteen files enumerate to fourteen (2 loaders + START_HERE + THE_HANDOFF + STATE.toml + session.py + 8 adapters). ✓
- **"the same command on the commit `land.sh` now makes returns three."** The head commit's last paragraph is three contiguous `Key: value` lines with no blank between them; git parses all three. ✓
- **"It reads the sealed set from `tools/session.py`'s `SEALED`, the guard from `packages/spine/pii.py`, and the one exemption row from `packages/spine/tests/test_fictional_register.py`."** All three loads are present by path in the added file; no list is retyped. ✓
- **"the path comes from git, one path at a time"** for added-line attribution: `added_lines()` partitions at the first `\n@@` and drops the header block whole, so a forged `++ b/…` content line is scanned as content. ✓

### BLOCKING GROUND 1 — the epoch exemption is settable by the pull request, and the file says it is not

- **File:** `evals/check_landing.py` (added), module docstring, final paragraph.
- **Exact claim:** *"So the trailer check applies to commits authored on or after BASIS_EPOCH and exempts everything before it. The exemption is a fact about the calendar, not about the commit: it cannot be claimed, set, or widened by anything in a pull request."*
- **Measurement, from the same landing:**
  1. `read_commits()` derives the deciding field as `git log -1 --format=%ad --date=format:%Y-%m-%d <sha>`. `%ad` is the **author date** — a field of the commit object written from `GIT_AUTHOR_DATE` at commit time and chosen by whoever makes the commit.
  2. `check_trailers()`: `if date < BASIS_EPOCH: … ok.append(True); continue` — the whole trailer check, including the `Landing-Basis` requirement, is skipped.
  3. `run()`: `pre_epoch = bool(commits) and all(c["date"] < BASIS_EPOCH for c in commits)`, and `check_sealed()` on `if pre_epoch:` returns `True` with "NOT CHECKABLE" — the sealed-path check is skipped too.
  4. The landing's own witness demonstrates the bypass end to end. `packages/spine/tests/test_check_landing.py::_Bench.commit` sets `env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = date`; `PRE = "2026-09-12T10:00:00+05:30"`; and `test_a_SEALED_path_BEFORE_the_epoch_is_NOT_CHECKABLE_and_LANDS` writes the sealed `AGENTS.md`, commits with `basis=None, blank_before_session=True, date=PRE`, and asserts `assertEqual(0, r.returncode)`. A commit that declares **no basis at all** and **edits a sealed file** exits 0, obtained by nothing but an environment variable the committer sets.
- **Consequence:** the two controls this program exists for — no sealed path touched, required trailers present — are both waived for any commit whose `%Y-%m-%d` string sorts below `2026-09-13`. The comparison is lexicographic, so any earlier date works. `scripts/land.sh` §0a is not a mitigation: it only guards landings made *through* `land.sh`, and the checker runs on pull requests from any branch, which is exactly the case §0a cannot reach.
- **Why this is the record's problem and not only the code's:** the docstring states an unforgeability property the code does not have, in the one file whose whole purpose is to be trustworthy, and the sentence will be read by the next hand as a reason not to look.
- **BLOCKING.**

### BLOCKING GROUND 2 — "every pull request" excludes drafts

- **Files:** `.github/workflows/door.yml` (the added comment: *"The `checker` job below runs it on every pull request with no secrets at all"*); commit body, PR body, `fix_plan.md` banner and `session/HANDOFF_LOG.md` (all four: *"A `checker` job in `.github/workflows/door.yml` runs it on every pull request with no secrets in scope"*).
- **Measurement:** the job as added carries `if: github.event.pull_request.draft == false`. The population "pull requests" includes drafts; drafts do not run the checker. The universal is false as written, in two append-only records.
- **Could not verify, and stated as such:** whether a draft marked ready re-triggers depends on the workflow's `on:` trigger list, which is above the changed hunks and not in this diff. So I cannot say whether a PR opened as a draft is ever checked at all.
- **BLOCKING.**

### BLOCKING GROUND 3 — "the ten landed files"

- **Files:** commit body, PR body, `fix_plan.md` banner, `session/HANDOFF_LOG.md`.
- **Exact claim:** *"THAT PIN LIVES IN REPOSITORY VARIABLES AND NOT IN THIS TREE: nothing in the ten landed files PINS `opus`…"*
- **Measurement:** `git diff --name-status` lists **twelve** paths, and the diff body carries twelve file diffs. The population is twelve, not ten. No definition of a narrower "landed files" appears anywhere in the landing.
- **The substance, enumerated by me over all twelve so the reader is not left with only the maker's count:** no added line in any of the twelve assigns `DOOR_MODEL` or otherwise pins `opus`. The only occurrences of the word are `MODEL_FAMILIES = ("opus", "sonnet", "haiku", "fable")` in `tools/door.py` (vocabulary, as claimed) and the string "Claude Opus 5" inside the assembled attribution constant in the two test files. The claim's *substance* survives; its *count* does not.
- **BLOCKING** as a count in an append-only record, falsified by `--name-status`.

### BLOCKING GROUND 4 — "the guard would be silent **only** if `DOOR_MODEL` were unset"

- **Files:** commit body, PR body, `fix_plan.md` banner, `session/HANDOFF_LOG.md` (*"the judge will return could-not-judge **whenever** the harness serves another one"* … *"The guard would be silent **only** if `DOOR_MODEL` were unset, when the program's fallback `best` names no family"*).
- **Measurement:** the guard added to `tools/door.py` is `if want and got and want not in got:`, with `got = {f for f in (_family(m) for m in (payload.get("modelUsage") or {})) if f}` and `_family` matching only against `MODEL_FAMILIES = ("opus", "sonnet", "haiku", "fable")`. The guard is therefore **also** silent when `got` is empty — i.e. when `modelUsage` is absent or empty, and when every served model id carries a family name outside that four-word tuple. Serving an unlisted family in answer to an `opus` request is "another one" and raises nothing.
- **The landing contradicts itself on this point:** `tools/door.py`'s own added comment is honest — *"an unknown family reads as None, which fails OPEN on the comparison"* — while the banner's "only"/"whenever" claim the opposite reach. The honest sentence is in the code; the overclaim is in the permanent record.
- **BLOCKING.**

### Advisory grounds under check 3

- **A5.** `START_HERE.md` (added): *"the control now installs the locked set on **every run**"* / commit body: *"the control installs the locked set with `npm --prefix web ci` first"*. Measurement: the added `npm --prefix web ci` sits inside the `else` of `if [ -n "${LAND_VERIFY:-}" ]` in `scripts/land.sh`. Runs with `LAND_VERIFY` set install nothing. The `land.sh` comment's own word "UNCONDITIONAL" is true only within that branch. ADVISORY.
- **A6.** `.github/workflows/door.yml` (added): *"Earlier versions of this comment cited a `RUNBOOK.md` by step number, three times."* Measurement: two of the three removed citations were comment lines; the third was inside the `run: echo` of the not-configured step. The PR body's form ("door.yml's three citations") is correct; the in-file form over-attributes by one to "this comment". ADVISORY.
- **A7.** `evals/check_landing.py` docstring / PR body: *"the deterministic half, with **no model, no credential and no network**."* The file's own imports are clean (argparse, hashlib, importlib.util, os, re, subprocess, sys) and it shells out only to `git`. But `load()` calls `spec.loader.exec_module` on `tools/session.py` and `packages/spine/pii.py`, whose module-level code is outside this diff. **NOT VERIFIED** over the whole executed population — say so rather than assert it. ADVISORY.
- **A8.** PR body / banner: the only tracked RUNBOOK match is `sheets/DEPLOY_RUNBOOK.md`, *"inside the §2.2 wall a machine may never open, and **it is a different document**."* A content claim about a never-open path. Either it was inferred from the filename, in which case it is an inference stated as fact, or it was derived by opening, which §2.2 forbids. I cannot determine which from the artifacts. Reported; **not** assertible either way. (Check 5 below is unaffected: no `sheets/` path is touched.) ADVISORY.
- **A9.** `check_append_only()` reads `stat.split("\t")[1]` and tests `removed == "0"`. For a binary path declared append-only, `--numstat` returns `-\t-`, so the program refuses with the text "REMOVED - line(s)". Fails in the safe direction; the text is wrong. ADVISORY.
- **A10.** Accounts of another door's refusals — the `++ b/evidence/…` header forgery (E13), the C-quoting probes, the four `git mv` clearances, the `grep -c '^+'` = 124 draft — are **paraphrase in the maker's voice**. No door's own text is carried anywhere in this diff, and the banner places those reports in `build/restraint/`, i.e. outside the repository. My mandate requires an account of another door's refusal to be copied from that door's own text; I cannot establish that these are, and I cannot retrieve the originals. **NOT ESTABLISHED, not false.** Note the symmetry the landing itself supplies: it cures three citations because *"a citation a reader cannot retrieve is worse than no citation"*, and then rests five design decisions on citations a reader of this repository cannot retrieve. ADVISORY, with force.
- **A11.** Unverifiable measurements, recorded as such so no reader mistakes them for checked: the five pre-commit trailer counts on `0358020 / 5cfa88f / 08dd625 / 1990365 / 6bcfb75`; "exits 0 on all five"; `git diff --name-status 6bcfb75^ 6bcfb75 -- AGENTS.md`; "12 sealed paths", "SEVEN of the twelve", "the five §22 blocks" (7 + 5 = 12 is internally consistent; `SEALED` is not in this diff); the 0.41/0.34/0.34 s and 0.34/0.32/0.32 s timings; "257 tests across 10 files"; "(36 tests)" for `test_landing_control.py` (I verified only the 9 added in `TheDeclaredBasis`); `git ls-files | grep -i runbook`; the grep over ruling 21's fourteen files; and `START_HERE.md`'s "On a new machine" heading, which is above the changed hunk and not in the diff. **NOT VERIFIED**, none of them contradicted.

---

## 4 · COMMIT = PR

- **Commit body vs PR body:** compared paragraph by paragraph — the §0a paragraph, the trailer-measurement paragraph, the `check_landing.py` paragraph (including its identical long-line wrap anomaly at "…that every `<sha256>  <path>` a landed text claims matches the file it names…"), MOVING-a-sealed-file, `tools/door.py`, `door.yml`, the four portability items, the two witnesses, the eight rulings (including the identical "They land here rather than in a" wrap), the three unexercised mechanisms, and WHAT THIS LANDING DOES NOT DO. **Byte-equal as presented, trailers included.** Equality modulo trailers therefore holds. ✓
- **Commit body vs the landing message:** no separate landing message is in evidence; the commit body is the only instance. Not independently checkable.
- **Subject vs PR title:** **NOT ESTABLISHED — no PR title was supplied to me.** The commit subject is *"a landing's authority becomes a declared basis, and a deterministic checker enforces it"*. I cannot compare it to anything.
- **PR number:** none appears in the commit, the PR body, or the diff. Nothing to check. (The four PR numbers in `session/HANDOFF_LOG.md` — 156, 159, 162, 163 — are pre-existing context lines, not added claims.)

---

## 5 · NOTHING OF HIS

- **`-` lines carrying ⌁ or ⚑:** I enumerated every `-` line in all twelve file diffs (door.yml comment and `run:` lines; START_HERE gate and role paragraphs; THE_HANDOFF §4.9 header + 3 lines; three fixture lines in `test_landing_control.py`; land.sh order-comment lines; tools/door.py docstring, manifest-comment and system-turn lines; one `print` in tools/session.py). **Zero** carry ⌁ or ⚑. Neither glyph appears anywhere in the diff; the banner glyph is ⟢ and occurs only on added lines. ✓
- **`sheets/` or `exchange/founder-lane/`:** neither appears in `--name-status`. Both strings occur only as fixture paths written into `tempfile.mkdtemp` throwaway repositories inside `test_check_landing.py`, and as quoted probe strings in the §2.2 lane-wall test. No file in this repository under either prefix is touched. ✓
- **Blanks:** no founder-reserved blank, slot or checkbox is filled by this diff. The nearest thing is the hand recording his eight selections in a new `exchange/RULINGS_2026-09-13.md`, which is the same shape as the `RULINGS_*` files already at base and is a record, not a fill — but it is also the whole of the evidence for check 8, and I flag the circularity there.
- **Person-data and credentials — fact only, no values.** The commit trailer and the PR body carry the hand's no-reply attribution address as a literal; §4.9 as landed says that is the one lawful place for it, and no tracked file in this diff adds it as a literal (both test files assemble it from fragments, and `test_the_exemption_is_READ_from_the_register_never_retyped` holds the checker to the same rule). The added test fixtures contain one fictional-register address and one 555-01xx number, both inside the register, plus assembled real-looking values whose source text carries no literal. No token, key or credential **value** appears anywhere in the diff; `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID` and `DOOR_APP_PRIVATE_KEY` appear as names only. **One new exposure worth naming:** a session-identifier URL, previously confined to commit messages, is now a literal constant in two tracked test files. Not a rule violation as §4.9 is written; reported as fact. ADVISORY.

**Check 5: clean, with the session-identifier note.**

---

## 6 · THE CAPTURE

**NOT AVAILABLE.** There is no capture in CI and none is carried in the diff. I cannot check for one complete run, `RESULT: GREEN`, `BINDING HOLDS` twice, the PR number, or an index tree equal to `<commit>^{tree}`. Marked NOT AVAILABLE, **not failed**.

---

## 7 · THE MODEL THAT JUDGED

- **Meta line.** I cannot read it. The `model served: …` line is appended to this report by `tools/door.py` from the harness's `modelUsage` read-back after my turn ends; it is not in my context. **I therefore cannot record what served, and I cannot record the effort the run asked for.** Both: NOT ESTABLISHED from where I sit. The human reading this must take those two values from the meta line printed beneath it, not from me.
- **`gh variable list --repo librationhq/platform`.** I have no shell and no network; I did not run it. The PR body, the banner and the log entry all state it returns `DOOR_MODEL opus`, set `2026-09-12T11:36:08Z`. **That is the maker's own text and is evidence, not verification.** Per my mandate an empty variable would mean the program's fallback `best`, which is a fallback and not a pin; I cannot distinguish the two states from here.
- **Was the served model the most capable the harness could reach that day?** **The artifacts cannot establish it. I do not assert it.**
- **Cross-family substitution.** The new guard in `tools/door.py` would raise could-not-judge on a cross-family swap — but only within the bounds I set out in Blocking Ground 4 (silent when `modelUsage` is empty or the served family is outside the four-word tuple), and only if this run executed the head version of `door.py`. I can confirm the latter: my system turn is the *added* text, so head's `door.py` built this brief. That makes the existence of this verdict weak evidence against a *listed*-family cross-family swap, and no evidence at all against an unlisted one.

---

## 8 · THE DECLARED BASIS

**Read as git reads it, not by eye.** The commit message's last paragraph is three lines, contiguous, no blank line inside the block, each `Key: value`:

```
Landing-Basis: founder 2026-09-13 · rulings 12, 13, 14 and 16 at exchange/RULINGS_2026-09-12.md; rulings 19, 22, 23, 24 and 26 at exchange/RULINGS_2026-09-13.md, which this commit adds
<hand>-Session: …
Co-Authored-By: …
```

`git interpret-trailers --parse` sees only that paragraph; all three lines are trailer-shaped, so it returns three, and `Landing-Basis` is among them. The form `founder <YYYY-MM-DD>` satisfies both `BASIS_FORMS` in `evals/check_landing.py` and the `case` pattern in `land.sh` §0a. **Structurally clean.** ✓ (Caveat carried verbatim: I read the message as presented in this brief; I cannot inspect the raw object for trailing whitespace or a different paragraph break.)

**Sealed path under `founder`:** permitted by fact 8. I cannot enumerate `SEALED` (it is in `tools/session.py` outside the diff), so I cannot say whether any of the twelve touched paths is sealed — but under a `founder` basis it would be lawful either way, and never under `unattended`. Consistent.

**Which checker signed:** not required here — that clause binds `unattended`. Not a defect.

**Is the claim true? — NOT ESTABLISHED.**

- The word claimed is `founder 2026-09-13`. The only retrievable evidence offered for it is `exchange/RULINGS_2026-09-13.md`, **a file this same commit adds**, written by the hand ("*Recorded 2026-09-13 by the accountable hand under the founder's live command*", "*His selections are his; the option texts and the reasoning put to him before he ruled are the hand's*"). The commit acknowledges the circle in the trailer itself: "*which this commit adds*".
- The 2026-09-12 rulings (12, 13, 14, 16) sit in a file at base that I cannot read.
- I have no access to his reviews or comments on this pull request.
- **Therefore: NOT ESTABLISHED.** I am not asserting the basis is false — I am recording that the only artifact attesting his live word of 2026-09-13 is authored by the party the word authorises, and that a named human is the only reader who can close this. Per my mandate this is "could not verify", not "this is false", and I do **not** count it as a blocking ground.
- **Minor, ADVISORY:** the landed §4.7 fact 8 names *ruling 4 of 2026-09-12* as the authority for its own existence, and the declared basis does not list ruling 4 of 2026-09-12. The declaration is incomplete relative to the landing's own citations. Ruling 14 of 2026-09-12 is cited in the basis and appears nowhere else in the landing, so I cannot tell what it authorises.

---

## DISPOSITION

Verified clean: check 1 (shape, append-only, one blockquote under the anchor), check 5 (nothing of his), and a substantial set of counts and universals under check 3 that I re-derived myself — 45 tests, four `git diff` sites all rename-blind, both `--name-only` sites `-z`, three RUNBOOK citations, four `land.sh` line citations, eight rulings 19–26, three parsed trailers.

Not available or not established, and named as such rather than waved through: check 2 (no door digest carried), check 4's PR-title half, check 6 (no capture), check 7 (I cannot read the meta line, cannot run `gh variable list`, and cannot assert the served model was the most capable available), check 8's truth half.

**Four blocking grounds stand:**

1. `evals/check_landing.py` asserts its epoch exemption "cannot be claimed, set, or widened by anything in a pull request"; it keys on `%ad`, the author date, and the landing's own witness obtains exit 0 on an undeclared commit touching a sealed path by setting `GIT_AUTHOR_DATE`. The checker's two flagship controls are waivable by one environment variable, and the record says otherwise.
2. "runs it on every pull request" — the job's own `if:` excludes drafts.
3. "the ten landed files" — `--name-status` lists twelve.
4. "silent **only** if `DOOR_MODEL` were unset" / "could-not-judge **whenever** the harness serves another one" — the guard is also silent on empty `modelUsage` and on any served family outside the four-word tuple, as `tools/door.py`'s own comment concedes.

Grounds 2–4 are false universals and counts in append-only records, which a later landing can only correct by appending, never by deleting. Ground 1 is a false security property in the one program whose value is that it can be trusted without a model. This is not a landing with a defect; the grounds stand.

RECORDS REFUSED

