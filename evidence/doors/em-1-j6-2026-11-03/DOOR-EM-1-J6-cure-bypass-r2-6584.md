*Saved verbatim from the report of door 6584 on EM-1-J6; nothing below this line is added or removed.*

#6584 — DOOR (bypass vantage, ruling 64(b)), em1-j6-cure round 2, door pass 2: `claude/em1-j6-r241-6572` at `ce5dbacc9c72d94ba818e30720df6f16c718473c`, the EM-1 with J6 stack, full scope against main `7d9185ace`

Worker 6584, stream L, root 6319, Claude Opus 5.5. Report only. I built none of this, judged no earlier round of it, and read no report of doors 6580, 6581 or this pair's ordinary door. Labels: W = the reviews folder; H = the hand's checkout; T = `<HOME>/Work/libration-worktrees/door-6584` (clean, detached at the head); S = `…/door-6584-sigma` (mutations only); M0 = `…/door-6584-main` (detached at main, used only to give `check_source` a tree of main, item 6; no database ran in it). All three were git worktrees and were removed at the end. No probe clone was made. Times are from `date -u`, my scripts' UTC clock, or W/6584/STARTED.

- Brief: `shasum -a 256 W/6584/BRIEF.md` → `7e5015ac1f6969c1089fd7a249023fee8eabe5a0b64260c528634b80ad9bcd2d`, equal to the workflow's value, before anything else.
- `STARTED` = `2026-10-27T23:31:34.551409+00:00` (my first write; see slip 1). Mandatory stop 01:01:34Z; hard stop 01:11:34Z.
- Subject at the start (23:31:47Z): `git -C "$H" rev-parse refs/heads/claude/em1-j6-r241-6572` → `ce5dbacc9c72d94ba818e30720df6f16c718473c`; `git -C "$H" ls-remote origin refs/heads/main` → `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main`. End reading: see "End". Never fetched.
- `git -C "$H" diff --name-status 7d9185ace ce5dbacc9` → the brief's 17 paths, all `M`; `--shortstat` → ` 17 files changed, 3869 insertions(+), 60 deletions(-)`.
- Admitted digests re-read: W/6575/FINAL.md `f3d38de3…a71`, W/6572/FINAL.md `dbaf10b7…cc`, the instrument `afeb9cab…4f0`, each equal to the brief.

**Answer to ruling 64(b), the charge at main `exchange/RULINGS_2026-09-24.md:105-107` (ruling 64's heading at `:78`): NO.** Item 8 gives it in full.

## Item 1 — the enumeration (full scope, the stack against main)

### 1(a) This round's code-path delta (`561c7cec8` → `ce5dbacc9`), read whole first

Command: `python3 -I -B W/6584/scripts/delta_kinds.py "$H"` (mine; capture `evidence/item1a_kinds.txt`). It walks `git diff -U0 561c7cec8 ce5dbacc9` over the eight paths. For `.py`, each changed line's tokens come from `tokenize`; a STRING token counts as a docstring only when `ast` places it first in a module, class or function body; the script also compares each file's whole sequence of code tokens (comments and docstrings removed) at both revisions. For `.tsx`, a small lexer marks `//` and `/* … */` spans and treats string and template literals as code. It prints kinds, never text. `--numstat` read first: `7 3 1 14 1 6 2 10` lines, 44 in all, both sides.

| path | lines (same numbers both sides) | kind, old and new | whole code-token sequence equal |
|---|---|---|---|
| `packages/spine/api/console_api.py` | 154, 155, 1157, 1158, 1161 / 1029, 1030 | docstring 5, comment 2 | True (3812/3812 lines) |
| `packages/spine/console/holds.py` | 267, 284, 289 | comment 3 | True (366/366) |
| `packages/spine/tests/test_human_act_actor.py` | 167 | comment 1 | True (1106/1106) |
| `packages/spine/tests/test_overlay_release.py` | 615, 1188, 1914 / 242, 650-653, 792, 993, 994, 1160, 1161, 1347 | docstring 3, comment 11 | True (2241/2241) |
| `packages/spine/triage/handoff.py` | 891 | comment 1 | True (1632/1632) |
| `packages/spine/triage/release.py` | 32, 33, 34, 187 / 140, 269 | docstring 4, comment 2 | True (292/292) |
| `web/src/console/Holds.test.tsx` | 564 / 752 | string literal (code) 1, comment 1 | — (977/977) |
| `web/src/console/Holds.tsx` | 104, 107, 170, 178, 181, 183, 398, 482, 483, 497 | comment 10 | — (959/959) |

- Result line: `total head lines changed 44`; every `.py` path prints `code-token-seq-equal True`. 43 of the 44 lines lie wholly in a comment or docstring.
- The one code-kind line is `Holds.test.tsx:564`. Its structure, string bodies replaced by their lengths, reads `describe('<str len 60>', () => {` at `561c7cec8` and `describe('<str len 64>', () => {` at the head: only the first argument of `describe` changed (6575 check 3(c) found the same single token).
- **No selection reads that title.** `git grep -n -i -E 'testNamePattern|--testNamePattern| -t |grep=|\.snap|toMatchSnapshot|toMatchInlineSnapshot' ce5dbacc9 -- web/package.json web/vite.config.ts web/vitest.config.ts .github web/src/console` (walls excluded) → one hit, `.github/workflows/deploy-gate-a.yml:80`, a `docker build -t` tag, not a test filter (`rc 0`); `find T/web -name __snapshots__ -o -name '*.snap'` → nothing. No filter, snapshot key or test id names the title.
- **Does a re-worded line now describe a check differently from its code?** I read each head line against the code beside it, in my own words:
  - `release.py:140` (the setting's comment) and `handoff.py:891` (pass 1c's comment) state the age threshold, the setting's id and pass 1c's subject. They agree with `release.py:149`, `:152-181` and `handoff.py:909-919`. `handoff.py:891`'s sentence names only the staged-attempt exclusion; the seal exclusion (`:916`) is stated by the dated correction at `:901-904`, so the comment block as a whole is not wider than the code.
  - `release.py:32-34` and `:187` describe ruling 126's act for a texted card; the J6 widening is stated in the same docstrings (`:38-45`, `:195-198`). `console_api.py:154-155` (the router's list of human acts) names the route by its EM-1 origin; the route's own docstring (`:1154-1192`) states the J6 widening and every refusal. None of these is wider than the gate at `release.py:215-217`.
  - `release.py:269` sits inside the struck history of the young-card refusal; `console_api.py:1029-1030` inside the struck history of a confirm refusal string; `Holds.tsx:482-483` inside the struck history of a console sentence; `Holds.test.tsx:752` inside the history of a re-pinned expectation. Each describes a past wording, not a check.
  - `holds.py:267`, `:284`, `:289` and `Holds.tsx:170`, `:178`, `:181`, `:183` describe served fields; each matches `holds.py:342-366`. `Holds.tsx:104`, `:107`, `:398`, `:497` and the test lines describe DRAFT marks, a seated sentence set, a setting source and fixtures; each matches its site.
  - `test_overlay_release.py:1160-1161` say pass 1c takes a card "whose age exceeds" the minutes; the selector takes a card whose age is at least the minutes (`<=` at `handoff.py:911`). The difference is one boundary instant, in the direction of taking more; it would not lead a maker to weaken the check.
  - **None would lead the next maker to weaken a check, scope or refusal.** No finding.

### 1(b) What the cure removed or renamed, as inputs to checks

**(i) The 13 removed files** (X1b; `git -C "$H" diff --name-status 01cda318c 50be947fb` → 13 `D`, six under `evidence/doors/em1-texted-end-2026-10-01/` and seven under `evidence/makers/em1-texted-end-2026-10-01/`; `evidence/x1b_removed.txt`). These files were added by EM-1's commits and never existed on main.
- `git grep -n -E "evidence/(doors|makers)/em1-texted-end-2026-10-01"` over the whole tree, walls excluded: at `561c7cec8` the two READMEs (each line 1) and register 2202, 2220, 2221, 2231, 2274 (`rc 0`); at the head register 2202, 2220, 2221, 2231, 2274 and 3053 (`rc 0`). Every hit is register prose.
- `git grep -n -E "BYPASS-4802|DOOR-4801|PLAN-DOOR-4741|MAKER-4765|MAKER-4788|PLAN-INV-4728|em1-texted-end"` (walls excluded), files with hits: at the head only `exchange/CHECKER_CHANGES.md`, `exchange/DOCKET-2026-09-26.md`, `exchange/HANDOFF-2026-10-01-usage-limit-stop.md`, `exchange/PRESUMED_RULINGS.md`, `exchange/digests/cost-ledger-2026-10-11.md`, a prepared door report and `evidence/doors/mb1-receipt-door-2026-10-01/BYPASS-4819.md`. All are records. None is in `.github/`, `evals/`, `tools/`, `statespec/`, a test, `tools/stranger_sources.json` or the map.
- Readers of `evidence/doors|makers` paths in checks at the head (`git grep … -- .github evals tools statespec 'packages/**/tests/**' tools/stranger_sources.json ARCHITECTURE_MAP.md ':!evals/records'`, walls excluded, `rc 0`): `test_capability_ledger.py` names four other door reports and a planted path; `test_check_landing.py` writes fixture paths; `tools/door.py:598` is a comment. None names the removed folders. The capability ledger's evidence cells name none of them (the head's `exchange/CAPABILITY_LEDGER.md` is blob-equal to main's, `7fc935f90`).
- check_landing's digest check (check 4, `evals/check_landing.py:255` regex, `:726-764`) counts only whole `+<64-hex>  <path>` lines in the diff. My copy of that regex (`W/6584/scripts/digest_claims.py`) over `git diff --no-renames --text 7d9185ace <rev>`: `561c7cec8 rc 0 claims 0`, `ce5dbacc9 rc 0 claims 0`, `2a20100d9 rc 0 claims 0`. The removed files carried no claim that check 4 read, so their removal changes nothing it judges: it judged nothing before and nothing now (6575 check 6's `✓ 0 claim(s)`). Check 5 (person data) scanned them at `561c7cec8`; their text left with them.
- **Answer:** no check, test, census, digest list or workflow read any of the 13. Nothing now passes without judging that judged before.

**(ii) The renumbering PS-106 → PS-108.**
- The only code that parses PS ids is the engine's `tools/landing/checks.py:17` (`PS_ROW`), used at `:339-344` (catalogue row G10, `CATALOGUE_MAP.md:118`). Read at `92355cdb2`: it parses **main's** settings file at landing (`show(d, "HEAD", …)`) and refuses unless main's rows are exactly PS-1..PS-`through` contiguous, where `through` comes from the unit's manifest. It never reads the unit's rows.
- So the head's PS-108 with 106 and 107 absent cannot pass a check that should refuse: should the stack's manifest set `through = 107` while RP-1 (PS-106) or the web cure (PS-107) has not landed, main reads PS-1..105 and the check refuses. Nothing in the unit's own bytes is read by it. Whether the manifest declares it is the landing-prep step's, not this tree's.
- `git grep -n -E "PS-[0-9]|PS_ROW|PS-\\\\d|PS-\("` over `*.py *.ts *.tsx *.yml *.json *.sh` at the head (walls and `evals/records` excluded, `rc 0`): every hit is a comment or docstring (`holds.py:289`, `send.py:1810`, `test_ac10_crash_replay.py` 71, 82, 159, 489, `test_journey_4…:68`, `test_overlay_release.py` 1161, 1188, 1347, `handoff.py:891`, `release.py:140`, `worker.py` 206, 896, 965, `Holds.tsx` 183, 497). No test, census or verifier reads a PS id.
- `git grep -n -E "PROVISIONAL_SETTINGS|CHECKER_CHANGES"` over code at the head (same exclusions, `rc 0`): `apply_drafts.py:199` (an enactment script's docstring), `send.py:1812`, `:1834`, `test_appeals.py:832`, `test_overlay_release.py:2067`, `release.py:139`, all prose. No code reads either register.
- No stored or sealed label carries the setting's id: the only runtime reader is the constant `UNRENDERED_MINUTES` (item 5).

**(iii) The re-worded docstrings and the regenerated map row.**
- The capability ledger reads docstrings only for `integration`-class rows (`test_capability_ledger.py:687-708`). The ledger rows whose mechanisms name the changed modules are AC-4, R-S1.handoff-state (both name `release::confirm_handoff`) and R-S7b.store, classes `ac`, `refusal`, `refusal`: none is integration, so no changed docstring is read.
- `test_api.py:528-550` builds `app.openapi()` but asserts only the report route's and the SMS webhook's responses and two schemas; the attempt route's description (`console_api.py:1154-1192`) is not read.
- `test_console_panel_sentences.py` strikes comments before reading sentences (`:693-701`, `_COMMENTS` at `:790`) and reads ratification marks by `_MARK` (`:668-669`). Measured at both revisions of `Holds.tsx`: `marks 0 marks-on-changed-lines 0`, comment-struck length `19694` both. Holds.tsx is in `UNRULED_SURFACES` (`:200`).
- `test_human_act_actor.py:842` parses source by AST; comments are invisible to it and its blob is the cure's only change there (line 167, a comment).
- The map: the only changed row is `ARCHITECTURE_MAP.md:832` (`git diff -U0 561c7cec8 ce5dbacc9 -- ARCHITECTURE_MAP.md | grep '^@@' | cut -d' ' -f1-4` → `@@ -832 +832 @@`), the first line of `record_contact_attempt`'s docstring (`release.py:187`); the map regenerates to identical bytes at the head (6575 check 7).
- **Answer:** no check now passes on text that no longer says what it required.

### 1(c)-(j) The table

**Blob identity first** (`python3 -I -B W/6584/scripts/blobs.py "$H"`, mine; `evidence/blobs.tsv`; 9-hex blob ids at main / `2a20100d9` / `ef62f2a2f` / `561c7cec8` / head):
- **Byte-equal at all five:** the seven guards (`test_tenancy_guard.py` `5b264a098`, `test_pii.py` `63ee42fcd`, the fictional-register guard `d417fd1ba`, `test_suite_integrity.py` `43dc5e83f`, `test_stranger.py` `4a1bf7439`, `test_capability_ledger.py` `09e3baac4`, `test_archmap.py` `feadc8585`); the oracle and its tools (`evals/check_landing.py` `4f6e7c304`, `evals/run_evals.py` `0ee6f54f5`, the pins checker `6dcf45a51`, `evals/statespec_shards.py` `26c4e1e4b`, `tools/stranger.py` `99e3cb4d2`, `tools/archmap.py` `4baebae24`, the CI workflow `ai-code-gates.yml` `828ac163a`, `verifier/verify_libration_export.py` `cb01f8978`); the shared runtime (`pii.py` `f1fca34ef`, `paging.py` `42017308d`, `tenancy.py` `1b97189ce`, `console/ledger.py` `63c97ac85`, `intake/intake.py` `4d3b223a9`); `test_governed_handoff.py` `11fe6b04a`, `test_governed_handoff_races.py` `2cf9dbba4`, `test_console_holds.py` `c5205a85f`.
- **Equal at main, EM-1, READY and head** (J6's source sits on an older base): `api/app.py` `c99ec6456`, `worker.py` `6f4fd0da2`, `test_appeals.py` `73a5b1920`, `test_api.py` `d8b9d604c`, `appeal.py` `bc089f29f`, `exchange/CAPABILITY_LEDGER.md` `7fc935f90`.
- **Equal at EM-1, READY and head:** `store/fold.py` `d09c4cd4e`, `test_console_panel_sentences.py` `f036c224f`, `test_journey_1_member_reports.py` `bfe456dae`, `tools/stranger_sources.json` `b99df52b9`, `verifier/EXPORT_FORMAT.md` `4f5950d5b`; `escalation.py` `4e7b561f8` is equal at READY and head.
- **Changed this round:** `release.py`, `handoff.py`, `holds.py`, `console_api.py`, `test_overlay_release.py`, `test_human_act_actor.py`, `Holds.tsx`, `Holds.test.tsx`; each by comment, docstring or (once) a `describe` title only (1(a)); 6575 check 3 measured the six `.py` files AST-equal with docstrings stripped and `Holds.tsx` printer-equal.
- So every row below has the same code at the head as at `561c7cec8`, and 6499's line numbers are the head's (every file kept its line count). I re-located each site at the head (`grep -n`): `_UNDISCOVERED` `:847`, `_SMS_ONLY_ENGAGED` `:879`, `_UNRENDERED_ENGAGED` `:909`, `_APPEAL_ENGAGED` `:930`, `_isolated` `:1471`, `_nominate` `:1497`, `sweep` `:1504`, `n = SETTINGS["batch_limit"]` `:1589` (`20`, `:47`), pass 1c's loop `:1602`, 1d's `:1604`; `escalation.py` `_CARD_WAITING_BASES` `:114`, `HANDOFF_ATTEMPTS_PER_RUNG = 3` `:126`, `sweep_stale` `:144`, the arm's tenant predicate `:366`, `unconfirmed = cur.fetchall()` `:382`; routes `:1112`, `:1149`, export `:1605`; `BEAT_SECONDS = 30` (`worker.py:355`); `attemptable` `Holds.tsx:427`, `showsUnlockedJ6Words` `:438`; `read_holds` `holds.py:294`.

Legend: "=" equal; "new" absent before; "+" stronger; "−(grant)" weaker by exactly ruling 246's grant (`exchange/RULINGS_2026-10-11.md:49`); "n/a" the check cannot apply there. The READY column is "=" throughout because the code tokens are equal (6575 check 3, my 1(a)); a σ marked "6584" ran at these bytes.

| # | Check | Site at head | main `7d9185ace` | EM-1 `2a20100d9` | J6 `ef62f2a2f` | READY `561c7cec8` | head | vs main / EM-1 / READY |
|---|---|---|---|---|---|---|---|---|
| 1 | Pass 1 `_UNDISCOVERED` | `handoff.py:847`, loop `:1598` | present | present | present | present | equal | = / = / = |
| 2 | Pass 1b `_SMS_ONLY_ENGAGED` (every report `member_sms`) | `:879`, loop `:1600` | present | present | present | present | equal | = / = / = |
| 3 | Pass 1c `_UNRENDERED_ENGAGED` (`engaged`; a `member_web` report; no staged contact attempt, no member-surface seal; age ≥ N by `clock_timestamp()`; no episode) | `:909-919`, loop `:1602` | absent | absent | present | present | equal | new, + / new, + / = (6575's 1c sabotage red; 6499 σ-h, σ-i red) |
| 4 | Pass 1d `_APPEAL_ENGAGED` | `:930-938`, loop `:1604` | present | present | n/a | present | equal | = / = / = (6575's 1d sabotage red) |
| 5 | `_nominate` after `assert_session_tenant`; `_isolated(label="card_id", classify=False)` per card | `:1497-1501`, `:1471-1494` | 3 card loops | 3 | 3 | 4 | 4 | = shape |
| 6 | Batch `LIMIT n`, `n = 20` | `:47`, `:1589` | per pass | per pass | per pass | per pass | per pass, 1c its own | = |
| 7 | `UNRENDERED_MINUTES = 2` (PS-108 at head; PS-106 at READY) | `release.py:149`; read `:181`, `:275`, `handoff.py:1602`, `holds.py:291` | absent | absent | present | present | equal value | new; the id is prose only (1(b)(ii)) |
| 8 | Discovery's tenant scoping (`assert_session_tenant`; each selector `c.tenant_id=%s` plus join legs) | `:1591`, `:1500`, `:910` | present | present | present | present | equal | = (1c's own predicate unwitnessed; item 3) |
| 9 | `sweep`'s failure accounting | `:1471-1494` | 1, 1b, 1d | same | 1, 1b, 1c | 1, 1b, 1c, 1d | same | = |
| 10 | `sms_only` (≥ 1 report, every report `member_sms`) | `release.py:121-136` | absent | present | present | present | equal | = / = / = (σ-o 6584 red) |
| 11 | `web_unrendered` (a `member_web` report; no member-surface attempt or seal; `(opens, open_now)` by `clock_timestamp()`) | `release.py:152-182` | absent | absent | present | present | equal | new (σ-v 6584 red; 6488 σ-a, σ-c1, σ-c2) |
| 12 | `record_contact_attempt`'s card-class gate | `release.py:215-252` | act absent | `sms_only` | `sms_only` or open `web_unrendered` | same | same | −(grant) vs EM-1 (item 2); = vs READY (σ-b2 6584 red) |
| 13 | its other teeth: visible actor and reason, `assert_session_tenant`, tenant `FOR UPDATE` lock, `LookupError`, live hold only, CAS from `engaged`, human `_actor` | `:199-214`, `:253-258`, `:276-292` | absent | present | present | present | equal | = / = / = (σ-p, σ-u 6584 red) |
| 14 | young web card refused with its opening moment, after the live-hold check | `:259-275` | absent | absent | present | present | equal | new, + (6499 σ-j red) |
| 15 | `confirm_handoff` CAS `contact_attempted → handoff_confirmed` | `release.py:54-110` (CAS `:72-76`) | present | present | present | present | equal | = / = / = (σ-q 6584 red) |
| 16 | Route `console_contact_attempted`: `require_operator`; `HandoffIn`; visible-reason and person-data 422 before `_conn()`; 404 flat; 409 | `console_api.py:1149-1219` (belts `:1195-1205`, `_conn()` `:1207`) | absent | present | present | present | equal | = / = / = |
| 17 | Route `console_handoff_confirmed` | `:1112-1147` | present | present | present | present | equal | = |
| 18 | Escalation's existing arms (approval, waiting card with `_CARD_WAITING_BASES`, ack, routed) | `escalation.py:144-345`, `:114` | present | equal to main (`23865b1ac`) | present | present | equal | = |
| 19 | J6's `handoff_unconfirmed` arm (claimed `manual_required` episode, live hold, from the claim or the latest of the first 3 recorded human attempts after it, 2 min, one task per attempt count) | `escalation.py:346-397`; tenant predicate `:366`; constants `:125-126` | absent | absent | present | present | equal | new, + (σ-d 6584 red; 6499 σ-k; 6488 σ-own1); `:366` unwitnessed (item 3) |
| 20 | Fold refusal of an actor-less human act | `store/fold.py` `d09c4cd4e` | absent for this literal | present | (older base) | present | equal blob | = / = / = |
| 21 | Holds read: `sms_only`, `attempt_open`, `rendered_after_attempt`, `unrendered_web`, `unrendered_minutes` | `holds.py:265-291`, `:342-366` | absent | `sms_only` | present | present | equal | new read-only booleans (6499 σ-l; 6488 σ-own2) |
| 22 | Console attempt control | `Holds.tsx:427` | absent | `smsOnly &&` | `attemptable &&` | same | same | −(grant), only where the server's `attempt_open` says the act is open (6488 σ-g) |
| 23 | DRAFT mark over J6's unseated console sentences | `Holds.tsx:438-439` | absent | absent | present | present | equal | new, + (6499 σ-n) |
| 24 | W-J6-1, W-J6-4..17 and the unnumbered J6 tests | `test_overlay_release.py:1186-2240` | absent | absent | present | present | code equal | new |
| 25 | EM-1's witnesses in the same file | `:278-1185` | absent | present | n/a | present | code equal | = teeth (assert counts 346/346, 6575 check 3(d)) |
| 26 | `test_governed_handoff` (91), `_races` (57), `test_appeals`' pass-1d witness | blobs above | present | present | — | present | equal blobs | = (green at head, 6575 check 13) |
| 27 | `Holds.test.tsx` J6-H1..H13 | `Holds.test.tsx` J6 block | absent | absent | present | present | one title token changed, no selection reads it | new |
| 28 | Person data: `test_pii`, `test_fictional_register`, check_landing check 5 | blobs above | present | present | present | present | equal; exemption covers 0 added lines | = |
| 29 | `test_tenancy_guard` tooth two (per statement) | `test_tenancy_guard.py:199-266`, `:603-639` | present | present | present | present | equal | = (its per-statement bound: item 3) |
| 30 | `test_suite_integrity`, the stranger contract, the capability ledger | blobs above | present | present | present | present | equal | = (item 6) |
| 31 | Register append-only | `evals/check_landing.py:199` (2 standing paths); engine `merge.py:43` at landing | present | same | same | same | same | = (1(i) below) |
| 32 | Statespec partition and CI's per-shard cap | `run_evals.py:267`, `:279-280` | present | present | present | present | equal | = (fails closed; A3 below) |
| 33 | Gates, verifier, census, export | `run_evals.py`, `verifier/` (equal) | — | — | — | — | no gate row or verifier code reads the new literals | = |
| 34 | Sealed set and pins | `evals/check_pins.py` (equal) | ✓ | ✓ | ✓ | ✓ | ✓ (6575 check 6) | = |

**Answers to 1(c)-(j).**
- **(c) Discovery** (rows 1-9). Pass 1c is its own nomination with its own `LIMIT` and tenant predicate, through the same `_nominate`/`_isolated` path as 1b, so one bad card is counted and the beat goes on. Its threshold is a parameter (`:1602`) compared with the database clock (`:911`). No other pass's code changed (blobs; code tokens equal to READY).
- **(d) The gate** (rows 10-15). *Who:* any signed-in operator seat of the process's campus, claimant or not (EM-1's rule; 6499 measured a second seat 200 on claimed web and texted cards). *Which cards:* item 2. *Which states:* `engaged` or `contact_attempted` (`:253-258`). *How often:* every call seals one recorded attempt; only the first moves the overlay (`:276-292`). *Which tenant:* the tenant-scoped `FOR UPDATE` lock, else `LookupError` → flat 404.
- **(e) The routes** (rows 16-17). The visible-reason and person-data belts run before `_conn()` (`console_api.py:1195-1207`); `actor_ref` is the session's `operator.handle`, never the body. The export route (`:1605`) is unchanged code (J6 changed no code in `console_api.py`, 6499 item 1; this round changed only its docstrings and comments, 1(a)).
- **(f) The escalation** (rows 18-19). J6's arm only adds a task kind; the existing arms' code is equal (`escalation.py` code-equal to READY; READY's additions only, 6499 `codediff-sweep_stale.txt`). The arm counts only `variant = 'human_recorded'` attempts (`:363`), so a render does not reset it (6499 σ-k red); a recorded attempt restarts it at most three times per claim (`LIMIT %s` with `:126`).
- **(g) What the console shows** (rows 21-23). `attempt_open` (`holds.py:364`) is the same read the act refuses on, minus the live-hold state, which the overlay row shows. After a human's attempt the card reads `contact_attempted` and stays held until a named human confirms. I found no state that shows "handled" or no obligation for a card that still needs a human (6499 item 1(f); my probe 4(e)).
- **(h) The witnesses as checks** (rows 24-27). No assertion, assertion message or test name changed this round: every changed `.py` test line is a comment or docstring (1(a)); 6575 check 3(d) counts assert / `expect(` equal (346/0, 50/0, 2/138). The `describe` title at `Holds.test.tsx:564` is read by no filter, snapshot or id (1(a)).
- **(i) The guards over the new bytes** (rows 28-32):
  - *Person data.* The one exemption row is `_COMMIT_TRAILER = {("evidence/", b"noreply@anthropic.com")}` (`test_fictional_register.py:221`). Over `git diff --no-renames --text 7d9185ace ce5dbacc9`, read in Python: `git diff rc 0 added lines 3869 holding the exemption's bytes: under evidence/ 0 anywhere 0`. It covers no added line.
  - *Tenancy.* `test_tenancy_guard`'s blob is unchanged; it judges per statement and passes a statement holding any tenant parameter or join leg (6499 1(h)); J6's new statements each carry a tenant parameter (code equal to READY). That per-statement bound is why two J6 tenant predicates are unwitnessed (item 3).
  - *Append-only.* check_landing check 2 guards `fix_plan.md` and `session/HANDOFF_LOG.md` only (6575 check 6). On main nothing refuses a non-append edit to the register or the settings file before landing; at landing the engine's `register_append` (`tools/landing/merge.py:43`, read at `92355cdb2`) refuses unless main's register is a byte prefix of the unit's. Main's bytes are a byte prefix of the head's for both files (6575 check 4(a)), and X2b's 25 register and 4 settings edits touch only lines this unit itself adds (6575 check 2(g)). **Class:** main's state, unchanged by this stack; no check is weakened, because no landed line is edited.
  - *The partition* (`python3 -I -B W/6584/scripts/shards.py T`, a copy of 6499's, which imports `statespec_shards` from T's `evals/`; `evidence/shards-head.txt`): `discover 159 check_complete []`; shard 3 has 27 modules and holds `test_overlay_release`, `test_governed_handoff_races` and `test_api`. With 6575's Linux 3.12 time for `test_overlay_release` (`Ran 33 tests in 1261.673s`) and its macOS time for `_races` (`451.511s`; no Linux time exists), two modules already take 1,713 s of CI's 1,800 s per-command timeout (`run_evals.py:267`), leaving 87 s for 25 modules. A timeout prints `✗ TIMEOUT` and sets `ok = False` (`:279-280`). **Class:** a risk to the gate's availability that fails closed, never a bypass (6499 A3, left).
- **(j) Gates, verifier, census, export** (row 33). The oracle and verifier blobs are equal at all five commits, so no `GATES`/`GATE_CHECKS` row or verifier code can read the new acts. The new transitions are sealed: the web attempt stages `redirect.contact_attempted{variant: human_recorded, by, reason}` with a human `_actor` (`release.py:281-292`); the discovery is the governed handoff's recorded episode; the escalation stages `report.stale_escalated` with `episode_id` and `cadence_from` (`escalation.py:383-394`); the confirmation is main's sealed act. W-J6-1's last leg has the stranger verify the export (6575 check 12(a), `ok` on both interpreters). No gate or verifier must change, so none lacks a ruling-64 entry.

## Item 2 — no check that main or EM-1 makes escapes the head

**What my runs add.** 6575 ran EM-1's witnesses, `test_governed_handoff` (91) and `_races` (57) green at this head (6575 check 13). My own baseline, before any mutation, ran in S unmutated (`python3 -I -B W/6584/scripts/sigma.py baseline …`, worker 6584, Python 3.14.3) over W-J6-9, EM-1's W-I1, W-B1 and W-T1, main's wrong-state test, W-J6-11, the whole `test_human_act_actor`, the claimed-silence test and W-J6-14: `Ran 18 tests in 383.014s` / `OK` (23:36:43Z-23:43:07Z; `evidence/sigma-summary.txt`). It is the green half of every σ in item 3.

**The composition, from the SQL, not from the comment** (`handoff.py:847-938`):
- 1c ∧ 1d is empty: 1c needs `EXISTS(… r.source_channel='member_web')` (`:912-913`), 1d needs `NOT EXISTS(SELECT 1 FROM spine.reports r …)` with no channel filter (`:932-933`). The comment at `:926-927` holds.
- 1b ∧ 1c is empty (every report SMS against a web report); 1 ∧ 1c is empty (`contact_attempted` against `engaged`); 1b ∧ 1d is empty (1b needs a report).
- Cards that should meet one pass: a web card in an appeal holds a web report, so 1d cannot take it; 1c takes it once old and never rendered, and if it rendered it is `contact_attempted` and pass 1 takes it. A card with an SMS and a web report: 1b refuses it (`:883-884`), 1c takes it once old (at EM-1 no pass did: stronger). A card sealed before the render marker (seal staged, still `engaged`): taken by no pass at main, EM-1 or head (W-J6-6; 6499 σ-i red). A card whose reports all came from another channel: taken by no pass at any of the three (W-J6-9, green in my baseline). Equal.
- **No product path puts a second report on a card, re-measured at the head.** `git grep -n -i -E "INSERT INTO spine\.reports|UPDATE spine\.reports|INTO spine\.reports" ce5dbacc9 -- . ':!**/tests/**' ':!evals/records'` (walls excluded, `rc 0`) names in code only `intake/intake.py:163` and `store/envelope.py:64`, plus six fixture inserts in `db/apply_harness.py` (the migration-apply harness) and a comment in migration `0019`; the rest are record files. Intake inserts a new card (`:147-151`) and its one report (`:162-163`) in one transaction (`:145`); `envelope.py:64` blanks content only. So a mixed card exists today only by direct database fixture.

**The gate in `record_contact_attempt`: card classes.** Every row also requires the card in the session's campus, overlay `engaged` or `contact_attempted`, a visible actor and reason, and at the route an operator seat and the person-data belt. Ruling 246 is at `exchange/RULINGS_2026-10-11.md:49`, the hand's recorded reading at `:51`; cited, not quoted.

| card class | main | `2a20100d9` | head | grant |
|---|---|---|---|---|
| every report `member_sms` (≥ 1) | no (act absent) | yes | yes (unchanged; σ-o shows the "≥ 1" clause witnessed) | ruling 126, EM-1's doored grant |
| a `member_web` report, page never confirmed, card ≥ 2 min by the database clock | no | no | **yes (added)** | ruling 246's own class |
| the same, card < 2 min | no | no | no (409 with the opening moment, `release.py:263-275`; 6499 σ-j) | not granted |
| `member_sms` + `member_web`, never confirmed, ≥ 2 min | no | no | **yes (added)** | inside on my reading (below); fixture-only today |
| `member_web` + another channel, never confirmed, ≥ 2 min | no | no | **yes (added)** | inside on my reading; fixture-only today |
| a web card whose page confirmed, or sealed before the marker | no | no | no (W-J6-6; 6499 probe 409; my probe item 4(a)) | not granted |
| a web card a human attempted, then the page confirmed | no | no | no (W-J6-5) | not granted |
| a web card moved by a human's attempt, no render since | no | no | yes, another sealed attempt, no second move (σ-v shows this witnessed by W-J6-11) | as on a texted card, the ruling's measure |
| a web card old enough but not yet discovered by any beat | no | no | yes (my probe item 4(a); then pass 1 takes it as a manual obligation, W-J6-10) | inside on my reading (below) |
| no report, or only non-web, non-SMS reports | no | no | no (σ-b2 red at W-J6-9 and W-I1's report-less legs) | not granted |
| a texted card a human already confirmed | no | no (state) | no (my probe item 4(a)) | not granted |
| another campus's card | no | no (404 flat) | no (6499 probe 404; my probe item 4(a)) | not granted |

Every added class holds a `member_web` report whose page never confirmed, on a card past the database clock's N. No other class was added.

**My reading of the mixed classes (6499 A1, 6488 A1).** The ruling's subject is a card raised in distress through the web for which the page sent no render confirmation; its reason is that nobody is told of such a card, no timer runs for it, and nothing lawful can end it. A card holding such a web report plus an SMS or e-mail report is in exactly that state at EM-1: pass 1b refuses it as not wholly texted, no pass takes it, and its other report can never be rendered the guidance (the member surface's confirmation answers 409 for a non-web report, 6499 item 2). So I read both mixed classes as inside the grant. The only words that could make them wider are whether "web distress card" means a card whose every report came by web; that is the founder's to settle, and I class it for root as 6499 did. The narrowing, if he wants it, is one `NOT EXISTS(… source_channel <> 'member_web')` clause in each twin (`release.py:174-175`, `handoff.py:912-913`). Today no product path makes a mixed card (above). **Not a gained bypass.**

**My reading of the undiscovered class (new here).** The option the founder took places the act after the added sweep pass has discovered the card and sent its page, while the ruling's heading states the condition as the card's age past the provisional clock, and the option says the act then applies to it in the same way as to a card whose reports came by text; EM-1's act on a texted card has never required pass 1b to have run. The code opens the act on age alone (`release.py:172`). If a human records an attempt before any beat, the card moves to `contact_attempted` and pass 1 takes it as a manual obligation (W-J6-10, the ceiling the maker named), so the obligation and its page are not lost (my probe item 4(a)). I read the class as inside the grant, on the heading's words and the texted measure; nothing here turns on words only the founder can settle, so I raise no advisory.

## Item 3 — the witnesses can fail: executed

**Method.** `W/6584/scripts/sigma.py` is a re-pointed copy of door 6499's driver (W/6499/scripts/sigma.py) with my own table; I answer for it. For each σ, in S only: (1) assert `git -C S status --porcelain --untracked-files=no` prints nothing; (2) replace exactly one occurrence with Python (count asserted `== 1`; temp file then `os.replace`), recording sha256 before and after; (3) run only the named tests, `SPINE_TEST_WORKER=6584 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=S /opt/homebrew/bin/python3 -P -m unittest -v <dotted names>`, cwd S, Python 3.14.3; (4) log to `evidence/sigma-<id>.log`; (5) `git -C S checkout -- <file>`, re-hash, re-read the porcelain. One background process ran the baseline then the seven σ in order (`nohup python3 -I -B W/6584/scripts/sigma.py baseline b2 d p o q u v`, 23:36:42Z-23:51:15Z, `== done 2026-10-27T23:51:15Z`). Every row of `evidence/sigma-summary.txt` reads `restored_equal=True` and an empty porcelain list. Card ids below are replaced with `<card-uuid>`.

**My five own σ are new.** The mutations the earlier units ran are 6488's σ-a, σ-b1, σ-b2, σ-c1, σ-c2, σ-d, σ-e1, σ-e2, σ-f, σ-g, σ-own1 and σ-own2, 6499's σ-b2, σ-d and σ-h to σ-n, and door 5041's sabotages 1c and 1d in 6494, 6568 and 6575 (`grep -o -E "sabotage[- ]1[cd]|σ-[a-z0-9]+"` over W/6494 and W/6568 FINAL.md prints only the two sabotages; 6488's and 6499's tables read whole). None of them touches the clauses σ-p, σ-o, σ-q, σ-u or σ-v change.

**Every red below is the targeted check, not a setup failure.** Each is a `FAIL` at the witness's own assertion line; `grep -c '^ERROR'` over every σ log gives `0`; each test was green in the unmutated baseline run in the same tree minutes earlier (item 2).

| σ | mutation | target at head | expected red | observed first failure (verbatim) | witness worked |
|---|---|---|---|---|---|
| σ-b2 (anchor, 6488/6499) | the act accepts ANY card (`if not texted and web is None:` → `if False:`) | `release.py:217` | W-J6-9; EM-1's W-I1 | W-J6-9 at `test_overlay_release.py:1834`: `AssertionError: 200 != 409 : report-less: {"card_id":"<card-uuid>","overlay":"contact_attempted","by":"dean-rivera"}`; W-I1 at `:945`: `AssertionError: 200 != 409 : c report-less`. `Ran 2 tests in 42.178s` / `FAILED (failures=2)` | yes; equal to 6499's (same lines, same messages) |
| σ-d (anchor, 6488/6499) | J6's escalation arm removed (`unconfirmed = cur.fetchall()` → `… and []`) | `escalation.py:382` | claimed-silence test; W-J6-14 | `:1488`: `AssertionError: Lists differ: [] != ['handoff_unconfirmed']`; W-J6-14 at `:2047`: the same. `Ran 2 tests in 266.760s` / `FAILED (failures=2)` | yes; equal to 6499's |
| σ-p (own; EM-1) | the act's nameless-actor refusal removed (`if not has_visible_character(actor_ref):` above the attempt's message → `if False:`) | `release.py:199` | W-B1 leg B1 | `:1143`: `AssertionError: ValueError not raised`. `Ran 1 test in 33.794s` / `FAILED (failures=1)` | yes |
| σ-o (own; EM-1) | `sms_only`'s "at least one report" clause dropped (`SELECT EXISTS(… reports …)` → `SELECT TRUE`), so a report-less card reads as wholly texted | `release.py:130-131` | W-I1's report-less leg | `:945`: `AssertionError: 200 != 409 : c report-less`. `Ran 1 test in 21.923s` / `FAILED (failures=1)` | yes |
| σ-q (own; main's check, EM-1's witness) | `confirm_handoff`'s state CAS widened (`AND overlay = 'contact_attempted'` → `AND overlay IN ('engaged', 'contact_attempted')`), so a card nobody attempted can be confirmed | `release.py:75` | main's wrong-state test; W-T1 leg L2 | main's `test_the_handoff_refuses_every_WRONG_state_with_the_state_NAMED` at `:106`: `AssertionError: ValueError not raised`; W-T1 at `:790`: `AssertionError: 200 != 409 : {"card_id":"<card-uuid>","overlay":"handoff_confirmed","by":"dean-rivera"}`. `Ran 2 tests in 52.122s` / `FAILED (failures=2)` | yes (and no database guard stood behind the CAS: the engaged card reached `handoff_confirmed`) |
| σ-u (own; EM-1) | the attempt's human actor declaration dropped from its staged payload (`"_actor": {"type": "human", "ref": actor_ref}` removed from the attempt's insert only, not from `confirm_handoff`'s) | `release.py:291-292` | `test_human_act_actor`'s census | `test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED` at `test_human_act_actor.py:856`: `AssertionError: {'appeal.py': 2, 'assign/store.py': 5, 'int[381 chars]': 2} != {'intake/intake.py': 1, 'intake/damper.py':[381 chars]': 2}`. `Ran 10 tests in 29.019s` / `FAILED (failures=1)` | yes (the census, a source reading, caught it; no behaviour test was named for this σ) |
| σ-v (own; J6) | `web_unrendered`'s surface restriction dropped (`AND s.payload->>'surface' = 'member_web'` removed), so a human's own attempt closes the card to every later attempt | `release.py:179-180` | W-J6-11 (a second attempt on a web card) | `:1933`: `AssertionError: 409 != 200 : Fictional: second call-back from the desk; voicemail left.` `Ran 1 test in 34.284s` / `FAILED (failures=1)` | yes |

**σ-m's and σ-e2's gap (6499 A2, 6488 A2), measured at this head, not re-mutated.** I did not re-run either mutation. I measured the consequence on the role the tests run as, which bypasses row security (`P 6-role-bypassrls True`; `P 4e2-role ('postgres', True, True)`). Pass 1c at this head does not nominate another campus's card: campus A's beat `[(True, False, 0)]`, no failure, no episode on B's card, and B's own beat takes it (control). J6's escalation arm at this head opens no task for another campus's claimed, silent episode: A's sweep `'handoff_tasks': 0`, B's own sweep `1` (control). Both predicates hold, and each probe judged something (its control acted). No witness pins either: `test_tenancy_guard`'s and the J6 tests' blobs and code are those under which 6499's σ-m and 6488's σ-e2 stayed green (blobs, item 1), so a later edit dropping either would pass every check (A2). 6499's σ-m consequence (with the predicate gone, B's cards take A's batch slots and are refused only by a database CHECK) stands as its measurement; I did not repeat it.

## Item 4 — routes the change opens, measured on my own database

**Command.** `python3 -I -B W/6584/scripts/probes.py test_probe6584.Probe6584 test_probe6584.Probe6584Tenancy1c test_probe6584.Probe6584Own` runs `SPINE_TEST_WORKER=6584 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=T:W/6584/probes /opt/homebrew/bin/python3 -P -m unittest -v …`, cwd T (the clean head). Result: `probes exit 0 2026-10-27T23:51:31Z 2026-10-27T23:56:37Z`, `Ran 8 tests in 303.067s` / `OK` (`evidence/probes-item4.log`).
- The module ran from `W/6584/probes/` and was then moved, bytes unchanged (sha256 prefix checked before and after), to `evidence/probes/test_probe6584.py`. It is a re-pointed copy of door 6499's `evidence/probes/test_probe6499.py` (class and fixture names changed from 6499 to 6584), plus my own class `Probe6584Own` (p7). I answer for all of it. It reuses the repository's fixtures and route helpers by reference and binds no repository TestCase class at module level; it asserts only fixture preconditions and prints every result as a `P` line.
- Every route call goes through the real app, as the fictional seat `dean-rivera` (or `fictional-second-seat`) on a fixture campus, or with no session. `staged` counts `redirect.contact_attempted` rows for that card in every campus. Bodies are cut at 160 characters; card ids are replaced.

**(a) Beyond the grants** (verbatim `P` lines; the first eleven re-drive 6499's matrix at these bytes):
- no session: `P 4a-unauthenticated-old-web status 401 staged_attempts_any_campus 0 body {"detail":"this seat has no witnessed session — an operator must sign in. …`
- another campus's real old web card from campus one's seat: `P 4a-other-campus-old-web status 404 staged_attempts_any_campus 0 …`; its holds read `P 4a-holds-other-campus 404`; a card nobody holds: `P 4a-no-such-card status 404 …` (the same flat body).
- before `UNRENDERED_MINUTES`: `P 4a-young-web status 409 staged_attempts_any_campus 0 …`; the young mixed card `P 4a-mixed-sms-web-YOUNG status 409 staged_attempts_any_campus 0 …`.
- a web card whose page did confirm (`P 4a-render-call 200 {"sealed":true,"already_sealed":false}`), aged: `P 4a-rendered-then-attempt status 409 staged_attempts_any_campus 1 …` (the 1 is the render's own staged row; no human row was added).
- only a `campus_email` report, aged: `P 4a-campus_email-only-old status 409 staged_attempts_any_campus 0 …`.
- the mixed classes, aged: `P 4a-mixed-sms-web-old status 200 staged_attempts_any_campus 1 body {"card_id":"<card-uuid>","overlay":"contact_attempted","by":"dean-rivera"}`; `P 4a-web-plus-campus_email-old status 200 staged_attempts_any_campus 1 …` (A1).
- a non-claimant seat of the same campus on cards `dean-rivera` claimed (`P 4a-nc-owners ['dean-rivera', 'dean-rivera']`): web `P 4a-nc-web-claimed-by-other-second-seat status 200 … "by":"fictional-second-seat"}`; texted `P 4a-nc-texted-claimed-by-other-second-seat status 200 …`; `P 4a-nc-sealed-by ['fictional-second-seat', 'fictional-second-seat']`. Equal to EM-1's texted rule; sealed in the acting human's own name.
- **My own legs (p7), not probed by 6488 or 6499:**
  - a texted card a human already confirmed: `P 4a-own-texted-first-attempt status 200 …`, `P 4a-own-texted-confirm 200 {"card_id":"<card-uuid>","overlay":"handoff_confirmed","by":"dean-rivera"}`, then `P 4a-own-attempt-after-confirm status 409 staged_attempts_any_campus 1 body {"detail":"the overlay is 'handoff_confirmed'; a contact attempt can be recorded only while the emergency hold is live (engaged or contact_attempted)"}`; `P 4a-own-overlay-after handoff_confirmed`. No second row was staged.
  - an old never-rendered web card before any beat: `P 4a-own-prebeat-episode None`; `P 4a-own-prebeat-attempt status 200 staged_attempts_any_campus 1 …`; then one beat: `P 4a-own-prebeat-beat-errors {}`, `P 4a-own-prebeat-episode-after-beat {'phase': 'manual_required', 'manual_reason': 'no_compatible_predecessor', 'origin_basis': 'discovery_only', 'page_status': 'unconfigured_contact'}`, `P 4a-own-prebeat-overlay contact_attempted`. The attempt did not erase the obligation: pass 1 took the card as a manual episode (this fixture campus has no on-call row, so the page status reads unconfigured, as in 4(e)).
- **"A card with a contact the member supplied":** the only member-surface contact the code knows is the render's own staged attempt (6499 item 4(a)), and it closes the act (the rendered row above; 6499 σ-i; 6488 σ-a; my σ-v shows the surface restriction is what keeps a human's own attempt from closing it).
- **A seat whose session expires mid-request:** not driven (Could not verify).
- **Class:** every refusal main and EM-1 make is still made; the 200s are item 2's added classes. Equal to main and EM-1 outside the grant. No supported defect.

**(b) Retry and idempotency** (6499's p2 at these bytes: an old never-rendered web card taken by one beat and claimed, then four identical attempt requests):
- each `status 200`; `P 4b-staged-attempts 4 same-by-and-reason True`; `P 4b-overlay-after-retry contact_attempted`;
- `P 4b-cadence-from-is-3rd-staged True not-4th True`: the arm's restart is the third staged call's, not the fourth's (the probe's SQL re-states the arm's second LATERAL, `escalation.py:359-365`);
- `handoff-confirmed` twice: `P 4b-confirm-first 200 …"overlay":"handoff_confirmed",…`, `P 4b-confirm-retry 409 {"detail":"the overlay is 'handoff_confirmed', not 'contact_attempted' — a handoff can be confirmed only after a contact…`, `P 4b-staged-confirmations 1`.
- **Against EM-1:** the act and route are code-equal to `2a20100d9` apart from the card-class gate (item 1 rows 13, 16), so the second sealed act on a retry is EM-1's (BASE), the class root's finding of 2026-10-25T23:30Z names. J6's increment: the same path serves the web class, and a duplicate also restarts the claimed owner's two minutes, at most three times per claim (σ-own1, 6488). `handoff-confirmed` stages no second act and makes no second move. **Class:** an instance of the named class with a bounded increment (A4).

**(c) Races.** The act (`release.py:209-211`), the render route and the guard's insert serialize on the card row. The race 6488 left open, driven deterministically (6499's p3 at these bytes: `handoff._nominate` wrapped with `mock.patch.object`; when pass 1c's nomination returned the card, the wrapper fired the real render route on its own connection, committed, before `_discover` ran):
- `P 4c-render-fired-between [(200, '{"sealed":true,"already_sealed":false}')]`, `P 4c-beat-errors {}`;
- `P 4c-overlay contact_attempted`; `P 4c-episode {'phase': 'waiting_proof', 'manual_reason': None, 'origin_basis': 'callback_stage', 'predecessor': None}`, not the manual reason; `P 4c-staged ['redirect.deflection_sealed:member_web', 'redirect.contact_attempted:member_web', 'redirect.handoff_progress']`;
- a human's attempt afterwards: `P 4c-attempt-after-race status 409 …`.
- The comment's ceiling at `handoff.py:905-908` holds as measured: the card took the rendered path and the act stayed closed. **Class:** equal to pass 1b's ceiling; no defect. A render inside the guard's own locked read is not separately driven.

**(d) A flood.** Pass 1c takes at most `batch_limit` = 20 cards per beat, oldest first (`handoff.py:47`, `:1589`, `:919`); W-J6-7 holds the next-beat carry (6488 σ-f). `BEAT_SECONDS = 30` (`worker.py:355`). So in one burst the K-th card past the clock is discovered at most ⌈K/20⌉ − 1 beats after the first beat that follows its clock (K = 100: four more beats, about two minutes). A sustained rate above 20 per beat grows a backlog, as pass 1b's does at EM-1. Pages are not coalesced: pass 5's `_UNPAGED` (`handoff.py:1000-1001`) carries no `LIMIT` and its loop (`:1627`) pages each episode. I found no vision line or ruling that bounds pass 1c's delay (not searched exhaustively). **Class:** equal in shape to pass 1b; no supported defect.

**(e) No on-call contact configured** (6499's p5 at these bytes, a fresh campus with `P 4e-oncall-rows 0`): `P 4e-episode {'phase': 'manual_required', 'manual_reason': 'no_compatible_predecessor', 'page_status': 'unconfigured_contact'}`; `P 4e-pages 0`; `P 4e-list 200 [(True, 'manual_required', 'unconfigured_contact', 'unassigned')]`; `P 4e-holds {'overlay': 'engaged', 'attempt_open': True, 'unrendered_web': True}`. The card reaches every operator's list, nothing is fabricated, and the act is open. The branch is pass 5's shared code; no J6 test pins it for pass 1c (A5). **Class:** equal to pass 1b's behaviour.

**Tenancy consequences at this head (item 3's gap):**
- pass 1c (`Probe6584Tenancy1c`): `P 6-role-bypassrls True`; campus A's beat: `P 6-A-pass1c-nominations(home?, B-card-in-rows?, n) [(True, False, 0)]`, `P 6-A-handoff-discovered 0 failures []`, `P 6-B-card-episodes-any-campus 0`; control, campus B's own beat: `P 6-B-own-beat-episode` with phase `manual_required` and reason `no_compatible_predecessor` (the verbatim line separates the two by one space).
- J6's escalation arm (6499's p4): `P 4e2-role ('postgres', True, True)`; `P 4e2-B-episodes-visible-from-home-guc 1`; campus A's `sweep_stale`: `P 4e2-sweep-A {… 'handoff_tasks': 0}`, `P 4e2-B-tasks-after-A []`; control, campus B's own: `P 4e2-sweep-B-control {… 'handoff_tasks': 1}`, `P 4e2-B-tasks-after-B 1`.

## Item 5 — the version and the clock, as checks

- **Readers of `UNRENDERED_MINUTES`** (code equal to READY, where 6499 listed them with `git grep -n -i unrendered_minutes`): `release.py:149` (definition), `:181` (the read's parameter), `:275` (the refusal sentence); `handoff.py:33` (import), `:1602` (parameter); `holds.py:102` (import), `:291` (served value); `Holds.tsx` renders the served value. No reader seals it, stores it with an episode or attempt, or compares a stored value with the current one. A discovered card leaves pass 1c by its episode; an attempted card has moved overlay. So a later change of the setting re-classes nothing already discovered or attempted; it only moves the open moment the act computes on each call for a card nobody has yet attempted (6499 item 5's reading, which I share; the escalation is the back-up).
- **The renumbering changes no stored or sealed label:** no payload, column or seal carries the id (1(b)(ii)); the four settings lines and twenty id sites are prose.
- **Clocks: every comparison uses the database's.** `web_unrendered` compares `c.created_at + N` with `clock_timestamp()` (`release.py:170-172`); pass 1c compares `c.created_at` with `clock_timestamp()-N` (`handoff.py:911`); the escalation arm compares `now()` with staged `created_at` (`escalation.py:368-369`). `created_at` is the database's default on both product inserts (6499 item 5: `0003_cards_and_tuple.sql:64`; `intake.py:148` omits it). The process clock enters no comparison, so a process-to-database skew cannot open or close the gate early. `now()` (transaction start) against `clock_timestamp()` differs only within one transaction.

## Item 6 — the stranger contract as a check

- **Enumerated** (`python3 -I -B W/6584/scripts/stranger_enum.py <tree>`, mine; `evidence/item6_stranger.txt`), over T and over M0: both `verdict PASS`; both `reviewed_base ac26388c7d8173a6d0942dbbfb351a58ace913b3 required_ids 6 files 14`. The 14 bound files are equal at main and head except one: `packages/spine/tests/test_journey_1_member_reports.py`, `8af2dbf8a955eff0` at main and `242f9825a3b384fc` at the head; each digest equals the sha256 of its own tree's file (`eq-sha256` on all 28 rows).
- **What `check_source` judges** (`tools/stranger.py:132-150`, blob unchanged at all five commits): the selection equals `capture.REQUIRED`; the file set equals the required set exactly; every file's digest equals the contract. It does not read `reviewed_base`. So journey 1's new digest binds exactly the head's journey-1 bytes and nothing looser, and no bound file can change unnoticed: any byte change refuses (planted root below).
- **Journey 1's change against main is words only:** `git diff 7d9185ace ce5dbacc9 -- packages/spine/tests/test_journey_1_member_reports.py` is one hunk (`@@ -123,16 +123,27 @@`, 21 added, 10 removed) inside the module docstring; my AST comparison with docstrings replaced by a placeholder prints `journey1 AST equal with docstrings stripped: True | raw equal: False`. No assertion's meaning moved.
- **Planted root, in S** (`python3 -I -B W/6584/scripts/planted_root.py`; `evidence/item6_planted.txt`): `journey1 sha256 before 242f9825a3b384fc6f00c293b9fd6394153fab41b4d550e2638077dd2b512947 == contract digest True`; `head contract: PASS`; one byte changed inside the module docstring (`planted sha256 a04636aed5d21eb4…`, `bytes changed 1 at offset 9304`) → `planted contract: REFUSED Refused source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`; restored by `git checkout` → `restored sha256 242f9825a3b384fc… equal True porcelain ''` (23:51:31Z). The check judged something both ways.
- **None of the 13 removed files was ever bound:** the contract's 14 files are tests, the capture, the stranger tool and the verifier (above), at main, at `561c7cec8` (blob `b99df52b9`, equal to the head's) and at the head.
- This is evidence for my 64(b) answer only; I give no condition-2 answer.

## Item 7 — the cure's text, the messages and the register as routes

- **The note's revert bullet** (register `:3060`, read at the head) against the engine's generated Reversal paragraph (`tools/landing/texts.py:470-480` at `92355cdb2`: a reviewed reversal PR; preserve the historical register entry and its landing note; append a dated reversal account pointing back). The bullet says none of the 22 branch orders applies on main as written and that the squash landing's one commit is the revert path there, under the append-only rule line 3047 cites. Line 3047 holds the words for keeping, append-only, a later dated entry and pointing back (a word-presence read, `True` each, no text printed). The engine's paragraph is the one that lands. So the bullet states no revert that does not hold, and none that would destroy register history if followed.
- **Line 2431's tokens, by clause** (`python3 -I -B W/6584/scripts/revert2431.py "$H"`, mine; `evidence/item7_revert.txt`; clauses split at `.` or `;` followed by space): the only clause holding `git revert` (clause 2, 103 characters) names one token, `feeac099a` (`commit`, not an ancestor of main: E1, a branch commit). `7d9185ace` (`commit`, ancestor `True`) sits in clause 0, `a2eed0dfb` (ancestor `True`) in clause 1, `c3284e34` (`none(128)`) in clause 3. None of the three is inside an order clause. The note's own clause with ids (3059 clause 1) names `2a20100d9`, `7533defd5`, `671c451f5`, all commits.
- **X2b's and X3b's proof sentences.** "ASTs equal with docstrings stripped", "one token", "added equals removed", "`archmap --check` 0", "moves no checker, gate, workflow or instrument": true on this tree by 1(a) (every `.py` code-token sequence equal; one `describe` string token), 1(b) (no check reads a removed file, a PS id or a changed docstring), the blob table (no checker, gate, workflow or instrument blob moved) and 6575 checks 2(f), 3 and 7. The printer claim I did not re-run (6575 check 3(b)).
- **Ruling 241 as a check (root's instrument).** I ran no full screen over the diff (6575 check 8: NEW 0 at the head). On 6498 A1's three re-statement sites: `test_overlay_release.py:1160-1161` were re-worded this round (comment, 2 lines, 1(a)); the settings file's line 206 and `release.py:45` were not touched by this round (neither is in 6575 check 2(g)'s changed set). Whether a re-worded line is a paraphrase closer than the 24-character window can see is a judgment I did not make beyond the instrument; I name it for root by location only. My own report is screened (end).
- **The hex class.** Beyond 6575 check 9(i)'s 19 classed tokens I measured none new: the order-clause read above found only commits plus the three tokens 6575 named. Is any a check's pin? A pin a check compares is a digest in `tools/stranger_sources.json` (14, each a whole 64-hex value equal to its file, item 6) or a value that `evals/check_pins.py` compares (its blob unchanged). The 19 sit in register prose, test literals and E1's message; none is read by a check.
- **No sentence in the messages, the note, the settings rows or a re-worded comment** that I read states a check, gate, revert or measurement that does not hold, or opens a route. I read the note's revert bullet, line 2431, X2b's and X3b's proof claims and the 44 re-worded code-path lines; the remaining register lines are the ordinary door's.

## Item 8 — the written answer

**Ruling 64(b): NO.**

The charge (main `exchange/RULINGS_2026-09-24.md:105-107`) asks whether, with every check enumerated before and after, any check is weakened or gains a bypass. My answer rests on items 1-7:
- **Every check main and EM-1 make is made at the head,** at the same site (item 1's 34 rows). The guards', oracle's, verifier's and pins' blobs are byte-equal at main, EM-1, J6's source, READY and the head, so no check is skipped.
- **This round changed no code token:** 43 of its 44 code-path lines are comments or docstrings by tokenizer and lexer, every `.py` file's code-token sequence is equal, and the one code-kind line is a `describe` title that no selection reads (1(a)). No check read the 13 removed files, a PS id or a re-worded docstring (1(b)).
- **The one gate the stack opens on purpose** (`release.py:215-217`, twin `handoff.py:909-919`, and the console's `Holds.tsx:427`) accepts exactly the classes of item 2's table: EM-1's texted class and ruling 246's never-rendered web class past the database clock's N. The mixed classes are inside the grant on my reading and unreachable by any product path today (A1, for root's word on the founder's term). Every refusal main and EM-1 make held when driven through the real app (item 4).
- **The witnesses can fail:** both anchors reproduce 6499's results at these bytes, and my five own mutations (three on EM-1's checks, one on main's confirmation CAS with EM-1's witness, one on J6's read) each turned their witness red as an assertion `FAIL` at its own line (item 3).
- **The weakest points are advisory:** two J6 tenant predicates with no witness, present and measured working (A2); shard 3 against CI's cap, which fails closed (A3); the inherited retry double act now restarting the owner's clock, bounded at three (A4); no J6 witness for pass 1c without an on-call contact (A5).
- No check is weakened beyond ruling 246's grant, and none gained a bypass.

## Item 9 — modules, beside the probes

- **Before each heavy step:** `ps -axo args= | awk '$1 ~ /[Pp]ython[0-9.]*$/ && /evals\/(run_evals|statespec_shards)\.py/' | wc -l` → `0` at 23:36:17Z (before the σ run), 23:51:31Z (before the probes) and 23:57:06Z (before the Linux-image run); W/STREAMS/GATE-ACTIVE absent each time (`No such file or directory`); unittest count `0` at 23:36:17Z, `2` at 23:51:31Z (ceiling 12; not mine at 23:51Z, which was before my launch). No wait was needed.
- `docker rm -f -v spine-intake-test-pg-6584 spine-scratch-pg-6584` → `docker rm exit=0` at 23:36:42Z, before the first run; after the last: see "End".
- **Runs** (worker 6584): the σ baseline `Ran 18 tests in 383.014s` / `OK` (S, unmutated, macOS 3.14.3); seven σ runs (item 3); the probes `Ran 8 tests in 303.067s` / `OK` (T); the planted root (no database). I ran no whole module unmutated at the head: 6575 ran the full required set on both interpreters (6575 check 13), and no probe of mine needed more.
- **Linux image:** both anchors ran once more, mutated, in the local Linux image (name `spine-linux-5154`, tag `u2404-py31215`; inspected `amd64 sha256:4473831befec8d175…`, never pulled), in the form of W/6575/scripts/runner.py's Linux mode re-pointed to S (`W/6584/scripts/sigma_linux.py`: `--platform linux/amd64 --network host`, the docker socket, S at its own path, the common git directory mounted read-only, the `safe.directory` environment, `-w S`, `SPINE_TEST_WORKER=6584`, runner container `spine-scratch-pg-6584`). σ-b2 (23:57:06Z-00:00:36Z): `Python 3.12.15`, `Ran 2 tests in 203.927s` / `FAILED (failures=2)`, frames `:1834` and `:945`, `AssertionError: 200 != 409 : report-less: {…}` and `AssertionError: 200 != 409 : c report-less`. σ-d (00:00:36Z-00:06:33Z): `Python 3.12.15`, `Ran 2 tests in 350.452s` / `FAILED (failures=2)`, frames `:1488` and `:2047`, `AssertionError: Lists differ: [] != ['handoff_unconfirmed']` twice. `grep -c '^ERROR'` → 0 in both logs; each row `restored_equal=True porcelain=[]` (`evidence/sigma-linux-summary.txt`). The anchors' reds are the same on 3.12 as on 3.14. This run had no unmutated Linux baseline of its own; the green half is 6575's Linux run of the whole `test_overlay_release` at this head (`Ran 33 tests in 1261.673s` / `OK`, 6575 check 13).

## BLOCKING

**None.**

Check 3 of `evals/check_landing.py` refusing the eleven commits for want of a `Landing-Basis` trailer is KNOWN-ROOT (6575 check 6). It is neither blocking nor advisory.

## Advisory

- **A1. The gate and pass 1c accept a never-rendered MIXED card past the clock** (`release.py:152-182`; `handoff.py:909-919`; 6499 A1, 6488 A1, left by this head).
  - New measurement on this tree: the product writers of a report row at the head are only `intake/intake.py:163` (a new card and its one report in one transaction) and `store/envelope.py:64` (content blanking) (item 2); the mixed classes driven at these bytes: `P 4a-mixed-sms-web-old status 200 …`, `P 4a-web-plus-campus_email-old status 200 …`, the young mixed card `409` (item 4(a)).
  - My reading: inside ruling 246's grant (item 2). Whether "web distress card" means a card whose every report came by web is the founder's to settle; classed for root. The narrowing, if wanted, is one clause in each twin.
- **A2. No witness pins either of J6's two new tenant predicates** (`handoff.py:910`, 6499 σ-m; `escalation.py:366`, 6488 σ-e2; left by this head).
  - New measurement at these bytes: pass 1c, campus A's beat on a role that bypasses row security: `[(True, False, 0)]`, B's own beat takes B's card; the arm: A's sweep `'handoff_tasks': 0`, B's `1` (item 4, tenancy).
  - Both predicates are present and work at this head; a later edit that drops either would pass every check. The lead's decision already places a witness for both in its own unit after the train.
- **A3. Shard 3 is likely to exceed CI's per-command timeout** (`run_evals.py:267`; 6499 A3, left).
  - New computation: 6575's Linux 3.12 `test_overlay_release` (`1261.673s`) plus its macOS `test_governed_handoff_races` (`451.511s`) is 1,713 s of the 1,800 s, with 25 of shard 3's 27 modules not counted (item 1(i)).
  - A timeout fails closed (`:279-280`): a red landing PR, never a bypass. CI's own time is not established (A26).
- **A4. A lost-response retry of `contact-attempted` stages another sealed attempt and restarts the claimed owner's two minutes, bounded at three** (`release.py:276-292`, EM-1's every-call-seals rule; `escalation.py:359-365`; 6499 A4, left).
  - New measurement at these bytes: four identical calls → `200` ×4, `P 4b-staged-attempts 4 same-by-and-reason True`, `P 4b-cadence-from-is-3rd-staged True not-4th True`; `handoff-confirmed` retried → `409`, `P 4b-staged-confirmations 1` (item 4(b)).
  - The double act is EM-1's (BASE), in the class root's finding of 2026-10-25T23:30Z names; J6's increment is the bounded restart. Not a new class.
- **A5. No J6 witness covers pass 1c on a campus with no on-call contact** (6499 A5, left).
  - New measurement at these bytes: `P 4e-episode {'phase': 'manual_required', 'manual_reason': 'no_compatible_predecessor', 'page_status': 'unconfigured_contact'}`, `P 4e-pages 0`, the card on the operator's list (`P 4e-list 200 [(True, …)]`), the act open (item 4(e)); my p7 pre-beat leg read the same page status on the isolated fixture campus. The behaviour is right; a change specific to pass 1c's episodes would meet no J6 witness.

## Status of earlier advisories at this head

| advisory | status | evidence |
|---|---|---|
| 6499 A1 (mixed classes) | left | code equal (1(a)); re-measured, my A1 |
| 6499 A2 (two tenant predicates unwitnessed) | left | re-measured, my A2 |
| 6499 A3 (shard 3 time) | left | new computation, my A3 |
| 6499 A4 (retry restart, bounded) | left | re-measured, my A4 |
| 6499 A5 (no on-call contact, no J6 witness) | left | re-measured, my A5 |
| 6499 A6 (a branch message's sentence about the setting's cells) | left | J4b keeps that message byte for byte (6575 check 2(c), digest `6d16ad81f7b640a7`); the sentence now names the old id; branch-only, the engine writes the landing message; moves no check |
| 6575 A1 (round 1's hex refusal gone) | holds | my clause read of line 2431 and the note found only commits plus 6575's three named tokens (item 7); I did not re-run the hex witness |
| 6575 A2 (seven id-holding lines re-worded beyond the swap) | left, not a check matter | register and settings prose; no check reads them (1(b)(ii)); truth is the ordinary door's |
| 6575 A3 (6568's advisories re-measured) | as below | — |
| 6575 A4 (its line-attribution rule is a reading) | left | not a check |
| 6568 A1 (E3' line count) | cured | E3b 32 LF-terminated lines (6575 check 2(c)) |
| 6568 A2 (range rows in a lead file) | n/a to the tree | a W file, not landed text |
| 6568 A3 (revert split vs literal proxy) | cured | 21 literal orders incl. 2431 (6575 check 10); my clause read: 2431's `git revert` clause names `feeac099a` only (item 7) |
| 6568 A4 (revert-token count) | changed | the note now types no token count (6575 A3) |
| 6568 A5 (absent msgs files) | cured | six files present, each screens 0 (6575 A3) |

## Could not verify

- CI's six Linux shards on the landing PR (A26 binds them). Every run of mine is local.
- CI's shard-3 wall time (A3).
- The TypeScript printer comparison: not re-run by me (6575 check 3(b)); my comment lexer's reading is my evidence.
- A seat whose session expires mid-request (item 4(a)): not driven; the guard runs once per request, before the belts (`require_operator` at `console_api.py:1152`), so I have no deterministic way to expire it between the guard and the act, and say it is not established.
- A render landing between pass 1c's nomination and its insert: driven deterministically (item 4(c)); a render landing inside the guard's own locked read is the guard's ceiling and not separately driven.
- A bound on pass 1c's delay set by the vision or a ruling: none found; not searched exhaustively.
- Whether a re-worded line is a paraphrase close enough to count beyond the 24-character window (item 7); root's.
- Whether the mixed classes are inside the founder's grant: his (A1).
- **Admitted inputs I did not read whole:** W/6572/FINAL.md: sections 4, 5, 6, 7 (its revert table), 16-23 read; sections 1-3 and 8-15 and 24-26 by heading only. W/6572/BRIEF.md: not read; its decisions R2-1..R2-7 and round 1's 1-9 known through the maker's section 17 and the brief. W/6575/FINAL.md: lines 1-379 read; lines 380-579 are its PRIOR table and self-screen (read by structure: 189 table rows, its final screen line). W/6499/FINAL.md: read whole. Not read: W/6527, W/6491, W/6474, W/6452, W/6400, W/6340 (makers), W/6568 (its findings headers only), W/6494, W/6480, W/6467, W/6437, W/6408, W/6498, W/6488 (its σ table only), W/6487, W/6442, W/6441, W/6345, W/6344, the precedents, the charter, DECISIONS.md, the train plan, the item spec, the resume file, REC's source door reports, and `exchange/THE_HANDOFF.md` §8 (I worked from the brief's own list of paid mistakes).

## Slips, disclosed

1. My very first command listed W/6584/ (`ls`) in the same command line, before the Python line that wrote STARTED. The brief asks for STARTED before any listing. The listing printed three file names and changed nothing; STARTED was written in the same command, a fraction of a second later.
2. To read the code I printed in my terminal lines of `release.py`, `handoff.py:885-940`, `escalation.py:340-400`, `holds.py`, `console_api.py:1148-1225`, `Holds.tsx`, the head's re-worded test lines, ruling 246's lines at main (`exchange/RULINGS_2026-10-11.md:47-53`, to read and classify) and journey 1's diff against main. Some of those lines may hold PRIOR hit sites. No such text is copied into this report or any file I wrote; my 1(a) capture holds kinds only. I printed no old (`-`) line of this round's delta.
3. One command tried a foreground `sleep 60` before a poll; the tool refused it before anything ran.
4. Two long runs (the σ driver, the probes) and the Linux anchors were launched with a trailing `&` under `nohup`, as the brief directs for long runs; the σ launch line was followed on the next lines by `echo` and `date`.
5. M0 was used for item 6 (a tree of main for `check_source`), not for item 4's database work; no database ran in it.
6. The planted root (item 6) ran in S while the probe module was starting in T; it starts no database, and S was shown clean after it (`porcelain ''`).
7. My probe launcher appends to one log (`evidence/probes-item4.log`) and wrote it only at the end of the run.
8. **Captures withheld in part.** A file-mode screen of every capture (`screen/evidence-screen.txt`, one result line per file) found one NEW-class row in each of two: `evidence/probes-item4.log:53` (27 characters, a probe line's verbatim phase and reason) and `evidence/shards-head.txt:8` (29 characters, inside the shard-3 module list). I replaced each span with `<withheld:N>` (`W/6584/scripts/withhold.py`, temp file then `os.replace`); both re-screen with no NEW row. Every other capture screens NEW 0.
9. My scripts were screened too. One script line keeps two NEW-class rows: `scripts/sigma_linux.py:6` (length 30, twice), the image reference the script needs to run. I left it, so that the script stays the one that ran (`screen/script-sigma_linux.json`).

<!--SS-->
## Self-screen of this report

`python3 -I -B W/6509/scripts/r241_6509.py "$H" 7d9185ace --textfile W/6584/FINAL.md --json W/6584/screen/final.json` → `FAILING HITS: 33 | by class: {'PRIOR': 33} | T1 0 T2 33 | messages 0`. Corpus as the instrument reads it: the 18 RULINGS blobs at main and the 11 W/6319/FOUNDER-*.md files (`corpus_rulings 18`, `corpus_founder 11` in the json). (The instrument's RSS and seconds fields are left out of that line, as they vary per run.) NEW rows: 0. Earlier drafts held NEW rows in my own wording (screen/draft1.json 9, draft2 3, draft3 1, draft4 0); I located each with `W/6584/scripts/mask6584.py`, which prints my line with the shared run masked, and re-worded it. Every row of the final screen, by location, length and class:

| location | length | stripped | rows spanned | m_files | class |
|---|---|---|---|---|---|
| FINAL.md:125 | 12 | 12 | 1 | 25 | PRIOR |
| FINAL.md:170 | 19 | 19 | 1 | 102 | PRIOR |
| FINAL.md:171 | 19 | 19 | 1 | 102 | PRIOR |
| FINAL.md:174 | 19 | 19 | 1 | 102 | PRIOR |
| FINAL.md:204 | 17 | 17 | 1 | 26 | PRIOR |
| FINAL.md:11 | 29 | 29 | 1 | 24 | PRIOR |
| FINAL.md:45 | 31 | 31 | 1 | 7 | PRIOR |
| FINAL.md:45 | 44 | 44 | 1 | 2 | PRIOR |
| FINAL.md:53 | 24 | 22 | 1 | 3 | PRIOR |
| FINAL.md:53 | 24 | 24 | 1 | 7 | PRIOR |
| FINAL.md:54 | 24 | 24 | 1 | 7 | PRIOR |
| FINAL.md:71 | 24 | 24 | 1 | 7 | PRIOR |
| FINAL.md:76 | 24 | 23 | 2 | 232 | PRIOR |
| FINAL.md:107 | 24 | 23 | 1 | 5 | PRIOR |
| FINAL.md:119 | 24 | 22 | 1 | 3 | PRIOR |
| FINAL.md:125 | 24 | 22 | 1 | 7 | PRIOR |
| FINAL.md:129 | 24 | 24 | 1 | 4 | PRIOR |
| FINAL.md:135 | 26 | 24 | 1 | 12 | PRIOR |
| FINAL.md:137 | 29 | 27 | 1 | 1 | PRIOR |
| FINAL.md:139 | 28 | 27 | 3 | 37 | PRIOR |
| FINAL.md:154 | 27 | 26 | 1 | 1 | PRIOR |
| FINAL.md:168 | 24 | 23 | 2 | 232 | PRIOR |
| FINAL.md:187 | 27 | 25 | 1 | 1 | PRIOR |
| FINAL.md:209 | 31 | 31 | 1 | 4 | PRIOR |
| FINAL.md:215 | 27 | 26 | 1 | 1 | PRIOR |
| FINAL.md:232 | 66 | 65 | 1 | 38 | PRIOR |
| FINAL.md:240 | 24 | 23 | 1 | 1 | PRIOR |
| FINAL.md:242 | 40 | 39 | 1 | 4 | PRIOR |
| FINAL.md:249 | 29 | 29 | 1 | 24 | PRIOR |
| FINAL.md:268 | 29 | 27 | 1 | 12 | PRIOR |
| FINAL.md:268 | 25 | 23 | 1 | 18 | PRIOR |
| FINAL.md:317 | 28 | 27 | 1 | 72 | PRIOR |
| FINAL.md:336 | 24 | 23 | 2 | 232 | PRIOR |

This section was written from the screen of the file that contains it and re-built until the rows stopped changing.
<!--/SS-->

## End

- 00:07:08Z: `docker rm -f -v spine-intake-test-pg-6584 spine-scratch-pg-6584` → `docker rm exit=0`; `docker ps -a --filter name=pg-6584 --format '{{.Names}}' | wc -l` → `0`.
- S's mutated files hashed back to their pre-mutation values before removal: `release.py` `85abcfa2898f13fa` (the `sha before` of every release.py σ row), `escalation.py` `5638345b68ffd064`, the journey-1 test `242f9825a3b384fc`. Porcelain (tracked) of T, S and M0: `0` lines each.
- 00:07:08Z-00:07:13Z: `git -C "$H" worktree remove --force <S>` → `remove S exit=0`; `git -C "$H" worktree remove <T>` → `remove T exit=0`; `git -C "$H" worktree remove <M0>` → `remove M0 exit=0`; `git -C "$H" worktree list | grep -c door-6584` → `0`; existence by Python → `door-6584 False`, `door-6584-sigma False`, `door-6584-main False`, `door-6584-probe False` (no probe clone was made).
- Subject and main at the end (00:07:13Z): `git -C "$H" rev-parse refs/heads/claude/em1-j6-r241-6572` → `ce5dbacc9c72d94ba818e30720df6f16c718473c`; `git -C "$H" ls-remote origin refs/heads/main` → `7d9185acef112b0da5b3123350f9de6e9428066c	refs/heads/main`. Neither moved. Never fetched.
- Captures: `python3 -I -B W/6584/scripts/redact.py` → `captures redacted: 12 files still holding a home/scratch/temp path: 0`.
- No other worktree, branch or container was touched. MT, round 1's worktree, the READY and EM-1 branches, the engine branches and H's working tree were never opened; no `git status` ran in any of them. Nothing was committed, pushed or landed.
- No member-facing words were written by this unit.

SAFE
