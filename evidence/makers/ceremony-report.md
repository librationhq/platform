# MAKER REPORT — "the ceremony under the door"

*Maker's report. Nothing was committed, nothing in the repository was edited. The
repository `/Users/deepankerseth/Work/Libration AI Platform` sits at `main` =
`dac8ebffa53b77f8cecb8eda3e356a31ef1e9f2f`, `git status --porcelain` → **0 lines**,
before this report and after it. The change is staged as full-file copies under
`/Users/deepankerseth/Work/libration-campaign/build/ceremony/pkg/` at their
repository-relative paths.*

**2 files edited · 3 diff hunks · 4 cured statements.**

| staged path | sha256 (staged) | sha256 (main) |
|---|---|---|
| `pkg/exchange/THE_HANDOFF.md` | `979bdb8ba3116c2428d09d1d9a5222448bc159642eb9468332a1c33f06d4bfb9` | `6fbc10fab80aff22ed932799e922bae49ab7a36ac836f57cf43e7804b3e5ed1c` |
| `pkg/session/harness/copilot.md` | `53fba8db8495e4c2ab1729cc1823051e9e9cd49d2b8596202233a59ff0cec03e` | `6b84398c5114a1ab1f3074f9974b1bfb03c735ab8dc9e31fb4c5b640b1a8b3f2` |

---

## 1. `exchange/THE_HANDOFF.md`

### The diff

```diff
--- /Users/deepankerseth/Work/Libration AI Platform/exchange/THE_HANDOFF.md
+++ /Users/deepankerseth/Work/libration-campaign/build/ceremony/pkg/exchange/THE_HANDOFF.md
@@ -1080,11 +1080,12 @@
   -q '.check_runs[] | "\(.name)|\(.status)|\(.conclusion)"' | sort
 ```
 
-**All nine runs must read `completed|success`.** The nine, by name:
+**All ten runs must read `completed|success`.** The ten, by name:
 
 ```
 AI code review (advisory)      console witnesses (vitest)     success-condition (the oracle)
 shard 1 of 6   shard 2 of 6   shard 3 of 6   shard 4 of 6   shard 5 of 6   shard 6 of 6
+the door (libration-door)
 ```
 
 If `success-condition (the oracle)` is not among them and green, nothing else
@@ -1095,9 +1096,16 @@
 All three, re-read at merge time, never from memory:
 
 1. The **records door** has returned `SAFE` (§4.7).
-2. The raw API shows **nine check runs, every one `completed|success`**.
+2. The raw API shows **ten check runs, every one `completed|success`** (§4.5).
 3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads exactly
-   `OPEN` · `CLEAN` · `reviews=0`.
+   `OPEN` · `CLEAN`, and the reviews read against what `main` requires —
+   whether `gh api repos/librationhq/platform/branches/main/protection`
+   carries `required_pull_request_reviews`. Absent, no approving review is
+   required and it is **`reviews=0`**; present, it is **exactly one review, an
+   `APPROVE` by the GitHub App `libration-door` — which
+   `.github/workflows/door.yml` posts on a SAFE verdict — and no other**. A
+   review by a human account, and any `REQUEST_CHANGES`, is a refusal in
+   either state.
 
 Then, and only then:
```

### Hunk 1 — §4.5, the check-run count and its enumeration (`:1083`, `:1086-1088`)

**The sentence on `main`, quoted:**

> `**All nine runs must read `completed|success`.** The nine, by name:`

followed by the enumeration, `:1086-1087`, which names nine:

> `AI code review (advisory)      console witnesses (vitest)     success-condition (the oracle)`
> `shard 1 of 6   shard 2 of 6   shard 3 of 6   shard 4 of 6   shard 5 of 6   shard 6 of 6`

**Why it is stale.** Since PR #140 merged at `dac8ebf`, `.github/workflows/door.yml`
contributes a tenth job, `.github/workflows/door.yml:55`:

> `    name: the door (libration-door)`

It runs on `pull_request` for every non-draft pull request
(`.github/workflows/door.yml:39-41`, `:57`), and it is green today even with no
secrets — the one step that runs is `Say so when the door is not yet configured`
(`:63-65`). Driven against PR #140's own head ref, which is what §4.5's command
reads (`gh pr view <n> --json headRefOid`; `gh pr view 140 --json headRefOid` →
`aba2dc75e216e09577ce72622c29f78191214f0a`):

```
$ gh api repos/librationhq/platform/commits/aba2dc75e216e09577ce72622c29f78191214f0a/check-runs --jq '.total_count'
10
```

`main`'s §3.3 law — *"A headline count enumerates its members, or it is false in
its first line"* (`exchange/THE_HANDOFF.md:597`) — means the count and the list
move together, so both changed in the same hunk.

**Verification command:**

```bash
gh api repos/librationhq/platform/commits/aba2dc75e216e09577ce72622c29f78191214f0a/check-runs \
  --jq '.check_runs[] | "\(.name)|\(.status)|\(.conclusion)"' | sort
# 10 lines, every one completed|success; the tenth is `the door (libration-door)`
```

### Hunk 2a — §4.6 condition 2 (`:1098`)

**The sentence on `main`, quoted:**

> `2. The raw API shows **nine check runs, every one `completed|success`**.`

**Why it is stale.** Same fact as hunk 1: ten, measured above. The cure is the
count plus a pointer to §4.5, which holds the names, so the two sites cannot
drift apart again.

**Verification command:** the same `check-runs` call as hunk 1, plus

```bash
grep -n 'All ten runs must read' pkg/exchange/THE_HANDOFF.md
grep -c 'the door (libration-door)' pkg/exchange/THE_HANDOFF.md   # 1, in the §4.5 block
```

### Hunk 2b — §4.6 condition 3 (`:1099-1100`)

**The sentence on `main`, quoted:**

> `3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads exactly`
> `   `OPEN` · `CLEAN` · `reviews=0`.`

**Why it needs a conditional cure, not a correction.** It is TRUE today —
`main`'s protection carries no approving-review requirement:

```
$ gh api repos/librationhq/platform/branches/main/protection --jq 'has("required_pull_request_reviews")'
false
$ gh api repos/librationhq/platform/branches/main/protection --jq 'keys'
["allow_deletions","allow_force_pushes","allow_fork_syncing","block_creations","enforce_admins","lock_branch","required_conversation_resolution","required_linear_history","required_signatures","required_status_checks","url"]
```

It becomes FALSE the day the founder runs `flip-protection.sh` — the campaign
directory's `build/identity/RUNBOOK.md:127-136`, re-read at 16:45 today:

> `**9. Flip \`platform\`.** \`flip-protection.sh\` refuses unless it reads, live from`
> `\`platform\`: the three secret names; an installation of \`libration-door\` covering`
> `the repository; \`door.yml\` on \`main\`; **at least one review posted by the App on`
> `a pull request of this repository** (step 8); and \`proof-passed.marker\` recording`
> `an APPROVED and merged proof (step 5). … adds \`required_pull_request_reviews\` with`
> `\`required_approving_review_count: 1\` and \`dismiss_stale_reviews: true\` … From this`
> `moment GitHub itself refuses a zero-review merge`

and the RUNBOOK names **this landing** as what must precede it,
`build/identity/RUNBOOK.md:122-125`:

> `Before step 9 the campaign's own merge conditions must already read the reviews`
> `rule from the protection rather than demanding \`reviews=0\` — that is the landing`
> `called *the ceremony under the door* (\`exchange/THE_HANDOFF.md\` §4.6); without`
> `it, every landing after the flip fails the ceremony on its own terms.`

after which every lawful landing carries exactly one review, the App's, per
`.github/workflows/door.yml:5-9`:

> `# records door (\`tools/door.py\`) on every pull request and posts the verdict as a`
> `# review from the GitHub App \`libration-door\`, whose private key lives only in`
> `# this repository's Actions secrets. A SAFE verdict is an APPROVE; a REFUSED`
> `# verdict is REQUEST_CHANGES; a verdict the program could not read posts a`
> `# COMMENT and fails the job, and NEVER approves.`

**So the cure is keyed on the observable state**, not on a date and not on a
document: whether `main`'s protection carries `required_pull_request_reviews`.
The sentence is true before the flip and after it, and it names the refusals in
both states (a human review; a `REQUEST_CHANGES`).

**Two deliberate choices, stated so a door does not have to guess:**

- **The count of conditions stays three.** `:1096` still reads `All three,
  re-read at merge time, never from memory:` and the list still has exactly
  three numbered items. Verified:
  `sed -n '/^### 4.6 The merge conditions/,/^Then, and only then:/p' pkg/exchange/THE_HANDOFF.md | grep -cE '^[0-9]+\. '` → **3**;
  `grep -c 'All three, re-read at merge time' pkg/exchange/THE_HANDOFF.md` → **1**.
- **`build/identity/RUNBOOK.md` is NOT cited in the cure**, and that choice was
  vindicated inside this session: the RUNBOOK was rewritten at **16:45 today**
  and the flip moved from **step 8 to step 9**. A repository sentence pinned
  to "RUNBOOK step 8" would have
  landed already wrong. The cure names no step number. It is also not in
  the repository. `git ls-tree -r --name-only main | grep -i runbook` returns
  exactly one path, `sheets/DEPLOY_RUNBOOK.md`, which is his and unrelated. A
  repository sentence pointing at a campaign-directory file would be a stale
  pointer the day anyone clones. The observable `gh api` call and
  `.github/workflows/door.yml` — both in the repository — carry the whole cure.

**Verification command:**

```bash
gh api repos/librationhq/platform/branches/main/protection \
  --jq 'has("required_pull_request_reviews")'     # false today; true after the flip
grep -n 'required_pull_request_reviews' pkg/exchange/THE_HANDOFF.md
```

---

## 2. `session/harness/copilot.md`

### The diff

```diff
--- /Users/deepankerseth/Work/Libration AI Platform/session/harness/copilot.md
+++ /Users/deepankerseth/Work/libration-campaign/build/ceremony/pkg/session/harness/copilot.md
@@ -61,8 +61,8 @@
 - **Background jobs with completion notification: COULD NOT VERIFY.** There is a cloud
   mode (`copilot --cloud`) and a `/delegate` to the cloud coding agent — a different
   thing: work leaves this machine. → Run long work yourself with `nohup … > file 2>&1`
-  and poll. **Do not delegate campaign work to a cloud agent**: it cannot see
-  `evidence/` on this machine and cannot hold the ceremony.
+  and poll. **Do not delegate campaign work to a cloud agent**: it cannot hold
+  the ceremony.
 - **A scheduler: COULD NOT VERIFY.** → No turn ends without the next action written
   into the ledger, or an explicit recorded stop.
```

### Hunk 3 — clause one only (`:64-65`)

**The sentence on `main`, quoted byte-exact across its two lines:**

> `:64` `  and poll. **Do not delegate campaign work to a cloud agent**: it cannot see`
> `:65` `  \`evidence/\` on this machine and cannot hold the ceremony.`

**Why clause one is stale.** `evidence/` is in version control since the
founder's ruling 3 of 2026-09-05, `exchange/RULINGS_2026-09-05.md:30`:

> `**THE CAMPAIGN'S EVIDENCE — RULED: MOVE ALL OF IT INTO THE REPOSITORY, UNDER \`evidence/\`.**`

Driven:

```
$ git ls-tree -r --name-only main | grep -c '^evidence/'
228
```

A cloud clone of `librationhq/platform` therefore sees all **228** of them. The
phrase that died is *"on this machine"*.

**Why clause two is left standing.** *"cannot hold the ceremony"* is TRUE today
and stays true until ruling 5 is amended. The App does not exist yet —
`gh api repos/librationhq/platform/actions/secrets --jq '.total_count'` → **0**,
so `door.yml:61`'s `DOOR_CONFIGURED` is false and the door posts nothing — and
protection is not flipped. **The ruling-5 amendment is a later landing and is
not touched here.** `session/harness/copilot.md:83-86` (the §4 role rule, *"a
`-p` run, a `--resume`, or anything running in the cloud with no human at the
keyboard is not his command"*) is byte-identical between `main` and the staged
copy; verified: `diff <(sed -n '79,90p' <main>) <(sed -n '79,90p' <staged>)` →
**no output**.

**Verification command:**

```bash
git ls-tree -r --name-only main | grep -c '^evidence/'        # 228
grep -n 'cloud agent' pkg/session/harness/copilot.md          # 64, one clause only
diff <(sed -n '79,90p' "$SRC/session/harness/copilot.md") \
     <(sed -n '79,90p' pkg/session/harness/copilot.md)        # empty
```

---

## SITES FOUND AND LEFT ALONE

| site | the sentence | why it is left |
|---|---|---|
| `exchange/THE_HANDOFF.md:1378` (§5.8) | *"Its verdict was `SAFE` over seven items. **CI showed nine successes.** All three merge conditions held."* | **Historical, and true as written.** It narrates PR #114 (a 2026-09-05-era landing), when there were nine. §5.8's whole frame is *"today's decision, with the reasoning bare"* about a past handoff. Editing it would falsify a record. |
| `exchange/THE_HANDOFF.md:1532` (§5.9) | *"Under a sandbox that blocks network **the merge conditions in §4.5 and §4.6** cannot be checked at all"* | A pointer with no count and no review claim. It stays correct after the cure; both sections still exist under those numbers. |
| `fix_plan.md:794` | *"#119, gated GREEN and passed **nine of nine** CI check runs, and its records"* | A landed banner. `fix_plan.md` is APPEND-ONLY (`exchange/THE_HANDOFF.md:532-534`) and this records what was measured at the time. True as written. |
| `fix_plan.md:853` | *"It gated GREEN and passed **nine of nine** again."* | Same — landed banner, append-only, historically true. |
| `fix_plan.md:1231` | *"**nine check runs** completed and successful by the raw API, so the boot the"* | Same. |
| `.github/workflows/door.yml:22` | *"the only thing that satisfies the required-review rule is the App's own APPROVE"* | Forward-looking and correct; it already describes the post-flip state. Also a code file (a code door), and it is the file the cure cites. |
| `.github/workflows/door.yml:65` | *"…no verdict, **no review**."* | A matched string, not a merge condition: it is the echo the unconfigured door prints. True today and self-retiring the moment the secrets exist. Code file. |
| `session/STATE.toml:354-356` | *"# THE CEREMONY in one line: brief, maker …, window, gate, CI by the raw API, records door, merge, pull."* | The arc with **no count and no review claim**. Nothing in it goes stale at the flip. |
| `START_HERE.md:69` | *"the ceremony in `exchange/THE_HANDOFF.md` §4"* | A pointer. `START_HERE.md` states the merge conditions nowhere — `git grep -i review START_HERE.md` → **0 hits**. |
| `.cursor/rules/libration-campaign.mdc` | — | **No merge-condition sentence at all.** `git grep -iE 'reviews\|check[ _-]?runs?\|nine\|mergeStateStatus' .cursor/rules/*.mdc` → **0 hits**, against a control (`ceremony`) that fires twice in the same file. |
| `session/harness/bare-terminal.md:66` | *"A human who makes a change and then **reviews** it has doored nothing."* | Matched the `review` pattern; it is the maker ≠ checker rule, not a merge condition. Untouched by the flip. |
| `exchange/RULINGS_2026-09-02.md:28`, `exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md:453` | *"…so the **check runs**"* | Verb + noun, not a check-run count. Coincidental substring. |
| `exchange/D1_EVIDENCE_2026-09-03.md:39`, `DECISIONS.md:3985`, `research/FORK_SWEEP_RAW.md:384`, `packages/spine/tests/test_migrations.py:1305,1625`, `packages/spine/tests/corpus_harness.py:451`, `evals/check_pins.py:58` | *"no review"* / *"no reviewer"* | All unrelated senses (a §17 docket row, machine-checkable claims, `loop.sh`'s auto-commit, an allowlist rule, a readability assertion). None concerns the merge conditions. |
| `evidence/**` | 11 door and maker reports quote *"nine check runs"* | **Landed records — transcripts.** §4.7.5 and the doors README's own discipline: a landed door report is not edited. Excluded from every sweep by instruction. |
| `AGENTS.md`, `CLAUDE.md`, `3_Engineering.md` and the other sealed paths | — | §2.1-sealed / byte-mirrored. Swept anyway: no merge-condition sentence in any of them (`git grep -iE 'reviews? ?=? ?0\|check[ -]runs'` over the twelve → 0 relevant hits). |

---

## CODE, NOT STAGED

### `tools/session.py` — NOTHING TO CHANGE. It asserts neither.

The task asked specifically whether `tools/session.py` enforces `reviews == 0`
or a check-run count in code. **It does not.** Driven:

```
$ grep -nE 'review|check_run|check-run|nine|mergeState' tools/session.py
49:  * A MISSING TOOL MUST NEVER READ AS A CLEAN ANSWER. If `gh` is absent or
288:    "Nothing checks itself; a finding that collides with a founder ruling is a fork for him, never a fix by you.",
1596:    out.append("  " + " · ".join(["One land at a time", "Maker != checker", "Nothing checks itself"]))
1902:        print("%d of %d checks hold; %d FAILED. %d warning%s, %d note%s (neither is a check)."
1993:     "in_flight declares work in flight over a CLEAN, COMMITTED tree with no pull request — "
2055:    # against a CLEAN tree — an uncommitted fixture would leave every file
```

Every hit is `checks` in the instrument's own self-check sense, or `CLEAN` about
the working tree. **No `reviews`, no `check-runs`, no count.** Nor does any test:

```
$ git grep -nIE -i 'reviews|check-runs|check_runs|mergeStateStatus|merge condition' main -- packages/spine/tests tools evals scripts
main:packages/spine/tests/test_migrations.py:254:    # opened it, N times." iOS and Android fetch link previews ON RECEIPT;
main:packages/spine/tests/test_notice_page.py:696:        far more reliably than a handset previews an SMS."""
```

Two hits, both the substring `previews`. **Nothing in the repository's code or
tests will break at the flip, and nothing needs a code door for this landing.**

### `scripts/land.sh:119-121` — one comment that goes stale, PROPOSED ONLY

It matched the `no review` family and it does go stale at the flip. It is a
comment in a code file, so it needs a code door and is **not staged**.

**On `main`, quoted:**

> `:119` `#   off it. The protection carries NO required review, so nothing whatsoever`
> `:120` `#   would stand between a green check and \`main\` except this file's own`
> `:121` `#   judgment — which is the arrangement that was just taken away.`

It sits inside a block headed *"WHY IT HANDS BACK AND STOPS instead of waiting
for CI and merging. Measured against this repo on 2026-08-19, verbatim:"*
(`scripts/land.sh:102-103`), which is an argument for why `land.sh` does not
merge. The conclusion survives the flip; the premise's present tense does not.

**Proposed minimal change, for whoever runs the code door:**

```
#   off it. While the protection requires no approving review — it required
#   none when this was written, 2026-08-19 — nothing whatsoever would stand
#   between a green check and `main` except this file's own judgment, which is
#   the arrangement that was just taken away.
```

**A second reading is defensible and should be put to the door**: the whole
block is a dated 2026-08-19 record with verbatim command output in it, so the
sentence may be read as historical and left exactly as it is, the way §5.8's
"nine successes" is left. This maker does not decide it.

---

## THE EXHAUSTIVE GREP RECORD

Every sweep ran with `git grep` against the tree `main` (= `dac8ebf`), excluding
by pathspec `':!sheets' ':!exchange/founder-lane' ':!evidence'`. Sealed paths
were swept and then filtered from the *cure* set, never from the *search*.

**A DECOY WAS CAUGHT.** An early sweep passed its pathspecs through an unquoted
shell variable and returned **0 hits on every pattern**, including patterns that
demonstrably match. The control below is why that was not believed. Every hit
count in this report comes from a re-run with the pathspecs written out.

| # | command | hits | what it found |
|---|---|---|---|
| G1 | `git grep -nIE -i -- '(nine\|ten\|9\|10)[^.]{0,30}check[ -]?runs?' main -- . ':!sheets' ':!exchange/founder-lane' ':!evidence'` | **4** | `THE_HANDOFF:1098` (cured) · `fix_plan:794,1231` (landed banners) · `RULINGS_2026-09-02:28` (verb) |
| G2 | `git grep -nIE -i -- 'reviews? ?(=\|==) ?0\|zero reviews?\|no (required )?reviews?\|required review\|reviews=0' main -- . ':!sheets' ':!exchange/founder-lane' ':!evidence'` | **11** | `THE_HANDOFF:1100` (cured) · `land.sh:119` (proposed, not staged) · `door.yml:65` (left) · 8 unrelated senses, tabled above |
| G3 | `git grep -nIF -- 'nine check runs' main -- . ':!sheets' ':!exchange/founder-lane' ':!evidence'` | **2** | **CONTROL — must be non-empty.** `THE_HANDOFF:1098`, `fix_plan:1231`. It fired. |
| G4 | `git grep -nIF -i -- 'nine' main -- START_HERE.md session .cursor exchange/THE_HANDOFF.md tools scripts .github/workflows/door.yml` | **19** | **This is the sweep G1's regex missed.** `THE_HANDOFF:1083` says *"All **nine runs**"*, not "nine check runs" — a count with no `check` on the same line. Cured. Every other hit is unrelated prose. |
| G5 | `git grep -nIF -- 'success-condition (the oracle)' / 'shard 6 of 6' / 'console witnesses (vitest)' / 'AI code review (advisory)' / 'the door (libration-door)'` (five runs, same pathspec as G1) | **12 / 3 / 7 / 4 / 1** | The nine-name **enumeration** appears at exactly one editable site outside the sealed workflow: `THE_HANDOFF:1086-1087`. Cured. `the door (libration-door)` appears once, at `door.yml:55`, which is where the tenth name came from. |
| G6 | `git grep -nIE -i -- 'reviews\|check[ _-]?runs?\|nine\|mergeStateStatus\|OPEN . CLEAN' main -- START_HERE.md 'session/harness/*.md' '.cursor/rules/*.mdc' session/STATE.toml tools/session.py` | **1** | The named-site sweep the task required. One hit: `bare-terminal.md:66`, the maker≠checker sentence. **No merge-condition statement in START_HERE.md, any harness adapter, the Cursor rules, `STATE.toml`, or `session.py`.** |
| G7 | `git grep -cIF -- 'ceremony' main -- START_HERE.md 'session/harness/*.md' '.cursor/rules/*.mdc' session/STATE.toml tools/session.py` | **6 files** | **CONTROL for G6's pathspec** — proves the pathspec reaches all five named sites, so G6's single hit is a measurement and not a decoy. |
| G8 | `git grep -nIE -i -- 'reviews\|check-runs\|check_runs\|mergeStateStatus\|merge condition' main -- packages/spine/tests tools evals scripts` | **4** | Two are the substring `previews`; two are the `land.sh` comments. **No code and no test asserts `reviews == 0` or a check-run count.** |
| G9 | `git grep -nIE -i -- 'merge\|§ ?4\.6\|4\.6' main -- START_HERE.md session .cursor tools/session.py` | **10** | Confirms `STATE.toml:356`'s arc line and the adapters' "unmerged pull request" warnings carry no counts. |
| G10 | `grep -nE 'review\|check_run\|check-run\|checks\|nine\|CLEAN\|mergeState' tools/session.py` | **6** | Quoted in full under CODE, NOT STAGED. |

**Population statement.** Across the searched population — the whole repository
at `dac8ebf` minus `.git`, `sheets/`, `exchange/founder-lane/`, `evidence/` —
there are **four** sentences that state a merge condition by a check-run count or
by a review count and that are not landed history:
`THE_HANDOFF:1083` (+ its `:1086-1087` enumeration), `THE_HANDOFF:1098`,
`THE_HANDOFF:1099-1100`, and the copilot clause at `copilot.md:64`. All four are
staged. One further match, `scripts/land.sh:119`, is a code comment and is
reported, not staged. Everything else in the hit lists is enumerated in SITES
FOUND AND LEFT ALONE.

---

## CLAIMS THIS LANDING'S BANNER MAY MAKE

Each is checkable; the command is the check. Nothing here may be quoted from
memory — re-run it at the tip the landing lands against.

| # | claim | command | value when this report was written |
|---|---|---|---|
| B1 | **2 files edited.** | `cd build/ceremony/pkg && find . -type f \| sort` | `./exchange/THE_HANDOFF.md`, `./session/harness/copilot.md` — **2** |
| B2 | **3 diff hunks, 13 lines added, 5 removed.** | `diff -u <main file> <staged file>` for each; `diff -u ... \| grep -c '^+[^+]'` / `'^-[^-]'` | `THE_HANDOFF.md` 11+/3− · `copilot.md` 2+/2− → **13+/5−**, 3 hunks |
| B3 | **4 cured statements.** | §4.5 count line + its enumeration (1) · §4.6 condition 2 (2) · §4.6 condition 3 (3) · `copilot.md:64` clause one (4) | **4** |
| B4 | **Ten check runs, and these are their names.** | `gh api repos/librationhq/platform/commits/aba2dc75e216e09577ce72622c29f78191214f0a/check-runs --jq '.check_runs[] \| "\(.name)\|\(.status)\|\(.conclusion)"' \| sort` | `AI code review (advisory)` · `console witnesses (vitest)` · `shard 1 of 6` · `shard 2 of 6` · `shard 3 of 6` · `shard 4 of 6` · `shard 5 of 6` · `shard 6 of 6` · `success-condition (the oracle)` · `the door (libration-door)` — **10, every one `completed\|success`** |
| B5 | **`aba2dc7…` is PR #140's head, which is the sha §4.5's command reads.** | `gh pr view 140 --json headRefOid -q .headRefOid` | `aba2dc75e216e09577ce72622c29f78191214f0a`; its merge commit is `dac8ebf…` = `main` |
| B6 | **228 files under `evidence/` on `main`.** | `git ls-tree -r --name-only main \| grep -c '^evidence/'` | **228** |
| B7 | **`main`'s protection requires no approving review today.** | `gh api repos/librationhq/platform/branches/main/protection --jq 'has("required_pull_request_reviews")'` | **`false`** |
| B8 | **The door is silent: no secrets exist.** | `gh api repos/librationhq/platform/actions/secrets --jq '.total_count'` | **0** |
| B9 | **§4.6 still has exactly three conditions and still says "All three".** | `sed -n '/^### 4.6 The merge conditions/,/^Then, and only then:/p' <staged> \| grep -cE '^[0-9]+\. '` and `grep -c 'All three, re-read at merge time' <staged>` | **3** and **1** |
| B10 | **`copilot.md`'s ruling-5 restatement (`:79-86`) is untouched.** | `diff <(sed -n '79,90p' <main>) <(sed -n '79,90p' <staged>)` | **empty** |
| B11 | **No code and no test asserts `reviews == 0` or a check-run count, so nothing breaks at the flip.** | G8 above | **4 hits, all false positives** |
| B12 | **The repository was not touched by this maker.** | `cd <repo> && git status --porcelain \| wc -l` and `git rev-parse HEAD` | **0** and `dac8ebf…` |
| B14 | **The RUNBOOK names this landing as a precondition to the flip.** | `sed -n '122,125p' ~/Work/libration-campaign/build/identity/RUNBOOK.md` | *"Before step 9 the campaign's own merge conditions must already read the reviews rule from the protection rather than demanding `reviews=0` — that is the landing called the ceremony under the door"* |
| B15 | **The flip is RUNBOOK step 9, not step 8.** | `grep -n '^\*\*9\. Flip' ~/Work/libration-campaign/build/identity/RUNBOOK.md` | line **127**. The RUNBOOK was rewritten at 16:45 on 2026-09-09; any banner quoting "step 8" is quoting a superseded file. |
| B13 | **staged sha256.** | `shasum -a 256 pkg/exchange/THE_HANDOFF.md pkg/session/harness/copilot.md` | `979bdb8b…d4bfb9` and `53fba8db…cec03e` |

**What the banner may NOT say.** That the door is live (it is not — B8). That
protection is flipped (it is not — B7). That the ruling-5 amendment is touched
(it is not — B10). That `build/identity/RUNBOOK.md` is in the repository (it is
not; `git ls-tree -r --name-only main \| grep -i runbook` → `sheets/DEPLOY_RUNBOOK.md` only).
That the flip is "RUNBOOK step 8" — it is step 9 since 16:45 today (B15), and
that renumbering is exactly why the staged cure keys on the live protection
object and names no step at all.
