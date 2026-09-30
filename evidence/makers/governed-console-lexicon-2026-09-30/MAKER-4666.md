*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator, verbatim from the maker's hand-back message: the harness refused the maker's own `Write` of this file, and the maker did not route around that. The scratch files beside this file are the maker's own.*

# MAKER 4666: report (returned as message text)

The harness refused the report file: Write to `…/scratchpad/4666/REPORT.md` returned *"Subagents should return findings as text, not write report files."* The brief says to return the whole report as text in that case and not route around the refusal, so no report file exists and this message is the report.

**Summary:** Committed locally as `7b3456e434c302e9a5f48ddd78caa86a4b64af9a` on `claude/gh-console-lexicon-4666`. Nothing was pushed and no pull request was opened. Every run the brief names is green, including the three web commands. Two things differ from the brief:
- The red run showed two FAILs, not three (§4).
- I moved some counts beyond the brief's explicit list, because leaving them would have made the file contradict itself (§10).

Model: Claude Opus 5.5. The agent definition pins xhigh effort; the founder asked for high. I ran as defined and note it here as the brief asks.

## 1. Tip, worktree, branch, commit, tree
- First command: `git -C "~/.codex/worktrees/platform-landing/Libration AI Platform" rev-parse HEAD` → `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`. This matches the pin. I touched nothing in W2 after that command.
- `worktree add … -b claude/gh-console-lexicon-4666 d5ddb3f4…` → `Preparing worktree (new branch 'claude/gh-console-lexicon-4666')` / `HEAD is now at d5ddb3f4 test: the replay-format witness's bound leaves a 2.7e-5 false-red tail`
- WT = `~/Work/.libration-platform-worktrees/gh-console-lexicon-4666`
- Base tree: `75cc7b8e3b9ac344ede0ce6017596b6fda64df6e`.
- **Commit:** `7b3456e434c302e9a5f48ddd78caa86a4b64af9a`, tree `62237158f37669606329228b63a7425b3259d96a`, parent `d5ddb3f480697bb3dd35e72a67b98ec3c628c197`.
- **Not pushed:** `git ls-remote --heads origin claude/gh-console-lexicon-4666 | wc -l` → `0`.
- Read first, in WT: `exchange/THE_HANDOFF.md` §3.14–§3.18, §8 and §8.8.

## 2. Files changed (numstat, sha256 16 hex)
| file | numstat | before | after = committed blob |
|---|---|---|---|
| `web/src/console/lexicon.ts` | `46 12` | `03f52bfa233677b0` | `1600cef3acf415ac` |
| `design/console/DESIGN.md` | `2 2` | `f6d57480111ea26b` | `457d79ec0a78684b` |

The after-hashes were checked on the working file and again on `git show HEAD:<f> | shasum -a 256`; both give the same value.

Neither file carries ⌁ or ⚑ on any touched line. The check was `grep -c` over the A20 and A35 rows and over `lexicon.ts` at HEAD, and both returned 0.

## 3. Pre-state (step 1)
- `docker ps -a --filter name=spine-intake-test-pg-4666 --format '{{.Names}} {{.Status}}'` printed nothing (exit 0).
- `docker volume ls -q | wc -l` → `11`.
- Volume owners, from `docker ps -a --filter volume=<v>`:
  - 4 volumes have no container: `7e6cf19d…`, `9cd26430…`, `b68ff35d…`, `d79c49f5…`.
  - The other 7 belong to `spine-intake-test-pg-4663`, `-1019`, `-4`, `-1`, `-4665`, `-732` and `-6`.
  - None belongs to `-4666`.
- My port would be 5501+4666 = 10167. No test in this set starts a container: `test_console_lexicon` is stdlib-only and container-free by its own header, and `test_suite_integrity` is a parser and loader check.

## 4. Red (step 2), untouched WT
`env -C "<WT>" SPINE_TEST_WORKER=4666 python3 -B -m unittest -v packages.spine.tests.test_console_lexicon` → exit 1
```
test_the_map_is_TOTAL_over_every_registry_a_surface_reads (…) ... FAIL
**A20 QUOTES SIX NUMBERS ABOUT THE MAP AND NOTHING HELD ANY OF ... FAIL
AssertionError: Lists differ: [] != ['event:emergency_handoff.artifact_ratifie[77 chars]ess']
+ ['event:emergency_handoff.artifact_ratified',
+  'event:emergency_handoff.artifact_revoked',
+  'event:redirect.handoff_progress'] : A WORD CAN REACH A CONSOLE SURFACE WITH NO LEXICON ENTRY. …
AssertionError: False is not true : §11-A20's count has fallen behind the schema — … Derived now: 117 in the map, 92 event literals, 122 words across the six registries, 88 still unmapped. Missing anchor: 'TOTAL over 117 words'
Ran 17 tests in 0.410s
FAILED (failures=2)
```
**This differs from the brief's expectation.** A35's test was `ok` on the untouched tree, because the three words were not yet map keys and so could not be missing from the row. Its red appears at the intermediate state, with `lexicon.ts` edited and DESIGN.md not yet. That run exited 1 (`${pipestatus[1]}` = 1):
```
test_A35_carries_exactly_the_unmapped_words (…) ... FAIL
AssertionError: Lists differ: ['event:emergency_handoff.artifact_ratifie[77 chars]ess'] != []
- ['event:emergency_handoff.artifact_ratified',
-  'event:emergency_handoff.artifact_revoked',
-  'event:redirect.handoff_progress'] : A WORD IS UNMAPPED IN THE CODE AND ABSENT FROM §11-A35 — …
AssertionError: … Derived now: 117 in the map, 92 event literals, 122 words across the six registries, 91 still unmapped. Missing anchor: 'TOTAL over 117 words'
Ran 17 tests in 0.373s
FAILED (failures=2)
```

## 5. Derived numbers (step 3)
The script is `…/scratchpad/4666/derive.py`. It imports `the_domain`, `event_literals`, `registry_words`, `REGISTRIES` and `parse_lexicon` from the test module and computes each number exactly as the A20 test does. It ran after the lexicon edit with `env -C "<WT>" PYTHONPATH=. python3 -B …/4666/derive.py` and exited 0:
```
n_domain 117
n_events 92
n_all 122
n_unmapped 91
sizes {'notice_state': 9, 'urgency': 4, 'delivery': 9, 'channel': 5, 'reason': 3}
keys 117 with_sentence 26
null_event 83
null_other ['channel:in_app', 'channel:push', 'delivery:carrier_delivered', 'delivery:confirmed_read', 'delivery:dispatched', 'delivery:outcome_ambiguous', 'delivery:queued', 'delivery:sending']
```
Literals seeded per migration, from `literals_in` over each file:
- `0002` 75, `0076` 1, `0079` 1, `0084` 2, `0094` 1, `0095` 1, `0102` 1: these seven sum to 82.
- `0114` 1, `0120` 3, `0122` 2, `0123` 1: these bring it to 89.
- `0127` 3: this brings it to 92.

## 6. The hunks

### `lexicon.ts`
**Three new entries, each `null`, each with an indent-2 leading note:**
- `'event:emergency_handoff.artifact_ratified': null` and `'event:emergency_handoff.artifact_revoked': null` sit after `'event:delivery.suppressed_shadow'`.
- `'event:redirect.handoff_progress': null` sits after `'event:redirect.handoff_confirmed'`.

Each note does four things:
- names 0127, the governed fictional emergency handoff;
- quotes 0127's own event_literals INSERT note (0127:1827–1829);
- says why the word is `null`: he has drawn and ratified no sentence for it, raw is the safe direction, and §11-A35 carries it onto the sheet;
- says whether the word is card-free or card-scoped.

The `handoff_progress` note adds that it is never a human acknowledgment. That act is `redirect.handoff_confirmed`, which `triage/release.py:36` calls "the named human's acknowledgment".

**Header counts, struck and rewritten by the header's own rule:**
- `(~~107~~ ~~114~~ **117** keys)`
- `~~Eighty-eight of the 114~~ Ninety-one of the 117 are null`
- `now: ~~114 keys · 26 with a sentence · 88 `null`~~ 117 keys · 26 with a sentence · 91 `null``, followed by one dated sentence: *RE-COUNTED 2026-09-29: 0127, the governed fictional emergency handoff, minted THREE words (89 → 92) — `emergency_handoff.artifact_ratified`, `emergency_handoff.artifact_revoked` and `redirect.handoff_progress` — and all three are `null`, because he has drawn and ratified no sentence for any of them.*
- `~~114 keys, 26 with a sentence, 88 `null`~~ at 2026-08-29, **117 keys, 26 with a sentence, 91 `null`** at 2026-09-29`
- `` `event` 9 of ~~82~~ ~~89~~ **92** ``
- `~~seventy-three~~ ~~eighty~~ **eighty-three** event words`
- The EVENT LITERALS banner inside the map now reads `~~89 words, those seven plus 0114+0120+0122+0123~~ … **92 words, those eleven plus 0127** — re-counted 2026-09-29`.

All comments stay at indent 2. The parser's indent assertion passed.

### DESIGN.md word diff (no strikes)
This follows the precedent of `05002713`, which moved these same rows by plain replacement.

**A20:**
- `TOTAL over 114`→`117 words`
- `spine.event_literals` `89`→`92`
- `**119`→`**122 in all**`
- `it is 89`→`92 event literals and 119`→`122 words in all`
- `88`→`91 still wait`

**A35:**
- `EIGHTY-EIGHT`→`NINETY-ONE`, with the heading's tail now reading `plus 0114's new word, 0123's supersession word and 0127's three governed-handoff words.`
- `**114`→`**117 words** (the six registries' 119`→`122`
- `(80`→`(83 of his 89`→`92):`
- The three words inserted into the backticked list in alphabetical order.
- `of the 80`→`83 event literals, 50 … and 28`→`31 are staged …`
- The parenthetical now names 0127's three as "the newest". It keeps 0123's `claim.reratified` as "before them", unchanged.
- `The 78`→`81 event literals with no surface`

`git diff --numstat` reports DESIGN.md as `2 2`: two lines, the A20 row and the A35 row, and nothing else.

## 7. Bucket decisions, with path:line evidence
I derived the buckets for the three new words only; the 80 incumbent words' split of 50, 28 and 2 was not re-derived by me. The two surfaces that ask the lexicon for an event word are `Ledger.tsx:209-211` (`sentence(`event:${literal}`)`, falling back to the raw literal) and `CaseRoom.tsx:350` (a correction's `corrected_literal`). The card Ledger renders only the opened card's own rows: `packages/spine/console/ledger.py:239` reads `mine = [r for r in rows if r["card_id"] == wanted]`.

- **`emergency_handoff.artifact_ratified` → "staged by organ code the console has no wire to".**
  - Producer: `triage/handoff.py:270` INSERTs `spine.emergency_handoff_artifacts`, and 0127's `eh_artifact_record` (0127:650) stages the word with `card_id` NULL (0127:653-654).
  - It is card-free under 0127's own `card_scope` arm (0127:1849-1850).
  - The route exists (`console_api.py:3499` `POST /emergency-handoff/artifacts`), but `git grep -n 'emergency-handoff\|emergency_handoff\|handoff_progress' -- web/src` exited 1, so no web surface calls it. Being card-free, the card Ledger could never render it anyway.
  - This matches the precedent for `claim.reratified`: an API route exists (`console_api.py:1112`), web/src has no caller, and it is filed in this same bucket.
- **`emergency_handoff.artifact_revoked` → same bucket.**
  - Producer: `triage/handoff.py:312` INSERTs `spine.emergency_handoff_revocations`. `eh_artifact_record` also inserts one when a replacement is ratified (0127:657).
  - 0127's `eh_revocation_record` (0127:672) stages the word with `card_id` NULL.
  - Route: `console_api.py:3524`. No web caller, and it is card-free.
- **`redirect.handoff_progress` → same bucket.**
  - It is staged by 0127's `eh_stage_capture` (0127:731), fired by `z_eh_stage_capture` on `emergency_handoffs`, attempts, outbox and permits (0127:1884, 1894, 1899, 1904).
  - It carries the episode's `card_id`, which is `NOT NULL` (0127:144), so it is card-scoped.
  - Organ code drives one capture: `triage/handoff.py:768` `claim_handoff` leads to `op:='owner_claimed'` (0127:865), behind `console_api.py:3562`. web/src never calls that route.
  - **No organ code creates an episode.** `git grep -n -i 'insert into spine.emergency_handoff'` finds `INSERT INTO spine.emergency_handoffs` only in `db/apply_harness.py:260` and `packages/spine/tests/test_governed_handoff.py`. handoff.py's own docstring (line 6) says "No provider, discover/sweep, retry, clock firing or dispatch is implemented in this cut."
  - So a producer exists, which rules out "no producer anywhere", and it reaches no surface today.

The resulting split is 83 = 50 + 31 + 2, and "with no surface" is 50 + 31 = 81.

## 8. Green (step 5), final bytes
Every run below is the final one, on the committed bytes. The web commands ran twice, the second time after two comment-only rewordings, with identical summaries.

| command | result | exit |
|---|---|---|
| `test_console_lexicon -v` | `Ran 17 tests in 0.357s` / `OK` (17 lines `... ok`) | 0 |
| `test_console_design` | `Ran 20 tests in 0.135s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 31.207s` / `OK` | 0 |
| `python3 -B tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` | 0 |
| `npm --prefix "<WT>/web" ci` | `added 167 packages, and audited 168 packages in 2s` (and `4 vulnerabilities (3 moderate, 1 high)`, pre-existing and not touched) | 0 |
| `npm --prefix "<WT>/web" test` | `Test Files  11 passed (11)` / `Tests  369 passed (369)` | 0 |
| `npm --prefix "<WT>/web" run build` | `✓ 117 modules transformed.` / `✓ built in 409ms` | 0 |

The web commands follow `land.sh`'s non-`LAND_VERIFY` branch at `scripts/land.sh:532-536`. I did not run the oracle or `land.sh`. Node is `v26.0.0` and npm is `11.12.1` at `/opt/homebrew/bin`. No web test pins the lexicon's size.

## 9. Closure (step 6)
- `docker ps -a --filter name=spine-intake-test-pg-4666` printed nothing (exit 0).
- The volume listing now shows 8 volumes, none with a 4666 owner. The change from 11 is other workers': the volumes of `-4665`, `-4`, `-1` and `-6` are gone, and new volumes appeared for `-4663` and `-4664`.
- `git status --porcelain` is empty after the commit.
- `--ignored` shows only `web/dist/`, `web/node_modules/` and `web/tsconfig.tsbuildinfo`. `git check-ignore -v` attributes them to `web/.gitignore:2:dist/`, `:1:node_modules/` and `:3:tsconfig.tsbuildinfo`. They are left in WT.

## 10. What I did not do, and judgment calls
- **No push, no pull request**, as the brief requires. I did not touch `ARCHITECTURE.md`, any test, migration or product code, or any other §11 row.
- **Counts moved beyond the brief's explicit list.** The brief named "114 keys · 26 with a sentence · 88 null" twice and "event 9 of 89". I also moved:
  - `(~~114~~ keys)` → 117 and "Eighty-eight of the 114" → 91 of 117. Without these, the header would state both 88 and 91 as current (§3.15).
  - "~~eighty~~ **eighty-three** event words", in the same bullet as the event count the brief names.
  - The EVENT LITERALS banner **inside the map body**. The brief says "Nothing else in the file", and this banner is not in the file header, so it may count as out of scope. Left alone, it would say 89 over a 92-word section. That is one hunk and easy to revert if the hand reads the scope narrowly.
- **Dated history left as written, and why:**
  - In `lexicon.ts`, "(82 → 89)" is the 2026-08-29 recount's own record.
  - "The eighty-one that remain have no surface yet" sits in the 2026-08-21 retirement paragraph, describing `4d41ebc`. The 2026-08-29 recount also left it.
  - In A20: "98 words had no sentence", "THE ~60 WAS AN UNDERCOUNT", and the sitting's "18 came back ruled".
  - In A35: "down from ninety-eight" and "twenty more — eighteen seated, two ruled raw".
- **Pre-existing looseness noticed, not fixed:**
  - A35's heading says "plus 0114's new word and 0123's supersession word" but omits 0120's three and 0122's two. I only appended 0127's three.
  - The `lexicon.ts` bullet's "eighty-three event words reach it" counts `null` event keys, not reach. Two of the three new words are card-free and cannot reach the card Ledger headline. I kept the file's framing, and the entries' own notes say card-free.
- **Trailer.** The brief's trailer names `Co-Authored-By: Claude Fable 5.1`, and the harness attribution asks for `Co-Authored-By: Claude Opus 5.5`. Both lines are in the one final trailer paragraph. `git interpret-trailers --parse` returns `Landing-Basis`, `Claude-Session` and both `Co-Authored-By` lines. `Landing-Basis` is the only trailer `check_landing.py` makes singular.
- **Scratch files.** I wrote only under `…/scratchpad/4666/`: `red.txt`, `derive.py`, `prev_diff.txt`, `commit_msg.txt`, `green_*.txt` and `npm_*.txt`.
- **One unguarded pipe.** One intermediate red run went through a `grep` pipe. I read its exit status from `${pipestatus[1]}` = 1, not from the pipe's own status.

## 11. Could not verify
- **The 80 incumbent words' split** of 50 / 28 / 2 is carried forward, not re-derived.
- **Whether 0127 is applied to any live database is not established.** Its first line reads "PR89 corrected source draft, NOT APPLIED". The guard reads migration text, so this does not affect the checks.
- **That `redirect.handoff_progress` folds cleanly into `spine.events` was not traced.** `store/fold.py:84` lists only the two artifact words. The note's claim that "the card Ledger renders it raw" rests on the Ledger rendering any sealed event with its `card_id` (`Ledger.tsx:209-211`), not on a traced fold of this word.
- **No test started a container.** I did not watch docker during the 31 s `test_suite_integrity` run. The filter was empty before and after, and that module has no docker, container or `db_util` reference outside one comment.

## 12. Revert
`git -C "~/Work/.libration-platform-worktrees/gh-console-lexicon-4666" revert --no-edit 7b3456e434c302e9a5f48ddd78caa86a4b64af9a`

## 13. Branch sha
Nothing was pushed. The local branch `claude/gh-console-lexicon-4666` is at `7b3456e434c302e9a5f48ddd78caa86a4b64af9a`.
