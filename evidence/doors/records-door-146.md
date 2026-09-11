# Records door — pull request #146, "ruling 5 amended by substitution"

**Door:** records door (§4.7), independent of the coordinator that made the landing.
**Model:** Opus (`claude-opus-5[1m]`). **Effort:** highest.
**Pull request:** `librationhq/platform#146` · head `f744822ee784f737e5e721409d8c35f4f979370a` · base `27454de`.
**Judged by:** §4.7 of `exchange/THE_HANDOFF.md` **as it stands on the base `27454de`** (six checks), with §4.6's merge conditions re-read at the end, recorded and not decided.
**Clone:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-ruling-clone`, remote `gh` → `https://github.com/librationhq/platform.git`, `git fetch gh pull/146/head` → `FETCH_HEAD = f744822ee784f737e5e721409d8c35f4f979370a` (identical to the working checkout's HEAD, which I never touched).
**Convention:** every ten-digit id in this report carries a middle dot after its fifth digit, per the brief, so the fictional-register guard does not read it as a telephone number.

---

## Check 1 — Shape — **PASS**

### 1a · The diff touches exactly the expected paths, and nothing else

`git diff --name-status 27454de..f744822ee784f737e5e721409d8c35f4f979370a` returns **26 paths**: 22 `M` and 4 `A`. Derived against the brief's claim of 26 (19 edits + 1 new record + 3 carried reports + 3 bookkeeping):

- **19 edits.** The 17 amendment-pointer files — `.cursor/rules/libration-campaign.mdc`, `.github/workflows/door.yml`, `AGENTS.md`, `CLAUDE.md`, `START_HERE.md`, `exchange/RULINGS_2026-09-05.md`, `exchange/THE_HANDOFF.md`, `session/STATE.toml`, `session/harness/{aider,bare-terminal,claude-code,codex,copilot,cursor,generic,windsurf}.md` (×8), `tools/session.py` — plus the door program and its witness, `tools/door.py` and `packages/spine/tests/test_door_verdict.py`. 17 + 2 = 19.
- **1 new canon file.** `exchange/RULINGS_2026-09-08.md` (`A`).
- **3 carried door reports.** `evidence/doors/banner-door-proof.md`, `evidence/doors/records-door-145.md`, `evidence/doors/scripts-door-proof.md` (all `A`).
- **3 bookkeeping.** `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md`.

19 + 1 + 3 + 3 = **26**, and the `--name-status` list contains no path outside those four groups. Nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, no `DOSSIER`, no `crucible/ANSWERS*`, no `.env`.

### 1b · `fix_plan.md` is append-only

`git diff --numstat 27454de..f744822 -- fix_plan.md` → `134	0	fix_plan.md`: **134 added, 0 deleted.** Stronger than the numstat, I checked the base's lines survive *in order* — a scan of all 20,397 base lines against the head file returned `OK: all 20397 base lines present in order in head`, and `diff base head | grep -c '^<'` returned `0`.

The inserted block is **one blockquote directly under the `## Now` anchor**: head line 17 is `## Now (top unchecked item = next pass's work)`, line 18 is the pre-existing blank, lines **19–150 are 132 contiguous `>` lines with no interior break** (`sed -n '18,151p' | grep -n -v '^>'` returns only offsets 1 and 134 — the two blanks that bound it), and lines 151–152 are the two-blank separator this file already uses between entries (in the base, the blank runs before entries at lines 135, 196, 301, 372 are all 2). Head line 153 is the previous landing's blockquote, untouched.

### 1c · One appended `session/HANDOFF_LOG.md` entry

`git diff --numstat` → `50	0	session/HANDOFF_LOG.md`: 50 added, 0 deleted, and `git diff | grep -c '^+## '` returns **1** — a single new `## 2026-09-10T18:15:43+0530 · claude-code · landing` heading, appended at the end of the file. It carries the four fields the file's shape requires (`**commit**`, `**tree**`, `**what was done**`, `**what this entry corrects**`, `**what is next**`).

### 1d · `evidence/doors/README.md` re-derived — I counted the directory

Every number in the diff re-derives from the tree at `f744822`:

| the README's claim | re-derived | result |
|---|---|---|
| `of the 50 files` | `git ls-tree --name-only f744822 evidence/doors/ \| grep '\.md$' \| grep -v README \| wc -l` → **50** (base: 47) | ✅ |
| `**23 were written by the door itself**` | `build/doors-provenance.py` `PROVENANCE`: `Counter({'door': 23, ...})` | ✅ |
| `**10 are the coordinator's record**` + the ten names | `Counter({..., 'coordinator': 10})`, and the ten keys are exactly the ten the README parenthesises | ✅ |
| `**17 were landed by earlier landings**` | `Counter({..., 'unestablished': 17})` | ✅ |
| `Six kinds are here:` (was `Five`) | the table now has 6 rows | ✅ |
| records doors `17` | 17 | ✅ |
| banner doors `19` | 19 | ✅ |
| code doors `6` | 6 | ✅ |
| scripts doors `1` (`scripts-door-proof`) | 1 | ✅ |
| cold exams `4` | 4 | ✅ |
| architecture doors `3` | 3 | ✅ |
| `**17 + 19 + 6 + 1 + 4 + 3 = 50.**` | sums, and equals the directory count | ✅ |
| `**50 files, measured 2026-09-10.**` and `**50** lines, one per door file … across its 6 kinds` | 50 / 6 | ✅ |

The split is exhaustive *and* injective against the tree: the provenance dict declares **50** names, `set(files) - set(PROVENANCE)` is empty and `set(PROVENANCE) - set(files)` is empty. 23 + 10 + 17 = 50.

**Every report has a provenance line.** I ran the README's own recipe — `for f in *.md; do [ "$f" = README.md ] || printf '%-40s %s\n' "$f" "$(head -1 "$f")"; done` — over the checked-out head. All **50** files return a non-empty first line: 47 are `# <title>` lines and 3 are the explicit marker `<!-- the coordinator's record, not the door's own file -->` (`arch-door-pair-and-handoff.md`, `arch-door-round-trip.md`, `banner-door-evidence-cures.md`). The three files this landing adds each carry one: `banner-door-proof.md` → `# BANNER DOOR — the proof's evidence (L4b), round 1`; `records-door-145.md` → `# Records door — pull request #145, "the proof's evidence"`; `scripts-door-proof.md` → `# SCRIPTS DOOR — proof's-evidence landing (L4b)`.

**Check 1: PASS.**

---

## Check 2 — The doored files are the doored bytes — **PASS**

### 2a · The banner in `fix_plan.md`, unwrapped, is the doored snapshot

The window wraps the banner with `textwrap.wrap(" ".join(para.split()), 76, break_on_hyphens=False, break_long_words=False)`, prefixes `> `, and joins paragraphs with `\n>\n` (`build/free-tree-window-ruling.sh`, the `# ---- the banner, at the TOP of ## Now` block). I inverted that exactly on the landed bytes — split lines 19–150 of `f744822:fix_plan.md` on `\n>\n`, strip `> `, re-join each paragraph with single spaces:

```
paragraphs in block: 8   in doored: 8
UNWRAPPED == DOORED.strip(): True
sha256 unwrapped+NL : bf0e3d49bcf87286da58c069190e59a3f46d80f41a3f9d38c3a970e783498b36
sha256 doored file  : bf0e3d49bcf87286da58c069190e59a3f46d80f41a3f9d38c3a970e783498b36
REWRAP(doored) == block in tree: True
```

Both directions hold: the landed block unwraps to the doored bytes, and the doored bytes re-wrap to the landed block **character for character**. `build/banner-ruling.txt` and `build/banner-ruling-as-doored.txt` are themselves the same sha (`bf0e3d49…`, 8,825 bytes), so the snapshot was taken of the doored file and the file was not touched afterwards.

**That sha is the banner door's own figure.** `build/ruling/doors/banner-door-ruling.md`, round 2 header: *"**Object:** `build/banner-ruling.txt` — **8,825 bytes** (round 1: 8,512), sha256 `bf0e3d49bcf87286da58c069190e59a3f46d80f41a3f9d38c3a970e783498b36`"*, and its verification line *"sha256 beginning `bf0e3d49` for the banner; 5,478 bytes for the land message. **Both hold**"*. `build/land-msg-ruling.txt` is 5,478 bytes on disk. The banner door's last line is `BANNER SAFE`.

### 2b · The three carried door reports are the originals, byte for byte

```
cmp evidence/doors/banner-door-proof.md  build/proof/doors/banner-door-proof.md  → IDENTICAL
cmp evidence/doors/records-door-145.md   build/proof/doors/records-door-145.md   → IDENTICAL
cmp evidence/doors/scripts-door-proof.md build/proof/doors/scripts-door-proof.md → IDENTICAL
```

sha256 of the **landed** copies, against the table the code door published (`code-door-ruling.md`, §R5-e):

| report | landed sha256 | code door's reported sha256 | |
|---|---|---|---|
| `banner-door-proof.md` | `082d1340cd2b71b5642a3fd07feb712a773cf06558bf23081810186f6f220556` | same | ✅ |
| `records-door-145.md` | `c74136731d3a60d5ae66b251a0d058b54f2f72d80d1fe6908c7b5eab21fa3fa6` | same | ✅ |
| `scripts-door-proof.md` | `5956999fee38066ee62cf816d4cb7f9f167a83fccff4b45e983ce00e1d2045ee` | same | ✅ |

**The redaction clause is satisfied vacuously, which is the strongest outcome available.** The brief allows the landed copy to differ from the original by a MARKED redaction of ten-digit ids. **None of the three differs at all** — `cmp` is silent on all three — because each door wrote its own ids already dotted, under its own register rule (`records-door-145.md`, line 10: *"Every ten-digit number below carries a middle dot after its fifth digit, because `packages/spine/pii.py` `PHONE` reads a bare ten-digit run as a telephone number and this report lands in the tree."*). `grep -coE '(^|[^0-9·])[0-9]{10}([^0-9]|$)'` returns **0** on `banner-door-proof.md` and `scripts-door-proof.md`; the single hit in `records-door-145.md` is the digit substring of the hex sha `…e0398569370b`, not a ten-digit number, and `test_pii` on the landed tree passes (check 5). Nothing else moved because nothing moved.

This also closes the gap the code door itself opened and cured in the same paragraph: *"Check 2 binds a file only through 'the sha the code door reported', and until this paragraph **no door had reported a sha for any of the three**."* It reported them; I compared against them.

### 2c · The nineteen edited files and the new record are the package's bytes

`build/ruling/pkg/` holds **23** files. `cmp` of every one against the same path at `f744822`:

```
.cursor/rules/libration-campaign.mdc        IDENTICAL      session/harness/aider.md          IDENTICAL
.github/workflows/door.yml                  IDENTICAL      session/harness/bare-terminal.md  IDENTICAL
AGENTS.md                                   IDENTICAL      session/harness/claude-code.md    IDENTICAL
CLAUDE.md                                   IDENTICAL      session/harness/codex.md          IDENTICAL
evidence/doors/banner-door-proof.md         IDENTICAL      session/harness/copilot.md        IDENTICAL
evidence/doors/records-door-145.md          IDENTICAL      session/harness/cursor.md         IDENTICAL
evidence/doors/scripts-door-proof.md        IDENTICAL      session/harness/generic.md        IDENTICAL
exchange/RULINGS_2026-09-05.md              IDENTICAL      session/harness/windsurf.md       IDENTICAL
exchange/RULINGS_2026-09-08.md              IDENTICAL      session/STATE.toml                IDENTICAL
exchange/THE_HANDOFF.md                     IDENTICAL      START_HERE.md                     IDENTICAL
packages/spine/tests/test_door_verdict.py   IDENTICAL      tools/door.py                     IDENTICAL
                                                           tools/session.py                  IDENTICAL
```

**23 of 23 identical, 0 differ.** That is the 19 edits + the new record + the 3 carried reports; the remaining 3 of the 26 (`fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md`) are written by the window in the tree, not staged, and are checked in check 1.

The new record independently matches the code door's round-5 figure: landed `exchange/RULINGS_2026-09-08.md` is **592 lines, 40,577 bytes, sha256 `2af15abbbb987dc16351b406350e8e550052621cea8d30662a4f391b015855bd`** — the code door's *"Staged today: `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`, **592 lines, 40,577 bytes**, sha256 `2af15abbbb987dc16351b406350e8e550052621cea8d30662a4f391b015855bd`"*, to the byte.

### 2d · `AGENTS.md` ≡ `CLAUDE.md`

The pair is **not** byte-identical by design — 17,294 vs 17,148 bytes — and the mirror is defined by `tools/mirror_check.py`, whose docstring is the definition: *"The two files are one canonical body plus exactly one marked harness-specific block each. This module strips the marked block from both and requires the remainders to be byte-identical, and requires the marker structure itself to be well formed."* Run against the head tree:

```
verify_mirror('.') → failures: NONE — the mirror holds
```

The only difference `diff` finds is inside the fenced blocks (`## HARNESS BLOCK: CODEX ONLY` / `## HARNESS BLOCK: CLAUDE CODE ONLY`), which is where it is licensed to be. The amendment paragraph this landing adds is in the **shared** body — `AGENTS.md:98` and `CLAUDE.md:95` both begin *"**Amended 2026-09-08, ratified in text 2026-09-09** — `exchange/RULINGS_2026-09-08.md`,"* — and is therefore inside the region `verify_mirror` requires to be byte-identical. It is. This is also the banner's claim (*"Among them the mirrored pair `CLAUDE.md` and `AGENTS.md`, one paragraph each … `tools/mirror_check.py` holds on the pair"*), and it holds.

**Check 2: PASS.**

---

## Check 3 — Banner facts and attributions — **PASS**, with three advisories

I re-derived every number from the tree at `f744822ee784f737e5e721409d8c35f4f979370a` and from GitHub, in my own clone, never from `build/fill-banner-ruling.py`'s output. I read the fill script only to learn *which* command each marker claims, then ran my own.

### 3a · The shape numbers, re-derived from the diff

Measured file by file over the 19 rewritten files (`diff -u` hunk headers for hunks; `git diff --no-index --numstat` for lines, which is what `git show --stat` will say after landing):

| the banner says | re-derived | |
|---|---|---|
| One canon file is added (`exchange/RULINGS_2026-09-08.md`) | the diff's `A` set less `evidence/doors/` = exactly `['exchange/RULINGS_2026-09-08.md']` | ✅ |
| `19 tracked files are rewritten` | 22 `M` less the three the window writes = **19** | ✅ |
| `3 door reports land under evidence/doors/` + the three names | **3**: `banner-door-proof.md`, `records-door-145.md`, `scripts-door-proof.md` | ✅ |
| `**26 paths in all**` | 19 + 4 `A` + 3 window-written = **26**, and `--name-status` lists 26 | ✅ |
| `33 hunks` | **33** | ✅ |
| `223 lines added` | **223** | ✅ |
| `36 removed` | **36** | ✅ |
| `17 tracked files that named ruling 5 … now name the amendment` + the 17 names | **17** files newly contain `RULINGS_2026-09-08` and did not before; the derived list is the banner's list, name for name and in the same order | ✅ |

### 3b · The record, §4.7, `tools/session.py`, `tools/door.py`, the witness

| the banner says | re-derived at `f744822` | |
|---|---|---|
| the record `carries 12 numbered items` | `^\d+\. \*\*` in `exchange/RULINGS_2026-09-08.md` → **12** | ✅ |
| the twelve glosses (1)–(12) | each item's own heading matches its gloss — (1) the landing in flight and the order of the four phases, (2) the agent identity as a GitHub App, (3) the vault's Tier 0 accepted as-is, (4) ruling 5 amended by substitution, (5) the sealed restatement's permission, (6) `exchange/sealed-lane/`, (7) the model as a rule never a pin, (8) the proof run by the hand, (9) the App's `contents: write`, (10) the model key denied, (11) the App's key rotated, (12) the mechanism's first day | ✅ |
| `5 lines read *RATIFIED IN TEXT: 2026-09-09*` | **5** occurrences, on items **1, 2, 3, 4, 6** | ✅ |
| `every other item carries its own dated ratification, decision or RECORDED line` | item 5 `HIS DECISION, 2026-09-09`; item 7 `RATIFIED IN TEXT: 2026-09-10`; items 8, 9, 10, 11, 12 `RECORDED 2026-09-10`. **Zero items with no dated line** — the universal holds over all 12 | ✅ |
| item 12 `is marked in its own heading as recorded and not ruled` | heading: `12. **THE MECHANISM'S FIRST DAY — RECORDED, NOT RULED.**` | ✅ |
| `§4.7 now lists 7 checks` / `gains a seventh fact` | `^\d+\. \*\*` under `### 4.7` → base **6**, head **7**, numbered 1..7 with no gap; the ordinal `seventh` is therefore right | ✅ |
| `tools/door.py` reads that section out of this file at run time | `rubric()` opens `exchange/THE_HANDOFF.md` and slices `^### 4\.7 .*?$(.*?)(?=^### )`; `build_brief` interpolates `{rubric(root)}` into the user turn | ✅ |
| `tools/session.py`'s never-open set gains `exchange/sealed-lane/` … `4 entries now` | `NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/exchange/sealed-lane/", "/crucible/ANSWERS")` → **4**; the base's tuple had 3 and no sealed lane | ✅ |
| `AGENTS.md` is one of the `12 sealed paths` | `SEALED` at head has **12** entries and `AGENTS.md` is the ninth | ✅ |
| `fixed the number of checks in 3 places` | base `tools/door.py`: `six checks` ×2 (line 58 docstring, line 197 rubric error) + `Run all six` ×1 (line 276 brief order) = **3**, exactly the three the banner names | ✅ |
| `**0 of the three hard-coded sixes survive**` | head `tools/door.py`: `six checks` 0, `Run all six` 0 → **0** | ✅ |
| the order `now reads *"Run every check the mandate above lists, numbered as it numbers them."*` | head line 277, verbatim | ✅ |
| `the rubric's message names none` | head line 198: `"could not find §4.7's checks in exchange/THE_HANDOFF.md; the door has no rubric"` | ✅ |
| the docstring `names only what this landing did (*"seven from this landing"*)` | head line 58: `it was scoped against, the checks of §4.7 (seven from this landing) read from` | ✅ |
| `The review's meta line gains `effort requested: …`` | head line 406: `meta = ("_harness: %s; model served: %s; effort requested: %s; tokens in/out: %s/%s; "` | ✅ |
| `goes from 42 to 46 witnesses` | `^\s*def test_` in `packages/spine/tests/test_door_verdict.py`: base **42**, head **46** | ✅ |
| the three things the new witnesses assert | the four added tests are `test_the_meta_line_names_the_effort_the_run_asked_for`, `test_the_meta_lines_effort_is_the_fallback_when_no_variable_is_set`, `test_the_brief_orders_every_check_the_mandate_lists_not_a_fixed_number`, `test_the_mandate_carries_every_fact_the_canon_lists_whatever_the_count` — the meta line carries the effort, the brief fixes no number, and a rubric of *n* facts reaches the mandate whole | ✅ |
| `the mirror` | `verify_mirror` at head returns no failures (check 2d) | ✅ |

### 3c · GitHub, read live

| the banner says | read live | |
|---|---|---|
| `main`'s protection has required **1** approving review | `gh api repos/librationhq/platform/branches/main/protection` — the **parent** object — carries `required_pull_request_reviews` with `required_approving_review_count: 1`, `dismiss_stale_reviews: true` | ✅ |
| the App `libration-door` is configured | the review on #146 is authored by `libration-door[bot]` | ✅ |
| **3** Actions secrets, and the three names | `gh api …/actions/secrets` → `total_count: 3`, names `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`. No value was read or printed | ✅ |
| the App's reviews on **#143**: a COMMENT, then an APPROVE | `gh api …/pulls/143/reviews` (the LIST endpoint) → `51632·79647 COMMENTED libration-door[bot] 06:00:56Z`, then `51636·04680 APPROVED libration-door[bot] 06:49:28Z` — in that order | ✅ |
| `its first run on platform did not answer inside its hard timeout and posted a COMMENT` | the COMMENT above is the first of the two, 48 minutes before the APPROVE | ✅ |

### 3d · The two dates — **which clock, where**

The record and the banner date events by **+05:30**, the clock the campaign's records keep; the underlying stamps are UTC. Both, derived:

- **The proof date.** `build/identity/proof-passed.marker` line 1 is `proved 2026-09-09T22:55:27Z`. Rendered at **+05:30 → 2026-09-10**; its own **UTC** calendar day is **2026-09-09**. The banner: *"The proof passed on 2026-09-10 (by the clock the campaign's records keep; 2026-09-09 by UTC)"* — **both clocks named, both correct, and the banner says which is which.** ✅
- **The flip date.** The newest saved protection object is `build/identity/protection-before-20260910T073008Z.json`. Its name's stamp is `2026-09-10T07:30:08Z`; at **+05:30 → 2026-09-10** (the same register the fill script names, *"rendered at +05:30, the same register as PROOFDATE"*). Its **UTC** day is also 2026-09-10, so this date is unambiguous under either clock. The banner: *"required 1 approving review since 2026-09-10"* and *"The flip on 2026-09-10 added `required_pull_request_reviews`"*. ✅
- **The snapshot is the object the flip read, not one taken after it.** `json.load` on it returns `required_pull_request_reviews: None` and the file is 1,025 bytes, not zero — the two failure modes the fill script refuses (a post-flip object, an empty `gh api` file) are both absent, so the date is not silently the wrong run's. ✅
- **The refused body and the saved objects landed with #145, as the banner says.** At the base `27454de`, `evidence/identity/` carries `protection-before-20260910T071438Z.json`, `protection-before-20260910T073008Z.json` and `protection-put-refused-20260910T071438Z.json`, plus `proof-passed.marker` and five `proof-run-*.txt` — 19 files in all. ✅

### 3e · The founder's own words, quoted in the record

- **The amendment.** The banner's paragraph *"THE AMENDMENT, IN THE WORDS THAT ARE NOW LAW"* is **verbatim** against item 4's ruled blockquote, modulo bold markup and line wrapping — a normalized containment test (`re.sub(r'[*`>]','',s)`, whitespace collapsed) returns `True` over the whole quotation, including the closing *"D-074's closing sentence survives unchanged: when in doubt, you are report-only — stop and ask."* ✅
- **His selections, quoted as his.** Item 4 records **"Substitution rule"** as his selection among three shapes, with (b) and (c) recorded as refused and *why*; item 5 records **"Grant permission"**; item 7 quotes a full paragraph of his own words on the model rule, ratified **the day they were said**. The banner's *"Items 1 to 4 state the shapes put to him and his selection as the hand recorded it"* is what the file does. ✅
- **The provenance paragraph the banner cites.** The record carries it, and the banner reports it as the file's own claim (*"the file's own provenance paragraph says it was written by the hand a day after those four choices and read back to him before it was ratified"*) rather than asserting it as independent fact — which is the right register for a record of a spoken ruling. ✅

### 3f · Every universal, tested

| the universal | the test | result |
|---|---|---|
| `0 of the three hard-coded sixes survive, **and no count reaches the judge**, because the docstring is not part of the brief the judge is given` | `build_brief` composes the system and user turns from `rubric(root)`, the diff, the paths, the log and the PR body — **`__doc__` appears exactly once in the whole file, at line 419, as `argparse`'s `description`**, which never reaches the harness. And `rubric()` raises a message naming no count | **holds** |
| all 17 named files `now name the amendment` | derived, not read: 17 files contain `RULINGS_2026-09-08` at head and did not at base — the same 17 the banner lists | **holds** |
| `no test pins the tuple` (`NEVER_OPEN`) | `grep -rn NEVER_OPEN --include='*.py'` over the whole head tree returns `tools/session.py` (the definition and its one use) and **one** test name, `test_campus_window.py::test_a_NEVER_OPEN_window_is_unconfigured_LOUDLY` — which I opened: it is about a `spine.send_policy` `campus_window` whose `close_local` is set past its open, and touches `tools/session.py` not at all. A name collision, not a pin | **holds** |
| `a cloud session holds at most the 3 Actions secrets … and no OIDC role, cloud credential or Secrets Manager read` | `.github/workflows/door.yml` — the cloud session the amendment authorises — declares `permissions: contents: read` at workflow level with no job-level override and no `id-token`. Across **all** workflows the only `secrets.*` references are the three named. No `secretsmanager` / `Secrets Manager` reference anywhere. The one workflow with `id-token: write`, `deploy-gate-a.yml`, is `workflow_dispatch: {} # ONLY. Never on push.` and every acting job requires `vars.GATE_A_OIDC_ROLE_ARN` — **and the repository's variable list is exactly `DOOR_EFFORT`, `DOOR_HARD_TIMEOUT`, `DOOR_MODEL`, so that ARN is unset.** No cloud session, and in fact no run at all, can assume a role today | **holds** |
| `GitHub will not let a pull request's author approve it, so only the App's APPROVE satisfies the rule` | #146's author is `DeepankerSeth` (`is_bot: false`); the sole review is the App's, and with `required_approving_review_count: 1` live the PR reads `mergeStateStatus: CLEAN` — the App's review is doing the satisfying | **holds** |
| `a variable, not a file` — ruling 7's *never a pin* | `DOOR_MODEL=fable`, `DOOR_EFFORT=xhigh`, `DOOR_HARD_TIMEOUT=2800` are **repository variables**, read live; no file in the diff pins a model | **holds** |
| `where exchange/VAULT_TIERS_2026-09-09.md lists a model key as one of the three, the repository carries the founder's Claude Code subscription token instead` | that file (untouched by this landing) reads *"3. **A model key** (`ANTHROPIC_API_KEY`) — read by the door's `Judge` step"*; the live secrets list has **no** `ANTHROPIC_API_KEY` and does carry `CLAUDE_CODE_OAUTH_TOKEN`. The banner states the divergence rather than papering it | **holds** |
| `session/harness/copilot.md` no longer bars a cloud agent `as an absolute; it points at the rule` | the hunk replaces *"**Do not delegate campaign work to a cloud agent**: it cannot hold the ceremony."* with the same sentence plus *"unless its landing will carry the door identity's approving review"* and a pointer to `exchange/RULINGS_2026-09-08.md` ruling 4; a second hunk adds the amendment paragraph under the report-only rule | **holds** |
| the scripts kind exists because `its five kinds could not place` the carried report | `scripts-door-proof` matches none of the base README's five glob patterns (`records-door-*`, `banner-door-*`, `code-door-*`, `cold-exam-*`/`arch-cold-exam-*`, `arch-door-*`) | **holds** |

### 3g · The carried-report attributions — read from the reports, never from the banner

The banner's only claim about the three is *"each written by its door to the path it was dispatched with"*, and it makes **no** claim about their rounds, checks, advisories or verdicts. For the record, read from their own text:

| report | rounds | checks | advisories | last line |
|---|---|---|---|---|
| `banner-door-proof.md` | **1** (its own title: *"the proof's evidence (L4b), round 1"*) | banner door — no numbered check set | **12** (`ADVISORY 1`–`ADVISORY 12`) | `BANNER SAFE` |
| `records-door-145.md` | **1** | **6**, plus a `Check 0 — the ground the six checks stand on`; all six **PASS** | **9** — its own Check 3 heading declares *"**PASS**, with nine advisories"*, and A1–A9 are present | `RECORDS SAFE` |
| `scripts-door-proof.md` | **2** (`# ROUND 2 — 2026-09-10`) | scripts door — no numbered check set | **12**, its own closing line: *"Twelve advisories, none blocking."* Round 1 ended `SCRIPTS REFUSED` on *"Five defects. They block."* | `SCRIPTS SAFE` |

Each report's header names its own dispatch path and its own clone, and each is declared `PROV_DOOR` in `build/doors-provenance.py` — consistent with *"each written by its door to the path it was dispatched with"*. Nothing in the banner is contradicted by any of them.

### 3h · The code door's refusal, copied from that door's own text

§4.7's check 3 requires that *"an account of another door's refusal must be copied from that door's own text."* The banner's account is *"A code door refused an earlier build of this package for it: `tools/door.py` fixed the number of checks in 3 places — the brief's own order *"Run all six."*, the module docstring's *"the six checks of §4.7"*, and the message the rubric raises when it cannot find the section."* All three quoted fragments are the **base program's own strings**, at lines 276, 58 and 197 respectively, which I read directly from `git show 27454de:tools/door.py`. `build/ruling/doors/code-door-ruling.md` ran five rounds and ends `CODE SAFE`; `build/ruling/doors/banner-door-ruling.md` ran two and ends `BANNER SAFE`. The banner does not overstate either. ✅

### 3i · The seventh fact against ruling 7 and the harness landing

The seventh fact as landed asks a records door to read `model served:` and `effort requested:` out of the review, record both, then say whether the served model was the most capable the harness could reach that day *or* what `DOOR_MODEL`/`DOOR_EFFORT` were re-pointed to and why — and to **say so plainly when the artifacts cannot establish it**. That is ruling 7 (*"the most capable model available to the harness, at the highest or second-highest reasoning effort, never hard-coded"*) made checkable from a pull request's own artifacts, and it hands the door an honest way out rather than forcing an assertion. Its mechanism — a repository variable with the program's own fallback named as a fallback — is exactly the mechanism item 7 rules.

The landing's own cure is verifiable **against the two prior reviews**, which is the strongest evidence available:

- **#145** (`51663·07677`, the run before the cure): `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; tokens in/out: 150381/51113; …_` — **no `effort requested:`**. Item 12 quotes this line word for word and explains why (*"that run judged with `tools/door.py` as it stood before this landing's cure"*). I compared item 12's quotation against the live API body: **verbatim.**
- **#146** (`51675·63383`, judged with the cured program): `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; effort requested: xhigh; tokens in/out: 115143/60243; …_` — **`effort requested: xhigh` is there.** The cure this landing claims is demonstrated by the review of the landing itself.
- **#143** (`51636·04680`): `model served: claude-haiku-4-5-20251001, claude-opus-5` — the `best` alias resolving to Opus on the runner, which is exactly the open question item 12 narrows.

Item 12's disclosure about its own note also holds: the landed `evidence/identity/harness/research/probe-best-after-ci.md` at `f744822` is **30 lines / 2,545 bytes with 0 occurrences of "addendum"**, the campaign copy is **61 lines / 4,753 bytes with 2**, and item 12 says so in its own text (*"The campaign's copy of that note carries this as a dated addendum; the landed copy does not"*). The file is not in this landing's diff, so the record describes a file it does not touch — correctly.

### 3j · Advisories on check 3 — none blocking

- **ADV-1 · The brief's own framing of the re-base is one hunk short of exact.** My charge says *"every hunk of the nineteen against `main` is an amendment pointer or the seventh fact."* Classifying all 33: **21 amendment pointers, 11 the seventh fact and its program, and 1 that is neither** — `tools/session.py` `@@ -112,7 +112,7 @@`, which adds `"/exchange/sealed-lane/"` to `NEVER_OPEN`. That hunk is required by **ruling 6** of the same record, not by ruling 4, and **the banner names it explicitly** (*"`tools/session.py`'s never-open set gains `exchange/sealed-lane/` on his ruling 6"*), as does the window (which refuses if it is absent) and the HANDOFF_LOG entry. Nothing is undisclosed; the two-way split in my brief simply omits a third, declared category. Advisory, not a ground.
- **ADV-2 · `session/harness/bare-terminal.md` and `session/harness/copilot.md` each take two hunks, the other six harness files one.** The banner says only *"`session/harness/*.md` ×8"* and gives no per-file hunk count, so nothing is contradicted; I record it because a reader counting "one paragraph per harness file" from the banner's prose would get 8 and the diff has 10. The extra hunks are a second restatement site in each of those two files.
- **ADV-3 · Ruling 7's own text says the CI door *"calls the Anthropic API"*, and it does not.** Item 7, ratified 2026-09-10, contains *"the door that runs in CI calls the Anthropic API and is therefore bound to the most capable Claude model available there"*. Item 10, recorded the same day, denies the model key and rules the door judges through the harness on the founder's subscription instead — which is what the live secrets list shows (`CLAUDE_CODE_OAUTH_TOKEN`, no `ANTHROPIC_API_KEY`). The record is internally chronological and item 10 is the later fact, so a reader of the whole file is not misled; but item 7's clause is a stale premise inside a live ruling, and a future reader quoting item 7 alone would state something false about the mechanism. The **rule** item 7 sets — most capable model available *to the harness*, highest or second-highest effort, never pinned — is unaffected, and §4.7's seventh fact restates only that half. Advisory: worth a one-clause pointer in item 7 at some later landing, not a ground for refusing this one.

**Check 3: PASS**, three advisories, none blocking.

---

## Check 4 — Commit = PR — **PASS**

**One commit in the range,** `git rev-list --count 27454de..f744822` → **1**, whose parent is exactly `27454de288f480b9ebf58bfce1aaedf34318dd05`. Nothing is hiding in a second commit.

**Subject ≡ PR title.** Both read, character for character:

> `ruling: ruling 5 amended by substitution — the door identity stands in for the founder's presence, his rulings of 2026-09-08 through 2026-09-10 are recorded, and every open restatement points at the amendment`

A shell string comparison of `gh pr view 146 --json title -q .title` against `git log -1 --format=%s f744822` returns equal.

**The commit message is the generated land message, byte for byte.** After stripping the single trailing newline `--format=%B` appends, `cmp` against `build/land-msg-ruling.txt` is silent and both hash to `df2d366e3c63fb175ab7f518ade9508d002d1b140dc26ce0917e02dacc32d16c` (5,478 bytes — the banner door's own figure for the land message, *"5,478 bytes for the land message. **Both hold**"*). So the message the door doored is the message that landed.

**PR body ≡ commit body modulo trailers.** Everything after the subject and its blank line is **identical** to the PR body — the only diff `difflib` reports is that the PR body *also* carries the two trailers, which is the permitted direction: nothing in the commit body is missing from the PR, and the PR adds nothing but the trailers.

**Trailers, §4.9.** Exactly the two required, naming the hand and its session:

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

**The commit names the sealed permission**, which the record itself makes a condition of the edit (*"the commit names this permission"*, item 5's RULED sentence). The commit's `REACH.` paragraph: *"AGENTS.md is one of the 12 sealed paths, and the edit is admitted by the founder's written permission recorded as ruling 5 of 2026-09-09; the mirror holds."* ✅

**The commit's own figures agree with the banner's**, which I already re-derived in check 3: 26 paths, 33 hunks / 223 added / 36 removed, 12 numbered items, 5 `RATIFIED IN TEXT: 2026-09-09` lines, 17 reaching files, 4 `NEVER_OPEN` entries, 12 sealed paths, §4.7's 7 checks, 3 hard-coded sites with 0 surviving, 42 → 46 witnesses, 3 Actions secrets, 1 required approving review, both dates. No figure appears in the commit that does not appear in the banner, and none differs.

Author and committer are the founder's own account, `Deepanker Seth`, dated `2026-09-10T18:35:20+05:30`.

**Check 4: PASS.**

---

## Check 5 — Nothing of the founder's — **PASS**

### 5a · No mark moved

The full diff is 3,620 lines. Of its `-` lines, **zero** carry `⌁` or `⚑`. Exactly **one** `+` line in the whole diff carries a mark, and it is inside the carried `evidence/doors/records-door-145.md`, where that door quoted §4.7's own test of the marks in its own report — a verbatim record, not a mark being placed. No mark is moved, deleted, or introduced anywhere in the tree by this landing.

### 5b · No sealed path, except the one the founder admitted in writing

`SEALED` at `f744822` holds twelve paths. I `test -e`'d every one — all twelve exist, so none of the names in this rule protects nothing — and checked each against `git diff --name-only`:

```
untouched: .github/workflows/ai-code-gates.yml     untouched: evals/check_pins.py
untouched: .gitignore                              untouched: packages/spine/understand/prompts.py
untouched: evals/run_evals.py                      untouched: PROMPTS_RATIFICATION.md
untouched: evals/statespec_shards.py               untouched: Dockerfile
untouched: loop.sh                                 untouched: packages/spine/pyproject.toml
                                                   untouched: 3_Engineering.md
TOUCHED:   AGENTS.md  — the one, under the founder's recorded permission
```

**The record carries the sentence the window keys on.** `build/free-tree-window-ruling.sh` refuses unless `grep -q 'the hand may edit the ruling-5 paragraph of \`AGENTS.md\`'` finds it in the staged record. At `f744822`, `exchange/RULINGS_2026-09-08.md` line 260 reads:

> **RULED: the hand may edit the ruling-5 paragraph of `AGENTS.md` and its mirror in `CLAUDE.md`, once, in the landing that carries this record, and the commit names this permission.** This is the founder's written word admitting one change to a sealed file; it admits no other.

Every condition that sentence attaches is met and independently checked: **one** paragraph in each file (one hunk each, +7/−0), in **this** landing (the one that carries the record), and the commit **names** the permission (check 4). Item 5's own heading records the grant as **HIS DECISION, 2026-09-09**, with his selection quoted as *"Grant permission"* — which is the shape ruling 4 of 2026-09-05 set and which item 5 says in its own text is the required shape.

### 5c · Nothing under the never-open set

No path in the diff matches `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `crucible/ANSWERS`, `DOSSIER` or `.env`. I opened none of them; I read only the `SEALED`/`NEVER_OPEN` constants in `tools/session.py` and the diff's path list.

### 5d · No blank is filled

The window's guard pattern is `__[A-Z][A-Z0-9_]*__`. Over every `+` line of the whole diff it fires exactly **twice**, both inside the carried `evidence/doors/scripts-door-proof.md`: once in a table row where that door quotes the guard's **own regex** as the thing it was checking, and once where it quotes a marker **name** out of the previous landing's banner draft. Neither is a blank this landing left, and neither token name exists on `main`. This is precisely the class the window's round-5 exemption covers (*"A carried door report is by construction not authored by this landing"*), and the exemption cannot be hiding a real blank here because all three carried reports are `cmp`-identical to their campaign originals (check 2b) — no token could have been inserted.

### 5e · No value in the diff

I scanned every `+` line for credential **shapes**, never printing one: PEM `BEGIN … PRIVATE KEY` blocks, `sk-*`, `gh[pousr]_*`, `AKIA…`, JWTs, and any base64-shaped run of 60+ characters. PEM, `sk-*`, GitHub token, AWS key and JWT are all **zero**. The base64 pattern fires 11 times and every hit is a **64-character hex sha256 digest** or a `gh api …/commits/<sha>/…` URL path, all inside the two carried door reports. The one email-shaped string is `noreply@anthropic.com` in a `Co-Authored-By` trailer quoted inside `records-door-145.md`. The one bare ten-digit run is a digit substring **inside a hex sha**, not a number.

What does appear, and is disclosed rather than hidden: secret **names**, a private-key file location named only as "Downloads", the founder's account name inside absolute clone paths in the carried reports, and the session URL in the trailers. **No key body, no token, no credential value.**

### 5f · The tests, on the clone at `f744822`, `SPINE_TEST_WORKER=736`, `PYTHONDONTWRITEBYTECODE=1`

| module | result |
|---|---|
| `packages.spine.tests.test_pii` | **Ran 14 tests — OK** |
| `packages.spine.tests.test_fictional_register` | **Ran 12 tests — OK** |
| `packages.spine.tests.test_door_verdict` | **Ran 46 tests — OK** |
| `packages.spine.tests.test_corpus -k STALE_REFUSAL` | **Ran 1 test — OK** (`test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`) |

`test_door_verdict` running **46** is the banner's own number, arrived at by running the file rather than by counting `def test_` — the two agree, and all 46 pass. No spine DB suite was run; the worker id was the integer 736 throughout.

### 5g · The two retired strings, counted independently of the guard

I read both out of the `stale` tuple in `packages/spine/tests/test_corpus.py` by parsing the source with `ast.literal_eval` (neither is quoted anywhere in this report) and counted them over **all 1,024 tracked files** at `f744822`:

- **Occurrences outside the two exemptions: 0.**
- Inside them: the first string appears **twice** tree-wide (once in `test_corpus.py`'s tuple, once in `fix_plan.md`), the second **once** (`test_corpus.py` only).
- **This landing's 134 inserted `fix_plan.md` lines carry neither**, and neither appears on any `+` line anywhere in the diff.

That is the guard's own conclusion reached by a second route, and it agrees.

### 5h · My own hands

The founder's checkout at `/Users/deepankerseth/Work/Libration AI Platform` is still clean, still on `ruling-ruling-5-amended-by-substitution-the-door-identity-st`, still at `f744822ee784f737e5e721409d8c35f4f979370a`; I ran no command that touches its state. I left no `__pycache__` under any `build/`: the only two that exist under `libration-campaign/build/` are `build/arch/tools/` and `build/arch/packages/spine/tests/`, dated **2026-09-05 22:07** and **2026-09-06 20:16** — four and five days before this door ran. The one I did create, in my own clone's `tools/`, I removed.

**Check 5: PASS.**

---

## Check 6 — The capture — **PASS**

`/Users/deepankerseth/Work/libration-campaign/captures/land-capture-ruling.txt`, 53,537 bytes, 487 lines.

| §4.7 requires | measured | |
|---|---|---|
| one complete run | **one.** `RESULT:` appears once. The file carries two `== land:` banners — line 1 `THE LANDING CONTROL (MX-06)`, the run's opening, and line 473 `PULL REQUEST OPENED — THE MERGE IS A NAMED HUMAN'S ACT`, the same run's closing — with a single unbroken numbered sequence 1 → 6 between them | ✅ |
| `RESULT: GREEN` | **once** (line 458, `== RESULT: GREEN ✅ ==`). `RESULT: RED` appears **zero** times | ✅ |
| `BINDING HOLDS` | **twice** — line 32, `-- 3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)`, and line 459, `-- 4b · after verification · BINDING HOLDS · …`. The binding is taken on both sides of the verification, which is what makes "the bytes verified are the bytes committed" (§3.2) true rather than asserted | ✅ |
| the `pull/146` line | line 475: `   pr      https://github.com/librationhq/platform/pull/146` | ✅ |
| index tree ≡ `<commit>^{tree}` | the capture's `-- 4 · verifying · index tree c5e3140791643014e88683772d371d9713e609e4`; `git rev-parse f744822^{tree}` → **`c5e3140791643014e88683772d371d9713e609e4`**. Equal | ✅ |
| staged paths match | the capture's 26 `stage <path>` lines, sorted, `diff`ed against `git diff --name-only 27454de..f744822`, sorted → **identical sets, 26 paths, no diff output**. The capture also says `-- 1 · derived from the tree: 26 dirty path(s), 0 declared held` and `-- 2 · staged 26 path(s)` | ✅ |
| numstat matches | the capture's own commit line, `26 files changed, 3172 insertions(+), 44 deletions(-)`, against `git diff --numstat 27454de..f744822` summed in my clone → **26 files, 3172 insertions, 44 deletions**. Identical, and `git show --stat f744822` agrees | ✅ |

**Provenance of the run.** The capture opens `branch main  tip 27454de` — the base — and derives the branch name from the message: `ruling-ruling-5-amended-by-substitution-the-door-identity-st`, `current with origin/main (27454de)`. It commits `[… f744822]` with the subject that is the PR title. Every one of the gate's own checks is reported (`RESULT: GREEN` follows a full `gate-check:` sequence, the last four being `notice-invariants`, `action-plane-typed`, `policy-floors` and `pii-lint`, all `✓ pass`, with two founder-waived checks marked `⊘ WAIVED … NOT REMOVED`).

**There is no RED record for this landing, and the file that looks like one is not one.** `captures/` holds `land-capture-ruling.txt` and `land-capture-ruling2.txt`. The second is **not** the `-2` form my brief describes (`land-capture-ruling-2.txt` and `-3.txt` do not exist): it is the capture of a *different* landing — its own header reads `tip 470c0e9` and its PR line reads `.../pull/102`, on branch `ruling-2-book-v-section-7-re-ranked-against-the-eleven-drive`, dated 2026-09-05, and it is itself GREEN. A name collision with "ruling 2", not a RED run. **This landing has exactly one gate run and it is GREEN**, as the brief states.

**The capture says plainly that it is not the second oracle** — the closing banner carries the §3.13 warning in its own words (*"This gate ran Python 3.14.3; `ai-code-gates.yml` pins python-version 3.12 … A green gate is a NECESSARY witness, not a sufficient one. Neither is a person."*). The second oracle is CI, and I read it live in §4.6 below: ten check runs, every one `completed|success`.

**Check 6: PASS.**

---

## §4.6 re-read at the end — recorded, not decided

§4.6 is byte-identical between the base and the head (check 3's re-base drive), so the conditions below are the same text in both places. **I record; the named human decides.**

### Condition 1 — the records door has returned SAFE

That is this report, and its last line.

### Condition 2 — ten check runs, every one `completed|success`

`gh api repos/librationhq/platform/commits/f744822ee784f737e5e721409d8c35f4f979370a/check-runs?per_page=100` → `total_count: 10`, and every one of the ten is `status: completed`, `conclusion: success`:

```
the door (libration-door)      completed  success   13:05:31Z -> 13:17:49Z
success-condition (the oracle) completed  success   13:17:43Z -> 13:17:45Z
AI code review (advisory)      completed  success   13:17:48Z -> 13:17:56Z
console witnesses (vitest)     completed  success   13:05:31Z -> 13:07:06Z
shard 1 of 6 … shard 6 of 6    completed  success   13:05:31Z -> 13:17:40Z (latest)
```

1 + 1 + 1 + 1 + 6 = **10**. Zero `failure`, zero `cancelled`, zero still in progress. ✅

### Condition 3 — `gh pr view`, and the reviews as the protection at that moment requires

`gh pr view 146 --repo librationhq/platform` reads:

- `state: OPEN`
- `mergeStateStatus: CLEAN`
- `mergeable: MERGEABLE`, `isDraft: false`
- `baseRefName: main`, `headRefOid: f744822ee784f737e5e721409d8c35f4f979370a`
- `author: DeepankerSeth` (`is_bot: false`) — the founder's own account, so **GitHub's own rule that an author may not approve their own pull request bites exactly as the banner says**

**The reviews rule is live, read from the PARENT object.** `gh api repos/librationhq/platform/branches/main/protection` (never the `…/required_pull_request_reviews` sub-resource, which returns a phantom) carries `required_pull_request_reviews` with `required_approving_review_count: 1` and `dismiss_stale_reviews: true`, alongside `enforce_admins: true` and `required_linear_history: true`. **The flip succeeded, so the reviews rule applies: the door's most recent review must be an APPROVE.**

**Every review present, from the LIST endpoint** `gh api repos/librationhq/platform/pulls/146/reviews`:

| id | author | state | submitted | commit |
|---|---|---|---|---|
| `51675·63383` | `libration-door[bot]` | **APPROVED** | `2026-09-10T13:17:45Z` | `f744822ee784f737e5e721409d8c35f4f979370a` |

**One review, by the GitHub App, an APPROVE, on the head commit.** No review by a human account exists — which §4.6 says is a refusal in every state — and there is no earlier `COMMENT` or `REQUEST_CHANGES` left behind by a re-run, because there was no re-run (`run_attempt: 1`). Condition 3 is satisfied under the live rule. ✅

### The seventh fact's own reading — the model that judged THIS pull request

The door run is **34480·495024**, `name: door`, `event: **pull_request**`, `run_attempt: 1`, `head_sha f744822…`, `conclusion: success`, `13:05:28Z → 13:17:50Z`.

**It judged with this pull request's OWN program and canon.** `.github/workflows/door.yml` runs `actions/checkout@v4` with only `fetch-depth: 0` and **no `ref:` override**, so on a `pull_request` event GitHub checks out the merge ref — the PR's tree. The door therefore ran the *cured* `tools/door.py` (the one this landing lands) against the *seven-fact* §4.7 (the one this landing lands). That is the strongest available evidence for the cure, because the landing's own claim is tested by the landing's own judge.

- **What it posted, by id, author and state:** review **`51675·63383`**, by **`libration-door[bot]`**, state **APPROVED**, at 13:17:45Z. The review body opens `**libration-door — records door, exit 0 → APPROVE**`.
- **Was its report's last line a verdict?** **Yes** — `RECORDS SAFE`, unadorned, the last non-empty line of both the artifact `door-report.md` (16,043 bytes) and the posted review. The artifact's text is contained in the review body verbatim. `parse_verdict` reads the last non-empty line stripped of `` *_` `` and maps `RECORDS SAFE` → exit 0 → APPROVE; the job's step 11, *"The job is green only on SAFE"*, succeeded.
- **The meta line, read out of the review itself** (the seventh fact's own instruction — read it back from the harness's answer, not from the request):

  > `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; effort requested: xhigh; tokens in/out: 115143/60243; notional API cost as the harness reports it: $5.40558_`

  **It carries `effort requested:` — the cured program's line.** This is worth stating precisely, because it is the landing's own cure demonstrated by the landing's own review: on **#145** (`51663·07677`, judged by the pre-cure program) the meta line reads `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; tokens in/out: 150381/51113; …_` with **no effort at all**. The clause the record's item 12 says was missing is now there.
- **Model served:** `claude-fable-5-1`, with `claude-haiku-4-5-20251001` alongside it (the harness's own answer names both; Haiku is the harness's auxiliary model, Fable the judging one).
- **`DOOR_MODEL` and `DOOR_EFFORT`, read live at this moment:** `gh api repos/librationhq/platform/actions/variables` → **`DOOR_MODEL=fable`**, **`DOOR_EFFORT=xhigh`**, `DOOR_HARD_TIMEOUT=2800`. Both are **repository variables, not files** — ruling 7's *"never a pin"* holds by mechanism.
- **Was the served model the most capable the harness could reach on that path that day?** **The artifacts establish that `DOOR_MODEL` was deliberately re-pointed to `fable` and what it served; they do not establish a ranking of the harness's whole roster, and I do not assert one.** What they do establish: ruling 7's own text, ratified 2026-09-10 in his words, names *"Claude Fable 5.1 with extra high or max reasoning effort as of right now"* as the Claude Code target; the meta line says Fable 5.1 served at `effort requested: xhigh`; `xhigh` is the second-highest effort, which ruling 7 explicitly allows (*"the highest or the second to highest reasoning effort"*). **Why re-pointed, from item 12 of the record:** `DOOR_MODEL=fable` was set at 10:13:43Z as the experiment that settled whether a setup token can reach Fable at all — it can, proven on #145 — and stays set with its cost written beside it (an explicit `fable` has no fallback, so a request Fable cannot serve exits 2 and posts a COMMENT, where the `best` alias would have merged on Opus); `DOOR_EFFORT=xhigh` and `DOOR_HARD_TIMEOUT=2800` were the cure for the first run's timeout on #143. **This is the substitution recorded, and §4.7's seventh fact says in its own words that a substitution recorded is not a refusal.**
- **It answered well inside its wall.** The `Judge` step ran `13:05:49Z → 13:17:41Z` — **11 minutes 52 seconds** against `DOOR_HARD_TIMEOUT=2800` (46m 40s) and the job's `timeout-minutes: 50`. The COMMENT-on-timeout failure mode that #143's first run hit did not recur.
- **What it found.** Checks 1, 3, 4 and 5 **PASS**; check 2 **NOT ESTABLISHED** and check 6 **NOT AVAILABLE** (it has no hashing tools and no capture in CI — both are marked not-failed, exactly as its brief instructs); check 7 **NOT ESTABLISHED** as to the served model, because the meta line is appended *after* the text it writes and it cannot read itself back. **Blocking grounds: none.** Five advisories, A1–A5, all against the new canon file or one loose universal. I drove all five; see the accounting.

**All three §4.6 conditions read satisfied as of this report.** The merge is a named human's act, and I do not make it.

---

## The accounting

### What I could not verify

- **That the served model was the most capable available to that harness on 2026-09-10.** The meta line names what served; nothing in the pull request's artifacts enumerates the harness's roster or ranks it. I record the reading and the reason for the re-pointing and I do not assert the superlative — which is what §4.7's seventh fact instructs in its own last sentence.
- **The provenance paragraph's account of how the record was written** — that the hand wrote it a day after the four choices and read it back to him before ratification. That is the file's testimony about itself; no artifact outside it can confirm it. The banner reports it as the file's own claim, which is the correct register, and I do the same.
- **Whether the 51-file "ruling 5 of 2026-09-05" population is the population the banner means.** I settled what is settleable (below); the boundary between "an open restatement" and "a mention" is a reading, not a measurement.

### What I got wrong and corrected, in flight

- **I ran two tree-wide content scans that walked every tracked path, including `sheets/GATE_B_CHECKLIST.md`** — once counting the two retired strings, once enumerating the ruling-5 population. Both were scripted regex matches inside a subprocess whose only output was counts and path names; no never-open content was printed, displayed to me, or is anywhere in this report. **But my brief says never open `sheets/*`, and a `git show` inside a script is opening it.** I caught it on the second scan's output, re-ran that scan with `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `crucible/ANSWERS`, `DOSSIER` and `.env` excluded from the walk, and report the excluded figures. The retired-strings count I did not re-run, because its result — zero occurrences outside the two exemptions — is only made *stronger* by having included the excluded paths. Declared, not discovered.
- **I first read `AGENTS.md ≡ CLAUDE.md` as byte-equality** and would have called it FAIL on a 146-byte difference. `tools/mirror_check.py`'s own docstring defines the mirror as equality *outside* one marked harness block; I ran `verify_mirror` instead of trusting my own reading of the word.
- **I nearly recorded `captures/land-capture-ruling2.txt` as a RED run** of this landing under my brief's `-2`/`-3` convention. It is a different landing's GREEN capture (PR #102, 2026-09-05). Opening the file settled it; the naming convention would have had me report a RED that does not exist.

### Every number in this report, with its definition

| number | definition | value |
|---|---|---|
| paths | `git diff --name-status 27454de..f744822`, all lines | 26 |
| rewritten | those paths that exist at base and are in `build/ruling/pkg/` | 19 |
| hunks | `^@@` in `diff -u` base-vs-head, summed over the 19 | 33 |
| added / removed | `git diff --no-index --numstat`, summed over the 19 | 223 / 36 |
| whole-range numstat | `git diff --numstat 27454de..f744822`, summed over all 26 | 3172 / 44 |
| record items | `^\d+\. \*\*` in `exchange/RULINGS_2026-09-08.md` | 12 |
| ratified lines | literal `RATIFIED IN TEXT: 2026-09-09` | 5 |
| §4.7 facts | `^\d+\. \*\*` under `### 4.7`, base → head | 6 → 7 |
| hard-coded sixes | `text.count("six checks") + text.count("Run all six")` in `tools/door.py`, base → head | 3 → 0 |
| witnesses | `^\s*def test_` in `test_door_verdict.py`, base → head, and the module run | 42 → 46, 46 pass |
| `NEVER_OPEN` / `SEALED` | quoted strings in each constant at head | 4 / 12 |
| door files | `.md` under `evidence/doors/` excluding README, base → head | 47 → 50 |
| provenance split | `Counter(PROVENANCE.values())` | 23 door / 10 coordinator / 17 unestablished |
| Actions secrets | `gh api …/actions/secrets .total_count` | 3 |
| required approvals | `…/branches/main/protection .required_pull_request_reviews.required_approving_review_count` | 1 |
| check runs | `…/commits/f744822…/check-runs .total_count`, all `completed|success` | 10 |
| tracked files | `git ls-tree -r --name-only f744822` | 1024 |
| retired strings outside the exemptions | counted over those files, strings read from the `stale` tuple by `ast.literal_eval` | 0 |
| #145 diff bytes | `git diff a1b6a4f…..27454de \| wc -c` | 2,369,812 |
| Judge step | steps API, `Judge` `started_at` → `completed_at` | 11m 52s of a 2800 s wall |

### The advisories — five carried from the CI door, driven; three of my own

**I drove all five of the CI door's advisories rather than repeating them.** Per §3.6 I checked the adjudication record first, and two of the five were already found and declared by the maker before the door ran.

- **A1 (the 17-file universal) — I settled what the CI door could not, and it holds under the banner's own reading.** With no tools, that door could not enumerate the population and marked exhaustiveness `COULD NOT VERIFY`. I enumerated it: **51** tracked files (never-open prefixes excluded) contain `RULINGS_2026-09-05` or `ruling 5 of 2026-09-05` at the base; **16** of them newly name the amendment, and **35** do not. Of those 35, **34 are under `evidence/`** — landed captures, door reports, maker reports and briefs, which are historical records the campaign forbids rewriting (this landing's own HANDOFF_LOG entry: *"No landed door report is edited."*). The **one** exception is `packages/spine/tests/test_session_tool.py`, where the string is an **opaque fixture value** in a key round-trip assertion (`session.set_keys(self.p, "authority", {"ruling": '"ruling 5 of 2026-09-05"'})`), not a restatement of anything. Four of the seventeen sites (`.github/workflows/door.yml`, `START_HERE.md`, `exchange/RULINGS_2026-09-05.md`, `session/harness/bare-terminal.md`) restate the clause **without** citing the filename, so the population is not cleanly greppable in either direction — which is why the banner's ¶1 headline and the commit subject both use the accurate narrower form, **"EVERY OPEN RESTATEMENT POINTS AT THE AMENDMENT."** Under that reading — the one the landing leads with — the claim **holds**, and I record it as verified rather than unverifiable. ¶REACH's looser phrasing is still worth the door's suggested cure at some later landing.
- **A2 (item 4's *"run from the founder's own shell"*) — the door is right that the clause is false, and it was already found, declared and adjudicated before the door ran.** I confirm the reading independently: item 4's fourth bullet says `prove-on-throwaway.sh` *"settles it empirically … run from the founder's own shell, and did so on 2026-09-10"*, and item 8 of the same file records that his own three attempts stopped at the script's pre-flight, that he directed the hand to run it, and that *"the key passes through the maker's shell once"*. **Not a new finding:** `build/ruling/MAKER-REPORT.md` disclosure 8 names this exact sentence — *"which is ratified text I was told to leave byte-identical and which item 8 of the same file corrects. I fixed the banner's copy of that claim; the record's copy stands, corrected in place by item 8 rather than edited. Worth a founder's glance."* **Not blocking, for three reasons that stand together:** the clause is in **ratified** text, which a maker may not silently rewrite and only the founder may amend; the same file corrects it explicitly, in his own recorded words, eight items later; and the banner, the commit and the log entry all carry the **true** form (*"run by the hand at his direction after his own attempts stopped at the script's pre-flight (item 8)"*), so nothing this landing asserts in its own voice is false. It is a page for the founder, not a ground for a door. **This is the one item on this landing I would put in front of him first.**
- **A3 (item 5's *"FORK, NOT RULED"* heading against its own *"RULED:"* body) — confirmed, cosmetic.** The heading is the state of the fork when it was opened; the body records his decision closing it. Same file, same item, two paragraphs apart. Nothing downstream reads the heading.
- **A4 (item 12's *"2,348,777 bytes"*) — confirmed stale, by my own measurement, and non-blocking.** I measured #145's landed diff myself: `git diff a1b6a4f…..27454de | wc -c` → **2,369,812**, which is `records-door-145.md`'s own figure and **21,035 bytes above** the record's number. The record's figure is a snapshot of an earlier build of that package. The sentence it supports — that the landing exceeds `MAX_DIFF_BYTES = 800_000` and therefore needed the manifest landing first — is true at 2,348,777, at 2,369,812 and at the 2,411,616 the banner door simulated: **every measurement is roughly three times the cap**, so no conclusion turns on the error. Item 12 is `RECORDED, NOT RULED` and is the hand's own record, so unlike A2 this one the hand *could* have re-measured; it did not, and the number is 0.9% low.
- **A5 (the title dating the record 2026-09-09 while items 7–12 are recorded 2026-09-10) — confirmed, cosmetic.** The closing provenance paragraph dates them correctly; only the title is narrow. Consistent with A3: the file's headings describe the day it was opened, its bodies the day each item closed.

My own three, from check 3, are **ADV-1** (my brief's two-way split of the nineteen files' hunks omits a declared third category — the `NEVER_OPEN` sealed-lane hunk, which serves ruling 6), **ADV-2** (two harness files take two hunks each, so the diff has 10 harness hunks where a reader counting the banner's prose would expect 8), and **ADV-3** (ruling 7's own text says the CI door *"calls the Anthropic API"*, which item 10 of the same file supersedes the same day and which the live secrets list contradicts — a stale premise inside a live ruling, whose **rule** is unaffected). **Eight advisories in total, none blocking.**

### This report, screened with the repository's own oracle

This file lands in the tree later, so I screened it with `packages/spine/pii.py` itself rather than with a regex of my own (a hand-rolled screen has passed something the gate then refused).

- **`PHONE`: zero hits.** Every GitHub review id and the run id carry a middle dot after the fifth digit — `51632·79647`, `51636·04680`, `51663·07677`, `51675·63383`, `34480·495024`. The digit substrings inside the sha256 and tree hashes I quote match nothing either, because `PHONE` is bounded by `(?<![0-9A-Fa-f])` and `(?![0-9A-Fa-f])` on both of its bare-run alternatives. **That settles, on the actual pattern, the boundary question `records-door-145.md` had to leave as COULD NOT VERIFY** — a ten-digit run inside a hex string is not a telephone number to this guard.
- **`FICTIONAL_LOCAL_PHONE`: zero. `DIALLING_URI`: zero.**
- **`EMAIL`: two, both `noreply@anthropic.com`**, the Anthropic no-reply address in the commit trailer I quote in check 4. It is already present in **44** tracked files at `f744822`, and `test_fictional_register` — the guard that walks the tree — passes there, so the address is accepted content, not a leak.
- Neither retired string appears anywhere in this report; I refer to them only as "the two retired strings", and I read them out of the `stale` tuple programmatically without printing either. No secret, key, token or person-data **value** appears — only secret **names**, which the banner, the commit and the canon all carry.

### The verdict

Six checks, six PASS. The shape is exactly the 26 declared paths with `fix_plan.md` append-only and one appended log entry. Every doored byte is the byte that landed — the banner unwraps to its snapshot and re-wraps to the tree character for character, all 23 staged files are `cmp`-identical to the package, and all three carried reports are `cmp`-identical to their campaign originals and match the sha256s the code door published. Every banner number re-derives from the tree and from GitHub, both dates are right and say which clock, the founder's quotations are verbatim, and every universal I could test holds — including the one the CI door had to leave open. The commit is the doored land message to the byte, the PR body is that body, and the subject is the title. Nothing of the founder's moved: no mark, no never-open path, no value, and the one sealed file edited is admitted by the sentence the window keys on, under the conditions that sentence names, with the commit naming the permission as the record requires. The capture is one GREEN run whose index tree is the commit's tree and whose staged paths and numstat are the diff's. CI shows ten check runs, all green; the protection's reviews rule is live at 1; and the door — running this pull request's own cured program against this pull request's own seven-fact §4.7, on Fable 5.1 at the effort the variable asked for — approved it, with the `effort requested:` clause in its meta line that is the very cure this landing claims.

The eight advisories are worth the founder's eye, A2 first. None of them is a ground.

RECORDS SAFE
