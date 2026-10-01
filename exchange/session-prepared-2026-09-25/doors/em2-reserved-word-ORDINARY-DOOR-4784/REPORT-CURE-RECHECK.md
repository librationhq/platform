*Saved by the orchestrator from door 4784's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4784: RE-CHECK of EM-2's cure after my refusal (B1; advisories A4, A6, A8)

## Basis
- **Who I am.** Door 4784, the same ordinary door that refused `552eeac9` on B1, running on Claude Opus 5.5. My definition pins extra-high effort and the founder asked for high. I ran as defined and cannot observe the setting.
- **Independence.** I made none of the cure: not maker 4799's witnesses (`9f7c7bcd`, `15add227`) and not maker 4759's fix or words (`99a5a24d`, `3d383b9d`). I spawned no agent, pushed nothing, and used no network and no `gh`.
- **Tips.**
  - Judged: `origin/claude/em2-reserved-word-build-4759` = `3d383b9d43ab3f3ad0690b067d417c87a91e1e56`, tree `da9d9ae3fdff2bd3076644fb78e1be16dfb2b049`.
  - W2's `origin/main` has moved since my first report: it is now `e1273607aef850f73a6adba3d08d67d7eda3bcd3`, the ride-back pair's landing, which descends from `85434a0e`.
- **Read whole:** both cure reports (`REPORT-CURE.md`, maker 4799's `REPORT.md`); the four commit messages; the diffs `552eeac9..3d383b9d`; the cured `intake.py` consumers; the W4a, W-A1 and class docstrings.
- **Ran:** everything in my own detached worktree `<S>/4784/wt` at `3d383b9d`, with `SPINE_TEST_WORKER=4784`, one container, sequentially, `-B` throughout, and the worktree first on `sys.path`.
- **Clock** (`date`, IST): started Thu Oct 1 07:34:25 2026; ended 08:12:01.
- **The harness refused nothing.** Waits used `until …; do sleep N; done` as the charge says.

## Findings, numbered as the charge

### 1. Is B1 cured — one answer, and can no consumer diverge? Yes.
- **One pair now feeds every consumer.** `intake._verdicts(text, channel)` (`intake.py:41–54`) returns `(tripwire_hit, channel == member_sms and reserved_word_hit)`, and `(False, False)` for an empty text.
  - `engages` is `any(_verdicts(...))` (:63).
  - `intake_report` takes `hit, rw = _verdicts(content_text, source_channel)` (:145) for the overlay, the floor (`held`) and both sealed verdicts.
  - `damper.priority_of` (:457) and the burst carve-out (:898) read `engages`, and the lane line passes the channel (:907).
  - `quarantine_read._row` calls `priority_of(text, source_channel=channel)` (:310).
  - `sms_inbound`'s reply is `engages(body.body, SMS_CHANNEL)` (`app.py:831`).
- **Every other call is gone.** `git grep` at `3d383b9d` finds no product call of `tripwire_hit` or `reserved_word_hit` outside `_verdicts` except `app.py:649`. That is the web's overflow reply in `create_report`, which is incumbent and web-only. For `member_web` it equals the pair by construction (advisory A5).
- **Can a consumer still diverge?** Only if a call site passes a different text or channel. W-A1 now witnesses that through the webhook, row by row (finding 2).
- **The two struck sentences now read true of the bytes:**
  - `app.py:715–721`: "…all read one pair of verdicts, `intake._verdicts` — `intake_report` directly for the hold, the rest through `intake.engages`."
  - `tripwire.py`'s corrected note says the same.
  - The new docstrings of `_verdicts` and `engages`, and the `intake_report` comment, are true as written.
- **W4a's docstring, read with maker 4799's dated note, is true of the bytes but incomplete.**
  - The note says "'the ONE answer the overlay … all read' was the plan's design, not the build — `intake_report` computes the overlay from the same two parts itself". Both halves still hold: the overlay does not call `engages`, and `intake_report` does compute `held` from the shared pair.
  - It does not say the pair is now shared, so a reader would not learn the build since gives one answer (advisory A3).

### 2. My four sabotages and the witness maker's three, re-applied to the cured bytes
Method: each applied uncommitted with `git apply`, then EM-2's two classes run (8 tests), then restored. `restored-clean True` printed every time. Maker 4799's three diffs are sha-equal (`cmp`) to three of mine.

| sabotage | result on the cured bytes |
|---|---|
| `_ANYWHERE={"911"}` | red: W3 :884 and 8 W4a rows |
| sealed `"hit": held` | red: W-A3 :1067, the smoke row |
| `.casefold()` dropped | red: W4a :604 on 🅂🄾🅂 and 𝐒𝐎𝐒 only |
| the hold's reserved-word verdict on the first line only, at `intake_report`'s call (my faithful form: `hit` from the full text, `rw` from the first line) | red: W-A1 :1060 on "…stuck\ncall 911" `('none', True, True)` and "EMERGENCY\nSent from my phone" `('engaged', True, False)` |
| the builder's form of that σ (both verdicts on the first line) | red: W-A1 :1060, the same two rows |
| the first-line σ inside `_verdicts` | W-A1 **green**; red at W4a :604 (both rows) and W-A3 :1067 (both rows) |

**The `_verdicts` case is the stronger road working, not a blind spot.**
- Inside the shared helper a change cannot split one consumer from another, so there is no disagreement for W-A1 to see. It is a change to the rule as the consumers receive it.
- Two witnesses refuse it: W4a, by the rule over its rows, and W-A3, which compares the sealed pair with the rules' own functions on every texted row.
- So the witnesses split the work three ways:
  - W4a covers the rule;
  - W-A3 covers the helper against the rule;
  - W-A1 covers each consumer against `engages`.

### 3. The seventeen original σs, as the builder re-expressed them
- **All 22 of `<S>/4759/sigma-cure/*.diff` are red on `3d383b9d`.** First reds match the builder's table:
  - W1-s1: :734 (and W-A1 ×46, W2 :848, W5 :934);
  - W1-s3: :733 (W-A1 ×46, W3 :886, W2 :839);
  - W1-s5: :752 (W-A3 ×84);
  - W1-s6: :742 and 7 W4a rows;
  - W2 :839; W3 :884; W4b :630; W5 :932; W6 :985;
  - the W4a σs on 3, 8 and 9 rows;
  - the OWN σs at their rows and at :997.
- **The three re-expressions.**
  - **W6** as `_verdicts(content_text, RESERVED_WORD_CHANNEL)` in `intake_report`: faithful. It is W6's own second named form. Red :985.
  - **W1-s2 and W4a-channel-dropped, moved inside `_verdicts`:** lawful but stronger. They now change the hold as well, so they no longer split consumers.
    - W1-s2 is red ×97, but W-A1 is green under it: only W-A3 and W4a refuse it.
  - **Their faithful, `engages`-only forms are mine:**
    - `engages` returns only the tripwire verdict: red with 96 failures, W-A1 :1060 ×46, W1 :733, W4a ×46, W4b, W2, W3.
    - `engages` ignores the channel: red at the W4a web row, W4b :632 and W6 :991 (the lane). The web hold is untouched.
  - So each original σ's intent is refused in both its forms.

### 4. The end-to-end check (S2): KEEP, not REDUNDANT
Under each σ below I ran the subset (journey 1, `test_living_loop`, `test_terminal_organ`, `test_overlay_release`) plus W1:

| σ | result | witness that keeps its signal |
|---|---|---|
| hold's first-line σ (my faithful form) | `Ran 61 tests in 174.490s` / `OK` | W-A1 |
| sealed `"hit": held` | `Ran 61 tests in 221.418s` / `OK` | W-A3 |
| `.casefold()` dropped | `Ran 61 tests in 192.052s` / `OK` | W4a's two new rows (W-A2) |
| `engages` tripwire-only | `FAILED (failures=1)`, at W1 :733 | redundant with W1 for this σ only |

- W-A1 keeps its signal through the hold's first-line σ, so all three new witnesses are **KEEP** by the doctrine's table.

### 5. The words commit `3d383b9d`, and A4, A6 and A8
- **Words only.** My AST comparison (docstrings neutralised) of `damper.py` and `tripwire.py` against `99a5a24d` is True for both. My control against `8bcfe9b7` is False for both, so the comparison can fail. The commit touches those two files only.
- **A4: the direction statement equals my own measurement.**
  - Each code point standing in for one character of each word, over the tip's `tripwire.py` loaded by path:
    - 3.12 holds 835 code points (1,368 triples) and 3.14 holds 862 (1,410);
    - **27 are held on 3.14 only and 0 on 3.12 only**, the 42 extra triples the note implies;
    - the 27 are 11 OUTLINED LATIN CAPITAL letters plus the 1 and 9 of 8 digit scripts.
  - Beside the word, 3.12 holds more: 5,026 and 5,030 code points in my first report's plane.
  - The appended notes state both directions and name 3.14 as the interpreter that ships.
- **A6:** "~~put to him~~ to be put to him in the digest (… no digest carries it yet)". True.
- **A8: the three damper sentences now name the hold:**
  - the drain comment;
  - `readmit_quarantined`'s docstring;
  - `sweep_expired_keys`.
  - `_TOKEN`'s "letters and digits" is struck. `[^\W_]` matches U+0BF0 and U+16EE on both interpreters, which I measured.
- **The two statespec sites** (`statespec/model.py:414–415`, `TRANSITIONS.generated.md:33`): **leaving them is right.** The model's description cites canon §5.9's `any` row, and that cell is F-4, the founder's to ratify. Editing the mirror ahead of canon would put words in it that canon does not carry. The digest owes F-4 with the plan door's A10 note.

### 6. The trailer
- All ten commits carry `Landing-Basis: … the hand's reading … is put to him in the digest`.
- The product now says "to be put to him … no digest carries it yet". A commit message that lands would contradict the product's own dated word.
- **This is a landing-message matter, and the hand's:** either put the reading to him by digest before the landing, or re-cut the trailer text when the landing re-cuts these commits (it must re-cut them anyway; advisory A1).

### 7. Modules, instruments and rule 36
- **Whole modules at `3d383b9d`, every one `OK`:**

  | module | result |
  |---|---|
  | test_sms_inbound | `Ran 21 tests in 64.271s` |
  | test_intake | `Ran 17 tests in 24.827s` |
  | test_damper | `Ran 57 tests in 38.229s` |
  | test_console_quarantine | `Ran 25 tests in 31.471s` |
  | test_api | `Ran 23 tests in 49.191s` |
  | journey 1 | `Ran 1 test in 26.613s` |
  | test_suite_integrity | `Ran 6 tests in 40.365s` |
  | overlay_release | 11 tests |
  | living_loop | 20 tests |
  | human_act_actor | 10 tests |
  | drain_worker | 14 tests |
  | corpus | 53 tests |
  | tenancy_guard | 11 tests |
  | fictional_register | 13 tests |
  | pii | 14 tests |
  | stranger | 34 tests |
  | archmap | 13 tests |

  - The batch printed `DONE worst exit 0`.
  - All times in this run are inflated by machine contention: `test_intake` took 24.8 s here against 17.9 s in my first run.
- **Instruments.**
  - `archmap --check`: byte-equal. `_verdicts` is private.
  - `check_source`: PASS, 14 files, required_ids 6.
  - Partition: 153 modules, `[26, 26, 26, 25, 25, 25]`, `test_sms_inbound` in shard 5. The whole-partition sha `36018d23f226b66c` is unchanged.
  - `check_landing --base aec4670b`: "✓ all five checks clean", 10 commits, 9 paths, person-data clean over 890 added lines.
  - 4747's stdlib table script: "RESULT all 87 rows agree" under both 3.12.14 and 3.14.3.
  - Journey 1, the contract and the map are untouched by the cure (`git diff --quiet 552eeac9 3d383b9d -- …` exit 0). My signature on journey 1's bytes `ff616c264f4b5de738f6016adf7b85d29282dd76a36d1391c2ae7d78311e7ab4` stands **for those bytes**.
  - The sealed fifteen, `exchange/`, `evidence/`, `session/` and `fix_plan.md` are untouched.
- **Rule 36.**
  - `PRESUMED_RULINGS.md` at `e1273607` holds 188 entries; `## PR-184 ` and `## PR-187 ` are both present.
  - `RULINGS_2026-09-30.md` holds rulings 122–160.
  - The four new commits cite only rulings 123 and 127.
  - **On any landing based on `85434a0e` or later, including today's `e1273607`, every citation is lawful and the landing drops nothing**, PR-187 (1) in `f7b5fc5c`'s body included. Only a cut on `aec4670b` would have to drop PR-187 and PR-184.

## What a person sees
- **The texter:** unchanged from my first report, and the reply's words are byte-identical. One thing is new: a text whose reserved word sits on a later line ("…stuck\ncall 911") is now held and paged, and witnessed. The hold, the lane and the reply can no longer split on any texted row.
- **The operator, the maintainer and the verifier:** unchanged.
- **The web reporter:** unchanged (W6 is green, and the channel σs are refused).

## BLOCKING
**None.**

## Advisory
- **A1. Main moved under the branch: `e1273607` carries the ride-back pair, so the landing must re-cut the re-binding, and my signature does not cover the bytes it will land.**
  - I simulated the merge in scratch with `git merge-file` on the base, EM-2 and main blobs:
    - journey 1 and `app.py` merge cleanly;
    - `tools/stranger_sources.json` (main's journey-1 digest is `65c7ab56…`) and `ARCHITECTURE_MAP.md` conflict.
  - The merged journey 1 is main's file plus EM-2's one words-only hunk: AST-equal to main's, asserts 96 → 96, sha256 `7efdcab271df9d7a…`.
  - Ruling 123 is owed again on that day's main: the refusal recorded first, one digest, an ordinary door's signature on the new bytes, and the second door.
  - The map must be regenerated, and the combined tree needs the full oracle.
- **A2. The trailers say "is put to him in the digest"** while the product says "to be put" (finding 6). Make it true, or amend it at the re-cut.
- **A3. W4a's dated note and W-A1's docstring describe the pre-cure build.**
  - W4a: "the plan's design, not the build". W-A1: "`intake_report`'s `hit or rw` is `engages`' formula written twice".
  - Both are true as history, but neither names `_verdicts`.
  - Cure: one dated pointer, by a maker who is not the builder (4799), saying that from `99a5a24d` the hold and `engages` read one pair.
- **A4. Carried from my first report, and the landing's:**
  - rule 38: carry or pin door 4738, plans and makers' reports, and both of this door's reports;
  - A7: AC-14's promised measurement is owed at TW-2;
  - A9: the register draft's particulars, now also MB-1 and the re-cut of A1;
  - A10: the J-1.distress clause.
- **A5. The web's overflow reply reads `tripwire_hit` directly** (`app.py:649`), outside the pair. It is equal for `member_web` by construction, since the pair's second verdict is False off a text. `tripwire.py` scopes its "one place" sentence to texts, so this is a note, not a fault.

## Could not verify
- CI's python3.12 run of the module. This machine's 3.12 has no psycopg or fastapi, so I checked 3.12 at the rule level only.
- The whole of E\* under the σs. I ran only the four-module subset plus W1.
- The rebased tree's behaviour. The merge was simulated on blobs only; nothing on `e1273607` + EM-2 was run.
- `test_governed_handoff` (not re-run).
- The revert paths (not run).
- Whether W2's refs are live (no network).
- My effort setting.

## Closure
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4784 -q | wc -l` returned 0. I touched no other container.
- **Worktree:** clean (porcelain 0). `git -C W2 worktree remove <S>/4784/wt` exited 0, and `worktree list | grep -c scratchpad/4784` returned 0.
- **Processes:** none of mine running.
- **What I wrote:** only under `<S>/4784/`:
  - `recheck.py`, `standin.py`;
  - `sigma-cure/` (3 diffs of mine);
  - `merge/` (scratch blobs);
  - `tripwire-cure.py`, `standin-312.json`, `standin-314.json`;
  - `cure-sigma-results.txt`, `cure-s2-results.txt`, `cure-modules.txt`, and the logs.
  - σ edits were made only in my scratch worktree. Each was restored and proved clean.
- **The harness refused nothing.**

SAFE
