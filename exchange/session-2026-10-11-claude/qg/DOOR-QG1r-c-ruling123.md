# DOOR QG-1r (c): the ruling 123 second door. Worker 4902

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Clock:** 05:30 to 05:45 IST, 2026-10-11, read from `date`. **Subject:** `claude/qg1r-session-guard-4883` at tip `b6b0eef4f4636045924476c979c85d1c30a04708`, nine commits on main `a2eed0dfb`. W `/Users/deepankerseth/Work/.libration-platform-worktrees/qg1r-4883`. **Environment:** Python 3.14.3, Docker 29.8.1. This is not CI's 3.12 oracle.

**Report file:** not attempted. The harness tells sub-agents not to write report/findings `.md` files. The root can save this text verbatim to `exchange/session-2026-10-11-claude/qg/DOOR-QG1r-c-ruling123.md`.

## Answer: NO. The change does not bind unreviewed bytes, and it does not weaken the instrument.

### Binding unreviewed bytes

**(a) The four replays.** Each patch-id was computed with `git -C W show <sha> | git patch-id --stable`, through git objects only.
- `ea89861cb` = `438d4acfd`: `8ede67086e67…`
- `1d01b02a3` = `9af00f684`: `2c531b561e6f…`
- `ccd8faf91` = `e41e0ff92`: `808027baa038…`
- `8e168924f` ≠ `a77776208` on the whole commit (`255e6d42…` against `abeb9886…`).
  - Excluding `exchange/CHECKER_CHANGES.md`, both give `255e6d42f485…`.
  - At the tip, `CHECKER_CHANGES.md` is main's blob `00c1ab16e8f6…`, which `hash-object` confirms.

A patch-id ignores whitespace, so I also compared blobs. For every path each original commit touches, the blobs are equal: 25/0, 18/0, 8/0 and 9/1 (the one differing path is `CHECKER_CHANGES.md`). No replay touches any path beyond its original (`comm -23` gives 0 extra paths each).

The tip's 14 code and test files equal `b2dc6b289`'s except for the three cures: `test_api` +7, `test_session` +13/−8 and `test_sms_help` +8 (`git diff --numstat b2dc6b289 b6b0eef4f -- <14 paths>`). Main equals `f05c1bc6b` on those 14 paths (empty numstat), so no main change meets them.

**Who reviewed those bytes in the Codex lineage.**
- The candidate's own records sign nothing:
  - `exchange/qg1-product-2026-10-01/MAKER.md:3`: "It is not an independent signature or landing approval. Root has not independently accepted these passing results".
  - The same file at `:49`: "targeted maker evidence, not a whole-candidate oracle or independence claim".
  - The witness `REPORT.md:3` cites only an independently SAFE **plan** door (`ad75e8c3…`).
  - `b2dc6b289:evidence/doors/qg-1/ORDINARY-RECORDS.md`, "Remaining gates": "Different ordinary record/whole-unit sabotage, bypass and design/words/private-rail composition doors remain unsigned".
- **INV-J did not cite this:** independent static doors do exist, on C `e884b36e9` under `exchange/session-prepared-2026-09-25/doors/`. Each says it authored none of the work and ran nothing.
  - `CODEX-QG1-INDEPENDENT-SOURCE-REVIEW-2026-10-02.md:3`, on `9af00f684`: it supports "the four protected-read guards … at source level". It found one inherited P2, the malformed message (`:35`), which `a77776208` cures. At `:91`: "journey assertions retain substantive positive observations". At `:3`: "the full unit [is] not accepted".
  - `CODEX-QG1-INDEPENDENT-INSTRUMENT-DESIGN-REVIEW-2026-10-02.md:3-4`: "Instrument verdict: REFUSE complete acceptance pending one finite correction" (F1, P1: a pathless dependant leaf escapes). The design source got a qualified PASS. The F1 cure is `92abe1a6c`, part of the +30/−6 taken from `b2dc6b289`; at the tip it is `test_console_route_guard.py:254-259`.
  - `CODEX-QG1-D1-INDEPENDENT-WITNESS-VERDICT-2026-10-02.md:3`, on `e41e0ff92`: PASS at the bounded witness scope.
  - `CODEX-QG1-D1-D2-INDEPENDENT-REPAIR-VERDICT-2026-10-02.md:3-4,13`, on `a77776208`: PASS at the narrow scope.
  - `CODEX-QG-Q60-Q62-BASELINE-COMMAND-INDEPENDENT-DOOR-2026-10-06.md:412-416`: N reviewed the guard `43348/d5ee703e9a09…` and found it "SOURCE READY", with execution still "UNRUN". This equals the tip's guard: `shasum -a 256` gives `d5ee703e9a093439…`, 43348 bytes.
  - The delivery map, C `…/investigations/CODEX-PHASE1-FOUNDER-STATUS-INVENTORY-2026-10-02.md:740`, reads "Guard92abe1a6 has the independently observed37/37 real-app pass" and "F1 passes alone cannot close QG". That figure is an F1-programme run, not a review of the four replays. I did not verify it.
- **Conclusion:** the replayed bytes had independent **static, partial-scope** review in the Codex lineage. **No Codex door signed the unit or its landing.** These are reviewed only by this branch's doors:
  - the executed green;
  - the combination with main `a2eed0dfb`;
  - the three cures (`0b8d8f162`, `c7fd906c8`, `b6b0eef4f`);
  - the binding (`d87ac506f`).

**(b) The register postimage.**
- Each journey file was rebuilt as main's blob plus `git diff a2eed0dfb b6b0eef4f -- <file>`, applied with `patch` (exit 0). Hashing the result, the HEAD blob and W's file:
  - Journey 1: main `65c7ab56…` → patched `56ab5b5e…` = HEAD = W.
  - Journey 3: main `6a16e7bf…` → patched `82588d51…` = HEAD = W.
  - `cmp` patched against HEAD exits 0 for both.
- Scratch script `regcmp.py`:
  - `entries main 14 post 14 same keyset True`
  - `changed 2 [journey_1, journey_3]`, `unchanged 12`
  - `reviewed_base equal`, `required_ids equal`
  - `postimage digest == HEAD blob == W file: 14 of 14`
- Main's register, the tip's register and W's all hash to `5ad0f492…`. The postimage hashes to `74d8b039…`, 2603 bytes.
- The forward diff applied to main gives the postimage (`cmp` exit 0). The inverse diff applied to the postimage gives main (`cmp` exit 0).
- Each diff body equals a fresh `diff -u` body (`cmp` exit 0 for both).

So every byte the postimage would bind is a tip byte, and those journey bytes are the candidate's own, byte for byte.

**(c) The evidence files bind nothing.**
- `git grep -l -E 'qg1-witness|qg1-product|qg1-session|qg1r-binding' b6b0eef4f -- packages/ tools/ evals/ scripts/ web/ .github/` gives exit 1.
- `git grep -l 'exchange/qg1' b6b0eef4f -- . ':!exchange' ':!evidence' <walls>` gives exit 1.
- Whether they are publishable is door 4895's question.

**(d) Sealed files and canon.**
- `git diff --name-only a2eed0dfb b6b0eef4f` gives 62 paths. Checked against the 12 `SEALED` entries (`tools/session.py:108-121`) plus `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `CLAUDE.md`, `ARCHITECTURE.md`, `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md`, `exchange/PROVISIONAL_SETTINGS.md`, `tools/stranger_sources.json` and `fix_plan.md`: grep exits 1.
- Every one of the 62 paths falls in the five declared classes: `packages/spine/{api,tests}/`, `web/src/console/`, the four evidence directories and the binding directory. The grep for paths outside them exits 1, so `exchange/CAPABILITY_LEDGER.md` is untouched.

### Weakening the instrument

**(a) `test_console_route_guard.py`.** Scratch AST script `astcmp.py`, main against the tip:
- `assertion atoms main=13 tip=39 removed=1 added=27; test methods main=9 tip=21 removed=[]`.
- The one removed atom is `test_the_DOCKET_is_not_a_ratification`'s `assertEqual(['GET …/notices'], sorted(DOCKETED_OPEN))`. The same test replaces it with `assertEqual([], sorted(DOCKETED_OPEN), …)` (`:574-575`), which is narrower.
- New: `test_only_the_EXACT_FOUR_bootstrap_pairs_are_public` (`:581`), which pins `set(RATIFIED_PUBLIC)` to the four bootstrap pairs.
- Changed definitions, per the scratch script `fncmp.py`:
  - the two dicts;
  - `_resolved`;
  - `test_a_route_gated_ON_THE_INCLUDE…`, a cleanup-only restore with its assertions intact;
  - the docket test.
- `_is_gated`, `console_routes`, `shadowed_console_routes`, `unclassifiable_console_shapes` and `test_EVERY_console_route_is_gated…` (`:363`) are AST-identical.

**The census was measured, not just read.** I imported each guard against the same app, in walled-path-free `git archive` exports of both shas:

| app | census | console rows | ungated | unknown | row keys and gated verdicts |
|---|---|---|---|---|---|
| tip | tip | 51 | the 4 bootstrap routes | `[]` | equal |
| tip | main | 51 | the 4 bootstrap routes | `[]` | equal |
| main | main | 51 | 8 | `[]` | equal |
| main | tip | 51 | 8 | `[]` | equal |

The new walk drops none of main's rows. The open lists:
- **Before (main):** `RATIFIED_PUBLIC` = the 4 bootstrap pairs + queue, evidence and send-posture; `DOCKETED_OPEN` = notices.
- **After (tip):** `RATIFIED_PUBLIC` = the 4 bootstrap pairs; `DOCKETED_OPEN = {}`.

By reading, `_resolved` is stricter in three places:
- Global `seen` dedup becomes per-branch ancestry, with cycles refused.
- An empty-path dependant leaf is now refused (`:254-259`).
- Budget and depth exhaustion append unknowns with location None, which the refusal tooth rejects (`:199`).

No check was removed or widened.

**(b) `test_session.py`.**
- Main against the tip: `removed=4 added=31`. The method `test_reads_stay_open_no_session_required` is removed. Its assertions:
  - escalations 401 and ledger 401 are carried by `qg_refusal_matrix`'s `all_reads`, which asserts 401 on the absent cause (`:42-52`, `:79`; called at `:509-511`);
  - queue 200 and posture 200 become 401, which is the intended inversion.
- The cure, `b2dc6b289` against the tip: `removed=1 added=1`. `assertEqual(payload['tid'], db_util.TENANT)` becomes `self.FICTIONAL_TENANT`.
  - The literal at `:536` equals `db_util.py:31`'s seed.
  - The class is at `:526`, above `if __name__` (`:622`, which closes the file).
  - No assertion's meaning changed.

**(c) The sign-in edits.** AST, main against the tip:

| file | removed | added |
|---|---|---|
| `test_api` | 0 | 2 |
| `test_console_ledger` | 0 | 3 |
| `test_console_notices` | 0 | 3 |
| `test_full_loop_rehearsal` | 0 | 1 |
| `test_sms_help` | 0 | 1 (the fixture sign-in raise) |
| journey 3 | 1 | 3 |
| journey 1 | 2 | 7 |

- Journey 3's removed `assertNotIn(shown_nowhere, card_read, "…open read…")` comes back as the same check on the authenticated read (`:354`), plus two anonymous notices-401 assertions.
- Journey 1:
  - `with_words` changes from `{"GET /api/console/queue"}` to `set()` (`:560`), and `with_ids` from `{queue, notices}` to `set()` (`:562`). Both run over the same census-derived sessionless GETs, so they are **stronger**.
  - The four data GETs leave `SESSIONLESS` (`:188`, still pinned by exact equality).
  - It adds an inline anonymous notices 401 (`:520`) and the matrix (`:523`).
- `git diff -G 'RATIFIED_PUBLIC|DOCKETED_OPEN'` names the guard and journey 1. Journey 1's hit is a removed comment line. The dicts are defined only in the guard.
- Product diff: only `Depends(require_operator)` on the four reads, the non-ASCII refusal in `session.py`, and docstrings. Nothing is removed.

**(d) Runs.** All on W at the tip, one process per module, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4902`:
- `test_console_route_guard`: exit 0, `Ran 21 tests in 0.129s` / `OK`
- `test_session`: exit 0, `Ran 23 tests in 18.742s` / `OK`
- `test_suite_integrity`: exit 0, `Ran 6 tests in 40.099s` / `OK`
- journey 1: exit 0, `Ran 1 test in 21.691s` / `OK`
- journey 3: exit 0, `Ran 1 test in 30.059s` / `OK`
- `test_sms_help`: exit 0, `Ran 4 tests in 18.512s` / `OK`
- `test_stranger` on W: exit 1, `Ran 34 tests in 1.696s` / `FAILED (errors=44)`. All 44 errors have the one cause: `packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. The frozen caller on W fails the same way, exit 1.
- In a scratch export of the tip with the forward diff applied (`patch -p1` exit 0; `cmp` against the postimage exit 0):
  - frozen caller: exit 0, `check_source OK; files bound: 14`;
  - `test_stranger`: exit 0, `Ran 34 tests in 5.795s` / `OK`;
  - `tools.stranger` and `test_stranger` were imported from the copy's own paths (printed `__file__`).

## BLOCKING

**None.**

## Advisory

- **A1. Journey 1 now imports `qg_refusal_matrix` from the unbound `test_session.py`** (`:523`; the maker raises this in `HANDOFF.md:145-156`).
  - I judge it additive, not a weakening. With the matrix gutted, journey 1 still asserts inline: the notices 401 (`:520`), the exact `SESSIONLESS` pin, and `with_words`/`with_ids == set()`.
  - `check_source` never covered imports (`tools/stranger.py:132-149`). Product modules and `test_console_route_guard` were already unbound imports.
  - Binding it would be a separate instrument change.
- **A2. `reviewed_base` stays `ac26388c…` while two digests move.** Only the JSON contains it (`git grep reviewed_base` over `tools packages evals`). `git log -p` shows it was set once and never changed across the three re-bindings of 2026-09-30. It is a stale label, not a check.
- **A3. Ruling 123's other conditions are owed at application and are not on the branch.**
  - The refusal recorded first, the ordinary door's signature on both journey files at these digests, the register entry (64(c)) and your digest.
  - Commit 4 dropped the candidate's `CHECKER_CHANGES` hunk, which held the D2 attribution.
  - This NO is conditional on the ordinary door signing those bytes.
- **A4. The Codex lineage's instrument door refused complete acceptance of `9af00f684`.** Its named cure, `92abe1a6c`, is in the taken +30/−6, and N reviewed it statically. No Codex door re-judged the instrument after the cure. This branch's doors are the only ones to do so.
- **A5. `test_sms_help` now signs its class client in for every test.** The webhook posts carry a cookie they ignore. The `SESSIONLESS` pin, not this module, guards the webhook's sessionlessness.

## Could not verify

- The "37/37 real-app pass" (MAP:740), and whether any Codex door expressly closed the instrument REFUSE after `92abe1a6c`.
- `ConsoleShell.test.tsx`: textual count only. Main to tip removes 16 `expect(` lines and adds 68; test blocks go from 33 to 35. The removed lines assert formerly-open panels and fetches. No AST or run.
- No sabotage run and no F1 empty-path probe of my own: the cure is established by reading `:254-259`. I ran no other modules and not the full oracle, and nothing on Python 3.12.
- Whether the ordinary door has signed the journey bytes, and whether ruling 194's permission rule exists.

**Slips, disclosed:**
- A first census import used `python3 -I`, which ignored `PYTHONDONTWRITEBYTECODE` and left `__pycache__` in my scratch exports. I removed them. W has 0 caches.
- One `| head` hid a grep's exit status. I re-ran it unpiped: exit 1.
- zsh did not word-split `$P` and printed one empty diff. I re-ran with an array.
- No walled path was opened or printed. I never opened the `.codex` worktrees.

**State:** `git -C W status --porcelain --ignored` prints 0 lines, and HEAD is still `b6b0eef4f…`. Container `spine-intake-test-pg-4902` count is 0, removed by `db_util`. Scratch is under `…/scratchpad/4902/`.

SAFE
