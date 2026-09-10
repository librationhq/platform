# BANNER DOOR — "the ceremony under the door" (L4a)

**Door:** independent banner door. I did not write this banner, the draft it was
filled from, the package it describes, the maker's report, or the window that
would land it.
**Model and effort:** Claude Opus 5 (`claude-opus-5[1m]`), maximum reasoning
effort, run as a Claude Code subagent.
**Date driven:** 2026-09-10, 02:49–03:05 IST (2026-09-09 21:19–21:35 UTC).
**Mode:** read-only on `/Users/deepankerseth/Work/Libration AI Platform` — no
checkout, pull, stash, commit or edit. Read-only clone at
`/Users/deepankerseth/.claude/jobs/b731f75e/tmp/banner-door-ceremony-clone`
(`git clone` of the working repository, `main` = `2ab12f42302a71cfee7095f9bb77c2468284f75a`).
Nothing edited anywhere except this file. No sealed path opened. No secret,
key, token or person-data value printed. No database suite run. No
`__pycache__` written under `build/`.
**Round:** 1 (first banner door on this banner; no earlier round exists).

---

## 0. The object, as I read it

```
$ cd /Users/deepankerseth/Work/libration-campaign/build
$ shasum -a 256 banner-ceremony.txt
b91fc97a5de7126ef07e62587ca2b98b3cc3fb70d762b7d5c1c6acca2a93239b  banner-ceremony.txt
$ wc -c banner-ceremony.txt
    3624 banner-ceremony.txt
```

**sha256 `b91fc97a5de7126ef07e62587ca2b98b3cc3fb70d762b7d5c1c6acca2a93239b`,
3,624 bytes, 9 lines, 555 words, five paragraphs.** Both match the dispatch
exactly.

Claims enumerated: **134.** CONFIRMED 131 · REFUTED 2 · COULD NOT VERIFY 1.

**The two refusals are section 11.** In one sentence each:

- **R1 — `"0 Actions secrets exist on the repository"` is false.** It was true
  when the fill ran and became false at **2026-09-09T21:21:49Z**, while I was
  driving this door. There are now **2**. The banner's own generator no longer
  generates the banner.
- **R2 — `"absent, \`reviews=0\`"` is false in a state the founder's runbook
  makes mandatory**, and R1 is that state arriving. The cured §4.6 condition 3
  keys the expected review count on the *protection*, but the review is
  produced by the *secrets*, and `flip-protection.sh` refuses to flip until a
  review already exists under the unflipped protection.

---

## 1. Every number, re-derived from the tree and the API

I re-ran the fill script (`python3 build/fill-banner-ceremony.py`, no `--write`)
and then re-derived every value independently, not from the script.

| # | Claim (banner text) | Verdict | How I drove it |
|---|---|---|---|
| C1 | `2` tracked files are rewritten | CONFIRMED | Both exist on `main`: `git ls-tree -r --name-only main` contains both; package holds 4 files, 2 tracked + 2 new |
| C2 | they are `` `exchange/THE_HANDOFF.md` `` | CONFIRMED | `find build/ceremony/pkg -type f` |
| C3 | and `` `session/harness/copilot.md` `` | CONFIRMED | same |
| C4 | "rewritten", not added | CONFIRMED | both are tracked on `main` |
| C5 | `2` door reports land under `` `evidence/doors/` `` | CONFIRMED | `banner-door-vault.md`, `records-door-141.md`, neither tracked on `main` |
| C6 | named `` `banner-door-vault.md` `` | CONFIRMED | package listing |
| C7 | named `` `records-door-141.md` `` | CONFIRMED | package listing |
| C8 | both are ADDED | CONFIRMED | `git ls-tree main evidence/doors/` lists neither |
| C9 | the package adds nothing outside `evidence/doors/` | CONFIRMED | fill script's own `REFUSE` guard, re-derived by hand from the 4-file listing |
| C10 | `` `session/HANDOFF_LOG.md` `` gains an entry | CONFIRMED | `build/free-tree-window-ceremony.sh:127` — `open(p,"w").write(s + entry)` on `session/HANDOFF_LOG.md` |
| C11 | `` `evidence/doors/README.md` `` is re-derived | CONFIRMED | window write site `:246` |
| C12 | "because it counts its own contents" | CONFIRMED | README on `main` carries per-report counts; adding 2 reports changes them |
| C13 | this banner is appended (`fix_plan.md`) | CONFIRMED | window write site `:147`, inserts under `## Now` |
| C14 | **7 paths in all** | CONFIRMED | 4 staged + `fix_plan.md` + `HANDOFF_LOG.md` + `doors/README.md` = 7; and the window has exactly 4 write sites (`:77` copies the 4 staged, `:127`, `:147`, `:246`) |
| C15 | the head's `7` enumerates to 7 beneath it | CONFIRMED | the sentence names all seven; no unenumerated remainder |
| C16 | `3` hunks | CONFIRMED | `diff -u` main-vs-staged: THE_HANDOFF 2, copilot 1 |
| C17 | `13` lines added | CONFIRMED | my own count, `grep -c '^+'` minus the `+++` header: 11 + 2 = 13 |
| C18 | `5` removed | CONFIRMED | 3 + 2 = 5 |
| C19 | scoped "in the two rewritten files" | CONFIRMED | the two added door reports are not in the diff count |

**On C17/C18 — the script's counter has a known gap that does not bite here.**
`fill-banner-ceremony.py` counts with `^\+[^+]` / `^-[^-]`, which cannot match an
added or removed *blank* line (`+` alone). I measured the blanks separately:
`grep -c '^+$'` → 0 and `grep -c '^-$'` → 0 in both diffs. So 13/5 are right,
and they would not have been had either edit added a blank line.

Independent re-derivation of the tree counts:

```
$ git ls-tree -r --name-only main | grep -c '^evidence/'          → 236
$ git ls-tree --name-only main evidence/doors/ | grep '\.md$' \
    | grep -v 'README\.md$' | wc -l                               → 37   (→ 39 after)
$ git ls-tree -r --name-only main | grep -c '^evidence/captures/' → 54
```

`DOORSBEFORE`/`DOORSAFTER`/`MAINSHA` are measured but appear in neither the
banner nor the land message; the script says so itself. No unused marker leaks
into the object.

### The staging base

The dispatch states the package was staged against `dac8ebf` and that neither
edited file changed in #141. Driven, not accepted:

```
$ git diff --stat dac8ebf 2ab12f4 -- exchange/THE_HANDOFF.md session/harness/copilot.md
(empty)
```

| # | Claim | Verdict | How |
|---|---|---|---|
| C20 | neither edited file changed in #141 | CONFIRMED | empty `git diff --stat` above; #141 touched 13 other paths |
| C21 | the package therefore still applies to `main` at `2ab12f4` | CONFIRMED | follows from C20 |

---

## 2. "§4.6 as written demanded *nine check runs* and `reviews=0`"

`main`'s text, quoted from `exchange/THE_HANDOFF.md` §4.6 (read in the clone at
`2ab12f4`):

> `2. The raw API shows **nine check runs, every one `completed|success`**.`
> `3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads exactly`
> `   `OPEN` · `CLEAN` · `reviews=0`.`

and §4.5:

> `**All nine runs must read `completed|success`.** The nine, by name:`

| # | Claim | Verdict | How |
|---|---|---|---|
| C22 | §4.6 as written demanded nine check runs | CONFIRMED | condition 2, quoted above |
| C23 | §4.6 as written demanded `reviews=0` | CONFIRMED | condition 3, quoted above |
| C24 | §4.5 said *"All nine runs must read `completed|success`"* | CONFIRMED | quotation is byte-exact against `main` |
| C25 | §4.5 "named nine" | CONFIRMED | the code block holds 3 + 6 = 9 names |
| C26 | it "would have refused every landing after the flip on its own terms" | CONFIRMED | after the flip every landing carries the App's APPROVE (C31–C33), so `reviews=0` is unsatisfiable; §4.6 says "re-read at merge time", with no carve-out |

## "ten since `dac8ebf`" — the tenth exists after that sha and did not before

```
$ git log --oneline --diff-filter=A -- .github/workflows/door.yml
dac8ebf door: the records door runs in CI and posts as libration-door …(#140)
```

| # | Claim | Verdict | How |
|---|---|---|---|
| C27 | `door.yml` entered `main` at `dac8ebf` | CONFIRMED | `--diff-filter=A` above; single result |
| C28 | it adds a **tenth** check run | CONFIRMED | `door.yml:55` — `name: the door (libration-door)` |
| C29 | to **every non-draft** pull request | CONFIRMED | `door.yml:57` — `if: github.event.pull_request.draft == false`; the universal is the job's own guard, on the `pull_request` event |
| C30 | before it there were nine | CONFIRMED | PR **#138** head `5fb7a42…` → `total_count` **9**, and `the door (libration-door)` absent from the name list |
| C31 | after it there are ten | CONFIRMED | PR **#140** head `aba2dc75…` → **10**; PR **#141** head `ba8658f7…` → **10**, both including `the door (libration-door)` |

---

## 3. The ten check runs on #140's head, by name

`§4.5`'s own command, run verbatim:

```
$ sha=$(gh pr view 140 --json headRefOid -q .headRefOid)   → aba2dc75e216e09577ce72622c29f78191214f0a
$ gh api "repos/librationhq/platform/commits/$sha/check-runs" \
    -q '.check_runs[] | "\(.name)|\(.status)|\(.conclusion)"' | sort
```

| # | Claim | Verdict |
|---|---|---|
| C32 | PR #140's head is `aba2dc7` | CONFIRMED — `aba2dc75e216…`, short form matches |
| C33 | it is "the sha §4.5's own command reads" | CONFIRMED — §4.5's block is `sha=$(gh pr view <n> --json headRefOid -q .headRefOid)`, exactly this |
| C34 | the raw API returns **10** check runs | CONFIRMED — `.total_count` = 10 |
| C35 | **every one** `completed\|success` | CONFIRMED — all 10 rows read `completed\|success`; zero exceptions |
| C36 | `AI code review (advisory)` | CONFIRMED |
| C37 | `console witnesses (vitest)` | CONFIRMED |
| C38 | `shard 1 of 6` | CONFIRMED |
| C39 | `shard 2 of 6` | CONFIRMED |
| C40 | `shard 3 of 6` | CONFIRMED |
| C41 | `shard 4 of 6` | CONFIRMED |
| C42 | `shard 5 of 6` | CONFIRMED |
| C43 | `shard 6 of 6` | CONFIRMED |
| C44 | `success-condition (the oracle)` | CONFIRMED |
| C45 | `the door (libration-door)` | CONFIRMED |
| C46 | the banner's ten **are** the API's ten — no extra, no missing | CONFIRMED — set equality, both sorted |
| C47 | staged §4.5 now says ten and names the tenth with them | CONFIRMED — staged block is 3 + 6 + 1 = 10 names |
| C48 | §4.6 condition 2 now says ten | CONFIRMED — staged: `**ten check runs, every one \`completed\|success\`** (§4.5)` |
| C49 | "pointed at §4.5" | CONFIRMED — the `(§4.5)` cross-reference is in the staged line and absent from `main`'s |
| C50 | "so the count and its enumeration cannot drift apart again" | CONFIRMED — with the count in §4.5 alone and condition 2 citing it, there is one site, not two |

---

## 4. The cured §4.6 condition 3, tested against **both** states — and a third

The staged sentence, read in `build/ceremony/pkg/exchange/THE_HANDOFF.md`:

> `3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads exactly`
> `   `OPEN` · `CLEAN`, and the reviews read against what `main` requires —`
> `   whether `gh api repos/librationhq/platform/branches/main/protection``
> `   carries `required_pull_request_reviews`. Absent, no approving review is`
> `   required and it is **`reviews=0`**; present, it is **exactly one review, an`
> `   `APPROVE` by the GitHub App `libration-door` — which`
> `   `.github/workflows/door.yml` posts on a SAFE verdict — and no other**. A`
> `   review by a human account, and any `REQUEST_CHANGES`, is a refusal in`
> `   either state.`

| # | Claim | Verdict | How |
|---|---|---|---|
| C51 | condition 3 said `reviews=0` | CONFIRMED | `main`, quoted in §2 above |
| C52 | it "now keys on the observable" | CONFIRMED as a description of the staged text | the staged sentence names a `gh api` call |
| C53 | the observable named is `required_pull_request_reviews` in the protection | CONFIRMED | staged text |
| C54 | the `gh api …/branches/main/protection` path is correct and answerable | CONFIRMED | run live; returns an object |
| C55 | **"absent, `reviews=0`"** | **REFUTED — see §11, R2** | true in state A, false in state B |
| C56 | "present, exactly one review, an `APPROVE` by `libration-door`" | CONFIRMED | see the two-state test below |
| C57 | "which `.github/workflows/door.yml` posts on a SAFE verdict" | CONFIRMED | `door.yml:143` — `0) EVENT=APPROVE ;;`; header `:7` — "A SAFE verdict is an APPROVE" |
| C58 | "and no other" | CONFIRMED | `door.yml:158` is the only `pulls/*/reviews` POST in the repository; `ai-code-gates.yml`'s `ai-review` job is a stub that only `echo`s (`:179-181`) and posts nothing, despite holding `pull-requests: write` |
| C59 | "a review by a human account … is a refusal in either state" | CONFIRMED | the sentence covers the one path the machinery cannot close (a human can review through the UI) rather than assuming it away |
| C60 | "and any `REQUEST_CHANGES`, is a refusal in either state" | CONFIRMED | `door.yml:144` — `1) EVENT=REQUEST_CHANGES ;;` on a REFUSED verdict |
| C61 | "Three conditions still" | CONFIRMED | staged §4.6 has exactly 3 numbered items |
| C62 | *"All three"* still | CONFIRMED | staged line reads `All three, re-read at merge time, never from memory:` — unchanged from `main` |

### The two-state test the brief asked for

**State A — today's protection (absent).**

```
$ gh api repos/librationhq/platform/branches/main/protection --jq 'has("required_pull_request_reviews")'
false
$ gh api …/protection --jq 'keys'
["allow_deletions","allow_force_pushes","allow_fork_syncing","block_creations",
 "enforce_admins","lock_branch","required_conversation_resolution",
 "required_linear_history","required_signatures","required_status_checks","url"]
$ gh api repos/librationhq/platform/pulls/{138,140,141}/reviews   → 0 reviews on each
```

Condition 3 reads `reviews=0`; reality is `reviews=0`. **True today.**

**State B — the flipped protection.** One review is required; `door.yml` posts
exactly one (APPROVE on SAFE); nothing else in the repository can post a review
(C58); a human review or a `REQUEST_CHANGES` is named as a refusal. **True after
the flip.**

**The third state, which the sentence does not cover, and which is mandatory.**
The protection and the review are driven by *two independent switches*. The
sentence keys on the protection; the review is produced by the **secrets**
(`door.yml:135` — `Post the verdict as the door's review`, gated on
`env.DOOR_CONFIGURED == 'true'` and on nothing else). So the state
{protection absent, secrets set} yields **`reviews=1` while the condition
demands `reviews=0`** — and that state cannot be skipped. `build/identity/RUNBOOK.md`
step 9:

> `**9. Flip \`platform\`.** \`flip-protection.sh\` refuses unless it reads, live from`
> `\`platform\`: … **at least one verdict — APPROVED or CHANGES_REQUESTED, never a`
> `COMMENT — posted by the App on one of the last thirty pull requests of this`
> `repository** (step 8) …`

and step 8:

> `**8. Let one pull request run under the door, on platform.** The next landing in`
> `the queue opens a pull request; with the secrets set, \`door.yml\` judges it and`
> `posts the verdict as \`libration-door\`'s review — informational until step 9 …`

The flip's own pre-flight **refuses** unless a review already exists, and that
review can only have been posted while the protection was still absent. The
window is not a possibility to be managed; it is a precondition of the flip.
The landing that passes through it is "the next landing in the queue" — a real
campaign landing, governed by §4.6, which says "re-read at merge time, never
from memory" and grants no carve-out.

This is the exact failure the cure exists to prevent, displaced one step
earlier. The maker's report asserts otherwise at `build/ceremony/MAKER-REPORT.md`:

> "The sentence is true before the flip and after it, and it names the refusals in
> both states (a human review; a `REQUEST_CHANGES`)."

That report quotes step 9's pre-flight — including the words "at least one
review posted by the App … (step 8)" — and does not follow it back to what step
8 does to `reviews`. A maker's report is a claim; this one is refuted by the
document it cites. **Refused as R2 in §11.**

---

## 5. The live facts in the banner's second paragraph

The brief: "all live, all at the moment you read them; say if any has changed
since the fill."

| # | Claim | Verdict | Measured at |
|---|---|---|---|
| C63 | `main`'s protection carries **no** `required_pull_request_reviews` | CONFIRMED | `has(…)` → `false`, and the key is absent from `keys`. 2026-09-10T03:01:21+0530 |
| C64 | **0** Actions secrets exist on the repository | **REFUTED — now 2** | see below |
| C65 | "so the door is silent — every judging step skipped" | CONFIRMED (the consequent survives; its stated ground does not) | `door.yml:61` needs all three; with 2 of 3 `DOOR_CONFIGURED` is still not `'true'` |
| C66 | "every judging step skipped" as a universal | CONFIRMED | 10 steps in the job; 1 runs when unconfigured (`:63-64`, `if: env.DOOR_CONFIGURED != 'true'`, named "Say so when the door is not yet configured"); the other 9 are each gated `== 'true'`. Zero ungated judging steps |
| C67 | `libration-door` is a GitHub App | CONFIRMED | `door.yml:6-7`, and `actions/create-github-app-token@v1` at `:129` |
| C68 | the flip "follows this landing" | CONFIRMED | RUNBOOK step 9 follows step 8; step 8's text names this landing as its precondition |
| C69 | "every lawful landing will carry exactly one review: … `libration-door`'s APPROVE" (post-flip) | CONFIRMED | protection requires 1; `door.yml` posts 1; nothing else posts (C58) |

### C64 — the refutation, timestamped

```
$ date                                        → 2026-09-10T03:01:21+0530
$ gh api repos/librationhq/platform/actions/secrets --jq '.total_count'
2
$ gh api …/actions/secrets --jq '.secrets[] | "\(.name)  created=\(.created_at)"'
DOOR_APP_ID           created=2026-09-09T21:21:49Z
DOOR_APP_PRIVATE_KEY  created=2026-09-09T21:21:50Z
```

(Names and timestamps only. No value read or printed.)

My **first** reading of this repository, at the top of this door run, returned
`0` — as did the fill script's first run. The two secrets were created at
**2026-09-09T21:21:49Z / :50Z**, which is **inside this door's driving window**.
The founder is executing RUNBOOK step 6 ("Set the three secrets on `platform`")
right now. The third, `ANTHROPIC_API_KEY`, is not yet set.

**The banner's own generator no longer generates the banner.** Re-running
`python3 build/fill-banner-ceremony.py` at 03:01 emits:

```
SECRETS     2
DOORSTATE   partly configured (2 of 3 secrets), which door.yml treats as unconfigured
```

against the banner's `0` and `silent — every judging step skipped`. A
`--write` now would produce different bytes at two sites. The object is stale
against the tree it was generated from. **Refused as R1 in §11.**

Note the two refusals are one event. R2 is the defect; R1 is that defect's
precondition arriving while I drove it. When the third secret lands, the
next pull request opened on this repository is judged by the door, carries the
App's review, and meets a §4.6 that demands `reviews=0`.

---

## 6. `copilot.md`

| # | Claim | Verdict | How |
|---|---|---|---|
| C70 | the file said *"cannot see `evidence/` on this machine and cannot hold the ceremony"* | CONFIRMED | `main:session/harness/copilot.md:64-65`, quotation byte-exact |
| C71 | clause one is struck | CONFIRMED | staged reads `it cannot hold / the ceremony.` — the `cannot see evidence/ on this machine and` is gone |
| C72 | clause two stands | CONFIRMED | "cannot hold the ceremony" survives in the staged text |
| C73 | `evidence/` holds **236** tracked files on `main` | CONFIRMED | `git ls-tree -r --name-only main \| grep -c '^evidence/'` → 236 |
| C74 | "under ruling 3 of 2026-09-05" | CONFIRMED | the evidence migration is `574902c` (2026-09-06), "the campaign's captures, door reports and briefs enter" |
| C75 | "so a cloud clone sees all of it" | CONFIRMED | all 236 are *tracked*; a clone carries tracked files by definition. The universal "all of it" is exactly the tracked set |
| C76 | "true until ruling 5 is amended" | CONFIRMED | `door.yml:15-16` — "the amendment to ruling 5 — drafted, not yet law" |
| C77 | "that file's restatement of ruling 5 is untouched" | CONFIRMED | `§4` at `:77` — `sed -n '77,$p'` of both files `cmp`s identical; the whole file from line 77 to EOF is byte-identical |
| C78 | only one hunk in this file | CONFIRMED | `diff -u` → 1 hunk, 2 added, 2 removed |

---

## 7. "No code"

Grepped both targets with a control, as the maker did.

```
$ grep -n -iE 'reviews|check_runs|check-run|\bnine\b|\bten\b' tools/session.py
140:  # ten-minute gate, so `pause` writes the log in the working tree …
1115: "A pause is deliberately cheap — it does not spend a ten-minute gate …"
1252: # ten fewer processes on a tree that carries none of these files.
2126: "…database-backed test errors in setUpClass and a ten-minute …"
2164: "…gate: this exact condition has red a ten-minute landing.")
```

Every hit is the phrase **"ten-minute gate"**. Zero hits for `reviews`,
`check_runs`, `check-run`, `nine`.

**Control** (proving the grep reaches live code, and that `session.py` does talk
to the API): `grep -n 'gh pr\|mergeStateStatus' tools/session.py` → 5 hits, all
`gh pr list --state open` (`:739`, `:744`, `:1149`, `:1398`, `:2432`). None reads
reviews or check runs.

```
$ grep -rn -iE 'reviews|check_runs|check-run' packages/spine/tests/    → 2 hits
packages/spine/tests/test_migrations.py:254:  "…iOS and Android fetch link previews ON RECEIPT;"
packages/spine/tests/test_notice_page.py:696: "…far more reliably than a handset previews an SMS."
```

**Both are the substring `review` inside the word `previews`.** Zero real hits.
Control: 117 test files contain `def test_`.

`\bnine\b` in the tests returns 20 hits — all ratified rows, ratified texts,
original witnesses, `CHECK` constraints, docket enumerations. The closest to
this subject, `test_door_verdict.py:22` ("A code door counted nine in an earlier
version of this paragraph and found the tenth"), counts `door.py`'s *failure
modes*, not check runs.

Whole-tree sweep over every `.py .sh .ts .tsx .js .yml .yaml` tracked on `main`
for `reviews=0|nine check|ten check|check_runs`: one hit,
`test_migrations.py:1239` — "ten CHECK constraints reference it BY NAME" — a
database constraint count.

| # | Claim | Verdict |
|---|---|---|
| C79 | "No code" | CONFIRMED |
| C80 | `tools/session.py` asserts no review count | CONFIRMED |
| C81 | `tools/session.py` asserts no check-run count | CONFIRMED |
| C82 | the test suite asserts no review count | CONFIRMED |
| C83 | the test suite asserts no check-run count | CONFIRMED |
| C84 | "so nothing in the codebase changes at the flip" | CONFIRMED — the only runtime strings about the protection are `land.sh:354` and `:445`, both about `strict: true`, which the flip does not touch |

---

## 8. The dated comment in `scripts/land.sh`

`scripts/land.sh` carries `2026-08-19` on four lines: `:91`, `:103`, `:202`,
`:387`. Lines `:202` and `:387` are about `git status` reporting `R` and about
arrival through TIME — not the protection. Lines `:91` and `:103` are inside
**one contiguous comment block**: `awk 'NR>=89 && NR<=135 && $0 !~ /^#/'` returns
nothing, so lines 89–135 are a single comment with no break.

> `# 2026-08-19 the founder seated branch protection on \`main\` — required status`
> `# check \`success-condition (the oracle)\`, \`strict: true\`, \`enforce_admins:`
> `# true\`, force-pushes off — and on its first real test it refused the`
> `# accountable hand's own push:`

and, at `:119` **within the same block**:

> `#   off it. The protection carries NO required review, so nothing whatsoever`
> `#   would stand between a green check and \`main\` except this file's own`
> `#   judgment — which is the arrangement that was just taken away.`

self-anchored at `:118` by "the branch the founder protected **THIS MORNING**".

| # | Claim | Verdict | How |
|---|---|---|---|
| C85 | **One** dated comment describes the protection | CONFIRMED | `grep -n -i protection scripts/land.sh` → `:91`, `:100`, `:119` (all one block), plus `:354`/`:445` which are runtime `say` strings, not comments |
| C86 | it describes the protection as it was on 2026-08-19 | CONFIRMED | quoted above; the date opens the block and "THIS MORNING" anchors the rest of it |
| C87 | "and stays as the record it is" | CONFIRMED | `scripts/land.sh` is not in the package; the window's 4 write sites do not touch it |
| C88 | the comment's own content is still accurate as a 2026-08-19 record | CONFIRMED | live: `contexts:["success-condition (the oracle)"]`, `strict:true`, `enforce_admins:true`, `force_pushes:false` — unchanged since |

Worth naming, though the banner does not claim otherwise: `:119`'s "The
protection carries NO required review" goes stale at the flip. It is a
comment, not code, and it sits inside the dated block the banner points at, so
"nothing in the codebase changes at the flip" (C84) survives. The maker
proposed a rewording for it at `MAKER-REPORT.md:309-331` and left it unstaged,
which the banner reflects correctly.

---

## 9. The carried reports

```
$ cmp build/ceremony/pkg/evidence/doors/banner-door-vault.md build/vault/doors/banner-door-vault.md   → identical
$ cmp build/ceremony/pkg/evidence/doors/records-door-141.md  build/vault/doors/records-door-141.md    → identical
```

| # | Claim | Verdict | How |
|---|---|---|---|
| C89 | they are the **vault landing's** door reports | CONFIRMED | `banner-door-vault.md:1` — "BANNER DOOR — the vault-tiers landing (phase 3)"; `records-door-141.md:1` — "RECORDS DOOR — pull request #141 (vault tiers, phase 3)" |
| C90 | `banner-door-vault.md` is `cmp`-identical to the door's own file | CONFIRMED | above |
| C91 | `records-door-141.md` is `cmp`-identical | CONFIRMED | above |
| C92 | "that landing could not carry itself" | CONFIRMED | #141's changed files are `banner-door-door-identity.md`, `records-door-139.md`, `records-door-140.md` — the *previous* landing's reports. Neither carried report is among them |
| C93 | "a landing cannot carry the report of the door that clears it" | CONFIRMED | `records-door-141.md` doors #141 itself; its object is the pull request, so it cannot exist in that pull request's own tree |
| C94 | "Each was written by its door" | CONFIRMED | `banner-door-vault.md:3-6` — "independent banner door … I did not write this banner"; `records-door-141.md:3-4` — "dispatched as an independent records door under `THE_HANDOFF.md` §4.7. I made none of this landing." |
| C95 | "to the path it was dispatched with" | CONFIRMED | `build/vault/briefs/banner-door-vault-prompt.md:156` names `build/vault/doors/banner-door-vault.md`; `records-door-vault-prompt.md:26` names `build/vault/doors/records-door-141.md`. Both files sit at exactly those paths and are `cmp`-identical to what the package carries |
| C96 | the two are the whole of `build/vault/doors/` | CONFIRMED | `ls build/vault/doors/` → exactly these two |

The banner claims no round count and no last line for either report, so there is
nothing further to test there. (For the record: `BANNER SAFE` and `RECORDS SAFE`.)

---

## 10. Universals, and the strip rule

### 10a. Universals — 23 tokens, each tested against its whole population

`every|all|none|nothing|only|never|no|any|always|each|exactly` over the
flattened banner: **23 occurrences** — `no` ×8, `every` ×6, `all` ×4,
`exactly` ×2, `any` ×1, `each` ×1, `nothing` ×1.

| # | Universal | Population tested | Verdict |
|---|---|---|---|
| C97 | "7 paths in **all**" | the window's 4 write sites → 7 paths | CONFIRMED |
| C98 | "**every** non-draft pull request" | `door.yml:57`'s own guard; #138/#140/#141 | CONFIRMED |
| C99 | "**every** lawful landing will carry **exactly** one review" | post-flip: protection requires 1, door posts 1, nothing else can post | CONFIRMED |
| C100 | "refused **every** landing after the flip" | old `reviews=0` vs a mandatory review | CONFIRMED |
| C101 | "carries **no** `required_pull_request_reviews`" | live `keys` array | CONFIRMED |
| C102 | "**every** judging step skipped" | all 10 steps of the job enumerated; 9 gated, 1 is the "say so" step | CONFIRMED |
| C103 | "***All* nine runs must read…**" | quotation of `main`'s own universal | CONFIRMED |
| C104 | "**every** one `completed\|success`" | all 10 rows on `aba2dc75…` | CONFIRMED |
| C105 | "**exactly** one review … and **no** other" (post-flip) | the only review-POST in the repo is `door.yml:158` | CONFIRMED |
| C106 | "**any** `REQUEST_CHANGES` … is a refusal" | `door.yml:144` | CONFIRMED |
| C107 | "***All three***" | staged §4.6 has 3 numbered items | CONFIRMED |
| C108 | "a cloud clone sees **all** of it" | all 236 `evidence/` files are tracked | CONFIRMED |
| C109 | "**Each** was written by its door" | both reports, both dispatch briefs | CONFIRMED |
| C110 | "**No** code" | `session.py` + 117 test files, with controls | CONFIRMED |
| C111 | "**nothing** in the codebase changes at the flip" | whole-tree sweep of 7 source extensions | CONFIRMED |
| C112 | "**No** sealed path" | the 7 paths: none under `exchange/founder-lane/`, `exchange/sealed-lane/`, `sheets/`, `DOSSIER`, `crucible/ANSWERS*` | CONFIRMED |
| C113 | "**no** `infra/`" | no package or window path begins `infra/` | CONFIRMED |
| C114 | "**no** `sheets/`" | none | CONFIRMED |
| C115 | "**no** restatement of ruling 5" | `main`'s ruling-5 sites in `THE_HANDOFF.md` are `:44 :58 :74 :242 :384 :1397 :1552 :2057 :2245`; the two hunks touch `:1080-1091` and `:1095-1111` — no overlap. `copilot.md` §4 byte-identical (C77) | CONFIRMED |
| C116 | "**No** `evidence/captures/`" | no capture in the package | CONFIRMED |
| C117 | "**no** other" (human-review clause) | see C58 | CONFIRMED |
| C118 | "**absent, `reviews=0`**" (an implicit universal over the absent state) | three reachable states, not two | **REFUTED — R2** |

### 10b. The captures sentence

```
$ ls captures/ | grep '^land-capture-.*\.txt$' | wc -l            → 74
$ git ls-tree -r --name-only main | grep '^evidence/captures/'    → 54
$ comm -23 <campaign names> <repo names> | wc -l                  → 30
```

| # | Claim | Verdict | How |
|---|---|---|---|
| C119 | **30** gate captures are not in the repository | CONFIRMED | `comm -23` above, derived by hand, not from the script |
| C120 | "of the evidence migration's own runs" | CONFIRMED | 9 of the 30 are `land-capture-evidence*.txt` — the migration `574902c`'s own gate runs |
| C121 | "and of **every** landing since" | CONFIRMED | the other 21 are `arch` ×16 (`3bf4f8a`), `cursor` ×1 (`00864bf`), `door` ×1 (`dac8ebf`), `vault` ×3 (`2ab12f4`) — every landing after the migration, none omitted. `git ls-tree … \| grep -E 'evidence/captures/.*(arch\|cursor\|door\|vault)'` → **0**, so no landing since is partly present |
| C122 | 9 + 16 + 1 + 1 + 3 = 30 | CONFIRMED | the headline count enumerates |
| C123 | "are not yet in the repository" | CONFIRMED | by name, above |
| C124 | "and land with the door identity's proof evidence" | **COULD NOT VERIFY** | a forward commitment, not a present fact. It is consistent with `RUNBOOK.md` step 5 ("its stdout is also written to `proof-run-<utc>.txt` … and that record lands under `evidence/` in the next landing") and with the log-entry template ("carrying the proof's evidence and the gate captures not yet in the repository"), but no artifact can make a future landing true |

### 10c. The strip rule

I read all five paragraphs for any sentence narrating the coordinator's conduct,
a draft's history, or a door's refusal as process.

| # | Claim | Verdict |
|---|---|---|
| C125 | no sentence narrates the coordinator's conduct | CONFIRMED — the coordinator appears nowhere; no "was dispatched", "was re-run", "was regenerated" |
| C126 | no sentence narrates a draft's history | CONFIRMED — no round counts, no "the draft said X"; "cannot drift apart **again**" refers to the *document's* count drifting, which is the defect's record, not a draft's |
| C127 | no sentence narrates a door's refusal as process | CONFIRMED — no door refusal is mentioned at all |
| C128 | no duplication splice | CONFIRMED — the window's own `PY4` check reproduced: 555 words, 0 adjacent repeats |

The closest call is "Each was written by its door to the path it was dispatched
with." It names a door, but as *provenance of a carried artifact* — the reason
those two files can be trusted where they land — not as process about this
landing's own conduct. It stands.

### 10d. Cross-artifact consistency

Banner, land message (`build/land-msg-ceremony.txt`, sha256 `fa993e19…`), and
the log entry the window's `PY2` heredoc generates
(`build/free-tree-window-ceremony.sh:110-146`) must not contradict each other.

| # | Claim | Verdict |
|---|---|---|
| C129 | nine → ten, in all three | CONFIRMED |
| C130 | the reviews condition, in all three | CONFIRMED (all three carry the same defect, R2 — consistently) |
| C131 | 7 paths / 3 hunks / 13 / 5, banner and land message | CONFIRMED |
| C132 | 236 `evidence/` files, banner and land message and log entry | CONFIRMED |
| C133 | `aba2dc7` and 10 check runs, banner and land message | CONFIRMED |
| C134 | 30 captures, banner and land message | CONFIRMED |

The land message and log entry inherit `0 Actions secrets` / `silent` from the
same fill and are stale in the same way. The land message reads "0 Actions
secrets exist, so the door is silent"; the log entry does not state the count.
Both need the same regeneration as the banner.

### A note on the dateline (not a refusal)

The banner opens `⟢ 2026-09-09`. I am reading it at 2026-09-10 02:49 IST =
2026-09-09 21:19 UTC. The precedent resolves it: the **vault** banner, merged
minutes before this door began at 2026-09-10 02:47 IST / 2026-09-09 21:17 UTC,
also carries `⟢ 2026-09-09`. Under either reading — UTC date, or the date the
work was done — `2026-09-09` matches the immediately preceding landing.
It goes stale at 2026-09-10T00:00Z (05:30 IST), about 2h10m from this reading.
If the landing slips past that, the dateline needs the same regeneration as
the numbers.

---

## 11. The refusals

### R1 — `"0 Actions secrets exist on the repository"` is false

**The claim.** Second paragraph: *"The cure lands while the old facts are still
measurable, and they were, at this landing's opening: `main`'s protection
carries no `required_pull_request_reviews`, and 0 Actions secrets exist on the
repository, so the door is silent — every judging step skipped."*

**The evidence.**

```
2026-09-10T03:01:21+0530
$ gh api repos/librationhq/platform/actions/secrets --jq '.total_count'   → 2
DOOR_APP_ID           created=2026-09-09T21:21:49Z
DOOR_APP_PRIVATE_KEY  created=2026-09-09T21:21:50Z
```

The count was `0` at my first reading and at the fill; it became `2` at
2026-09-09T21:21:49Z, inside this door's driving window. The founder is
executing RUNBOOK step 6. Re-running the banner's own generator now emits
`SECRETS 2` and `DOORSTATE partly configured (2 of 3 secrets), which door.yml
treats as unconfigured` — different bytes at two sites. A banner that its own
generator will not regenerate is not the banner that was measured.

The consequent survives — `DOOR_CONFIGURED` needs all three (`door.yml:61`), so
the door is still silent — but the banner states `0` as the ground for it, and
`0` is false.

**The narrowest cure.** Re-run `python3 build/fill-banner-ceremony.py --write`
immediately before the window, and re-door the regenerated object. Do not
hand-edit the number: the generator is the authority and the value is moving
under it.

**But the narrowest cure may not hold, and that is worth saying.** The third
secret can land at any moment, and with it `DOORSTATE` flips again to
"configured — it judges and posts". A regenerated banner can go stale between
the fill and the merge. The durable form states the fact that will not move —
that the door has never posted a review on this repository:

```
$ gh api repos/librationhq/platform/pulls/{138,140,141}/reviews   → 0 on each
```

That is true today, stays true for every pull request already closed, and does
not depend on a count the founder is changing by hand while the window runs.

### R2 — `"absent, `reviews=0`"` is false in a state the runbook makes mandatory

**The claim.** Third paragraph: *"§4.6 condition 3 said `reviews=0` and now keys
on the observable: whether `gh api repos/librationhq/platform/branches/main/protection`
carries `required_pull_request_reviews` — **absent, `reviews=0`**; present,
exactly one review, an `APPROVE` by `libration-door` …"* — and the staged §4.6
condition 3 it describes.

**The evidence.** The protection and the review are two independent switches:

- `door.yml:135` posts the review gated on `env.DOOR_CONFIGURED == 'true'` —
  the **secrets** — and on nothing else. It does not read the protection.
- `RUNBOOK.md` step 8: *"The next landing in the queue opens a pull request;
  with the secrets set, `door.yml` judges it and posts the verdict as
  `libration-door`'s review — informational until step 9."*
- `RUNBOOK.md` step 9: *"`flip-protection.sh` refuses unless it reads, live from
  `platform`: … at least one verdict — APPROVED or CHANGES_REQUESTED, never a
  COMMENT — posted by the App on one of the last thirty pull requests of this
  repository (step 8)."*

So the flip **cannot happen** until a review exists, and that review **can only**
have been posted while the protection was still absent. In that state the cured
condition 3 reads `reviews=0` and the pull request reads `reviews=1`, and the
landing fails the ceremony on its own terms — the precise failure the cure was
written to prevent, moved one step earlier. R1 shows that state is not
theoretical: two of the three secrets are already set.

**The narrowest cure.** The review *count* was never the observable; the
review's **author and verdict** are. One rule covering all three states,
replacing the two-branch sentence:

> `3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads `OPEN` ·`
> `   `CLEAN`, and **every review present is an `APPROVE` by the GitHub App`
> `   `libration-door`** — which `.github/workflows/door.yml` posts on a SAFE`
> `   verdict — **and there is at most one**. Once`
> `   `gh api repos/librationhq/platform/branches/main/protection` carries`
> `   `required_pull_request_reviews`, exactly one is also *required*. A review`
> `   by a human account, and any `REQUEST_CHANGES`, is a refusal in either`
> `   state.`

This keeps three conditions and "All three", keeps the observable in the
repository, names no RUNBOOK step, and has no branch that can go stale: it is
true with the door silent (0 reviews, at most one, none foreign), true at step 8
(1 review, the App's APPROVE), and true after the flip (1 required, 1 present).
The banner sentence must then follow the cured text.

---

## 12. What I did not verify

- **C124**, "and land with the door identity's proof evidence" — a forward
  commitment. Consistent with RUNBOOK step 5 and the log-entry template; not a
  present fact.
- I did not open `sheets/*`, `exchange/founder-lane/*`, `exchange/sealed-lane/*`,
  any `DOSSIER`, `crucible/ANSWERS*`, any `.env`, or `~/Work/Libration Docs`.
- I did not run any database suite and imported nothing from the spine.
- I did not verify the *content* of the two carried door reports beyond
  `cmp`-identity, provenance, and their first lines; the banner makes no claim
  about their content.

---

## 13. Verdict

131 of 134 claims confirmed. The banner's arithmetic is sound and independently
re-derived — 7 paths, 3 hunks, 13 added, 5 removed, 236 `evidence/` files, 30
captures, 10 check runs by name — its quotations of `main` are byte-exact, its
universals hold against their whole populations, and it breaks no strip rule.
The copilot.md cure, the carried reports, the "no code" claim and the `land.sh`
comment all stand.

It is refused on two claims, which are one event. A live number in it went false
while I drove it, so its own generator no longer generates it; and the cure it
announces has a branch that is false in exactly the state that number's change
is bringing on. The second is the one that matters: regenerating the banner
fixes R1 and leaves R2 in the repository, where it will refuse the next landing.

**Round 1 verdict: BANNER REFUSED.** (Superseded by Round 2 below; the file's
last line is the operative verdict.)

---

# ROUND 2

**Same door, same model and effort:** Claude Opus 5 (`claude-opus-5[1m]`),
maximum reasoning effort. **Driven 2026-09-10, 03:08–03:20 IST.** Same read-only
clone, re-verified at `main` = `2ab12f4`, working tree clean. Nothing edited
anywhere except this file.

## R2.0 The object, as I read it

```
$ shasum -a 256 banner-ceremony.txt
e58cb6876f0f2afeed9ac894547a803975dd0c60329189cbaa11c90bfa666862  banner-ceremony.txt
$ wc -c banner-ceremony.txt
    3880 banner-ceremony.txt
$ shasum -a 256 land-msg-ceremony.txt
ae6d6a02252565920c22d86ddaa37a484781beb49d1ef9ffd22e7b2b5f16a6ff
$ shasum -a 256 ceremony/pkg/exchange/THE_HANDOFF.md
2033b9f52075b57ddc8aa48df0099518aa88bf0de98e717bca0e77406bfd6548
```

All three match the dispatch. 3,880 bytes, 606 words, five paragraphs.

I drove the whole banner again, not only the cured sentences.
**Round-2 claims: 114 (C135–C248).** CONFIRMED 111 · REFUTED 2 · COULD NOT
VERIFY 1. Running total across both rounds: 248.

**Round 1's two refusals are cured. One new refusal, at the same seam.**

- **R1 cured** — the secrets number is measured, not stale, and the generator
  reproduces the banner.
- **R2 cured** — the state {no rule, one APPROVE} now passes; RUNBOOK step 8's
  landing is no longer refused on its own terms.
- **R3, new — `"and there is at most one"` is false**, on evidence from this
  repository: `door.yml` runs on `synchronize`, and PR #140's branch already
  drew **two** door runs on two different head shas. With the secrets set that
  is two `APPROVE` reviews on one pull request, and the clause refuses a
  landing with nothing wrong with it.

## R2.1 The round-1 refusals, re-tested

| # | Claim | Verdict | How |
|---|---|---|---|
| C135 | R1 cured: the banner's secrets number matches live | CONFIRMED | banner says `2`; `gh api …/actions/secrets --jq .total_count` → **2** at 2026-09-10T03:11:40+0530 |
| C136 | R1 cured: the generator reproduces the object | CONFIRMED | `python3 build/fill-banner-ceremony.py` now emits `SECRETS 2` and `DOORSTATE partly configured (2 of 3 secrets), which door.yml treats as unconfigured` — both are the banner's own words |
| C137 | R2 cured: {no rule, one APPROVE} passes | CONFIRMED | see R2.3, state B |
| C138 | R2 cured: the cure no longer keys the *count* to the protection | CONFIRMED | staged text keys presence-and-author to the review, and only the *requirement* to the protection |
| C139 | the dateline is now derived, not typed | CONFIRMED | `fill-banner-ceremony.py:69` — `note("LANDDATE", datetime.date.today().isoformat(), …)` → `2026-09-10`, and the banner reads `⟢ 2026-09-10` |
| C140 | the dateline is true | CONFIRMED | the window opens today, 2026-09-10 local |

*Note, not a refusal.* `LANDDATE` is the **local** date. The vault banner
immediately above it in `fix_plan.md` reads `⟢ 2026-09-09` though it merged at
2026-09-10 02:47 local (2026-09-09 21:17 UTC). So the two adjacent banners will
read 09-09 then 09-10 despite landing about an hour apart. Each is true on its
own terms; the convention is simply not the same one. Deriving it is still the
right call — it cannot go stale — and local midnight is ~20h away.

## R2.2 The inventory, re-derived

| # | Claim | Verdict | How |
|---|---|---|---|
| C141 | 2 tracked files rewritten | CONFIRMED | both tracked on `main` |
| C142 | `exchange/THE_HANDOFF.md` | CONFIRMED | package listing |
| C143 | `session/harness/copilot.md` | CONFIRMED | package listing |
| C144 | 2 door reports added under `evidence/doors/` | CONFIRMED | neither tracked on `main` |
| C145 | `banner-door-vault.md` | CONFIRMED | |
| C146 | `records-door-141.md` | CONFIRMED | |
| C147 | `session/HANDOFF_LOG.md` gains an entry | CONFIRMED | window write site `:127` |
| C148 | `evidence/doors/README.md` re-derived | CONFIRMED | window write site `:246` |
| C149 | "because it counts its own contents" | CONFIRMED | |
| C150 | this banner is appended | CONFIRMED | window write site `:147` |
| C151 | **7 paths in all** | CONFIRMED | 4 staged + 3; the window still has exactly 4 write sites |
| C152 | the head's 7 enumerates to 7 beneath it | CONFIRMED | |
| C153 | **3** hunks | CONFIRMED | my own `diff -u`: 2 + 1 |
| C154 | **14** lines added | CONFIRMED | my own count: THE_HANDOFF 12 + copilot 2 = 14 (was 13; condition 3 grew by one line) |
| C155 | **5** removed | CONFIRMED | 3 + 2 = 5, unchanged |
| C156 | scoped to the two rewritten files | CONFIRMED | |
| C157 | the blank-line gap in the counter still does not bite | CONFIRMED | `grep -c '^+$'` → 0, `grep -c '^-$'` → 0 in both diffs |
| C158 | the package still applies to `main` at `2ab12f4` | CONFIRMED | `git diff --stat dac8ebf 2ab12f4 -- <both files>` → empty |

Tree numbers re-measured, not carried over from round 1:
`evidence/` → **236**; doors before → **37**; `main` → **2ab12f4**;
`captures` missing → **30**.

## R2.3 The new condition 3, driven in all three states

The staged sentence, read verbatim from
`build/ceremony/pkg/exchange/THE_HANDOFF.md`:

> `3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads exactly`
> `   `OPEN` · `CLEAN`, and **every review present is an `APPROVE` by the GitHub`
> `   App `libration-door`** — which `.github/workflows/door.yml` posts on a SAFE`
> `   verdict — **and there is at most one**. Whether one is also *required* is`
> `   read from `gh api repos/librationhq/platform/branches/main/protection`:`
> `   while it carries no `required_pull_request_reviews`, `reviews=0` and that`
> `   one `APPROVE` both pass (the door posts whenever its secrets exist, rule or`
> `   no rule); once it does, exactly one is required. A review by a human`
> `   account, and any `REQUEST_CHANGES` or `COMMENT` by the door, is a refusal in`
> `   every state.`

### The three states the dispatch named

**State A — {no rule, no review}.** Live today: protection `has(…)` → `false`;
`gh api …/pulls/{138,140,141}/reviews` → 0 on each, and no pull request in the
last 30 carries any review at all. "Every review present is an APPROVE" is
vacuously true; "at most one" holds at 0; `reviews=0` passes. **PASSES.**

**State B — {no rule, one APPROVE}.** RUNBOOK step 8. "Every review present is
an APPROVE by libration-door" — true; "at most one" — true; "`reviews=0` and
that one `APPROVE` both pass" — the sentence names this case explicitly.
**PASSES.** This is round 1's R2, cured: the landing the flip's own pre-flight
requires is no longer refused.

**State C — {rule, one APPROVE}.** "once it does, exactly one is required" —
one present. **PASSES.**

| # | Claim | Verdict |
|---|---|---|
| C159 | condition 3 said `reviews=0` on `main` | CONFIRMED |
| C160 | "now keys on the review itself, not its count" | CONFIRMED as a description — presence and author are keyed to the review; only the *requirement* is keyed to the protection |
| C161 | "every review present is an `APPROVE` by `libration-door`" | CONFIRMED as the staged text; true in A, B, C |
| C162 | "which `.github/workflows/door.yml` posts on a SAFE verdict" | CONFIRMED — `door.yml:143` `0) EVENT=APPROVE ;;` |
| C163 | **"and there is at most one"** | **REFUTED — R3, below** |
| C164 | "whether one is also required is read from `gh api …/protection`" | CONFIRMED — the call is live and answerable |
| C165 | "while it carries no `required_pull_request_reviews`, none or that one `APPROVE` both pass" | CONFIRMED — states A and B |
| C166 | "because the door posts whenever its secrets exist, rule or no rule" | CONFIRMED — `door.yml:135` gates the post on `env.DOOR_CONFIGURED` alone; the protection is never read by the workflow |
| C167 | "once it does, exactly one is required" | CONFIRMED — RUNBOOK step 9 sets `required_approving_review_count: 1` |
| C168 | Three conditions still | CONFIRMED — staged §4.6 has exactly 3 numbered items |
| C169 | *"All three"* still | CONFIRMED — `All three, re-read at merge time, never from memory:` byte-identical to `main` |

### The three refusal cases

| # | Case | Caught? | How |
|---|---|---|---|
| C170 | a review by a human account | CONFIRMED — caught twice | the closing clause names it, *and* "every review present is an APPROVE by the GitHub App `libration-door`" already fails on the author |
| C171 | the door's `REQUEST_CHANGES` | CONFIRMED — caught twice | the closing clause names it; `door.yml:144` `1) EVENT=REQUEST_CHANGES ;;`; and the job then `exit 1`s (`:169`), so condition 2 fails too |
| C172 | the door's `COMMENT` | CONFIRMED — caught three times | the closing clause names it; `door.yml:145` `*) EVENT=COMMENT ;;` on exit 2; the job `exit 1`s ("never approves", `:170`), so condition 2 fails; and RUNBOOK step 9's pre-flight independently refuses on a COMMENT |
| C173 | "is a refusal in **every** state" | CONFIRMED | none of the three is state-dependent |
| C174 | nothing but `door.yml:158` can post a review from inside the repository | CONFIRMED | re-verified: `ai-code-gates.yml`'s `ai-review` job is a stub that only `echo`s (`:179-181`) |

## R2.4 R3 — "at most one" is false, and this repository already proves it

The dispatch asked directly: *"before the rule, two APPROVE reviews from two
runs could exist on one PR — is 'at most one' then false?"* **It is.**

**The workflow re-runs on every push.** `.github/workflows/door.yml`:

> `on:`
> `  pull_request:`
> `    types: [opened, synchronize, reopened, ready_for_review]`

**Each run POSTs a new review; nothing dedupes or replaces.** `door.yml:158`:

> `gh api --method POST "repos/$REPO/pulls/$PR/reviews" \`
> `  -f event="$EVENT" -F body=@review-body.md`

`concurrency: cancel-in-progress: true` (`:50-51`) cancels an *in-flight* run;
it cannot retract a review a completed run already posted.

**It has already happened here.** The only two pull requests the door has ever
run on, and one of them drew two runs:

```
$ gh run list --workflow=door.yml --json databaseId,headBranch,headSha,event,createdAt,attempt
id=34334793796  attempt=1  head=78798a3  event=pull_request  at=2026-09-09T09:27:22Z
id=34340021784  attempt=1  head=aba2dc7  event=pull_request  at=2026-09-09T10:24:15Z
        ^ both on branch door-the-records-door-runs-in-ci-and-posts-as-libration-door (PR #140)
id=34383…       attempt=1  head=ba8658f  event=pull_request  at=2026-09-09T20:36:37Z  (PR #141)
```

Two **distinct** runs (different `databaseId`, both `attempt=1`, so neither is a
re-run of the other) on two **different head shas** — `78798a3`, then `aba2dc7`
— 57 minutes apart. `gh api …/pulls/140/commits` now lists only `aba2dc7`: the
branch was amended and force-pushed, which is this campaign's ordinary cure
flow, and which fires `synchronize`.

Both runs posted nothing only because the secrets did not exist. **With the
secrets set — which is now two-thirds true — PR #140 would carry two `APPROVE`
reviews, and `gh pr view 140 --json reviews` would return both.** "Every review
present is an APPROVE by `libration-door`" stays true; **"and there is at most
one" is false**, and condition 3 refuses a landing with nothing wrong with it.

This is not a corner. RUNBOOK step 8 plans for exactly it: *"A REQUEST_CHANGES
from the door is a refusal to cure like any other"* — curing means pushing,
pushing means a second run, a second run means a second review. In the only
sample that exists, one pull request in two took a second run.

**The dispatch's hope that `dismiss_stale_reviews` covers the rule state does
not hold either, and it breaks the *other* clause.** A dismissed review is not
removed from the pull request; its `state` becomes `DISMISSED` and it stays in
the list `gh pr view --json reviews` returns. So post-flip, a pull request whose
door ran twice reads `[DISMISSED, APPROVED]` — "at most one" fails **and**
"every review present is an APPROVE" fails, on the dismissed entry.

*Honesty about that last paragraph:* the two-`APPROVE` case is **observed**
reachable in this repository (the run list above). The `DISMISSED` case is
**derived** from the documented review states of the GitHub API
(`APPROVED | CHANGES_REQUESTED | COMMENTED | DISMISSED | PENDING`), because no
pull request in this repository's last 30 carries any review at all, so I could
not observe a dismissal here. The refusal rests on the observed case; the
derived case only shows the fix must not lean on dismissal.

| # | Claim | Verdict |
|---|---|---|
| C175 | `door.yml` triggers on `synchronize` | CONFIRMED |
| C176 | each run POSTs a new review | CONFIRMED |
| C177 | PR #140 drew two distinct door runs on two head shas | CONFIRMED |
| C178 | therefore two `APPROVE` reviews are reachable on one PR before the flip | CONFIRMED |
| C179 | **"there is at most one"** | **REFUTED** |

### The narrowest fix

The cure moved from *the count the protection requires* to *the count present*.
It is still a count. What actually decides is the review's **author** and the
door's **latest** verdict. Change only the count clause; leave the protection
read (and so the banner's head) standing:

> `3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads exactly`
> `   `OPEN` · `CLEAN`, and in `reviews`: **every review present is by the GitHub`
> `   App `libration-door`** — it posts one per run and runs again on every push,`
> `   so more than one of its own may be present — **and its most recent is an`
> `   `APPROVE`**, which `.github/workflows/door.yml` posts on a SAFE verdict.`
> `   Whether one is also *required* is read from`
> `   `gh api repos/librationhq/platform/branches/main/protection`: while it`
> `   carries no `required_pull_request_reviews`, none and that `APPROVE` both`
> `   pass (the door posts whenever its secrets exist, rule or no rule); once it`
> `   does, one is required. A review by a human account, and a most-recent`
> `   `REQUEST_CHANGES` or `COMMENT` by the door, is a refusal in every state.`

Two words do the work: **by** in place of "is an APPROVE by" for the whole set
(author, not verdict), and **most recent** in place of "at most one". It is true
in A, B and C; true after any number of re-runs; true with a dismissed review
present (still authored by the door, still not the most recent); and it still
refuses a human review and a door refusal. Three conditions and "All three" are
untouched. Scoping the closing clause to the *most recent* review also fixes a
second-order error the current text has: a cured `REQUEST_CHANGES` from an
earlier run is still "present", so "any `REQUEST_CHANGES` … is a refusal" would
refuse a landing the door has since approved.

**Second site of the same defect, same fix.** The banner's second paragraph
says *"every lawful landing will carry **exactly one** review: the GitHub App
`libration-door`'s APPROVE."* Post-flip, a landing whose door ran twice carries
two entries. This is prose about what the flip means rather than an operative
merge condition, so it is the lesser of the two, but it is the same count error
and the same wording fixes it ("will carry the App `libration-door`'s APPROVE"
— drop the count).

| # | Claim | Verdict |
|---|---|---|
| C180 | "every lawful landing will carry exactly one review" | **REFUTED** — same count error, secondary site |

## R2.5 The rest of the banner, re-driven

Every claim below was re-measured this round, not carried from round 1.

| # | Claim | Verdict | How |
|---|---|---|---|
| C181 | since `dac8ebf` the door adds a tenth check run | CONFIRMED | `git log --diff-filter=A -- .github/workflows/door.yml` → `dac8ebf` |
| C182 | to **every non-draft** pull request | CONFIRMED | `door.yml:57` `if: github.event.pull_request.draft == false` |
| C183 | #138 had nine, #140 and #141 have ten | CONFIRMED | re-run this round |
| C184 | the flip follows this landing | CONFIRMED | RUNBOOK step 9 after step 8 |
| C185 | §4.6 as written demanded nine check runs | CONFIRMED | `main`'s condition 2 |
| C186 | and `reviews=0` | CONFIRMED | `main`'s condition 3 |
| C187 | would have refused every landing after the flip | CONFIRMED | |
| C188 | four cured statements, and the paragraph enumerates four | CONFIRMED | §4.5; condition 2; condition 3; copilot.md clause one |
| C189 | §4.5 quotation *"All nine runs must read `completed\|success`"* byte-exact | CONFIRMED | |
| C190 | §4.5 named nine; now says ten and names the tenth with them | CONFIRMED | staged block = 3 + 6 + 1 |
| C191 | PR #140's head is `aba2dc7` | CONFIRMED | `aba2dc75e216…`, re-read |
| C192 | it is the sha §4.5's own command reads | CONFIRMED | §4.5's block is `sha=$(gh pr view <n> --json headRefOid -q .headRefOid)` |
| C193 | the raw API returns **10** | CONFIRMED | re-run |
| C194 | **every one** `completed\|success` | CONFIRMED | 10 of 10 match `status=="completed" and conclusion=="success"` |
| C195–C204 | the ten names, each | CONFIRMED | all ten re-listed and matched |
| C205 | the banner's ten are the API's ten, no extra, none missing | CONFIRMED | set equality |
| C206 | condition 2 nine → ten | CONFIRMED | |
| C207 | pointed at §4.5 | CONFIRMED | `(§4.5)` present in staged, absent on `main` |
| C208 | "cannot drift apart again" | CONFIRMED | one site, not two |
| C209 | copilot.md quotation byte-exact | CONFIRMED | `main:session/harness/copilot.md:64-65` |
| C210 | clause one struck | CONFIRMED | |
| C211 | `evidence/` holds **236** tracked files | CONFIRMED | re-measured |
| C212 | under ruling 3 of 2026-09-05 | CONFIRMED | migration `574902c` |
| C213 | "a cloud clone sees all of it" | CONFIRMED | all 236 tracked |
| C214 | clause two stands, true until ruling 5 is amended | CONFIRMED | `door.yml:15-16` "drafted, not yet law" |
| C215 | that file's restatement of ruling 5 untouched | CONFIRMED | `sed -n '77,$p'` of both files `cmp`s identical |
| C216 | the two carried reports are the vault landing's | CONFIRMED | their own first lines |
| C217 | `banner-door-vault.md` `cmp`-identical to `build/vault/doors/` | CONFIRMED | re-run |
| C218 | `records-door-141.md` `cmp`-identical | CONFIRMED | re-run |
| C219 | that landing could not carry itself | CONFIRMED | #141 carried the *previous* landing's three reports |
| C220 | each written by its door to its dispatch path | CONFIRMED | `banner-door-vault-prompt.md:156`, `records-door-vault-prompt.md:26` |
| C221 | No code | CONFIRMED | re-swept |
| C222 | `tools/session.py` asserts no review count | CONFIRMED | only `"ten-minute gate"` hits |
| C223 | `tools/session.py` asserts no check-run count | CONFIRMED | control: 5 `gh pr list` hits |
| C224 | the test suite asserts no review count | CONFIRMED | the 2 apparent hits are `review` inside **`previews`** |
| C225 | the test suite asserts no check-run count | CONFIRMED | |
| C226 | nothing in the codebase changes at the flip | CONFIRMED | `land.sh`'s only runtime protection strings are about `strict: true` |
| C227 | one dated comment in `scripts/land.sh` | CONFIRMED | lines 89–135 are one contiguous comment |
| C228 | it describes the protection | CONFIRMED | `:91`, and `:119` inside the same block |
| C229 | as it was on 2026-08-19 | CONFIRMED | the date opens it; "THIS MORNING" anchors the rest |
| C230 | and stays as the record it is | CONFIRMED | not in the package; not a window write site |
| C231 | no sealed path | CONFIRMED | the 7 paths |
| C232 | no `infra/` | CONFIRMED | |
| C233 | no `sheets/` | CONFIRMED | |
| C234 | no restatement of ruling 5 | CONFIRMED | ruling-5 sites in `THE_HANDOFF.md` are `:44 :58 :74 :242 :384 :1397 :1552 :2057 :2245`; the hunks touch `:1080-1092` and `:1096-1113` — no overlap |
| C235 | no `evidence/captures/` | CONFIRMED | |
| C236 | **30** gate captures not in the repository | CONFIRMED | re-derived by `comm -23` |
| C237 | "of the evidence migration's own runs" | CONFIRMED | 9 `evidence*` |
| C238 | "and of **every** landing since" | CONFIRMED | arch 16 + cursor 1 + door 1 + vault 3; and zero captures for any of those phases are in the repo, so no landing is partly present |
| C239 | 9 + 16 + 1 + 1 + 3 = 30 | CONFIRMED | the headline enumerates |
| C240 | "and land with the door identity's proof evidence" | **COULD NOT VERIFY** | a forward commitment; consistent with RUNBOOK step 5 and the log template, but no artifact makes a future landing true |

## R2.6 The live facts, and the third secret

Measured at **2026-09-10T03:11:40+0530**:

```
$ gh api repos/librationhq/platform/branches/main/protection --jq 'has("required_pull_request_reviews")'   → false
$ gh api repos/librationhq/platform/actions/secrets --jq '.total_count'                                    → 2
   DOOR_APP_ID           created 2026-09-09T21:21:49Z
   DOOR_APP_PRIVATE_KEY  created 2026-09-09T21:21:50Z
```

| # | Claim | Verdict |
|---|---|---|
| C241 | `main`'s protection carries no `required_pull_request_reviews` | CONFIRMED |
| C242 | **2** Actions secrets exist | CONFIRMED — true at my reading, and unchanged across three checks (03:01, 03:05, 03:11) |
| C243 | "so the door is partly configured (2 of 3 secrets), which door.yml treats as unconfigured" | CONFIRMED — `door.yml:61` requires all three; with 2, `DOOR_CONFIGURED` is not `'true'` and the nine judging steps stay skipped |

### Does the phrasing survive a third secret arriving before the window?

**The sentence survives; the artifact does not.** Two different things:

- **As a claim, yes.** It is explicitly timestamped — *"and they were, at this
  landing's opening"* — so it asserts a fact about a past instant. A third
  secret arriving afterwards does not falsify a past-tense, time-stamped
  measurement, and a records door re-deriving at its own time reads the same
  sentence as history rather than as a live assertion. This is a real
  improvement on round 1, where the same clause was tenseless.
- **As bytes, no.** `DOORSTATE` would become `configured — it judges and posts`
  and `SECRETS` would become `3`. The generator would emit a different banner,
  and the object would again fail the regenerate-and-compare test that caught
  round 1's R1. The timestamp makes the sentence honest; it does not make the
  artifact reproducible.

So the honest statement is: **if the third secret lands before the window, the
banner is not false, but it is no longer the banner the generator produces** —
re-run the fill and re-door, exactly as in round 1.

And one consequence worth naming, because it lands on this very landing: with
three secrets, the door judges live, and **this landing's own pull request**
becomes the first ever judged by it. If its gate amends and force-pushes even
once — as PR #140's did — that pull request carries two `APPROVE` reviews, and
condition 3 as staged refuses it. R3 is not a defect waiting for a future
landing; with the third secret it can refuse this one.

## R2.7 The three carriers

| # | Claim | Verdict |
|---|---|---|
| C244 | banner, land message and `PY2` log template say the same thing in the same terms about condition 3 | CONFIRMED — all three carry "keyed on the review itself, not its count", "every review present is an APPROVE by libration-door", "at most one", the protection read, and the human/`REQUEST_CHANGES`/`COMMENT` refusals. They also carry R3 identically, which is at least consistent |
| C245 | the three agree on 3 hunks / 14 added / 5 removed / 7 paths | CONFIRMED — land message reads "3 hunks, 14 lines added, 5 removed" and "7 paths" |
| C246 | the three agree on 2 secrets and the door state | CONFIRMED — land message: "2 Actions secrets exist, so the door is partly configured (2 of 3 secrets), which door.yml treats as unconfigured"; the log template states no count |
| C247 | the three agree on 236, `aba2dc7`, 10 runs, 30 captures | CONFIRMED |
| C248 | `FLOOR` is internally consistent | CONFIRMED — the script's comment records `FLOOR_MEASURED: 303` and its own instruction is "that count minus six"; `FLOOR = 297` and 303 − 6 = 297. My in-memory render of the template counts 305 words, above the floor, so the guard passes |

### Universals and the strip rule, re-swept

26 universal tokens this round (`no` ×9, `every` ×7, `all` ×4, `exactly` ×2,
`none`, `any`, `each`, `nothing`) — three more than round 1, all in the rewritten
condition-3 sentence. Each tested against its whole population above. Two fail,
both the same count error: **"there is at most one"** (C163/C179) and
**"exactly one review"** (C180). The remaining 24 hold.

Duplication-splice check reproduced from the window's own `PY4` block: 606
words, 0 adjacent repeats.

Strip rule: no sentence narrates the coordinator's conduct, a draft's history,
or a door's refusal as process. The banner does not mention round 1, this
door, or the cure's authorship — correctly, since the strip rule exists to keep
exactly that out. Clean.

## R2.8 Verdict

111 of 114 round-2 claims confirmed. Both round-1 refusals are properly cured at
their sources, not papered over: the secrets number is measured and the
generator reproduces the banner; and condition 3 no longer demands `reviews=0`
in a state the founder's own runbook makes mandatory, so RUNBOOK step 8's
landing now passes. The arithmetic moved correctly with the edit (13 → 14 added
lines), the dateline is derived instead of typed, and all three carriers say the
same thing in the same terms.

It is refused on one clause, and the clause is the same mistake one level down.
Round 1's cure replaced *the count the protection requires* with *the count
present*. It is still a count, and a count is the wrong observable: `door.yml`
runs on `synchronize` and posts a fresh review each time, and PR #140's branch
already drew two runs on two head shas. With the third secret — the founder's
hand, possibly minutes away — two `APPROVE` reviews on one pull request is an
ordinary Tuesday, and "at most one" refuses a landing with nothing wrong with
it, possibly this one.

The fix is two words: key the set on the review's **author**, and the verdict on
the door's **most recent** review. That is true in every state, survives any
number of re-runs and any dismissal, keeps the protection read and so the
banner's head, keeps three conditions and "All three" — and it also repairs the
second-order error where a cured `REQUEST_CHANGES` from an earlier run would
refuse a landing the door has since approved.

**Round 2 verdict: BANNER REFUSED.** (Superseded by Round 3 below; the file's
last line is the operative verdict.)

---

# ROUND 3

**Same door, same model and effort:** Claude Opus 5 (`claude-opus-5[1m]`),
maximum reasoning effort. **Driven 2026-09-10, 03:18–03:30 IST.** Same read-only
clone, re-verified at `main` = `2ab12f4`, working tree clean. Nothing edited
anywhere except this file.

## R3.0 The object, as I read it

```
$ shasum -a 256 banner-ceremony.txt
894d7bd9bd4ef8ee9c265264c0de99e43428e80893e21988b9b46d0269b6df14  banner-ceremony.txt
$ wc -c banner-ceremony.txt
    4066 banner-ceremony.txt
$ shasum -a 256 land-msg-ceremony.txt
90cedc2a4a23af07bac3ce8afcaf8277869d83d5753f34adec083c6738cc318c
$ shasum -a 256 ceremony/pkg/exchange/THE_HANDOFF.md
58802297397d834e2448cba057a8ebf3ca3f65c0400b2211369bb9bf7196131e
```

All three match the dispatch. 4,066 bytes, 639 words, five paragraphs.

I drove the whole banner again. **Round-3 claims: 106 (C249–C354).**
CONFIRMED 105 · REFUTED 0 · COULD NOT VERIFY 1. Running total across three
rounds: **354.**

**R3 is cured, and the cure is right for the reason it was proposed.** The two
words landed: the set is keyed on the review's **author**, the verdict on the
door's **most recent** review. `exactly` and `at most one` no longer appear
anywhere in the banner (`grep` count: 0 and 0). All six review states I can
construct now resolve correctly, including the two that were wrong before.

## R3.1 The numbers, re-derived

| # | Claim | Verdict | How |
|---|---|---|---|
| C249 | 2 tracked files rewritten | CONFIRMED | both tracked on `main` |
| C250 | `exchange/THE_HANDOFF.md` | CONFIRMED | package listing |
| C251 | `session/harness/copilot.md` | CONFIRMED | package listing |
| C252 | 2 door reports added under `evidence/doors/` | CONFIRMED | neither on `main` |
| C253 | `banner-door-vault.md` | CONFIRMED | |
| C254 | `records-door-141.md` | CONFIRMED | |
| C255 | `session/HANDOFF_LOG.md` gains an entry | CONFIRMED | window write site `:127` |
| C256 | `evidence/doors/README.md` re-derived | CONFIRMED | window write site `:246` |
| C257 | "because it counts its own contents" | CONFIRMED | |
| C258 | this banner is appended | CONFIRMED | window write site `:147` |
| C259 | **7 paths in all** | CONFIRMED | 4 staged + 3; still exactly 4 write sites in the window |
| C260 | the head's 7 enumerates to 7 beneath it | CONFIRMED | |
| C261 | **3** hunks | CONFIRMED | my own `diff -u`: 2 + 1 |
| C262 | **16** lines added | CONFIRMED | my own count: THE_HANDOFF **14** + copilot **2** = 16 (14 → 16; condition 3 grew by two lines) |
| C263 | **5** removed | CONFIRMED | 3 + 2, unchanged across all three rounds |
| C264 | scoped to the two rewritten files | CONFIRMED | |
| C265 | the counter's blank-line gap still does not bite | CONFIRMED | `grep -c '^+$'` → 0, `grep -c '^-$'` → 0 |
| C266 | the package still applies to `main` at `2ab12f4` | CONFIRMED | `git diff --stat dac8ebf 2ab12f4 -- <both>` → empty |
| C267 | dateline `⟢ 2026-09-10` | CONFIRMED | `LANDDATE` = `datetime.date.today()` → `2026-09-10`; the window opens today |
| C268 | `evidence/` holds **236** tracked files | CONFIRMED | re-measured |
| C269 | **30** captures missing | CONFIRMED | re-derived by `comm -23` |
| C270 | PR #140's head is `aba2dc7` | CONFIRMED | re-read |
| C271 | **10** check runs, **every one** `completed\|success` | CONFIRMED | 10 total, 10 matching `completed`+`success` |
| C272–C281 | the ten names, each | CONFIRMED | all ten re-listed and set-matched |
| C282 | `main`'s protection carries no `required_pull_request_reviews` | CONFIRMED | `has(…)` → `false` at 03:21:53+0530 |
| C283 | **2** Actions secrets | CONFIRMED | still 2; checked at 03:01, 03:05, 03:11, 03:16, 03:21 |
| C284 | "partly configured (2 of 3 secrets), which door.yml treats as unconfigured" | CONFIRMED | `door.yml:61` needs all three |

## R3.2 The new condition 3, driven state by state

The staged sentence, read verbatim from
`build/ceremony/pkg/exchange/THE_HANDOFF.md`:

> `3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads exactly`
> `   `OPEN` · `CLEAN`, **every review present is by the GitHub App`
> `   `libration-door`** — `.github/workflows/door.yml` posts one review per run,`
> `   so a re-run leaves an older one behind — **and the door's most recent`
> `   review is an `APPROVE`**, which it posts on a SAFE verdict. Whether that`
> `   approval is also *required* is read from`
> `   `gh api repos/librationhq/platform/branches/main/protection`: while it`
> `   carries no `required_pull_request_reviews`, no review and the door's`
> `   `APPROVE` both pass (the door posts whenever its secrets exist, rule or no`
> `   rule); once it does, the door's `APPROVE` is required. A review by a human`
> `   account is a refusal in every state; a `REQUEST_CHANGES` or `COMMENT` as the`
> `   door's most recent review is a refusal until a later run approves.`

### The six states, including the three the dispatch named

| # | State | Should | Reads | Verdict |
|---|---|---|---|---|
| C285 | **{no rule, no review}** — today | pass | author clause vacuous; "no review … pass[es]" names it explicitly | **PASSES** ✓ |
| C286 | **{no rule, one APPROVE}** — RUNBOOK step 8 | pass | all by the App; most recent is APPROVE; "the door's `APPROVE`" passes without the rule | **PASSES** ✓ |
| C287 | **{no rule, two APPROVEs}** — the #140 case | pass | both by the App; most recent is an APPROVE; no count is consulted | **PASSES** ✓ — R3 cured |
| C288 | **APPROVE then REQUEST_CHANGES** | refuse | most recent is not an APPROVE; and the closing clause names `REQUEST_CHANGES`-as-most-recent | **REFUSED** ✓ |
| C289 | **REQUEST_CHANGES then APPROVE** | pass | most recent is an APPROVE; "*until a later run approves*" permits it explicitly | **PASSES** ✓ — round 2's second-order bug is gone |
| C290 | **{rule, DISMISSED older + APPROVE}** | pass | a dismissed review's **author** is unchanged, so "every review present is **by** the App" still holds; most recent is the APPROVE | **PASSES** ✓ |

C290 is the one that vindicates the author-not-verdict wording: round 2's "every
review present **is an APPROVE**" broke on the dismissed entry; "is **by**" does
not.

### The refusal cases

| # | Case | Verdict | How |
|---|---|---|---|
| C291 | a review by a human account | REFUSED, caught twice | "A review by a human account is a refusal in every state", and the author clause already fails |
| C292 | a review by any *other* bot or App | REFUSED | the author clause is general; the human clause is a named instance of it, not the whole guard |
| C293 | the door's `REQUEST_CHANGES` as most recent | REFUSED, caught twice | the closing clause; and `door.yml:169` `exit 1` on code 1, so condition 2's check run is not `success` |
| C294 | the door's `COMMENT` as most recent | REFUSED, caught three times | the closing clause; `door.yml:170` "never approves" `exit 1`; and `flip-protection.sh:49` independently excludes `COMMENTED` from what counts as a verdict |
| C295 | "is a refusal in every state" (human) | CONFIRMED | not state-dependent |
| C296 | "is a refusal **until a later run approves**" | CONFIRMED | correctly scoped to *most recent*, so a cured refusal is not held against the landing |
| C297 | Three conditions still | CONFIRMED | staged §4.6 has exactly 3 numbered items |
| C298 | *"All three"* still | CONFIRMED | `All three, re-read at merge time, never from memory:` byte-identical to `main` |
| C299 | "never a count" | CONFIRMED | the condition turns on author, recency and the protection; no threshold anywhere. `grep` on the banner: `exactly` → 0, `at most one` → 0 |

## R3.3 "posts one review per run" — is it exactly true?

**Yes on the path that posts, and never more than one — which is all the clause
it supports needs.**

- **Exactly one POST exists in the whole workflow.** `door.yml:158`,
  `gh api --method POST "repos/$REPO/pulls/$PR/reviews"`, inside the single step
  *"Post the verdict as the door's review"*. No loop, no retry, no second site.
- **The step is reached on every verdict, including exit 2.** `Judge`
  (`:100-113`) runs under `set +e` and records the code into `$GITHUB_OUTPUT`
  rather than failing. Its own comment says so: *"`set +e` so the step records it
  instead of failing on 1; the failure decision is made last, after the review is
  posted."* So codes 0, 1 and 2 all reach the POST, and the `case` at `:143-146`
  maps them to `APPROVE`, `REQUEST_CHANGES`, `COMMENT` — **one review either
  way, including the exit-2 COMMENT the dispatch asked about.**
- **Strictly it is *at most* one per run.** A run that dies before the post step
  — checkout, toolchain, or the token mint failing, a runner lost, or
  `concurrency: cancel-in-progress: true` (`:50-51`) cancelling it mid-flight —
  posts zero. It can never post two.

| # | Claim | Verdict |
|---|---|---|
| C300 | "posts one review per run" | CONFIRMED — exactly one whenever it posts, never more, occasionally none |
| C301 | "so a re-run leaves an older one behind" | CONFIRMED — nothing in the workflow deletes or edits an earlier review; only ever POST |
| C302 | the exit-2 COMMENT is still one review | CONFIRMED — `door.yml:145` `*) EVENT=COMMENT ;;` |

The clause's load-bearing content is *reviews accumulate, never collapse*, and
that holds absolutely. Worth naming, since it cuts the other way: `cancel-in-progress`
means a rapid second push usually cancels the first run before it posts, so two
reviews need the first run to have **completed** — which is exactly what
happened on #140 (two completed runs, 57 minutes apart).

## R3.4 How a records door should read "most recent"

The dispatch asked whether "most recent" needs `by submitted_at` or whether the
API's order is enough. **The order is enough in practice; read `submittedAt`
anyway, and the campaign already does.**

- **The repository's own two scripts settle the idiom.**
  `build/identity/prove-on-throwaway.sh:65` already prints
  `"   review by \(.user.login) (\(.user.type)): \(.state) at \(.submitted_at)"`
  — it reads `submitted_at` explicitly rather than trusting position.
- **Both APIs return reviews oldest-first** — REST
  `GET /pulls/{n}/reviews` documents chronological order, and GraphQL
  `reviews(first:50)` (used by `flip-protection.sh:47`) returns creation order —
  so "last element" is right today. But `gh pr view --json reviews` is the
  GraphQL path, and its ordering is not documented as a guarantee the way REST's
  is. Sorting costs one `jq` clause and removes the dependency.
- **Dismissal does not move a review.** Dismissing changes `state` to
  `DISMISSED`; it does not rewrite `submitted_at`. So sorting by `submittedAt`
  keeps a dismissed older approval behind the fresh one — which is what C290
  needs.
- **The concrete read**, in the spirit of the two scripts above:

  ```
  gh pr view <n> --json reviews \
    --jq '.reviews | sort_by(.submittedAt) | last | "\(.author.login) \(.state)"'
  ```

| # | Claim | Verdict |
|---|---|---|
| C303 | "the door's most recent review" is well defined | CONFIRMED — `submitted_at`/`submittedAt` is carried on every submitted review |
| C304 | dismissal does not disturb the ordering | CONFIRMED — dismissal sets `state`, not `submitted_at` |
| C305 | the campaign already reads `submitted_at` | CONFIRMED — `prove-on-throwaway.sh:65` |

### One implementation note the prose leaves open (not a defect in the banner)

A GitHub App's review carries the login **`libration-door[bot]`**, not the bare
`libration-door`. The banner and §4.6 name the App in prose, which is correct;
a records door that implements it with a literal `==` would match nothing. The
repository's own two scripts already show the idiom, and both guard on the type
as well as the name:

> `prove-on-throwaway.sh:63` — `select(.user.type=="Bot" and (.user.login|startswith("libration-door")))`
> `flip-protection.sh:49` — `select(.author.__typename=="Bot" and (.author.login|startswith("libration-door")) and (.state=="APPROVED" or .state=="CHANGES_REQUESTED"))`

| # | Claim | Verdict |
|---|---|---|
| C306 | naming the App in prose is accurate | CONFIRMED — it is the App `libration-door`; `[bot]` is GitHub's login suffix, not a different identity |
| C307 | the campaign's own scripts already handle the suffix | CONFIRMED — both use `startswith` plus a Bot-type guard |

*Honesty:* no pull request in this repository's last 30 carries any review, so I
could not observe a `[bot]` login, a `DISMISSED` state, or the array order here.
C290, C303, C304 and C306 are derived from the documented API and from what the
campaign's own scripts guard against — the same standing I gave the dismissal
case in round 2. Nothing in the verdict rests on an unobserved claim: the states
that decide it (C285, C287, C288, C289) turn on the sentence's own wording,
which I read directly.

## R3.5 The rest of the banner, re-driven

| # | Claim | Verdict | How |
|---|---|---|---|
| C308 | since `dac8ebf` the door adds a tenth check run | CONFIRMED | `--diff-filter=A` → `dac8ebf` |
| C309 | to **every non-draft** pull request | CONFIRMED | `door.yml:57` |
| C310 | #138 nine, #140/#141 ten | CONFIRMED | re-run |
| C311 | the flip follows this landing | CONFIRMED | RUNBOOK step 9 after step 8 |
| C312 | "every lawful landing will carry the App's APPROVE **as its latest review**" | CONFIRMED — round 2's `exactly one review` is gone, and the replacement is true of the two-run case | the count wording no longer appears |
| C313 | §4.6 as written demanded nine check runs | CONFIRMED | `main`'s condition 2 |
| C314 | and `reviews=0` | CONFIRMED | `main`'s condition 3 |
| C315 | would have refused every landing after the flip | CONFIRMED | |
| C316 | "at this landing's opening" timestamp | CONFIRMED | still a past-tense, time-stamped measurement |
| C317 | four cured statements, and four are enumerated | CONFIRMED | §4.5; condition 2; condition 3; copilot.md clause one |
| C318 | §4.5 quotation byte-exact | CONFIRMED | |
| C319 | §4.5 named nine; now ten, naming the tenth | CONFIRMED | staged block = 3 + 6 + 1 |
| C320 | `aba2dc7` is the sha §4.5's own command reads | CONFIRMED | §4.5's `sha=$(gh pr view <n> --json headRefOid …)` |
| C321 | condition 2 nine → ten, pointed at §4.5 | CONFIRMED | `(§4.5)` present in staged, absent on `main` |
| C322 | "cannot drift apart again" | CONFIRMED | one site, not two |
| C323 | "keys on the review's author and the door's latest verdict" | CONFIRMED | accurate description of the staged text |
| C324 | copilot.md quotation byte-exact | CONFIRMED | `main:…copilot.md:64-65` |
| C325 | clause one struck, clause two stands | CONFIRMED | |
| C326 | 236 tracked files under `evidence/` | CONFIRMED | |
| C327 | under ruling 3 of 2026-09-05 | CONFIRMED | migration `574902c` |
| C328 | "a cloud clone sees all of it" | CONFIRMED | all 236 tracked |
| C329 | "true until ruling 5 is amended" | CONFIRMED | `door.yml:15-16` |
| C330 | restatement of ruling 5 untouched | CONFIRMED | `sed -n '77,$p'` of both `cmp`s identical |
| C331 | the carried reports are the vault landing's | CONFIRMED | their first lines |
| C332 | `banner-door-vault.md` `cmp`-identical | CONFIRMED | re-run |
| C333 | `records-door-141.md` `cmp`-identical | CONFIRMED | re-run |
| C334 | that landing could not carry itself | CONFIRMED | #141 carried the previous landing's three |
| C335 | each written by its door to its dispatch path | CONFIRMED | the two prompt files name exactly those paths |
| C336 | No code | CONFIRMED | re-swept |
| C337 | `session.py` asserts no review count | CONFIRMED | only `"ten-minute gate"` |
| C338 | `session.py` asserts no check-run count | CONFIRMED | control: 5 `gh pr list` hits |
| C339 | the tests assert no review count | CONFIRMED | the 2 apparent hits are `review` inside **`previews`** |
| C340 | the tests assert no check-run count | CONFIRMED | |
| C341 | nothing in the codebase changes at the flip | CONFIRMED | `land.sh`'s runtime protection strings are only about `strict: true` |
| C342 | one dated comment in `scripts/land.sh` | CONFIRMED | lines 89–135, one contiguous block |
| C343 | describing the protection as it was on 2026-08-19 | CONFIRMED | the date opens it; "THIS MORNING" anchors it |
| C344 | and stays as the record it is | CONFIRMED | not in the package, not a write site |
| C345 | no sealed path, no `infra/`, no `sheets/` | CONFIRMED | the 7 paths |
| C346 | no restatement of ruling 5 | CONFIRMED | ruling-5 sites `:44 :58 :74 :242 :384 :1397 :1552 :2057 :2245`; hunks touch `:1080-1092` and `:1096-1115` — no overlap |
| C347 | no `evidence/captures/`; **30** gate captures | CONFIRMED | |
| C348 | "of the evidence migration's own runs and of every landing since" | CONFIRMED | 9 + 16 + 1 + 1 + 3 = 30, and zero captures for any of those phases are in the repo |
| C349 | "and land with the door identity's proof evidence" | **COULD NOT VERIFY** | a forward commitment; consistent with RUNBOOK step 5 and the log template, but no artifact makes a future landing true |

## R3.6 The four carriers

| # | Claim | Verdict |
|---|---|---|
| C350 | banner, staged §4.6, land message and `PY2` template say the same thing about condition 3 | CONFIRMED — all four carry author-not-count, "one per run / a re-run leaves an older one behind", "most recent … APPROVE", the protection read, and the human / `REQUEST_CHANGES` / `COMMENT` refusals. The land message and PY2 compress the parenthetical but contradict nothing |
| C351 | all four dropped the count wording together | CONFIRMED — the WHY paragraph now reads "as its latest review" in both banner and land message; `exactly one review` appears in neither |
| C352 | the four agree on 3 hunks / 16 added / 5 removed / 7 paths | CONFIRMED — land message: "3 hunks, 16 lines added, 5 removed" and "7 paths" |
| C353 | the four agree on 2 secrets, the door state, 236, `aba2dc7`, 10 runs, 30 captures | CONFIRMED |
| C354 | `FLOOR` is internally consistent | CONFIRMED — comment records `FLOOR_MEASURED: 320`, the script's own rule is "that count minus six", and `FLOOR = 314`; 320 − 6 = 314 |

### Universals and the strip rule, re-swept

24 universal tokens (`no` ×10, `every` ×7, `all` ×4, `never`, `each`,
`nothing`) — two fewer than round 2, because `exactly` ×2 is gone. Every one
tested against its whole population above; **all 24 hold.** The new `never` is
"never a count" (C299), which is true of the staged condition.

Duplication-splice check reproduced from the window's `PY4` block: 639 words, 0
adjacent repeats. Five paragraphs, opening on `**⟢`.

Strip rule: clean. No sentence narrates the coordinator's conduct, a draft's
history, or a door's refusal as process. Across three rounds the banner has been
rewritten twice and says nothing about it — which is the rule working.

## R3.7 The third secret, again

Still **2** at 03:21:53+0530, unchanged across five readings spanning 20
minutes. The banner's clause is time-stamped ("at this landing's opening"), so
it stays honest if the third arrives later. The standing caveat from round 2 is
unchanged and is not a refusal: **if the third secret lands before the window
runs, the object is not false but the generator no longer produces it** —
`DOORSTATE` becomes `configured — it judges and posts` — so re-run the fill and
re-door. Regenerate-and-compare is the check that catches it.

And the consequence still stands: with three secrets, this landing's own pull
request is the first judged live by the door. Under the round-3 sentence that is
now fine — two APPROVEs from an amend-and-force-push pass (C287), and a cured
`REQUEST_CHANGES` passes (C289). The defect that made that dangerous is gone.

## R3.8 Verdict

105 of 106 round-3 claims confirmed; the one exception is a forward commitment
no artifact can settle. Nothing is refuted.

The banner's arithmetic is independently re-derived and moved correctly with the
edit (14 → 16 added lines). Its quotations of `main` are byte-exact. Its ten
check runs match the raw API by name. Its live facts match five readings taken
over twenty minutes. Its universals — 24 of them — hold against their whole
populations. Four carriers say the same thing in the same terms. It breaks no
strip rule.

The clause that failed twice is now right, and right for the structural reason
rather than by patching the case that was found: keying the set on the review's
**author** survives dismissal, and keying the verdict on the door's **most
recent** review survives re-runs in both directions — two APPROVEs pass, a
cured `REQUEST_CHANGES` passes, an uncured one is refused. No count remains
anywhere in the condition, which is what made the first two versions brittle.
"Posts one review per run" is exactly true of `door.yml` on every path that
posts, including the exit-2 COMMENT, and can only ever be fewer, never more.

Two implementation notes travel with it, neither a defect in the banner: a
records door must read `submittedAt` to order the reviews, and must match the
App's login the way `prove-on-throwaway.sh:63` and `flip-protection.sh:49`
already do — `startswith("libration-door")` with a Bot-type guard, because the
login carries a `[bot]` suffix.

**Round 3 verdict: BANNER SAFE.** (Superseded by Round 4 below, which drives a
delta the gate produced after this verdict; the file's last line is the
operative verdict.)

---

# ROUND 4

**Same door, same model and effort:** Claude Opus 5 (`claude-opus-5[1m]`),
maximum reasoning effort. **Driven 2026-09-10, 03:44–04:00 IST.** Same read-only
clone, `main` = `2ab12f4`, working tree clean (the window's products were undone;
nothing was committed). Nothing edited anywhere except this file.

**A NOTE ON THIS FILE'S OWN SAFETY.** This report is carried into the repository
by the next landing and is therefore bound by the same whole-tree guard that
refused the first gate run. **I have not written either of the two retired claim
strings anywhere in this file**, in any round — not in prose, not in a quotation,
not in a command. I refer to them only as "the two retired claim strings the
guard names in its `stale` tuple", and where I needed them for a grep I recovered
them programmatically from `test_corpus.py` at run time rather than typing them.
Verified against my own file at the end of this round: **0 occurrences of each.**
No redaction of this report was required, because nothing was ever put in it to
redact.

## R4.0 The object, as I read it

```
$ shasum -a 256 banner-ceremony.txt
18a9e9680e0a20aaa8d19907f85b3bf35cafdb7e915ca44b7ec01ef8e09833b9  banner-ceremony.txt
$ wc -c banner-ceremony.txt
    4578 banner-ceremony.txt
$ shasum -a 256 land-msg-ceremony.txt
41c56e8cd9bc2903ce7639641d79fe7c5fc677e7a6b0279ffc86fde2edb1e74f
$ shasum -a 256 ceremony/pkg/evidence/doors/banner-door-vault.md
2310b4b41afffe1255386b3bf4e0ae39c375c170d24bd67975fe0a8088af72a4
```

All match the dispatch. 4,578 bytes, 722 words, five paragraphs.

**Round-4 claims: 62 (C355–C416).** CONFIRMED 60 · REFUTED 1 · COULD NOT
VERIFY 1. Running total: **416.**

**The redaction itself is sound, disclosed, minimal, and has precedent. One
sentence describing the guard is wrong, in all three carriers.**

- The gate's refusal, the redaction's extent, the surviving-string sweep and the
  "no landed door report is edited" claim all confirm — the last one exactly.
- **R4 — the guard has TWO exclusions and the banner names one.** The guard's
  own docstring says *"TWO EXCLUSIONS, BOTH NAMED"*; `fix_plan.md` is the other,
  and it is the file this banner lands in.

## R4.1 The guard, read at source

`packages/spine/tests/test_corpus.py:2893`,
`test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE`. Mechanism, read line by
line:

```python
root = pathlib.Path(__file__).resolve().parents[3]      # the repo root
...
for path in root.rglob("*"):
    rel = path.relative_to(root).as_posix()
    if not path.is_file() or rel == "fix_plan.md":       # ← exclusion 1
        continue
    if skip_dirs & set(rel.split("/")):                  # .git, node_modules, dist,
        continue                                         #   __pycache__, .pytest_cache, .venv
    ...
    if rel == declaring:                                 # declaring = the test file itself
        for ln in text.splitlines():
            if ("A40-RETIRED-CLAIM" in ln
                    and any(c in ln for c in stale)):    # ← exclusion 2: sentinel AND
                sentinels += 1                           #   forbidden string ON THE SAME LINE
                continue
            kept.append(ln)
        text = "\n".join(kept)
    if any(claim in text for claim in stale):
        offenders.append(rel)
self.assertEqual(2, sentinels, ...)
self.assertEqual([], sorted(offenders), ...)
self.assertGreaterEqual(read, 300, ...)
```

| # | Claim | Verdict | How |
|---|---|---|---|
| C355 | it is a whole-tree guard | CONFIRMED | `root.rglob("*")` from the repo root, with a `read >= 300` liveness floor |
| C356 | the sentinel exemption is scoped to `test_corpus.py` only | CONFIRMED | the stripping loop runs only under `if rel == declaring`, `declaring = "packages/spine/tests/test_corpus.py"`. In any other file a sentinel does nothing |
| C357 | a line is exempt only where sentinel and forbidden string appear **together** | CONFIRMED | `"A40-RETIRED-CLAIM" in ln and any(c in ln for c in stale)` |
| C358 | `sentinels` must equal **exactly 2** | CONFIRMED | `self.assertEqual(2, sentinels, …)` — "the exemption is TWO … Every extra one is a stale sentence this guard has been told to walk past" |
| C359 | the guard's own docstring says the exemption is lines, never the file | CONFIRMED | *"The exemption is two LINES carrying a sentinel, never this file: every other line of `test_corpus.py` is bound by the rule"* |
| C360 | **the guard forbids the strings "in every file but its own declaring test"** | **REFUTED — R4, below** | `fix_plan.md` is skipped outright |

## R4.2 R4 — the guard has two exclusions; the banner names one

**The claim.** The WHAT IS CARRIED paragraph: *"`banner-door-vault.md` quoted,
while describing `test_corpus.py`'s whole-tree guard, the two retired claim
strings **that guard forbids in every file but its own declaring test**…"*

**The evidence.** The loop's first statement excludes `fix_plan.md` by name,
before any reading:

```python
if not path.is_file() or rel == "fix_plan.md":
    continue
```

and the guard's docstring says so in a heading:

> `**TWO EXCLUSIONS, BOTH NAMED, AND NEITHER IS A FILE-SHAPED HOLE.**`
>
> `  * \`fix_plan.md\` — the restore point, and it RECORDS the staleness as a`
> `    finding. Deleting the sentence there would destroy the record of the`
> `    defect, which is the opposite of the repair. **A retired sentence belongs`
> `    in the ledger and nowhere else.**`
> `  * **the two lines below that DECLARE the retired claims** …`

So the guard has two exclusions; the banner names the second and omits the
first. The universal "in every file but its own declaring test" is false.

**Why this is not a harmless imprecision.** Three things compound:

1. **The banner lands in `fix_plan.md`** — the window writes it there
   (`free-tree-window-ceremony.sh:147`). The sentence is false in the very file
   that carries it, and the file it is false about is that same file.
2. **It hides the option the guard was designed to leave open.** The guard's
   author put the exclusion there deliberately, with a reason stated in the
   docstring: the ledger is where a retired sentence *belongs*. A future maker
   hitting this same collision reads this banner — in `fix_plan.md` — and
   learns that redaction is the only way out, when recording the finding in the
   ledger is expressly permitted. That is the same shape as the defects of
   rounds 2 and 3: a rule stated so as to refuse a lawful option.
3. **All three carriers repeat it**, so it is systematic, not a slip: the land
   message reads *"forbids in every file but its own"*, and the `PY2` log entry
   reads *"forbids outside its own declaring test"*.

**The narrowest cure.** Name both exclusions. In the banner, three words:

> `… the two retired claim strings that guard forbids in every file but`
> `\`fix_plan.md\` and its own declaring test …`

with the matching change in the land message and in the `PY2` template. Nothing
else in the paragraph moves, and `FLOOR` shifts by at most a word or two.

| # | Claim | Verdict |
|---|---|---|
| C361 | `fix_plan.md` is excluded from the guard | CONFIRMED |
| C362 | the guard's docstring calls it one of two exclusions | CONFIRMED |
| C363 | the banner names one of the two | **REFUTED** |
| C364 | the land message repeats the omission | CONFIRMED (as an observation) |
| C365 | the `PY2` template repeats it | CONFIRMED (as an observation) |

## R4.3 The gate's first run refused on exactly this

`captures/land-capture-ceremony.txt` (51,917 bytes, written 2026-09-10
03:47:42), the row and the assertion, ANSI stripped:

> `• gate: spine-statespec        $ python3 evals/statespec_shards.py`
> `  ✗ FAIL (exit 1)`
> `        AssertionError: Lists differ: [] != ['evidence/doors/banner-door-vault.md']`
> `        + ['evidence/doors/banner-door-vault.md'] : the RETIRED claim is still`
> `        standing somewhere: ['evidence/doors/banner-door-vault.md'].`
> `        \`prompts_for\` IS the ratified builder (\`A40-PROMPT-RAT 2026-08-15\`) and`
> `        every sentence saying otherwise is a false statement about this tip`

and the ending:

> `land: ✗ RED — the oracle failed. Nothing committed.`

| # | Claim | Verdict | How |
|---|---|---|---|
| C366 | the first gate run went RED | CONFIRMED | `land: ✗ RED — the oracle failed.` at `:456` |
| C367 | on `test_the_STALE_REFUSAL_IS_GONE_FROM_THE_WHOLE_TREE` | CONFIRMED | the assertion message is that test's, verbatim |
| C368 | the offender was `evidence/doors/banner-door-vault.md` | CONFIRMED | the offenders list has exactly one element, that path |
| C369 | **exactly one** offender | CONFIRMED | `Second list contains 1 additional elements.` |
| C370 | nothing was committed | CONFIRMED | `Nothing committed.`; and `main` is still `2ab12f4` with a clean tree |
| C371 | the tree was returned to a clean `2ab12f4` | CONFIRMED | `git status --porcelain` empty; `git rev-parse --short main` → `2ab12f4` |
| C372 | 1,042 tests ran in that shard before the failure | CONFIRMED | `Ran 1042 tests in 899.014s` … `FAILED (failures=1)` — one failure, not a cascade |

## R4.4 The redaction: extent, proved by reconstruction

Rather than eyeball the diff, I reconstructed it. I recovered the two forbidden
literals programmatically from `test_corpus.py`'s `stale` tuple, substituted each
bracketed note in the landed copy back to its literal, and compared to the
door's original:

```
literals recovered from test_corpus.py: 2, lengths [23, 24]
  door original  occurrences: [1, 1]
  landed copy    occurrences: [0, 0]
  bracketed notes in landed copy: 2
  rebuilt == original ?  True
```

**`rebuilt == original` is True** — the landed copy, with the two notes replaced
by what they say was removed, is byte-identical to the door's report. That is
the strongest available form of "differs by those two spans and nothing else":
not "the diff looks like two lines", but "putting the two spans back reproduces
the original exactly".

| # | Claim | Verdict | How |
|---|---|---|---|
| C373 | the copy differs from the original by those two spans **and nothing else** | CONFIRMED | reconstruction is byte-identical |
| C374 | `cmp` first difference at line 1469 | CONFIRMED | `differ: char 100067, line 1469` |
| C375 | the diff is one hunk, 2 lines changed | CONFIRMED | `diff -u` → 1 hunk, 2 added, 2 removed |
| C376 | each quoted string is replaced by a bracketed note | CONFIRMED | two notes, each naming what was removed and why |
| C377 | the notes say why | CONFIRMED | note 1 names the guard, its scope, and that the original is unchanged in the campaign directory; note 2 says "REDACTED likewise" |
| C378 | the original in `build/vault/doors/` is unchanged | CONFIRMED | 157,317 bytes, mtime `Sep 9 17:54:33` — the same byte count I recorded in round 1 and an mtime predating this landing |
| C379 | `records-door-141.md` is still `cmp`-identical | CONFIRMED | `cmp` → identical; only one of the two carried reports is redacted |
| C380 | the landed copy's sha256 is `2310b4b4…` | CONFIRMED | matches the dispatch |
| C381 | the landed copy is 157,520 bytes (203 more than the original) | CONFIRMED | the notes are longer than the strings they replace |

**Round 1's figure reconciled.** In round 1 I recorded this file at 157,317
bytes. It still is. My round-4 reconstruction printed 155,754 because Python's
`read_text()` counts *characters*; the file carries ~1,500 multi-byte glyphs.
No drift — I checked because a 1,563 shortfall would have refuted C378.

## R4.5 No retired string survives anywhere it would land

Swept with the two literals recovered from the test, over the banner, the land
message, the window script, the maker report, all four package files, and this
report:

```
files scanned: 9 | offenders: 0
MY REPORT occurrences: [0, 0]
```

| # | Claim | Verdict |
|---|---|---|
| C382 | no retired string in the package | CONFIRMED — 4 files, 0 hits |
| C383 | none in the banner | CONFIRMED |
| C384 | none in the land message | CONFIRMED |
| C385 | none in the window script or the `PY2` template | CONFIRMED |
| C386 | none in this door's own report | CONFIRMED — 0 of each, and by construction |
| C387 | the redacted copy would now pass the guard | CONFIRMED — 0 occurrences in it, and it is not the declaring file, so no sentinel accounting applies to it |

## R4.6 Is a marked redaction consistent with the campaign's precedent?

**Two precedents, pointing opposite ways, reconciled by one line: landed versus
not yet landed.**

**Against editing a record — ruling 6.** `evidence/README.md:71-76`:

> `One pin exempts one address — the vendor's no-reply commit trailer — under this one`
> `directory prefix, on the founder's ruling 6 of 2026-09-05, because these files are`
> `closed records and **redacting a record to make a test pass is the hand that wants the`
> `green rewriting the record.**`

and the same file at `:80-82`, on drifted claims: *"where this migration measured
such a drift, **the manifest says so rather than editing the file**."* Three
landed door reports restate it — `banner-door-arch-round3.md:539` (*"ruling 6 of
2026-09-05 refused 'redacting the address in 33 landed transcripts'"*),
`banner-door-evidence.md:1475` (*"ruling 6 pinned the address rather than
redacting it"*), and `banner-door-cursor.md:536`, which states the rule in the
form that decides this question:

> `*"editing a **landed** record so a later landing does not contradict it is the act`
> `the founder's ruling 6 refused"* — **VERIFIED**. Ruling 6 refused redacting 33`
> `**landed** transcripts so the guard would pass. Same act, same shape.`

**For a marked redaction on the way in — the PII precedent the dispatch names.**
`evidence/doors/code-door-cursor-adapter.md:29`, a **landed** door report that
carries:

> `✓ Logged in as [ACCOUNT REDACTED — the tool printed a real address here; the repo`
> `is T0 and pii-lint refused it. The observation that stands is that the CLI was`
> `logged in.]`

That is the identical form: a bracketed note in place of the removed span,
naming what was removed, why, and what survives of the observation. It landed,
and no door has since called it a violation.

**The reconciliation.** Ruling 6 governs records **already in the repository** —
"33 landed transcripts", "these files are closed records". The vault door's
report is not a closed record yet; this landing is its first. A redaction
applied on the way in, disclosed in the banner, the land message and the log
entry, with the door's own original preserved unedited in the campaign
directory, is the `code-door-cursor-adapter.md` case, not the ruling-6 case.

| # | Claim | Verdict |
|---|---|---|
| C388 | ruling 6 refused redacting landed records to make a test pass | CONFIRMED — `evidence/README.md:71-76`, restated in three landed door reports |
| C389 | ruling 6's scope is records already landed | CONFIRMED — "33 **landed** transcripts", "closed records" |
| C390 | an earlier door report landed carrying a marked redaction | CONFIRMED — `code-door-cursor-adapter.md:29` |
| C391 | that precedent's form matches this one | CONFIRMED — bracketed, names what was removed and why, names what survives |
| C392 | this redaction is therefore consistent with precedent | CONFIRMED — on the landed/not-yet-landed line, which the campaign's own door reports draw explicitly |

*Stated so it is not glossed:* the two cases differ in kind — that one removed
**person data**, this one removes **a claim string to satisfy a stale-claim
guard**, which is nearer to ruling 6's "the hand that wants the green". What
keeps it on the right side of the line is that nothing landed is rewritten, the
original survives unedited, and the removal is disclosed in four places rather
than silent. Had this report already been in the repository, ruling 6 would
forbid the same edit, and the remedy would have to be the founder's — a pin, as
in ruling 6 — not the maker's.

## R4.7 "No landed door report is edited" — is the wording exact?

**Yes, exactly.** The `PY2` log entry reads:

> `"  the report of the door that clears it; the banner door's report lands with\n"`
> `"  a marked redaction of two retired claim strings it had quoted, which the\n"`
> `"  repository's whole-tree guard forbids outside its own declaring test. No\n"`
> `"  landed door report is edited.\n"`

Driven against the package: it contains 4 files — 2 that edit tracked files
(`exchange/THE_HANDOFF.md`, `session/harness/copilot.md`, neither a door report)
and 2 that **add** new files under `evidence/doors/`. `main` carries 37 door
reports; **none of them is in the package.**

| # | Claim | Verdict | How |
|---|---|---|---|
| C393 | no already-landed door report is edited | CONFIRMED | every package path tested with `git cat-file -e main:<path>`: the two door reports do not exist on `main` |
| C394 | the 37 reports on `main` are untouched | CONFIRMED | none appears in the package |
| C395 | the redacted file is not a landed report | CONFIRMED | it is being landed for the first time |
| C396 | the wording is exact rather than convenient | CONFIRMED | "landed" is doing real work and doing it correctly; the sentence would be false if it said "no door report is edited" |

Note that the same `PY2` sentence carries R4's omission ("forbids outside its
own declaring test"), so the cure touches this line too.

## R4.8 Does "each was written by its door to the path it was dispatched with" still hold?

**The sentence holds. It is not left unqualified.**

| # | Claim | Verdict | How |
|---|---|---|---|
| C397 | both reports were written by their doors | CONFIRMED | `banner-door-vault.md:3-6` "independent banner door … I did not write this banner"; `records-door-141.md:3-4` "I made none of this landing" |
| C398 | each to the path it was dispatched with | CONFIRMED | `banner-door-vault-prompt.md:156` and `records-door-vault-prompt.md:26` name exactly `build/vault/doors/…`; both files sit there, and the vault one is byte-unchanged |
| C399 | the sentence is still true after the redaction | CONFIRMED | it describes authorship and destination **at writing time**, both unchanged. The redaction was applied afterwards, to a copy, leaving the dispatched artifact intact |
| C400 | it does not stand unqualified | CONFIRMED | the very next sentence discloses the redaction, names the file, the cause, the remedy and the surviving original. The paragraph as a whole is accurate |

The one thing the sentence does **not** say, and after the next sentence no
longer needs to, is that what lands is byte-for-byte what the door wrote. For
`records-door-141.md` that is still true; for `banner-door-vault.md` the
disclosure carries it.

## R4.9 The rest of the banner, re-driven

| # | Claim | Verdict | How |
|---|---|---|---|
| C401 | 7 paths; 2 rewritten, 2 door reports, log, doors README, banner | CONFIRMED | window still has exactly 4 write sites; `TOTALPATHS` 7 |
| C402 | 3 hunks, **16** added, **5** removed | CONFIRMED | re-derived; unchanged by the redaction, since the redacted file is an *added* file, not one of the two rewritten ones |
| C403 | dateline `⟢ 2026-09-10` | CONFIRMED | `LANDDATE` derived; still today |
| C404 | 2 Actions secrets; no reviews rule; door partly configured | CONFIRMED | re-measured live; still 2 |
| C405 | 236 `evidence/` files; `aba2dc7`; 10 check runs all green; the ten by name | CONFIRMED | all re-run this round |
| C406 | condition 3 unchanged from round 3 | CONFIRMED | staged `THE_HANDOFF.md` sha `58802297…` in round 3 → the file is unchanged in round 4 (only `banner-door-vault.md` moved); the six review states of R3.2 all still resolve correctly |
| C407 | **31** gate captures not in the repository | CONFIRMED | re-derived by hand: 75 campaign `land-capture-*.txt`, 44 present, **31** missing. The count moved 30 → 31 because this landing's own RED run wrote `land-capture-ceremony.txt`, and the fill was re-run after it |
| C408 | the 31 enumerate | CONFIRMED | 16 arch + 9 evidence + 3 vault + 1 door + 1 cursor + 1 ceremony = 31 |
| C409 | "of the evidence migration's own runs and of every landing since" | CONFIRMED, with a note | true of 30 of the 31. The 31st is this landing's own RED run — a landing in progress, not yet "a landing since". It becomes true the moment the banner takes effect, since this banner is that landing's. Worth naming; not worth a refusal, because the count is exact and the description resolves true at the instant the sentence is read in `fix_plan.md` |
| C410 | "and land with the door identity's proof evidence" | **COULD NOT VERIFY** | a forward commitment, as in every round |
| C411 | no code; `session.py` and the tests assert neither count | CONFIRMED | re-swept |
| C412 | one dated 2026-08-19 comment in `scripts/land.sh` | CONFIRMED | lines 89–135, one contiguous block |
| C413 | no sealed path, no `infra/`, no `sheets/`, no restatement of ruling 5 | CONFIRMED | the 7 paths; hunks do not touch any ruling-5 site |
| C414 | copilot.md clause one struck, clause two standing, §4 byte-identical | CONFIRMED | re-run |

### Universals and the strip rule

27 universal tokens (`no` ×10, `every` ×8, `all` ×4, `nothing` ×2, `never`,
`each`, `exactly`) — three more than round 3, all in the new redaction sentence.
Each tested against its population. **One fails: C360/C363**, "forbids in every
file but its own declaring test". The `exactly` that returned is *"the gate
refused the first run of this landing on exactly that"* — CONFIRMED, the
offenders list has exactly one element and it is that file.

| # | Claim | Verdict |
|---|---|---|
| C415 | duplication-splice check | CONFIRMED — 722 words, 0 adjacent repeats, five paragraphs, opens on `**⟢` |
| C416 | strip rule | CONFIRMED — the new paragraph narrates the *gate's* refusal, which is a fact about the landing, not a door's refusal or a draft's history. It does not mention this door, any round, or the coordinator. `FLOOR` 348 − 6 = 342 checks out |

Narrating the gate's RED is the right side of the strip rule: it explains a
visible property of what lands (a redacted file), which a reader of
`fix_plan.md` cannot otherwise account for. A banner that redacted a door's
report without saying so would be the violation.

## R4.10 Verdict

60 of 62 round-4 claims confirmed; one is the standing forward commitment.

The delta is handled well. The gate's refusal is quoted correctly and was
exactly one offender. The redaction is the smallest possible: I reconstructed
the landed copy from its own notes and it is **byte-identical** to the door's
original, so "those two spans and nothing else" is proved rather than asserted.
The original survives unedited, `records-door-141.md` is untouched, no retired
string survives in the package, the banner, the land message, the window, or
this report. "No landed door report is edited" is exact, and the word "landed"
is carrying its weight. The redaction has a direct precedent in form —
`code-door-cursor-adapter.md:29`, a landed door report with the same bracketed
note — and it stays on the right side of ruling 6 because nothing already landed
is rewritten and the removal is disclosed four times over. "Each was written by
its door to the path it was dispatched with" is still true, and the next
sentence qualifies it before a reader can be misled.

It is refused on one sentence. The guard has two exclusions and its own
docstring says so in a heading; the banner names one. The omitted one is
`fix_plan.md` — the file this banner lands in, and the file the guard's author
designated as where a retired sentence *belongs*. A future maker meeting this
same collision would read this banner and conclude that redacting the record is
the only way out, when the ledger is expressly open to it. That is the shape of
the two defects I refused in rounds 2 and 3: a rule written so that it forbids a
lawful option. All three carriers repeat it, so the cure is three words in the
banner and the matching phrase in the land message and the `PY2` template.

Nothing else in the object is in doubt.

**Round 4 verdict: BANNER REFUSED.** (Superseded by Round 5 below; the file's
last line is the operative verdict.)

---

# ROUND 5

**Same door, same model and effort:** Claude Opus 5 (`claude-opus-5[1m]`),
maximum reasoning effort. **Driven 2026-09-10, 04:02–04:10 IST.** `main` =
`2ab12f4`, working tree clean. Nothing edited anywhere except this file.
**This report still carries 0 occurrences of either retired claim string**
(swept again at the end of this round; never typed in any round).

## R5.0 The object

```
$ shasum -a 256 banner-ceremony.txt
9f47902bd58dad8e097bb3904552eb7c81235730849d4da945d989797072bc84  banner-ceremony.txt
$ wc -c banner-ceremony.txt
    4596 banner-ceremony.txt
$ shasum -a 256 land-msg-ceremony.txt
ee7e58e373debc94f381ca06d5c8993725a269c743c756c59a1b527cdfd75c57
```

Both match the dispatch. 4,596 bytes, 724 words, five paragraphs.

**Round-5 claims: 40 (C417–C456).** CONFIRMED 39 · REFUTED 0 · COULD NOT
VERIFY 1. Running total: **456.**

R4 is cured at all three carriers, and I proved the cure is *all* that changed.

## R5.1 The three sentences against the guard

| carrier | text |
|---|---|
| banner | *"the two retired claim strings that guard forbids in every file but `fix_plan.md` and its own declaring test"* |
| land message | *"…whole-tree guard forbids in every file but fix_plan.md and its own (the gate refused this landing's first run on that)"* |
| `PY2` | *"the repository's whole-tree guard forbids outside `fix_plan.md` and its own declaring test."* |

Against the guard at `packages/spine/tests/test_corpus.py:2893`:

| # | Claim | Verdict | How |
|---|---|---|---|
| C417 | the guard's docstring declares two exclusions | CONFIRMED | heading: `**TWO EXCLUSIONS, BOTH NAMED, AND NEITHER IS A FILE-SHAPED HOLE.**` |
| C418 | exclusion 1 is `fix_plan.md` | CONFIRMED | `if not path.is_file() or rel == "fix_plan.md": continue` — skipped by name, before any read |
| C419 | exclusion 2 is the declaring test's sentinel lines | CONFIRMED | the stripping loop runs only under `if rel == declaring`, and only where sentinel and forbidden string share a line; `assertEqual(2, sentinels, …)` |
| C420 | the banner names both | CONFIRMED | `fix_plan.md` and "its own declaring test" |
| C421 | the land message names both | CONFIRMED | "but fix_plan.md and its own" |
| C422 | the `PY2` template names both | CONFIRMED | "outside `fix_plan.md` and its own declaring test" |
| C423 | the three say the same thing | CONFIRMED | "but X and Y" and "outside X and Y" are the same set |
| C424 | R4 is cured | CONFIRMED | the exclusion list is now complete |
| C425 | `FLOOR` re-measured consistently | CONFIRMED | comment records `FLOOR_MEASURED: 350`; the script's own rule is that count minus six; `FLOOR = 344`; 350 − 6 = 344 |

### One precision I considered refusing and did not

The guard's exclusion inside the declaring test is **two lines, not the file** —
its docstring is explicit: *"The exemption is two LINES carrying a sentinel,
never this file: every other line of `test_corpus.py` is bound by the rule."*
The three sentences say "but … its own declaring test", which reads at file
granularity.

I confirmed it rather than refusing, and the reason matters for consistency with
R4. R4 was a **false universal**: the sentence asserted a complete exclusion
list that was missing a member, so a reader learned the guard forbade something
it permits. This is not that. Read as it is written — *these are the only files
that may carry the strings at all* — the sentence is exactly true: `fix_plan.md`
may, `test_corpus.py` may (on two lines), no other file may. It does not claim
how much of the declaring test is exempt, and the sentence's job — explaining
why a file that is neither of those two had to be redacted — is unaffected by
that sub-scope. A maker who did need the sub-scope would be editing
`test_corpus.py`, where the docstring states it two lines above the code, and
where a third sentinel reds the suite by construction.

| # | Claim | Verdict |
|---|---|---|
| C426 | "in every file but X and Y" is true as an account of which files may carry the strings | CONFIRMED |
| C427 | the line-vs-file sub-scope is not claimed either way | CONFIRMED — and is stated at source in the guard's own docstring |

## R5.2 Nothing else in the banner moved — proved by reversal

Rather than diff against a file I no longer hold, I reversed the cure on the
round-5 object and hashed the result:

```
round-5 sha:   9f47902bd58dad8e097bb3904552eb7c81235730849d4da945d989797072bc84   (4596 bytes)
reverse "in every file but `fix_plan.md` and its own declaring test"
     →  "in every file but its own declaring test"
reversed sha:  18a9e9680e0a20aaa8d19907f85b3bf35cafdb7e915ca44b7ec01ef8e09833b9   (4578 bytes)
round-4 sha:   18a9e9680e0a20aaa8d19907f85b3bf35cafdb7e915ca44b7ec01ef8e09833b9   ← read in round 4
MATCH: True
```

| # | Claim | Verdict | How |
|---|---|---|---|
| C428 | the banner changed by exactly the cure and nothing else | CONFIRMED | undoing the cure reproduces round 4's sha **exactly** |
| C429 | the byte count moved by exactly the added text | CONFIRMED | 4596 − 4578 = **18**, and `len("`fix_plan.md` and ") = 18` |
| C430 | round 4's byte count is reproduced | CONFIRMED | 4,578, the figure I recorded then |

This is stronger than a diff: a diff shows what differs, this shows that nothing
*else* could have differed, because the reversal lands on a hash I recorded
before the change existed.

## R5.3 Regenerate-and-compare still holds

The fill script, run now, and every derived value as the banner carries it:

| marker | fill emits | banner carries | # | Verdict |
|---|---|---|---|---|
| `SECRETS` | 2 | "2 Actions secrets" | C431 | CONFIRMED |
| `DOORSTATE` | partly configured (2 of 3 secrets), which door.yml treats as unconfigured | same, verbatim | C432 | CONFIRMED |
| `CAPTURESMISSING` | 31 | "31 gate captures" | C433 | CONFIRMED |
| `ADDLINES` | 16 | "16 lines added" | C434 | CONFIRMED |
| `DELLINES` | 5 | "5 removed" | C435 | CONFIRMED |
| `HUNKS` | 3 | "3 hunks" | C436 | CONFIRMED |
| `EVIDENCEFILES` | 236 | "236 tracked files" | C437 | CONFIRMED |
| `TOTALPATHS` | 7 | "7 paths in all" | C438 | CONFIRMED |
| `LANDDATE` | 2026-09-10 | "⟢ 2026-09-10" | C439 | CONFIRMED |
| `CHECKRUNS` | 10 | "10 check runs" | C440 | CONFIRMED |
| `PR140HEAD` | aba2dc7 | "`aba2dc7`" | C441 | CONFIRMED |
| `REVIEWRULE` | no | "no `required_pull_request_reviews`" | C442 | CONFIRMED |

Live at 2026-09-10T04:04:39+0530: secrets **2**, protection carries no reviews
rule, tree clean at `2ab12f4`. Nothing has moved since the fill.

## R5.4 The package and the redaction, re-checked

| # | Claim | Verdict | How |
|---|---|---|---|
| C443 | the package did not move since round 4 | CONFIRMED | `THE_HANDOFF.md` still `58802297…`, `banner-door-vault.md` still `2310b4b4…` — the shas I read last round |
| C444 | the door's original is still untouched | CONFIRMED | 157,317 bytes, mtime `Sep 9 17:54:33` — unchanged since round 1 |
| C445 | `records-door-141.md` is still `cmp`-identical | CONFIRMED | `cmp` → identical |
| C446 | the redaction's extent is unchanged | CONFIRMED | the landed copy's sha is the one I reconstructed to byte-identity with the original in round 4; it has not moved, so the proof stands |
| C447 | "No landed door report is edited" is still exact | CONFIRMED | the package still adds 2 door reports and edits 0; `main`'s 37 are untouched |
| C448 | no retired string survives anywhere that lands | CONFIRMED | swept 8 files — banner, land message, window, all four package files, this report — **0 offenders** |
| C449 | this report carries neither string | CONFIRMED | 0 occurrences of each, verified at the close of this round |

## R5.5 The rest of the banner

| # | Claim | Verdict | How |
|---|---|---|---|
| C450 | condition 3 is unchanged from round 3 | CONFIRMED | staged `THE_HANDOFF.md` sha is byte-for-byte the one I drove in rounds 3 and 4; the six review states of R3.2 all still resolve correctly, and the two implementation notes (read `submittedAt`; match the login as `prove-on-throwaway.sh:63` and `flip-protection.sh:49` do) still travel with it |
| C451 | 27 universals, each against its whole population | CONFIRMED — **all 27 hold.** The distribution is unchanged from round 4 (`no` ×10, `every` ×8, `all` ×4, `nothing` ×2, `never`, `each`, `exactly`); the cure added two words and no new universal, and the one that failed in round 4 is the one it repaired |
| C452 | no duplication splice | CONFIRMED | 724 words, 0 adjacent repeats — the window's own `PY4` check reproduced |
| C453 | five paragraphs, opening on `**⟢` | CONFIRMED | the window's `--write` guard would refuse otherwise |
| C454 | strip rule | CONFIRMED | no sentence narrates the coordinator's conduct, a draft's history, or a door's refusal as process. Across five rounds the banner has been rewritten four times and says nothing about it |
| C455 | every claim confirmed in rounds 1–4 that survives into this object still holds | CONFIRMED | re-measured this round: 7 paths, 3/16/5, 236, 31 captures enumerated 16+9+3+1+1+1, the ten check runs by name, copilot.md's §4 byte-identical, the `land.sh` comment, the carried reports' provenance |
| C456 | "and land with the door identity's proof evidence" | **COULD NOT VERIFY** | the standing forward commitment, as in every round |

## R5.6 Verdict

39 of 40 round-5 claims confirmed; the one exception is the forward commitment
no artifact can settle, and it has been the same one since round 1.

R4's cure is exactly three words in the banner and the matching phrase in the
other two carriers, and I proved by hash reversal that it is *all* that moved:
undoing it reproduces the round-4 sha I recorded before the change existed. The
exclusion list is now complete and matches the guard's own docstring heading.
Regenerate-and-compare holds at every one of the twelve derived markers, with
the live facts unmoved since the fill. The package has not shifted, the door's
original is still untouched, the redaction is still the minimal one I
reconstructed to byte-identity, and no retired string survives in anything that
lands — including this report, which never contained one.

Across five rounds this banner has been refused four times and cured four times,
each time at the source rather than at the symptom: a stale live number
regenerated; a merge condition that would have refused a mandatory state
re-keyed; a count replaced by author-and-recency; an exclusion list completed.
Nothing in the object is now in doubt.

BANNER SAFE
