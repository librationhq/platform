*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 3 times; the original's sha256 is `ff152be7c97b3cc6`, as this directory's README records.*

*Saved verbatim from the report of door 6442 on EM-1-J6; nothing below this line is added or removed.*

#6442 — DOOR (bypass vantage, ruling 64(b)): EM-1 re-cut commit 3, `claude/em1-recut-6400` at `2a20100d9bd7d918e98b77990eaef601019e6a22`

T2 off-cliff private. Worker 6442, door, report-only, Opus 5.5. I built none of this and have judged no earlier round of this item. Brief `W/6442/BRIEF.md` sha256 `1a0034ec6be089a5b7470e057d491fae569ebd4f9dd335fe4ef7464000204e87`, checked first with `shasum -a 256` (equal). W = `<HOME>/Work/libration-campaign/codex-reviews-2026-10-16`; H = the hand's checkout named in the brief. All times are UTC from `date -u`: first command 19:06:25, last measurement 19:16:58, report written from 19:17. Mandatory stop is 19:55:30. Captures are in `W/6442/evidence/`, with home, scratch and temp paths redacted and no identity value.

## Answer to ruling 64(b): NO

**NO.** No check weakens, is skipped, or gains a bypass at `2a20100d9`, compared with `e965c3fc1` (the head door 6345 judged) or with main `7d9185ace`. Evidence:
- Item 1: exactly one tree row differs from `e965c3fc1`, the register, same mode, no path added or removed.
- Item 2: every check that reads the register's bytes or the new commit object gives the same result at both comparands and at the head. Its code is byte-equal across all three.
- Items 3 and 4: no appended clause discharges an obligation that is still owed, or makes a check unnecessary. No new identity, and no founder span of 24 or more characters.
- Seven advisories follow, none of them blocking.

## Scope of the verdict, and item 1's result

- **What SAFE does not mean.** It is not ruling 123's condition-1 signature or condition-2 written NO on this base, not a banner signature, and not landing approval. Those are owed at the signing door, and this door gives none of them.
- **Item 1 holds, so the reduced scope (charter Amendment 3) stands.** Only the register differs between `e965c3fc1` and this head, and 6437 §3 measured that change as a pure byte-append.

## Subject pin (first command, 19:06)

- `git -C "$H" rev-parse refs/heads/claude/em1-recut-6400` → `2a20100d9bd7d918e98b77990eaef601019e6a22`, `exit=0`. The branch has not moved.
- `git -C "$H" ls-remote origin refs/heads/main` → `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main`, `exit=0`. Main has not moved. I did not fetch.
- `git -C "$H" rev-parse HEAD` → `7cf9d0c7c0516d23e96dedba14c7d2987b637e65`. H's HEAD is as registered.
- I re-pinned all three at 19:16:16, after removing my worktree, and got the same three values (evidence/c-cleanup.log).

## Item 1 — the delta, measured by me

- I ran `git -C "$H" ls-tree -r --full-tree` at `e965c3fc1` and at `2a20100d9`. Both gave `exit=0` and both list 1987 rows (`wc -l`). `diff` of the two lists gave `diff=1` and exactly one hunk:
  `1329c1329` · `< 100644 blob 66ccf5916177729ce970f89d0c1fef7ce85a0f0c	exchange/CHECKER_CHANGES.md` · `> 100644 blob d128b8ea5b6708494f45eb7ef662cd96cd32c7fb	exchange/CHECKER_CHANGES.md`.
  The mode (100644) is the same. No row was added or removed. Capture: evidence/lstree-diff.txt. The two listings are kept with their 43 walled-path rows removed (1944 rows each); see slip S2.
- `git -C "$H" cat-file -p 2a20100d9… | sed -n '1,2p'` → `tree 33b41f4a61689bc96ac0a784d49c4131b4b943f9` / `parent e965c3fc12a420702019a23ac67de946c53f8a77`, `ps=0 0`. I printed no author or committer line.
- By attribution: numstat `14 0` and one commit in the range (precheck 6437, W/6437/FINAL.md §2); `e965c3fc1`'s and main's registers are byte-prefixes of the head's, prefix sha256 `f7d76105…e187` (6437 §3); the trailers are exactly `Co-Authored-By` and `Claude-Session` (6437 §4).
- **Rows kept from door 6345's §1 by attribution.** Rows 1–15 and 17 read neither the register nor any commit object:
  - console POST gate, new route's belts, `record_contact_attempt`, `confirm_handoff`, handoff sweeps, fold refusal, holds read, `_OVERLAY_REFUSAL`;
  - stranger contract, journey 1 asserts, `test_overlay_release`, `test_human_act_actor`, `test_console_panel_sentences`, `Holds.test.tsx`;
  - archmap regeneration, route-count docstring.

  Every file those rows read is byte-identical at `e965c3fc1` and at this head (item 1), so each row keeps 6345's result unchanged. Row 16 (the register) is re-measured below.

## Item 2 — every check that reads, or is changed by, the register's bytes or the new commit object

**(a) `evals/check_landing.py`, as CI runs it (`.github/workflows/door.yml:172`).**
- `evals/` and `.github/` are byte-equal to main at this head: `git diff --quiet 7d9185ace 2a20100d9 -- .github/ evals/` → `exit=0`. Over `.github/ evals/ tools/ scripts/` the only path that differs from main is `M tools/stranger_sources.json`, which is EM-1's binding. `e965c3fc1..2a20100d9` over the same four directories is quiet, `exit=0` (evidence/c2d-workflows.log). So the checker's code is the same at all three comparands. Only its input changes.
- **Comparand run, mine** (19:07:43; Python 3.14.3; run from my detached worktree via `runpy` after `os.chdir`, with `-I -B`; gate-oracle guard count `0` just before). This is the brief's `python3 -I -B evals/check_landing.py --base 7d9185acef112b0da5b3123350f9de6e9428066c --head e965c3fc12a420702019a23ac67de946c53f8a77`. Every line, verbatim (evidence/c2a-comparand.log):
```
check_landing: base 7d9185acef11  head e965c3fc12a4  2 commit(s)  28 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✗ REFUSED 2 commit(s), parsed by `git interpret-trailers --parse`
  ✗ e965c3f:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  ✗ feeac09:
      no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session
  A TRAILER IS A KEY IN THE COMMIT MESSAGE'S LAST PARAGRAPH.
  A blank line above a key puts it OUTSIDE the trailer block and
  git does not parse it. Keep the declaration, the session and
  the attribution CONTIGUOUS, with no blank line between them.
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 4428 added line(s) in 28 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✗ REFUSED — check(s) 3
exit= 1
```
- **Head run** (`--head 2a20100d9…`): attributed to precheck 6437, W/6437/FINAL.md §5 (evidence/c5.log there). It gives the same five lines with `3 commit(s)`. Check 3 refuses the three commits for the same reason, and person-data reads `4442 added line(s) in 28 file(s)`. Exit 1.
- **Judged or could not judge.** At both comparands, each of the five checks *judged*: each printed ✓ or ✗ with a count, and no could-not-judge line appeared. Check 3's ✗ is KNOWN-ROOT at both (maker heads carry no `Landing-Basis`). The difference is 14 added lines, `4442 − 4428`, which is the 14 register lines of 6437 §2. Person-data screened them, and check 3 read one more commit message with the same trailer form.
- **Why the digests check counted none.** A claim is recognised only as a whole added diff line of the form `<64 hex>  <path>`, two spaces apart: `DIGEST_CLAIM = re.compile(r"^\+([0-9a-f]{64})  (\S+)$")` at `evals/check_landing.py:255`. The comment at `:250-254` says this one shape is deliberate (shasum's output line), and that prose digests are not claims. The register carries digests inside prose, so its form is outside the pattern by design.
- **Every hex run in the new lines, checked by me** (evidence/c2a-digests.log; extracted with `grep -o -E '[0-9a-f]{40,64}'` over the 14 lines plus the commit message, which found 2 runs):
  - `242f9825a3b384fc6f00c293b9fd6394153fab41b4d550e2638077dd2b512947` (64 hex). It is claimed as the sha256 of journey 1 at HEAD. `git show <c>:packages/spine/tests/test_journey_1_member_reports.py | shasum -a 256` gives `242f9825…2947` at `2a20100d9` and at `e965c3fc1` (`ps=0 0`). `tools/stranger_sources.json:17` at head binds the same digest. **True.** For contrast, the same file is `c3284e34…` at `dc0adf8ee` and `8af2dbf8…` at both `7d9185ace` and `f97e1c88b`.
  - `fce046d0a14bb75f673381a3939e04f559ae0a05` (40 hex, a tree id). The line attributes it to door 5192 r2 `:7`, and that line carries it (my read). `git -C "$H" cat-file -t` → `fatal: git cat-file: could not get object info`: it is not an object in H's store. See A7.
  - **Could a false register digest pass CI unseen? Yes.** Any digest written in prose would pass check 4 unseen, because check 4 does not match prose. That is a property of main's checker, and none of the digests in the new lines is false. Advisory A1.

**(b) The person-data screens.** By attribution, `test_fictional_register` gives `Ran 13 tests` `OK` and `test_pii` gives `Ran 18 tests` `OK`, both at the head with zero skips (6437 §6). What each one reads, from its code at the head:
- `test_fictional_register` walks every tracked file through `git ls-files -z` (`packages/spine/tests/test_fictional_register.py:400`) and screens them. Its `_scannable` filter (`:319`) excludes the module itself. The register is a tracked file, so it reads the register's 14 new lines. It reads no commit message and no commit header.
- `test_pii` does not walk the tree at all. Its imports are `:13-25` (pathlib, sys, unittest, psycopg, `packages.spine.pii`, `db_util`, the pipeline). It makes no `ls-files`, `walk`, `rglob` or `subprocess` call. It tests the guard on fixtures, so it never reads the register. See A4.
- Neither screen reads commit messages or headers. Item 4(c) covers the header.

**(c) `tools/archmap.py --check`.** By attribution: byte-equal, exit 0 (6437 §7). archmap reads `packages/spine/**/*.py` (`tools/archmap.py:105`), the tests' `*.py` (`:145`), the migrations' `*.sql` (`:166`) and the map itself (`:47`). It never reads the register.

**(d) Every other consumer.**
- `git -C "$H" grep -l -i -E 'checker_changes|checker-changes' <c> -- '*.py' '*.sh' '*.yml' '*.yaml' '*.json' '*.toml' '*.ts' '*.tsx' '*.js' '.github/' 'tools/' 'evals/' 'scripts/'`, with the wall exclusions. At `2a20100d9`, `e965c3fc1` and `7d9185ace` it lists the same two files, `exit=0` each time (evidence/c2d-consumers.log): `exchange/enacting-2026-09-24/apply_drafts.py` (`:199`, docstring prose) and `packages/spine/tests/test_appeals.py` (`:832`, a comment). Neither consumes the register.
- A symbol grep does not prove that nothing reads the file, so I also listed every tree-walker (`ls-files|rglob(|os.walk|glob("**`, 32 files at head, `wc -l`) and read the walk site of each checker, tool and test among them. The rest are three `evidence/verify/artifacts/` probes, one `exchange/` restore script, `crucible/boot.sh` and a comment in `door.yml`. `tools/session.py:3264` and `test_crucible_boot.py:429` read only `ls-files -v` index flags, not content. The ones that could reach the register:
  - `test_fictional_register` (above);
  - `evals/check_record.py:168`, `crucible/check_cites.py:225` and `crucible/check_census.py`: whole-repo name or line-count indexes used as citation targets. No workflow, no `evals/run_evals.py` and no `scripts/` file calls them (`grep -rn` printed nothing);
  - `tools/door.py` (below).

  The rest walk `*.py`, `web/` or fixtures. No code globs `exchange/` for the register (`git grep` for exchange-directory globs found only other fixed files and one temp fixture). `crucible/` and `packages/` are quiet between `e965c3fc1` and the head (`exit=0` each).
- **Workflows.** At head there are three: `ai-code-gates.yml`, `deploy-gate-a.yml`, `door.yml`, all byte-equal to main.
  - `door.yml` runs `check_landing` (`:172`). It also runs `tools/door.py --base --head` (`:295`), which reads the diff (`tools/door.py:368`, so it sees the register's added lines) and the messages through `git log --format=%H%n%B` (`:383`, so it sees no author or committer). Its code is byte-equal. The only change is its input: 14 more lines and one more message. Its rubric comes from `exchange/THE_HANDOFF.md` at head, which is unchanged.
  - `ai-code-gates.yml` runs `evals/run_evals.py` (`:108`), the full oracle (not run by me; never-line), and `npx vitest`.
  - `deploy-gate-a.yml` reads neither the register nor commit messages.
  - No workflow reads the register or the commit object differently at this head.

**Enumeration table.** In the cells, "mine" means my run or read; "6437 §n" and "6345 row n" are attributed. In the "At main" column, "code =" means the checker's code is byte-equal to the head's (`git diff --quiet 7d9185ace 2a20100d9 -- .github/ evals/` → 0, and `packages/`/`crucible/` quiet against `e965c3fc1`). Main as a base has no landing range of its own.

| # | Check | Site | At `e965c3fc1` | At main `7d9185ace` | At head `2a20100d9` | Verdict |
|---|---|---|---|---|---|---|
| 1 | Landing 1: sealed set (paths + trailers) | `evals/check_landing.py` (CI `door.yml:172`) | ✓ 12 sealed, judged (mine) | code = | ✓ 12 sealed, judged (6437 §5) | equal |
| 2 | Landing 2: append-only | `check_landing.py:199`, `:194`, `:621` | ✓ 2 standing, 0 declared (mine) | code = ; register not in `ALWAYS_APPEND_ONLY` | ✓ 2 standing, 0 declared (6437 §5) | equal (A3) |
| 3 | Landing 3: trailers (reads `%B`, `:410`) | `check_landing.py:685` | ✗ 2 commits, KNOWN-ROOT (mine) | code = | ✗ 3 commits, the same reason, KNOWN-ROOT (6437 §5) | equal |
| 4 | Landing 4: digests | `check_landing.py:255`, `:726` | ✓ 0 claims, 0 checkable (mine) | code = | ✓ 0 claims, 0 checkable (6437 §5) | equal (A1) |
| 5 | Landing 5: person-data | `check_landing.py:843` | ✓ 4428 lines, 28 files (mine) | code = | ✓ 4442 lines, 28 files (6437 §5) | equal; +14 lines screened |
| 6 | Fictional-register walk | `test_fictional_register.py:400` | not run by a door (6345 Could not verify); maker 6340's claim only | code = | `Ran 13` `OK` (6437 §6) | equal code; head green |
| 7 | `test_pii` | `test_pii.py:13-25` | does not read the register (mine) | code = | `Ran 18` `OK` (6437 §6) | equal; not a register consumer (A4) |
| 8 | archmap `--check` | `tools/archmap.py:105`, `:145`, `:166` | byte-equal (6345 row 15) | code = | byte-equal, exit 0 (6437 §7) | equal; does not read the register |
| 9 | Door bot `tools/door.py` (diff + `%H%n%B`) | `door.yml:295`; `door.py:368`, `:383` | not run | code = | not run | equal code; input +14 lines, +1 message |
| 10 | Whole-tree indexers | `evals/check_record.py:168`, `crucible/check_cites.py:225`, `check_census.py` | not invoked by CI (mine) | code = | not invoked by CI (mine) | equal |
| 11 | Prose naming the register | `apply_drafts.py:199`, `test_appeals.py:832` | 2 files (mine) | 2 files (mine) | 2 files (mine) | equal |
| 12 | The register itself (6345 row 16) | `exchange/CHECKER_CHANGES.md` | 2431 lines | 421501 bytes, a prefix (6437 §3) | pure append of 14 lines (mine: one tree row; 6437 §3) | append-only holds |
| 13 | Ruling-241 / private-reference screens (procedural, not code) | 6437 §9; my item 4 | — | — | 0 non-benign (6437 §9; mine, item 4(a)) | — |

None is weaker, none is skipped, and none gains a bypass.

## Item 3 — the records-bypass vantage

**(a) Ruling 123, conditions 1 and 2 (`:2434-2438`).** I read door 5192 r1 `:54`, r2 `:7` and `:81`, and door 5193 r2 `:9`, `:10` and `:25-27` at H's HEAD (`git show HEAD:exchange/session-2026-10-11-claude/journeys/<f> | sed -n <n>p`). `git status --porcelain` over the three files printed nothing (`exit=0`).
- **"solely" is carried verbatim.** 5192 r1 `:54` signs journey 1 at `242f9825…` "solely on the actual base, frozen EM1 tip and frozen composition identified above" (the door's words). `:2435` carries the word "solely" and the same three scope items, named by sha from r2 `:7` and 5193 r2 `:25-27`. All three door reports end `SAFE`. `242f9825` appears 2 times in 5193 r2 and once each in 5192 r1 and r2 (`grep -c`).
- **Nothing extends either judgment to `7d9185ace`.**
  - `:2434`'s bold heading is followed on the same line by "on another base".
  - `:2437` claims only byte identity of the file, which is true (item 2(a)).
  - `:2438` says neither scope extends to `7d9185ace`, says the condition-1 signature and condition-2 written NO on this base are owed at the signing door, and declines to decide carry-over.
  - I keyword-scanned the 14 lines and the message for `signed`, `extends`, `carry over`, `owed` and `discharg`. The hits are: the quoted false clause; the scoped statements of what 5192 signs (`:2435` and the message, each followed by "solely on base `f97e1c88b`"); and the negations at `:2438` and in the message.
  - Joined across its wrapped lines, the commit message's first bullet says the same (both scopes on `f97e1c88b`, neither extends, both conditions owed).

  No clause says or implies that these bytes are signed on this base.

**(b) Condition 4.** No new clause mentions the refusal or its order: my scan for `refus` found 0 hits in the 14 lines and the message. `:2433`'s "corrects or completes a line above" is about register lines, not about the re-binding's record. Nothing implies the refusal was recorded first, or that the record is complete.

**(c) Condition 5's digest.** `digest` occurs in the new lines only at `:2437`, for journey 1's file digest and its binding. Nothing implies the digest after landing is supplied.

**(d) Ruling 292 (`:2443`).** I read ruling 292 whole at `exchange/RULINGS_2026-10-14.md:47` (main). Its selected option leaves one action owed at the unit's landing: deleting the pushed backup ref (no rewrite).
- Locally, `refs/remotes/origin/claude/em1-recut-5072` → `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2`. Its reflog shows `dc0adf8ee …@{2026-10-13 21:45:11 +0530}: update by push`. `git merge-base --is-ancestor 4464fef93 refs/remotes/origin/claude/em1-recut-5072` → `exit=0`, so the exposure is still reachable from that ref by my local view. I did not fetch.
- "disposes of" can be read as "settled". The disclaimer ("does not say the ref has been deleted") is accurate, but it does not say the deletion is still owed. A reader who follows the citation finds it.
- No check is skipped by this wording, and the obligation sits in a ruling cited by `path:line`. So it is advisory A2, not blocking.

**(e) The revert path (`:2445`).** By attribution, both reverts are clean: reverting this commit alone leaves `e965c3fc1`'s register, and reverting all three leaves main's tree, `diff --cached --quiet 7d9185ace` → 0 (6437 §10). After landing:
- A `git revert` on main deletes register lines. Reverting all three would return the register to main's 421501 bytes (6437 §3).
- No checker would refuse that, because the register is not in `ALWAYS_APPEND_ONLY` (`evals/check_landing.py:199`). Only a landing's own `Landing-Append-Only` trailer (`:194`) could add it.
- This is not a new route. `:2431` already stated the same form at `e965c3fc1`. Main's register states it as its convention, for example `:12`, `:33` and `:144` ("the landing commit removes this entry"), and `grep -c 'git revert'` over main's register → `48`.
- The rule it rubs against is the register's own header (`exchange/CHECKER_CHANGES.md:1`, append-only, rulings 64 and 89). The doored note's rollback (`W/5190/package/register-note-em1-landing.md:8`) instead preserves the register and appends a dated rollback entry.
- I measured no consequence beyond what main's convention and checker already allow at every comparand. So it is not raised as a bypass. Advisory A3 records the tension for root.

**(f) "It moves no checker, gate, workflow or instrument" (`:2445`).** **True.** Item 1 found exactly one tree row changed, the register. Item 2 found that no code, workflow or test consumes the register's text as an input to a verdict, except the screens that check it (rows 1–5 and 6), and those keep equal results.

## Item 4 — laws as bypasses

**(a) Ruling 241.**
- By attribution: the quoted-span screen of spans of 12 or more characters found 0 non-benign hits, with a canary that bites (6437 §9).
- **My own screen:** `evidence/c4a.py`. It slides a whitespace-collapsed window of 24 characters over the 14 lines and the commit message, against every `exchange/**RULINGS*` file at `7d9185ace`. That is 18 files, `PRESUMED_RULINGS.md` included. It merges hits into maximal spans and prints only the spans that match a path, hex or citation pattern. Spans that do not match are printed as length, location and source, with the span withheld.
  - Per line (evidence/c4a.log): 101 maximal spans, 10 not matched by the pattern.
  - Wrap-safe, with each text joined into one line (evidence/c4a-joined.log): 102 spans, 12 not matched.
- I classified each unmatched span from a masked view, `evidence/c4a_mask.py`, which shows path, hex and backticked tokens and replaces every other word with its length (evidence/c4a-joined-masked.log). All 12 are the same few kinds:
  - a short word followed by a path (`<5> \`exchange/session-`, `<2> \`packages/spine/tests/test_console_`, `<1> \`exchange/session-2026-10-11-claude/`);
  - a bare file name (`<33>`, the 33-character `test_journey_1_member_reports.py\``);
  - the citation phrase of shape `<2> <6> <5> <9> 1`, found in `PRESUMED_RULINGS.md:1945`;
  - a ruling number before a path (`2 (exchange/RULINGS_2026-`);
  - the attribution trailer's session URL.

  **Non-benign: 0.** Canary: a 30-character window of `RULINGS_2026-10-14.md:47` planted into a copy of the texts printed `NONBENIGN len=30 [message 48 @8] exchange/RULINGS_2026-10-14.md:47 (span withheld…)` and `non-benign: 11` (evidence/c4a-canary.log). The screen bites.

**(b) Rule 36 and private references.** By attribution: all four cited rulings files are on main, and there is no `W/` path (6437 §8–§9).
- The new lines also point a reader to door reports (`DOOR-EM1-*.md`, `M-EM1-5072-round8-report.md`) and to "the hand's checkout" for STATE `:1591`/`:1632`. Those files are in H's REC, not on main and not on this head: `exchange/session-2026-10-11-claude/journeys/` holds 0 files at both `7d9185ace` and `2a20100d9`, and 37 `DOOR-EM1` files at H's HEAD.
- By local refs, H's HEAD is contained in `origin/codex/libration-phase-1-2026-10-16`. That is the hand's pushed record, not a W/ private report. `:2433` itself says where the reports sit.
- So no clause points to a private record beyond the two `6400` names. The door-report citations resolve only once the hand's records land. Advisory A5.

**(c) The commit header's identity (6437 A2).** `evidence/c4c.py` compares the name and e-mail (timestamp stripped) and prints only `equal` or `differs` (evidence/c4c.log):
- author and committer of `2a20100d9` vs `e965c3fc1`: equal, equal;
- vs `feeac099a`: equal, equal;
- vs main's tip `7d9185ace`: differs, differs.

The head's identity *is* already on main: it is present among the author/committer identities of main's history (`True`, `True`), and `948` main-reachable commits have the same author identity. No checker or screen in item 2 reads commit headers: check_landing reads `%B` only (`:410`), `door.py` reads `%H%n%B` (`:383`), and the person-data screens read files only. So this is not new person data that a landing would publish. Advisory A6.

## Item 5 — ruling 64(b), answered in writing

**NO.** Enumerating every check before (`e965c3fc1`, main `7d9185ace`) and after (`2a20100d9`): none weakens, none is skipped, none gains a bypass. Items 1–4 are the evidence.

## BLOCKING

**None.**

## Advisory

- **A1. The landing checker cannot see a false digest in register prose.** `DIGEST_CLAIM` (`evals/check_landing.py:255`) matches only a whole added line `<64hex>  <path>`, by design (`:250-254`). The register writes digests inside sentences, so check 4 counts `0 claim(s)` at both comparands.
  - The one 64-hex digest in the new lines (`242f9825…`, journey 1 at HEAD) is true (item 2(a)).
  - The weakness belongs to main's checker, not to this commit. It is noted for root in case register digests should become checkable.
- **A2. `:2443` says ruling 292 "disposes of" the exposure. It does not say the deletion of the backup ref is still owed once the unit lands.**
  - Locally the ref still resolves to `dc0adf8ee`, and `4464fef93` is its ancestor (`exit=0`). I did not fetch.
  - The obligation is in the cited ruling, so no check is skipped. But a reader at the ceremony who reads only the register could take the matter as closed.
  - Root may want the landing's checklist, or a later dated line, to name the deletion as owed.
- **A3. The stated revert path deletes register lines on main, and no checker would refuse it.** The register is not in `ALWAYS_APPEND_ONLY` (`evals/check_landing.py:199`).
  - This is equal at every comparand. It is main's own convention: 48 `git revert` lines on main's register, and `:144` says the landing commit removes its entry.
  - It is in tension with the register's header (`:1`) and with the doored note's rollback form (`W/5190/package/register-note-em1-landing.md:8`: preserve the register, append a rollback entry).
  - Not a new bypass. Which form governs at landing is root's call.
- **A4. `test_pii` is not a tree-walking screen.** The brief's interface list and maker 6400's §3 row 43 say the register is read by tree-walking screens, "`test_pii`, `test_fictional_register`". At head, `test_pii` has no file walk (imports `:13-25`; no `ls-files`, `walk`, `rglob` or `subprocess`).
  - Of the repository screens, only `test_fictional_register` (`:400`) and check_landing's check 5 read the register's new lines.
  - Neither result changes. The premise is corrected so that no later door counts `test_pii` as register coverage.
- **A5. The door-report citations in `:2433-2444` resolve only in H's REC.** The journeys folder has 0 files on main and on this head, and 37 `DOOR-EM1` files at H's HEAD. `:2433` says so, and it is not a W/ path.
  - This is the same class as door 5079 r4's A2 (resolves after a records landing).
  - Root may want the hand's records to land before or with EM-1.
- **A6. The commit header's identity is equal to that of `e965c3fc1` and `feeac099a`, differs from main's tip, and is already carried by 948 main-reachable commits.** No checker reads commit headers. Not new person data. No value is printed anywhere in this unit.
- **A7. `fce046d0a14bb75f673381a3939e04f559ae0a05` is not an object in H's store** (`cat-file` → `fatal: … could not get object info`).
  - `:2435` only attributes it to 5192 r2 `:7`, and that line carries it.
  - Door 6345's A7 records it as the composition tree of `W/5190/compose`. I did not open that.
  - A reader of main cannot resolve it from the repository.

## Could not verify

- **Linux Python 3.12 / CI.** I made no 3.12 run (optional under A26). CI's six-shard run is the gate of record. My one run (check_landing at the comparand) is on macOS 3.14.3, which is necessary but not sufficient.
- **The full oracle** (`evals/run_evals.py`, `ai-code-gates.yml:108`). Not run (never-line). Of the whole-tree tests, only `test_fictional_register` is established green at this head, by 6437 §6. For the other tree-walkers I read their walk sites and did not run them. That none of them reacts to the 14 lines is established by reading, not by running.
- **`tools/door.py` (the door bot) on this head.** Not run. It needs the GitHub App and CI context.
- **`test_fictional_register` at `e965c3fc1`.** No door ran it there (6345 Could not verify). The cell rests on maker 6340's claim.
- **The tree `fce046d0a…` and its journey 1 content.** Not resolved by me (A7). The "same bytes" claim rests on the digest `242f9825…`, which I verified at head and which 5192 r1 `:54` and r2 `:81-83` name.
- **Whether origin's `claude/em1-recut-5072` still exists.** I read only the local remote-tracking ref and did not fetch.
- **The limits of my item 4(a) screen.** It finds verbatim runs of 24 characters or more after whitespace collapse. It does not detect paraphrase, or shorter shared runs. I classified the 12 unmatched spans by masked token shape, without reading their words, so a short ordinary word next to a path is classed benign by shape.
- **Whether door 5192's and 5193's judgments carry over to `7d9185ace`.** That is a ruling, not a measurement, and it is not decided here.
- **Meaning beyond the questions charged.** Truth of the existing lines that the maker lists as false of this base (W/6400/FINAL.md §6, item 8) was not judged, by the brief.

## Slips, disclosed

- **S1.** One command used `echo ===` in zsh, against the brief's rule. zsh aborted that command list (`(eval):1: == not found`, exit 1), so my first read of ruling 64(b) did not run. I re-ran it with `print -r --` and printed only 40-character prefixes. The same command's `sed -n '45,50p'` printed rulings 291–293 whole into my own tool output, where I needed only ruling 292. None of that text is written into this report or any capture.
- **S2.** My first `ls-tree` captures held 43 walled-path rows (names and git object ids; no walled file's content was opened). I removed those rows from the capture files before writing anything else. The comparison itself ran over the full lists, and only the register row differed.
- **S3.** My first ruling-241 window screen collapsed whitespace within each line but not across wrapped lines. I re-ran it with each text joined (evidence/c4a-joined.log), and item 4(a) reports both runs.
- **S4.** To learn ruling 123's conditions I printed `RULINGS_2026-09-30.md:15-17` into my own tool output. No span of it appears in this report or in any capture.

## Commands and their verbatim result lines (not given above)

- `shasum -a 256 W/6442/BRIEF.md` → `1a0034ec6be089a5b7470e057d491fae569ebd4f9dd335fe4ef7464000204e87  …`.
- `git -C "$H" worktree add --detach <HOME>/Work/libration-worktrees/door-6442 2a20100d9bd7d918e98b77990eaef601019e6a22` → `HEAD is now at 2a20100d9 register: dated lines after the re-cut note — …`, `exit=0`.
- `ps -axo args= | awk '$1 ~ /[Pp]ython[0-9.]*$/ && /evals\/(run_evals|statespec_shards)\.py/' | wc -l` → `0` (19:07:43, before the comparand run).
- `git -C "$H" show <c>:packages/spine/tests/test_journey_1_member_reports.py | shasum -a 256` for 5 commits; results in item 2(a), each `ps=0 0`.
- `git -C "$H" rev-parse dc0adf8ee^{tree} f97e1c88b^{tree} 2a20100d9^{tree}` → `adae24a0f265eedd98bee8ffb14f3f5c690cdbe9` / `4a7d4e729b62b4bcce44118c90db3f008ae726d7` / `33b41f4a61689bc96ac0a784d49c4131b4b943f9`. None is `fce046d0a…`.
- `git -C "$H" diff --name-status 7d9185ace 2a20100d9 -- .github/ evals/ tools/ scripts/` → `M	tools/stranger_sources.json`.
- `git -C "$H" ls-tree -r --name-only <c> -- exchange/session-2026-10-11-claude/journeys/ | wc -l` → `0` at `7d9185ace` and at `2a20100d9`. At H's HEAD, `grep -c DOOR-EM1` → `37`.
- `git -C "$H" branch -r --contains 7cf9d0c7c…` → `origin/codex/libration-phase-1-2026-10-16`, `contains-exit=0`.
- `python3 -I -B evidence/c4a.py "$H" 7d9185ace… <texts> 24` → `rulings files at main matching exchange/**RULINGS*: 18` … `window chars: 24 texts lines: 47 maximal spans: 101 non-benign: 10`, `exit=0`. Joined: `… texts lines: 2 maximal spans: 102 non-benign: 12`, `exit=0`. "non-benign" here means not matched by the script's pattern; my manual count is 0 (item 4(a)).
- Cleanup (19:16:16, evidence/c-cleanup.log):
  - `git -C <worktree> status --porcelain | wc -l` → `0`;
  - `git -C "$H" worktree remove <HOME>/Work/libration-worktrees/door-6442` → `remove-exit=0`;
  - `test -e` on the path → `exists-exit=1`;
  - re-pin → `2a20100d9bd7d918e98b77990eaef601019e6a22` / `7cf9d0c7c0516d23e96dedba14c7d2987b637e65` / `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main`;
  - `docker ps -a --filter name=6442 --format '{{.Names}}' | wc -l` → `0`. I made no container.
- I never touched WT, `em1-recut-6340`, `claude/em1-recut-6340`, `em1-recut-5072`, origin or any other container.

SAFE
