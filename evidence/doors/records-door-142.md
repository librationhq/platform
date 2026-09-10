# Records door — PR #142, "the ceremony under the door"

**Door:** records door (§4.7), independent of the coordinator that made the landing.
**Model:** Claude Opus 5 (`claude-opus-5[1m]`), reasoning effort: high.
**Pull request:** `librationhq/platform#142`
**Head:** `8883d9fa67a626204ecd8e01f7a51e6425c47396`
**Base:** `2ab12f42302a71cfee7095f9bb77c2468284f75a` (`2ab12f4`)
**Clone:** `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-142-clone` (read-only work; the
working repository was never written to)
**Rule applied:** §4.7 **as it stands on the base `2ab12f4`**. This landing edits §4.5 and §4.6
of that same document; those edits are judged below as *content* (are the new sentences true?),
never as the rule the door applies to them.

---

## Preflight

`git fetch gh pull/142/head` in the clone resolves to
`8883d9fa67a626204ecd8e01f7a51e6425c47396`, matching the sha in the brief. Its first parent is
`2ab12f42302a71cfee7095f9bb77c2468284f75a`, so the base in the brief is the commit's actual
parent and the diff below is the whole of the landing.

`gh pr view 142 --json headRefOid,baseRefName,state` reads
`8883d9fa67a626204ecd8e01f7a51e6425c47396`, `main`, `OPEN`.

---

## Check 1 — Shape · **PASS**

`git diff --name-status 2ab12f4..8883d9fa` returns **7 paths**, exactly the seven the banner
claims:

```
M	evidence/doors/README.md
A	evidence/doors/banner-door-vault.md
A	evidence/doors/records-door-141.md
M	exchange/THE_HANDOFF.md
M	fix_plan.md
M	session/HANDOFF_LOG.md
M	session/harness/copilot.md
```

Nothing else is touched.

**`fix_plan.md` is append-only.** `diff` base→head yields a single hunk, `18a19,89`: **71 lines
added, zero removed** (`grep -c '^<'` on the diff is 0). Every base line is therefore present, in
order. The base is not a *prefix* of the head — the insert is mid-file — which is what §4.7
requires: *"the inserted block is one blockquote directly under the `## Now` anchor."* Head line 17
is `## Now (top unchecked item = next pass's work)`, line 18 is blank, and lines 19–87 are the new
blockquote; every one of those 69 lines begins with `>`. Lines 88–89 are blank and line 90 resumes
the previous entry (`> **⟢ 2026-09-09 · THE VAULT, TIERED AS MEASURED …`). So the insertion is one
blockquote, directly under the anchor, above the prior banner.

**One appended `session/HANDOFF_LOG.md` entry.** The diff is `@@ -126,3 +126,39 @@` — 36 lines
added, zero removed, at the end of the file: one `---` rule and one
`## 2026-09-10T04:07:13+0530 · claude-code · landing` entry carrying the five headings the file's
own form uses (**commit**, **tree**, **what was done**, **what this entry corrects**, **what is
next**). No earlier entry is touched.

**`evidence/doors/README.md` is re-derived, and the directory bears it out.** Re-running the
README's own recipe on the landed tree — `ls evidence/doors/*.md | grep -vc README` — returns
**39**, the number the file now states (*"**39 files, measured 2026-09-10.**"*, up from 37). The
kind table was checked exhaustively against the directory rather than read: its five rows claim
13 + 15 + 4 + 4 + 3, each row's claimed count equals the number of files it names, the sum is **39**,
there are no duplicates, **no file named in the table is missing from disk, and no file on disk is
missing from the table**. The two rows that moved are the two that had to: `records doors` 12 → 13
(gains `records-door-141`) and `banner doors` 14 → 15 (gains `banner-door-vault`). The summing
line reads *"**13 + 15 + 4 + 4 + 3 = 39.**"* and the recipe line below it now reads **39**.

## Check 2 — The doored files are the doored bytes · **PASS**

**The banner.** `build/banner-ceremony.txt` and `build/banner-ceremony-as-doored.txt` are the same
bytes — sha256 `9f47902bd58dad8e097bb3904552eb7c81235730849d4da945d989797072bc84`, **4,596 bytes** —
so the snapshot taken after the door's verdict is the file the window read.

The banner is not stored in `fix_plan.md` verbatim: `build/free-tree-window-ceremony.sh` re-wraps
it, and the rule is in the script itself —

```python
out.append("\n".join("> " + l for l in textwrap.wrap(
    " ".join(para.split()), 76, break_on_hyphens=False, break_long_words=False)))
block = "\n>\n".join(out) + "\n\n"
```

— paragraph by paragraph, whitespace collapsed, re-wrapped at 76 columns, `> ` prefixed, paragraphs
joined by a bare `>`. That transform **discards the original intra-paragraph line breaks**, so byte
equality of the wrapped block against the snapshot is not the test and could never pass. The correct
test is the inverse transform: strip the `> ` prefixes, rejoin each paragraph, collapse whitespace,
and compare. Done that way the landed block and the doored snapshot are **5 paragraphs each and
identical paragraph for paragraph**, and identical again when the whole banner is flattened to a
single string. The doored banner is the landed banner.

**The two carried door reports.**

| file | compared against | result |
|---|---|---|
| `evidence/doors/records-door-141.md` | `build/vault/doors/records-door-141.md` | `cmp` **identical** (37,381 bytes) |
| `evidence/doors/records-door-141.md` | `build/ceremony/pkg/…/records-door-141.md` | `cmp` **identical** |
| `evidence/doors/banner-door-vault.md` | `build/ceremony/pkg/…/banner-door-vault.md` | `cmp` **identical** (157,520 bytes) |
| `exchange/THE_HANDOFF.md` | `build/ceremony/pkg/exchange/THE_HANDOFF.md` | `cmp` **identical** |
| `session/harness/copilot.md` | `build/ceremony/pkg/session/harness/copilot.md` | `cmp` **identical** |

**The two-span difference, confirmed as exactly two spans.** The landed `banner-door-vault.md`
differs from the door's original in `build/vault/doors/` (157,317 bytes) and only there. `diff`
returns **one hunk, `1469,1470c1469,1470` — two lines changed, two lines in, two lines out, and
nothing else in 2,325 lines moved.** Both changed lines sit inside a single `stale = (…)` tuple the
door had quoted from the guard; on each line the forbidden literal is replaced by a bracketed
marker naming itself a redaction and pointing at the unchanged original, while the surrounding
prose on both lines — the lead-in about the tuple and the trailing `— and whose docstring says` —
is preserved byte for byte. **Two spans, both marked, nothing else moved.**

The redaction was *necessary*: `packages/spine/tests/test_corpus.py` carries
`test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`, which walks the tree and refuses the two
strings outside its exemptions, and the vault door's report is not exempt. It was also *sufficient*:
run on the landed tree under `SPINE_TEST_WORKER=735`, the guard is **`ok`**. The guard's second
assertion — that the declaring file carries exactly two sentinel lines — also holds: five lines
mention `A40-RETIRED-CLAIM`, but only the two declaration lines carry the sentinel and a forbidden
string together, which is what the code counts.

The door's original is **unchanged**: `build/vault/doors/banner-door-vault.md` still carries the
strings, and it is outside the repository.

## Check 3 — Banner facts and attributions · **PASS** (4 advisories)

The banner is `build/banner-ceremony-as-doored.txt`, 4,596 bytes, five paragraphs. Every derived
value in it is produced by `build/fill-banner-ceremony.py`, which prints the command beside each
value; I re-ran the measurements rather than reading the script's output.

### The numbers, re-derived

| banner claim | re-derived | how |
|---|---|---|
| 2 tracked files rewritten | **2** | `git diff --name-status`, both `M` and both on the base |
| 2 door reports land under `evidence/doors/` | **2** | both `A` |
| `HANDOFF_LOG.md` gains an entry | **1** | `@@ -126,3 +126,39 @@`, appended |
| `README.md` re-derived | yes | counts its own directory; see Check 1 |
| **7 paths in all** | **7** | `git diff --name-only … \| wc -l` |
| 3 hunks, 16 added, 5 removed | **3 / 16 / 5** | `git diff -U3` over the two edited files |
| doors before / after | **37 / 39** | `git ls-tree --name-only <rev> evidence/doors/`, `.md` less README |
| `evidence/` holds 236 tracked files on `main` | **236** | `git ls-tree -r --name-only 2ab12f4 \| grep -c '^evidence/'` |
| PR #140's head `aba2dc7` | **`aba2dc75e216e0…`** | `gh pr view 140 --json headRefOid` |
| 10 check runs on it, all `completed\|success` | **10, all green** | raw API, `.total_count` and each `\(.name)\|\(.status)\|\(.conclusion)` |
| the ten, by name | **exact match** | the API's sorted names are precisely the ten §4.5 now lists |
| `main`'s protection carries no `required_pull_request_reviews` | **null** | `gh api …/branches/main/protection` |
| 2 Actions secrets exist | **2** | `gh api …/actions/secrets --jq .total_count` (count only; no name or value read) |
| "partly configured (2 of 3 secrets), which door.yml treats as unconfigured" | **true** | `door.yml`: `DOOR_CONFIGURED: ${{ secrets.DOOR_APP_ID != '' && secrets.DOOR_APP_PRIVATE_KEY != '' && secrets.ANTHROPIC_API_KEY != '' }}` — all three, so two is false, and every judging step is `if: env.DOOR_CONFIGURED == 'true'` |
| 31 gate captures not in the repository | **32 now** | see Advisory 1 |

**"Since `dac8ebf` the door workflow adds a tenth check run to every non-draft pull request."**
`git log --diff-filter=A -- .github/workflows/door.yml` returns exactly `dac8ebf` — the workflow is
*added* by that commit, not merely edited — and the job carries
`if: github.event.pull_request.draft == false`, so "non-draft" is the workflow's own condition, not
an inference.

**The ten check runs, driven on two heads.** On PR #140's head `aba2dc7` the raw API returns 10,
every one `completed|success`, and the names are exactly the ten §4.5 now lists. On *this* PR's head
the API currently returns **8**, with `shard 2`, `shard 3` and `shard 4` `in_progress` and
`AI code review (advisory)` and `success-condition (the oracle)` not yet created — CI is mid-flight
as I write. That is a fact about §4.6 condition 2 at read time, recorded below and **not decided by
this door**; it is not a defect in the banner, which makes its claim about #140's head and says so.
Notably `the door (libration-door)` is already present and green on this PR's head, which
independently confirms the tenth run exists on new pull requests.

### The strip rule, applied to all five paragraphs

Applied as Check 2 describes — prefixes stripped, paragraphs rejoined, whitespace collapsed — to all
five paragraphs, not a sample. Every sentence quoted in this report was read back through that
transform, never off a single wrapped line, because a line-by-line read misses any span that wrapped.

### The quoted code and documents, opened

- §4.5's old text *"All nine runs must read `completed|success`"* is on the base and is gone from the
  head; the head reads *"**All ten runs must read `completed|success`.** The ten, by name:"* with
  `the door (libration-door)` added to the block. The other nine names are unmoved.
- §4.6 condition 2 now reads *"The raw API shows **ten check runs, every one `completed|success`**
  (§4.5)."* — the pointer the banner claims, so the count and its enumeration cannot drift apart.
- *"Three conditions still, and 'All three' still."* — the head's §4.6 still opens
  *"All three, re-read at merge time, never from memory:"* over three numbered items.
- `reviews=0` as a control: present once in `exchange/THE_HANDOFF.md` on the base, **zero** times on
  the head. The cure removed it and put nothing else in its place.
- `session/harness/copilot.md`: the diff is **one hunk**. Clause one (*"it cannot see `evidence/` on
  this machine"*) is struck; clause two survives verbatim as *"it cannot hold the ceremony"*. Sections
  4 and 5 — including the ruling-5 restatement at *"**Report-only, unless the founder is himself
  present in this session and the instruction you are acting on is his** … (his ruling 5 of
  2026-09-05, generalising D-074)"* — are **byte-identical** between base and head (`cmp` on the
  section, not a grep).
- *"One dated comment in `scripts/land.sh` describes the protection as it was on 2026-08-19."*
  `land.sh` carries four `2026-08-19` mentions, but only the one at *"the founder seated branch
  protection on `main` — required status check `success-condition (the oracle)`, `strict: true`,
  `enforce_admins: true`, force-pushes off"* describes **the protection**; the others date
  auto-merge being off at the repository level, a `git status` rename observation, and a TIME filter.
  "One" is exact. `scripts/land.sh` is not in this diff.

### "No code … asserts neither a review count nor a check-run count" — with a control

Searched `*.py *.sh *.ts *.js *.yml *.yaml` (excluding `.git` and `node_modules`) for `check_runs`,
`check-runs`, `required_pull_request_reviews`, `reviews=0`, `reviews==`, `len(reviews)`: **zero
hits**. The **control** that the search is live: the same search restricted to `*.md` returns nine
files (`fix_plan.md`, `session/HANDOFF_LOG.md`, `evidence/doors/records-door-140.md`,
`records-door-141.md`, and five more) — so the string is findable where it is known to exist, and
its absence from code is a measurement rather than a failed grep. A word-boundary search of
`tools/session.py` for `reviews`, `check.runs`, `nine`, `ten` returns only five hits, all of them
the phrase "ten-minute gate". The claim holds.

### §4.6 condition 3, read in **both** states of the protection

`door.yml` supplies the facts condition 3 rests on: exit 0 → `EVENT=APPROVE`, exit 1 →
`REQUEST_CHANGES`, anything else → `COMMENT`; the review is sent by
`gh api --method POST "repos/$REPO/pulls/$PR/reviews"` — one POST per run, so a re-run does leave an
older review behind, exactly as the new text says. `DOOR_CONFIGURED` is computed from the three
secrets alone and no step consults branch protection, so *"the door posts whenever its secrets
exist, rule or no rule"* is true of the workflow as written.

Enumerating the review states under each protection:

| review state | no `required_pull_request_reviews` (today) | reviews required (after the flip) |
|---|---|---|
| no review at all | **passes** — stated explicitly | **refuses** — "the door's `APPROVE` is required" |
| door's latest = `APPROVE` | **passes** — stated explicitly | **passes** |
| door's latest = `REQUEST_CHANGES` or `COMMENT` | **refuses** | **refuses** |
| any review by a human account | **refuses** — "in every state" | **refuses** |

Every cell is covered by a sentence in the text, and no two sentences disagree. The bolded
requirement *"the door's most recent review is an `APPROVE`"* would be unsatisfiable on a PR with no
reviews, and the following sentence is what resolves it — *"while it carries no
`required_pull_request_reviews`, no review and the door's `APPROVE` both pass"*. So the condition is
true in both states, and the new text is **not** merely true today. That is the point of the landing
and it is achieved.

I also tested the one way this could have been false in practice: if any *other* bot posted reviews,
*"every review present is by the GitHub App `libration-door`"* would refuse lawful landings.
`gh api repos/librationhq/platform/pulls/<n>/reviews` on **#138, #139, #140, #141 and #142** returns
**empty in every case** — so `AI code review (advisory)` posts a check run and not a review, and the
rule does not collide with it. (Empty is also what the current 2-of-3 secret state predicts for the
door itself.)

### The carried-report attributions, each read from the report's own text

§4.7 requires that an account of another door be copied from that door's own text, so I read both.

- `banner-door-vault.md`: `ROUND 1 VERDICT — BANNER REFUSED`, `# ROUND 2` →
  `ROUND 2 VERDICT — BANNER REFUSED`, `# ROUND 3` → `ROUND 3 VERDICT — BANNER SAFE`
  *(superseded by ROUND 4 below)*, `# ROUND 4`; `tail -1` is **`BANNER SAFE`**. **Four rounds,
  ending SAFE** — as attributed.
- `records-door-141.md`: headings `CHECK 1` … `CHECK 6`, all PASS; advisories numbered
  **1 through 6**; `tail -1` is **`RECORDS SAFE`**. **Six checks, six advisories, SAFE** — as
  attributed.
- The banner's own account of the redaction — that the guard forbids the strings *"in every file but
  `fix_plan.md` and its own declaring test"* — is **correct**, and matches the guard's docstring,
  which names *"TWO EXCLUSIONS, BOTH NAMED"*. See Advisory 2 for where that precision is lost.

### Advisories from Check 3

_Advisory 1 (non-blocking) — the gate-capture count is one behind, structurally._ The banner says
**31** gate captures are not yet in the repository. Re-derived now, the number is **32**: 76 campaign
`land-capture-*.txt`, 44 of them present under `evidence/captures/` on `main`. The banner door
adjudicated this at its claim C407 — *"**31** … re-derived by hand: 75 campaign
`land-capture-*.txt`, 44 present, **31** missing. The count moved 30 → 31 because this landing's own
RED run wrote `land-capture-ceremony.txt`, and the fill was re-run after it"* — and the same
mechanism moved it 31 → 32 when the GREEN run wrote `land-capture-ceremony-2.txt` at 04:28, after the
banner was doored at 04:07 and snapshotted. This is forced by §4.8: the banner is doored **before**
the window opens, and the window's own gate run creates a capture, so any banner counting gate
captures is at least one behind by the time it lands. I record it because a future reader
re-deriving the line will get a different number; the sentence's load-bearing claim — that this
landing carries no `evidence/captures/` — is **true**, verified against the diff.

I also drove the *"gate runs only"* qualifier the fill script attaches to this count. The captures
directory holds **86** files, of which **76** match `land-capture-*.txt`; the 10 excluded are
`ci-raw-*` (4), `ci-watch-*` (2), `replay-vault-*` (3) and `README-captures.md`. None of those is a
gate run, so the glob selects gate runs and only gate runs. The qualifier is honest.

_Advisory 2 (non-blocking) — the redaction marker names one of the guard's two exemptions._ The
bracketed note inside the landed `banner-door-vault.md` describes the guard as forbidding the string
*"in every file but its own declaring test"*. The guard has **two** exemptions, and its docstring
says so under the heading *"TWO EXCLUSIONS, BOTH NAMED, AND NEITHER IS A FILE-SHAPED HOLE"*:
`fix_plan.md` and the two declaring lines. The marker omits `fix_plan.md`. Nothing turns on it — the
file the marker sits in is not `fix_plan.md`, so the redaction was required either way — and both the
banner and the `HANDOFF_LOG` entry state the exemption set correctly and in full. It is a loss of
precision in explanatory prose inside a carried report, not a false claim about the landing.

_Advisory 3 (non-blocking) — "written by the door itself" now covers a file the coordinator's hand
edited._ `evidence/doors/README.md` moves the door-written group from 10 to **12**, taking in both
new reports. For `banner-door-vault.md` the landed bytes are **not** purely the door's: two spans
were redacted by the coordinator. This is records-door-141's Advisory 1 recurring — it flagged that
the group counts reports *"copied from"* the coordinator's build directory — with the redaction as a
new wrinkle. It is **disclosed, not hidden**: the banner and the log entry both describe the
redaction, the README says of itself that *"each entry is the coordinator's claim about its own
hand, and a door may check any of them by opening the file"*, and I did open the file. I record it
because "written by the door itself" and "carried, and in one span edited, by the coordinator's hand"
are both true of `banner-door-vault.md`, and only the first is counted.

_Advisory 4 (non-blocking) — the `evidence/` file count is measured pre-merge._ *"`evidence/` holds
236 tracked files on `main`"* is exact against `main` at `2ab12f4` and becomes **238** the moment
this landing merges, because this landing adds two files under `evidence/doors/`. The neighbouring
`README.md` count was re-derived for exactly this reason. The claim the number supports — that a
cloud clone sees `evidence/` — does not depend on the value.

## Check 4 — Commit = PR · **PASS**

**Subject ≡ title.** Both read, byte for byte:

> `ceremony: §4.6 reads the reviews rule from the protection and names the tenth check run — the merge conditions stay true across the founder's flip`

**Commit ≡ the landing message.** `git log -1 --format='%s%n%n%b'` against
`build/land-msg-ceremony.txt` differs by exactly one trailing blank line at EOF; with trailing
newlines normalized, `cmp` reports the two **identical**. The generated message is the message that
was committed.

**PR body ≡ commit body modulo trailers.** The PR body and the commit body differ by exactly one
trailing blank line at EOF; normalized, `cmp` reports them **identical**. Here the PR body carries
the trailers too, so the two agree including them rather than merely modulo them.

**Trailers.** `git log -1 --format='%(trailers)'` returns the two §4.9 requires, and no others:

```
Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

_Advisory 5 (non-blocking) — the guard's second exemption is described as file-shaped in two
permanent records._ The banner says the guard forbids the strings *"in every file but `fix_plan.md`
and its own declaring test"*, and the commit body says *"in every file but fix_plan.md and its own"*.
The guard's docstring rejects that reading in terms, under the heading *"TWO EXCLUSIONS, BOTH NAMED,
**AND NEITHER IS A FILE-SHAPED HOLE**"*, and states: *"The exemption is two LINES carrying a
sentinel, never this file: every other line of `test_corpus.py` is bound by the rule, and one of the
four stale claims lived here."* So the second exemption is two lines, not a file. Nothing in this
landing turns on it — `banner-door-vault.md` is neither exemption, so the redaction was required
under either reading — and the guard defends itself against the misreading with a second assertion
that pins the sentinel count at exactly 2. I record it because both records will be read by someone
deciding where a retired string may live. Note this is the *opposite* imprecision to Advisory 2:
there the marker dropped an exemption, here the records widen one.

## Check 5 — Nothing of the founder's · **PASS**

**No mark moved.** No `-` line in the whole diff carries `⌁` or `⚑`
(`git diff … | grep '^-[^-]' | grep '⌁\|⚑'` is empty). The six mark occurrences in the diff are all
on `+` lines and all inside the two carried door reports — two are a quotation naming where a fork's
marks live (`⚑ on sheets/DISPATCH_LANE.md`, `⚑ on sheets/PAGE_LANE.md`), and four are
`records-door-141.md` reporting its own §4.7 check 5. A door's report *about* marks is not a moved
mark, and the files those marks live in are not in this diff.

**No sealed path, and nothing under the never-open set.** The seven paths are
`evidence/doors/README.md`, `evidence/doors/banner-door-vault.md`,
`evidence/doors/records-door-141.md`, `exchange/THE_HANDOFF.md`, `fix_plan.md`,
`session/HANDOFF_LOG.md`, `session/harness/copilot.md`. Filtering that list for
`sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `infra/`, `crucible/ANSWERS`,
`DOSSIER` and `.env` returns **nothing**. No blank is filled — `sheets/` is not touched at all.

I did not open any path in the never-open set at any point in this door's work; the paths above were
established by name from `git diff --name-only`.

**The repository's own oracles, run on the clone under `SPINE_TEST_WORKER=735`:**

| suite | result |
|---|---|
| `packages/spine/tests/test_fictional_register.py` | **OK** — 12 tests |
| `packages/spine/tests/test_pii.py` | **OK** — 14 tests |

No DB suite was run and nothing was imported outside those two modules and the corpus guard. Both
suites carry their own whole-repo scans (`test_the_scan_REACHES_EVERY_FILE_THE_REPO_HAS` among
them), so their passing is a statement about the landed tree and not about a sample.

## Check 6 — The capture · **PASS**

The GREEN capture is `captures/land-capture-ceremony-2.txt` (52,708 bytes, 466 lines).

| §4.7 requirement | measured |
|---|---|
| one complete run | **1** — `== land: THE LANDING CONTROL (MX-06) ==` occurs exactly once |
| `RESULT: GREEN` | **once**, at line 439 (`== RESULT: GREEN ✅ ==`) |
| `BINDING HOLDS` | **twice** — line 13 (`3 · before verification`) and line 440 (`4b · after verification`), each `working tree ≡ index, except the 0 declared held path(s)` |
| the PR number | line 454, `pr      https://github.com/librationhq/platform/pull/142` |
| index tree ≡ `<commit>^{tree}` | capture line 18 reads `4 · verifying · index tree 5c453621abdaf51a3167571548680cd18b43830e`; `git rev-parse 8883d9fa…^{tree}` returns **the same sha** |

**Staged paths.** The capture stages 7 paths and names each. Sorted, that set is **equal** to
`git diff --name-only 2ab12f4..8883d9fa` — `diff` between the two lists is empty. It also records
`-- 1 · derived from the tree: 7 dirty path(s), 0 declared held` and `-- 2 · staged 7 path(s)`.

**Numstat.** The capture's commit line reads `7 files changed, 3008 insertions(+), 11 deletions(-)`.
Summing `git diff --numstat` over the landing gives **7 files, 3008 insertions, 11 deletions**. It
also records `create mode 100644` for the two added door reports and nothing else created.

The capture's tip line reads `branch main  tip 2ab12f4`, and the commit it produces is `8883d9f` on
`ceremony-4-6-reads-the-reviews-rule-from-the-protection-and`.

**Both captures are kept, and each is one run.** `land-capture-ceremony.txt` (51,917 bytes) is the
**first** run and is **RED**: `== RESULT: RED ❌ ==` at line 454, `BINDING HOLDS` **once** (there is
no "after verification" binding because the run stopped), and it ends `land: ✗ RED — the oracle
failed. Nothing committed.` Its failure is exactly the one the banner describes — the whole-tree
retired-claim guard, naming its offender:

> `the RETIRED claim is still standing somewhere: ['evidence/doors/banner-door-vault.md']`

So the account of the refusal is not a paraphrase: the offending path in the capture is the file the
redaction was applied to, and the second run is green with that redaction in place. `-2` is the
highest number and is the GREEN run; `land-capture-ceremony.txt` is the lower and is the RED record;
there is no `-3`.

---

## §4.6 — the merge conditions, re-read at the end · **RECORDED, NOT DECIDED BY THIS DOOR**

Measured **2026-09-10 04:44 +0530**, after CI finished. Earlier in this door's work the count was 8
with three shards `in_progress`; it is now complete.

**Condition 1 — the records door has returned `SAFE`.** This report is that return; its last line
is below. Not mine to count.

**Condition 2 — ten check runs, every one `completed|success`.** The raw API on
`8883d9fa67a626204ecd8e01f7a51e6425c47396` returns **`total_count: 10`**, and every one reads
`completed|success`:

```
AI code review (advisory)|completed|success   console witnesses (vitest)|completed|success
shard 1 of 6 … shard 6 of 6|completed|success (all six)
success-condition (the oracle)|completed|success
the door (libration-door)|completed|success
```

These are exactly the ten §4.5 names as amended by this landing, with no eleventh and none missing.
`success-condition (the oracle)` is present and green.

**Condition 3 — `OPEN` · `CLEAN`, and the reviews as the protection requires.**
`gh pr view 142 --json state,mergeStateStatus,reviews` reads **`state=OPEN  mergeStateStatus=CLEAN
reviews=0`**. `gh api repos/librationhq/platform/branches/main/protection` returns
`required_pull_request_reviews: null` — **no review rule** — and
`gh api …/actions/secrets --jq .total_count` returns **2**.

So under the amended condition 3 the state passes by its own explicit clause: *"while it carries no
`required_pull_request_reviews`, no review and the door's `APPROVE` both pass"*. It also passes the
**old** condition 3 still in force on the base — `OPEN` · `CLEAN` · `reviews=0`. The landing is
lawful under both the rule it replaces and the rule it installs, which is the strongest form this
particular check could take.

**The door job's judging steps: SKIPPED, not run.** The founder's secrets do **not** yet exist
(2 of the 3), so the door does not judge and there is **no review to quote — neither a verdict nor a
COMMENT**. This is not inferred from the secret count; I read the job's own step conclusions
(`gh api repos/librationhq/platform/actions/jobs/102677039663`):

| step | conclusion |
|---|---|
| 2. Say so when the door is not yet configured | **success** |
| 3–6. checkout, setup-python, Install toolchain, Write the pull request body for the brief | **skipped** |
| **7. Judge** | **skipped** |
| 8. Keep the transcript and the report whatever happens | **skipped** |
| 9. Mint the door's token | **skipped** |
| **10. Post the verdict as the door's review** | **skipped** |
| **11. The job is green only on SAFE** | **skipped** |

The only step that ran is the one that announces silence: `echo "libration-door is not configured on
this repository yet (RUNBOOK.md steps 1-4); no verdict, no review."` The check run's `output.title`
and `output.summary` are both `null`, consistent with a job that produced no verdict.

_Advisory 6 (non-blocking) — the tenth run's green changes meaning at the flip, and §4.5 does not
say so._ Today `the door (libration-door)` reads `completed|success` because the door is
unconfigured and step 11, *"The job is green only on SAFE"*, was skipped. Once the third secret
exists that same green will mean a SAFE verdict, because step 11 then runs. §4.5's *"All ten runs
must read `completed|success`"* is therefore satisfied today by a door that judged nothing, and a
reader of §4.5 alone could take the tenth green run for a door approval. The amended §4.6 condition 3
is what keeps the two apart — it requires the door's **`APPROVE`**, a review, and never infers it
from the check run — so the document as landed does carry the distinction; it is §4.5 in isolation
that is silent about it. `door.yml`'s own header says the job is *"silent until the founder's secrets
exist"*, and the banner states the 2-of-3 state plainly, so nothing here is concealed.

---

## The accounting (§4.10)

### What I could not verify

- **"and land with the door identity's proof evidence."** A forward commitment about a landing that
  has not happened. No artifact can make it true. `records-door-141` recorded the same sentence as
  COULD NOT VERIFY at its claim C124; I reach the same place for the same reason.
- **"the founder's flip, which follows this landing."** The founder's act, not a present fact. What
  *is* measurable — that `main`'s protection carries no `required_pull_request_reviews` today — I
  measured, and it holds.
- **"the clause that it cannot hold the ceremony stands until ruling 5 is amended."** Whether
  ruling 5 remains unamended is the founder's to say. Nothing in the tree contradicts it, and
  `door.yml`'s header independently calls the amendment *"drafted, not yet law"*.
- **"each written by its door to the path it was dispatched with."** I cannot witness the writing.
  I did corroborate it as far as an artifact allows: `build/vault/briefs/banner-door-vault-prompt.md`
  names `build/vault/doors/banner-door-vault.md` and
  `build/vault/briefs/records-door-vault-prompt.md` names `build/vault/doors/records-door-141.md`,
  each file exists at the named path, and each ends with its own door's verdict line. For
  `banner-door-vault.md` the landed bytes are the door's except for the two redacted spans —
  see Advisory 3.

### What I got wrong and corrected

1. **My first fetch was against the wrong remote.** I cloned from the local working repository and
   ran `git fetch origin pull/142/head`, which failed — a local clone carries no `pull/*` refs. I
   added the GitHub remote and re-fetched; `FETCH_HEAD` then resolved to the brief's sha exactly.
   Nothing downstream depended on the failed attempt.
2. **My first run of the "no code asserts a count" control was invalid, twice over, and I reran
   it.** `zsh` expanded my unquoted `--include=*.md`, so that search never ran at all; and my regex
   alternative `ten ` matched inside "writ**ten** ", returning hits I would have had to explain. I
   redid it with quoted globs and word boundaries, and added a **positive control** so that a zero
   result is a measurement rather than a broken search. The conclusion survived, but my first
   measurement did not support it, and a count I wrote the command for needs a door like any other
   claim.
3. **I nearly reported the capture-count drift as a new finding.** The banner door had already
   adjudicated the same mechanism at its claim C407, including the earlier 30 → 31 movement. I
   checked the adjudication record before writing, and Advisory 1 now cites it rather than
   re-deriving a verdict that already exists.
4. **I screened this report with the guard's own strings, not a regex of my own.** The two literals
   were recovered programmatically from the declaring file and matched against this file; **zero
   hits**. This report will not red the guard that red the first run of the landing it judges.

### Every number, with its definition

| number | definition |
|---|---|
| **7** paths | entries in `git diff --name-only 2ab12f4..8883d9fa` |
| **3 / 16 / 5** | `@@` hunks, `+` lines, `-` lines in `git diff -U3` over the two **edited** files only (the added files are excluded by construction) |
| **71 / 0** | lines added / removed in `fix_plan.md`; the block is 69 blockquote lines plus 2 blanks |
| **36** | lines appended to `session/HANDOFF_LOG.md` |
| **37 → 39** | `.md` files directly under `evidence/doors/` excluding `README.md`, one per door run, on base and head |
| **13 + 15 + 4 + 4 + 3** | the README kind table, each row's count re-derived as the length of its own file list and cross-checked against the directory both ways |
| **236** | tracked paths beginning `evidence/` on `main` at `2ab12f4`; **238** on the head |
| **10** | `.total_count` from `repos/librationhq/platform/commits/<sha>/check-runs`, on #140's head `aba2dc7` and on this head |
| **2** | `.total_count` from `…/actions/secrets` — the **count only**; no secret name or value was read or printed |
| **31 → 32** | campaign `captures/land-capture-*.txt` whose basename is absent from `evidence/captures/` on `main`; 76 total, 44 present |
| **86 / 76 / 10** | files in `captures/`; those matching `land-capture-*.txt`; the non-gate remainder (`ci-raw`, `ci-watch`, `replay-vault`, the README) |
| **3008 / 11 / 7** | sums of `git diff --numstat` — insertions, deletions, files |
| **4,596** bytes, sha256 `9f47902b…` | `build/banner-ceremony-as-doored.txt`, equal to `build/banner-ceremony.txt` |
| **2** spans | changed lines between the landed `banner-door-vault.md` and the door's original — one `diff` hunk, `1469,1470c1469,1470`, in a 2,325-line file |
| **157,520 / 157,317** | bytes of the landed copy and the door's original |
| **2** sentinels | lines in the declaring test carrying the sentinel **and** a forbidden string together — what the guard counts, out of 5 lines mentioning the sentinel |
| **12 / 14** | tests run by `test_fictional_register` and `test_pii`, both OK, `SPINE_TEST_WORKER=735` |
| **6** | advisories in this report, all non-blocking |

### The rules I worked under

The repository at `/Users/deepankerseth/Work/Libration AI Platform` was **never written to**; all
work was in the clone at `/Users/deepankerseth/.claude/jobs/b731f75e/tmp/records-door-142-clone`. I
opened nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `DOSSIER`,
`crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs`; the only listing of such names came from
`git diff --name-only`, which returned none of them. No secret, key, token or person-data value
appears in this report. No DB suite was run. `SPINE_TEST_WORKER=735` throughout. The only file I
wrote is this report. No `__pycache__` was left under `build/` — the two suites I ran executed in
the clone, not in the campaign directory.

---

## Verdict

**Six checks of §4.7, as §4.7 stands on the base `2ab12f4`. All six PASS.**

| check | verdict |
|---|---|
| 1 · Shape | **PASS** |
| 2 · The doored files are the doored bytes | **PASS** |
| 3 · Banner facts and attributions | **PASS** (4 advisories) |
| 4 · Commit = PR | **PASS** (1 advisory) |
| 5 · Nothing of the founder's | **PASS** |
| 6 · The capture | **PASS** |
| §4.6 re-read | recorded, not decided (1 advisory) |

**Six advisories, none blocking.** Advisories 1 and 4 are counts that are exact against the evidence
they were measured from and move because this landing itself moves them — one of them already
adjudicated by the banner door. Advisories 2 and 5 are losses of precision in prose describing the
guard's exemptions, in directions opposite to each other, where nothing in the landing turns on
either and the guard defends itself against both. Advisory 3 is a disclosed provenance nuance,
already flagged in its earlier form by `records-door-141`. Advisory 6 is forward-looking and is
about §4.5 in isolation; the §4.6 this landing installs is what keeps the distinction. **None of
these is a defect to cure before landing**, and I record them as advisories precisely so that
"SAFE with a defect" is not what is being said here.

The substance holds where it matters most. The two §4.6/§4.5 edits are **true in both states of the
protection**, tested cell by cell rather than asserted, and the one empirical way the new condition 3
could have been wrong — another bot posting reviews — I drove against five pull requests and found
clear. The redaction that cured the RED run is **exactly two marked spans and nothing else**, and
the guard that forced it passes on the landed tree. The commit, the pull request and the generated
landing message are the same text. The capture's index tree is the commit's tree.

RECORDS SAFE
