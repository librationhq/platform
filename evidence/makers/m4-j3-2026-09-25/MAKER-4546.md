*Landed copy: 4 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4546 — M-4, journey rehearsal 3 of 5: the recipient receives protective guidance

Maker: worker 4546 (Opus 5.5, xhigh). Branch `claude/m4-j3-recipient-guided-4546`, worktree `~/Work/.libration-platform-worktrees/m4-j3-4546`, container `spine-intake-test-pg-4546` (port 10047). I spawned no agents. The branch was pushed and not landed. I opened no pull request.

## 1. The tip

- `git rev-parse origin/main` at my start (2026-09-25T10:37:33Z, read from `date -u`) returned **`d96e4277c8b1bf72ea762a0dcefe0bf117b00764`**.
- The U11i check passed. `git show origin/main:packages/spine/notify/correction.py | grep -n -A15 RETURN_HOLDS` prints `RETURN_HOLDS` at line 203 with nine words: `reopen_not_sealed`, `correction_not_sealed`, `correction_unreadable`, `awaiting_confession`, `last_inch_open`, `never_sent`, `no_last_inch`, `unreached`, `reach_unreadable`.
- **The branch was pushed at `24b20f026469b98225f8892661f9bd457729d4c4`.**
- `origin/main` moved while I worked. It now reads `94a280e3`, which is journey 5's landing and its records. My branch is built on `d96e4277` and was not rebased (see §7, item 1).

## 2. The unit — what it walks, leg by leg

The unit is one module, `packages/spine/tests/test_journey_3_recipient_guided.py`, with one class (`RecipientGuided`) and one method: `test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them`.

**What it reuses.** It uses the living loop's campus, borrowed whole the way journey 5 did it: `setUpClass`, `tearDownClass`, `_understanding`, `_beat`, `_report`, `_notice_of`, `_rows`, `_sign_in`, `_authority` and `_skeptic`, with no subclass. It also uses `VERIFIER` from `test_third_party_verifier`.

**What is new.** One test double, `Phones(loop.FakeWire)`. It adds a dictionary of the body each phone received, and it raises `sms.py`'s `SendAmbiguous` for one number.

**The line between acts and seams.** After the campus fixture, the module calls no organ. Every act by a member, a recipient or a named human goes through an HTTP route. Every machine act is `worker.beat`, with the local test-TSA signer on every beat. The only write outside routes and beats is ⑤'s probe, which the schema refuses.

The story takes place on Loop Hall, whose four residents are Wren, Okafor, Nadia and Tam. Each leg below states the property it asserts and the refusal that proves it.

| leg | ledger row | property asserted | refusal asserted |
|---|---|---|---|
| ① authorized | J-3 | After the understanding beat the notice is `draft`. The words the console showed before signing (`source: notice_columns`) are byte-equal to the words the signature binds (`source: signed_artifact`). | A cookieless approve returns 401. A body carrying `approver_ref` returns 422. |
| ② the wire | J-3, J-3.delivery | One beat produces four fates, asserted as an exact dictionary of `delivery_projections`: Okafor `gateway_accepted`; Wren `failed` with the carrier's refusal text; Tam `outcome_ambiguous` with the transport's text; Nadia `endpoint_suppressed` · `opted_out`. Okafor's phone body is exactly the signed words, then a newline, then her own row's `/n/{page_token}`. | The wire's accepted list is exactly Okafor's number, so Nadia's STOPped number never reaches the wire. |
| ③ the page | J-3, J-all.privacy | The link taken off her phone, fetched with no session, returns 200. The page shows the triad (`Owner: seat-loop-desk.`, `Approved by dean-rivera on `, `This notice is valid until `), the 911 line, and the sentence "The notice's own content is not published here yet." A tap inside the ruled window says "was not added". | An unknown uuid token returns 404. The page contains no other resident's ref, number or token, and not her own ref or number. The card's open notices read (Q-13's declared-open posture) contains no resident's ref, number or token. |
| ④ the last inch | J-3.delivery (J-2.unavailable's J3 half) | The dispatching beat's `last_inch.opened` is 2. This notice's queue is exactly `[(Wren, channel_failed, high_need True), (Nadia, endpoint_suppressed, False)]`, so Wren comes first and Tam is absent (the disclosure pin). After a named human resolves Wren's task, the queue is Nadia alone. | A cookieless queue read returns 401 (R3). A resolve body carrying `resolver_ref` returns 422. |
| ⑤ the unknown | J-3.delivery | Tam's row is `outcome_ambiguous` (asserted in ②). | `UPDATE … SET state='queued'` on Tam's row raises `RaiseException` "may not move outcome_ambiguous → queued" (0089's edge list). |
| ⑥ one channel | ruling 116, R1 | Okafor texts STOP (200, `consent`). A named human corrects the record, naming Okafor and Nadia harmed. The apology beat, run with both wires, puts nothing on SMS and exactly Okafor's address on email. The apology's queue is exactly Nadia (`endpoint_suppressed`) and Okafor (`endpoint_suppressed`). The apology's rows are: SMS withheld for both; email `dispatched` for Okafor and withheld (`opted_out`) for Nadia. | A correction body carrying `actor_ref` returns 422. A harmed set sent as a string returns 422. |
| ⑦ the clock | J-3.stale-approval | A second correction names Tam, and its confession carries a three-second expiry. The beat with no wire reports `dispatch` `unconfigured`. After a 4-second sleep, the beat with a wire sends nothing, and the confession stays `approved`. | The beat refuses exactly one item, and its refusal names `EXPIRED`. |
| ⑧ the second tap | J-3 | The module waits until `accepted_at` plus the policy row's seconds has passed, measured on the database clock. The tap is then counted, and the page says "A fetch is not a claim that anyone read it." Her row is still `('gateway_accepted', None)`. | — |
| ⑨ the stranger | J-3, J-all.privacy | The final beat folds and anchors. `_skeptic` fetches the route's bytes, writes them to a file and runs the published CLI in another process with `--ca` and `--head`: exit 0, `GREEN:` and "head pinned and reached". From the bundle alone: this card's story appears in order (12 literals, from `report.received` to `delivery.page_fetched`). The count of human acts on the card, by `(literal, actor_ref)`, is exactly `{report.received/reporter: 1, notice.approved/dean-rivera: 3, restore_reach.resolved/dean-rivera: 1, correction.issued/dean-rivera: 2}`. The moves out of `sending`, as a set of (channel, to, wire), are exactly four, all `fake`. The `delivery.endpoint_suppressed` seals, as a set of (member, channel, why, notice), are exactly four, with Okafor's apology withheld on SMS only. The page-fetch payload's keys are exactly `delivery_id`, `fetch_count` and `first_fetched_at`, with her delivery id and count 1. | A cookieless export returns 401 (C2-3). The bundle with Wren's `sending → failed` rewritten as `gateway_accepted` is judged by the CLI in its own process with the same pins: exit 1, `RED [canonical]`. |

**Named, not asserted, in the docstring.** Door 4525's A7 is still there: after a named human resolves Wren's task, the next beat opens a new one for her. I measured this in my exploration run: the export's seq 31 is a fresh `restore_reach.opened` for Wren, after seq 29 `restore_reach.resolved`. It is docketed at `exchange/DOCKET-2026-09-25.md` line 128.

## 3. Legs not walked

Each item gives the ledger row it belongs to and the exact missing mechanism. The same list is in the module's docstring.

1. **U11i's `never_sent`** (J-3.delivery; U11i). This hold needs a confession row still `queued` when the confession ends. `cascade.plan_channels` never holds or staggers a harm correction ("never held … never staggered"). `run_send` drives every due row in the same pass that mints it. Email rows are minted only when an email seam is present (`run_send`'s docstring). So no running process leaves a confession row queued at its end. `test_terminal_organ` plants the shape by fixture (`state="notice_active", reach="queued"`).
2. **U11i's `no_last_inch`** (J-3.delivery; U11i). This hold needs either (a) every row of a harmed person to be `declaration_revoked`, or (b) a harmed person with no delivery row.
   - (a) No production writer of `declared_dependencies.revoked_at` exists. `git grep "UPDATE spine.declared_dependencies"` outside the tests finds nothing.
   - (b) `run_send` mints one row per person per channel for everyone in the signed snapshot. A harmed ref with no membership is refused before any row exists (`confession.py`: "FAIL LOUD — never a fabricated reason_ref").
3. **U11i's `correction_unreadable`** (J-3.delivery; U11i). This hold needs a correction the fold quarantines (for example, one with no `_actor`) or one whose harmed set is not a list. The corrections route seals the session's handle as the actor and refuses a harmed set that is not a list. ⑥ witnesses the 422, and sabotage S27 shows the route is what keeps that shape out.
4. **The reconcile of an ambiguous send** (J-3.delivery; G-A10-b). No organ resends. `delivery.resent_on_ambiguity` is ratified, but 0089's edge list gives `outcome_ambiguous` no way out (⑤ witnesses the refusal). `mark_ambiguous` is not run by the worker (`worker.py`: "`resume_send` and `mark_ambiguous` are not run").
5. **A dead-letter and a reaper** (J-3.delivery, AC-10; G-A10-a). A refused item goes back to `pending` and is retried on every beat (`worker.py::_dispatch`). ⑦'s refused apology is one of these. The docstring names this; the module does not assert it.
6. **Ruling 116's owed half** (G-J1-b2): "email opt-out arrives with the first email's own link". No email body carries an opt-out link or logic. `git grep -i "unsubscribe\|List-Unsubscribe"` in `packages/spine`, outside the tests, finds only the SMS keyword list in `api/app.py:661`.
7. **What is known, on the page** (J-3). The page carries only the triad, and says the content "is not published here yet" (`api/app.py::_notice_html`). The signed body (§7, item 3) points the reader to the link "for what is known". I report that wording in §7 and do not assert it, because it is template wording.
8. **A reply path and a real wire** (J-3). Nothing threads a recipient's reply to the notice, and a running process wires no SMS or email provider (ruling 71). Both are in the ledger's own J-3 text.
9. **Walkable, and not walked here** (J-2.unavailable).
   - The high-need page to the on-call: `paging.py`'s third arm, on the seam. It needs a campus window seam and an on-call contact, and this campus configures neither. My exploration run's beat reported `"page": {"unconfigured": "calendar_window (the page fires after hours)"}`. The docstring does not assert this.
   - The send freeze: the fence's other leg, which the living loop already walks. The brief's leg list asked for the expiry.

## 4. Ledger — the row text I propose (the hand applies it; I did not edit the ledger)

The rows below start from the current `origin/main` text (`94a280e3`); J-all.privacy already carries journey 5's witness there. What I propose:

- **Witness column.** Append my witness to the four rows below, with `; ` as the separator.
- **Evidence column.** Append the path of this landing's door report, which does not exist yet.
- **State.** No state moves. Every row stays **AMBER**. Two reasons: the wires are fakes, and my module drives the published verifier's OpenSSL path, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x.
- **E\*.** By §2's letter the test qualifies for E\*: its public entries are routes and the beat, and its artifact is the CLI's verdict in its own process. Admission is a dated append to `exchange/TESTING_DOCTRINE.md` §8, which is the hand's act.
- **HEDGED.** Adding the module to `test_capability_ledger.py`'s `HEDGED` would be a checker change. Journey 5's module is not in `HEDGED` on main either.

The witness string to add:

`tests/test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them`

The proposed rows, verbatim (`<door>` is this landing's door report path):

```
| J-3 | journey | Recipient, receiving protective guidance (essential journey 3). It runs over the fake wires in tests only. A running process wires no provider, so no recipient can receive anything. There is no reply path. The J-3 rehearsal walks one notice from a named human's signature to the phones (the signed words and each recipient's own link, byte-equal to what the seat was shown), the page that link opens (the triad; a prefetch not counted, a later tap counted and never a read), and the route's export GREEN in the published CLI's own process with the CA and the head pinned. The page carries no content ("not published here yet") | route:GET /n/{token}; organ:dispatch | tests/test_notice_page.py::NoticePage::test_the_page_RENDERS_the_triad_and_RECORDS_a_fetch_never_a_read; tests/test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them | n/a | evidence/maps/journeys-2026-09-24.md; evidence/doors/n2c-wire-in-2026-09-24/DOOR-4464.md; <door> | AMBER |
| J-3.stale-approval | journey | Failure path, stale approvals (J3). The epoch fence re-derives at the wire, and an expired notice never flies (the J-3 rehearsal: an apology with a three-second expiry held at T0 is refused by name once its clock has passed and stays `approved`). G-1 is not on `main` | packages.spine.notify.dispatch::current_epoch; organ:lifecycle | tests/test_living_loop.py::LivingLoop::test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it; tests/test_revoked_during_hold.py::RevokedDuringHold::test_a_declaration_REVOKED_during_the_hold_WITHHOLDS_at_RELEASE; tests/test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/n2c-wire-in-2026-09-24/DOOR-4464.md; <door> | AMBER |
| J-3.delivery | journey | Failure path, delivery failures (J3, J4). A refusal lands `failed` and opens a last-inch task. An ambiguous send is terminal with no reconcile, and the last-inch sweep opens no task for a person whose only row is ambiguous (restore_reach.py: "NOT ruled"; pinned by the J-3 rehearsal). U11i's `never_sent`, `no_last_inch` and `correction_unreadable` holds have no running-process producer; they are witnessed by fixture only. There is no reaper and no dead-letter (AC-10) | organ:last_inch; packages.spine.notify.send::run_send | tests/test_send_worker.py::SendWorker::test_a_REFUSAL_is_failed_never_dressed_as_delivered; tests/test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; <door> | AMBER |
| J-all.privacy | journey | Failure path, privacy boundaries (every journey). Built: RLS and the tenancy guard, the shield's read half, the no-echo refusals and the shred home (0124). Missing: an elevation producer. The export is the whole tenant chain | migration:0124_a_shreddable_home_for_ai_prose.sql; packages.spine.store.envelope::shred_envelope | tests/test_tenancy_guard.py::TenancyGuard::test_NO_STATEMENT_TOUCHES_A_TENANT_TABLE_UNSCOPED; tests/test_notice_page.py::NoticePage::test_the_page_carries_NO_OTHER_PERSONS_ANYTHING; tests/test_journey_5_verifier_establishes.py::VerifierEstablishes::test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE; tests/test_journey_3_recipient_guided.py::RecipientGuided::test_the_RECIPIENT_is_GUIDED_and_a_STRANGER_VERIFIES_what_REACHED_them | n/a | evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md; evidence/doors/n2c-wire-in-2026-09-24/DOOR-4464.md; <door> | AMBER |
```

- I did not touch **R-S7.page**, which is GREEN. Adding a witness there needs a green-run line in its evidence (rule 13).
- I did not touch **J-2.unavailable**. My module walks the last inch that row's resolve route closes, but not its page or its stale clocks. Adding the witness there is the hand's call.

## 5. Evidence (brief items 1–5)

### 1. The module and the three base modules, green

Every module ran at `24b20f02` as `SPINE_TEST_WORKER=4546 python3 -m unittest packages.spine.tests.<module>`, one after another, with output to `scratchpad/4546/final/<module>.log`. The result lines below are verbatim (`grep -E "^Ran|^OK|^FAILED"`):

| module | result line | verdict |
|---|---|---|
| `test_journey_3_recipient_guided` | `Ran 1 test in 37.446s` | `OK` |
| `test_walk_join` | `Ran 1 test in 26.238s` | `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 28.101s` | `OK` |
| `test_living_loop` | `Ran 20 tests in 56.395s` | `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 27.089s` | `OK` |
| `test_suite_integrity` | `Ran 6 tests in 29.738s` | `OK` |
| `test_archmap` | `Ran 13 tests in 5.053s` | `OK` |

- I ran the tenancy guard and suite integrity because my module adds SQL statements. The guard's scan excludes `/tests/` (`test_tenancy_guard.py` lines 565–566 and 617–618), so it does not read my statements. I ran it anyway, as the standing rule requires.
- After every run, `docker ps -a --filter name=spine-intake-test-pg-4546` printed nothing: the module's `tearDownClass` removes my container.

### 2. Discovery, and the map

- **Discovery.** I did **not** run `python3 evals/statespec_shards.py` itself (§6 says why). I called its own discovery and partition functions, which run no test and touch no container:
  ```
  python3 -c "import os,sys; sys.path.insert(0,'evals'); import statespec_shards as s; m=s.discover(); …partition(m,n)…check_complete(m,sh)"
  ```
  Output, verbatim:
  ```
  modules discovered: 126
  journey 3 discovered: ['test_journey_3_recipient_guided']
  n=6 shard sizes: [21, 21, 21, 21, 21, 21] check_complete problems: []
  n=6 journey-3 shard index: [6]
  n=2 shard sizes: [63, 63] check_complete problems: []
  n=2 journey-3 shard index: [2]
  cpu_count: 10
  ```
  Here `n=6` is `min(6, cpu_count-2)` on this machine, which is `main()`'s own formula. `n=2` is the 4-vCPU CI case named in the runner's docstring.
- **The map.** `python3 tools/archmap.py --check` before regenerating exited 1:
  ```
  archmap: ARCHITECTURE_MAP.md differs from regeneration at line 838
  ```
  I regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`. The diff is two lines: the count line `**131 files** … 125 match test*.py` becomes `**132 files** … 126 match test*.py`, and `- test_journey_3_recipient_guided.py` is added to the list. After that, the check printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` (exit 0), both at `e6ddd721` and at `24b20f02`.
  The brief expected the map unchanged. It changed because the map lists test files by name, so a new test file moves it. Journey 5's branch made the identical change (§7, item 1).

### 3. The verification in a separate process

This was captured at `24b20f02` by `scratchpad/4546/stranger_capture.py`. The script runs the committed module unchanged and wraps `subprocess.run` in its own process only, to print every call to the published verifier. Verbatim from `final/stranger.log` (temporary paths are as printed):

- **The stranger, over the route's own bytes.**
  - Command:
    ```
    STRANGER argv: /opt/homebrew/opt/python@3.14/bin/python3.14 ~/Work/.libration-platform-worktrees/m4-j3-4546/verifier/verify_libration_export.py /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-proof-88fxmo6h/proof.json --ca /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-tsa-e1ebyu5n/ca.crt --head 47:803dc44d38402ce5e9d9a…
    ```
    The log line is cut at 600 characters by my `cut`. The head value is the same as in the second call.
  - Exit and verdict:
    ```
    STRANGER exit: 0
    STRANGER verdict: GREEN: 1 anchored card(s); all 47 events covered and verified against your CA bundle(s) (head pinned and reached)
    ```
- **The stranger, over Wren's failure dressed as delivered.**
  - Command:
    ```
    STRANGER argv: /opt/homebrew/opt/python@3.14/bin/python3.14 ~/Work/.libration-platform-worktrees/m4-j3-4546/verifier/verify_libration_export.py /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-journey-3-gt5_et2y/dressed.json --ca /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-tsa-e1ebyu5n/ca.crt --head 47:803dc44d38402ce5e9d9a3bb32f26b8527356d961a91125f3f0e412da559a938
    ```
  - Exit and verdict:
    ```
    STRANGER exit: 1
    STRANGER verdict: RED [canonical]: event seq 26 — the canonical bytes do not reflect the event's own columns
    ```
- The same run ended `Ran 1 test in 39.349s` / `OK`.

### 4. The branch

- `git -C <worktree> status --porcelain` printed nothing after each commit, after every sabotage restore and after the push.
- The push was gated on the checker's own exit status (§3.19): `python3 evals/check_landing.py --base d96e4277 --head HEAD > /dev/null 2>&1 || exit 1`, then `git push -u origin claude/m4-j3-recipient-guided-4546`. The checker's recorded run exited 0 and ended `check_landing: ✓ all five checks clean`, with `person-data: ✓ clean over 528 added line(s) in 2 file(s)` and trailers parsed on both commits.
- The remote line, verbatim:
  ```
  * [new branch]        claude/m4-j3-recipient-guided-4546 -> claude/m4-j3-recipient-guided-4546
  ```
  `git rev-parse HEAD origin/claude/m4-j3-recipient-guided-4546` returned `24b20f026469b98225f8892661f9bd457729d4c4` twice.
- `git log --oneline d96e4277..HEAD`:
  ```
  24b20f02 test: journey 3 reads the apology's last inch before its rows, carries its measured red-first record, and cites the gap rows it cannot walk (M-4; maker 4546)
  e6ddd721 test: essential journey 3 — a recipient receives protective guidance, walked as one story to a stranger's verified export (M-4, rehearsal 3 of 5; maker 4546)
  ```
  I use `d96e4277..HEAD` rather than the brief's `origin/main..HEAD` because `origin/main` moved to `94a280e3` during the work. `origin/main..HEAD` still lists the same two commits, since both are absent from main.
- Both commits end in one trailer paragraph: `Landing-Basis: unattended · rulings 89 99 · exchange/RULINGS_2026-09-24.md at d96e4277`, then the attribution trailers. `git log -1 --format=%B e6ddd721 | git interpret-trailers --parse | cut -d: -f1` printed `Landing-Basis`, `Co-Authored-By`, `Claude-Session`.
- **Files changed** (`git diff --numstat d96e4277 HEAD`; lines by `git show HEAD:<f> | wc -l`; sha256 by `git show HEAD:<f> | shasum -a 256 | cut -c1-16`):

  | file | +/− | lines at HEAD | sha256 (16 hex) |
  |---|---|---|---|
  | `packages/spine/tests/test_journey_3_recipient_guided.py` (new) | +526/−0 | 526 | `9809a50f0dc30c14` |
  | `ARCHITECTURE_MAP.md` | +2/−1 | 1417 | `f1375955dc6c50ea` |

- **Revert:** `git revert 24b20f02 e6ddd721`, or, before landing, simply do not land the branch. No product change and no migration.

### 5. Red first — the definitions and the commands behind every number

- **The failure modes, listed before the witness.** For each leg I wrote down the failures the journey must refuse:
  1. the machine approves its own draft;
  2. a caller names the approver, resolver or correction's human;
  3. the words shown and the words signed differ;
  4. the phone carries other words or another person's link;
  5. a STOP is ignored;
  6. a refusal or an ambiguity is dressed as another state;
  7. the page leaks a person, loses the triad or counts a prefetch;
  8. an unknown token is an oracle;
  9. the queue opens without a seat, loses the high-need order, or tasks the ambiguous;
  10. the ambiguity reconciles in silence;
  11. R1 or 116 breaks;
  12. an expired apology flies;
  13. a fetch moves the row;
  14. the export opens without a seat, drops an event, loses the story, the human's name, the wire, the why or the band;
  15. the verifier accepts a rewritten byte.
- **Definitions.** A *sabotage* is one exact-substring replacement in product bytes; the anchor had to occur exactly once, which all 40 did. *Red* means the module run did not end in `OK`. *Restored* means `git status --porcelain` printed nothing and the file's sha256 equals `git show HEAD:<file>`'s.
- **How it was run.** `python3 scratchpad/4546/sabotage.py` ran 40 sabotages against `e6ddd721`. Its tally is `results-e6ddd721.json` (40 entries, 40 `FAILED`, 40 restored clean and sha-equal). Each diff and log is kept as `scratchpad/4546/sabotage/S<nn>.{diff,log}`.
- **The re-measure.** S30 first went red at ⑥'s row assertion rather than at the last-inch claim it witnesses. After ⑥ was reordered in `24b20f02`, I re-ran it with `python3 sabotage.py S30`: red at module line 392, `AssertionError: Lists differ: [] != [('loop-nadia', 'endpoint_suppressed', Fal…`, restored clean and sha-equal.

| id | claim | file (one hunk) | red at (module line: first failing line) |
|---|---|---|---|
| S01 | ① the beat stops at a draft | worker.py: `record_approval` called after drafting | 205: `'approved' != 'draft'` |
| S02 | ① cookieless approve is 401 | console_api approve: guard replaced by a fixed seat | 213: `200 != 401` |
| S03 | ① approver in body is 422 | `ApproveIn` extra=ignore | 216: `200 != 422` |
| S04 | ① shown = bound | compose.py `rendered_body` + text | 222: tuples differ |
| S05 | ② STOP never on the wire | send.py consent condition `False` | 229: Nadia's number in the sent list |
| S06 | ② refusal is `failed` | send.py refusal → `gateway_accepted` | 232: fates dict differs |
| S07 | ② lost send is `outcome_ambiguous` | send.py ambiguity → `failed` | 232: fates dict differs |
| S08 | ② exactly the signed words | send.py body + "Reply HELP…" | 246: words differ |
| S09 | ② her own link | send.py body uses `queued[-1]`'s token | 249: token differs |
| S10 | ③ no other resident on the page | app.py page SELECT owner → all endpoints | 258: another resident's number found |
| S11 | ③ not her own ref | owner → `d.recipient_ref` | 261: her ref found |
| S12 | ③ owner | owner → `card_id` | 269: owner line missing |
| S13 | ③ approver | approver line shows owner | 269: approver line missing |
| S14 | ③ validity | validity sentence replaced | 269: validity line missing |
| S15 | ③ not-published statement | sentence removed | 269: missing |
| S16 | ③ 911 line | line removed | 269: missing |
| S17 | ③ prefetch not counted | window policy key → none | 269: "was not added" missing |
| S18 | ③ flat 404 | 404 → 410 | 270: `410 != 404` |
| S19 | ③ open card read names no one | notice_read `_DELIVERIES` grouped by recipient | 275: `loop-wren` found |
| S20 | ④ queue 401 (R3) | escalations guard removed | 281: `200 != 401` |
| S21 | ④ Wren high-need first | `_high_need` → `set()` | 286: queue list differs |
| S22 | ④ the pin (Tam on no queue) | `_CLOSED` counts `outcome_ambiguous` | 280: `3 != 2` (the opened count, one line above the queue) |
| S23 | ④ resolver in body 422 | `ResolveIn` extra=ignore | 297: `200 != 422` |
| S24 | ④ a named human closes Wren's | resolve CAS `AND false` | the resolve POST raised in the product: `AttributeError: 'NoneType' object has no attribute 'isoformat'` (module line 176, the `post` helper) |
| S25 | ⑤ reconcile move refused | 0089 edge list + `('outcome_ambiguous','queued')` (working tree only) | 307: `RaiseException not raised` |
| S26 | ⑥ actor in body 422 | `CorrectionIn` extra=ignore | 327: `200 != 422` |
| S27 | ⑥ harmed not a list 422 | `harmed_recipients: list[str] \| str` | 330: `200 != 422` |
| S28 | ⑥ R1 | `not harm_correction and` dropped | 344: both STOPped numbers sent |
| S29 | ⑥ 116 per channel | one STOP withholds every channel | 346: `[] != [okafor's address]` |
| S30 | ⑥ stopped channels open a last inch | R1's why → `declaration_revoked` for harm corrections | at `e6ddd721`: 349 (rows); at `24b20f02`: 392 (the queue) |
| S31 | ⑦ expired apology never flies | dispatch.py claim-time `if expired:` → `if False:` | 376: Tam's number sent |
| S32 | ⑧ fetch moves no row | `_record_fetch` sets `carrier_delivered` | 398: row differs |
| S33 | ⑨ export 401 (C2-3) | export guard removed | 407: `200 != 401` |
| S34 | ⑨ GREEN, head pinned | export drops its last event | 411: `RED [truncation]: the chain head is seq 46, not the pinned head seq 47` |
| S35 | ⑨ story in order | resolve sealed as `restore_reach.opened` | 420: `restore_reach.resolved` not found |
| S36 | ⑨ human acts counted | approval `_actor` → `system_job` | 423: Counter differs |
| S37 | ⑨ wire named | `_move` seal without `wire` | 434: `KeyError: 'wire'` |
| S38 | ⑨ withheld why | mint seal `why: None` | 439: sets differ |
| S39 | ⑨ fetch band only | payload + `fetched_by` | 449: keys differ |
| S40 | ⑨ dressed failure RED | verifier's canonical check → `if False:` | 476: `0 != 1 : GREEN: … (head pinned and reached)` |

Module line numbers are those of `e6ddd721`, except S30's second measurement.

## 6. What the brief asked that I did not do, and why

1. **`python3 evals/statespec_shards.py` was not run as a command.**
   - Its `main()` runs every module of the suite on containers `spine-intake-test-pg-1…N` (`n = min(6, cpus-2)` = 6 here). Those container names are not mine, and `start_db()` removes a container of the same name on start.
   - The runner's own docstring names the collision: "nothing stops two hand-runs from choosing the same N and destroying each other".
   - Running it would also have been the suite's `spine-statespec` row, the oracle's work, which my walls forbid.
   - Instead I called the same file's `discover()`, `partition()` and `check_complete()` (§5, item 2). They run no test and start no container.
2. **Brief item 2 expected the map unchanged; it changed.** `ARCHITECTURE_MAP.md` lists test files by name, so it moves by one count line and one name. I regenerated it and included it in the first commit (§5, item 2).
3. **The U11i reach holds were not walked.** `never_sent`, `no_last_inch` and `correction_unreadable` have no running-process producer on this tree (§3). The brief's rule is "left out of the module and named", and that is what I did.
4. **One test double was added.** `Phones` is `loop.FakeWire` plus a body dictionary and a `SendAmbiguous` for one number. No product fake raises `SendAmbiguous`, and the recipient's leg needs the body each phone received. I judge this reuse by extension, not a new mechanism; a door may judge otherwise.

## 7. Cost

- **Tokens.** The session counter's "tokens left" read 15,000,000 at my first turn and 14,489,817 at the last reading before this report. By that counter this unit took **about 510,000 tokens**. That covers reading, writing and every tool result; the counter is the harness's own figure.
- **Tool uses.** About 120, counted by hand from my transcript. This is not machine-measured.
- **Wall time.** 2026-09-25T10:37:33Z (`date -u` at start) to 11:33:39Z (`date -u` at the last check), so **56 minutes** before this report. The sabotage campaign took about 27 minutes of that: 40 runs of 26–31 s each, going by the `Ran … in` lines.
- **Delegation.** Nothing was delegated; I spawned no agents.

## 8. Open concerns

1. **Landing order and the map.** Journey 5 landed on main (`94a280e3`) while I worked, and its branch changed the same `ARCHITECTURE_MAP.md` count line. My branch will conflict on that line by construction. The landing must be re-cut from current main, cherry-picking `e6ddd721` and `24b20f02`, and the map regenerated. It will then read 133/127 with both journey modules listed. I did not rebase or force-push: a new cut is the hand's act.
2. **A7, measured in this journey.** After a named human resolves Wren's last inch, the next beat opens a new task for her, and the export shows a second `restore_reach.opened`. It is docketed (DOCKET-2026-09-25 line 128). In a recipient's journey this means the seat sees a person as unreached again right after walking to them.
3. **The message and the page disagree about what the recipient can learn.** The signed words (`words.body` from the exploration run's `GET /cards/{id}/notices`) end with "Open the link in this message for what is known." The page that link opens says "The notice's own content is not published here yet." and shows only who authorized the notice. This is not a defect I can cure (template wording is the founder's; page content is owed), but a recipient who follows the instruction learns nothing about the incident. I did not assert the template's words.
4. **An ambiguous harm-correction leg would likely be labelled `unreached` — not established.** From reading `correction.py::_reach_holds` and `restore_reach.py`: a harmed person whose only confession row is `outcome_ambiguous` has a row that is neither an ending mark nor `declaration_revoked`, and no task. So the card's holds would say `unreached` ("the clock or the machine IS still running, and the last-inch sweep opens their task when it runs out"). But the sweep never tasks a person whose only row is ambiguous (the disclosure pin). The hold would read as a running clock when nothing is running, much like door 4525's A10 distinction for `no_last_inch`. **I did not drive it.** An investigator or door should drive a reopened card whose confession's wire answers `SendAmbiguous` before this is treated as a finding.
5. **The disclosure pin in ④.** It asserts that Tam is on no queue, which is current, unruled behaviour. It is labelled as a pin in the docstring. A cure (G-A10-b, or a ruling on the ambiguity clock) must move that assertion; S22 shows it goes red when an ambiguous row counts as closed.
6. **R1's queue shape in ⑥.** ⑥ asserts that Okafor gets an apology task even though her email was `dispatched`. This is `restore_reach.py`'s "R1 NOTE … duplicate-over-drop": the STOPped channel's obligation survives, and `dispatched` is below the reach bar. That is canon's side as the module states it. If the founder rules the harmed-person class (the R5 note's open question), this assertion moves.
7. **Timing.** The module sleeps 4 s for ⑦'s clock, plus whatever remains of the page window since the accept for ⑧; about 4.3 s in the exploration run. It runs about 37–39 s. ③'s claim that her first tap is not counted assumes the tap lands within 10 s of the accept. On a machine slow enough to break that, the module goes red (the tap is counted), never falsely green.
8. **The OpenSSL hedge applies.** This module drives the published verifier's OpenSSL path, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x. No ledger row may go GREEN on it (§4).
9. **The STOP reply's wording.** The STOP reply says "opted out of routine texts … Emergency alerts may still be sent." It does not say email continues, which ruling 116 makes true. This is observation only; the sentence may be seated and is not mine to judge.

Revert: `git revert 24b20f02 e6ddd721` · Branch pushed: `claude/m4-j3-recipient-guided-4546` at `24b20f026469b98225f8892661f9bd457729d4c4`

/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/m4-j3-recipient-guided-MAKER-4546.md
