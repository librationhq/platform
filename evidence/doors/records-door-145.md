# Records door — pull request #145, "the proof's evidence"

**Model:** Opus (`claude-opus-5`, 1M context). **Effort:** highest.
**Dispatched:** 2026-09-10, as an independent records door under THE_HANDOFF.md §4.7.
**Object:** `librationhq/platform#145`, head `1626bf2c967f054a17a1e6c48feed0abb3eac89a`, base `a1b6a4f123800d431878ca8f75b4e59534514196`.
**Clone:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-proof-clone` — `git clone` of the local repository, `git remote add gh https://github.com/librationhq/platform.git`, `git fetch gh pull/145/head`. The working repository at `~/Work/Libration AI Platform` was READ-ONLY for me and I ran no command that touches its state.
**I made none of this.** I verify and I attack.

**The register rule.** Every ten-digit number below carries a middle dot after its fifth digit, because `packages/spine/pii.py` `PHONE` reads a bare ten-digit run as a telephone number and this report lands in the tree.

**The rule I judge by.** §4.7 as it stands on the base — `git show a1b6a4f:exchange/THE_HANDOFF.md`, "### 4.7 What a records door checks", six numbered checks; and §4.6 as it stands there, "ten check runs, every one `completed|success`", condition 3 read by author and most recent review, the reviews rule read from the PARENT protection object.

Written as I went, checkpointed after each check (§4.10).

---

## Check 0 — the ground the six checks stand on

| fact | measured | value |
|---|---|---|
| head's parent | `git rev-parse 1626bf2^` | `a1b6a4f123800d431878ca8f75b4e59534514196` — the base, so `...` and `..` ranges coincide |
| commit subject | `git log --format=%s -1` | `proof: the identity's proof evidence and the harness records land, and the gate captures ruling 3 owed land — listed by the door, not read` |
| §4.7 source | `git show a1b6a4f:exchange/THE_HANDOFF.md` | present at the base; `THE_HANDOFF.md` is at `exchange/`, not the repository root |

---

## Check 1 — SHAPE — **PASS**

**ADDS ONLY, and the four the window writes.** `git diff --name-status a1b6a4f..1626bf2` is **63 lines: 59 `A`, 4 `M`, no `D`, no `R`**. Because every one of the 59 is status `A`, no added path existed on the base — I confirmed the complement directly: the 59 `A` paths are exactly the 59 files under `build/proof/pkg/` and none of them is in `git ls-tree -r --name-only a1b6a4f`. The four `M` are exactly the four the banner names: `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md`, `evidence/captures/README.md`.

Counted by prefix, from the name-status list: `evidence/captures/` **38** (37 `A` — 34 `land-capture-*.txt` and 3 `replay-*.txt` — plus `README.md` `M`); `evidence/identity/` **19 `A`** (README 1, `harness/` 9, proof records 9); `evidence/doors/` **4** (3 `A`, README `M`); plus the two at the root and under `session/`. 38 + 19 + 4 + 2 = 63.

**`fix_plan.md` append-only.** `--numstat` reads `116 0`. Zero deletions, and I did not take that on the numstat's word: I walked every one of the base's 20,281 lines against the head's 20,397 and the base is a **subsequence of the head in order** — every base line present, in order, nothing reordered. The single hunk header is `@@ -18,0 +19,116 @@`.

**One blockquote, directly under the anchor.** Head line 17 is `## Now (top unchecked item = next pass's work)`, line 18 blank, and the insert runs 19–134: **106 lines beginning `> `, 8 bare `>` lines separating 9 paragraphs, 2 trailing blanks, and no other line shape**. The block that previously stood first under the anchor (`> **⟢ 2026-09-10 · THE DOOR LISTS GATE CAPTURES…`) now begins at line 135. One blockquote, top of `## Now`.

**One appended `session/HANDOFF_LOG.md` entry.** `@@ -219,3 +219,44 @@`, `41 0`, no trailing context — an append at EOF. Exactly one new `## …· landing` header, `## 2026-09-10T16:06:03+0530 · claude-code · landing`, later than the previous entry's `14:42:20+0530`; its `- **commit** `a1b6a4f`` is the base sha.

**`evidence/doors/README.md` re-derived.** I counted the directory rather than the diff: `git ls-tree -r --name-only 1626bf2 evidence/doors/` is 48 paths, **47 excluding `README.md`** — the number the README now carries in all three places it states one (`of the 47 files`, `**47 files, measured 2026-09-10.**`, `**47** lines, one per door file`). The base said 44 in the same three places; 44 + 3 = 47. The kind table sums `16 + 18 + 6 + 4 + 3 = 47`, and I did not stop at the sum: **I extracted all 47 names from the table and diffed them against the directory listing — the two sets are equal, name for name, with no file omitted and none invented.** The declared provenance split is `20` door-written + `10` the coordinator's record + `17` earlier landings = 47; the ten named coordinator's-record files are unchanged from the base, and the three new reports raise only the door-written figure, 17 → 20, which is right because each of the three was written by the door dispatched with that path. The 7 `-` lines in the whole 63-path diff are all in this file and all in the count paragraph, the count line, three table rows, the sum and the `47 lines` sentence.

**`evidence/captures/README.md` changed in exactly two places.** `--numstat` reads `45 1`, in two hunks. Hunk one is the **one whole-directory sentence** and nothing else — `-**This directory holds 51 files: this README, and 50 others.**` → `+**This directory holds 91 files: this README, and 90 others** — 51 when the migration landed, and every count in the rest of this paragraph is over that day's 50; the section at the end of this file, re-derived by each landing that adds here, counts what came after.` — one line out, one line in, the sentence that follows it (`Of those 50, **43 are land-capture-*.txt**…`) carried through unchanged on the same line. Hunk two is `@@ -216,3 +216,47 @@` — 45 lines **appended at the end**, the generated section `## Added after the migration — re-derived by the landing that added them`. **The migration's counts above that section are untouched**: the file has exactly one deleted line in the whole diff and it is the whole-directory sentence.

**Nothing else.** Not one of the 63 paths is under `sheets/`, `exchange/`, `infra/`, `crucible/`, or any sealed path (Check 5 carries the enumeration).

---

## Check 2 — THE DOORED FILES ARE THE DOORED BYTES — **PASS**

**The banner in the tree is the banner that was doored.** I extracted lines 19–134 of `fix_plan.md` at head, stripped the `> ` prefix, joined each paragraph on single spaces and separated paragraphs by a blank line — the inverse of the window's own wrap — and **`diff` against `build/banner-proof-as-doored.txt` is empty**. Its sha256 is

```
1358458a08e5b1373041ebd943d666ff4bbf1a20a520c5fb8e04ea61aacc7321
```

and `build/proof/doors/banner-door-proof.md` reports, in its object table, "`build/banner-proof.txt` | `1358458a08e5b1373041ebd943d666ff4bbf1a20a520c5fb8e04ea61aacc7321` | 7,532 | 1,216". **The doored sha, the snapshot and the tree are one object.** `build/banner-proof.txt` and `build/banner-proof-as-doored.txt` are themselves `cmp`-identical, so no edit slipped in between the verdict and the window; the window refuses on exactly that comparison (`cmp -s "$BANNER" "$DOORED"`).

**Every staged evidence file is the byte the package held.** For all **59** `A` paths I ran `git show 1626bf2:<path>` into a file and `cmp`'d it against `build/proof/pkg/<path>`: **0 mismatches**. The two sets are equal as sets — no pkg file left unstaged, no staged file without a pkg source.

**The carried door reports are their originals.** All three — `banner-door-manifest.md`, `code-door-manifest.md`, `records-door-144.md` — are `cmp`-identical to `build/manifest/doors/<same name>` in the campaign directory. No redaction, no edit, not one byte.

**The one marked redaction is exactly what its note says.** `evidence/identity/harness/research/probe-best-after-ci.md` against its campaign original `build/harness/research/probe-best-after-ci.md` diffs in **exactly two places and no others**:

1. two lines inserted at line 3 — the note, verbatim: *"Landed copy, marked redaction: the one GitHub review id quoted in this note is written with a middle dot after its fifth digit (51636·04680, 1 span) because the tree's fictional-register guard reads a ten-digit run as a telephone number. The original under `build/harness/research/` in the campaign directory carries it whole; nothing else differs."*
2. one line changed: `(id 51636·04680, 06:49:28Z)` where the original reads the id whole.

The note claims **one span**; the diff carries **one**. The note claims the note is the only other difference; **it is**. And the id is the true one: `gh api repos/librationhq/platform/pulls/143/reviews` gives the App's APPROVE on #143 as id **51636·04680** submitted `2026-09-10T06:49:28Z` — the id, the redaction and the timestamp in the sentence all agree.

The remaining eight harness files are `cmp`-identical to their campaign originals under `build/harness/`; `manifest-DESIGN.md`, which has no same-named original, is byte-identical (sha256 `fd41b9cd4ffeaf9a7f48717ba519fb59a70bccf029bbe6056433e0398569370b`) to `build/manifest/DESIGN.md` — the previous landing's design note, carried under a name that says whose it is.

*(Note on the door's own ledger: the door run marked this check NOT ESTABLISHED. That is correct **for a judge without tools** — it cannot hash. It is established here, by hashing.)*

---

## Check 3 — BANNER FACTS AND ATTRIBUTIONS — **PASS**, with nine advisories

`build/fill-banner-proof.py` prints one line per measurement with the command that made it. I re-derived every one from the tree at `1626bf2` and from GitHub live, never from the fill script's own run, and I re-ran the fill script's own definitions against the tree rather than trusting its output.

### 3a · Every derived number, re-derived

| the banner says | how I measured it | mine |
|---|---|---|
| 37 files added under `evidence/captures/` | `A` paths under the prefix | **37** (34 `land-capture-*.txt` + 3 `replay-*.txt`) |
| 34 gate captures, 3 replay records | by name | **34 / 3** |
| 19 under `evidence/identity/` | `A` paths under the prefix | **19** |
| 9 proof records, 9 harness records, a README | `harness/` split, README excluded | **9 / 9 / 1**, and 9 + 9 + 1 = 19 |
| 3 door reports, the three named | `A` paths under `evidence/doors/` | **3**: `banner-door-manifest.md`, `code-door-manifest.md`, `records-door-144.md` |
| **63 paths in all** | `git diff --name-status` lines | **63** |
| **2,310,273 bytes staged** | sum of `git cat-file -s` over the 59 `A` blobs at head | **2,310,273** |
| **1,993,882 bytes** of test-runner output | sum over the 37 `evidence/captures/` blobs | **1,993,882** |
| `tools/door.py` refuses a diff over **800,000** bytes | `MAX_DIFF_BYTES` in `git show a1b6a4f:tools/door.py` | **`800_000`** |
| `MANIFEST_PREFIXES` is `("evidence/captures/",)` | same file, same commit | **`("evidence/captures/",)`** |
| 23 GREEN, 7 RED, 4 with no `RESULT:` line | `"== RESULT: GREEN"` / `"RESULT: RED"` / neither, over the 34 blobs | **23 / 7 / 4**, and 23 + 7 + 4 = 34 |
| naming **23 distinct pull requests** | `pull/(\d+)` across the 34 | **23** — #119–#144 less #122, #137, #139 |
| **79** `land-capture-*` after, **45** before | `git ls-tree` at base, plus the 34 | **45 → 79**, and 45 + 34 = 79 |
| `evidence/` holds **243** files on `main` before this landing | `git ls-tree -r --name-only a1b6a4f \| grep -c '^evidence/'` | **243** |
| 2 saved before-objects, byte-identical, sha256 `7fb0a2e1…` | both blobs read at head, hashed | **identical**, sha256 `7fb0a2e1919aedcc8c487b100d7b3f80292f59c92aa158f25c6da35c685a26ca` |
| `required_pull_request_reviews` none in each | parsed both | **absent in both** |
| the refused body restates the checks in **2 forms** | keys of `required_status_checks` in the refused body | **`contexts` and `checks`, both present** |
| **3** Actions secrets | `gh api …/actions/secrets --jq .total_count` | **3** (`CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID`, `DOOR_APP_PRIVATE_KEY`) |
| **1** approving review, `dismiss_stale_reviews` true, `success-condition (the oracle)` kept | `gh api repos/librationhq/platform/branches/main/protection` — the PARENT object | **`required_approving_review_count: 1`, `dismiss_stale_reviews: true`, `checks: [{success-condition (the oracle), app_id 15368}]`** |
| marker: proved `2026-09-09T22:55:27Z` | first line of `evidence/identity/proof-passed.marker` | **`proved 2026-09-09T22:55:27Z`** |
| `DOOR_MODEL` reads `fable` | `gh api repos/…/actions/variables/DOOR_MODEL` | **`fable`**, `updated_at 2026-09-10T10:13:43Z` — set about a minute before the fill (`banner-proof.txt` mtime 15:44 +0530 = 10:14Z), so the banner's figure **is** the variable's live value at fill time |
| the App has posted 3 review(s), 2 a verdict, earliest #143 | the fill's own GraphQL, re-run | **4 / 3 / #143 today**; **3 / 2 / #143 at fill time** — see advisory A5 |

Every universal in the banner was tested, not sampled: the 37-capture byte sum is over all 37 blobs, the verdict split over all 34, the distinct-PR set over all 34, the 63-path total over the whole name-status list, and the before-object identity over both files.

**"Of the evidence migration's own runs and of every landing since."** Tested exhaustively rather than believed. Across all 79 `land-capture-*.txt` at head the captures name 59 distinct pull requests, #82–#144. The only numbers in that range naming no capture are **#95, #114, #122, #137, #139** — and of those, **#95, #122, #137 and #139 were closed without merging** (`merged_at: null`, read live) and so are not landings, while **#114 merged 2026-09-05T05:50:41Z**, before the migration the sentence scopes itself to. **Every merged pull request after the migration, #119 through #144, is named by a capture here.** The universal holds. (#145 itself is not named by any capture in this landing, because its capture lands with the next one — the campaign's standing one-behind convention.)

### 3b · The attributions, against the founder's own text

The banner cites four ruling items. `exchange/RULINGS_2026-09-08.md` is not yet in the repository; the campaign holds it staged for the next landing at `build/ruling/pkg/exchange/RULINGS_2026-09-08.md`, and I read the four items there.

- **Item 8** — the banner's *"after his three attempts stopped at its pre-flight, he directed the hand to run it (item 8), and the key passed through the maker's shell once"*. The ruling: *"after his own three attempts stopped at the script's pre-flight (a model key not exported; a key path typed without its `.pem`), he directed the hand to run it"*, and *"The hand said what this costs — the key passes through the maker's shell once — and proceeded on his word."* Both phrases are **the founder's record's own**, carried unchanged. See observation O2 and advisory A1.
- **Item 9** — *"An earlier run had answered Q1 **no** while the App held `contents: read`; the founder granted `contents: write` and had it re-proven"*. Ruling 9's own title: *"THE APP'S APPROVAL DID NOT COUNT WITH `contents: read` — RULED: GRANT…"*, and the two staged run records carry it: `proof-run-20260909T213121Z.txt` ends `NOT PROVED: B reviewDecision='REVIEW_REQUIRED' merged='no'`, `proof-run-20260909T225355Z.txt` opens `contents: write` and ends `PROOF:`. **Verified.**
- **Item 10** — *"Asked on 2026-09-10 to set a model key so the door could judge in CI, the founder refused, and the refusal is itself a ruling (item 10)"*. The ruling, in his words: *"Step 2 is denied, and the denial is a ruling… The door must judge through one of those harnesses, on the subscription I already pay for, with no per-token billing."* **Verified**, and his instruction *"never soften it into 'when the key arrives'"* is honoured — no sentence in the banner, the commit or the log anticipates a key. See observation O6 on "one of those harnesses" → "Claude Code".
- **Item 11** — *"He rotated the App's key the same day and gave the hand his permission to re-set the secret from the new file (item 11); that the App has posted here since is evidence the secret in force works, not evidence of which key it holds."* The ruling: *"I give you my blessing and my permission to use the new key for every use you need it for"*, and *"the flip's live pre-flight, not the marker, is what proves the new key works."* **Verified, and the banner's hedge is if anything stricter than the ruling's.**
- **RUNBOOK step 10** — *"the end-to-end exercise required before ruling 5 may be amended"*. `build/identity/RUNBOOK.md`: *"**10. One landing end to end.** The next real landing must pass the door in CI and merge on its review before phase 4 (ruling 5) may land."* **Verified.**
- **"This is the second."** Driven against merge times, not against the record: `main`'s reviews rule exists from **2026-09-10T07:30:08Z**; **#143 merged 07:12:28Z** — before the flip, and before even the refused first attempt at 07:14:38Z — so #143 is **not** a landing under the flip; **#144 merged 10:11:04Z**, the **first**; #145 is the **second**. The banner, the commit, the log entry and the identity README all say second, and the identity README's earlier staged copy said *"itself the first"* and was corrected. **Verified.**

### 3c · `evidence/identity/README.md` against the files it describes, and against the copy staged before it

Every file the README names is in the diff, and every file in the diff under `evidence/identity/` is named by the README: `proof-run-<utc>.txt` ×5, `proof-passed.marker`, `protection-before-<utc>.json` ×2, `protection-put-refused-<utc>.json`, and the nine under `harness/`. Its internal ordinals hold against the blobs: *"The fourth record is the run that answered Q1 **no** with `contents: read`; the fifth is the run that answered it **yes** with `contents: write`"* — in timestamp order the five are `211351Z`, `211410Z`, `211508Z`, `213121Z`, `225355Z`, and the fourth and fifth are exactly those two.

Against `proof-readme.before-harness.md`, the copy staged before the harness records were added: **no sentence was dropped.** Seven of the older copy's eighteen sentences do not appear verbatim in the new one, and **all seven are corrections whose replacements are present and stronger**:

| the older staged copy | the landed copy |
|---|---|
| "Q2 needs **a model key** in the proving shell" | "Q2 needs **the harness's own credential** in the proving shell — after the founder's ruling 10 of 2026-09-10 that is his subscription token, never an API key" |
| "the marker, written only when Q1 read back `APPROVED` and the pull request merged, **and Q2 posted a review by the App**" | "…and Q2 **either posted a review by the App or was deferred to `platform` as every run here was**" |
| "refuses on **five** live facts besides" | "refuses on **four** live facts besides" — and the four are enumerated, and there are four |
| "cleared the later ones across **eleven** rounds" | "across **twelve** rounds, the twelfth on the flip's cure" |
| "was itself the **first** merged on the App's review under the flipped protection" | "the **second** such landing, after the one that taught the door to list gate captures instead of reading them" |
| "It does not show the door's judgement is right" | "**The proof** does not show the door's judgement is right" (kept, reworded) |
| the rollback sentence | present verbatim (a split artefact of my sentence walker, not a loss) |

The first two of those are precisely the Q2 overreach the older copy carried, cured before it landed. **This is the strongest thing in the landing** and it is recorded here as such.

### 3d · The carried door reports, read for their own rounds, advisories and last lines — from their own text, never from the banner

The banner makes no claim about any of the three, and I confirmed that: **no account of another door's refusal appears in the banner**, so §4.7's "copied from that door's own text" rule has nothing to bind here. Read directly, the three end `BANNER SAFE`, `CODE SAFE` and `RECORDS SAFE` respectively and each is `cmp`-identical to its campaign original (Check 2).

### 3e · The advisories

None is blocking. Each is a wording, enumeration or pinning looseness in a claim whose substance the landed records disclose in full.

**A1 · "the key passed through the maker's shell once" — as a run count it is twice.** `fix_plan.md` banner ¶5 and commit ¶6. Measured: **two** staged records, `proof-run-20260909T213121Z.txt` and `proof-run-20260909T225355Z.txt`, each printing `== 2 · the secrets on the throwaway, piped from this shell, never on a command line, never echoed (Q2 mode: deferred) ==` followed by `set: DOOR_APP_ID DOOR_APP_PRIVATE_KEY`. The phrase is the founder's ruling item 8's own, said by the hand **before** the second run; a reading of "once" as one occasion, one key, one night is available and item 11 supports it (*"the key the hand's shell touched on 2026-09-09"*, singular night). The same banner paragraph discloses both runs. Direction of the error: it under-counts the key's exposure. *(I concur with the door run's ground G1 and add its provenance.)*

**A2 · "two research reports whose quotes each carry their URL" — at least four counterexamples, each labelled by the report itself.** `fix_plan.md` banner ¶6 and `evidence/identity/README.md` ("fetched pages only, every quote carrying its URL"). Measured: `claude-code-github.md` carries *"Usage across all Claude product surfaces…"* (labelled "search digest… UNVERIFIED as a quote") and *"that is assigned to your account"* (search digest); `codex-github.md` carries *"Plus and Business Standard seats include limited Astra usage…"* (labelled "SEARCH SNIPPET… not fetched") and *"You've hit your usage limit. Try again in [time]."* (community/blog sources). **The commit message states the true, narrower form** — ¶7: *"two research reports **quoting fetched pages by URL**"* — so this landing's two permanent records disagree in strength about the same fact, and the looser one is the banner. *(Concurs with G2.)*

**A3 · The nine harness files are enumerated as eight — in the banner too, not only in the commit.** Banner ¶6: *"9 files land under `evidence/identity/harness/`: the design the ruling produced, the design note of the landing before this one, two research reports…, the cost measurement, the live judgement of a real brief on the founder's own machine, and two probes."* That is 1 + 1 + 2 + 1 + 1 + 2 = **8**. Commit ¶7 has the same shape and the same sum. The ninth is `live-judgement-report-142.md`, folded into "the live judgement". **The count 9 is right** — I measured nine files — and the `session/HANDOFF_LOG.md` entry is the only one of the three that enumerates all nine (*"one live judgement with its report"*), as does the identity README. **This corrects the door run's own G3**, which said "the banner gets it right"; it does not.

**A4 · `probe-landed-argv.md` names a `tools/door.py` that is not the landed one — and the tie the door could not make, I can.** The record's line 9: *"`tools/door.py` (staged; sha256 `f542308b28521235f93a30019579427e7261909fcb7f0e49a8d0ea23834a8a88`)"*, under a title that reads *"The landed argv"*, and `evidence/identity/README.md` describes it as *"the argv **the landed** `tools/door.py` builds"*. Measured: the `tools/door.py` that actually landed — at `a1b6a4f`, unchanged at head — has sha256 **`80fb1cf6f3e66fe0fa138490360e437164efbfa170abd745c74bdbc91cbd4278`**. The two are different blobs. **But the substance holds**: I recovered the `f542308b` file, diffed it against the landed one (78 changed lines) and **every changed line is #144's manifest cure** — the docstring paragraph, `import hashlib`, `MANIFEST_PREFIXES`, `blob_bytes`, the manifest loop, the `:(exclude)` pathspec and one transcript meta-line string. **`call_harness`, the function the probe imported and exercised, is byte-identical between the two.** So the probe's argv finding is true of the landed door; the provenance line names a pre-cure blob and the README's "the landed" over-reads it. *(Resolves G4, which could only say the tie was missing.)*

**A5 · A live count in a permanent record, pinned to no moment — and this landing's own review moves it.** Banner ¶4: *"the App has posted 3 review(s) across this repository's last thirty pull requests, 2 of them a verdict rather than a COMMENT, the earliest on #143 — the live fact the flip's pre-flight demanded before it would run."* Measured, by re-running the fill script's own GraphQL: **at fill time (≈10:14Z) it was exactly 3 / 2 / #143** — #143's COMMENTED at 06:00:56Z and APPROVED at 06:49:28Z, #144's APPROVED at 09:44:12Z. **Today it is 4 / 3 / #143**, because the door's APPROVE on this very pull request at 11:07:08Z is the fourth. **And at the moment the trailing clause points to — the flip's pre-flight at 07:30:08Z — it was 2 / 1.** So one sentence carries a count from one moment and a clause from another, and neither is named. The banner's neighbouring live counts *are* pinned ("45 before it", "243 files on `main` **before this landing**"). Nothing here was ever false; the figure is unpinned, and a reader on `main` will count 4.

**A6 · The HTTP 422 is the one thing no staged artefact witnesses.** Banner ¶3 and `evidence/identity/README.md`: *"GitHub refused the body with **HTTP 422** ('More than one subschema in oneOf matched')"*. The record deliberately keeps the refused **request** body — the README says so: *"kept so the shape that was refused can be read rather than described"* — but **no staged file carries the refused response**, its status line or that quoted message. What I *can* establish independently: the refused body does carry both `contexts` and `checks` under `required_status_checks` (I parsed it), which is exactly the shape the protection PUT schema takes one form of, so a 422 is the expected outcome. The status code and the quoted string rest on the hand's prose alone. This is the **only** one of the door run's twelve COULD-NOT-VERIFY items I could not close.

**A7 · What the two byte-identical before-objects do and do not prove.** Banner ¶3: *"all 2 saved before-objects — byte-identical, sha256 7fb0a2e1…, `required_pull_request_reviews` none in each, **which is the evidence that the refused attempt changed nothing on `main` between the two**"*. Byte-identical reads at 07:14:38Z and 07:30:08Z prove the protection object was **the same at those two instants**; they do not exclude a change and a revert inside the interval, so identity at the endpoints is not an empty interval. The thing that actually establishes the refused PUT wrote nothing is the **422 itself** — a schema rejection happens before any write — and it stands in the same paragraph. The claim attributes to the weaker of its two witnesses what the stronger one in the same sentence carries. No number is wrong. *(What they do prove, and prove well: neither object carried a reviews rule, so the rule this landing merged under did not exist before the flip; and — checked live, four hours later — **every field of the saved before-object still equals `main`'s protection object today except the added `required_pull_request_reviews`**, which is the README's claim that the PUT "restated every field as it was", verified against the live object rather than against the body.)*

**A8 · One word of hedge dropped, twice.** `probe-best-after-ci.md`: *"Under ruling 7 the door's first verdict was still by the most capable model the alias could reach on that path, at the second-highest effort — **within the rule's letter**"*. Banner ¶6: *"Under ruling 7 the alias **stayed inside the rule** either way"*. Commit ¶7: *"**Ruling 7 held** either way"*. The record qualified the compliance to the letter; both permanent records state it unqualified. Small, and in the direction of sounding better than the record allows.

**A9 · The manifest's blind spot — a prose file under a manifested prefix reaches no judge.** `MANIFEST_PREFIXES` is a **path prefix**, so it swallows `evidence/captures/README.md`, a status-`M` prose file with **45 insertions and the diff's only deletion outside `evidence/doors/README.md`**. The door run saw one manifest line for it (`M evidence/captures/README.md 16049 bytes sha256 cb5088da…`) and said so honestly — *"modified, manifested (16,049 bytes at head); its content is NOT AVAILABLE to me"* — and that is why its otherwise-correct universal *"7 `-` lines in the whole diff, all in `evidence/doors/README.md`"* is **7 of 8**: the eighth is the captures README's whole-directory sentence, invisible to it. Nothing is wrong here (Check 1 read that hunk), and the banner discloses the mechanism. But a records door **with** tools must check the manifested `M` paths itself, every time, and the next revision of the manifest design should consider manifesting by extension or status rather than by prefix alone.

### 3f · Observations, not grounds

- **O1 · The banner refuses the staged run record's own Q2 overreach, and does not repeat it.** `proof-run-20260909T225355Z.txt` line 31 reads *"PROOF: the App's approving review satisfies required_approving_review_count=1 **and the landed door posts as the App**"* — in a run whose own §4 reads *"Q2 DEFERRED — no model key in this shell"*. That is the script's boilerplate over-claiming. The banner does not carry it: *"Q2 … **is deferred in every record staged here** … It was answered on `platform` instead"*. The identity README refuses it by name: *"That the landed door judges and posts as the App was shown on `platform` itself, by the harness landing's own pull request (#143), **not by any run recorded here**."* The staged transcript is left unedited, which is right — *"A transcript edited after the fact is no longer a transcript."*
- **O2 · "his three attempts stopped at its pre-flight" is two of three, and the phrase is the founder's own.** `proof-run-20260909T211351Z.txt` is a bash error at line 42 (a model key not exported) printed **before** the `== 0 · pre-flight` banner; the other two print the banner and then `REFUSE: … is not readable`. Ruling item 8 uses the same phrase and names that exact cause — *"(a model key not exported; a key path typed without its `.pem`)"* — so the banner is faithful to the record it is copying, and the record is loose by one.
- **O3 · The citation `exchange/RULINGS_2026-09-08.md` is dangling on `main` — and this landing did not start it.** The file is in neither `a1b6a4f` nor `1626bf2`. It is cited by **twelve** files at head: `tools/door.py`, `fix_plan.md`, `exchange/VAULT_TIERS_2026-09-09.md` and seven already-landed door reports, **all of which were on `main` before this landing**, plus the two this landing adds (`evidence/identity/README.md` ×2, `evidence/identity/harness/DESIGN.md` ×1). Records door #139 recorded the same gap as a COULD-NOT-VERIFY — *"There is no `RULINGS_2026-09-08.md` in the repository or the campaign directory"* — and it has since improved: the campaign now holds it, staged, and this landing's own log entry names its landing as next. §4.10's own law (*"`test -e` every protected path you name"*) says what to do about it; it is not this landing's defect and I do not charge it here.
- **O4 · The door run's `land-capture-evidence-6.txt` worry is unfounded.** It is not absent — it was already tracked at the base, as is `land-capture-evidence-5.KILLED-LOW-MEMORY.txt`, so neither is among the 34 this landing adds.
- **O5 · A stale comment in the unlanded window.** `build/free-tree-window-proof.sh`'s log-entry floor is documented as measured *"with the merged package staged (33 gate captures, 9 harness records)"* while the package that landed carries 34. The script is not in the diff and the read-back passed; noted so the next window does not inherit a floor whose provenance names the wrong package.
- **O6 · One narrowing of ruling 10.** The ruling says *"The door must judge through **one of those harnesses**"* (Claude Code or Codex, both of which he pays for); the banner states the implemented choice — *"the door judges through **Claude Code**"* — as the content of item 10. `harness/DESIGN.md` is where that choice is made and recorded. The substance of the ruling (no API key, the subscription, no per-token billing) is exact.

*(For the record, read from the three carried reports themselves and not from any banner: `banner-door-manifest.md` ran two rounds and its last non-empty line is `BANNER SAFE`; `code-door-manifest.md` ran two rounds — `# ROUND 2 — the delta (2026-09-10)` — and ends `CODE SAFE`; `records-door-144.md` ran two rounds and ends `RECORDS SAFE`. Each declares its own round-2 advisory count in its own ledger.)*

---

## Check 4 — COMMIT = PR — **PASS**

- **Subject ≡ title.** `git log --format=%s -1 1626bf2` and `gh pr view 145 --json title` are **byte-identical**: `proof: the identity's proof evidence and the harness records land, and the gate captures ruling 3 owed land — listed by the door, not read`.
- **Commit ≡ the generated landing message.** `git log --format=%B -1` against `build/land-msg-proof.txt`: identical modulo git's own trailing newline (5,499 vs 5,498 bytes, 86 lines each, the difference being one `\n` at EOF). The message is the one `build/fill-banner-proof.py` wrote; the window refuses if any unfilled marker of the fill script's own shape (a bare capitalised token wrapped in double underscores) survives in it, and none does.
- **Body ≡ PR body modulo trailers.** Identical modulo trailing newlines — and *not* only modulo trailers: the PR body carries both trailers verbatim too, so the two texts are the same text.
- **Trailers, §4.9.** Exactly two, in this order, with nothing after:
  ```
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
  ```

---

## Check 5 — NOTHING OF THE FOUNDER'S — **PASS**

- **No mark moved.** The whole 63-path diff contains **8** `-` lines — seven in `evidence/doors/README.md`, one in `evidence/captures/README.md` — and I quoted all eight in Check 1. **Zero carry `⌁` or `⚑`.** Every `⌁`/`⚑` in the diff is on a `+` line inside the carried `records-door-144.md`, quoting §4.7's own test. No `-`/`+` pair fills a blank.
- **No sealed path.** `tools/session.py` `SEALED` is twelve paths. I `test -e`'d all twelve at head — **all twelve exist**, so none is a phantom rule protecting nothing — and **none is in the diff**. The two declared `PHANTOMS` are still absent, as `verify` requires.
- **Nothing under the never-open set.** No path in the diff is under `sheets/`, `exchange/` (founder-lane, sealed-lane or otherwise), `crucible/`, `infra/`, or carries `DOSSIER` in its name. I opened none of them; the only `exchange/` file I read is `exchange/THE_HANDOFF.md`, the rule I am judged by.
- **No value in the diff.** Scanned all 63 paths' content at head for credential *shapes*, never printing one: PEM `BEGIN … PRIVATE KEY` blocks, `sk-ant-*`, `sk-*`, `gh[pousr]_*` / `github_pat_*`, JWTs, `AKIA`/`ASIA`, `xox[baprs]-*`, `NAME=<16+ chars>` assignments to key-shaped names, and any base64-shaped run of 60+ characters. **Every pattern is zero except the last, which fires 35 times — and 34 of the 35 are 64-character hex sha256 digests.** The one that is not is a 64-character identifier in `fix_plan.md` that is **base content, not in this landing's 116 inserted lines**. What *does* appear, and is disclosed by the identity README: secret **names**, a private-key file **path** under the founder's `~/Downloads`, the founder's account name in absolute paths, and the session URL in the trailers. **No key body, no token, no credential value.**
- **The two retired strings.** Read out of the `stale` tuple in `packages/spine/tests/test_corpus.py` by parsing the source (neither is quoted in this report). Counted over all **1,020** tracked files at head: **zero occurrences outside the two exemptions.** Inside them: `fix_plan.md` carries the first once and the second not at all; `test_corpus.py` carries each once, on its two sentinel-bearing declaration lines. **This landing's 116 inserted `fix_plan.md` lines carry neither**, and the 62 non-exempt paths of the diff carry neither.
- **The three tests, run on the clone at `1626bf2` under `SPINE_TEST_WORKER=746`**, with `PYTHONDONTWRITEBYTECODE=1` so no `__pycache__` was left anywhere:

| module | result |
|---|---|
| `packages.spine.tests.test_pii` | **Ran 14 tests — OK** |
| `packages.spine.tests.test_fictional_register` | **Ran 12 tests — OK** |
| `packages.spine.tests.test_corpus -k STALE_REFUSAL` | **Ran 1 test — OK** (`test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`) |

No spine DB suite was run.

---

## Check 6 — THE CAPTURE — **PASS**

`/Users/deepankerseth/Work/libration-campaign/captures/land-capture-proof.txt`, 58,471 bytes. **There is no `-2` or `-3`**: this landing has one gate run and it is GREEN, exactly as the brief states, so there is no RED record to account for.

| §4.7 asks | measured |
|---|---|
| one complete run | **one** — a single `== land: THE LANDING CONTROL (MX-06) ==` header, opening on `branch main tip a1b6a4f`, running through to `== land: PULL REQUEST OPENED ==` |
| `RESULT: GREEN` | **once**, line 477: `== RESULT: GREEN ✅ ==`, and no other `RESULT:` line anywhere in the file |
| `BINDING HOLDS` twice | **twice** — line 51 `-- 3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)` and line 478 `-- 4b · after verification · BINDING HOLDS …`, one either side of the oracle |
| the `pull/145` line | line 549: `pr      https://github.com/librationhq/platform/pull/145` |
| index tree ≡ `<commit>^{tree}` | capture line 55: `index tree 2e370cf55b9a5d06c40661b5c1c4661154f99b89`; `git rev-parse 1626bf2^{tree}` = **`2e370cf55b9a5d06c40661b5c1c4661154f99b89`** — equal; and line 479 records the tree **unchanged** across the oracle |
| staged paths match | the capture stages **45 entries** and reports `staged 45 path(s)`; 44 are files and the 45th is `evidence/identity/`, an untracked directory git collapses under the default listing — **44 + 19 = 63**, and every one of the 45 lines is a path of this diff |
| numstat matches | the capture's commit line reads **`63 files changed, 23485 insertions(+), 8 deletions(-)`**; `git diff --numstat a1b6a4f..1626bf2` sums to **63 paths, 23,485 insertions, 8 deletions** — exact, all three; and the **59 `create mode 100644` lines equal the diff's 59 `A` paths, name for name** |

The commit the capture records, `1626bf2` on branch `proof-the-identity-s-proof-evidence-and-the-harness-records`, is the pull request's head.

---

## §4.6 re-read at the end — recorded, not decided

Read live at the close of this door, from the raw API and never from memory. **§4.6 condition 1 is my own verdict and I do not read it here.**

**Condition 2 — ten check runs, every one `completed|success`.** `gh api repos/librationhq/platform/commits/1626bf2c967f054a17a1e6c48feed0abb3eac89a/check-runs`: `total_count` **10**, and all ten `completed` / `success` —

| check run | status |
|---|---|
| `success-condition (the oracle)` | completed / success |
| `the door (libration-door)` | completed / success |
| `AI code review (advisory)` | completed / success |
| `console witnesses (vitest)` | completed / success |
| `shard 1 of 6` … `shard 6 of 6` | completed / success (six) |

`success-condition (the oracle)` is among them and green, which §4.5 says is the one that matters most.

**Condition 3 — state, merge state, and the reviews.** `gh pr view 145 --json state,mergeStateStatus` reads exactly **`OPEN`** · **`CLEAN`** (`mergeable: MERGEABLE`, `isDraft: false`).

The reviews rule is **live**, read from the **parent** protection object (`gh api repos/librationhq/platform/branches/main/protection`) and never from the reviews sub-resource, which returns a phantom object when the rule is absent:

```
required_pull_request_reviews:
  required_approving_review_count: 1
  dismiss_stale_reviews:           true
  require_code_owner_reviews:      false
  require_last_push_approval:      false
enforce_admins: enabled            required_linear_history: enabled
required_status_checks: strict, checks [ success-condition (the oracle) · app_id 15368 ]
```

So the door's `APPROVE` is not merely posted, it is **required**.

**The door's own review on this pull request.** `gh api repos/librationhq/platform/pulls/145/reviews` — the list endpoint — returns **exactly one review**:

| id | author | type | state | commit_id | submitted_at |
|---|---|---|---|---|---|
| **51663·07677** | `libration-door[bot]` | **Bot** | **APPROVED** | `1626bf2c967f054a17a1e6c48feed0abb3eac89a` | **2026-09-10T11:07:08Z** |

One review, so it is trivially the **latest**; it is an **APPROVE**; its author is the GitHub App and **no human account has reviewed**; and its `commit_id` **is the head**, so `dismiss_stale_reviews: true` has nothing to dismiss — it was posted on the pushed head, not before it. There is no later `REQUEST_CHANGES` or `COMMENT` by the App to displace it. Every clause of §4.6 condition 3 holds.

**What it posted, and whether its last line was a verdict.** The review body opens `**libration-door — records door, exit 0 → APPROVE**` and its **last non-empty line is exactly `RECORDS SAFE`** — a verdict, and one the door's own `parse_verdict` accepts. **The strip rule, checked at the source:** `parse_verdict` in `git show a1b6a4f:tools/door.py` takes *"The last non-empty line, exactly"*, strips whitespace, then strips the characters `*`, `_`, `` ` `` and space from **both ends**, and compares against `RECORDS SAFE` / `RECORDS REFUSED` **exactly**; anything else returns `None`, which `exit_code` maps to `COULD_NOT_JUDGE` and the workflow posts as a **COMMENT, never an APPROVE**. So the door cannot approve by accident, and a report with one sentence after its verdict cannot approve at all. This report obeys the same rule.

**Its diff was not over the cap, and I computed that myself rather than reading its claim.** The door builds its brief from `git diff <base>...<head> -- . :(exclude)evidence/captures/` and caps **that** at `MAX_DIFF_BYTES = 800_000`:

- the **whole** diff is **2,369,812 bytes — 2.96× the cap.** Without #144's manifest change this landing could not have been judged at all, exactly as the banner claims.
- the **inlined** diff is **344,127 bytes — 43.0% of the cap, 455,873 bytes under it.** It carries **25 `diff --git` headers**, one per non-manifested path, and no hunk for any `evidence/captures/` path. 25 inlined + 38 manifested = 63.
- and I verified the manifest itself rather than its count: **all 38 manifest lines in the transcript match the tree at head on both the byte size and the sha256**, 0 mismatches, summing to 2,009,931 bytes (the 37 added captures' 1,993,882 plus the README's 16,049 at head).

The transcript's own header reads `_model: fable; effort: xhigh; brief written before the call, per §4.10; manifested: 38_`.

---

## The experiment on this run — `DOOR_MODEL=fable`

`evidence/identity/harness/research/probe-best-after-ci.md` names it: *"The experiment that settles it: one door run with the repository variable `DOOR_MODEL=fable`; a served Fable proves entitlement, an error (exit 2 → COMMENT with the harness's message) proves the lack."*

**The variable, read live.** `gh api repos/librationhq/platform/actions/variables/DOOR_MODEL` → `{"name":"DOOR_MODEL","value":"fable","created_at":"2026-09-10T10:13:43Z","updated_at":"2026-09-10T10:13:43Z"}`. It reads **`fable`**, and it was set about a minute before the fill wrote the banner, so **the banner's `DOOR_MODEL` figure is the variable's live value at fill time**. `.github/workflows/door.yml` passes it as `DOOR_MODEL: ${{ vars.DOOR_MODEL }}` and `tools/door.py` takes `--model` from `os.environ.get("DOOR_MODEL") or MODEL_DEFAULT`, so the run asked for `fable`, not the `best` alias — and the transcript's header confirms it: `_model: fable; effort: xhigh_`.

**What actually served.** The meta line of the posted review, which `tools/door.py` builds from the harness JSON's `modelUsage` keys — *"keyed by the model that actually served"*:

> `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; tokens in/out: 150381/51113; notional API cost as the harness reports it: $5.679812_`

**Both, recorded as facts of this landing.** The variable read `fable`; **`claude-fable-5-1` served**, on the runner, under the `setup-token` credential, in run **34468·683091** (`door`, event `pull_request`, `completed`/`success`, head_sha `1626bf2…`, created 2026-09-10T10:56:42Z). The run exited **0 → APPROVE**, not exit 2 → COMMENT. **So this pull request can merge**, and the experiment's cost to the landing is nil.

**What that settles, and no further.** By the probe's own terms, *"a served Fable proves entitlement"* — **the setup-token credential on the runner can reach Fable.** That is the fact. What it does **not** settle: **why `best` resolved to Opus 5 at 06:49:28Z** four hours earlier. The probe read the entitlement explanation as the more likely one and the headroom explanation (*"Fable's weekly share spent"*) as the less likely; **this run weakens the probe's preferred reading**, because a token that lacks Fable entirely could not have served Fable here. It does not establish the headroom reading either — a share spent at 06:49Z and available at 10:56Z is consistent with both, and a difference between how the `best` **alias** resolves on the setup-token path and how a **named** model resolves on it is a third explanation this run cannot separate from the other two. The probe's own words stand: *"this run cannot distinguish 'the token lacks Fable' from 'Fable was briefly unavailable to that request'."* **I resolve it no further than that**, and I note that the probe's hedge should now be updated, not deleted: what is `NOT VERIFIED` is no longer *whether a setup token can reach Fable at all* — that is answered, yes — but *why the `best` alias did not reach it on that path at that hour*.

`claude-haiku-4-5-20251001` in the same meta line is the harness's own internal side call, as the probe already recorded for the #143 run (*"the Haiku entry is the harness's own side call… the judgement was Opus 5"*); here the judgement was Fable 5.1.

**The banner asserted nothing about a run that had not happened.** §4.8 charges the banner door to flag exactly that, and the banner passes it cleanly: it says only *"the experiment that settles it is one door run with `DOOR_MODEL` set to `fable`, and for this pull request that variable reads fable"* — a fact about a repository variable, true at fill and true now — and **never says what would serve or did serve.** That restraint is the right shape and I record it as such.

---

## The claims I was charged to drive hardest

1. **"Listed, not read."** Verified from the source and the byte counts, not the claim: whole diff **2,369,812** bytes vs a **800,000** cap (2.96×); inlined diff **344,127** bytes (43.0% of cap); 25 inlined paths, 38 manifested, 38 digests all correct. **The banner's "Without that change this landing's diff could not have been judged, and what cannot be judged cannot merge" is true.** Its cost is advisory **A9**.
2. **The flip's two attempts, and the two byte-identical before-objects.** What they prove: both reads carried no reviews rule, so the rule did not exist before the flip; and every field of the before-object still equals `main`'s live protection object today except the added `required_pull_request_reviews`, so the PUT "restated every field as it was" — verified live, not from the body. What they do **not** prove: an empty interval between the two reads (advisory **A7**); and no staged artefact witnesses the **422** itself (advisory **A6**).
3. **"This is the second."** Verified against merge times: #143 merged 07:12:28Z, before the flip at 07:30:08Z; #144 merged 10:11:04Z, the first under it; #145 the second. RUNBOOK step 10 quoted verbatim from `build/identity/RUNBOOK.md`.
4. **The marker's overreach about Q2 is not repeated.** The staged `proof-run-20260909T225355Z.txt` ends `PROOF: … and the landed door posts as the App` in a run whose §4 reads `Q2 DEFERRED`. **The banner does not carry it; the identity README refuses it by name**, and the transcript is left unedited. Observation **O1**, and the best thing in the landing after §3c.
5. **Every hedge the harness records carry.** Traced one by one — the `setup-token` revocation hedge (*"mint again and let the old one expire"*), the "judge without tools cannot establish two of §4.7's six checks" hedge (**and the door run proved it exactly: it marked check 2 NOT ESTABLISHED and check 6 NOT AVAILABLE — two, precisely the two**), the `NOT VERIFIED` on reaching Fable, the four `COULD NOT VERIFY` families in the two research reports. **Softened nowhere**, with one exception of a single word, advisory **A8**; and one universal stated more loosely in the banner than in the commit, advisory **A2**.
6. **The strip rule.** Read at the source and stated in §4.6 above; this report obeys it.

---

## The accounting

**What I could not verify.** One thing: **the HTTP 422 and its quoted GitHub message** (advisory A6). The refused *request* body is in evidence; the refused *response* is not, and no capture, log or JSON in the landing carries the status line. Everything else the door run listed as COULD NOT VERIFY, I closed — **eleven of its twelve**: the 2,310,273 staged bytes, the `7fb0a2e1…` digest, the 3 Actions secrets, "45 before it", "243 files", the 23/7/4 verdict split and the 23 pull requests, the captures README's two changed regions, "for this pull request that variable reads fable", "of every landing since" (tested exhaustively; the door's `land-capture-evidence-6.txt` worry is unfounded — observation O4), the key rotation of item 11, and "and no other — GitHub's rule" (**`gh api repos/librationhq/platform/collaborators` returns exactly one collaborator, `DeepankerSeth`, admin — who is also this pull request's author, and GitHub does not let an author approve their own pull request; with `enforce_admins: true` there is no admin bypass either, so the App is the only identity that can supply the one required approving review**).

**What I got wrong and corrected mid-door.** Three things. (i) I first read the door's ground G3 as exempting the banner and nearly repeated that; counting the banner's own enumeration showed it sums to 8 like the commit's — advisory A3 is a correction to the door run's report, not a restatement of it. (ii) I first treated `exchange/RULINGS_2026-09-08.md`'s absence as this landing's defect; grepping the tree showed nine already-landed files cite it and that records door #139 recorded the same gap — it is observation O3, not an advisory. (iii) I first read "his three attempts stopped at its pre-flight" as the landing's looseness; reading ruling item 8 showed the phrase and its causes are the founder's own record's — observation O2.

**Every number with its definition.** *Paths*: lines of `git diff --name-status a1b6a4f..1626bf2`. *Staged bytes*: `git cat-file -s` summed over the 59 `A` blobs at head. *Captures' bytes*: the same over the 37 under `evidence/captures/`. *Inlined diff*: `git diff a1b6a4f...1626bf2 -- . ':(exclude)evidence/captures/'`, measured in bytes of its UTF-8 encoding, which is what `tools/door.py` caps. *Verdict split*: `"== RESULT: GREEN"` / `"RESULT: RED"` / neither, over the 34 added `land-capture-*.txt` blobs at head. *Distinct pull requests*: the `pull/(\d+)` set across those 34. *`land-capture-*` before/after*: `git ls-tree -r --name-only` at `a1b6a4f`, plus the 34. *`evidence/` files*: `git ls-tree -r --name-only a1b6a4f | grep -c '^evidence/'`. *App reviews*: the fill script's own GraphQL over the last thirty pull requests, re-run. *Advisories*: A1–A9, mine, none blocking.

**What this door did not do.** I ran no spine DB suite. I did not open `sheets/`, either founder lane, any `DOSSIER`, `crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs`. I did not touch the working repository — every measurement is from the clone at `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-proof-clone`, fetched from `gh pull/145/head`. I left no `__pycache__`. I edited one file: this one.

---

## Ledger

| § | check | verdict |
|---|---|---|
| 4.7 · 1 | Shape | **PASS** |
| 4.7 · 2 | The doored files are the doored bytes | **PASS** |
| 4.7 · 3 | Banner facts and attributions | **PASS** — 9 advisories, 0 blocking |
| 4.7 · 4 | Commit = PR | **PASS** |
| 4.7 · 5 | Nothing of the founder's | **PASS** |
| 4.7 · 6 | The capture | **PASS** |

**Six of six PASS. Nine advisories (A1–A9), six observations (O1–O6), no blocking ground.** Not one number, path, ordinal, digest, date or sum in the banner, the commit message, the log entry or the two re-derived READMEs is established false; the nine advisories are wording, enumeration, pinning and mechanism findings whose substance the landed records disclose in full, and four of them (A1–A4) are the door run's own grounds re-driven with tools — two concurred, one corrected, one resolved. §4.6's other two conditions read clean at the close: ten check runs green, `OPEN`·`CLEAN`, and the App's `APPROVE` on the head commit, latest and required.

RECORDS SAFE
