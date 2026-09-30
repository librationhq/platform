*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from door 4687's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4687 re-judgment: the SMS distress plan as amended (Amendment 1)

## Basis
- **Who, and what I read.** Door 4687, Claude Opus 5.5 (the effort setting is not observable to me). I read:
  - `…/scratchpad/4683/PLAN-AMENDMENT-1.md`, whole;
  - PR-127 and PR-128, whole (`PRESUMED_RULINGS.md:1421`, `:1429`, records checkout).
- **What I measured on.**
  - A fresh detached worktree `…/scratchpad/4687/wt2` at `276fde735d2e0a0aef960a2f956c703a3ca380c2`.
  - I added it through my own continuation worktree's path, which is the same repository: `git-common-dir` = `~/Work/Libration AI Platform/.git`. Nothing was run against the platform-landing checkout or its path.
  - Worker 4687, container `spine-intake-test-pg-4687`, runs as `SPINE_TEST_WORKER=4687 PYTHONPATH=wt2 python3 -P …`.
  - I reused my earlier scratch scripts: `apply_hunk.py`, and `sigma.py` with σ4 added. The new drive is `drive_w2a.py`, which imports `test_governed_handoff as gh` and copies no product code.
- **What the base change means for the first judgment.** The base sha is unchanged: my first measurements were on this same `276fde73`, which is now integrated and doored SAFE (PR-127). They therefore stand as measurements of the integrated tip.
- **Closure.**
  - `git worktree remove --force …/wt2` → exit 0; `worktree list | grep -c 4687` → 0.
  - No `pg-4687` container remains.
  - The four dangling volumes on the machine were created 2026-09-12 to 2026-09-15, not in my window.
  - Before removal, `git status --porcelain` on wt2 printed nothing.

## The five points
**1. B1: CURED.** The amendment's construction differs from what I measured before. Before, I measured σ4 against journey 1's ordinary texts; W2 had no fourth card then. So I measured the amended W2 as written: four cards on one isolated campus.
- (a) A danger text through the webhook, from `+15550149`.
- (b) The mixed direct fixture.
- (c) The report-less engaged card.
- (d) `POST /webhooks/sms/inbound` from `+15550150`, body "The fictional study lamp needs a new shade <label>". The drive asserts from the store that its overlay is `none` before the beat, as a FIXTURE assertion. The taken set `== {a}` is the WITNESS assertion.

| run | result | taken | where it failed |
|---|---|---|---|
| base, no arm | `Ran 1 test in 21.594s` / `FAILED (failures=1)` | `[]` | the WITNESS assertion (`set() != {a}`, as the amendment says); (d)'s fixture held: `admitted False`, overlay `none` |
| the arm | `Ran 1 test in 22.022s` / `OK` | `['a_danger_sms']` | — |
| σ1 | `FAILED` | `['a_danger_sms','b_mixed']` | the WITNESS |
| σ2 | `FAILED` | `['a_danger_sms','c_reportless']` | the WITNESS |
| σ3 | `OK` | — | not W2's σ; W3 refuses it, measured before |
| **σ4 (drop `AND c.overlay='engaged'`)** | `Ran 1 test in 20.407s` / `FAILED (failures=1)` | `['a_danger_sms','d_ordinary_sms']` | **the WITNESS assertion** (`AssertionError … : WITNESS: the taken set`); (d)'s fixture held (`overlay before beat: none`); 0 lines containing `FIXTURE` in the σ1, σ2 and σ4 logs |

**σ4 now reddens W2 at an assertion of the witness, not at a fixture.**

**2. The §2 corrections, against the bytes. All TRUE.**
- `spine.delivery_projections` is the one delivery truth (0070's header; 0070:139 drops `spine.deliveries`). My W1 drive's count on it returned 0 at the tip.
- The indentation (four and eight spaces) is `sweep`'s own; my `apply_hunk.py` used it and it parsed on every run.
- `cls.api` is needed: `handoff_fixture` builds `TestClient(case.api.app, …)`.
- The anchors: `BEAT_SECONDS` at worker.py:343; the legacy test at test_governed_handoff.py:1818; its `member_sms` literal at :1823; C-W3's docstring lines at :3485 and :3489.

**3. The §3 decisions.**
- D6 is FIRST, and D3's comment text is true: no product path changes a card's reports or moves an SMS-only card's overlay, and the guard derives every value under the card lock.
- **`recovered`: the amendment's wording is TRUE.** `_recover` is called only by pass 3's arms 1 and 2 (handoff.py:1500, :1503). It counts `recovered += 1` once per appended lookup (:1095, :1107), and nothing when there is no lookup or the store differs. `_restore` appends a lookup (:1143) and counts nothing for it. A `not_seen` answer then leads to a restoration, which is counted in `restored` (:1148). Other answers return with no count.
- **`held.drift`: TRUE in its first clause, NOT TRUE as written in its second.**
  - True: `_drift` counts `held.drift` exactly when `_state` returns None (:1028-1029). It is reached only through `_isolated`'s classify path, for `eh_entry_authority`, `eh_entry_claim` or a `_MOVED` refusal (:1398).
  - Not true: "with a reason the row is manualized and counted in `manual`". `_state` manualizes only when the reason is not None, is not `'human_confirmed'`, and the re-read phase is live or seam-manual (:1012). `eh_invalid_reason` returns `'human_confirmed'` once the card's overlay is `handoff_confirmed`, and returns the stored reason for an episode already `manual_required` for a non-recoverable reason (0127, `eh_invalid_reason`'s first two lines).
  - So a re-read that finds the episode confirmed, or already manual, writes nothing and is counted in no key. By reading, a human confirmation or a second worker committing between the refused move and the re-read reaches this. See A1 for the exact replacement.

**4. What the founder is told.**
- **S1: TRUE.**
  - Cards bound the intake rate, not pages.
  - A backlog pages 20 per beat: W3 measured 20 discoveries per beat, and W1 measured a page in the same beat as its discovery.
  - 25 pages went out in one beat within 0.184 s after a contact was configured (W4).
  - Option (b) does not bound that burst.
  - The open list is oldest-first with limit 50: `ORDER BY origin_at,episode_id` in `read_handoffs`; the route default is `limit: str = "50"` (console_api.py:3538).
  - One overstatement, which began in my own report: see A6.
- **§0.2's detail: TRUE.** Arm 1 pages every open escalation task after hours (paging.py:204-222). The four kinds are at escalation.py:188, :204, :242 and :306. The urgent approval clock is still 30 minutes: 0118 re-ratified 0115's pair, and "the numbers stood".
- **S3 extended: TRUE in the ordinary state; one condition is missing (A2).**
- **Option E: stated fairly as to mechanism and cost, but "canon-preserving" is generous (A3).**
  - Nothing at the store resists E: `redirect.contact_attempted` is already in 0002's registry (:72); the statespec's `overlay_contact_attempted` already admits `engaged`; `eh_event_shape_guard` constrains only the governed variants.
  - The mechanism and cost as stated are therefore fair, and no migration is needed.
- **The web analogue: named rightly; its parenthetical conflates two cases (A4).**
- **"The person who texted is seen by a human on call": an overclaim without its conditions (A5).**

**5. Does the amendment introduce anything that would make a maker build something wrong, unlawful or unwitnessed?** Nothing in behaviour, security or witnessing.
- The four-card W2, the five σ runs, the commit split and the docstring edits are consistent with the bytes.
- C-W3's edit is words only.
- `sweep`'s first docstring line is kept, so the map does not move (`archmap --check`, measured with the arm, before).
- The one wrong thing it would have a maker write is the `held.drift` sentence in point 3, which is a docstring defect, not behaviour (A1).

## BLOCKING
**None.**

## Advisory
- **A1. Adopt an exact `held.drift` sentence before the maker is briefed.** As written, the second clause repeats the defect it corrects.
  - Suggested wording: "`held.drift` counts a row refused `eh_entry_authority` or `eh_entry_claim`, or whose authority moved, only when the re-read under the locks finds no guard reason. With a reason, a row still live or seam-manual is manualized and counted in `manual`; a re-read that finds it confirmed or already manual writes nothing and counts it in no key."
  - Optional clarity for `recovered`: "…the restoration arm's own lookup is appended and counted in no key; a restoration it permits is counted in `restored`."
- **A2. S3 (my own omission, corrected).** A reserved word inside a longer text gets neither the redirect-first reply nor a hold only while the safety line is not elevated. When the understanding breaker elevates it (`elevated`, app.py:812, :823), every reply leads with the redirect, but still with no hold and `emergency_redirect: false`.
- **A3. Option E touches ruling ④.** Ruling ④ reads "Auto-attempt, human handoff" (release.py:2). E makes this channel's attempt a human act. It keeps §5.8's enumerated order and the confirm CAS, but it changes who performs the attempt. Tell him that beside "canon-preserving". Also tell him that E needs no migration at the store (point 4).
- **A4. The web analogue is two cases.**
  - (i) An admitted web report whose render callback never arrives: contract 4650 §1's visible exclusion, under no founder hold.
  - (ii) A queued web report, which can never render: G-A4-a's queued half, behind the queued-render hold.
  - The parenthetical reads as if they were one.
- **A5. Qualify "the person who texted is seen by a human on call".** It is true on a fictional campus with an on-call contact configured.
  - With no contact, the episode is visible in the open list as `unconfigured_contact` and nobody is pushed (measured: journey 1's ③).
  - On a real campus nothing is discovered: the enclosure, `not_fictional`.
- **A6. "'Accumulated' means every SMS distress card ever texted" is precise only for a campus that has never had a contact (this came from my own report).** Precisely:
  - It is every SMS distress episode discovered while no contact existed.
  - Pass 1b has no age bound, so the first backlog is the deploy itself: every engaged SMS-only card already on the campus, however old and including cards texted before the unit landed, is discovered 20 per beat, and paged at that rate where a contact exists.

## Could not verify
- **The `held.drift` edge cases (A1).** Established by reading only; I did not drive a confirmation or a second worker into the drift re-read.
- **Option E's cost.** Beyond reading the store's guards, the registry and the statespec action, nothing was built or run.
- **The maker's actual docstring texts and C-W3's edit.** Not yet written; judged as words in the amendment only.
- **W1, W3, journey 1 and the E\* subset.** Not re-run in this pass. They were measured at this same sha in my first judgment, and the amendment changes none of their construction except W1's leg 11 table, which was measured there.
- **CI timings, and the full oracle now running from W2.** Not observed.

SAFE
