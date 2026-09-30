*Saved by the orchestrator from door 4716 (L6 second cut, pull request 312)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 8 of 8 in that transcript.*

# DOOR 4716 on pull request #312 (L6, second cut: r16 unit 33 and its ruling-147 mark)

I am Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined and cannot observe the effort that served.

I landed, pushed, merged, commented, reviewed and cured nothing, and spawned no agents. The harness refused none of my commands.

**Clock:** 13:44:08 IST at the start and 13:52:23 IST at the end (`date`).

## Basis

**The pins**
- **Head:** `f8b8bb871127176b9a8ab710c65276f32eaa9149`, tree `64009675`.
- **Product head:** `7173db44`.
- **The cut:** `274d9f34`, tree `99ac6fa2`.
- **Base:** `b18c0420`.
  - `ls-remote` reads `main` there.
  - Its tree is `d342bcf8`, #310's exactly: L5 landed the bytes I doored.
- **C:**
  - my read pin is `91fb93c4499b29301106e185ab21768e0c55ed0a`;
  - `a0f41846` (the copies' pin), `907453ea` (the design door's brief) and `6f66b5cf` (the mark maker's brief) are each ancestors of the remote records branch.
- **Read whole:** `REPORT-L6-r2.md`, maker 4724's `REPORT.md`, design door 4723's `REPORT.md`, PR-177, PR-178, and ruling 147 on `main`. I did not read `REPORT-L6.md` (the first cut's report); what changed from #311 is taken from r2's "What changed from #311" and PR-177.
- **Where I worked:** my own detached worktree `S/4716/wt`, made from W2's store at `f8b8bb87`. My scripts are `S/4716/scripts/*_l6.py`.

**The maker's report:** every figure I checked is true.

## 1. The carry is exact

- **Counts:**
  - `rev-list --count b18c0420..7173db44` = **4**;
  - `..f8b8bb87` = **5**, with 0 merges;
  - `f8b8bb87^` = `7173db44`.
- **The source chain:** `fe19e2b5..274d9f34` is exactly `f50ff788`, `173274fc`, `f3456576`, `274d9f34`.
  - Each carried commit (`dfe05135`, `5fbffeed`, `e0210994`, `7173db44`) has one `-x` line naming its source, with patch-id equal.
  - `f50ff788` (#85) and `173274fc` (#86) are ancestors of the remote stack ref `5d5a58eb`.
  - All four sources are ancestors of the remote `claude/gh-ledger-cutoff-draft-mark-4724` (`274d9f34`).
  - No carried copy is on either ref.
- **The two invariants:**
  - `git diff --quiet 274d9f34 7173db44 -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` gives rc=0;
  - `7173db44`→`f8b8bb87` gives rc=0.
- **What is absent:** of #87 onward plus the newer stack commits (73), none is carried. The only matches are `8e736a1b` and `5d5a58eb`: the orchestrator's cherry-picks of the mark onto the candidate (PR-178), patch-equal to the carried `e0210994` and `7173db44`.

## 2. The manifest and the copies

**The manifest:** unit 33's picks `f50ff788` and `173274fc`, plus the mark's `f3456576` and `274d9f34`.
- It gives **3 identical, 3 in all**; the map is unchanged by L6.
- Per-pick hunk mismatches: 0.
- All 3 message rows match.
- **The `web/` tree** is `b9aab38b` at `main`, and `089811ec` at the cut and the head.

**The copies**
- **Four are byte-equal to their sources at `a0f41846`:** `DOOR-4645.md`, `DOOR-4651.md`, `MAKER-HAND.md` and `DESIGN-DOOR-4723.md`.
- **`MAKER-4724.md`:** applying `copy-report.py`'s own rules (the account-name path forms to `~` and `-Users-<user>`) to its source reproduces the copy's body byte for byte. The source holds 3 occurrences, and the first line reads "*Landed copy: 3 occurrence(s)…*".
- **Scans over all 5:** 0 account-name, 0 co-founder, 0 refused addresses, 0 non-fictional lines, 0 digest-shape lines.

## 3. Quotations and the design door's independence

**Quotations**
- The message's 59 quoted spans are verbatim in the copies, the unredacted maker source, the rulings, PRESUMED_RULINGS at `a0f41846`, the r15 and web-173274fc records, or the carried messages.
- The other 2 are a regex artefact (the text between `"SAFE"` and `"None."`) and the self-quote "Merged by --rebase".

**Is ruling 147's "checked by a design door that did not build them" met? Yes, on the record.**
- Its report does not say in its own words that it built none of the change. The message says exactly that, plainly, and does not supply a sentence for it.
- **Its brief** (`briefs/ledger-cutoff-DESIGN-DOOR-4723.md`, committed at `907453ea`, on the remote) charges it: "You built none of what you judge — not the control (the Codex root, #85–#86), not the mark (maker 4724)."
- **PR-177 (3)** names it "A design door (4723), a different agent".
- **Its report separates itself from the builders:** "Red-first and the sabotage run are maker 4724's record. I did not reproduce them." The makers are the Codex root and 4724; the door is 4723.
- **The builders say so of themselves:** the root's account: "root authored this unit."; maker 4724 is named in both commit bodies.
- **Nothing in any report contradicts** the separation.
- Advisory A1: a design door should state it in its own words, as every unit door here does.

**Ruling 89 for the unit and the mark**
- The unit has two non-builder doors, each in its own words: door 4645, "This is an independent nonbuilder judgment… Root authored the product/witnesses."; door 4651, "I … authored neither product nor committed witnesses."
- The mark's non-builder reviews are design door 4723 and this door. I built none of L6.
- **For ruling 28's proviso on a CI-door could-not-judge, I am a second non-builder checker.**

## 4. Ruling 147's letter is met

- **The words.** `Ledger.tsx:363` reads `<p className="exportnote">DRAFT, not locked</p>`, character for character the ruling's "land marked 'DRAFT, not locked'". Line 356 is a code comment.
- **Rendered once.**
  - The witness at `Ledger.test.tsx:901–909` asserts `queryAllByText('DRAFT, not locked')` has length 1, is inside the form, and is not under `[aria-hidden="true"], [hidden]`.
  - The design door's probe found one mark in each of the four settled states.
- **Red first and sabotage**, from maker 4724's own logs (`S/4724/`):
  - base 42 passed (42);
  - red at `f3456576`: "1 failed | 42 passed (43)", `AssertionError: expected [] to have a length of 1 but got +0`;
  - green 43 passed (43);
  - σ (the mark deleted): the same failure;
  - restored 43 passed (43);
  - all web files: 11 files, 370 passed (370);
  - build: "✓ built in 406ms".
- **The design door's SAFE:** "SAFE", BLOCKING "None.", "Every token, size, colour and voice the control uses exists in the law. Nothing is minted."
- **The scope reading is disclosed** in the door's words ("this control, not Screen 4's locked grammar"; "(the control or the whole screen) cannot be determined from the ruling's text."), as PR-178 (5) asks.
- **The eight advisories** are carried as the founder's weekly strike items (PR-178 (2)).
- **`design/console/DESIGN.md` is byte-equal** at base and head.

## 5. The oracle question

- **The r15 oracle ran `173274fc`, not the cut:**
  - its log (line 1) reads "Exact source 173274fc…";
  - lines 15–16 carry the two standing waivers, and line 25 reads "== RESULT: GREEN ✅ ==";
  - the invocation result reads `source 173274fc…`, `exit 0`, finished `2026-09-28T18:51:12.410279+00:00`.
- **Outside `web/` the cut is that tree:** `git diff --quiet 173274fc 274d9f34 -- . ':(exclude)web'` gives **rc=0**. The only differing paths are `web/src/console/Ledger.test.tsx` and `web/src/console/Ledger.tsx`.
- **Vitest at the cut:**
  - maker 4724's run: 370 passed, and the build;
  - design door 4723's Ledger run: 43 of 43;
  - **this pull request's CI: "console witnesses (vitest)" `completed|success` on `f8b8bb87`**, the cut's web tree `089811ec`.

## 6. No register entry; ruling 123; holds and walls

**No register entry is owed.**
- The three paths are a console component, its witness and its stylesheet. No `tools/`, `evals/`, gate or workflow path changes.
- The mark is chrome, and the guards' own words exclude registering it:
  - `test_console_lexicon.py:453` fails "THE MAP CARRIES A WORD NO REGISTRY ADMITS";
  - `:780` fails "§11-A35 asks him to rule on a word that is no longer unmapped";
  - `test_console_panel_sentences.py:182` exempts `"Ledger.tsx"`.

**Ruling 123 does not apply:** `git diff --name-only fe19e2b5 274d9f34` gives three `web/` paths, and their intersection with the 14 bound names plus the contract is `[]`.

**Holds and walls**
- Held names in the product diff: 0.
- The 9 paths: none sealed, none walled, no `exchange/` or `design/` path.
- `CHECKER_CHANGES.md` and `CAPABILITY_LEDGER.md` are byte-equal.
- `archmap --check`: "byte-equal to regeneration", exit 0.
- `check_source()`: PASS, 14 files, 6 ids.
- **`test_console_design`:** I did not run it (my walls: no test suites). Design door 4723's run reads "`Ran 20 tests in 0.134s`" (OK), and the orchestrator reports 20 OK at `274d9f34`. CI's shards run it on this head.

## 7. `check_landing` and the basis

`python3 -B evals/check_landing.py --base b18c0420 --head f8b8bb87…` exited **0**:

```
check_landing: base b18c0420  head f8b8bb871127  5 commit(s)  9 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 5 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 1077 added line(s) in 9 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```

**The basis**
- It cites `founder 2026-09-30 · rulings 122 and 147 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), ruling 124 (the same file), rulings 89 64 (…)`.
- It names **landing door 4716** and **design door 4723** ("its report is carried in this records commit", which is true). It is lawful: ruling 147 is on `main`.
- The trailers parse as one paragraph.
- The first-made `01aa3620` (13:39:44) and the amended `f8b8bb87` (13:40:32) both have tree `64009675`. The push was at 13:40:39.
- The carry was 13:36:12–13:36:13, and the log line reads "13:37 IST".

**§4.7 (4):** the title equals the subject, and the PR body equals the message minus its subject and trailer paragraph plus one final newline.

**The log** keeps `main`'s bytes as a prefix (126,245 → 126,654).

## 8. The red intermediates: disclosed and true

- **#85:** the witness is committed before the product; its message says "Runtime is not yet performed…", and the root maker's selected run records the three failures quoted.
- **`f3456576`:** red by design, per maker 4724's log above, cured by `274d9f34`.
- No oracle ran at either. The rebase merge puts them on `main`, and the message says so.

## 9. CI on `f8b8bb87` (raw API, read at 13:52:13 IST)

| Run | State at my read |
|---|---|
| `the deterministic checker` (required) | `completed|success` |
| `console witnesses (vitest)` | `completed|success` |
| shards 1–6 | `in_progress` |
| `success-condition (the oracle)` (required) | not yet listed |
| `the door (libration-door)` | `in_progress`, no review posted |

- `gh pr view 312`: OPEN, MERGEABLE, BLOCKED.
- I did not wait.

## 10. Anything new: see A2 and A3

## BLOCKING

**None.**

## Advisory

- **A1. A design door should state its non-building in its own words, as unit doors do.**
  - Here the record (the brief at `907453ea`, PR-177 (3), distinct agent ids, and the door's own separation from the maker's runs) establishes it.
  - The message is honest that the report does not say it.
- **A2. Read the CI door and `success-condition` on #312 at merge time.**
  - A judging REFUSAL binds under ruling 28.
  - A could-not-judge is recorded, and its proviso is met by the unit doors, the design door and this door.
- **A3. The candidate now carries the mark under other shas** (`8e736a1b`, `5d5a58eb`), patch-equal to this landing's.
  - A future landing cut from the candidate must not carry them a second time.
  - The next maker's carry check should exclude them by patch-id.

## Could not verify

- **`test_console_design` and `test_console_lexicon` at the head:** not run by me (walls); the door's, the maker's and the orchestrator's runs are recorded, and CI runs them.
- **A browser render of the mark,** light theme and the empty default state. Neither the door nor I had one.
- **The CI door's verdict and `success-condition` on #312.**
- **Whether reused ids are one agent;** hold-close by paraphrase.

## Closure

- **The scratch worktree is removed.** `git -C W2 worktree remove S/4716/wt` returned rc 0 on a clean tree (0 porcelain lines), and `worktree list` shows 0 entries for `4716`.
- **Nothing of mine is on disk outside `S/4716/`.** I only read maker 4724's logs under `S/4724/`.
- I created no ref and pushed nothing.
- **Untouched:** the landing worktree, W2's tree and C.
- **Walls:** I opened no walled path and no vault path.

SAFE
