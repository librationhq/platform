# Records door — pull request #152, "the manifest2 landing's remaining door reports enter the record" (landing B4)

**The door:** a read-only checker that made none of this. I opened the founder's checkout, the campaign directory, and GitHub; I wrote one file, this one.

**Model:** Opus 5 — exact model id `claude-opus-5[1m]`, 1M-token context. **Effort:** maximum. **Harness:** Claude Code (Claude Agent SDK subagent). No model call was made by me to any other model.

**Range:** `1ee4b42…c0e5835`. **Base:** `main` at `1ee4b425174fe3f590525ebed94962983bc9bb65`. **Head:** `c0e5835eca63c45c1b243f34c12e0d5112264a3e`.

---

## §4.7 is `main`'s text, and this landing leaves it alone

I read the merge conditions from `git show main:exchange/THE_HANDOFF.md`, §4.7 at line 1137, §4.6 at line 1107 — not from any copy in `build/` and not from memory.

`git diff --stat 1ee4b42...c0e5835 -- exchange/THE_HANDOFF.md` returns **empty**. The file is not in this landing's diff at any path. **The rubric I am judged by is not one this landing could have moved**, which is the only reason reading it from `main` is worth anything.

---

## Fact 1 — Shape — **HOLD**

### 1a · The diff touches exactly the expected paths, and nothing else

`git diff --name-status 1ee4b42...c0e5835` gives **5** paths, and the diff carries these 5 and no sixth:

| status | path | +/− |
|---|---|---|
| `A` | `evidence/doors/banner-door-manifest2.md` | +827 / −0 |
| `A` | `evidence/doors/records-door-148.md` | +750 / −0 |
| `M` | `fix_plan.md` | +124 / −0 |
| `M` | `session/HANDOFF_LOG.md` | +50 / −0 |
| `M` | `evidence/doors/README.md` | +6 / −6 |

**5 files changed, 1,757 insertions, 6 deletions** — `git show --stat c0e5835` agrees with `git diff --numstat` path by path. The two additions are the package; the other three are the landing's own paperwork, exactly as the banner declares. Nothing under `evidence/captures/` is touched, so the door's inlined diff and the full diff are the same 134,363 bytes.

### 1b · `fix_plan.md` is append-only in the strict sense

Not merely "zero deletions" — **every base line present in order**. `git show 1ee4b42:fix_plan.md` is 21,037 lines; walking the head file once and consuming base lines greedily, **all 21,038 split elements match as a subsequence, in order, with no gap**. Deletions in the hunk: **0**. One hunk, `@@ -16,6 +16,130 @@`.

### 1c · The inserted block is one blockquote directly under the `## Now` anchor

At `c0e5835`, line 17 of `fix_plan.md` is `## Now (top unchecked item = next pass's work)`, line 18 is blank, and line 19 begins `> **⟢ 2026-09-11 · THE MANIFEST2 LANDING'S REMAINING DOOR REPORTS ENTER THE`. That is the banner's own first bytes, unwrapped from `build/banner-evidence5.txt`. **One blockquote, directly under the single `## Now` anchor.** The window's own read-back agrees: *"banner inserted at the top of ## Now"*, *"banner present whole and wrap-safe: 1"*.

The insertion ends with **two** blank lines before the previous landing's banner where the base had one. Cosmetic; it does not disturb "one blockquote directly under the anchor". This is the CI door's Ground E and it stands as an advisory — see finding 5.

### 1d · One appended `session/HANDOFF_LOG.md` entry, of type `landing`

Hunk `@@ -516,3 +516,53 @@`, 50 added, 0 removed, no trailing context: appended at end of file, 518 → 568 lines. Exactly **one** `## ` header is added: `## 2026-09-11T10:07:18+0530 · claude-code · landing` — type **`landing`**. The entry is **586 words**, which is the figure the window generated and checked before writing (*"log entry generated and checked (586 words), type `landing`"*), and which I re-counted over the added lines independently.

Stronger than append-only: `git show 1ee4b42:session/HANDOFF_LOG.md` is **33,587 bytes** and is a **strict byte prefix** of the head file's **37,113** — `head -c 33587` of the head compares equal. **3,526 bytes appended, zero bytes disturbed.**

### 1e · The 6 deletions, located, and whose hand made them

All **6** removed lines live in **`evidence/doors/README.md`**, and every one is a count or roster line the shared generator re-derives from the directory as it then stands — not landed prose edited by hand:

| # | the line that went | what replaced it |
|---|---|---|
| 1 | the per-file provenance sentence, "of the **63** files, **36** were written by the door itself" | 65 / 38 |
| 2 | "**63 files, measured 2026-09-11.**" | 65 files |
| 3 | `\| records doors \| 19 \| …` roster row | 20, with `records-door-148` added |
| 4 | `\| banner doors \| 21 \| …` roster row | 22, with `banner-door-manifest2` added |
| 5 | "**19 + 21 + 11 + 5 + 4 + 3 = 63.**" | 20 + 22 + 11 + 5 + 4 + 3 = 65 |
| 6 | "**63** lines, one per door file" | 65 |

The window states the mechanism and I confirm the arithmetic: *"doors README re-derived: 65 files, 38 door / 10 coordinator / 17 unestablished"*. 20 + 22 + 11 + 5 + 4 + 3 = **65**, and 38 + 10 + 17 = **65**. Both splits close on the same total. The generator's own pre-proof ran on a mirror of the after-state before a byte was copied (digest `d5febb9b09a38cab`) and again after.

**The count line is true against the directory.** `git ls-tree --name-only c0e5835 evidence/doors/` filtered to `*.md` and excluding `README` gives **65**.

---

## Fact 2 — The doored files are the doored bytes — **HOLD**

The CI door recorded this as **NOT ESTABLISHED** because its brief carried no repository and no `build/`. I have both. It is established.

### 2a · Both pinned files hash to their pins at the landed commit

`build/evidence5-package-pins.txt` (254 bytes, 3 lines), first line `main  1ee4b425174fe3f590525ebed94962983bc9bb65`, then **2** pins. `git show c0e5835:<path> | shasum -a 256`:

| path | pin (full 64) | at `c0e5835` | |
|---|---|---|---|
| `evidence/doors/banner-door-manifest2.md` | `27e051b130a4ee09d6478696265ec119b2ec772ad5f587d298fb2fa3db41862b` | same | ✓ |
| `evidence/doors/records-door-148.md` | `b3a93dec485a522967f3c12f1764c7009815065fe6f106adfa5c805fec52b4ce` | same | ✓ |

**2 of 2 match as full 64-character digests**, not as prefixes. The banner's stated first-16s — `27e051b130a4ee09`, `b3a93dec485a5229` — are the same digests truncated, so name and digest agree together, which is what the window checks and refuses on.

### 2b · Both carried reports are byte-identical to their sources under `build/manifest2/doors/`

| report | landed bytes | source bytes | `cmp` |
|---|---|---|---|
| `banner-door-manifest2.md` | 58,834 | 58,834 | **identical** |
| `records-door-148.md` | 52,956 | 52,956 | **identical** |

**Nothing was dotted, nothing was inserted, no note was added in copy.** 58,834 + 52,956 = **111,790** — the banner's "111790 bytes of records", to the byte. The CI door could only say this was "consistent in order"; measured, it is exact.

The middle dots inside `records-door-148.md` are that door's own bytes — 19 runs matching `[0-9]{5}·[0-9]` — and they are present identically in the source. This landing dotted nothing.

### 2c · The three artifact digests, and their doored snapshots

| artifact | bytes | sha256 first 16 | snapshot | |
|---|---|---|---|---|
| `build/banner-evidence5.txt` | 8,354 | `f4c15e6737363141` | `banner-evidence5-as-doored.txt` **byte-identical** | ✓ |
| `build/land-msg-evidence5.txt` | 7,814 | `634af01c5b94d33a` | `land-msg-evidence5-as-doored.txt` **byte-identical** | ✓ |
| `build/evidence5-package-pins.txt` | 254 | `3b8d6dc05455ba9e` | — | ✓ |

Both live files still carry the digests the banner door signed off on — its own table at lines 967–968 reads `f4c15e6737363141` and `634af01c5b94d33a` in both the "stated" and "re-derived" columns. **The bytes that were doored are the bytes that are still on disk**, and the as-doored snapshots prove nothing moved after the verdict.

### 2d · The three doors' last verdicts, read from their own last lines

| door | file | last line |
|---|---|---|
| code | `build/evidence5/doors/code-door-evidence5.md` | **`CODE SAFE`** |
| scripts | `build/evidence5/doors/scripts-door-evidence5.md` | **`SCRIPTS SAFE`** |
| banner | `build/evidence5/doors/banner-door-evidence5.md` | **`BANNER SAFE`** |

The scripts door ran seven verdict markers — `SCRIPTS REFUSED` (718), `SCRIPTS SAFE` (901), `SCRIPTS REFUSED` (1078), then `SCRIPTS SAFE` at 1223, 1402, 1592 and **1738, its last**. The banner door **refused twice** — `BANNER REFUSED` at 609 and again at 948 after the DELTA ROUND judging DELTA 13's cures — and then in **DELTA ROUND 2**, judging DELTA 14's cures, returned **`BANNER SAFE`** at 1188, closing on *"I have nothing left to refuse."* Its verdict re-measures the same bindings I did: *"the message digest `634af01c5b94d33a`, the pins' set digest `84722e2d296d8fc3`, `main` at `1ee4b42`"*, and *"the cap has 665,637 bytes of headroom"* — 800,000 − 134,363 = **665,637**, exact.

**Two refusals of the same banner is a HOLD under §4.8b.** They are two refusals of successive *drafts* cured between rounds, each re-checked by the same door that refused, which is the cure path §4.8b prescribes; the third round found nothing. I record the count because §4.8b makes it a founder-facing number, and I record that the door itself did not call a HOLD.

### 2e · The maker's deltas

`build/evidence5/MAKER-REPORT.md`, 79,663 bytes, carries top-level DELTA sections **2, 4, 7, 8, 9, 10, 11, 12, 13 and 14**, with SUPERSEDED INDEX blocks after 4, 7, 10, 13 and 14, and corrections appended after DELTA 14. The last index supersedes, among others, the diff figure **134,070 → 134,363** — which is the number I measure — and records a clause that was *"tabled without being driven"* until DELTA 14 drove it. The maker corrected its own record rather than restating it.

---

## Fact 3 — Banner facts, sentence by sentence — **HOLD**

Every count, ordinal, PR number, sha, byte count and date in `build/banner-evidence5.txt`, against its evidence:

| claim | my measurement | |
|---|---|---|
| "2 files are added under `evidence/doors/`" | 2 `A` paths, both `new file mode 100644` | ✓ |
| "**5 paths in all**" | 5 | ✓ |
| "111790 bytes of records" | 58,834 + 52,956 = **111,790** | ✓ |
| "no landed line is edited by any of them" (the 2 reports) | both `+N/−0`; all 6 deletions are in the README | ✓ |
| "one entry is **appended** to `session/HANDOFF_LOG.md`" | 1 header, strict byte prefix, 3,526 bytes appended | ✓ |
| "`evidence/doors/README.md` is **rewritten in place**" | `M`, 6 lines replaced by the generator | ✓ |
| "Measured on `main` at `1ee4b42`" | base is `1ee4b425174f…` | ✓ |
| "the land message is `634af01c5b94d33a`" | sha256 of `build/land-msg-evidence5.txt` | ✓ |
| "the pins digest is `84722e2d296d8fc3`" | the `{path: digest}` **SET** digest — see finding 1 | ✓ |
| per-file sha256 first 16, `27e051b130a4ee09` / `b3a93dec485a5229` | both, as full digests at the commit | ✓ |
| "1 records door and 1 banner door", placed by the generator's prefix rules | records 19→20, banner 21→22 | ✓ |
| doors README's 63 → 65, and 36 + 10 + 17 → 38 + 10 + 17 | both splits sum to 65; directory holds 65 | ✓ |
| "0 telephone hits over the package" | the repo's own `PHONE`: **0 hits, 0 bare runs** — fact 5 | ✓ |
| "2 occurrences of the one address the guard already pins under `evidence/`" | **exactly 2**, both in `records-door-148.md`, 0 in the other four paths | ✓ |
| "6 occurrences of the 6 spellings of the never-open wall … inside 2 of these reports" | **exactly 6**, in **2** reports — see finding 2 | ✓ |
| "none of these falls inside a longer word such as `os.environ`" | `os.environ` contributes **0** to the 6 | ✓ |
| "No staged file quotes the fill-marker token shape at all" | window: *"0 token name(s) quoted by 0 of them (none)"* | ✓ |
| "no staged path is behind a wall" | none of the 5 is under any wall — fact 5 | ✓ |
| "That pull request has merged as `4133a2b`, which `main` at `1ee4b42` carries" | `git merge-base --is-ancestor 4133a2b 1ee4b42` → **exit 0** | ✓ |

**The ancestry sentence is the one the whole landing turns on**, because the room this package held could only be filled once #148 merged. `4133a2b` is `main@{3}` in the reflog and an ancestor of `1ee4b42`; the file that filled the room, `records-door-148.md`, is carried here. The banner's own guard on that room — *"the fill carries a declared set and checks it both ways"* — is corroborated by the window: *"adds-only: 2 staged path(s), every one absent from main, every one a report"* and *"doors: 2 carried report(s) — 1 banner doors, 1 records doors — every one placed by the generator's own extracted rules and declared"*.

---

## Fact 4 — Commit = PR — **HOLD**

### 4a · The commit message is the doored land message

`git log -1 --format=%B c0e5835` is **7,815** bytes; `build/land-msg-evidence5.txt` is **7,814**. Appending one `LF` to the land message compares **byte-identical** to the commit message. The single byte is git's own trailing newline from `%B`, not content. **The commit message is the doored land message, to git's own trailing newline.**

### 4b · The PR body is that body, less the subject

The commit message minus its first two lines (subject + blank) is **7,740** bytes and compares **byte-identical** to `gh pr view 152 --json body`. Not "modulo trailers" — **both trailers are present on both sides**, which is stronger than §4.7 requires.

### 4c · The subject is the title

PR title: `evidence: the manifest2 landing's remaining door reports enter the record`. Commit subject: the same string, character for character. Line 1 of `build/land-msg-evidence5.txt`: the same string. **The CI door recorded this as NOT AVAILABLE because the PR title was not in its brief; it is available to me, and it matches.**

### 4d · The trailers

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

Both present, in that order, on the commit and in the PR body. §4.9 asks for exactly these two.

---

## Fact 5 — Nothing of his — **HOLD**

### 5a · No `-` line carries ⌁ or ⚑

**6** `-` lines in the whole diff, all in `evidence/doors/README.md`, all generator count lines. Grepping those 6 for ⌁ and ⚑: **0**. `fix_plan.md` and `session/HANDOFF_LOG.md` have no `-` line at all, so the marks standing in `fix_plan.md` cannot have been disturbed — a file with zero deletions cannot lose a mark.

**Recorded, not a ground:** the CI door noted that two *added* lines inside `records-door-148.md` carry ⌁ and ⚑ as codepoint labels of a scan, inside a fenced code block. I confirm they are in the added text and not on any removed line. §4.7's check keys on `-` lines; none carries them.

### 5b · No sealed and no never-open path

Each of the 5 paths tested against `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`, `crucible/ANSWERS*`, `.env`: **none matches**. The window checked wider and agrees: *"no sealed path (12 checked) and no never-open path in the package (4 walls, 2 name substrings)"*.

### 5c · No blank is filled

The log entry's "what is next" answers nothing reserved to the founder. No founder-owned blank appears in the diff. The window's placeholder guard: *"every staged file is under evidence/doors/, the verbatim record; 0 token name(s) quoted by 0 of them (none)"*.

### 5d · The repository's own PHONE pattern, driven

I extracted `packages/spine/pii.py` **at `c0e5835`** into scratch, executed it, and ran its own compiled `PHONE` and `ALLOWED_PHONE` over all **1,757 added lines (126,503 bytes)** — the module's own logic (`for hit in PHONE.findall(data): if not ALLOWED_PHONE.search(hit)`), not a regex of mine:

```
PHONE.findall total hits : 0
bare (not ALLOWED_PHONE) : 0
```

**0 bare runs**, as §4.7's brief requires and as the banner claims. The module's `non_fictional_pii` over the same corpus returns `['email']` and nothing else — the **2** occurrences of the attribution no-reply address, both inside `records-door-148.md`. `registered_email` is `False` for that domain because the register admits fiction domains only, so the allowance is the **window's** carve-out for `evidence/`, which the window states in its own words: *"person-data: 0 telephone hits over 2 staged files; 2 occurrence(s) of the one address pinned under 'evidence/'"*. The banner's phrasing — "the one address the guard already pins under `evidence/`" — is that carve-out, not a claim that the register admits the domain. The gate's `pii-lint` check (`test_fictional_register` + `test_pii`) **passed**.

---

## Fact 6 — The capture — **HOLD**

The CI door recorded **NOT AVAILABLE**; no capture was in its brief. I have both captures.

`captures/land-capture-evidence5.txt`, 52,564 bytes, **one complete run**:

| what §4.7 asks | measured |
|---|---|
| `RESULT: GREEN` | **1** — line 437, `== RESULT: GREEN ✅ ==` |
| `BINDING HOLDS` | **2** — line 11 (*before* verification) and line 438 (*after*), each "working tree ≡ index, except the 0 declared held path(s)" |
| the PR number | **one** `pull/152`, line 452. Line 446 is a `remote:` hint whose URL wrapped at `pull/`; it names no number |
| `DO NOT LAND` | **0** |
| index tree = `<commit>^{tree}` | capture line 12: index tree `4ad71f260c433869fc13bf2cf5ce64c25ab59921`; `git rev-parse c0e5835^{tree}`: **the same** |

**The binding closes.** The tree that was verified is the tree that was committed, and it is the tree at the head of the PR.

The capture also records **5 dirty paths staged** — the same 5, by name — and commits `5 files changed, 1757 insertions(+), 6 deletions(-)` with `create mode 100644` for both additions, which is `git`'s own witness that neither existed on `main`.

`captures/window-evidence5.txt`, 3,015 bytes, **one window, opened once**, closing:

```
   dirty paths: 5  (expected 5 = 2 package + fix_plan + HANDOFF_LOG + doors README)
…
READY — gate with:
```

**READY at dirty 5.** The window's read-back independently confirms `fix_plan: +124 -0  (removed must be 0)`, *"all 2 copied file(s) are byte-identical to the staged package"*, and *"doors README says 65; the directory holds 65"*.

**One fact recorded, already adjudicated:** the window's pre-gate line reads *"session.py verify (pre-gate, informational): 63 of 64 checks hold; 1 FAILED."* That figure is **identical in all four evidence windows** (`window-evidence2` through `window-evidence5`), and the scripts door measured it on the committed landed tree and on a pristine clone: *"63 of 64 — identical to the pristine baseline"*, repeated at eight places in its report. **It is the repository's resting state, not something this landing introduced**, it is marked informational by the tool itself, and the gate that follows it returned GREEN. Not a finding against this landing.

---

## Fact 7 — The model that judged — **HOLD, RECORDED, SUPERLATIVE NOT ASSERTED**

### 7a · The meta line, from the harness's own answer

The door's review body carries it at line 7, verbatim:

> `_harness: claude; model served: claude-haiku-4-5-20251001, claude-fable-5-1; effort requested: xhigh; tokens in/out: 62502/42863; notional API cost as the harness reports it: $3.442891_`

**Model served: `claude-haiku-4-5-20251001, claude-fable-5-1` — two models. Effort requested: `xhigh`.** This is `door.py`'s composition from the harness's own JSON after the call returns, which is the thing §4.7 keys the fact on. It is *not* the request; the door's own §7 says so plainly, and says it could not read its own meta line from inside the run: *"Model served: NOT ESTABLISHED. Effort requested: NOT ESTABLISHED."* **The door refused to assert what it could not see, and the artifact carries it.** I read it from the outside and record it.

### 7b · The variables, read live

`gh variable list --repo librationhq/platform`, run by me today:

```
DOOR_EFFORT         xhigh   2026-09-10T06:02:33Z
DOOR_HARD_TIMEOUT   2800    2026-09-10T06:02:32Z
DOOR_MODEL          fable   2026-09-10T10:13:43Z
```

**None is empty**, so none is the program's own fallback. **None was re-pointed for this landing** — all three carry their 2026-09-10 timestamps, unchanged across #150, #151 and #152. §4.7's other branch does not apply: there is no re-pointing to explain.

### 7c · The ledger, and what I refuse to assert

| PR | meta line's `model served:` |
|---|---|
| #146–#149 | `claude-haiku-4-5-20251001, claude-fable-5-1` (per records-door-149/150, as records-door-151 tabulated) |
| #150 | **`claude-opus-4-8`** — records-door-150's finding 1 |
| #151 | `claude-fable-5-1` |
| **#152** | **`claude-haiku-4-5-20251001, claude-fable-5-1`** |

**This run's served list is the same two-model list #146–#149 carried.** `claude-fable-5-1` is in the family `DOOR_MODEL=fable` names, so the pin is visible in the served list; a `claude-haiku-4-5` is also named, and the artifacts do not say what each was used for. I do not infer a split of the work between them from a comma.

Records-door-150's account, quoted from its own text and not paraphrased: *"the run asked for `fable` and the harness served `claude-opus-4-8`"*, and *"the resolution path from `fable` to `claude-opus-4-8` is **NOT RETRIEVABLE** from this landing's artifacts."* **I do not extend that finding to this run in either direction** — #152's list is not #150's, and nothing here explains #150.

**Whether the served models at `xhigh` were the most capable the harness could reach on that path that day: the artifacts do not enumerate the harness's roster, and I do not assert the superlative — in either direction.** §4.7 forbids asserting it without evidence and the record supplies none either way. What the record does establish is that the variables were unchanged, that `xhigh` is the effort ruling 7's second-highest band allows, and that the meta line was there to make any substitution visible. Per §4.7, *"a substitution recorded is not a refusal"*.

---

## Check-runs — 10, all SUCCESS

Read from the raw API at the head sha, `repos/librationhq/platform/commits/c0e5835…/check-runs` — `total_count: 10`, never from a watch exit (§4.5):

| id | name | status | conclusion | app |
|---|---|---|---|---|
| 103155196020 | AI code review (advisory) | completed | success | github-actions |
| 103152539533 | console witnesses (vitest) | completed | success | github-actions |
| 103152539888 | shard 1 of 6 | completed | success | github-actions |
| 103152539692 | shard 2 of 6 | completed | success | github-actions |
| 103152539871 | shard 3 of 6 | completed | success | github-actions |
| 103152539854 | shard 4 of 6 | completed | success | github-actions |
| 103152540101 | shard 5 of 6 | completed | success | github-actions |
| 103152539757 | shard 6 of 6 | completed | success | github-actions |
| 103155178441 | success-condition (the oracle) | completed | success | github-actions |
| 103152537951 | the door (libration-door) | completed | success | github-actions |

**10 of 10 `completed` | `success`.** The tally over the ten is a single bucket. The door's own check ran 04:57:00Z → 05:05:55Z. `required_status_checks.contexts` is `["success-condition (the oracle)"]`, and that one is green.

---

## Reviews — one, and it is the App's

`gh api repos/librationhq/platform/pulls/152/reviews` returns a list of length **1**. There is no earlier review left behind by a re-run, so "most recent" and "only" are the same review here:

| # | id | author | type | state | submitted | on commit |
|---|---|---|---|---|---|---|
| 1 | 51751·40847 | `libration-door[bot]` | **Bot** | **APPROVED** | 2026-09-11T05:05:52Z | `c0e5835…` |

**Every review present is by the GitHub App `libration-door`, and the door's most recent review is an `APPROVE`.** No human account has reviewed. `reviewDecision: APPROVED`. The review is on the head commit, so `dismiss_stale_reviews` cannot have staled it.

**The door's verdict, from its own last line: `RECORDS SAFE`.** Its report is 17,231 bytes and works all seven facts. Four of them it closed as **NOT ESTABLISHED / NOT AVAILABLE** rather than asserting them — fact 2, fact 6, fact 7, and the PR title under fact 4 — because its brief carried the diff, one commit message and the PR body, and no repository, `build/`, capture or `gh`. **All four are closed by measurement in this report.** It raised five advisories, A–E, and no blocking ground.

**§4.6's third condition, read live:** `state: OPEN`, `mergeStateStatus: CLEAN`, `mergeable: MERGEABLE`. And a change worth recording: `gh api repos/librationhq/platform/branches/main/protection` **now carries `required_pull_request_reviews`** (`required_approving_review_count: 1`, `dismiss_stale_reviews: true`). Under §4.6 that flips the door's `APPROVE` from *passing* to *required* — and it is present, it is the App's, it is the latest, and it is on the head commit, so the condition is satisfied either way. Neither records-door-150 nor records-door-151 recorded a protection reading, so **I cannot say when this was set** and I do not claim it is new.

---

## Commit facts

| fact | measured |
|---|---|
| head | `c0e5835eca63c45c1b243f34c12e0d5112264a3e`, **1 commit** on the branch |
| base | `main` at `1ee4b425174fe3f590525ebed94962983bc9bb65`; `1ee4b42` is an ancestor of `c0e5835` |
| tree | `4ad71f260c433869fc13bf2cf5ce64c25ab59921` = the capture's verified index tree |
| paths | 5 — 2 adds under `evidence/doors/`, plus `fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/README.md` |
| `fix_plan.md` | +124 / −0, one hunk, all 21,037 base lines in order, opens with the banner's bytes at the top of `## Now` |
| `session/HANDOFF_LOG.md` | +50 / −0, one `landing` entry, 586 words, base a strict byte prefix |
| `evidence/doors/README.md` | +6 / −6, all 6 deletions the generator's own rewrite, each located in 1e |
| subject | = land message line 1 = PR title |
| trailers | `Co-Authored-By: Claude Fable 5.1 …`, `Claude-Session: …session_01YFfPWDSsYgctqBHAZnwTs1` |
| pinned files | 2 of 2 hash to their pins as full 64-character digests |
| carried reports | 2 of 2 byte-identical to `build/manifest2/doors/`, 111,790 bytes |
| walls | 0 sealed, 0 never-open paths; 6 wall spellings quoted inside 2 reports |
| marks | 0 of the 6 removed lines carry ⌁ or ⚑ |
| PII | `PHONE`: 0 hits, 0 bare runs over 1,757 added lines |
| doors README count | says 65; the directory at the commit holds 65 |
| diff size | **134,363 bytes** outside `evidence/captures/` (and in total — nothing under that prefix is touched), against the door's `MAX_DIFF_BYTES = 800_000`: **665,637 bytes of headroom**, 16.8 % of the cap used |

---

## Ceremony facts

**The two accidental writes.** The founder's checkout was written to **twice by mistake on 2026-09-11** during the A/C door rounds, and both are disclosed in writing by the hands that made them. `records-door-148.md` — carried by *this* landing — records both, and its own words are the record: *"The founder's checkout was written to **twice** by mistake during the door rounds on 2026-09-11, both times put back the same minute, both disclosed in writing by the hand that did it. Both predate this landing's own window."* It quotes the first hand's restoration — *"no `git stash` (`git stash list` is **0**), no `reset`, no `clean`, nothing else touched … **byte-identical to `HEAD`** … 0 lines, `HEAD` → `2961a1f…`"* — and the second, recorded also in `records-door-147.md`: *"Restored the same minute with `git checkout -- <six paths>` (no stash/reset), verified byte-identical to HEAD, 0 dirty, main at 2961a1f."* Both were restored **byte-identical**, both at `main` = `2961a1f`, which is `main@{5}` — **five fast-forwards before this landing's base** (`2961a1f` → `68f5d7a` → `4133a2b` → `3e16142` → `6d87a05` → `1ee4b42`; `git rev-list --count 2961a1f..1ee4b42` = 5). Neither could have reached these bytes.

**The window.** Opened **once** on the checkout, one capture, READY at **5** dirty. No second window, no re-open.

**No stash.** `git stash list` in the founder's checkout: **0 lines**, at my open and at my close.

**`main` moved only by fast-forwards.** `git reflog show main`, the five most recent, oldest first: `68f5d7a` (`main@{4}`), `4133a2b` (`main@{3}`), `3e16142` (`main@{2}`), `6d87a05` (`main@{1}`), `1ee4b42` (`main@{0}`) — every entry `pull --ff-only: Fast-forward`, and no `reset`, `commit`, `merge` or `checkout` entry among them. The five are exactly the five named in my brief, in that order. `4133a2b` — the #148 merge the banner's room sentence turns on — is among them and is an ancestor of `1ee4b42`.

---

## Findings

**1 — The banner's "pins digest" is the SET digest, not the file digest. Severity: NONE (clarification).**
The banner reads *"the pins digest is `84722e2d296d8fc3`"*. The sha256 of `build/evidence5-package-pins.txt` as a file is **`3b8d6dc05455ba9e`**. Both are true of different objects, and the banner names the right one: `84722e2d296d8fc3` is the sha256 of the pins file **less its `main` line** — the `"<sha256>  <relpath>\n"` join over the staged files in sorted order. I re-derived it: `tail -n +2 build/evidence5-package-pins.txt | shasum -a 256` → **`84722e2d296d8fc3`**, exactly. The code door describes the same construction (*"`"<sha256>  <relpath>\n"` per staged file in sorted order"*), the banner door calls it *"the pins' set digest"* and re-derived it independently, and the **window re-derives it and would refuse on a mismatch**: *"banner bindings: it carries … the pins' `84722e2d296d8fc3`"*. **No defect.** I raise it because the CI door marked this row **NOT VERIFIABLE** for want of the file, and because the two digests are easy to read as a contradiction when they are a file and a set.

**2 — The CI door's Ground A does not survive measurement; the banner's count is exact. Severity: NONE (advisory closed in the banner's favour).**
The CI door recorded: *"banner/commit/PR: wall-spelling count '6 occurrences' vs my 15 total (6 distinct); not reconciled, tuple unreadable — ADVISORY"*. It hedged the ground itself — **tuple unreadable** — because `tools/session.py` was not in its brief. I read the tuple at the landed commit: `NEVER_OPEN = ("/sheets/", "/exchange/founder-lane/", "/exchange/sealed-lane/", "/crucible/ANSWERS")` and `NEVER_OPEN_SUBSTR = ("DOSSIER", ".env")`, the set line 591 joins and enforces. Counted as strings over both carried reports: `DOSSIER` **3** (1 + 2), `.env` **3** (1 + 2), the four path spellings **0** each — **total 6, across 2 reports**, with `os.environ` contributing **0**. The banner's *"6 occurrences of the 6 spellings … inside 2 of these reports"* is **exact**, and its rider *"none of these falls inside a longer word such as `os.environ`"* is exact too. The window's own guard agrees (*"6 wall NAME(s) quoted inside the reports"*). **Ground A is closed.** I carry the door's hedge verbatim rather than reporting it as a defeated claim: it never asserted 15 against a readable tuple.

**3 — The served model is a two-model list, and it is recorded, not judged. Severity: NONE (recorded, per §4.7).**
`model served: claude-haiku-4-5-20251001, claude-fable-5-1`, effort `xhigh`. `DOOR_MODEL=fable`, `DOOR_EFFORT=xhigh`, `DOOR_HARD_TIMEOUT=2800`, none empty, none re-pointed. The list matches #146–#149's; it is not #150's `claude-opus-4-8` and not #151's lone `claude-fable-5-1`. **I do not assert the superlative in either direction**, and I do not carry #150's substitution finding forward. §4.7: *"a substitution recorded is not a refusal."* This is the row a founder reading the four evidence landings in sequence will want, which is why it is a numbered finding and not a footnote.

**4 — Four of the CI door's seven facts were NOT ESTABLISHED for want of evidence, not for want of rigour. Severity: NONE (scope; all four closed here).**
Fact 2, fact 6, fact 7 and the PR title under fact 4 were beyond its brief — it had the diff, one commit message and the PR body, and no repository, `build/`, capture or `gh`. It said so in its opening paragraph and refused to assert any of them. **All four are established in this report**: 2 of 2 pins match as full digests and both reports are byte-identical to their sources; the capture is one GREEN run with the binding twice and the index tree equal to the commit's; the meta line is read and recorded; the title equals the subject. **This is the shape §4.7 wants** — a door that marks the boundary of its evidence, and a second reading that crosses it.

**5 — The CI door's advisories B, C, D and E stand on the landed bytes. Severity: ADVISORY (wording and sequencing in the paperwork; no landed line of anyone else's is touched).**
Each verified against the landed text, with the door's own hedges carried:

- **B** — the banner, commit body, PR body and log entry narrate the manifest2 records door as *"written only after that landing's pull request merges"* (verbatim in `build/banner-evidence5.txt`). The carried `records-door-148.md` reads as written against an **open** PR. The door's hedge, carried verbatim: *"the merge instant is not in this diff, and I cannot exclude that the door's write completed after a remote merge it did not read."* **The substantive claim holds** — `4133a2b` did merge and `main` at `1ee4b42` carries it, which I confirmed — and it is the *account of the sequence* that does not match the carried file's own text.
- **C** — `session/HANDOFF_LOG.md`: *"the tree's own person-data guard was driven over every one of the two reports and reds none of them, so this landing carries no dotted id and no redaction of any other kind."* The carried `records-door-148.md` contains **19** middle-dot runs of its own. Read as "this landing dotted nothing", the sentence is true and the banner's own phrasing *"ids dotted in copy: 0"* is the precise one; read as "contains", it overstates. Ambiguity in the log entry only.
- **D** — `session/HANDOFF_LOG.md`: *"No landed line is edited by any of this: every path in the package is an addition"*, where 6 README lines are replaced. The **same sentence continues** *"The three paths the window writes besides the package are…"*, disclosing the README rewrite two clauses later, and the banner scopes the claim to the 2 reports where it is exactly true. A nit, as the door graded it.
- **E** — the `fix_plan.md` insertion ends with **two** blank lines where the base had one. Cosmetic, and the same shape `records-door-148.md` recorded for the prior landing.

**None of the five is a blocking ground, none touches a landed line of the founder's, and none moves a byte in either carried copy.** The door that saw them approved on them, and I see nothing it did not that would change that.

---

## Verdict

**Seven facts, seven hold.** The shape is exactly the five expected paths — two additions with zero deletions between them, `fix_plan.md` append-only in the strict sense with all 21,037 base lines present in order and one blockquote opening with the banner's own bytes directly under the single `## Now` anchor, one `landing` entry appended as a strict byte prefix, and all six deletions living in the one README the shared generator re-derives, each located and named. Every doored byte is the byte that landed: **2 of 2 pinned files match their pins as full 64-character digests**, **2 of 2 carried reports are byte-identical to their sources under `build/manifest2/doors/` with nothing dotted and nothing inserted**, 58,834 + 52,956 = **111,790** to the byte, the three artifact digests are `f4c15e6737363141`, `634af01c5b94d33a` and `3b8d6dc05455ba9e`, and both doored snapshots are byte-identical to their live files. Every banner number re-derives on my own measurement — 2, 5, 111,790, 63 → 65, 20 + 22 + 11 + 5 + 4 + 3 and 38 + 10 + 17, **6 wall spellings in exactly 2 reports**, 2 address occurrences, 0 telephone hits, 0 tokens, `4133a2b` carried by `1ee4b42`, and 134,363 diff bytes under an 800,000 cap. The commit message is the doored land message to git's own trailing newline, the PR body is that body less the subject with both trailers intact, and the subject is the title. Nothing of the founder's moved: no mark on any of the six removed lines, no sealed path, no never-open path, no blank filled, and the repository's own `PHONE` pattern finds **zero** bare runs over 1,757 added lines. The capture is one complete GREEN run with `BINDING HOLDS` twice, one `pull/152`, zero `DO NOT LAND`, five dirty against a five-path commit, and an index tree equal to the commit's. Ten check-runs, ten SUCCESS. One review, the App `libration-door`'s, APPROVED on the head commit, verdict `RECORDS SAFE` — now *required* by a branch protection that carries `required_pull_request_reviews`, and satisfied. And the door judged on **`claude-haiku-4-5-20251001, claude-fable-5-1` at `xhigh`**, under variables unchanged since 2026-09-10 and re-pointed for nothing, **with the superlative asserted in neither direction because the artifacts establish it in neither.**

Five findings, **none blocking**: one clarification of a digest that names a set rather than a file, one advisory of the CI door's closed by the tuple it could not read, one recording of the served models, one accounting of the four facts its brief could not reach and this report can, and four advisories on wording and sequencing in the landing's own paperwork that the door which raised them approved on. **I have nothing to refuse.**

---

## ACCOUNTING

**The founder's checkout**, `/Users/deepankerseth/Work/Libration AI Platform`:

| | at my open | at my close |
|---|---|---|
| branch | `evidence-the-manifest2-landing-s-remaining-door-reports-ente` | `evidence-the-manifest2-landing-s-remaining-door-reports-ente` |
| `HEAD` | `c0e5835eca63c45c1b243f34c12e0d5112264a3e` | `c0e5835eca63c45c1b243f34c12e0d5112264a3e` |
| `git status --porcelain` | **0** lines | **0** lines |
| `git stash list` | **0** | **0** |

**Unchanged.** I changed no branch, ran no pull, took no stash, and wrote nothing into it. Every command against it was a read: `show`, `diff`, `log`, `ls-tree`, `rev-parse`, `status`, `reflog`, `stash list`, `numstat`, `merge-base --is-ancestor`.

**GitHub.** Read only: `gh pr view 152 --json …`, `gh api repos/librationhq/platform/pulls/152/reviews` (GET), `gh api …/commits/c0e5835…/check-runs` (GET), `gh api …/branches/main/protection` (GET), `gh variable list`. **Nothing posted. No comment, no review, no merge, no label, no edit.** I did not run `gh pr merge`, and I passed neither `--admin` nor `--auto`.

**The campaign directory**, `/Users/deepankerseth/Work/libration-campaign`: read only, except this report.

**The never-open set.** I opened no `sheets/` path, no `exchange/founder-lane/` or `exchange/sealed-lane/` path, no `DOSSIER`, no `crucible/ANSWERS*`, no `.env`, and nothing under `~/Work/Libration Docs`. The six wall spellings appear in this report only as strings I extracted from `tools/session.py` at `c0e5835` in order to count them. No token, key or person-data value is printed anywhere above; the one address is named by role and never by value.

**Scratch.** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/rdoorB4/`, `SPINE_TEST_WORKER=973`. Used to hold the PR JSON, the review body, the two carried reports, the base/head copies of `fix_plan.md` and `session/HANDOFF_LOG.md`, and `packages/spine/pii.py` extracted with `git show` — no clone was written into the checkout, no container started, no suite run, no model call. **Removed at the close.**

**Ten-digit ids** in this report are written with a middle dot after the fifth digit. Middle dots appearing inside quoted door text are those doors' own bytes.

**The only file I wrote anywhere is this one**, `/Users/deepankerseth/Work/libration-campaign/build/evidence5/doors/records-door-152.md`.

RECORDS SAFE
