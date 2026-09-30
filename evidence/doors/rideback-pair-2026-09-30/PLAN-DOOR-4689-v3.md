*Saved by the orchestrator from door 4689's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# DOOR 4689: judgment of the ride-back plan v3, whole, against the bytes and the rulings of 2026-09-30

## Basis

**Tips**
- Product checkout: `git rev-parse HEAD` → `8e9a12daa1a1e827421a13e04ec698b807828b31`, `git status --short` empty.
  - `git diff --stat 99b3b45b 8e9a12da` shows three files: `triage/handoff.py` (+56), `tests/test_overlay_release.py` (+332), `tests/test_governed_handoff.py` (8).
  - `git diff --stat 276fde73 99b3b45b` shows two: `test_governed_handoff_races.py` and `tools/stranger_sources.json`.
  - Every other product file the plan cites is therefore byte-identical to the planner's reading.
- Witness branch `claude/gh-ride-back-witness-4696` → `f7b82e814d5d07ee4b14257a3543bfec993aaaa2`, whose parent is `1be34465`. `git diff --stat 1be34465 f7b82e81` shows `test_verification.py` (+1939) and `Holds.test.tsx` (+30).
- Records checkout C → `128b05cd`.

**What I read**
- `S/4685/PLAN-V3.md` (608 lines) whole.
- The cell draft (505 bytes, sha256 `5e1c8190…4888`) and the §5.9 prose draft `s59.txt` (201 bytes, sha256 `5c4fb487…d509`), both recomputed.
- `a2/cell.py`.
- Rulings 134–137, 144, 145 and 147, each with its reading, and the batch-time correction.
- Maker 4696's REPORT's interface section, §1–§15.

**What I ran**
- Four read-only parse scripts in `S/4689/v3/`. Each reads by `git show` and executes no product code:
  - `canon_check.py`: `test_assignment_words`' parse, re-implemented;
  - `bound.py`: the fourteen digests;
  - `shards.py`: the sealed partition, replicated from its source;
  - `trip.py`: the tripwire lexicon, by AST.
- No worktree, no container, no database test, no network, no `gh`.
- The walls were held; no walled path was printed.

**Effort**
- The definition pins extra-high; the founder asked for high. I ran as defined.

## 1. Does v3 do what rulings 134–137 and 147 say?

**Ruling 134.**
- "The No is sealed": `commit_action("resolve_reopen")` seals `verification.negative` in the answer's own transaction (§1.5d).
- "Returns from work-done to in-progress": the same transaction.
- "Answer visible to the operator and the maintainer":
  - the holds row `answered/no` while it is the newest ask;
  - the ledger's `verification.negative`;
  - the queue showing `in_progress`;
  - `lifecycle.ride_back.answered_no`;
  - the export.
- "After the next fix the reporter is asked again": the attestation gate refuses "ask the reporter first" once the card is back at `work_done`, and the approve route admits a new ask (N2).
- "After a second No … escalates to a named human": `open_task`, with PROVISIONAL `2`.
- **Can a No go without its seal?** Yes, in one narrow case.
  - The POST re-asks the whole `askable(at="answer")`, including `protect_complete`.
  - A named human's harm confession on the same card reopens protect: `audience_added` "protect_complete REOPENS to guiding" (`model.py:536–550`).
  - A reporter answering NO inside that window gets the flat "no such notice page". Their No is not sealed, and the housekeeping withdraws the ask (`not_askable:protect_incomplete`).
  - They are asked again only after protect completes and an operator approves.
  - It is recoverable and fiction-only, and it is the one production path I found. Overlay and elevated shield have no production writer on an existing card: `_overlay`'s own note in the witness file, and routing-time shield. (A1)
- **Asked again before the next fix?** No: `askable`'s `not_work_done` term. But that is unwitnessed (A5).
- **Asked never after one?** No: approve step 4 no longer refuses `answered/no`. Witnessed by N2.
- **Can the machine close over a No?** No. U-CU's `closable` names `lapsed` only, and C2 guards it.

**Ruling 135.**
- `verification.negative`, with the cell for his digest and enactment by the hand (§7, D-4). See 6.

**Ruling 136.**
- A named operator approves each ask (§1.5a); the earned rung is not built.

**Ruling 137.**
- Clause 9 `number_unmatched` reads `reports.provenance->>'endpoint_matched' = 'true'`. `sms_inbound` sets it server-side as a bare EXISTS against a live `member_contacts` SMS row; that part of `app.py` is unchanged since my v1 read. It is read as a reach precondition only.
- Clause 10 separately requires the audience person's live SMS contact to equal the reporter's ref.
- No path reads ruling 145's tier word (not enacted), and none treats the match as authentication.
- The answer's actor `reporter-of:<report_id>` claims only the link (§1.5d).
- The web half is not built. Web reporters fall through to today's weakening (W-AT web row).

**Ruling 147.**
- The page carries `DRAFT, not locked`, and is functional and accessible: `lang`, title, legend, native buttons.
- **"On the existing tokens" is deferred.** `web/src/tokens.css` exists (`--lb-*`), and the server page on `_notice_html`'s pattern uses none of it (A13).

**No more than the rulings, with one exception:** approval is refused while a second-No escalation is open (§1.5a step 4). That delays ruling 134's re-ask until a named human answers. It is a bounded, human-held wait, but it touches the timing of his promise; tell him (A10).

## 2. The edge

**`resolve_reopen` is the only new edge.**
- It is a row in the resolve loop (`model.py:446–461`): guard `base ACTIVE and resolve WORK_DONE`, effect `resolve=IN_PROGRESS` only; REFINEMENT `verification.negative`.

**No equivalent exists in the tree.**
- `reopen_for_correction` works from terminal bases.
- `reterminalize` and `reopen_verdict_error` work from `reopened_for_correction`.
- `audience_added` reopens the protect track, not resolve.
- `assign/store.py::reassign` moves no resolve.
- `workorder/store.py`'s "resolve track has no backward edge" is inside a struck (`~~`) paragraph (:703).

**The explorer.**
- `explore.py`'s seven invariants (:34–89) never read resolve order.
- The edge's guard ignores overlay, so C1/C2 commutation holds, like `resolve_verified`.
- It fires, so there is no dead law.
- `test_statespec` pins no exact state or edge count (grep: only `> 1000` and `edges > states`, :67–68). The generated table regenerates.

**Readers of the pair.**

| reader | what it does after a No |
|---|---|
| terminal organ | selects `resolve='verified_resolved'` only, so it never touches a reopened card |
| organ 9 | its `owed` set is `resolve IN ('owner_assigned','acknowledged','in_progress')` with no non-closed work order. `draft_work_order` keys the new lease by the count of closed orders, so a second order is lawful. |
| the next fix | `close_work_order` `done` → `_walk_to_work_done` walks `('active','in_progress') → work_done` (`workorder/store.py:292–298`) |
| `assign/store.py::acknowledge` | walks only from `owner_assigned`, so the old closed order cannot falsely re-walk a reopened card |
| stale lane | none of its four arms clocks `in_progress` or `work_done`. That is pre-existing: work in progress has no clock. |
| holds | as §3 says |
| zero-audience rest and reterminalize | untouched: they need `verified_resolved` or `reopened_for_correction` |

## 3. The store

- **Several asks over a card's life.** The partial unique index still fences two OPEN asks: closed asks fall outside its `WHERE`.
- **But v3 added a second fence.**
  - Approve step 4 now refuses "when the newest ask is open", under the card lock.
  - So a racing second approval serializes on the lock and is refused in Python before it reaches the index.
  - The plan still calls the index "the one fence" (§1.2).
  - W-RACE (KEPT) names that σ: "the partial unique index … dropped — the index is the one fence, so both answer 200". Under v3 it stays green, so it has no one-hunk σ (A3).
- **"Newest" is well defined** as `ORDER BY created_at DESC, ask_id DESC` (the interface's §11; `_held_by_no` :1670). The plan should name that one helper for every read (gate, approve, `closable`, holds, count).
- **No impossible state is reachable in production.**
  - A No moves the card in the same transaction as the ask's `answered` write. So "an `answered/no` newest at `work_done` belongs to an earlier cycle" holds by construction; a refused `commit_action` rolls both back.
  - Only fixture INSERTs (lawful by the plan's design) build other states.

## 4. The escalation

**One transaction.**
- Within the POST's single transaction, under the card lock: `open_task` (task INSERT with `ON CONFLICT DO NOTHING`, then `UPDATE cards SET stale_pending = true`), the ask set `answered/no`, then `commit_action` as a savepoint sealing the negative with `escalation_task_id` and moving `resolve`.
- There is no deadlock with the sweep's `_open` (escalation.py:314): a different kind, and the sweep locks the card last.

**What refuses while it is open, and the lever.**
- Approval (step 4), attestation (the gate), and every terminal (`stale_blocks_terminals`, 0115:72–74).
- The lever is a named human's `resolve_stale_task`, with a visible actor and reason; it clears `stale_pending` when the last task closes (escalation.py:346–392). So the hold is bounded by a person.

**What a person sees in business hours, with no page sent.**
- The queue row: the web `Storm.tsx:141` renders " · stale escalation open" for `stale_pending`.
- The card's Holds panel: the kind raw, with a resolve control (`Holds.tsx:527`, `:537`).
- `GET /api/console/stale` (API only; `kind: str`, no Literal).

**Two disclosures owed.**
- The queue will say "stale escalation open" for a second No. That is a mislabel on an operator surface, since no clock ran out.
- This path moves the escalation axis without sealing the model's own escalation word. `stale_escalate` → `report.stale_escalated` (`model.py` REFINEMENT); its record is the task row plus the id inside `verification.negative`. That is a disclosed refinement divergence, not a defect (A11).

## 5. The attestation gate (§1.5e), case by case

Against the ratified map's words as `MERGED_DRAFTS_PROPOSAL.md:247–252` and `:268–269` carry them:

| case | answer | reason |
|---|---|---|
| second-No escalation open | refuse | "never averages away" |
| newest ask open | refuse | bounded by NOT_SENT, or by answer or window |
| newest ask `lapsed` | refuse | "cannot wait out a person-facing window and call silence an attestation"; U-CU closes it |
| no current ask (none, a prior-cycle `answered/no`, or withdrawn for a why other than `not_sent`) while askable | refuse | "never the default where a person can be asked" (ARCHITECTURE:367–372); the lever is approve |
| `withdrawn('not_sent')`, `suppressed`, `failed`, or not askable | fall through to the recorded weakening | the class could not be served |

Every case is consistent with the map. After two Nos, an answered escalation, a fix and an unaskable reporter, the fall-through records an override with its reason. That is not an averaging-away.

## 6. The canon cell

**My parse.** `canon_check.py` implements `test_assignment_words.py:87–114` against `ARCHITECTURE.md` at 8e9a12da:
- `old occurrences 1`, at line `[1045]`;
- `before==model True 92 92`;
- `added ['verification.negative'] removed []`;
- `after==model+negative True`;
- `migrations' literals == model True 92`.

It adds exactly one literal, and the citation is stripped whole (no `)` inside it).

**The citation, clause by clause.**
- "ruling 135": true.
- "the spelling of his fork ruling F-009's option A": true, `FORKS.md:456–457`.
- "and of the ride-back sentence he seated on 2026-09-24": true, SEATED:17, seated by ruling 90.
- "minted in 0128": true only if SR-3 allots 0128; the plan says the digest is re-brought otherwise.
- "moves the resolve track from work_done back to in_progress by his ruling 134": true.
- "Card-scoped": true.
- "seated in the fold's human-act census": true once built.
- **"the reporter's own act" is stronger than the plan's own §1.5d**, which says the seal "does not claim who held the link". Suggest "the reporter's answer by the ask's link" (A7).

**Other canon, once the cell is in.**
- None contradicts the cell.
- Two lines become incomplete:
  - §5.9's "**Resolve track (canonical):** … `work_done → verified_resolved | closed_unverified`" (ARCHITECTURE:1507–1509);
  - the §5.7 prose shorthand "verification.\* (ride-back sent · sample sent · confirmed · unobtainable" (≈:1503).
- The optional `s59.txt` closes the first. Nothing closes the second; that is PR-122's canon-lag species.
- Both are his text; bring them with the cell (A7).
- The verification map's `negative_received` (MERGED:279) is settled by ruling 135.
- The seated sentences agree (SEATED:12, :15 and :17 stay true on a re-ask).

## 7. The witnesses

**CHANGES.**
- **E1** (`:1845` rename): right. First red unchanged, `:1811` (200 ≠ 409).
- **W-AT** (`:1977` expects "ask the reporter first"; an escalation row added): right. First red `:1966`.
  - The escalation row must come after the first red and use fixture rows in existing tables only.
- **W-PRIV** (a No leg): right. First red `:2370`.
  - A single No opens no escalation, so "the escalation row where one opens" never occurs in it.
- **W-TOK** (restore `overlay='none'` in `finally` after `_dead` at `:2766`): right. First red `:2738`.
- **W-WHO** (the ruling-137 row): plausible. First red `:2856`.
  - It needs a new slot whose member has no SMS contact at intake, then a roster write.
- **W-WITHDRAW** (cause changed to elevated): first red `:2903`.
  - It drops the only housekeeping-WITHDRAW-on-overlay leg. Coverage of the overlay term survives through W-WHO's approval refusal and W-TOK's answer refusal (one predicate).
- **W-WORDS** (the mark): first red `:2941`.

**A KEPT witness now contradicts v3.**
- W-ENCL pins `("withdrawn", "not_fictional")` (`:2054`; the interface's §10).
- v3's interface change says "every other withdrawal is `not_askable:<term>`", which would give `not_askable:not_fictional`.
- W-ENCL goes red on a build that follows v3, or v3's rule needs its exception (A2).

**N1–N4 and C1–C3.**
- Each first red is plausible, and each σ fails as a FAIL, not an ERROR:

| witness | first red | σ, and where it reddens |
|---|---|---|
| N1 | approve status | seal without the edge → the tuple |
| N2 | approve | the interim rule restored → the second approval |
| N3 | approve | `>=` → `>` → the task count |
| N4 | membership, a FAIL | the guard loosened → the `in_progress` negative case |
| C1 | tuple | (not listed) |
| C2 | green at birth; σ mandatory | → the tuple |
| C3 | green at birth, not declared so | "closable ignores the window" needs restating as a one-hunk change to `closable`'s state set |

- **N1:** "refused by the tuple sentence" cannot use `_refused`, which asserts `reporter_ride_back` in the detail (`:1591`). The tuple sentence (`verification.py:231–240`) lacks it.
  - Its count needs `_held_by_no` redefined to `answered_no`'s new meaning: active cards of any resolve.
- **N3 must do the next fix before resolving the task.** Otherwise approval and attestation are refused by `not_work_done` and the tuple, and approve's escalation clause goes unwitnessed.
  - Its page row must be filtered by its own task id, because arm 1 pages every open task on the shared campus (`paging.py:208–225`).
- **A ruling promise left unwitnessed:** "not asked again before the next fix". No witness approves at `in_progress`, so a σ dropping `not_work_done` survives. Add one assertion to N1 (A5).

**The W-NO REPLACE register entry (ruling 64) must carry:**
- the withdrawn test id and its assertions verbatim;
- the ruling that retires them (134/135; PR-134's interim ended);
- the replacement's id, failure mode, first red and σ;
- which of W-NO's assertions survive into N1 (thank-you, holds row, spent link, no `unobtainable`);
- the bypass door's answer;
- a revert path that is the pair (reverting the witness alone against a built product leaves it red);
- the digest line.

The same entry should also disclose the other expectation changes in that commit: W-AT's row, W-WITHDRAW's cause, E1's key (A4).

## 8. The SMS arm

- `_SMS_ONLY_ENGAGED` (handoff.py:857, pass 1b :1527) nominates `overlay='engaged'` cards whose every report is `member_sms` and that have no episode.
- **Before v3's changes:**
  - W-TOK leaves its card engaged (`:2766`), and later tests' beats would see it;
  - W-WITHDRAW engages its card and then beats (`:2904–2905`).
- **After v3's changes:**
  - W-WHO engages and restores with no beat between (`:2855–2857`);
  - W-TOK restores in `finally` before any beat;
  - W-WITHDRAW no longer engages.
- **No walk engages at intake.**
  - The walk text "will not open for a wheelchair user" matches none of the tripwire's 63 stems or its exact word (`trip.py` over `intake/tripwire.py`).
  - `SMS_EMERGENCY_KEYWORDS` fires only on a bare keyword (`app.py:269`).
- **No RideBack fixture leaves an SMS-only engaged card alive when a beat runs.**
- **Process gap:** the witness branch sits on `1be34465`, where `test_living_loop.py` mismatches the bound contract (`bound.py`). The plan must say how it meets `8e9a12da` without rewriting history (a merge, or new commits on a new branch) before the red re-run and the "one fast-forward" integration (A6).

## 9. Instruments, bound and sealed files

**Anchor moves.** Each is a measured, dated move, and none weakens; the numbers are unchanged since 1be34465.
- `test_migrations` 104 → 106 and 63 → 64: statement counts (:1715–1725).
- `test_tenant_coherence` 50 → 53: composite FKs into tables carrying `tenant_id`, excluding tenants (:260–285).
- `test_tenant_coherence` 440 → 456: ×4 for four FKs, `tenant_id→tenants` counted by its own rule (:380–381).
- `test_access_matrix` 84 → 85 (:251–252).
- `test_human_act_actor`: the census entry, the `_HUMAN_ACT_PAYLOADS` entry and the by-name test's third word. These strengthen.
- `test_statespec`: the generated table regenerated; N4 added.
- `test_console_lexicon`: `lexicon.ts` null; `DESIGN.md` §11 A35/A20 moved in place.
- `test_assignment_words`: the mirror moves. The canon leg is RED on the build branch until the enactment, and the pair does not integrate before it (D-4).

**Bound files.**
- `bound.py`: at 8e9a12da, `14 bound; mismatched: []`.
- No path in v3 is one of the fourteen.

**Sealed files.**
- None is touched.
- `design/console/DESIGN.md` is not in the sealed set; see D-5.

## 10. Runtime

- Shard 3 holds `test_verification` at both 276fde73 and 8e9a12da (`shards.py`). The SMS unit's tests land in shards 5 and 6.
- Measured: 673.8 s (PR-132) plus the red class's +82.6 s (maker 4696).
- The plan projects 850–1,000 s green. N1–N3 and the W-WHO row add about four walked texts, which may cross another damper minute (≤75 s each), so allow up to about 1,075 s.
- Against the per-command `timeout=1800` (`evals/run_evals.py:267`), that is about 1.7× headroom. It suffices unless a CI runner is 1.7× slower than this machine, which is unmeasured.
- Shard 6 (1214.5 s) is the pre-existing risk, and this unit adds nothing there.

## 11. What I did not foresee

- The second fence in approve step 4, and its effect on W-RACE (A3).
- W-ENCL's why code against v3's rule (A2).
- The confession-window No refusal (A1).
- The queue's "stale escalation open" wording for a second No (A11).
- The witness branch's base against the re-bound contract (A6).

## BLOCKING

**None.**

## Advisory

- **A1. Accept a reporter's No whenever the ask is live and the card is `('active','work_done')`, even if `askable()` has turned false since the send.**
  - A harm confession reopens protect (`model.py:536–550`), and v3 would then answer a person's "not fixed" with "no such notice page" and withdraw the ask.
  - Keep the full predicate for YES, or at least its who-may-answer terms.
  - Add a witness.
- **A2. Reconcile W-ENCL (`:2054`, `not_fictional`) with v3's "every other withdrawal is `not_askable:<term>`".** Either keep `not_fictional` as its own why, or CHANGE W-ENCL.
- **A3. Choose one fence for two approvals.**
  - Step 4's "newest ask open → refuse" under the card lock makes the index redundant, and W-RACE's named σ no longer reddens it.
  - Either drop "open" from step 4 (v2's shape, index as the one fence), or disclose W-RACE as having no one-hunk σ.
- **A4. The W-NO REPLACE's register entry must carry what §7 lists, and cover the commit's other expectation changes** (W-AT's row, W-WITHDRAW's cause, E1's key).
- **A5. Witness "not asked before the next fix".** In N1, after the No: approve → 409 naming `not_work_done`, and nothing written.
- **A6. Say how the witness branch reaches 8e9a12da without rewriting history.** At its base, `test_living_loop.py` mismatches the bound contract. The pair's "one fast-forward" needs the stack to descend from W2's tip.
- **A7. The canon draft.**
  - Change "the reporter's own act" to "the reporter's answer by the ask's link", to match §1.5d.
  - Bring `s59.txt` as not optional, and the §5.7 prose shorthand's `negative` with it, so the "(canonical)" resolve track and the shorthand are not left incomplete.
  - All three are his.
- **A8. Witness details.**
  - N1 must not use `_refused` for the tuple sentence, and must redefine `_held_by_no` for `answered_no`.
  - N3 must do the next fix before resolving the task, must not call `_answer_clocks` on its card before asserting, and must filter its page row by task id.
  - Declare C3 green at birth, and restate its σ as a one-hunk change to `closable`'s state set.
- **A9. Name one "newest ask" helper,** `ORDER BY created_at DESC, ask_id DESC`, used by the gate, approve, `closable`, holds and the count.
- **A10. Tell the founder that approval is refused while a second-No escalation is open.** The re-ask then waits on a named human, which touches the timing of ruling 134's promise.
- **A11. Disclose two things of the escalation path.**
  - The queue shows " · stale escalation open" (`Storm.tsx:141`) for a second No.
  - The escalation-axis move seals no escalation word (its record is the task row plus the id in the negative's payload), a refinement divergence from `stale_escalate` → `report.stale_escalated`.
- **A12. D-5's wording.** The plan's `DESIGN.md` edit is PR-118's in-place move of A35's list and A20's derived counts, forced by `test_console_lexicon`. It is not an "appended entry"; see D-5.
- **A13. Ruling 147's "on the existing tokens".** The server page uses none of `web/src/tokens.css`. Inline those values, or tell him plainly the design round covers it.

## On the orchestrator's decisions

- **D-1: agree.**
  - `lifecycle` is ungated (`worker.py:1725`), and `_expire` is `expire_due_notices` plus a count.
  - "Housekeeping first, in its own catch" is now written (§1.5b).
  - Exact organ outputs hold under the non-zero-only keys.
- **D-2: agree, with A11.**
  - `open_task` extracted from `_open` (escalation.py:314) keeps one writer of the task and the axis.
  - Arm 1 pages any open task kind; `kind` is free text (0003:134–141).
- **D-3: agree.**
  - The GET asking the POST's predicate is right; maker 4696's W-TOK stands.
  - A1 narrows that predicate for a No.
- **D-4: agree.**
  - Ruling 95 lawfully enacts a text he ratified by digest.
  - Integration waits for the enactment, so no tip carries the literal without its canon cell.
- **D-5: not more than a flag, but described inexactly.**
  - The plan re-derives A35's word list and A20's four counts in place (PR-118's precedent, forced by `test_console_lexicon.py:765`, `:784`).
  - It decides no screen, control or hierarchy.
  - Record it as "the register moved where the guard forces it", not "an appended entry".
- **D-6: acceptable as engineering.** The ruling's "existing tokens" clause should be told to him (A13).
- **Every other §6 decision stands.**

## Could not verify

- Any green behaviour, any σ run, the green runtime, the full oracle.
- D-13 on the product tip. Maker 4696 measured it at 1be34465.
- Whether organ 9's second order links through `OwnStore` so the console close route accepts it. The SQL reads so; I did not run it.
- W-WHO's ruling-137 row: whether protect completes for a member with no SMS contact at intake.
- A CI runner's speed relative to this machine.
- The founder's lane (FF-F), which is walled.

## Closure

- v3 does what rulings 134–137 and 147 say. The No seals, reopens and escalates. The machine closes only lapses. Nothing reaches an unmatched number or a real one. The canon cell adds exactly `verification.negative`. No bound or sealed file changes.
- None of my findings is a behaviour or security defect in a normal configuration. A1 is a narrow, recoverable fiction-only refusal of a No, and should be cured before the build brief. A2 and A3 are plan inconsistencies a maker would meet at the witnesses.
- I wrote only `S/4689/v3/canon_check.py`, `bound.py`, `shards.py` and `trip.py`. No product file was copied.

SAFE
