# DOOR REPORT — M-4, journey rehearsal 2 of 5: Operator, accepting responsibility (door 4552; the maker was 4545)

Door: Opus 5.5 (xhigh), worker 4552. I made none of this unit. I spawned no agents. I wrote only in my throwaway worktree (sabotages, each restored), in `<scratchpad>/4552/` and in this report; `<scratchpad>` is `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad`. My only container was `spine-intake-test-pg-4552`. Before any command chain I read the brief whole, `exchange/THE_HANDOFF.md` §2, §3, §5, §8 (with §8.8), `exchange/TESTING_DOCTRINE.md` whole, the maker's brief and the maker's report whole.

## The tip and the bytes

- **The tip.** `git fetch origin claude/m4-j2-operator-accepts-4545 main` then `git rev-parse origin/claude/m4-j2-operator-accepts-4545` → `497263afc8e62bb27a55610f81a1cfedb46ffff8` (the brief's tip). `git log --oneline d96e4277..497263af` → one commit, `497263af test: essential journey 2 — …`; `git rev-parse 497263af^` → `d96e4277c8b1bf72ea762a0dcefe0bf117b00764`. `origin/main` read `94a280e3…` at 11:42:28Z (`date -u`): main has moved past the base (the maker's open concern 1 holds; the landing must be re-cut).
- **The worktree.** `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree add --detach <scratchpad>/4552/wt 497263af…` → `HEAD is now at 497263af`.
- **The diff.** `git diff --stat d96e4277 497263af` →
  `ARCHITECTURE_MAP.md | 3 +-` · `.../spine/tests/test_journey_2_operator_accepts.py | 792 +++` · `2 files changed, 794 insertions(+), 1 deletion(-)`. `--numstat`: `2 1 ARCHITECTURE_MAP.md`, `792 0 packages/spine/tests/test_journey_2_operator_accepts.py`. Only the module and the map.
- **The map.** `python3 tools/archmap.py --check` at the tip → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. The map's diff is the count line (`131 files … 125 match` → `132 files … 126 match`) and one added line, `` - `test_journey_2_operator_accepts.py` ``.

## The legs

I read the module whole (792 lines) and every reused helper it borrows from `test_living_loop.py` (`_sign_in` :665, `_report` :671, `_notice_of` :608, `_work_orders_of` :544, `_authority` :2392, `_skeptic` :2498, `tearDownClass` :477). Line numbers below are the module's at `497263af` unless a file is named. "Organ" means an HTTP route driven through `TestClient(app)` or `worker.beat` (the worker's own entry, called in-process with the real campus window); "seam" means a library call or a fixture act.

| leg | property (asserted at) | refusal (asserted at) | organ or seam | verdict |
|---|---|---|---|---|
| ① the routed card (J-2) | BEAT 1 `(understood, drafted, workorder.drafted) == (1,1,1)` :352-354; card `(active, owner_assigned)` :355; the draft notice is `('draft', 'seat-loop-desk')` :357-362; one work order, `linked`, `their_ref == wo_id` :363-364; in the verified bundle `route.resolved.owner_ref == DESK` :713-715 | the next beat drafts 0 orders, opens 0 routed clocks, sends 0 pages; still one order :370-376 | organ: `worker.beat` (`_beat` :291-306), the real window (`assemble_window` over 0119's row, `after_hours` asserted :342-345). Seam: the model call is the living loop's stub (`_confident`, disclosed :82-84) | **holds** (s01 RED :360, s02 RED :352) |
| ② unavailable staff (J-2.unavailable) | BEAT 1 `routed_tasks == 1`, `pages_sent == 1` :368-369; the lane shows the page `(card, 'escalation_task', 'seam', 'loop-oncall')` via `GET /dispatch` :393-397; `page.sent`'s key set has no member key :708-712; a named seat answers: `{"page_id", "acknowledged_by": "dean-rivera"}` :452-454 | a body on the ack 422 :450-451; a second ack 409 :455; the task still listed after the ack :456-460; resolve 200 then 409 :502-505; `resolved_by == 'r-okafor'` read off the row :506-510 | organs: `worker.beat` (escalation and paging sweeps), `POST /pages/{id}/acknowledge`, `GET /stale`, `POST /stale/{id}/resolve`. Seam: channel `seam`, nothing delivered (disclosed :64-65) | **holds** (s03 :368, s04 :369, s05 :709, s06 :458, s07 :455, s25 :505 all RED). The product observation is measured below (A1) |
| ③ the interrupted session (J-2.interrupted) | `Set-Cookie` carries `Max-Age=43200`, `HttpOnly`, `SameSite=strict`, `Path=/` :388-390; signing in again restores the act (:448, then assign 200 :470-471) | `{no cookie, aged, forged}` → one `(401, flat text)` set :408-413 and zero assignments :414; the left seat's `whoami` 401 :418-429; after logout the client is 401 and the copied token 200 (the seam witnessed) :434-444 | organs: `login`, `whoami`, `logout`, `assign`. Seams, named in the docstring: `session.mint_token` for the aged token :405-406; the directory `UPDATE … active = false` :422-424 | **the "forged" refusal is faked by shape (B1)**: the forged token (:407) changes the payload's first character, which the JSON parse refuses whether or not the signature is checked; with the HMAC check deleted (m01) the module is GREEN. The rest holds (s08 :410, s09 :427, s10 :390, s11 :438, s12 :410 RED) |
| ④ acceptance (J-2) | assign 200, `assigned_by == dean-rivera` :470-471; reassign `reassigned_by == dean-rivera` :487-489; `r-okafor` acknowledges 200 :494-497; card `(active, acknowledged)` :498; rows `[(ops-lead, reassigned), (r-okafor, assignee_acknowledged)]` :499-501; in the chain `assign.acknowledged` under `r-okafor` :741 and `assign.reassigned` from ops-lead to r-okafor :760-762 | `assigned_by` in the body 422, a ghost 409, a left seat 409 :463-467, none written :468-469; a second assign 409 :472-474; the dispatcher acknowledging 403 :476-478; a blank reason 422 :485-486; the redirected-away row 409 :490-492 | organs: `POST /cards/{id}/assign`, `POST /assignments/{id}/acknowledge`, `POST /assignments/{id}/reassign` | **holds** (s13 :467, s14 :476, s15 :734 RED). "Anyone but the assignee" is probed with one seat; see A10 |
| ⑤ the ten acts with no screen (J-all.inaccessible; J-1.ambiguity) | each act through its route and what it moves: instruction column and `typed_by` :516-532; close → `work_done` :548-553; attest → `verified_resolved` :554-556; correction `issued_by`, sealed after a beat :571-574; confession `(approved_by, authorized_by) == (dean-rivera, ops-lead)`, flies to Okafor :583-594; ratify → `triaged` → routed :613-617; withdraw → `withdrawn` :621-628; route → `owner_assigned` :640-642; not-campus → `closed_not_campus` :658-661; reopen → `reopened_for_correction` :662-664; the web scan equals exactly the four lane routes :671-679 | ratify 401 / 422 :609, :611-612; manual route on A 409 :637-639; not-campus 401 :654-656; attest before done 409 :543-544; correction miss 404, id not echoed :567-570; confession past expiry 422 :580-582, second 409 :590-591; reopen of A 409 :650-652; close `fixed` 422, second close 409 :546-552; withdraw of a draft 409 :621-622; instruction after signature 409 and the line stands :525-532 | organs: the ten routes and `worker.beat`. Seam: the screen check is a text scan of `web/src` (ceiling disclosed as `ponytail:` :668-670) | **holds, except the correction's "not on the card" refusal (B3)**: m11b is GREEN. RED: s16, s17, s18, s24, s26 (as an ERROR), s27, m02, m09, m10 |
| ⑥ the stranger (J-2, J-all.privacy) | `_skeptic` (test_living_loop.py:2498-2531): the route's export bytes to a file, the CLI in its own process with `--ca` and `--head`, exit 0, `GREEN:`, `head pinned and reached`; card A's 19 words in order :693-707; the exact list of 23 human-act tuples :721-759 | the four cookieless GETs answer ③'s flat text :684-688; the re-attributed copy through the same CLI, same pins: exit 1, `RED [canonical]` :766-788 | organs: `GET /cards/{id}/export` (and three other GETs), `worker.beat`, the published CLI in a separate process | **the verifier legs hold** (s21, s22, s23, m04, m05 RED); **the exact list is blind to a human-act word outside the story's fifteen sealed under the machine's name (B2)**: m07 is GREEN |

**Faked legs.** No stub stands in for a mechanism that exists, beyond the three the docstring names (the model stub, the fake SMS wire, the local test-TSA) and the three acts it names as neither route nor beat: the lifted campus, the directory's mid-story update, and the aged token minted through `mint_token`. Two refusals would pass on a system without the guard their words name: ③'s forged token (B1) and ⑤'s correction miss (B3). ⑥'s exact list would pass on a system that seals a human act outside its fifteen words under the machine's name (B2).

**"Not walked" against the ledger rows** (`exchange/CAPABILITY_LEDGER.md` at the tip: J-2 :218, J-1.ambiguity :223, J-all.inaccessible :224, J-2.interrupted :226, J-2.unavailable :227, J-all.privacy :230; J-1.outsider :233).
- **Walkable and left out, both disclosed:** J-2.unavailable's assignment ack clock (`assign.stale_escalated`), walkable with a real wait of at least a minute (`AssignIn.ack_minutes` is `gt=0`; the route computes the deadline from the wall clock); the docstring says "This rehearsal does not sleep", and the maker's report says "Nothing is missing; this was my choice". J-1.ambiguity's abstention, "walkable and not walked" in the docstring's own words. Both are witnessed elsewhere at other seams (`assign.stale_escalated` appears in `test_assignment.py`, `test_assignment_words.py`, `test_stale_clock.py`). The docstring's header over the list says "the tree cannot walk them in one story" (A4).
- **Unwalkable and correctly not claimed:** the delivered page (0120's CHECK admits only `seam`), the backups and the shield officer's backup seat, server-side revocation (witnessed as absent), screens and any AT run (pinned absent), the CMMS vendor, card D's return (ruling 117), card A's terminal.
- **J-all.privacy** is hedged rather than listed: "Privacy is claimed only as far as it is asserted" (:93-97). The row's unwalked parts (RLS and the tenancy guard, the shield's read half, the shred home, the elevation producer) are not named in the list (A8).
- Nothing unwalkable is claimed as walked.

## The sabotages

**Method.** The driver is `<scratchpad>/4552/sab.py` and is never committed. It reads the maker's 27 hunks from the maker's own driver (`<scratchpad>/4545/sab.py`, its `SAB` table evaluated from source, not retyped). Each hunk is planted only if it matches exactly once; all 27 and my first ten matched once in a dry pass. m11, m12 and m11b were added later and checked the same way when planted: the driver refuses any hunk that does not match exactly once. For each hunk it plants, runs the module alone on worker 4552 and records the run line. It records the module line where the failure surfaced: the last `test_journey_2_operator_accepts.py", line N` in the traceback, with N mapped to the code block it sits in. It restores with `git -C <wt> checkout -- <file>` and proves `hash-object == HEAD:<file>` and zero `status --porcelain` lines before the next hunk. The logs are `<scratchpad>/4552/sab-maker.log`, `sab-mine.log` and `sab-extra.log`, with each run whole in `runs/<name>.run.txt`. The table rows are generated from the logs by `table.py`, not typed. A session cookie in s10's failure line is replaced by its class.

**Where "at the leg claimed" is read.** A code block is not always the leg that claims the property. The page's answer (②) is exercised inside the ④ block, and the chain-level witnesses of ②, ④ and ⑤ sit in ⑥'s block. So each row names both: the leg the docstring's red-first list (:99-122) assigns the sabotage to, and the line where it went RED.

### The maker's 27, re-driven

| sabotage | leg the docstring assigns | run line | verdict | RED at | first failure (to 140 chars) | restore |
|---|---|---|---|---|---|---|
| s01-notice-owner-not-the-route | ① | `exit=1 Ran 1 test in 22.093s FAILED (failures=1)` | RED | `:360` (① block) | AssertionError: Tuples differ: ('draft', 'seat-nobody') != ('draft', 'seat-loop-desk') | blob==HEAD:True status-lines=0 |
| s02-no-work-order-drafted | ① | `exit=1 Ran 1 test in 20.081s FAILED (failures=1)` | RED | `:352` (① block) | AssertionError: Tuples differ: (1, 1, 0) != (1, 1, 1) | blob==HEAD:True status-lines=0 |
| s03-routed-clock-never-breaches | ② | `exit=1 Ran 1 test in 19.704s FAILED (failures=1)` | RED | `:368` (② block) | AssertionError: 0 != 1 : {'notice_tasks': 0, 'card_tasks': 0, 'ack_tasks': 0, 'routed_tasks': 0} | blob==HEAD:True status-lines=0 |
| s04-page-window-gate-inverted | ② | `exit=1 Ran 1 test in 20.270s FAILED (failures=1)` | RED | `:369` (② block) | AssertionError: 0 != 1 : {'stale_pages': 0, 'pages_sent': 0, 'quarantine_pages': 0, 'high_need_pages': 0, 'reason': 'window_open'} | blob==HEAD:True status-lines=0 |
| s05-page-seal-carries-a-reporter | ② | `exit=1 Ran 1 test in 24.082s FAILED (failures=1)` | RED | `:709` (⑥ block) | AssertionError: Lists differ: ['ack[31 chars]', 'kind', 'page_id', 'reporter', 'subject_id', 'subject_kind'] != ['ack[31 chars]', 'kind', 'p | blob==HEAD:True status-lines=0 |
| s06-page-ack-closes-the-task | ② | `exit=1 Ran 1 test in 20.473s FAILED (failures=1)` | RED | `:458` (④ block) | AssertionError: Lists differ: [] != ['card_waiting_owner_assigned'] | blob==HEAD:True status-lines=0 |
| s07-page-acked-twice | ② | `exit=1 Ran 1 test in 20.016s FAILED (failures=1)` | RED | `:455` (④ block) | AssertionError: 200 != 409 | blob==HEAD:True status-lines=0 |
| s08-expired-token-accepted | ③ | `exit=1 Ran 1 test in 20.162s FAILED (failures=1)` | RED | `:410` (③ block) | AssertionError: Items in the first set but not the second: | blob==HEAD:True status-lines=0 |
| s09-directory-disable-ignored | ③ | `exit=1 Ran 1 test in 20.410s FAILED (failures=1)` | RED | `:427` (③ block) | AssertionError: 200 != 401 : a seat that has left still acts on the token it held | blob==HEAD:True status-lines=0 |
| s10-session-ttl-24h | ③ | `exit=1 Ran 1 test in 22.012s FAILED (failures=1)` | RED | `:390` (③ block) | AssertionError: 'Max-Age=43200' not found in '<the session cookie: a test token under the fixture secret, not reproduced> | blob==HEAD:True status-lines=0 |
| s11-logout-leaves-the-cookie | ③ | `exit=1 Ran 1 test in 22.311s FAILED (failures=1)` | RED | `:438` (③ block) | AssertionError: 200 != 401 | blob==HEAD:True status-lines=0 |
| s12-expired-told-apart | ③ | `exit=1 Ran 1 test in 20.236s FAILED (failures=1)` | RED | `:410` (③ block) | AssertionError: Items in the first set but not the second: | blob==HEAD:True status-lines=0 |
| s13-validate-at-assign-off | ④ | `exit=1 Ran 1 test in 21.681s FAILED (failures=1)` | RED | `:467` (④ block) | AssertionError: 200 != 409 : {\'assignee_ref\': \'loop-nobody\', \'ack_minutes\': 30}: {"assignment_id":"ca529723-3c80-4994-b4ea-ac0bb392814 | blob==HEAD:True status-lines=0 |
| s14-anyone-acknowledges | ④ | `exit=1 Ran 1 test in 22.970s FAILED (failures=1)` | RED | `:476` (④ block) | AssertionError: 200 != 403 : the dispatcher minted the assignee's acceptance | blob==HEAD:True status-lines=0 |
| s15-acceptance-sealed-as-dispatcher | ④ | `exit=1 Ran 1 test in 27.495s FAILED (failures=1)` | RED | `:734` (⑥ block) | AssertionError: Lists differ: [('A'[30 chars]n', 'dean-rivera'), ('A', 'assign.assigned', '[1128 chars]du')] != [('A'[30 chars]n', 'r-okafor | blob==HEAD:True status-lines=0 |
| s16-instruction-typist-not-session | ⑤ | `exit=1 Ran 1 test in 22.392s FAILED (failures=1)` | RED | `:519` (⑤ block) | AssertionError: 'the-machine' != 'dean-rivera | blob==HEAD:True status-lines=0 |
| s17-done-close-walks-nothing | ⑤ | `exit=1 Ran 1 test in 23.365s FAILED (failures=1)` | RED | `:553` (⑤ block) | AssertionError: Tuples differ: ('active', 'acknowledged') != ('active', 'work_done') | blob==HEAD:True status-lines=0 |
| s18-confession-approver-another-seat | ⑤ | `exit=1 Ran 1 test in 23.362s FAILED (failures=1)` | RED | `:584` (⑤ block) | AssertionError: Tuples differ: ('ops-lead', 'ops-lead') != ('dean-rivera', 'ops-lead') | blob==HEAD:True status-lines=0 |
| s19-approval-sealed-as-machine | ⑥ | `exit=1 Ran 1 test in 24.188s FAILED (failures=1)` | RED | `:734` (⑥ block) | AssertionError: Lists differ: [('A'[272 chars]d', 'system_job', 'worker.beat'), ('A', 'notic[898 chars]du')] != [('A'[272 chars]d', 'human', | blob==HEAD:True status-lines=0 |
| s20-extra-approval-by-second-seat | ⑥ | `exit=1 Ran 1 test in 22.881s FAILED (failures=1)` | RED | `:734` (⑥ block) | AssertionError: Lists differ: [('A'[353 chars]A', 'notice.approved', 'human', 'ops-lead'), ([943 chars]du')] != [('A'[353 chars]A', 'page.ac | blob==HEAD:True status-lines=0 |
| s21-export-ungated | ⑥ | `exit=1 Ran 1 test in 23.798s FAILED (failures=1)` | RED | `:688` (⑥ block) | AssertionError: \'{"events":[{"event_id":"76eae796-7542-414f-[137107 chars]9}]}\' != \'{"detail":"this seat has no witnessed sessi[118 chars | blob==HEAD:True status-lines=0 |
| s22-dispatch-lane-ungated | ⑥ | `exit=1 Ran 1 test in 22.680s FAILED (failures=1)` | RED | `:381` (③ block) | AssertionError: 200 != 401 : {"pages":[{"page_id":"78a1ea82-769b-4fc0-8d0a-b801c493463d","subject_kind":"escalation_task","subject_id":"707e | blob==HEAD:True status-lines=0 |
| s23-verifier-canonical-skipped | ⑥ | `exit=1 Ran 1 test in 31.827s FAILED (failures=1)` | RED | `:785` (⑥ block) | AssertionError: 0 != 1 : GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached) | blob==HEAD:True status-lines=0 |
| s24-correction-miss-echoes-id | ⑤ | `exit=1 Ran 1 test in 27.983s FAILED (failures=1)` | RED | `:570` (⑤ block) | AssertionError: \'00000000-0000-4000-8000-00000000d0e2\' unexpectedly found in \'{"detail":"no sealed correction is readable for that id on  | blob==HEAD:True status-lines=0 |
| s25-stale-answered-twice | ② | `exit=1 Ran 1 test in 27.207s FAILED (failures=1)` | RED | `:505` (④ block) | AssertionError: 200 != 409 | blob==HEAD:True status-lines=0 |
| s26-reopen-guard-open | ⑤ | `exit=1 Ran 1 test in 23.693s FAILED (errors=1)` | RED | `:650` (⑤ block) | psycopg.errors.CheckViolation: new row for relation "cards" violates check constraint "cards_prior_terminal_check | blob==HEAD:True status-lines=0 |
| s27-ratify-ignores-a-named-actor | ⑤ | `exit=1 Ran 1 test in 23.335s FAILED (failures=1)` | RED | `:611` (⑤ block) | AssertionError: 200 != 422 | blob==HEAD:True status-lines=0 |

Counted from the generated table: `grep -c "| RED |"` → **27**; `grep -c survives` → **0**; `grep -c "blob==HEAD:True status-lines=0"` → **27**. Every one went RED on the property of the leg the docstring assigns it to. Where the code block differs, the assertion that fired is that leg's property, asserted elsewhere in the story:
- s05: ②'s seal keys, asserted in ⑥'s block at :709.
- s06, s07 and s25: ②'s answer and clock, exercised in ④'s block.
- s15: ④'s acceptance, through ⑥'s list at :734.
- s22: the lane's gate, fired by the first cookieless read at :381 before ⑥'s :684-688.
- s26: RED as an ERROR, not a failure. The docstring says so itself ("RED as a 500").

### Mine

The brief asks for at least three of my own: a forged approval, an expired notice, and an export altered before the stranger's process. I planted 13 hunks, and they answer those three and the day's lessons:
- **a forged approval:** m12, the approval row under another seat, RED at :584. The forged session is m01.
- **an expired notice:** m02, the confession route, RED; m03, the dispatch fence, survives, and no leg claims it.
- **an export altered before the stranger's process:** m04, one field re-attributed, and m05, one event dropped, both RED at the GREEN skeptic (:690).
- **against the exact list:** m06 (another seat, after a real act) and m08 (another seat, before one) RED at :734; m07 (a machine actor) survives.
- **against J-1.ambiguity and the screen scan:** m09 and m10 RED.
- **against the correction's "not on the card":** m11 (fixture-red), then m11b, which survives.

| sabotage | leg the docstring assigns | run line | verdict | RED at | first failure (to 140 chars) | restore |
|---|---|---|---|---|---|---|
| m01-forged-signature-accepted | ③ | `exit=0 Ran 1 test in 29.243s OK` | **GREEN — survives** | — | — | blob==HEAD:True status-lines=0 |
| m02-confession-past-expiry-accepted | ⑤ | `exit=1 Ran 1 test in 25.977s FAILED (failures=1)` | RED | `:580` (⑤ block) | AssertionError: 409 != 422 | blob==HEAD:True status-lines=0 |
| m03-expired-notice-flies | (none) | `exit=0 Ran 1 test in 30.019s OK` | **GREEN — survives** | — | — | blob==HEAD:True status-lines=0 |
| m04-export-bytes-altered | ⑥ | `exit=1 Ran 1 test in 31.634s FAILED (failures=1)` | RED | `:690` (⑥ block) | AssertionError: 1 != 0 : RED [canonical]: event seq 23 — the canonical bytes do not reflect the event's own columns | blob==HEAD:True status-lines=0 |
| m05-export-drops-an-event | ⑥ | `exit=1 Ran 1 test in 29.808s FAILED (failures=1)` | RED | `:690` (⑥ block) | AssertionError: 1 != 0 : RED [chain]: event seq 20 — prev_hash is not the prior row's row_hash (genesis-rooted linkage broken) | blob==HEAD:True status-lines=0 |
| m06-extra-ack-by-another-seat-after | ⑥ | `exit=1 Ran 1 test in 30.315s FAILED (failures=1)` | RED | `:734` (⑥ block) | AssertionError: Lists differ: [('A'[30 chars]n', 'ops-lead'), ('A', 'assign.acknowledged', [1176 chars]du')] != [('A'[30 chars]n', 'r-okafor | blob==HEAD:True status-lines=0 |
| m07-machine-seals-an-extra-human-word | ⑥ | `exit=0 Ran 1 test in 26.306s OK` | **GREEN — survives** | — | — | blob==HEAD:True status-lines=0 |
| m08-extra-page-ack-by-another-seat-before | ⑥ | `exit=1 Ran 1 test in 24.178s FAILED (failures=1)` | RED | `:734` (⑥ block) | AssertionError: Lists differ: [('A'[405 chars]A', 'page.acknowledged', 'human', 'ops-lead'),[799 chars]du')] != [('A'[405 chars]A', 'report. | blob==HEAD:True status-lines=0 |
| m09-ambiguity-gap-ignored | ⑤ | `exit=1 Ran 1 test in 21.396s FAILED (failures=1)` | RED | `:602` (⑤ block) | AssertionError: 0 != 1 | blob==HEAD:True status-lines=0 |
| m10-a-screen-calls-ratify | ⑤ | `exit=1 Ran 1 test in 22.454s FAILED (failures=1)` | RED | `:676` (⑤ block) | AssertionError: Items in the first set but not the second: | blob==HEAD:True status-lines=0 |
| m11-correction-card-predicate-dropped | ⑤ | `exit=1 Ran 1 test in 23.522s FAILED (errors=1)` | RED, **not signal**: my hunk's own SQL error (`psycopg.errors.IndeterminateDatatype: could not determine data type of parameter $3`), re-planted as m11b | `:567` (⑤ block) | — | blob==HEAD:True status-lines=0 |
| m12-approval-row-forged | ⑤ | `exit=1 Ran 1 test in 23.393s FAILED (failures=1)` | RED | `:584` (⑤ block) | AssertionError: Tuples differ: ('ops-lead', 'ops-lead') != ('dean-rivera', 'ops-lead') | blob==HEAD:True status-lines=0 |
| m11b-correction-card-predicate-dropped | ⑤ | `exit=0 Ran 1 test in 23.084s OK` | **GREEN — survives** | — | — | blob==HEAD:True status-lines=0 |

Counted from the generated table: `grep -c "| RED |"` → 9, of which m11 is not signal, so **8 signal REDs** (m02, m04, m05, m06, m08, m09, m10, m12). `grep -c survives` → **4** (m01, m03, m07, m11b). 8 + 1 + 4 = 13 plants. Every restore was proven: blob equals HEAD, zero status lines.

- **m07, captured.** `plant_and_capture.py` planted m07, ran the module under the capture spy and restored the file (`restored: blob==HEAD:True status-lines=0`). The stranger's verdict was `GREEN: 4 anchored card(s); all 85 events covered and verified against your CA bundle(s) (head pinned and reached)`, and the module passed (`RESULT: OK 1`). The export's ack events: `23 assign.acknowledged human r-okafor` and `24 assign.acknowledged_on_behalf system_job assign.sweep {'by': 'dean-rivera', 'for': 'r-okafor', 'reason': 'closed by the sweep'}`. The extra act is sealed, verified, and not refused.
- **m12's catch is indirect.** The plain notice approval's row is not asserted. m12 is caught only because the confession's approval is written by the same `record_approval` and the route reads its approver back from the row (`console_api.py:2663-2668`).

## The stranger's process

- **The calls, read.** Two, both `subprocess.run([sys.executable, VERIFIER, path, "--ca", ca_path, "--head", f"{head_seq}:{bytes(head_hash).hex()}"], capture_output=True, text=True, timeout=600)`: the GREEN one in the reused `_skeptic` (`test_living_loop.py:2522-2525`), which writes the route's own response bytes (`served.content`) to the file; the RED one in the module (:781-784), on the re-attributed copy. `VERIFIER` is `<repo>/verifier/verify_libration_export.py` (`test_third_party_verifier.py:55-56`), whose imports are the standard library only (`verify_libration_export.py:107-118`). The module imports no verifier or `proof` code; `grep -n "verify\|proof"` over its import lines finds nothing. **Nowhere is the verifier exercised in-process.**
- **Captured.** `<scratchpad>/4552/capture.py` runs the module unchanged and, before each verifier call, copies the bundle and the CA it is handed (only `subprocess.run` is wrapped). `python3 capture.py` → exit 0, `Ran 1 test in 32.574s`, `OK`, and:
  - `CALL 0: argv=['/opt/homebrew/opt/python@3.14/bin/python3.14', '<scratchpad>/4552/wt/verifier/verify_libration_export.py', '…/libration-terminal-proof-hyr3378u/proof.json', '--ca', '…/libration-terminal-tsa-ipra4rd7/ca.crt', '--head', '84:b3fa4e936d7b0028867c2271a62bf612ae04211879d58527745dc3431e1dacc3']` · `exit=0 first=['GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached)']`
  - `CALL 1: … re-attributed.json --ca …/ca.crt --head 84:b3fa4e93…` · `exit=1 first=["RED [canonical]: event seq 23 — the canonical bytes do not reflect the event's own columns"]`
- **By hand, once, on the export the module produced** (`python3 <wt>/verifier/verify_libration_export.py capture/bundle-0.json --ca capture/ca-0.crt --head 84:b3fa4e93…`): `GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached)`, then four `anchored: card …` lines, `hand-run exit=0`. On the module's forged copy: `RED [canonical]: event seq 23 — the canonical bytes do not reflect the event's own columns`, `hand-run forged exit=1`.
- **The RED is the forgery's, not the re-serialization's.** The module's forged copy is written with `json.dump` (:779-780), not the served bytes. Control: the unforged bundle through the same `json.dump`, same CLI and pins → `GREEN: 4 anchored card(s); all 84 events …`, exit 0. And seq 23 in the export is `assign.acknowledged human r-okafor` on card A: the RED lands on the re-attributed event.

## The base modules

Run on the tip, sequentially, on worker 4552 (`<scratchpad>/4552/run.sh <module>`: `SPINE_TEST_WORKER=4552 PYTHONPATH=<wt> python3 -m unittest packages.spine.tests.<module>`), each line copied from its log:
- `test_journey_2_operator_accepts`: exit 0, `Ran 1 test in 35.390s` / `OK` (and again under the capture driver: `Ran 1 test in 32.574s` / `OK`)
- `test_full_loop_rehearsal`: exit 0, `Ran 1 test in 28.359s` / `OK`
- `test_living_loop`: exit 0, `Ran 20 tests in 55.220s` / `OK`
- `test_walk_join`: exit 0, `Ran 1 test in 24.788s` / `OK`

## The walls

- **Fictional data only.** Over the module: the only address is `wren@example.edu` (:170); no URL; no digit run of seven or more that is a phone (the matches are `0106`, a date, a UUID stem `00000000-0000-4000-8000-00000000…` and `2026-01-01`). The SMS numbers come from the living loop's `EP` (`+1555015x`, the 555-01xx register). The seats (`dean-rivera`, `ops-lead`, `r-okafor`) are 0092's seeds (`0092_the_seat_gets_a_witnessed_name.sql:44-45, 82-83, 92`); `loop-night`, `loop-nobody`, `loop-oncall` are fixture handles. No real person-data. One failure line in the sabotage table above (s10) carried a session cookie; I replaced it with its class, as the maker did.
- **Nothing from the vault or a walled path.** `grep` of the module for `Libration Docs`, `sheets/`, `founder-lane`, `sealed-lane`, `DOSSIER`, `ANSWERS` finds nothing (its three `.env` hits are `os.environ`).
- **No sealed file, no product change.** The diff is the module and `ARCHITECTURE_MAP.md`, neither in the sealed set. `git diff --name-only d96e4277 497263af -- exchange/CAPABILITY_LEDGER.md db/migrations pyproject.toml packages/spine/pyproject.toml web/package.json | wc -l` → `0`: no ledger edit, no migration, no dependency file.
- **No new dependency or mechanism.** Imports (:130-157): the standard library, `psycopg`, and the spine's own modules; FastAPI's `TestClient` inside `setUpClass`, as the living loop does. No new helper that duplicates a base module's: the class borrows seven of the living loop's methods and lifts its campus with attribution (:229-233).
- **The ledger rows the maker proposes** (its report §"Ledger"; the ledger itself untouched). No state move and nothing proposed GREEN: every row stays AMBER, which is the row law (an unbuilt leg is never GREEN). Against what the module witnesses:
  - J-2: true to the module.
  - J-2.interrupted: "an absent, an expired and a forged session are refused alike" is **not** true of W2 for "forged" (B1). As proposed it would carry B1's overclaim into the ledger.
  - J-2.unavailable: its anchors name `route:POST /api/console/escalations/{task_id}/resolve`; W2 walks `POST /api/console/stale/{task_id}/resolve` (:502-505), not that route (A7). It says nothing of A1's product finding.
  - J-1.ambiguity: true (m09 turns W2 RED at :602).
  - J-all.inaccessible: true (m10 turns W2 RED at :676), with the text-scan ceiling.
  - J-all.privacy: no change proposed; right.

## The maker's figures, driven

| the maker's figure | my command | my result | holds |
|---|---|---|---|
| base `d96e4277…`, U11i on it: `RETURN_HOLDS` nine words | `git show d96e4277:packages/spine/notify/correction.py` and a regex count of the quoted words in the tuple | `9 words in RETURN_HOLDS at d96e4277` | yes |
| the branch at `497263af`, one commit on `d96e4277` | `git rev-parse origin/claude/m4-j2-operator-accepts-4545`; `git log --oneline d96e4277..497263af`; `git rev-parse 497263af^` | `497263af…`; one line; `d96e4277…` | yes |
| module 792 lines, map 1417 lines | `wc -l` | `792`, `1417` | yes |
| numstat `792/0`, `2/1` | `git diff --numstat d96e4277 497263af` | `792 0`, `2 1` | yes |
| sha256 (16) `6b484332d8cf0bd0`, `47dbae52c680babc` | `shasum -a 256` | `6b484332d8cf0bd09a85be22112a0ea77bc3844252114e2fe42f68dfbe7a8367`, `47dbae52c680babcd4ffa57bfdcd370cf16f170eecce1e68108c58ad85116165` | yes |
| one class, one method | `ast` walk for `test*` methods | `['test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT']`; every run says `Ran 1 test` | yes |
| story 19 words, `spoken` 15, expected 23 (A 13 · B 5 · C 2 · D 3) | my own `ast` walk of the committed module | `card A story words: 19`, `spoken set size: 15`, `expected tuples: 23 {'A': 13, 'B': 5, 'C': 2, 'D': 3}` | yes |
| discovery: 126 modules, `[21]*6`, shard 6, `check_complete` `[]` | `statespec_shards.discover()`, `partition(m, 6)`, `check_complete(m, parts)` with `sys.path` at `<wt>/evals` | `discovered modules: 126 \| names it: True`, `shard sizes: [21, 21, 21, 21, 21, 21]`, `its shard: [6]`, `check_complete problems: []` | yes |
| the map: count line and one added line | `git diff d96e4277 497263af -- ARCHITECTURE_MAP.md` | `131 … 125` → `132 … 126`; `+- test_journey_2_operator_accepts.py` | yes |
| the verdicts: `GREEN: 4 anchored card(s); all 84 events …`; `RED [canonical]: event seq 23` | the capture driver and the hand run above | the same two verdict lines, on my run's own export (its head hash differs, as it must) | yes |
| 27 sabotages, all RED | my re-drive in my worktree, the maker's hunks read from its own `sab.py` | see the table: 27 of 27 RED, 0 survive | yes |
| base modules `Ran 1 / 20 / 1 … OK` | my runs | `Ran 1 test in 28.359s OK`, `Ran 20 tests in 55.220s OK`, `Ran 1 test in 24.788s OK` | yes |
| the remote branch at the tip | `git fetch …; git rev-parse origin/claude/m4-j2-operator-accepts-4545` | `497263af…` | yes |

Not driven, and why: `test_tenancy_guard` and `test_suite_integrity` (the brief does not name them); `check_landing.py` (not named); the maker's cost figures, its run history (5 green runs, 56 sabotage runs, the first-cut `test_suite_integrity` RED) and its push line, which are statements about its own session.

## BLOCKING

**B1. ③'s "forged" session refusal would pass on a system that never checks the signature.** The docstring's ③ refusal (:40) claims "no cookie, a 12-hour-old token and a forged one get the SAME 401". Its forged token (:407) is `("B" if token[0] != "B" else "C") + token[1:]`, which changes the first character of the payload half (`eyJ…` becomes `ByJ…`). `session.py::_verify_token` then refuses it at `json.loads` (:330-332, the `except (ValueError, json.JSONDecodeError)` arm) whether or not the HMAC compare at :327-328 runs. I rebuilt the shape with the standard library and printed `forged payload does NOT parse: JSONDecodeError`. Under **m01**, which deletes the HMAC compare (`if not oidc.ct_eq(sig, _sign(msg)): return None` becomes `if False: return None`), the module ran GREEN: `exit=0 Ran 1 test in 29.243s OK`. The file was restored and its blob equals HEAD. So the leg's refusal does not witness the covenant property it names, "a forged session never acts": with no signature check at all, any payload naming any seat would act (by reading `_verify_token` :313-338 and `_resolve_operator`; I did not drive such a token), and this rehearsal would still pass. The maker's 27 sabotages include none on the signature. The proposed J-2.interrupted row text ("an absent, an expired and a forged session are refused alike", W2) would carry the same claim into the ledger. The product is not the problem. `test_session.py::test_a_tampered_token_is_refused` (:112-122) flips the signature's last character, and by reading that probe bites m01; I did not run it under m01. The cure is the orchestrator's to dispatch, not mine: forge the signature half, not the payload (for example `msg, sig = token.split("."); forged = f"{msg}.{sig[:-1]}{'A' if sig[-1] != 'A' else 'B'}"`, or a payload naming another seat signed under a wrong key), then re-drive m01 to RED.

**B2. ⑥'s "exact list" of human acts misses a human-act word outside the story's fifteen when it is sealed under the machine's name.** The docstring (:43) claims "EVERY human act on the campus as one exact list …: no act missing, none extra, none under the machine's name or another seat's". The list is built from `actor_type == "human" or literal in spoken` (:728-730), and `spoken` is typed by hand as the 15 words this story speaks (:721-727). **m07** stages, beside the assignee's real `assign.acknowledged` in `assign/store.py::acknowledge`, one more event: `assign.acknowledged_on_behalf` with `_actor = {"type": "system_job", "ref": "assign.sweep"}`. That word belongs to the product's own `HUMAN_ACT_LITERALS` (`store/fold.py:120`), and the fold seals a declared machine on a human-act word "FAITHFULLY, and answered one layer up" (`fold.py:407-409`; `test_human_act_actor.py` header, item 4b). This rehearsal claims to be that layer. The module ran GREEN: `exit=0 Ran 1 test in 26.306s OK`, restored, blob equals HEAD. Captured under m07, the verified export carries 85 events, not 84: seq 24 is `assign.acknowledged_on_behalf system_job assign.sweep`, beside seq 23 `assign.acknowledged human r-okafor`. The stranger verified it `GREEN … all 85 events covered … (head pinned and reached)`. So the lesson's third plant against the list, "a machine actor", is not refused for any human-act word the story does not happen to speak. My "another seat" plants were refused: m06 (after a real act) and m08 (before one) both went RED at :734. The cure is the orchestrator's to dispatch: take the human-act words from the product (`fold.HUMAN_ACT_LITERALS`) into the filter, or compare each card's whole sealed word list, then re-drive m07 to RED.

**B3. ⑤'s correction "not on the card" refusal would pass on a system that only checks the event exists.** The docstring's ⑤ refusals (:48-49) claim "a correction naming an event not on the card (404, the id not echoed)". The probe (:560, :567-570) names `00000000-0000-4000-8000-00000000d0e2`, an id on no card at all. **m11b** drops the card predicate from `notify/correction.py::issue_correction`'s event check (:65-68): `"AND tenant_id = %s AND card_id = %s"` becomes `"AND tenant_id = %s AND %s::text IS NOT NULL"`, so any event in the campus is accepted as the corrected event of any card. The module ran GREEN: `exit=0 Ran 1 test in 23.084s OK`, restored, blob equals HEAD. My first plant of this hunk, m11, went RED only by its own malformed SQL (`IndeterminateDatatype`), which is not signal, and I say so in the table. So the refusal witnesses "the event exists", not "the event is on this card", the property its words name. The cure is the orchestrator's to dispatch: once a second card exists, probe with an event that is on a different card (for example, a correction on card A naming card B's `report.received`), expect the flat 404 without the id, then re-drive m11b to RED.

## Advisory

- **A1. The product observation holds on the real route: any witnessed seat answers a page addressed to the on-call contact.**
  - `console_api.py::console_acknowledge_page` (:2775-2825) passes `actor_ref=operator.handle` to `paging.acknowledge_page` and never reads the page's `contact_ref`. `paging.py::acknowledge_page` (:294-334) updates `WHERE tenant_id AND page_id AND acked_at IS NULL`, with no predicate on the contact. `0120_the_page_lane.sql:86-89` makes `oncall_contacts.contact_ref` free text, with no reference to `spine.operators`.
  - The module's own green run shows it. The page's `contact_ref` is `loop-oncall` (:395-397), which is not a seat: the fixture never inserts it into `spine.operators`. `dean-rivera`'s answer returns 200 and `acknowledged_by: dean-rivera` (:452-454).
  - This is not a ground against the unit. The docstring claims only "a named seat answers the page" (:39). It is a product finding for J-2.unavailable's row, which the maker's proposed row text does not carry.
- **A2. The reopen route's second layer answers with an unhandled `CheckViolation`, not a 409.**
  - `console_reopen_for_correction` (:2683-2717) catches `LookupError` and `ValueError` only.
  - Re-driven under s26: the module ERRORs at :650 (the reopen of card A), as the table shows.
  - Through `TestClient` the exception propagates (its default `raise_server_exceptions`). A served app would answer 500. That 500 is inference: I observed the exception, not a status.
  - Reachable only if the statespec guard breaks. A product note, as the maker says.
- **A3. "An expired notice not flying" is not walked.** m03 disables the dispatch fence's first expiry leg (`dispatch.py:257-258`, `false AS expired`), and the module stays GREEN. The docstring claims no such leg: the only expiry it witnesses is the confession route's 422 (m02 RED at :580). There, `409 != 422` shows `confession.py:985` refusing a second time underneath.
- **A4. The header over the "not walked" list contradicts two of its own items.** The header (:55-56) says "the tree cannot walk them in one story". Two items are walkable:
  - the assignment's ack clock, which needs a real minute; the maker's report calls leaving it out "my choice";
  - the U3 abstention, "walkable and not walked" in the list's own words.
  - The items are honest. The header overstates.
- **A5. The member's report has no session cookie.** "Every human act is an HTTP route with a session cookie behind it" (:24). The four member reports go through `POST /api/reports` with no session (`_report`, test_living_loop.py:671-677). This is wording.
- **A6. "EVERY human act on the campus" (:43) is, as asserted, every human act that seals a word.** Two human acts in the story seal nothing:
  - `r-okafor` answering the clock. The statespec rules `stale_resolved` INTERNAL (`escalation.py:350-352`), and the module asserts it at the row (:506-510).
  - `ops-lead` posting the confession. The docstring discloses this (:42).
  - The list's own comment says "each word a seat or a member speaks" (:717-718). The table cell should say the same. This is separate from B2.
- **A7. The proposed J-2.unavailable row names a route W2 does not walk.** It anchors `route:POST /api/console/escalations/{task_id}/resolve`. W2 answers the clock through `POST /api/console/stale/{task_id}/resolve`. If W2 is cited, the anchor should name the route it walks. The proposed J-2.interrupted text carries B1.
- **A8. J-all.privacy's unwalked parts are hedged, not listed.** The docstring's "not walked" list does not name them: RLS and the tenancy guard, the shield's read half, the shred home, the elevation producer. The hedge at :93-97 ("claimed only as far as it is asserted") keeps it from overclaiming.
- **A9. "The page's seal names no member" is asserted on the key set only** (:708-712). In arm 1 (`paging.py:205-222`) no member ref is in scope, so a structural check fits the claim. Noted, not a finding.
- **A10. The 403 is probed with one seat.** "An acknowledgment by anyone but the assignee (403)" is tried with the dispatcher only (:476-478). The guard is one equality (`console_api.py:2994-2999`, `if row[1] != operator.handle`), so a removed guard (s14) and an inverted one are caught. I planted no special-case sabotage against it: one that exempts a named handle is not a plausible defect. Noted because the day's lessons ask universals to be read against instances.
- **A11. My own slip.** Once I ran `cd "$W" && python3 tools/archmap.py --check` as a chain, a read-only check. Every other command used absolute paths or `git -C`. It wrote nothing. Disclosed rather than repeated.
- **A12. The landing must be re-cut.** `origin/main` is `94a280e3`. As the maker's open concern 1 says, the map's count line will conflict, and the map and the shard partition must be regenerated at the landing.

## Could not verify

- **CI's OpenSSL 3.0.x path.** I ran on this machine's `python3.14` and its OpenSSL only. The could-not-verify of doors 4506 and 4510 stands for the verifier path this module drives: the GREEN above is a local GREEN.
- **That `test_session.py::test_a_tampered_token_is_refused` reddens under m01.** I read it (:112-122) and did not run it; the brief does not name it.
- **That a well-formed payload with a bad signature acts under m01.** I inferred it by reading `session.py::_verify_token` and `_resolve_operator`; I did not drive such a token. What I measured is the module GREEN under m01.
- **That a served app answers the s26 reopen with a 500.** Through `TestClient` I observed the exception propagating, not a status (A2).
- **Checks the brief does not name,** so I did not run them: `evals/check_landing.py` (the maker reports it clean over 794 added lines), `test_tenancy_guard`, `test_suite_integrity`, and the full oracle.
- **The maker's session-internal figures:** its tokens, tool uses and wall time; its run history (5 green runs, 56 sabotage runs, the first-cut `test_suite_integrity` RED); its push line. The remote branch's sha does equal the tip.
- **Whether the test belongs in E\*.** That is the orchestrator's decision by a dated append to `TESTING_DOCTRINE.md` §8. By §2's letter the module's artifact qualifies. I did not run E\* under any sabotage, so I make no (S2) claim about any sabotage here.

## Cost

- **Tokens:** about 300,000. The session counter read 15,000,000 at my start and 14,700,795 at 12:11Z, before this report was assembled: 299,205. This is the counter's figure, not a per-call meter.
- **Tool uses:** about 110, counted by hand from this transcript; not instrumented.
- **Wall time:** about 29 minutes from my first command (`date -u` 11:42:28Z) to the worktree's removal (12:11:31Z), plus the reading before and the report's assembly after. Most of it was the journey-2 module's 43 runs on worker 4552, and the three base modules ran once each besides, 46 runs in all. The 43 are:
  - 1 green run;
  - 1 run under the capture spy;
  - 40 sabotage runs: the maker's 27, my m01–m10, then m11, m12 and m11b; `ls runs | wc -l` → 40;
  - 1 m07 capture.
- **Cleanup:** the throwaway worktree is removed (`git worktree remove` exit 0; `worktree list | grep -c 4552/wt` → 0). My container is gone (`docker ps -a | grep -c -x spine-intake-test-pg-4552` → 0). My scratch files stay in `<scratchpad>/4552/`: the drivers, the logs, the captures and the per-run outputs.
- **Not delegated:** nothing. I spawn no agents.

REFUSED

---

# RE-CHECK — 2026-09-25, on the cure `3ab46adb` (door 4552, the same door; the maker is 4545)

*Appended below my refusal of `497263af`. Nothing above this line is changed. The coordinator asked me to judge the maker's cure of B1, B2 and B3 in a fresh throwaway of `3ab46adb`, and gave me eight things to do:*
- *re-plant m01, m07 and m11b, and paste the failures;*
- *plant one more against each cured claim;*
- *read each cured claim's words against its assertion;*
- *say whether taking `MIXED_ACTOR_LITERALS` from a test module is honest for a witness;*
- *check the bytes;*
- *run the base modules;*
- *remove the throwaway;*
- *end on a verdict.*

*I spawned no agents. My only container was again `spine-intake-test-pg-4552`. I wrote only in the throwaway, in `<scratchpad>/4552/` and in this report.*

*Before re-running, I copied my first round's per-run outputs to `<scratchpad>/4552/runs-round1/` (40 files; `m01…run.txt` there is time-stamped 17:23 IST). This round's runs overwrite `runs/<name>.run.txt` for every name they re-plant.*

## R-1. The tip and the bytes

- **The tip.** At 12:37:36Z (`date -u`), `git fetch origin claude/m4-j2-operator-accepts-4545 main`, then `git rev-parse origin/claude/m4-j2-operator-accepts-4545` gave `3ab46adb6a76f9a1fa2dace9e6aacb96412e2497`. `origin/main` is still `94a280e3…`. `git log --oneline d96e4277..3ab46adb` lists two commits, `3ab46adb` over `497263af`, and `git merge-base --is-ancestor 497263af 3ab46adb` exits 0: it is a fast-forward, not a rewrite.
- **The worktree.** `git worktree add --detach <scratchpad>/4552/wt 3ab46adb…` printed `HEAD is now at 3ab46adb`.
- **The diff.** `git diff --stat d96e4277 3ab46adb` shows `ARCHITECTURE_MAP.md | 3 +-` and `…/test_journey_2_operator_accepts.py | 829 +++`, `2 files changed, 831 insertions(+), 1 deletion(-)`. `git diff --numstat 497263af 3ab46adb` shows `110 73` on the module only. The cure touches only the module; the map is unchanged by it.
- **The map.** `python3 <wt>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. The tool resolves its tree from its own path (`archmap.py:43`, `_HOME = Path(__file__).resolve().parents[1]`).
  - A slip, disclosed. I ran that check as `cd /tmp >/dev/null; python3 <wt>/tools/archmap.py --check …`. The `cd` was needless and wrote nothing. It is the same slip as my A11, a second time.
- **The maker's figures, driven.**
  - `wc -l`: the module has **829** lines.
  - `shasum -a 256`: the module is `92a3f82843eeb5666234266f015b883f941f3f0165f80d7d3feead835f7baccf` (the maker's 16 characters are `92a3f82843eeb566`, which hold). The map is `47dbae52c680babc…`, unchanged.
  - An `ast` walk of the committed module prints `test methods: ['test_an_OPERATOR_ACCEPTS_RESPONSIBILITY_and_a_STRANGER_VERIFIES_IT']`, `card A story words: 19`, `expected tuples: 26 {'A': 14, 'B': 6, 'C': 3, 'D': 3}` and `typed 'spoken' set present: False`. All of these hold.

## R-2. The sabotages on `3ab46adb`

The driver is round one's `sab.py`. Its hunks are unchanged; its leg map is re-drawn for the cured module's lines (① 361-379, ② 380-391, ③ 392-474, ④ 475-540, ⑤ 541-714, ⑥ 715-826). Each hunk was planted only if it matched exactly once. Each ran the module alone on worker 4552, and each was restored with `git checkout --`, with blob == HEAD and zero status lines proven before the next. The logs are `<scratchpad>/4552/r2/sab-cure.log` and `r2/sab-maker.log`. The rows below are generated from them by `table.py`, not typed.

### The three re-planted, and one or more new plants against each cured claim

| sabotage | the claim it plants against | run line | verdict | RED at | first failure (to 140 chars) | restore |
|---|---|---|---|---|---|---|
| m01-forged-signature-accepted | ③ (cured B1) | `exit=1 Ran 1 test in 20.194s FAILED (failures=1)` | RED | `:439` (③ block) | AssertionError: Items in the first set but not the second: | blob==HEAD:True status-lines=0 |
| m07-machine-seals-an-extra-human-word | ⑥ (cured B2) | `exit=1 Ran 1 test in 22.888s FAILED (failures=1)` | RED | `:768` (⑥ block) | AssertionError: Lists differ: [('A'[57 chars]ign.acknowledged_on_behalf', 'system_job', 'as[1345 chars]du')] != [('A'[57 chars]ign.assigned' | blob==HEAD:True status-lines=0 |
| m11b-correction-card-predicate-dropped | ⑤ (cured B3) | `exit=1 Ran 1 test in 21.900s FAILED (failures=1)` | RED | `:634` (⑤ block) | AssertionError: 200 != 404 : card A was corrected by card B\'s event: {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"} | blob==HEAD:True status-lines=0 |
| m13-expired-exp-graced | ③ (cured B1) | `exit=1 Ran 1 test in 19.809s FAILED (failures=1)` | RED | `:439` (③ block) | AssertionError: Items in the first set but not the second: | blob==HEAD:True status-lines=0 |
| m14-signature-compare-skips-first-char | ③ (cured B1) | `exit=1 Ran 1 test in 20.287s FAILED (failures=1)` | RED | `:439` (③ block) | AssertionError: Items in the first set but not the second: | blob==HEAD:True status-lines=0 |
| m15a-unclassed-human-word-as-machine | ⑥ (cured B2) | `exit=0 Ran 1 test in 23.225s OK` | **GREEN — survives** | — | — | blob==HEAD:True status-lines=0 |
| m15b-unclassed-word-under-another-seat | ⑥ (cured B2) | `exit=1 Ran 1 test in 23.975s FAILED (failures=1)` | RED | `:768` (⑥ block) | AssertionError: Lists differ: [('A'[253 chars]A', 'impact.expanded', 'human', 'ops-lead'), ([1126 chars]du')] != [('A'[253 chars]A', 'notice | blob==HEAD:True status-lines=0 |
| m16-correction-notice-predicate-dropped | ⑤ (B3's neighbour; unclaimed) | `exit=0 Ran 1 test in 23.485s OK` | **GREEN — survives** | — | — | blob==HEAD:True status-lines=0 |
| m17-confession-correction-card-predicate-dropped | ⑤ (B3's neighbour; unclaimed) | `exit=0 Ran 1 test in 23.295s OK` | **GREEN — survives** | — | — | blob==HEAD:True status-lines=0 |

Counted from the generated table: `grep -c "| RED |"` → **6** (m01, m07, m11b, m13, m14, m15b); `grep -c survives` → **3** (m15a, m16, m17); 6 + 3 = 9. `grep -c "blob==HEAD:True status-lines=0"` → 9.

The failures of the three re-planted hunks and of m13 and m14, pasted from `runs/<name>.run.txt` (m15b's is in its table row). The session cookie is not reproduced; none appears in these lines.
- **m01** at :439:
  ```
  AssertionError: Items in the first set but not the second:
  (409, '{"detail":"this card already carries an assignment: §5.4\'s sub-machine hands each card\'s work to one seat at a time, so re-assigning is `reassign`\'s own ruled act — …"}')
  (200, '{"assignment_id":"15869646-031b-4a41-bebc-e680c2613cde","assigned_by":"dean-rivera"}') : an absent, an expired and a forged session are told apart — or one of them acted
  ```
- **m07** at :768: `AssertionError: Lists differ: [('A'[57 chars]ign.acknowledged_on_behalf', 'system_job', 'as[1345 chars]du')] != [('A'[57 chars]ign.assigned', 'human', 'dean-rivera'), ('A', [1275 chars]du')]`
- **m11b** at :634: `AssertionError: 200 != 404 : card A was corrected by card B's event: {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}`
- **m13** and **m14**, both at :439: each shows one extra `(200, '{"assignment_id":…,"assigned_by":"dean-rivera"}')`. Under m13 the aged token acted; under m14 `resigned` did. In each case the other forgeries still met the intact guard.

The new plants:
- **m13-expired-exp-graced** (`session.py`): `exp < time.time():` becomes `exp + SESSION_TTL_SECONDS < time.time():`. A token with a valid signature and an expired `exp` is accepted for another twelve hours.
- **m14-signature-compare-skips-first-char** (`session.py`): `ct_eq(sig, _sign(msg))` becomes `ct_eq(sig[1:], _sign(msg)[1:])`.
- **m15a** and **m15b** (`assign/store.py`): beside the real `assign.acknowledged`, stage `impact.expanded`. It is a word in `CLOSED_LITERALS` and in neither class, which canon calls a human's ("a claim the operator ratifies", `fold.py:139-146`). m15a stages it under `system_job/assign.sweep`; m15b under `human/ops-lead`.
- **m16** (`correction.py`): the notice check's `card_id = %s` becomes `%s::text IS NOT NULL`.
- **m17** (`console_api.py`, the confession route): its correction lookup's `card_id = %s` becomes `%s::text IS NOT NULL`.
- **m15a, captured.** `plant_and_capture_m15a.py` planted m15a, ran the module under the spy, and restored (`restored: blob==HEAD:True status-lines=0`). The export's events 23-24 are `23 assign.acknowledged human r-okafor {'by': 'r-okafor'}` and `24 impact.expanded system_job assign.sweep {'by': 'dean-rivera', 'reason': 'the sweep widened the audience'}`, 85 events in all. The stranger printed `GREEN: 4 anchored card(s); all 85 events covered and verified against your CA bundle(s) (head pinned and reached)`, and the run ended `RESULT: OK 1`.

### The maker's 27, re-driven on the cured bytes

| sabotage | leg the docstring assigns | run line | verdict | RED at | first failure (to 140 chars) | restore |
|---|---|---|---|---|---|---|
| s01-notice-owner-not-the-route | ① | `exit=1 Ran 1 test in 20.336s FAILED (failures=1)` | RED | `:374` (① block) | AssertionError: Tuples differ: ('draft', 'seat-nobody') != ('draft', 'seat-loop-desk') | blob==HEAD:True status-lines=0 |
| s02-no-work-order-drafted | ① | `exit=1 Ran 1 test in 19.989s FAILED (failures=1)` | RED | `:366` (① block) | AssertionError: Tuples differ: (1, 1, 0) != (1, 1, 1) | blob==HEAD:True status-lines=0 |
| s03-routed-clock-never-breaches | ② | `exit=1 Ran 1 test in 19.915s FAILED (failures=1)` | RED | `:382` (② block) | AssertionError: 0 != 1 : {'notice_tasks': 0, 'card_tasks': 0, 'ack_tasks': 0, 'routed_tasks': 0} | blob==HEAD:True status-lines=0 |
| s04-page-window-gate-inverted | ② | `exit=1 Ran 1 test in 20.255s FAILED (failures=1)` | RED | `:383` (② block) | AssertionError: 0 != 1 : {'stale_pages': 0, 'pages_sent': 0, 'quarantine_pages': 0, 'high_need_pages': 0, 'reason': 'window_open'} | blob==HEAD:True status-lines=0 |
| s05-page-seal-carries-a-reporter | ② | `exit=1 Ran 1 test in 23.370s FAILED (failures=1)` | RED | `:743` (⑥ block) | AssertionError: Lists differ: ['ack[31 chars]', 'kind', 'page_id', 'reporter', 'subject_id', 'subject_kind'] != ['ack[31 chars]', 'kind', 'p | blob==HEAD:True status-lines=0 |
| s06-page-ack-closes-the-task | ② | `exit=1 Ran 1 test in 20.219s FAILED (failures=1)` | RED | `:487` (④ block) | AssertionError: Lists differ: [] != ['card_waiting_owner_assigned'] | blob==HEAD:True status-lines=0 |
| s07-page-acked-twice | ② | `exit=1 Ran 1 test in 20.854s FAILED (failures=1)` | RED | `:484` (④ block) | AssertionError: 200 != 409 | blob==HEAD:True status-lines=0 |
| s08-expired-token-accepted | ③ | `exit=1 Ran 1 test in 19.889s FAILED (failures=1)` | RED | `:439` (③ block) | AssertionError: Items in the first set but not the second: | blob==HEAD:True status-lines=0 |
| s09-directory-disable-ignored | ③ | `exit=1 Ran 1 test in 19.780s FAILED (failures=1)` | RED | `:456` (③ block) | AssertionError: 200 != 401 : a seat that has left still acts on the token it held | blob==HEAD:True status-lines=0 |
| s10-session-ttl-24h | ③ | `exit=1 Ran 1 test in 20.789s FAILED (failures=1)` | RED | `:404` (③ block) | AssertionError: 'Max-Age=43200' not found in '<the session cookie: a test token under the fixture secret, not reproduced> | blob==HEAD:True status-lines=0 |
| s11-logout-leaves-the-cookie | ③ | `exit=1 Ran 1 test in 19.470s FAILED (failures=1)` | RED | `:467` (③ block) | AssertionError: 200 != 401 | blob==HEAD:True status-lines=0 |
| s12-expired-told-apart | ③ | `exit=1 Ran 1 test in 20.483s FAILED (failures=1)` | RED | `:439` (③ block) | AssertionError: Items in the first set but not the second: | blob==HEAD:True status-lines=0 |
| s13-validate-at-assign-off | ④ | `exit=1 Ran 1 test in 19.970s FAILED (failures=1)` | RED | `:496` (④ block) | AssertionError: 200 != 409 : {\'assignee_ref\': \'loop-nobody\', \'ack_minutes\': 30}: {"assignment_id":"ea20c005-8cac-4e2b-990b-550826c5447 | blob==HEAD:True status-lines=0 |
| s14-anyone-acknowledges | ④ | `exit=1 Ran 1 test in 19.862s FAILED (failures=1)` | RED | `:505` (④ block) | AssertionError: 200 != 403 : the dispatcher minted the assignee's acceptance | blob==HEAD:True status-lines=0 |
| s15-acceptance-sealed-as-dispatcher | ④ | `exit=1 Ran 1 test in 23.727s FAILED (failures=1)` | RED | `:768` (⑥ block) | AssertionError: Lists differ: [('A'[30 chars]n', 'dean-rivera'), ('A', 'assign.assigned', '[1305 chars]du')] != [('A'[30 chars]n', 'r-okafor | blob==HEAD:True status-lines=0 |
| s16-instruction-typist-not-session | ⑤ | `exit=1 Ran 1 test in 20.210s FAILED (failures=1)` | RED | `:548` (⑤ block) | AssertionError: 'the-machine' != 'dean-rivera | blob==HEAD:True status-lines=0 |
| s17-done-close-walks-nothing | ⑤ | `exit=1 Ran 1 test in 20.667s FAILED (failures=1)` | RED | `:582` (⑤ block) | AssertionError: Tuples differ: ('active', 'acknowledged') != ('active', 'work_done') | blob==HEAD:True status-lines=0 |
| s18-confession-approver-another-seat | ⑤ | `exit=1 Ran 1 test in 21.463s FAILED (failures=1)` | RED | `:651` (⑤ block) | AssertionError: Tuples differ: ('ops-lead', 'ops-lead') != ('dean-rivera', 'ops-lead') | blob==HEAD:True status-lines=0 |
| s19-approval-sealed-as-machine | ⑥ | `exit=1 Ran 1 test in 22.747s FAILED (failures=1)` | RED | `:768` (⑥ block) | AssertionError: Lists differ: [('A'[272 chars]d', 'system_job', 'worker.beat'), ('A', 'notic[1075 chars]du')] != [('A'[272 chars]d', 'human' | blob==HEAD:True status-lines=0 |
| s20-extra-approval-by-second-seat | ⑥ | `exit=1 Ran 1 test in 23.228s FAILED (failures=1)` | RED | `:768` (⑥ block) | AssertionError: Lists differ: [('A'[353 chars]A', 'notice.approved', 'human', 'ops-lead'), ([1120 chars]du')] != [('A'[353 chars]A', 'page.a | blob==HEAD:True status-lines=0 |
| s21-export-ungated | ⑥ | `exit=1 Ran 1 test in 22.531s FAILED (failures=1)` | RED | `:722` (⑥ block) | AssertionError: \'{"events":[{"event_id":"5383b8be-9fe6-486b-[140330 chars]9}]}\' != \'{"detail":"this seat has no witnessed sessi[118 chars | blob==HEAD:True status-lines=0 |
| s22-dispatch-lane-ungated | ⑥ | `exit=1 Ran 1 test in 19.779s FAILED (failures=1)` | RED | `:395` (③ block) | AssertionError: 200 != 401 : {"pages":[{"page_id":"7b0288a7-05e1-4063-9934-b8bb064c14cd","subject_kind":"escalation_task","subject_id":"7b57 | blob==HEAD:True status-lines=0 |
| s23-verifier-canonical-skipped | ⑥ | `exit=1 Ran 1 test in 23.601s FAILED (failures=1)` | RED | `:822` (⑥ block) | AssertionError: 0 != 1 : GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached) | blob==HEAD:True status-lines=0 |
| s24-correction-miss-echoes-id | ⑤ | `exit=1 Ran 1 test in 20.824s FAILED (failures=1)` | RED | `:637` (⑤ block) | AssertionError: \'0fb51c76-ba21-4383-92f7-5be9384cd476\' unexpectedly found in \'{"detail":"no sealed correction is readable for that id on  | blob==HEAD:True status-lines=0 |
| s25-stale-answered-twice | ② | `exit=1 Ran 1 test in 20.470s FAILED (failures=1)` | RED | `:534` (④ block) | AssertionError: 200 != 409 | blob==HEAD:True status-lines=0 |
| s26-reopen-guard-open | ⑤ | `exit=1 Ran 1 test in 23.002s FAILED (errors=1)` | RED | `:684` (⑤ block) | psycopg.errors.CheckViolation: new row for relation "cards" violates check constraint "cards_prior_terminal_check | blob==HEAD:True status-lines=0 |
| s27-ratify-ignores-a-named-actor | ⑤ | `exit=1 Ran 1 test in 24.916s FAILED (failures=1)` | RED | `:602` (⑤ block) | AssertionError: 200 != 422 | blob==HEAD:True status-lines=0 |

Counted from the generated table: `grep -c "| RED |"` → **27**; `grep -c survives` → **0**; `grep -c "blob==HEAD:True status-lines=0"` → **27**. Every one is RED at the same leg as in round one, at the cured module's line numbers. s08 and s12 fire at ③'s new refusal-set line (:439); s24 fires at the moved correction probe (:637).

## R-3. Each cured claim, read against its assertion

- **B1 is cured.**
  - *The claim* (docstring ③, :41): "no cookie, a 12-hour-old token, this seat's own live payload under a changed signature, and a live payload signed with another key get the SAME 401, and the refused act writes nothing (each forged payload is asserted to parse and name a live seat, so only the signature refuses it)".
  - *The assertions* (:425-443):
    - `resigned` keeps the live `msg` and changes `sig[0]`.
    - `foreign` is `mint_token(me, T1)` under `mock.patch.dict(os.environ, {"SPINE_SESSION_SECRET": "another-campus-key"})`. `session._secret()` reads the environment on every call (`session.py:269-278`).
    - For both, the payload is decoded and `(op, tid) == (me, T1)` and `exp > time.time()` are asserted, and `foreign`'s signature is asserted to differ from the real one.
    - The four cookies must give exactly `{(401, flat.text)}`, and no assignment may be written.
  - *What the plants show:*
    - m01 (no signature check) is RED at :439, and the failure shows a forged cookie ASSIGNED the card: `(200, '{"assignment_id":…,"assigned_by":"dean-rivera"}')`.
    - m14 (the compare skips the signature's first character, the one `resigned` changes) is RED at :439 with a `200`.
    - m13 (a valid signature over an expired `exp` accepted within a doubled window) is RED at :439 with a `200`: the aged token acted.
    - So each of the three refused tokens is refused by the guard its words name. The words and the assertions agree.
- **B2 is cured within the words it now uses.**
  - *The claim* (docstring ⑥, :44): "every SEALED human act on the campus as one exact list … The list takes every event under a human actor and every event whose word the product classes as human (`store.fold.HUMAN_ACT_LITERALS`) or as one either may seal (`test_human_act_actor.MIXED_ACTOR_LITERALS` …) … no act missing, none extra, no human word under the machine's name or another seat's".
  - *The assertion* (:758-768): `vocabulary = HUMAN_ACT_LITERALS | actors.MIXED_ACTOR_LITERALS`; the list takes `e["actor_type"] == "human" or e["literal"] in vocabulary`; it must equal 26 tuples exactly.
  - Recounted on my round-two export by the same filter: `listed: 26`. The five machine tuples are the two machine `route.resolved` and the three `workorder.linked`.
  - *What the plants show:*
    - m07, a HUMAN-class word under the machine, is RED at :768.
    - m15b, a word in neither set under another seat's human actor, is RED at :768 through the `actor_type == "human"` arm.
    - m15a, a word in neither set sealed under the machine's name, survives. The word is `impact.expanded`. Captured, the export carries `24 impact.expanded system_job assign.sweep` beside `23 assign.acknowledged human r-okafor`. The stranger printed `GREEN: 4 anchored card(s); all 85 events covered …` and the module printed `RESULT: OK 1`.
  - *Why m15a is not a finding against the claim.* It is outside the claim's own words. An event sealed under the machine is not a "sealed human act". The docstring defines a "human word" as one the two sets class. `store/fold.py:139-146` holds `impact.expanded` out of `HUMAN_ACT_LITERALS` on purpose: "UNSEATED 2026-09-24 … held out as it was before U11f. It comes back with whatever producer his ruling on the word brings". A witness that typed the word in would decide that open question by accident (§3.12). The ceiling should be named; see A13.
- **B3 is cured.**
  - *The claim* (⑤'s refusals, :48-50): "a correction naming an event that is sealed on another card of this campus, card B's report (404, the id not echoed)".
  - *The assertion* (:625-637):
    - `[elsewhere] = self._sealed(b, "report.received")` reads card B's one folded report through the gated ledger route. The unpacking asserts there is exactly one.
    - The correction on card A names it with card A's own notice.
    - The answer must be 404 and must not echo the id.
  - *What the plants show:*
    - m11b (the card predicate dropped from `issue_correction`'s event check) is RED at :634: `200 != 404 : card A was corrected by card B's event: {"staged":true,"harm_correction":true,"issued_by":"dean-rivera"}`.
    - m16 (the NOTICE's card predicate dropped, a correction naming another card's notice) survives.
    - m17 (the confession route's card predicate on its correction dropped) survives.
    - Neither m16 nor m17 is claimed: ⑤ claims the event refusal for corrections, and for confessions only the expiry 422 and the second-confession 409. m17 is also backed by a second check: `authorize_confession_send` re-checks `str(event_card) != str(card_id)` (`confession.py:1219`), where it would answer 409, not 404. See A14.

## R-4. Is taking `MIXED_ACTOR_LITERALS` from a test module honest for a witness?

**Yes, as a named dependency; no, in one phrase.**
- **Why it is honest.** The set is not retyped in the rehearsal. It is the only place in the repository that classes the mixed words: `fold.py` names them only in comments, and the set's own comment says "NOTHING AT RUNTIME READS THIS SET" (`test_human_act_actor.py:143-189`; the sentence is at :180). Its completeness is held by that module's tooth two (`test_EVERY_production_HUMAN_ACTOR_site_is_CLASSIFIED`, :560). Tooth two sweeps every production module's AST for the constant `"human"` and requires each literal those sites seal to be in `HUMAN_ACT_LITERALS | MIXED_ACTOR_LITERALS`, with the two sets disjoint and inside `CLOSED_LITERALS`.
- **Why the dependency fails loud.** Any change to the set that touches this story reddens the rehearsal. Growing the set pulls new events into the list, and the list is exact. Dropping `route.resolved` or `workorder.linked` takes expected tuples out of the list, and the list is exact. A word dropped from the set is still caught by tooth two if any production site seals it with a human.
- **The import is safe.** It is `import … as actors`, a module, so its TestCase is not collected here. The module's top level only assigns constants: its top-level statements are imports, the assignments at :134, :137, :143, :199, :217 and :311, and the `__main__` guard.
- **What is not honest is one phrase.** The docstring says "whose word **the product classes** as human (…) or as one either may seal (`test_human_act_actor.MIXED_ACTOR_LITERALS` …)", and the code comment says "The vocabulary is the product's, never typed here" (:752-753). For the mixed half, it is the guard suite's classification, not the product's. The docstring does name the file, so a reader can see where it comes from. See A15.
- **Not established here:** whether tooth two is carved out under `TESTING_DOCTRINE.md` §5. `git grep` of `exchange/investigations/` and `exchange/TESTING_DOCTRINE.md` finds no disposition that names it. If it were ever deleted, this witness's vocabulary would lose its completeness guard silently. That is a reason for the product constant the maker names in its own open concern 1.

## R-5. The stranger's process, on the cured module

- **The calls, unchanged.** The two verifier calls are still `subprocess.run([sys.executable, VERIFIER, path, "--ca", ca_path, "--head", …])`. The first is in `_skeptic` (`test_living_loop.py:2522-2525`) and runs on the route's own bytes. The second is in the module, on the re-attributed copy. The cure added no in-process verifier: its new imports are `base64`, `unittest.mock`, `store.fold.HUMAN_ACT_LITERALS` and `tests.test_human_act_actor`.
- **Captured.** `<scratchpad>/4552/capture_r2.py` is round one's spy, writing to `capture-r2/`. It ran exit 0, `Ran 1 test in 23.454s`, `OK`:
  - `CALL 0 … proof.json --ca …/ca.crt --head 84:b39e80160b75391b18e4e268a710f97a705d8e14047ddc78489ead8f8e942ba0` · `exit=0 first=['GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached)']`
  - `CALL 1 … re-attributed.json … --head 84:b39e8016…` · `exit=1 first=["RED [canonical]: event seq 23 — the canonical bytes do not reflect the event's own columns"]`
- **By hand, on that export**, with the same CA and head:
  - on the export: `GREEN: 4 anchored card(s); all 84 events covered and verified against your CA bundle(s) (head pinned and reached)`, `hand-run exit=0`;
  - on the forged copy: `RED [canonical]: event seq 23 — …`, `hand-run forged exit=1`.
  - Seq 23 is `('assign.acknowledged', 'human', 'r-okafor')`.

## R-6. The base modules, on `3ab46adb`

Run sequentially on worker 4552 (`run.sh`); each line is copied from its log under `<scratchpad>/4552/r2/`:
- `test_journey_2_operator_accepts`: exit 0, `Ran 1 test in 23.016s` / `OK`. Under the capture spy: `Ran 1 test in 23.454s` / `OK`.
- `test_full_loop_rehearsal`: exit 0, `Ran 1 test in 21.055s` / `OK`
- `test_living_loop`: exit 0, `Ran 20 tests in 39.464s` / `OK`
- `test_walk_join`: exit 0, `Ran 1 test in 18.933s` / `OK`

## R-7. The walls, on the cure

- The cure adds no address, phone, URL or walled path. Scanning its 110 added lines (`git diff 497263af 3ab46adb` `+` lines) found no `@`, no `http`, no run of seven or more digits, and none of `Libration Docs`, `sheets/`, `founder-lane`, `sealed-lane`, `DOSSIER` or `ANSWERS`.
- It touches no walled path, no sealed file, no product file, no migration and no ledger. `git diff --numstat 497263af 3ab46adb` shows one path, the module.
- It adds no new dependency. `unittest.mock` and `base64` are the standard library.
- `foreign` is signed with the fictional key `"another-campus-key"` under `mock.patch.dict`, which restores the environment on exit.
- **The maker's restated ledger rows are true to W2 at `3ab46adb`.**
  - J-2.interrupted: "no cookie, an expired token, a changed signature and a token signed with another key are refused alike, and the refused act writes nothing". m01, m13 and m14 are all RED at :439.
  - J-2.unavailable now carries A1's product finding ("any witnessed seat may answer a page addressed to the on-call contact (no seat binding)"). It anchors `route:POST /api/console/stale/{task_id}/resolve` beside the escalations route that its other witness walks.
  - All rows stay AMBER. None is proposed GREEN.

## BLOCKING

**None.** B1, B2 and B3 are cured:
- m01 is RED at :439;
- m07 is RED at :768;
- m11b is RED at :634.

Each cured claim's words now match what its assertions prove (R-3). My extra plant against each claim was refused where the claim's words reach: m13 and m14 for ③, m15b for ⑥. Where they survived (m15a, m16, m17), the plant lies outside the claim's words. Those are advisories below, not grounds.

## Advisory

- **A13. Name ⑥'s ceiling in the docstring.**
  - A word in neither class, sealed under the machine's name, is outside the list. m15a shows it with `impact.expanded`: GREEN, and sealed into a stranger-verified export.
  - The product holds that word unseated until the founder rules (`fold.py:139-146`), so the rehearsal must not class it. The docstring should say so in one sentence rather than leave the reader to infer it from the definition.
  - The code comment's unqualified "none under the machine's name" (:757-758) is broader than the docstring cell's "no human word under the machine's name". It should carry the same qualifier.
- **A14. Two card predicates near B3 are witnessed by nothing in this module.**
  - m16 drops the correction's notice-on-card check (`correction.py:76`): GREEN.
  - m17 drops the confession route's correction-on-card check: GREEN, with the act's own re-check behind it (`confession.py:1219`, which would answer 409, not 404).
  - Neither is claimed. Whether another module witnesses them is not established here.
- **A15. "The product classes" overstates the mixed half's provenance.**
  - `MIXED_ACTOR_LITERALS` is the guard suite's classification, held complete by tooth two; no product code reads it (R-4).
  - Wording fix: "the words the fold refuses without a human (`HUMAN_ACT_LITERALS`, the product's) and the words the guard suite classes as either's (`MIXED_ACTOR_LITERALS`, held complete by tooth two)". The same fix applies to "The vocabulary is the product's" (:752).
  - The maker's own open concern 1 names the better cure, a product constant. That is a product unit.
- **A16. A misattribution in the maker's report.** Its cure section says "Per the door's report, the campus in this fixture is one tenant". My report says nothing about tenants: `grep -n -i tenant` of the report above this section finds only hunk text, in B3 and A1. The second-tenant probe was the coordinator's ask, not mine. This is in the report's words only; the module is unaffected.
- **A17. The red-first header names the base, not the module.** "MEASURED on this module at `d96e4277`" (:102): the module measured is `3ab46adb`'s, over `d96e4277`'s product. This is wording.
- **A18. My round-one A1, A2, A3, A8, A9, A10 and A12 stand as written.** A4, A5 and A6 are taken in the docstring. A7 is taken in the restated rows.

## Could not verify

- **CI's OpenSSL 3.0.x path.** Doors 4506 and 4510's could-not-verify stands. My GREENs are local.
- **Whether `test_human_act_actor`'s tooth two is carved out** under `TESTING_DOCTRINE.md` §5. I found no disposition naming it (R-4).
- **Whether another module witnesses m16 or m17.** I ran only this module under them.
- **The maker's session-internal figures** in its cure section: its tokens, its wall time, its run counts, its checker run (not named in this brief; I did not run `check_landing.py`) and its push line. The remote branch's sha equals `3ab46adb`.
- **`test_tenancy_guard` and `test_suite_integrity`.** The maker reports both green on the cure. I did not run them: this brief names the base modules only.

## R-8. Cost of this re-check

- **Tokens:** about 30,000. The session counter read 14,671,901 at this re-check's first command and 14,642,345 at 12:58:20Z, after the worktree's removal and before this section was assembled: 29,556. This is the counter's figure, not a per-call meter.
- **Tool uses:** about 45, counted by hand from this transcript; not instrumented.
- **Wall time:** about 21 minutes, from `12:37:36Z` (the fetch) to `12:58:20Z` (the removal), by `date -u`, plus the assembly.
- **Module runs on worker 4552:** 42 of the journey-2 module, and the three base modules once each, 45 runs in all. The 42 are:
  - 1 green run;
  - 1 run under the capture spy;
  - 9 cure plants;
  - 1 m15a capture;
  - the maker's 27 re-driven.
  - `ls runs | wc -l` → 46: round one's 40 names plus six new ones (m13, m14, m15a, m15b, m16, m17). Every file of a re-run name is overwritten; round one's copies are in `runs-round1/`.
- **Cleanup:** the throwaway is removed (`git worktree remove` exit 0; `worktree list | grep -c 4552/wt` → 0). My container is gone (`docker ps -a | grep -c -x spine-intake-test-pg-4552` → 0).
- **Not delegated:** nothing. I spawn no agents.

SAFE
