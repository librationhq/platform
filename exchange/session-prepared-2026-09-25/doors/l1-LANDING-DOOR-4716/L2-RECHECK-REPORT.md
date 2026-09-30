*Saved by the orchestrator from door 4716 (re-check of L2's second cut, pull request 307)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 4 of 4 in that transcript.*

# DOOR 4716 (re-check): L2's second cut, pull request #307

I am Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined and cannot observe the effort that served.

I landed, pushed, merged, commented, reviewed and cured nothing, and spawned no agents. The harness refused none of my commands.

**Clock:** 10:04:26 IST at the start and 10:09:14 IST at the end (`date`).

## Basis

**The pins**
- **Head:** `1305f5325e67720d5364f158fe1dc202df6f1f79`, tree `9cba9f410dff8cd5b9ef50d86ea500dc5fa738a8`.
- **Product head:** `22509dff2d67029460a8d5b8ce4d3331c73a0a13`, tree `4f996bb0`, equal to #306's. #54 is carried as `345d4041`.
- **Base:** `afa45e80`, unchanged (`ls-remote`).
- **C:**
  - my read pin is `90d16045d90e3741704b424b3283f1bce8aa9d2a` (clean, equal to its remote);
  - the pins the message names, `bdbf3926` and `47cb3ba1`, are both ancestors of the remote records branch;
  - I read these whole: `REPORT-L2-r2.md` (239 lines), door 4704's `REPORT.md` (173 lines), docket lines 983–984, and PR-167.
- **Where I worked:** my own detached worktree `S/4716/wt`, made from W2's store at `1305f532`. My scripts are `S/4716/scripts/*_l2r2.py`.

**The maker's report:** true of the bytes as far as I checked. Its two "found wrong" corrections of the coordinator's paraphrase are right.

**My own imprecision, owned.** In my #306 report, §1 said "Both are ancestors of the remote codex/governed-handoff-root-r3" directly after naming the two carried commits. My script had tested the originals (`77475881`, `66325fbb`), not the carried copies. Door 4704's A1 caught it: the sentence is true only of the originals.

## 1. The carry is exact

- **Counts:**
  - `rev-list --count afa45e80..22509dff` = **2**;
  - `..1305f532` = **3**, with 0 merges;
  - `1305f532^` = `22509dff`.
- **The two carried commits:**
  - `345d4041`: its last `-x` line names `77475881`; patch-id equal to the stack's;
  - `22509dff`: its last `-x` line names `66325fbb`; patch-id equal to the stack's.
- **Against #306's `de2d3e64` and `8b199649`:** same tree 2/2 and same patch-id 2/2.
- **The two invariants:**
  - `git diff --quiet 66325fbb 22509dff -- . ':(exclude)exchange' ':(exclude)evidence' ':(exclude)session/HANDOFF_LOG.md'` gives rc=0;
  - `22509dff`→`1305f532` gives rc=0.
- **What is absent:** of #56 onward plus the newer stack commits (102 in all), none is present. No L1 sha is re-carried.
- **The backup:** `codex/as-recorded-ledger-4650` = `7ef5c855`, with patch-id equal to `66325fbb`'s (`87aed294…`).

## 2. The nine copies

**All 9 are byte-equal to their sources:**
- the 8 of #306, at `bdbf3926`, each also byte-equal to #306's landed copy;
- the ninth, `evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md`, at `47cb3ba1`.

**Scans:**
- 0 account-name, 0 co-founder, 0 refused addresses, 0 non-fictional lines, 0 digest-shape lines;
- marker hits are walls wording only.

**`copy-report.py`** is blob `88cc30ac` at `c7aad0fc`, `bdbf3926` and `47cb3ba1`.

**The manifest:** unchanged. The product tree equals #306's, whose manifest I reproduced as 6 identical and 1 generated.

## 3. B1 is cured

**The basis cites ruling 123.** `interpret-trailers --parse` reads:

`Landing-Basis: founder 2026-09-30 · rulings 122 and 123 (exchange/RULINGS_2026-09-30.md, on main since 6192c2f3), … · the review: landing door 4716 (…); the second door under ruling 123: bypass door 4704 (its report is carried in this records commit as evidence/doors/stranger-explain-verdict-2026-09-30/BYPASS-4704-ruling-123.md)`

- Ruling 123 is retrievable on `main`, heading at line 15 of `RULINGS_2026-09-30.md` at `6192c2f3`.
- The second door's report is carried and named.

**Entry 14 carries the five conditions, each with its evidence.** Its heading reads "(L2 #54; rulings 64, 89 and 123)".
1. **The ordinary door:** door 4645, "Bounded SAFE at `77475881…`" (the carried `DOOR-4645.md`).
2. **One digest:** door 4704's field-by-field comparison, "exactly one digest differs: `stranger_capture.py` `110d6ddd7b51…` → `d1fc9c4d31d0…`". This matches my own measurement in the #306 report.
3. **The refusal recorded first:** docket line 983 at `47cb3ba1`, stamped `2026-09-30T04:16:26.236973+00:00`, the root's run at 09:46:01 IST.
   - With `main`'s contract: "`tools/stranger.py`'s `check_source()` raised `Refused: source differs from reviewed contract: packages/spine/tests/stranger_capture.py`".
   - With the head's own contract: "it PASSES".
   - Door 4704 reproduced both results four ways; I computed the same in my #306 report.
4. **The second door's written NO:** in the carried copy, "NO" stands alone on line 129, under "## The bypass question, answered", followed by "It binds no unreviewed bytes." and "It does not weaken the instrument."
   - Its BLOCKING section reads "**None.**" and its last line is "SAFE".
   - It says "I built none of #54".
   - Its charge, "only with ruling 123's question", is recorded in PR-167 ("resumed on #54 with the same question") and in the docket. The resume message itself is not filed; its only filed brief is the #148 one.
5. **The register entry, revert path and digest:** entry 14, with the revert and digest bullets.

**The order holds:** the refusal is stamped 04:16:26Z and door 4704's NO 04:25:08Z (docket line 984). PR-167 (04:17:21Z) rules that 123 governs, with no fork.

**Every quotation checks out:**
- entry 14's 30 are all verbatim in the carried copies, the docket or PR-167 at `47cb3ba1`;
- 30 of the message's 32 are verbatim, including B1, which is verbatim from my L2 report at `47cb3ba1`;
- the other 2 are reflog wording ("update by push") and a self-quote ("Merged by --rebase").

## 4. Every sentence changed since #306 is true now

My sentence diff reproduces the maker's list of eleven message changes, three entry-14 changes and the log line.

- **A1 (door 4704's):** "the originals 77475881 and 66325fbb are on origin/codex/governed-handoff-root-r3, and the carried copies are on this landing branch only".
  - `merge-base --is-ancestor` of `77475881` and of `66325fbb` against `e07a3e9b`: yes.
  - Of `345d4041` and of `22509dff`: no.
  - Among all remote branches, only `claude/land-l2-r16-units-21-22-2026-09-30-r2` contains `22509dff`.
- **The re-cut disclosure:**
  - `refs/pull/306/head` = `403aa7bb`; #306 is CLOSED, merged null, closed 04:15:59Z;
  - "same tree and the same patch-id": 2/2;
  - PR-167 and my L2 report are at `47cb3ba1`.
- **The backup times:**
  - backup pushed 09:25:17 IST;
  - #306's branch created 09:25:26 and carried 09:25:27;
  - this cut's branch created 09:56:47 and carried 09:56:48 (reflogs).
- **"at least two reviewers":** #54 has 4645, the root and 4704; #55 has 4651 and the root.
- **The ninth copy,** and "4 of the 9 … other 5": door 4704's report has no first-line disclosure.
- **The checker sentence:**
  - the first-made `deb6e5af` (09:59:49) and the amended `1305f532` (10:00:06) both have tree `9cba9f41`;
  - the figures (3 commits, 18 paths, 1064 lines) equal my own `check_landing` run;
  - the push was at 10:01:07.
- **The log line:** "09:58 IST" falls between the carry (09:56:48) and the commit (09:59:49).
- **The PR body** carries the same changed facts, and "two such checkers" no longer appears.

## 5. `check_landing`; the basis; holds and walls

`python3 -B evals/check_landing.py --base afa45e80 --head 1305f532…` exited **0**:

```
check_landing: base afa45e80  head 1305f5325e67  3 commit(s)  18 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 1064 added line(s) in 18 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```

**The basis is lawful:** `founder 2026-09-30`, rulings 122, 123 and 124 on `main`, 89 and 64 in the 09-24 file, and both doors named.

**Holds and walls**
- `archmap --check`: exit 0.
- `check_source()`: PASS, 14 files, 6 ids.
- **The appended files:**
  - `CHECKER_CHANGES.md` keeps `main`'s bytes as a prefix (77,909 → 84,176);
  - the log keeps them too (124,939 → 125,269);
  - `CAPABILITY_LEDGER.md` is byte-equal.
- **The 18 paths:** none sealed (all 15 names), none walled; the only `exchange/` path is `CHECKER_CHANGES.md`.

## 6. CI on `1305f532` (raw API, read at 10:09:12 IST)

| Run | State at my read |
|---|---|
| `the deterministic checker` (required) | `completed|success` |
| `console witnesses (vitest)` | `completed|success` |
| shards 1–6 | `in_progress` |
| `success-condition (the oracle)` (required) | not yet listed |
| `the door (libration-door)` | `in_progress`, no review posted |

- `gh pr view 307`: OPEN, BLOCKED.
- I did not wait. See A1.

## 7. Anything new: see A1

## BLOCKING

**None.**

## Advisory

- **A1. The CI door judged and refused #306, a refusal I find nowhere in C's records, and #307 repeats its ground.**
  - **The refusal:** #306's `the door (libration-door)` reads `completed|failure`. Its review (`libration-door`, CHANGES_REQUESTED, 2026-09-30T04:14:00Z, commit `403aa7bb`) ends "RECORDS REFUSED".
  - **Its ground, B1, in its own words:** "the commit body and the PR body are not the same text modulo trailers, in both directions", against §4.7 (4), "the commit body equals the landing message, the PR body equals it modulo trailers, the subject equals the PR title".
  - **What it did not find:** "I searched both texts for a factual conflict and found none". It was served "claude-haiku-4-5-20251001, claude-opus-5", with effort requested xhigh.
  - **Not recorded:** it came 2 minutes before #306 was closed on my refusal. I find no entry for it in the docket or the presumed rulings at `90d16045`.
  - **#307 has the same shape**, measured:
    - the title equals the commit subject;
    - the commit message minus its trailer paragraph does not equal the PR body;
    - the merge-conditions block, "not to be merged by anyone else", the test line and the attribution line are in the body only;
    - the manifest's blob ids and the trailer census are in the commit only.
  - **What follows:** #307's CI door is still running. Under PR-157 (4) and ruling 28, "a `libration-door` REFUSAL blocks". So my SAFE is **not a merge permission** until that door's verdict on #307 is read at merge time.
  - **The cure for that ground is the orchestrator's:** make the PR body equal the landing message modulo trailers (a PR-body edit needs no force-push), or disclose §4.7 (4) as a third ceremony divergence under an adjudication. Either way the CI door must re-run.
  - **L1 shared the shape.** #305, now merged, had the same divergence, but its CI door could not judge (exit 2, diff over the cap).
  - **My omission:** neither of my L1 reviews checked §4.7 (4).
- **A2. Door 4704's own advisories, carried forward.**
  - A2 (U+FEFF edge): a line led by an invisible character is ignored rather than refused. The bound verifier never writes one, so this is not a weakening.
  - A3: the helper fails closed if the verifier's vocabulary grows, and any such change is itself a re-binding under ruling 123.
  - A4: `reviewed_base` stays `ac26388c`.
  - None blocks.
- **A3. #54's second-door charge came by a resume message that is not filed as a brief.** The charge is recorded in PR-167 and the docket, and the door's report stays within it. Filing the resume text would make the charge itself retrievable (rule 38).

## Could not verify

- **The root's 09:46:01 IST refusal run itself.** I rely on the docket entry, door 4704's reproduction and my own computation in the #306 report.
- **#307's CI completion and its CI door's verdict** (A1).
- **The prior doors' and makers' own runs:** read, not re-run.
- **Whether reused ids are one agent;** hold-close by paraphrase.
- **Slips, disclosed:** my first `copy-report.py` blob check wrote `$p:exchange…`, which zsh reads as a modifier, so it ran nothing. I re-ran it with braces: `88cc30ac` at all three pins.

## Closure

- **The scratch worktree is removed.** `git -C W2 worktree remove S/4716/wt` returned rc 0 on a clean tree (0 porcelain lines), and `worktree list` shows 0 entries for `4716`.
- **No throwaway index this round.**
- **Nothing of mine is on disk outside `S/4716/`.** I created no ref and pushed nothing.
- **Untouched:** the landing worktree, W2's tree and C.
- **Walls:** I opened no walled path and no vault path.

SAFE
