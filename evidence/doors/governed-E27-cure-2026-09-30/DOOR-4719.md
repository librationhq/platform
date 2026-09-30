*Saved by the orchestrator from door 4719's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Basis
- **Who I am.** DOOR 4719 (Claude Opus 5.5). My definition pins extra-high effort; the founder asked for high. I ran as defined. I made none of this unit and spawned no agent. I pushed and landed nothing, and wrote only under `S/4719/` (S is the session scratchpad the brief names).
- **The record, read whole before any run** (C is the records checkout):
  - the brief; plan v2; door 4699's `V2-REPORT.md` and `REPORT.md`;
  - PR-150, PR-155, PR-156 and PR-158 (`C/exchange/PRESUMED_RULINGS.md:1606–1677`);
  - the maker's brief and report; THE_HANDOFF §8;
  - also: the product tree's `exchange/TESTING_DOCTRINE.md` §1–§8.1, and investigator 4703's `REPORT.md:6–30` and `:97`.
  - C's HEAD moved during my work (`7b61e5d8` → `4f71ecb5`). `git status --porcelain` over every record path I read printed nothing, so I read committed bytes.
- **The tips, by `git rev-parse`:**
  - base `ca85a7df…`, tree `f21a0d83…`;
  - commit 1 `2f44eb37…`, tree `ea00ec14…`;
  - tip `d1af7320…`, tree `a62c980e…`, which is the branch `claude/gh-e27-cure-4717`;
  - W2 stood at `ca85a7df` with 0 porcelain lines at my start and my end.
- **Where I ran.**
  - `git -C W2 worktree add --detach S/4719/wt d1af7320…` exited 0.
  - I moved it only with `checkout --detach` (→ `2f44eb37` → `d1af7320` → `ca85a7df` → `d1af7320`), with 0 porcelain lines at each move.
  - Worker 4719, container `spine-intake-test-pg-4719`, port 10220; one container, sequential.
  - Python 3.14.3 and psycopg 3.3.4 (CI pins 3.12).
- **Slips, disclosed:**
  1. One read-only command chain began with `cd` into `S/4719` before a `grep`. The walls forbid that. Nothing else was affected, and no later command used `cd`.
  2. One `grep` for tenant-row lockers had its exit status hidden by a pipe (zsh has no `PIPESTATUS`). I re-ran it without the pipe: exit 0, the same seven lines.
- **One error in the brief.** Item 8 cites "PR-156 A2" for the `40 of 40` docstring figure. PR-156's A2 is W1p's counting rule. The docstring rule is the plan's "Docstring (A2, exact)" (door 4699's first-report A2, adopted in PR-150 (3)), and I judged against that.

## Findings

**1. Red first, then green, re-run by me. CONFIRMED.**
- **At `2f44eb37` (clean):** `Ran 7 tests in 18.260s`, `FAILED (failures=7)`, and `grep -c '^ERROR'` = 0 (`S/4719/c1_witnesses.log`). Each first red is at the assertion the plan names:
  - **W1** (:30): `AssertionError: Tuples differ: ('manual_required', 'clock_uncertain', True) != ('queued', None, True)`. Its facts: `owner_claimed` .347415Z, then `outcome_observed` .343979Z, then `manual_required/clock_uncertain` .343979Z.
  - **W2** (:49): `('23514', 'eh_clock_uncertain', 'CheckViolation', 'eh_clock_uncertain') is not None : a lawful cancellation that waited behind a committed claim was refused`.
  - **W3** (:61): `reserved_at` 2.970 ms early — "the permit is stamped reserved_at before the stamp of the transaction it waited behind".
  - **W3b** (:73): 10.580 ms early — "… before the commit it waited behind in eh_budget".
  - **W4** (:85): 1.856 ms early — "discovery is stamped before the stamp of the transaction it waited behind".
  - **W5** (:101): "the uncertain write and a sibling holding ROWS met in a lock cycle: … and the write got 55P03".
  - **W6** (:113): 3.958 ms early — "the organ's claim is stamped before the commit it waited behind in eh_budget".
- **At `d1af7320` (clean):** `Ran 7 tests in 17.789s`, `OK`, seven `ok`.

**2. Whole modules at the tip: all green.**
- Each ran alone on the clean tip, as `env -C S/4719/wt SPINE_TEST_WORKER=4719 /usr/bin/time -p python3 -B -m unittest packages.spine.tests.<m>`. No log contains "skipped".

| module | summary | real (s) |
|---|---|---|
| test_migrations | `Ran 10 tests in 0.400s` `OK` | 0.49 |
| test_archmap | `Ran 13 tests in 4.873s` `OK` | 4.96 |
| test_tenancy_guard | `Ran 11 tests in 16.513s` `OK` | 16.69 |
| test_suite_integrity | `Ran 6 tests in 33.323s` `OK` | 33.47 |
| test_overlay_release | `Ran 11 tests in 32.716s` `OK` | 33.30 |
| test_journey_1_member_reports | `Ran 1 test in 18.762s` `OK` | 19.41 |
| test_living_loop | `Ran 20 tests in 31.927s` `OK` | 32.47 |
| test_governed_handoff_races | `Ran 57 tests in 384.692s` `OK` | 385.18 |
| test_governed_handoff | `Ran 91 tests in 598.346s` `OK` | 598.85 |

- `python3 -B tools/archmap.py --check`: exit 0, "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration".

**3. The hunks, against the plan and PR-156. CONFIRMED. The one departure is lawful.**
- **Anchors, re-derived on the base** (`grep -n` on `git show ca85a7df:…`). All match the plan's amendment column.
  - **M:**
    - `eh_episode_guard` 759: DECLARE 762, head lock 772.
    - `eh_attempt_guard` 1029: DECLARE 1033, `initial:=e` 1048.
    - `eh_budget` 1173: tenant lock 1176.
    - `eh_outbox_guard` 1213: DECLARE 1216, `initial` 1225, claimed 1266.
    - `eh_permit_guard` 1318: DECLARE 1320, `o:=` 1333, budget 1336.
  - **H:** `lock_timeout` 212, `claim_handoff` 743, `_PAGE_OWED` 922, `_pre` 940, `_rows` 947, `_uncertain` 995, `_discover` 1003, `_intent` 1169, `_enter` 1243 (its calls at 1308 and 1323), `_dispatch` 1333.
  - **Races:** the class 1629, `_session_gone` 1719, `_probe` 1725, E-W7 2179, E-W7b 2225, the rule 2267, P-W2 2394.
- **The text matches the plan.** `S/4719/cmp_plan.py` compared each plan ```diff block with the actual diff:
  - (a) 3 lines, (a+) 2, (a++) 5 added and 1 removed, (c) 4 — each present, contiguous and byte-equal. The totals are 16 added and 1 removed in both.
  - (d)'s two lines carry the plan's exact text at the file's two-space indent. The plan's (d) block writes its context lines without the diff prefix, so its `+` lines read one space short. The build matches the enclosing `IF TG_OP='INSERT'` block (M:772–775).
  - At the tip: (d) M:773–774, (a) M:1051–1053, (a+) M:1231–1232, (a++) M:1273–1277, (c) M:1345–1348.
- **The DECLARE initializers are kept.** Tip M:762, 1035, 1221 and 1331 each still read `moment timestamptz:=clock_timestamp()`.
- **Nothing reads `moment` before its re-read.** An awk from each function's start to its re-read prints only the DECLARE and the re-read (762/774, 1035/1053, 1221/1232, 1331/1348). The claimed branch's lines 1268–1275 hold no read before 1276.
- **Lock order: every lock, in order, base / tip.** "Authority tables" means `eh_lock_authority`'s SHARE locks, M:263–279: settings, send_policy, tenant_send_freeze, releases, graph_releases, operators and tenants, plus the heads and revocations tables.
  - **Episode guard INSERT:** authority tables (769) → card (770) → head row (772). At the tip the clock follows at 774. No other lock is taken in the branch.
  - **Attempt guard:** card (1046/1048) → episode (1047/1049) → at the tip the clock (1053).
    - Then the INSERT branch takes `eh_current_epoch`: authority tables → card (held) → head row → episode (held), M:433–438.
    - The UPDATE branch takes the outbox row (1079/1084).
    - Unchanged.
  - **Outbox guard:** card (1223/1228) → episode (1224/1229) → at the tip the clock (1232).
    - The claimed branch then takes `eh_current_epoch` (1266/1273).
    - At the tip it takes the tenant row plus a clock read (1276), then `eh_budget`'s tenant row (1176/1181), a re-take at the tip.
    - Unchanged: the tenant row stays last.
  - **Permit guard:** `eh_current_epoch` (1331/1342) → outbox row (1332/1343).
    - At the tip it then takes the tenant row (1347) and reads the clock (1348).
    - Then the check, then `eh_budget`'s tenant row: at the base the first take, after the check; at the tip a re-take.
    - The tenant row stays last. The only difference is that a permit refused `eh_permit_claim` has now taken the tenant row first.
  - **`_uncertain`:**
    - At the base: `_pre` → the attempt row, by its UPDATE → the guard's card → episode → outbox.
    - At the tip: `_pre` → an unlocked SELECT → `_rows` (card → head row → episode → outbox and attempt rows, H:953–959) → the UPDATE, which only re-takes.
    - That change is the hunk's purpose.
- **Nothing weakening in the added lines.**
  - I extracted `test_migrations.py:1321`'s `_WEAKENING` regex and applied it to the 16 added M lines: 0 matches.
  - `eh_refuse`, `TRIGGER`, `POLICY`, `ENABLE`, `ALWAYS`, `ROW LEVEL`, `GRANT`, `CREATE`, `ALTER`, `DROP` and `session_replication_role` each occur 0 times.
- **The (b) departure is lawful, and it is what a reader of the plan would expect.**
  - PR-156 says `_uncertain` "reads the attempt's episode itself … and then takes `_rows`". The build does exactly that; only the maker's brief put the read before `_pre`.
  - The plan's (b) diff puts `_rows` directly after `_pre` (plan :181–182).
  - After `_pre`, `assert_session_tenant` (via `_start`, H:210) runs before this tenant-scoped read. A missing tenant context therefore raises the typed refusal, not a `TypeError` on an RLS-empty result.
  - The SELECT (H:1001–1002) has no `FOR` clause and takes no row lock.
  - Its value cannot go stale: `episode_id` is outside the permitted-update list (tip M:1042), and DELETE is refused (M:1037), both as `eh_attempt_immutable`.
  - `_enter`'s two calls are unchanged: H:1308/1323 at the base, H:1313/1328 at the tip. `diff` of `_enter` plus `_dispatch` (base 1243–1340 against tip 1248–1345) exits 0.
- **No whitespace-only or comment-only hunk.**
  - For each commit, `git diff -w --numstat` equals `--numstat` (races 458/1; M 16/1; H 5/0), and `git diff --check` exits 0.
  - Every comment line sits in a planned hunk. (b)'s two-line comment (H:999–1000) replaces the plan's one inline comment, because PR-156 changed (b).

**4. The five misplacements no witness bites, and the waits that remain, read from the bytes at the tip.**

*(A) The misplacements* (door 4699's finding 6 (i)–(v), plus the plan's named one). The built bytes are in none of these six positions.
- **The plan's named one: (a++)'s re-read placed after the budget.** At the tip M:1276 precedes M:1277.
  - Reach if misplaced: product/1W — W6's schedule, the organ's own claim behind any campus write.
  - Effect: a false `eh_budget` refusal at the cap's edge, with W6 still green.
  - It is the only one of the six a product caller could reach.
- **(i) (c)'s re-read placed after `eh_budget`.** At the tip M:1348 precedes the check (1349) and the budget (1351).
  - Reach if misplaced: fixture only. The organ's permit follows its own claim in one `_intent` transaction, which already holds the epoch's locks, the outbox row and the tenant row, so the permit guard never waits.
  - Effect: a false admission on a lease that expired during the wait (the fence's own clock still refuses entry), or a false budget refusal.
- **(ii) (a)'s or (a+)'s re-read placed between the card lock and the episode lock.** At the tip the re-read follows both locks (1048–1049 → 1053; 1228–1229 → 1232).
  - If misplaced, the only episode-only holder is the page mirror (door 4699 `REPORT.md:84`), which never advances `last_observed_at`.
  - Effect: a stale stamp.
- **(iii) (c)'s pair placed before the outbox lock.** At the tip it comes after (1343–1344 → 1347–1348).
  - Every product outbox holder takes the card and the head row first.
  - Effect: a fixture-only stale stamp.
- **(iv) (a++)'s pair placed before `eh_current_epoch`.** At the tip it comes after (1273 → 1276).
  - In the organ, ROWS already holds the head row.
  - A fixture claim without ROWS would take the tenant row before the head row. That is the inversion σ_W3 measured (finding 5): contention, fixture only. This is more than the door's "stale stamp".
- **(v) (a)'s re-read placed after the INSERT check.** At the tip M:1053 precedes M:1054.
  - If misplaced, M:1054 would compare the DECLARE clock with a `last_observed_at` committed during the card wait: a false `eh_clock_uncertain`.
  - Fixture only: the organ's only attempt INSERT (H:1218–1221) runs under ROWS.

*(B) The waits that remain after each re-read.*
- **Tenant-row `FOR UPDATE` holders:** M:495, 600, 1181, 1276 and 1347, and H:277 and 313. (`git grep -n -i -E "tenants[^;]*FOR UPDATE|FOR UPDATE[^;]*tenants" d1af7320 -- db packages ':!packages/spine/tests'`, exit 0.)
- **Only M and H name the attempt, outbox and permit tables** (`git grep -l`, exit 0, two files).
- **Product callers and what they hold:**
  - `_intent`, `_recover`, `_restore`, `_enter` and `_uncertain` hold `_pre` and ROWS.
  - `_discover` holds `_pre`.
  - `claim_handoff` holds the card and the episode.
  - The confirmation holds the card through its UPDATE (`release.py:52–56`), and the tenant row's KEY SHARE from its first staged INSERT (`release.py:69–71`).
  - Ratify and revoke hold the heads and revocations tables in ROW EXCLUSIVE, which conflicts with `_pre`'s SHARE.
- **(d):** after M:774 no lock is taken.
  - The after-trigger foreign-key KEY SHARE on the tenant row meets holders that either hold the head row (discovery already waited for it at 772) or are serialized by `_pre`.
  - The artifact row is immutable (M:592).
  - Fixture only: a typed INSERT without `_pre`, such as the tests' `_discovered` or `db/apply_harness.py:260`. Effect: a stale stamp.
- **(a):**
  - The INSERT branch's `eh_current_epoch` is re-taken by the organ, so fixture only. Effect: a stale stamp, and M:1165 may record the missed deadline later or with a stale stamp.
  - The UPDATE branch's outbox row (M:1084) is held by every product attempt UPDATE through `_rows`, so fixture only. Its effect is more than the plan's "stale stamp" (see A2): by reading, M:1103 can falsely refuse a `not_seen` as `eh_observation_binding`.
    - `box` is read after the wait (M:1085).
    - The observation is stamped by `eh_observation`'s own fresh clock (M:994).
    - `moment` is from before the wait.
  - There is no false reason: M:1160 compares with `initial`.
- **(a+):** after M:1232:
  - The INSERT branch and the mirror returns use no clock.
  - M:1266 and the pending/cancelled branch (M:1284–1317) take no lock before they use the clock.
  - The claimed branch's waits precede (a++).
  - The staged facts' tenant KEY SHARE is already held, or waited behind a held head row, for product callers.
  - Fixture only (W2's cancellation). Effect: a stale stamp.
- **(a++):** after M:1276, `eh_budget` re-takes the lock, and the staged facts meet a tenant row and a card this transaction holds. Nothing remains.
- **(c):** after M:1348 only after-trigger foreign keys remain: the attempt row (held through ROWS or inserted), the tenant row (held) and settings (immutable, M:89).
  - Fixture only.
  - Effect: a stale `reserved_at`, and an `enter_before` shortened by the wait. The budget at 1351 already counted with the fresh clock.
- **(b):** nothing remains after its UPDATE.
- **Two workers on one campus** serialize on the head row in ROWS before any guard runs.
- **Result: no remaining wait is reachable by a product caller, with one worker or with two. No finding.**

*The false refusal at the cap's edge, after (a++).* The claim is right, by reading.
- M:1276 locks the tenant row and re-reads the clock before `eh_budget(NEW.tenant_id,moment)` at M:1277.
- `eh_budget`'s own `FOR UPDATE` (M:1181) re-takes a held lock, and its count (M:1182–1183) is a plain read. Nothing lies between the reading and the window.
- The permit guard is the same (M:1347–1351).
- It is not witnessed: that needs about 70 s of real wait (PR-155 (2)). W6 witnesses the same variable through the lease stamp.

**5. The sabotages, re-applied by me. Every red is where the maker says. F1 and F2 are right.**
- **Procedure.** For each σ:
  - `git apply` the maker's `sigma_<W>.diff` to the clean tip;
  - `cmp` the resulting `git diff` against that file: exit 0 every time;
  - run the seven;
  - `git checkout -- M H`.
  - Every log ends `restored: porcelain lines 0` / `git diff --quiet exit=0`.
- The maker's copies in C are byte-identical to the originals in `S/4717` (`cmp` exit 0 for all eight).

| σ | run | red |
|---|---|---|
| W1 | 18.157 s, failures=1 | W1 `Tuples differ: ('manual_required', 'clock_uncertain', True) != ('queued', None, True)` |
| W2 | 17.789 s, failures=1 | W2 `('23514', 'eh_clock_uncertain', …) is not None`; W6 green |
| W3 | 18.126 s, failures=1 | W3 `('55P03', None, 'LockNotAvailable', 'canceling statement due to lock timeout') is not None : the race was not run: the locker did not commit`; W3b green |
| W3b | 17.934 s, failures=1 | W3b stamp, 0.571 ms; W3 green |
| W3r | 17.850 s, failures=2 | W3 stamp 3.521 ms and W3b stamp 9.543 ms |
| W4 | 17.906 s, failures=1 | W4 stamp, 3.120 ms |
| W5 | 18.053 s, failures=1 | W5, the cycle sentence |
| W6 | 17.960 s, failures=1 | W6 stamp, 5.402 ms; W2 green |

- **F1 is right, and the words are worse than the maker says.**
  - Under σ_W3, W3's first assertion (`seen`) passed: the race did run.
  - The waiter's permit guard held the tenant row `FOR UPDATE` while waiting for the head row that the locker holds in ROWS. On release, the locker's attempt INSERT needs KEY SHARE on that tenant row, so each waits on the other.
  - The locker's `_pre` `lock_timeout` (H:212, 250 ms) fires before the deadlock detector.
  - So W3 caught a real defect of the σ: a lock-order inversion that fails a lawful concurrent ROWS holder. That is not W3's named failure mode, and W3's message calls it "not run", which is untrue.
- **F2 is right, generally, by reading.**
  - In the permit guard the head-row wait (inside `eh_current_epoch`) comes before the tenant-row wait, unless the tenant lock moves ahead of the epoch, which is σ_W3's inversion.
  - So any re-read placed before the head-row wait also precedes the tenant-row wait. W3's stamp can go red only together with W3b's, and σ_W3r measured exactly that.
- **Signal under the doctrine.**
  - §1 defines signal against E\* only: (S1) a one-hunk σ reddens T, and (S2) E\* stays green on it.
  - W3 meets (S1) twice: σ_W3r at its stamp, and σ_W3 at its locker assertion.
  - §1, §3 and §8 define REDUNDANT only against an end-to-end test. No rule demotes a witness because another non-E\* witness reddens on the same σ. By the doctrine's letter, W3 carries signal on hunk (c).
  - (S2) was never measured: E\* was not run on either σ.
  - §8.1's "fixture-red is not signal" does not remove σ_W3's red, because the locker fails from the sabotaged product's lock order, not from a fault in the fixture.
- **What the unit should claim about W3:**
  - W3's stamp assertion is bitten by (c)'s re-read placed before the epoch's locks, jointly with W3b (σ_W3r).
  - W3 alone reddens when (c)'s tenant lock moves before the epoch's locks — a lock-order inversion its locker reports as 55P03.
  - It should not claim that W3's stamp has a σ of its own.
- **What is owed: words only (A1).**
  - W3's docstring σ line (races tip :2534) is true but silent on where the red lands.
  - Its locker message (:2547) calls a race that ran "not run".
  - No different σ and no new test is owed.

**6. W1p, re-run by me on all four trees.**
- I ran the maker's script with exactly two lines changed: lines 23 and 27, worker 4717 → 4719 and the port to 10220. `diff` shows nothing else.
- Each reverted tree came from the maker's diff: `cmp` exit 0, applied uncommitted, then restored to 0 porcelain lines with `git diff --quiet` exit 0.

```
W1p cured: false clock_uncertain 0 of 10 run, 0 not run
W1p rev_a: false clock_uncertain 0 of 10 run, 0 not run
W1p rev_b: false clock_uncertain 0 of 10 run, 0 not run
W1p rev_ab: false clock_uncertain 10 of 10 run, 0 not run
```

- The not-run count is honest. In all 40 trials `seen` was true and neither the claim nor the waiter raised an error; each log reads `trials recorded 10 of 10; unittest errors 0 failures 0`.
- The rev_ab numstat is M 0/3, H 0/5.
- **Cured tree:** every episode ended `queued`/null/`recovery_pending` true, cause `callback_error`, with facts `owner_claimed` → `outcome_observed`, the second 23.5–28.7 ms after the first.
- **rev_ab:** every episode ended `manual_required`/`clock_uncertain`, with `outcome_observed` 2.5–3.2 ms before `owner_claimed`.

**7. What a person sees, driven at the tip. As the plan says.**
- `S/4719/drive_4719.py` borrows the committed apparatus and runs W1's schedule twice on fresh fictional campuses:
  1. with W1's fixture waiter;
  2. with the organ's own `_uncertain`.
- It then logs in as the fictional `dean-rivera` and reads `GET /api/console/cards/{card_id}/emergency-handoff`. Result: `Ran 2 tests in 16.967s`, `OK`.
- **Through the product's own read, both trials:**
  - HTTP 200, `phase` `queued`, `manual_reason` null, `recovery_pending` true;
  - owner `dean-rivera` `active`;
  - one attempt `status` `prepared`, `outbox_state` `reconcile`;
  - eligibility `eligible`.
- **Read from the store beside it,** because the route carries neither: the attempt's `uncertainty_cause` is `callback_error`. The staged ledger after the start is `owner_claimed` then `outcome_observed`:
  - .228120Z → .249300Z (+21.2 ms) in trial 1;
  - .595015Z → .619950Z (+24.9 ms) in trial 2.
- Stamps rise, no `manual_required` appears, and `last_observed_at` equals the `outcome_observed` stamp.

**8. Checker changes: nothing but additions, plus one words-only sentence. No bypass door and no register entry are owed (doctrine §6).**
- **Commit 1 has two hunks:**
  - `@@ -1636`: the class docstring's last line `AM2-W4 S2's refused-current arm."""` keeps its words and gains four lines of the dated sentence;
  - `@@ -2262`: 453 lines inserted after E-W7b and before the PR-125 (3) rule.
- **Commit 2 changes no test** (`git diff --quiet 2f44eb37 d1af7320 -- packages/spine/tests` exit 0).
- **No incumbent is changed by shadowing** (checked by AST):
  - the base class has 25 members and none of the 21 new names;
  - the tip has 53 members with no duplicate;
  - there is no subclass;
  - no new name is a `unittest.TestCase` attribute.
- **P-W2's docstring is untouched,** as PR-156 A1 decided.
- **The `40 of 40` is carried exactly.**
  - W1's docstring holds the plan's A2 sentence byte-exact (count 1). The other planned docstring sentences are exact too; W3's appears twice, for W3 and W3b.
  - "40 of 40" traces to investigator 4703's `REPORT.md:8`, with the organ's `H._uncertain` as the waiter (`:97`).
  - "1 of 1 by door 4699" traces to door 4699's `REPORT.md:108`.

**9. The maker's drafted landing paragraph: five clauses are untrue or incomplete.**
1. "stamps 1.9–10.1 ms before the commits they waited behind (W3, W3b, W4, W6)": for W3 and W4 the comparison is with the locker's `attempt_prepared` stamp, not its commit, as their own messages say. "Commits" is true only of W3b and W6. The range matches the maker's log; mine is 1.856–10.580 ms.
2. "Each hunk's sabotage turns exactly its own witness red": true of the seven recorded σ, but it omits F2.
3. "0 of 10 on the cure; 0 of 10 with (a) reverted; …": drops PR-156 A2's form, "0 of 10 run, 0 not run".
4. "What remains, all fixture-only and each a stale stamp": untrue for two of its three bullets, and imprecise for the third.
   - The cap-edge false refusal is neither fixture-only (it is W6's product/1W schedule) nor a stale stamp. It does not remain either: the cure closes it by reading; only its witness is missing.
   - The "five misplacements" are not behaviour of these bytes (finding 4A). Their effects would include false refusals and an inversion.
   - The waits bullet includes one fixture-only false refusal (M:1103).
5. "waits behind any other ROWS holder on the campus": omits "and behind a claim or confirmation holding the card", which the commit message and plan A6 carry.

Everything else is true of the bytes:
- the four DECLARE clocks at the base (M:762, 1033, 1216, 1320);
- the organ's false absorbing reason (my rev_ab run, 10 of 10);
- the cure's three bullets, and the lock order unchanged;
- the signature kept;
- red with no ERROR, then green;
- W3's σ through 55P03;
- the four W1p counts;
- E-32 is not this unit's.

**10. Runtime and partition.**
- **The races module's wall:**
  - base (clean `ca85a7df`): `Ran 50 tests in 381.639s`, real 382.19;
  - tip: `Ran 57 tests in 384.692s`, real 385.18;
  - difference: +3.05 s. The maker measured +0.45 s. Both are within this loaded machine's noise, and the seven cost about 2.3–2.5 s.
- **The partition.** `partition(discover(), 6)`, imported read-only from `git archive` copies of `evals/statespec_shards.py` and `packages/spine/tests` for each tree, with `SPINE_TESTS_ROOT` set to the copy:
  - identical at base and tip: 153 modules, shards 26/26/26/25/25/25;
  - races in shard 1 and `test_governed_handoff` in shard 6; races is not in HEAVY;
  - equal to the maker's `shards_tip.json`.
- No test module enters shard 6; only the product hunks its modules exercise change there.

**11. Bound and sealed files: unchanged.**
- `git diff --quiet ca85a7df… d1af7320… --` over the 14 files in `tools/stranger_sources.json` exits 0:
  - `packages/spine/tests/{__init__,db_util,local_tsa,stranger_capture,test_capability_ledger,test_journey_1…5,test_living_loop,test_third_party_verifier}.py`;
  - `tools/stranger.py`;
  - `verifier/verify_libration_export.py`.
  - The JSON itself is unchanged.
- The same check over the brief's 15 sealed paths exits 0. All 29 files exist at the tip (`git cat-file -e`).
- `tools/session.py:108–121`'s SEALED (12 paths) is a subset of the 15.

**12. Volumes.** `docker volume ls -q` now lists seven ids. Six have no live container:
- **Four have no container at all:** `7e6cf19d…`, `9cd26430…`, `b68ff35d…`, `d79c49f5…`.
- **Two belong to containers that exited two weeks ago:** `892c55f8…` (`spine-intake-test-pg-1019`) and `d8b0b02e…` (`spine-intake-test-pg-732`).
- **The seventh, `d70fbfd1…`, is new since my first snapshot.** It belongs to the running `spine-intake-test-pg-4718`, maker 4718's container, which I did not touch.
- None is mine, and I removed nothing.
- My own container's volume (`e161d5e5…`, seen mid-run) is gone.
- The maker's missing `4b1df234…` is absent, as its report says. The first six match the maker's `volumes-after.txt`.

## BLOCKING
**None.**

## Advisory
- **A1. W3's words should say where its sabotage bites.**
  - The docstring σ line (races :2534) should state two things. The planned σ, (c)'s pair before `eh_current_epoch`, reddens W3 through the locker's 55P03, a lock-order inversion. The stamp assertion is reddened only together with W3b, by σ_W3r.
  - The locker message (:2547) calls a race that ran "not run". It could read "the locker did not commit after the waiter was observed".
  - This is words only; no σ or test is owed.
- **A2. The plan labels (a)'s UPDATE-branch outbox wait "a stale stamp", which is incomplete.**
  - Under that fixture-only wait, M:1103 can falsely refuse a `not_seen` as `eh_observation_binding` (finding 4B).
  - No product caller reaches it.
  - The record should read "stale stamp or false refusal, fixture only".
- **A3. Correct the landing paragraph's five clauses (finding 9) before the landing body is written.**
  - The cap-edge refusal is closed by reading and has no witness.
  - The misplacements are absent from the bytes, and this door checked them by reading.
- **A4. The class docstring's dated sentence says more than the seven witnesses hold.**
  - It says "each store guard reads its clock after the locks it waits behind".
  - Fixture-only waits remain after every re-read except (a++)'s.
  - Better: "after the waits these witnesses construct". Words only.
- **A5. Door 4699's finding 6 (iv) is more than a stale stamp.**
  - (a++)'s pair placed before `eh_current_epoch` would take the tenant row before the head row for a fixture claim. That is σ_W3's lock inversion.
  - It is not present in the bytes. Noted for the record.
- **A6. `_uncertain` now raises `TypeError` if its attempt is missing** (`fetchone()[0]`, H:1002). At the base, the UPDATE matched 0 rows silently.
  - By reading it is unreachable:
    - `_enter` calls it only for an attempt whose B committed with an observed ACK;
    - DELETE is refused (M:1037);
    - `_pre` asserts the tenant first.
  - Noted only.

## Could not verify
- The doctrine's (S2) for σ_W3 and σ_W3r: E\* was not run on either.
- The false refusal at the cap's edge, and all six misplacements: by reading only. No σ was run for them.
- CI's Python 3.12: I ran 3.14.3.
- Reach in real operation (PR-142 (4)): not observed in the product for W3, W4 or W5.
- The tenant-row grep can miss a lock spelled across lines or in another form.
- The seven witnesses' own `--durations` (the maker's 2.253 s) and shard 1's whole wall: not measured.
- Who removed the maker's volume `4b1df234…`: I cannot attribute it.

## Closure
- **Container absent.** `docker ps -a --filter name=spine-intake-test-pg-4719` printed nothing; `stop_db`'s `docker rm -f -v` ran at each class cleanup.
- **Volumes by id:** as in finding 12. None is mine, and nothing was removed by me.
- **No process of mine.** `pgrep -fl "4719/"` exits 1, and `lsof -iTCP:10220` exits 1.
- **Scratch worktree removed.**
  - It was clean at `d1af7320` (0 porcelain lines).
  - `git -C W2 worktree remove S/4719/wt` exited 0.
  - `worktree list` holds no 4719 entry, and the path no longer exists.
- **Tips untouched.** W2 is at `ca85a7df` with 0 porcelain lines, and `claude/gh-e27-cure-4717` is at `d1af7320`.
- **Nothing touched outside `S/4719/`.** I never ran anything from, or wrote to, the maker's worktree or C. I touched no other agent's container.
- **What remains under `S/4719/`:**
  - the scripts: `run_sigma.sh`, `run_modules.sh`, `run_w1p.sh`, `cmp_plan.py`, `shards_4719.py`, `e27_w1p_evidence_4719.py`, `drive_4719.py`;
  - the logs: `c1_witnesses.log`, `c2_witnesses.log`, `sigma_<W>.log` plus `.applied.diff`, `w1p_{cured,rev_a,rev_b,rev_ab}.{log,jsonl}`, `tip_*.log`, `base_test_governed_handoff_races.log`, `tip_archmap_check.log`, `drive.log`, `modules_progress.txt`;
  - `shards_{base,tip}.json`, `part_{base,tip}/`, `volumes-{before,mid,after}.txt`;
  - read copies of M, H and the races module at base and tip.
- **Last clock read:** 08:43:40 IST.

SAFE
