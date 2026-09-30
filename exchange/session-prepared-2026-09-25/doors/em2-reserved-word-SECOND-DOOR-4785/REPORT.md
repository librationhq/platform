*Saved by the orchestrator from second door 4785 (EM-2's re-binding of journey 1, ruling 123)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# SECOND DOOR 4785: ruling 123's question on EM-2's re-binding of journey 1 (commit `372f1fdb`)

**Answer: NO.** The re-binding binds no unreviewed bytes and does not weaken the instrument. Nothing blocks. There are five advisories, all for the landing. The unit brief asks for its own shape: the last two lines are the verdict, then the NO/YES answer.

## Basis
- **Who I am.** Second door 4785, running as Claude Opus 5.5 (`claude-opus-5-5`). My definition pins extra-high effort and the founder asked for high. I cannot read my effort setting from inside the run, so I report what the definition pins, not what actually served.
- **Independence.** I made none of what I judge. I did not write EM-2's witnesses, its product, journey 1's words, the digest move or the map, and I neither planned nor doored its plan. I spawned no agent. I did not read ordinary door 4784's verdict.
- **Tips (full shas from `git rev-parse` in W2):**

  | what | sha |
  |---|---|
  | branch `claude/em2-reserved-word-build-4759` (local ref = `origin` ref) | `552eeac917002ede9aba732627468c285857ed54` |
  | the unit's commits | `ef3c77bd5078…` (product), `f7b5fc5c410c…` (words), `372f1fdb90f5…` (digest), `552eeac9` (map) |
  | base (witness tip) | `8bcfe9b7644103852eea2792081127213b83a57e` |
  | `main` | `aec4670ba83f7613a85f83a33628e2034ffa5c3e` |
  | r17 | `d3c31be4c45adb9e415cb00cef0437f7988480dd` |
  | MB-1 witness | `604cfc7d1cfa…` |
  | C | `cbff5cbe1` |

- **Read whole:**
  - the standing door brief r17 and my unit brief;
  - `THE_HANDOFF.md` §2, §3, §4.7 and §8 (with §8.8);
  - `TESTING_DOCTRINE.md`;
  - `STANDING_AUTHORITY.md` rules 27–38;
  - rulings 122–128 and 142 (`RULINGS_2026-09-30.md`);
  - PR-187 and PR-188 in C's `PRESUMED_RULINGS.md`;
  - builder brief 4759 and the builder's `REPORT.md`;
  - door 4738's A13 and its could-not-verify section;
  - the precedent commit `8255e63d`;
  - `tools/stranger.py`;
  - journey 1's module docstring (lines 1–131);
  - handoff.py's pass-1b nomination (:835–869).
- **Read in part:**
  - `CHECKER_CHANGES.md`: all 24 headings, and entries 1–5, 12–14 and 23–24 whole (entries 6–11 and 15–22 by heading only);
  - `stranger_capture.py`: the lines I cite.
- **What I ran**, in my detached scratch worktree `<S>/4785/wt` (now removed), with scripts under `<S>/4785/`:
  - `cmpc.py`, `astw.py`, `cs.py`, `sab.py`, `atrev.py` and `mergecheck.py`;
  - `test_stranger` at three commits;
  - the named replay twice;
  - the reserved-word end-to-end witness class once.
  - Every Python run used `-B`. Imports were rooted in my worktree: `packages.__file__` printed `…/4785/wt/packages/__init__.py`, and interpreter 3.14.3.
- **Clock** (from `date`, machine clock, IST): started Thu Oct 1 02:18:02 IST 2026; ended Thu Oct 1 02:30:43 IST 2026.

## Findings

### 1. Both digests, computed by me
`git show <rev>:packages/spine/tests/test_journey_1_member_reports.py | shasum -a 256`:

| rev | sha256 |
|---|---|
| `aec4670b`, `82506f44`, `8bcfe9b7`, `ef3c77bd` | `ee9e7606f33f947bbddfd7fb3f449553671c526c502436868bcde0fa94910847` |
| `f7b5fc5c`, `372f1fdb`, `552eeac9` (and the worktree file) | `ff616c264f4b5de738f6016adf7b85d29282dd76a36d1391c2ae7d78311e7ab4` |

- The old digest is the file's sha256 at `main`, at the base and at the product commit.
- The new digest is the file's sha256 at the words commit and at the tip. Both equal what the brief names.
- The tip contract's own sha256 is `ab4707897b4045586d9adb4536a102c7cbffb754f2775e0c25dfcc678423df6b`, as the builder's report says (`ab4707897b404558`).

### 2. The bound file's diff, 8bcfe9b7..f7b5fc5c, whole: words only
- **Where it changes.** Journey 1 is byte-equal from `8bcfe9b7` to `ef3c77bd` (same sha, and an empty `--stat`). From `f7b5fc5c` to `552eeac9` it does not change.
- **The whole diff** is one hunk, numstat `7 2`, with no mode change (`--summary` empty). At `@@ -104,8 +104,13 @@`, inside the "LEGS NOT WALKED" list:
  - Lines 107–108 were `(…: the reply's redirect, and no hold — the map's "reply-only"), and a web tripwire report the damper QUEUES (the`.
  - They become lines 107–113: `(…: ~~the reply's redirect, and no hold — the map's "reply-only"~~ a text that is only reserved words, or carries 911 or SOS as its own word, gets the reply's redirect AND the hold, and is paged as an SMS tripwire card is: ruling 127, witnessed in `test_sms_inbound`, not walked here. Corrected 2026-09-30, words only, by maker 4759 — door 4738's A13 — and re-bound under ruling 123), and a web tripwire report the damper QUEUES (the`.
- **My comparison script** (`astw.py`; it neutralises module, class and function docstrings, then compares `ast.dump`):

  | check | result |
  |---|---|
  | `AST (docstrings neutralised) base==words` | `True` |
  | `asserts base -> words` | `96 -> 96` (assert calls plus `assert` statements) |
  | comments (tokenize) | `comments equal: True 101` |
  | changed hunks | `[('replace', (107, 108), (107, 113))]` |
  | module docstring span | base `(1, 126)`, words `(1, 131)` |

  The only changed lines lie inside the module docstring.
- **My controls show the comparison can fail:**
  - the builder's control `9cbb570b` vs words: `AST equal: False`;
  - one `assertEqual(`→`assertNotEqual(`: `AST equal: False`;
  - one non-docstring literal (`"GET /api/reports/{report_id}"`) changed by one character: `AST equal: False`;
  - a docstring-only change: `AST equal: True`, which shows the neutraliser works.
- The `~~…~~` strike follows the file's own style: 5 strikes in r17's journey 1, and the style is common across the tests tree.

### 3. The refusal recorded first, and the pass after (with the contract field by field)
- **At `f7b5fc5c`** (old contract, corrected file, clean tree):
  - `check_source: REFUSED — Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`, exit 1;
  - `test_stranger`: `Ran 34 tests in 1.637s` / `FAILED (errors=44)`. All 44 errors name journey 1.
- **At `372f1fdb`:** `check_source: PASS — 14 files, required_ids 6`; `test_stranger` `Ran 34 tests in 4.793s` / `OK`.
- **At `552eeac9`:** `check_source: PASS — 14 files, required_ids 6`; `test_stranger` `Ran 34 tests in 4.999s` / `OK`.
- **The contract diff** (`git diff 372f1fdb^ 372f1fdb`) is one line, `ee9e7606…` → `ff616c26…`. The parent's contract is byte-equal to `main`'s (`cmp` exit 0).
- **Field by field** (`cmpc.py`):
  - top keys, `reviewed_base` (`ac26388c7d8173a6d0942dbbfb351a58ace913b3`), the 6 `required_ids` in order and the 14 names in order are all `True`/equal;
  - `moved: ['packages/spine/tests/test_journey_1_member_reports.py']`;
  - the other 13 files are byte-equal at `aec4670b` and `552eeac9`;
  - all 14 digests equal their files' sha256 at the tip (`RESULT mismatches at tip: 0`).
- **Recorded first:**
  - The strongest record is the history itself. `f7b5fc5c`, a tree whose own contract refuses, is committed (23:03:11 +0530) before the digest commit `372f1fdb` (23:04:32 +0530), and `372f1fdb`'s message carries the refusal verbatim.
  - The builder's logs agree by mtime: `cs-refusal.log` 23:03:21, `c2-stranger.log` 23:03:23 (`FAILED (errors=44)`), `cs-pass.log` 23:03:40.
  - `check_source` over each revision's own files and own contract (`atrev.py`, planted roots) gives PASS at `aec4670b`, `82506f44`, `8bcfe9b7`, `ef3c77bd`, `372f1fdb` and `552eeac9`. It REFUSES only at `f7b5fc5c`, so the refusal belongs to that one commit.

### 4. The named replay, `python3 -B tools/stranger.py replay --output <S>/4785/replay --reserved-worker 4785`
- **New contract, at `552eeac9`, clean tree.** Ran 02:25:31–02:27:40 IST.
  - Supervisor: `"child_exit": 0, "evidence_complete": true, "timed_out": false`; exit 0.
  - Child: `tests_complete True`, `ordinary_tests_run 6`, `ordinary_was_successful True`. The six named success callbacks are exactly the six `required_ids`. `Ran 6 tests in 127.307s` / `OK`, with journey 1 among them; 89 retained files.
  - The provenance event carries journey 1's digest as `ff616c26…`, and `provenance source == tip contract: True`.
- **Old contract written over the tip's** (uncommitted, in my worktree). Ran 02:28:10–02:28:11 IST.
  - Supervisor: `"child_exit": 1, "evidence_complete": false`; exit 1.
  - Child: `error: 'Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py'`, `tests_complete None`. No capture directory was written and no container was started.
  - Restored with `git checkout --`. Afterwards `git status --porcelain` gave 0 lines, and the file's sha equals `HEAD`'s (`ab470789…`).

### 5. Sabotages of the contract (`sab.py`)
Each sabotage was written into a planted root outside the worktree: the 14 bound files from `552eeac9` plus the altered contract. `check_source` was imported from my worktree.

- **Controls:**
  - tip contract over tip files: `PASS (14 files)`;
  - tip contract over the base's files: REFUSED on journey 1 (the cross-run in the other direction);
  - old contract over the base's files: `PASS`.
- **The one moved digest reverted alone:** REFUSED on journey 1. Only one digest moved in `372f1fdb`, so this is the whole of "each digest reverted alone".
- **One hex digit changed, each of the 14 digests alone:** 14 of 14 REFUSED, each naming its own file (asserted in the script).
- **A fifteenth file** (`test_sms_inbound.py`, planted with its true digest): `REFUSED — source contract coverage changed`.
- **Journey 1's entry dropped:** `REFUSED — source contract coverage changed`.
- **`required_ids` reordered**, five adjacent swaps: 5 of 5 `REFUSED — source contract has another selection`. One id dropped: the same refusal.
- **My own:**
  - journey 1's digest upper-cased (same value): REFUSED;
  - one byte of journey 1 changed on disk under the new contract: REFUSED (the new pin has teeth).
- **Tally:** 25 sabotages refused and 3 controls as expected.
- **Two shapes that pass, both earlier than this unit** (A4):
  - `reviewed_base` set to 40 zeros: `PASS`, because no code reads it (entry 23's A1);
  - a duplicate journey-1 key, old value first and new value last: `PASS`, because `json.loads` keeps the last. The tip contract has no duplicate key at any level (checked with an `object_pairs_hook`).

### 6. The sentences the words commit changed, against the built bytes at `ef3c77bd`
The product is unchanged from `ef3c77bd` to the tip (`git diff --quiet … -- packages/spine/api packages/spine/intake packages/spine/console packages/spine/triage packages/spine/worker.py db` exit 0).

- **The struck words were true at the base.**
  - `8bcfe9b7`'s `app.py` sets `keyword = body.body.strip().upper()` (:749) and `forced_redirect = keyword in SMS_EMERGENCY_KEYWORDS` (:766); the redirect is `hit or forced_redirect` (:822).
  - `tripwire_hit` is False on each of `EMERGENCY`, `911`, `URGENT` and `SOS` (the lexicon is unchanged; the tripwire.py diff has no `-` lines).
  - So a bare word got the redirect and no hold. The words are false from `ef3c77bd`.
- **"a text that is only reserved words, or carries 911 or SOS as its own word"** matches `reserved_word_hit`: `all(w in _RESERVED)` or `911`/`sos` anywhere, after the lexicon's own fold. It holds on `'EMERGENCY URGENT'`, `'call 911 now'` and `'help SOS'`, but not on `'the emergency exit light is out'` or `'urgent: the lounge is dark'` (driven).
- **"gets the reply's redirect":**
  - `redirect = engages(body.body, SMS_CHANNEL)` with `SMS_CHANNEL = "member_sms"` (:229);
  - a reserved word is none of the STOP/START/INFO short-circuits.
- **"AND the hold":** `intake_report` sets `overlay = "engaged" if held` with `held = hit or rw`.
- **"is paged as an SMS tripwire card is":** pass 1b's `_SMS_ONLY_ENGAGED` (handoff.py :858) nominates any `engaged` card whose every report is `member_sms`, and pass 5 pages. It is the same path a tripwire card takes.
- **Driven through the product's own routes at the tip:** `ReservedWordTextIsHeldAndPaged` gave `Ran 5 tests in 21.585s` / `OK`. W1's assertions are the redirect, `engaged`, one signed beat that pages all three cards, and a GREEN export.
- **"witnessed in `test_sms_inbound`, not walked here":** true. Journey 1's texts carry no reserved token.
- **"door 4738's A13":** door 4738's A13 names `test_journey_1_member_reports.py:105–108`, "…and no hold — the map's 'reply-only'".
- **"re-bound under ruling 123":** true at `372f1fdb`.
- **Anything left false?** No other sentence in journey 1 or the other 13 bound files became false that I found (grep for 911/SOS/URGENT/EMERGENCY/`sms_inbound`/`member_sms` across the 14 files).
  - The "J-1.distress" bullet still reads true: a reserved-word card now joins the class "SMS tripwire card reaches no terminal", which the builder named for the ledger.

### 7. Every check before and after (the bypass enumeration)

| check | before (`aec4670b`/`8bcfe9b7`) | after (`552eeac9`) | verdict |
|---|---|---|---|
| `check_source`'s code (`tools/stranger.py`, itself bound at `e5bb2bbf…`) | the same bytes | the same bytes | selection, coverage and per-digest refusals all bite at the tip (§5) |
| the contract | 14 files, 6 ids, `reviewed_base` `ac26388c` | the same; one digest moved, equal to the file's sha | no exemption or allowance added |
| journey 1's assertions (an E\* test, doctrine §8.9) | 96 | 96; AST equal; 101 comments equal | not weakened |
| `test_stranger` | not in the unit's diff | 34 tests green | red only at `f7b5fc5c`, by design |
| replay guards (`source changed during replay`, `validate_child`, bound verifier sha) | the same bound bytes | exercised: `evidence_complete true` | untouched |
| everything else | — | — | see below |

- **Everything else:** `git diff --stat aec4670b 552eeac9` lists 9 paths. No `evals/` file, no other `tools/` file and none of the sealed fifteen are among them.
- **Answer to "does any check weaken, skip, or acquire a bypass?": NO.**
- **Register bar:**
  - By entries 14 and 23 the landing owes exactly one register entry, for this re-binding, with ruling 123's five conditions.
  - The docstring words ride in it (PR-164 as the register quotes it: "words in a test's docstring and an assertion message are not a checker change").
  - The map regeneration is ordinary (entry 3's consequence).
  - `test_sms_inbound`'s new witnesses are behaviour witnesses, as in the note after entry 24.

### 8. The builder report's "Instruments" section, claim by claim
- **Held:**
  - the moved digest and that it is the file's sha at `f7b5fc5c`;
  - "14 files before and after, one moved; `reviewed_base` and `required_ids` are the same";
  - the refusal sentence, and `FAILED (errors=44)` (my run: 1.637s against its 1.456s);
  - `check_source: PASS — 14 files, required_ids 6`, and `test_stranger` OK after;
  - words only: AST equal, `96 -> 96`, `9cbb570b` control `False`;
  - "No … `evals/` file or other `tools/` file moved".
- **Its "journey 1 Ran 1 test … OK"** I re-established only inside the replay (§4), not as a separate run.
- **Its drafted register entry** has two imprecisions (A1, A2).

### 9. The collision (r17's pair and MB-1 move the same line)
- **Where each tree stands:**
  - `main`: `ee9e7606`;
  - EM-2: `ff616c26`;
  - r17 `d3c31be4`: `65c7ab56`, re-bound twice (`d302104c`, `8255e63d`). Journey 1 is the only bound file that moves `main..r17`.
  - MB-1's witness tip `604cfc7d`: journey 1's file is `ed6c17f0…` while its contract still reads `65c7ab56`, so `check_source` REFUSES there today (`atrev.py`). Its re-binding is still owed.
  - EM-1's witness tip has not yet touched journey 1.
- **What a merge does:**
  - `git merge-file` of the contract, base `main` with sides r17 and EM-2: **1 conflict**, on this line.
  - EM-2's docstring hunk merges cleanly into journey 1 on both sides:
    - r17+EM-2: 0 conflicts, sha256 `7efdcab271df9d7a243884b3a473e62192b099b38aa372b543307e3d7fbbdc25`, AST equal to r17's, asserts `96 -> 96`;
    - MB-1+EM-2: 0 conflicts, sha256 `60525b3faf57edd77ef9a64fc93c3fed6d75618c1966b2f54a43b6156a2efb3a`, AST equal, `97 -> 97`.
  - Neither result is `ff616c26` or `65c7ab56`.
- **What a landing after theirs must re-derive** (this applies in either order; whichever lands second does it):
  1. journey 1's bytes as merged on that day's `main`, with the "reply-only" correction present exactly once;
  2. the words-only proof against that `main`'s journey 1 (AST equal, its own assert count, comments equal);
  3. the refusal recorded first, with that `main`'s contract over the merged file;
  4. the one digest set to the merged file's sha256, never either side of the conflict taken as it stands;
  5. the other 13 digests, `reviewed_base` and `required_ids` compared with that `main`'s contract, not `aec4670b`'s;
  6. the replay re-run;
  7. a fresh second door under ruling 123 on the new digest, because **my NO covers `ff616c26` at `372f1fdb` on `aec4670b` only**;
  8. the register entry naming the landed digest.

### 10. Ruling 123's question, in one line
**Does this re-binding bind unreviewed bytes or weaken the instrument? NO.** The one moved digest is the sha256 of journey 1 at the tip. That file differs from `main`'s bound, reviewed `ee9e7606` bytes by one docstring hunk, which I read whole. The other thirteen digests, `reviewed_base` and `required_ids` are unchanged. `check_source` passes at the tip and refuses the old contract over the new file. The refusal was recorded before the change.

**Ruling 123's other conditions:**
- (3) one digest per changed file: one;
- (4) the refusal recorded first: established (§3);
- (1) the ordinary door's signature on the changed file: door 4784's, not established by me;
- (5) the register entry, revert path and digest: the landing's.

## What a person sees
- The re-binding itself reaches no person.
- The sentence it binds now tells a reader the truth: a person who texts only a reserved word, or 911 or SOS as its own word, gets the reply that leads with the 911 redirect, their card is held, and the human on call is paged. W1 drove this through the product's own routes at the tip.
- The reply's words and the screens are outside my charge.

## BLOCKING
**None.**

## Advisory
- **A1. The drafted register entry's "After that commit, check_source refuses every tip until the digest moves" is ambiguous, and false if "that commit" is read as the product commit.**
  - Measured: `check_source` PASSES at `ef3c77bd` and REFUSES only at `f7b5fc5c` (`atrev.py`).
  - Cure: name `f7b5fc5c` as the commit after which it refuses, and say it is the only refusing commit on the branch.
- **A2. The drafted entry's collision ceiling names r17 and EM-1 but not MB-1.**
  - MB-1's witness tip already moves journey 1's bytes (`ed6c17f0…`) against a contract at `65c7ab56`.
  - Cure: name MB-1, and carry §9's re-derivation list into the entry, or into the landing that lands second.
- **A3. The landed history will carry `f7b5fc5c`, a tree where `check_source` refuses and `test_stranger` is `FAILED (errors=44)`.**
  - This is by design: PR-187 (1)'s "own commit" and ruling 123's "refusal recorded first", with entry 23's precedent ("from `419912b4` on the instrument refused every tip").
  - Cure: the landing message says that commit is red by design, so that a later bisect is not misled.
- **A4. The contract's review-only ceilings persist and widen by one file. Neither is introduced by this unit.**
  - `reviewed_base` is read by no code: set to zeros, it gives `PASS`. It still names `ac26388c`, while three bound files (`stranger_capture.py` at entry 14, `test_living_loop.py` at entry 23, journey 1 here) were judged after it.
  - A duplicate JSON key, old value first and new value last, gives `PASS` (last wins). A contract diff could show a reviewer the right digest in one place while the other one binds. The tip has no duplicate key.
  - Cure: residual E-29's guard, or an `object_pairs_hook` that refuses duplicate keys in `check_source`. That would be a checker change of its own, with its own doors.
- **A5. Retrievability for the landing (rules 36 and 38).**
  - Journey 1's new sentence cites "door 4738's A13", and `f7b5fc5c`'s body cites "PR-187 (1)".
  - Neither door 4738's report nor PR-187 is on `main` or r17 (`ls-tree` count 0; grep count 0).
  - Cure: the landing carries door 4738's report as evidence, and lands PR-187 on `main` before citing it, or drops the citation from the message.

## Could not verify
- Ruling 123's condition 1, the ordinary door's signature on the changed file: door 4784 runs in parallel and I did not read it.
- The original timing of the builder's logs. File mtimes can be reset, so I rest "recorded first" on the committed history and the commit message, with the mtimes as agreement only.
- CI's behaviour (Linux, Python 3.12) for `check_source`, `test_stranger` and the replay. I ran only locally on 3.14.3; by reading, `check_source` is a byte comparison that does not depend on the interpreter.
- The replay's resource closure. The tool itself says `resource_cleanup: unmeasured`; I observed only that my container and volume were absent afterwards.
- MB-1's and EM-1's final journey-1 bytes. The merged digests in §9 are for today's tips only.
- Not in my charge and not run: `tools/archmap.py --check`, `evals/check_landing.py`, whole modules, and `test_stranger` at `main`. I ran `check_source` at `main` by planted root: PASS.
- My effort setting.

## Closure
- **Container and volume:** `spine-intake-test-pg-4785` does not exist (`docker ps -a` filter: 0), and no volume matches 4785 (0). I touched no other container.
- **Processes:** none of mine is running (`ps` match count 0).
- **Scratch worktree:** clean (`status --porcelain` 0) and removed with `git -C <W2> worktree remove` (exit 0); `worktree list` shows 0 entries for 4785.
- **Scratch files,** only under `<S>/4785/`:
  - scripts: `cmpc.py`, `astw.py`, `cs.py`, `sab.py`, `atrev.py`, `mergecheck.py`;
  - `c/` (old, new and `main` contracts) and `merge/`;
  - `replay/` and `replay-old/` (the evidence of §4);
  - logs: `ts-*.log`, `w1.log`, `replay-new.out`.
- **Walls:** no `cd`, no `&` chain, no stash, no network, no `gh`, no push, no edit in W2 or C. No walled path was opened. The harness refused nothing.
- **Shape:** I ended on the unit brief's two lines rather than my definition's one-word last line, because the standing brief says the unit brief governs.

SAFE
NO
