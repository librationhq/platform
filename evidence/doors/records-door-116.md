# Records door — PR #116 (the campaign's boot package enters the repository)

Read-only door. Maker ≠ checker: this door wrote none of the landed content.
Repo: `/Users/deepankerseth/Work/Libration AI Platform`
Base main: `e5291be` · Head: `9d86146` · Branch: `the-campaign-s-boot-package-enters-the-repository-the-handof`
W: `/Users/deepankerseth/Work/libration-campaign`
Date: 2026-09-05

The banner and message were doored before the window (`W/doors/banner-door-handoff.md`,
verdict BANNER SAFE at round 3). This door does NOT re-run that door. It checks the
landing's integrity: that what landed is what was doored, and that nothing else came with it.

---

## 1. SHAPE — **VERIFIED**

`git diff --stat e5291be 9d86146`:

```
 exchange/CODEX_BOOT.md    |   17 +
 exchange/THE_HANDOFF.md   | 1613 +++++++++++++++++++++++++++++++++++++++++++++
 exchange/check_handoff.py |  177 +++++
 fix_plan.md               |  122 ++++
 4 files changed, 1929 insertions(+)
```

`git diff --name-status e5291be 9d86146` — exactly four paths, three additions, one modification:

```
A	exchange/CODEX_BOOT.md
A	exchange/THE_HANDOFF.md
A	exchange/check_handoff.py
M	fix_plan.md
```

Single commit, direct child of base: `git rev-parse 9d86146^` = `e5291be2f61a598a54c6159fd386bf4ec82fdd12`;
`git merge-base e5291be 9d86146` = the same; `git rev-list --count e5291be..9d86146` = `1`.

**Byte-identity of the three added files against their sources in W** (sha256 of the
landed git blob, of the W file, and of the working-tree file — all three equal on each row):

| file | sha256 (landed blob = W source = worktree) |
|---|---|
| `exchange/THE_HANDOFF.md` | `ef79b11df7785658135d8c388076b8e79c1849ee8ba2e2ae13813e9e0cdd0627` |
| `exchange/CODEX_BOOT.md` | `68b45623de332002d00f3afee9bc065bb5fd2a3ab681e4652e1b4db1cd2ae035` |
| `exchange/check_handoff.py` | `b4f8803a4e580abab10151f3bd53fd0b96f2b4b8bfbf04adc958e1cee2b0356f` |

Commands: `git show 9d86146:exchange/<f> | shasum -a 256` vs `shasum -a 256 W/<f>` vs `shasum -a 256 exchange/<f>`.

**Nothing else came with it.** `git diff --name-only e5291be 9d86146 | grep -Ei '\.DS_Store|\.pyc$|__pycache__|\.orig$|\.rej$|\.swp$'` → no match.
`git ls-tree -r --name-only 9d86146 | grep -Ei '\.DS_Store|\.pyc$|__pycache__'` → none tracked anywhere in the tree at head.
`git status --porcelain` → empty (clean tree, nothing untracked, nothing staged).

---

## 2. APPEND-ONLY — **VERIFIED**

Zero deletions in the whole diff. `git diff e5291be 9d86146 | grep -n '^-'` returns only the
four diff headers (`--- /dev/null` ×3, `--- a/fix_plan.md`); `grep -c '^-[^-]'` = `0`.
`git diff --numstat … -- fix_plan.md` = `122	0	fix_plan.md`.

**Reconstruction (cmp).** One hunk: `@@ -16,6 +16,128 @@` → 122 inserted lines at new
lines 19–140.

```
git show e5291be:fix_plan.md > /tmp/fp_old.md
git show 9d86146:fix_plan.md > /tmp/fp_new.md
sed '19,140d' /tmp/fp_new.md > /tmp/fp_reconstructed.md
cmp /tmp/fp_reconstructed.md /tmp/fp_old.md   # → silent: identical
```

Byte-for-byte: both 1 270 881 bytes, both sha256 `f9161a3da4d51463bbb5728c801cc929aab6597994468ef4f443e42d1b8bd0d3`.

**One blockquote, correctly placed.** Of the 122 inserted lines, **121 begin `> `** and
**1 is the trailing blank** (line 140) that separates the block from the banner below.
Zero truly-empty lines *inside* the quote, zero bare `>` lines, zero lines of any other
shape — so it is one uninterrupted blockquote, not two.
Placement: line 17 `## Now (top unchecked item = next pass's work)`, line 18 blank,
line 19 opens `> **⟢ 2026-09-05 · THE CAMPAIGN'S BOOT PACKAGE ENTERS THE REPOSITORY — THE`,
line 140 blank, line 141 `> **⟢ 2026-09-03 · THE FOUNDER'S LETTER ENTERS THE BOOK; THE INTERVIEW'S`.
Directly under the heading, directly above the prior banner, as specified.

---

## 3. THE BANNER AS LANDED vs `W/banner-handoff.txt` — **VERIFIED**

Method: take `fix_plan.md` new lines 19–139 (the 121 quoted lines, excluding the trailing
blank at 140), strip the two-character `> ` prefix from each, join with a single space,
collapse every run of whitespace to one space, strip. Do the same collapse to
`W/banner-handoff.txt`. Compare.

| | characters | UTF-8 bytes |
|---|---|---|
| banner as landed (unwrapped, collapsed) | **8 891** | **8 932** |
| `W/banner-handoff.txt` (collapsed) | **8 891** | **8 932** |

`W/banner-handoff.txt` on disk is 8 933 bytes — the same 8 932 plus its single trailing
newline. Comparison result: **IDENTICAL** modulo the `> ` wrapping. Script: `/tmp/banner_cmp.py`.

---

## 4. COMMIT = PR — **VERIFIED**

**Commit vs `W/land-msg-handoff.txt`.** `git log -1 --format=%B 9d86146` is 2 868 bytes;
`W/land-msg-handoff.txt` is 2 867. Stripping trailing newlines from both, they are
**equal**. The one-byte delta is exactly the trailing blank `%B` appends: commit ends
`…session_01YFfPWDSsYgctqBHAZnwTs1\n\n`, W ends `…AZnwTs1\n`.

**Subject = PR title.** All three strings are byte-equal:

```
the campaign's boot package enters the repository: the handoff to a Codex lineage, doored by two cold agents
```

(`W/land-msg-handoff.txt` line 1 == commit subject == `gh pr view 116 --json title`.)

**PR body vs message-minus-subject.** Expected body = W minus line 1 and the blank after
it = 2 757 bytes. Actual PR body = 2 759 bytes, zero CR bytes (no CRLF mangling); it ends
`…nwTs1\n\n\n`. Stripping trailing whitespace from both, they are **equal** — the delta is
two trailing newlines only.

**Trailers.** Both present, verbatim, in *both* the commit message and the PR body:

```
Co-Authored-By: Claude Opus 5 (1M context) <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01YFfPWDSsYgctqBHAZnwTs1
```

The `Co-Authored-By` trailer names **Claude Opus 5 (1M context)**. PR: #116, state OPEN,
base `main`, head `the-campaign-s-boot-package-enters-the-repository-the-handof`,
mergeable MERGEABLE, not a draft, `https://github.com/librationhq/platform/pull/116`.

---

## 5. THE CHECKER, RUN FROM ITS LANDED PATH — **REFUTED** (it reads 62 of 66, not 66 of 66)

```
cd "/Users/deepankerseth/Work/Libration AI Platform"
python3 exchange/check_handoff.py           # EXIT=1
python3 exchange/check_handoff.py --selftest # EXIT=0
```

**Summary lines, verbatim from the tool's own output:**

- plain run: `62 of 66 claims hold; 4 FAILED.` (exit 1)
- selftest:  `62 of 66 claims hold; 4 FAILED.` then `SELFTEST OK — the checker reds on a false claim.` (exit 0)

**Zero WARN lines** in either run — so all six recorded kills are present and no
seventh no-verdict capture exists (`land-capture-handoff.txt` carries a `RESULT:` line).

The brief's expectation is half right: **the two path rows this landing creates now PASS** —

```
  PASS  §7.1 · the charter's own path EXISTS  exchange/THE_HANDOFF.md
  PASS  §11 · the boot command reads this EXISTS  exchange/CODEX_BOOT.md
```

— and **every one of the 52 non-count rows passes** (38 `EXISTS` in-repo, 2 `ABSENT`
phantoms, 10 `EXISTS` under `<work>`, 1 `SHA`, 1 `STATE`). But **four of the fourteen
COUNT rows now fail**, and each fails by exactly the amount this landing moved it:

| row (verbatim) | claimed | measured at base `e5291be` | measured at head `9d86146` | moved by |
|---|---|---|---|---|
| `COUNT   tracked files: 692 (claimed 689)` | 689 | **689** | 692 | +3 — the three files this landing adds |
| `COUNT   ⟢ banners under ## Now: 30 (claimed 29)` | 29 | **29** | 30 | +1 — this landing's own banner |
| `COUNT   ⟢ banners in the whole file: 42 (claimed 41)` | 41 | **41** | 42 | +1 — the same banner |
| `COUNT   landing captures held: 40 (claimed 39)` | 39 | 39 | 40 | +1 — `land-capture-handoff.txt`, this landing's gate capture |

Proof of the base-state column: `git ls-tree -r --name-only e5291be | wc -l` = **689**,
`… 9d86146 | wc -l` = **692**; the same banner-count function run against
`git show e5291be:fix_plan.md` gives **29 / 41** and against `git show 9d86146:fix_plan.md`
gives **30 / 42**; `ls W/captures | grep '^land-capture-' | grep -vc TRUNCATED` = **40**,
one of which is this landing's own.

**Which is wrong — the document or the repository? The document.** Every claimed value
is the correct *pre-landing* measurement. §1.1 is explicitly headed "STATE — driven from
the repository on **2026-09-05**" with `main | e5291be` and `open pull requests | 0`, so
the numbers are a labelled snapshot of the base commit. The repository is right.

**This is a defect the package itself anticipates and licenses**, which is why I rate it
non-blocking. §9.2 (landed bytes): "**If the repository disagrees with §1, the repository
is right** and §1 is stale — say so in your first report rather than working from it."
§9.2b: "Run it before you trust §1, §2 or §7, **and again after any landing, because a
landing moves the numbers.** A FAIL is a fact about the document, not about you: report
it." The checker's own docstring says the same. And §1.2b's promise is narrower than the
brief's expectation — it says "the checker in §9.2b will show every **path** green," not
every claim; all 52 path/sha/state rows are green, so §1.2b holds as written.

What it costs: the checker **exits 1** on the very first run the incoming Codex hand makes,
against a repository in which nothing is wrong. Its own contract line reads "Exit 0 = every
claim holds. Exit 1 = at least one FAILED." Whoever cures this should re-measure the four
against the post-merge tip, not against `e5291be`. Recorded as **LESSER-1**.

---

## 6. THE PACKAGE'S SELF-CONSISTENCY (from the landed bytes) — **VERIFIED**

**Cross-references.** `exchange/THE_HANDOFF.md` defines 12 top-level sections (`## §0`–`## §11`)
and **62** sub-sections (`### N.M[letter]`). Across the whole file there are **75 `§`-reference
occurrences** over **36 distinct** targets. Script `/tmp/xref.py` resolves each against the
heading set.

**Every internal `§n` reference resolves.** The only unresolved numeric target is `§22`,
twice, and both carry the external document in the same clause — disambiguated exactly as
required:

- line 367: ``### 2.1 The sealed set (`3_Engineering.md` §22) — the founder's hand only``
- line 369: ``These twelve paths are sealed by the founder in `3_Engineering.md` at its §22 executable manifest.``

A broader scan (`grep -o '§[^ ,;)·]*'`) turns up two non-numeric `§` tokens, both benign:
line 12 `| § | |` is a header cell of the document's own contents table, and line 105 is a
second external reference, ``quoted from `1_Vision.md` §II:`` — likewise disambiguated by
the filename in the same clause.

**No placeholder.** `grep -n '__[A-Za-z0-9_]*__'` across all three landed files returns
exactly one hit: `exchange/check_handoff.py:176: if __name__ == "__main__":` — the Python
entry-point idiom, not a placeholder. `grep -nE 'TODO|TKTK|FIXME|XXX|\{\{|PLACEHOLDER|LOREM'`
across all three returns nothing.

**Paths named by the document that must now exist.** Both do:
- §11's command reads `/Users/deepankerseth/Work/Libration AI Platform/exchange/CODEX_BOOT.md` — present, 2 820 bytes.
- §9.2b names `/Users/deepankerseth/Work/Libration AI Platform/exchange/check_handoff.py` — present, 10 690 bytes; and its parenthetical "(It also lives at `…/libration-campaign/check_handoff.py`; the two are the same file.)" holds — both sha256 `b4f8803a…`.

### The command's own shape, driven against the installed CLI

Installed: `/opt/homebrew/bin/codex`, `codex-cli 0.145.0`. Evidence is `codex --help`
(help only — **no Codex session was started**). The §11 command, verbatim from the landed bytes:

```bash
codex --cd "/Users/deepankerseth/Work/Libration AI Platform" -m gpt-5.6-sol -c model_reasoning_effort="xhigh" -s danger-full-access -a never "$(cat "/Users/deepankerseth/Work/Libration AI Platform/exchange/CODEX_BOOT.md")"
```

| token | exists on the top-level command? | proof line from `codex --help` |
|---|---|---|
| `--cd <DIR>` | **yes** | `-C, --cd <DIR>  Tell the agent to use the specified directory as its working root` |
| `-m gpt-5.6-sol` | **yes** | `-m, --model <MODEL>  Model the agent should use` |
| `-c model_reasoning_effort="xhigh"` | **yes** | `-c, --config <key=value>  Override a configuration value…` |
| `-s danger-full-access` | **yes**, and the value is enumerated | `-s, --sandbox <SANDBOX_MODE>` … `[possible values: read-only, workspace-write, danger-full-access]` |
| `-a never` | **yes**, and the value is enumerated | `-a, --ask-for-approval <APPROVAL_POLICY>` … `- never: Never ask for user approval` |
| trailing `"$(cat …)"` | **yes** | `Usage: codex [OPTIONS] [PROMPT]` · `Arguments: [PROMPT]  Optional user prompt to start the session` |

**No flag in the command is unknown, and no flag is misplaced onto a subcommand** — every
one is a top-level option, and the command uses no subcommand. Note only that `--cd`'s short
form is `-C` (uppercase); the document uses the long form, which is what `--help` documents.
`--help` cannot prove the *model name* `gpt-5.6-sol` resolves — that is an API fact, not a
flag fact — and the document sources it from the record rather than from the CLI.

**Corroboration of the document's own §6.5 defect claim** (not required by this door, but it
is a landed claim): `codex --help`, `codex exec --help` and `codex review --help` contain no
`--reasoning` and no `--effort` option. The document's assertion that reasoning effort "has
**no flag**" and that `crucible/boot.sh`'s `--reasoning` dies at argument parsing is consistent
with the installed CLI.

---

## 7. THE CHARTER — **VERIFIED**

**Byte-identical to the saved prompt.**

```
shasum -a 256 exchange/CODEX_BOOT.md          → 68b45623de332002d00f3afee9bc065bb5fd2a3ab681e4652e1b4db1cd2ae035
shasum -a 256 ~/.codex/prompts/campaign.md    → 68b45623de332002d00f3afee9bc065bb5fd2a3ab681e4652e1b4db1cd2ae035
cmp exchange/CODEX_BOOT.md ~/.codex/prompts/campaign.md   → exit 0
```

Both 2 820 bytes.

**Shell-safe for `"$(cat …)"` inlining.** Counted over the whole file:

| character | count |
|---|---|
| double quote `"` | **0** |
| dollar sign `$` | **0** |
| backtick `` ` `` | **0** |
| backslash `\` | 0 |
| `!` | 0 |
| single quote `'` | 3 (harmless inside double quotes) |

Those are the four characters that survive double-quoting in a POSIX/zsh double-quoted
`$( )` expansion, and all four are absent. The charter inlines cleanly.

**It names its drafter**, in its own second paragraph:

> (Drafted by the outgoing hand at his order and issued by him; the two rulings it carries -
> the accountable-hand role, and full autonomy with no sandbox and no approvals - are his,
> made on options put to him with their consequences. The words are the hand's; the choices
> are his. Section 6.3 of the handoff says so.)

Its first line names the issuer: `FOUNDER CHARTER, 2026-09-05, Deepanker Seth, in force for
this session and every session resuming it.` One observation, not a refutation: the drafter is
named **by role** ("the outgoing hand"), not by model — the charter carries no "Claude" or
"Opus 5" string. The commit and the PR carry the model attribution (item 4), so the record as
a whole names it; the charter itself does not. Recorded as **LESSER-2**.

---

## 8. NOTHING OF HIS — **VERIFIED**

**No `-` line carries ⌁ or ⚑.** There are no `-` content lines at all: `grep -n '^-'` on the
full diff returns only the four diff headers (item 2), so the set of removed lines is empty
and the test passes vacuously and completely.

**Beyond the brief — no forged mark either.** `grep -c '^+.*[⌁⚑]'` on the diff = **3**, and all
three are inside `exchange/THE_HANDOFF.md` describing the rule rather than wearing a mark:

```
+  re-mirror, and Book IV's ⌁ marks.
+- **His marks are his.** A line carrying **⌁** or **⚑** stays byte-identical.
+5. **Nothing of his** — no `-` line carries ⌁ or ⚑; no `sheets/` or
```

The 122 inserted `fix_plan.md` lines carry **zero** ⌁ and **zero** ⚑ (`sed -n '19,140p' … | grep '[⌁⚑]'`
→ no match). Every ⌁/⚑ in `fix_plan.md` sits at line 628 or later — outside the insertion,
in the untouched body, and byte-identical there by item 2's `cmp`.

**The twelve sealed paths of §2.1, each tested against `git diff --name-only e5291be 9d86146`.**
Twelve tested, twelve clean:

`.github/workflows/ai-code-gates.yml` · `.gitignore` · `evals/run_evals.py` ·
`evals/statespec_shards.py` · `loop.sh` · `evals/check_pins.py` ·
`packages/spine/understand/prompts.py` · `PROMPTS_RATIFICATION.md` · `AGENTS.md` ·
`Dockerfile` · `packages/spine/pyproject.toml` · `3_Engineering.md`

**The other walls.** `grep -E '^sheets/|^exchange/founder-lane/|DOSSIER|^crucible/ANSWERS|\.env$|^crucible/|^db/migrations/'`
over the changed-path list → **no match**. The four changed paths are the four of item 1 and
nothing else.

**No blank filled.** Structurally impossible in this diff: zero deletions means no pre-existing
line was modified, so no blank in any existing file could have been filled. And the specific
founder blank is confirmed present and untouched — `crucible/boot.sh` is not in the diff, its
line 61 still reads `CRUCIBLE_TIP="<40-char sha, written at freeze>"`, and the checker's own
row agrees: `PASS  §1.3  STATE  crucible/boot.sh still carries the placeholder tip (NOT STAMPED)`.

**Secret grep over the three added files.** Five of the six patterns return nothing:
`BEGIN PRIVATE`, `password`, `api_key`, `AKIA`, `ghp_` — zero hits, and zero case-insensitively
too, along with `secret`, `bearer `, `token=` which I added.

One hit on `sk-`, and it is **a prose false positive**:

```
exchange/THE_HANDOFF.md:1184: `--ask-for-approval untrusted | on-request | never`, on `codex` and
```

— the `sk-` is the middle of "a**sk-**for-approval", the Codex CLI flag. Not a key. No other hit.

---

## 9. THE CAPTURE — **VERIFIED**

`W/captures/land-capture-handoff.txt` — 464 lines, 52 547 bytes.

| required | found |
|---|---|
| `RESULT: GREEN` | line 436: `== RESULT: GREEN ✅ ==` — **1** occurrence, the only `RESULT:` line in the file |
| `BINDING HOLDS` **exactly twice** | **2** — line 10 `-- 3 · before verification · BINDING HOLDS · working tree ≡ index, except the 0 declared held path(s)`; line 437 `-- 4b · after verification · BINDING HOLDS · …` |
| `pull/116` | line 452: `pr      https://github.com/librationhq/platform/pull/116` |
| `index tree` == `9d86146^{tree}` | line 14: `-- 4 · verifying · index tree d5e9637bdbaa24749010fb9d917a1a83c3da3677`; `git rev-parse '9d86146^{tree}'` = `d5e9637bdbaa24749010fb9d917a1a83c3da3677` — **equal** |

**One complete run.** Every act marker occurs exactly once and in order —
`-- 1 ·`, `-- 2 ·`, `-- 3 ·`, `-- 3b ·`, `-- 4 ·`, `-- 4b ·`, `-- 5 ·`, `-- 6 ·` (one each,
by `grep -o '^-- [0-9][0-9a-b]* ·' | sort | uniq -c`). The file opens with one
`== land: THE LANDING CONTROL (MX-06) ==` at line 1 and closes with
`== land: PULL REQUEST OPENED — THE MERGE IS A NAMED HUMAN'S ACT ==` at line 450 naming
`commit 9d86146`. Act 1 records `4 dirty path(s), 0 declared held` and stages exactly the
four paths of item 1 — no held path, so the binding covers the whole change.

**No earlier capture for this landing exists.** `ls captures/ | grep -i handoff` returns the
one file. `grep -rl 'pull/116' captures/` and
`grep -rl 'the-campaign-s-boot-package-enters-the-repository-the-handof' captures/` each
return that same single file and nothing else. There is no `-2`, no `-retry`, no truncated
snapshot for this landing.

**The PR binds to this exact commit.** `gh pr view 116 --json headRefOid` = `9d86146624983b8487ab7aa5ef5723ca59b5ab7a`
= local `HEAD` = `origin/the-campaign-s-boot-package-enters-the-repository-the-handof`;
`git rev-list --left-right --count origin/…​...HEAD` = `0	0`; PR `baseRefOid` =
`e5291be2f61a598a54c6159fd386bf4ec82fdd12`; the PR carries exactly **1** commit. So the diff
this door examined is the diff the PR proposes.

*Context, outside this door's brief:* `captures/ci-raw-116.txt` (13:43) shows 6 of 7 checks
`completed|success` with `shard 1 of 6|in_progress`. CI is not this door's oracle and is not
part of this verdict; §4.5 requires it verified by the raw API before a merge, and at the
snapshot I read it was not yet complete.

---

# VERDICT: **SAFE**

Eight of the nine items VERIFIED. One REFUTED, and the refutation is not a defect in what
landed — it is a defect in a claim the landed package makes about itself, of a class the
package explicitly anticipates and instructs its reader to report.

| # | item | verdict |
|---|---|---|
| 1 | SHAPE — four paths, three byte-identical to W, no junk | **VERIFIED** |
| 2 | APPEND-ONLY — zero deletions, `cmp` reproduces the base, one blockquote in place | **VERIFIED** |
| 3 | BANNER AS LANDED == `W/banner-handoff.txt` (8 891 chars / 8 932 bytes each) | **VERIFIED** |
| 4 | COMMIT = PR — message, body, title, both trailers | **VERIFIED** |
| 5 | CHECKER reads 66 of 66 | **REFUTED — it reads 62 of 66** |
| 6 | SELF-CONSISTENCY — §refs, no placeholder, paths exist, every flag real | **VERIFIED** |
| 7 | CHARTER — identical to the saved prompt, shell-safe, names its drafter | **VERIFIED** |
| 8 | NOTHING OF HIS — no mark, no wall, no blank, no secret | **VERIFIED** |
| 9 | CAPTURE — GREEN, BINDING HOLDS ×2, pull/116, tree matches, one run | **VERIFIED** |

**The refuted item, quoted beside its evidence.**

> "**It should now read 66 of 66** — the two paths that failed before this landing are the ones this landing creates."

It reads `62 of 66 claims hold; 4 FAILED.` The two path rows named do now PASS, and so do all
52 non-count rows. The four that fail are counts, each short by exactly what this landing
added: `tracked files: 692 (claimed 689)` (+3 files), `⟢ banners under ## Now: 30 (claimed 29)`
and `⟢ banners in the whole file: 42 (claimed 41)` (+1 banner), `landing captures held: 40
(claimed 39)` (+1 capture). Base-state measurement confirms each claimed value was right at
`e5291be`. **The document is wrong; the repository is right** — which is what the landed §9.2
tells its reader to conclude ("If the repository disagrees with §1, the repository is right
and §1 is stale") and what §9.2b instructs ("run it … again after any landing, because a
landing moves the numbers. A FAIL is a fact about the document, not about you: report it").
**Does not block:** nothing that landed is wrong, no wall was crossed, and the package's own
prose governs the case. It is a cure owed, carried below as LESSER-1.

---

# LESSER FINDINGS

**LESSER-1 · The checker cannot be green in the state its own landing creates.** Four COUNT
rows in `exchange/check_handoff.py` assert the pre-landing snapshot (689 / 29 / 41 / 39), and
this landing moves all four (692 / 30 / 42 / 40). The consequence is concrete: the incoming
Codex hand's first prescribed act in §9.2b runs the checker, gets exit **1**, and reads four
FAILs against a repository in which nothing is wrong. **Ruling: does not block.** §9.2 and
§9.2b both instruct exactly this reading, and §1.2b's own promise is narrower than the brief's
("the checker … will show every **path** green" — all 52 path/sha/state rows are green). The
cure is to re-measure the four against the post-merge tip, naturally paired with the stamp
that is next on the docket.

**LESSER-2 · `--selftest` is currently vacuous.** `main(selftest=True)` falsifies one claim by
`want = want + 1` on the `tracked files` row — but that row is **already** failing (692 vs 689),
so bumping its claim to 690 leaves it failing for the same reason. Both runs print the identical
`62 of 66 claims hold; 4 FAILED.`, so `bad` is unchanged by the falsification; the guard is
`if bad >= 1`, already satisfied by four unrelated rows. `SELFTEST OK — the checker reds on a
false claim.` would therefore print even if the falsification logic were deleted. The checker's
docstring says "a check that cannot fail is not a check"; the inverse now applies — a selftest
whose subject is already red demonstrates nothing. **Ruling: does not block** (it is a weakened
proof, not a false one; the mechanism is correct and becomes meaningful the moment LESSER-1 is
cured). Worth curing in the same edit — falsify a row known to be green, or assert that the
falsified row's status *changed*.

**LESSER-3 · The charter names its drafter by role, not by model.** `exchange/CODEX_BOOT.md`
says "(Drafted by the outgoing hand at his order and issued by him … The words are the hand's;
the choices are his.)" and names the issuer "Deepanker Seth" in line 1, but carries no "Claude"
or "Opus 5" string. **Ruling: does not block.** The requirement as briefed is that it name its
drafter, and it does; the model attribution lives in the commit and the PR (item 4), so the
record as a whole carries it. Noted only so that a reader of the charter alone is not misled
about which lineage wrote it.

*Sub-note, not a finding:* §1.2 ("What is in flight — **Nothing.**") is false during the window
between this PR opening and its merge, since the landing carrying the sentence is itself in
flight. §1.2b is written for precisely this and tells the reader how to test it. Self-cured on merge.

