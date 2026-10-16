Full independent return from WORK/5218/round9/FINAL-TEXT.md. SHA256 `2e0c5da965e0ccc5ef967cc315f6f8921fcfdfffadf7eb6397222b66db51780e`. Body verbatim; source-only verdict.

---

Reviewer 5218 round 9: no actionable source finding within the bounded PUBLIC TEST fake-broker contract at `6286d35b7f7b87e358ff8bc5fec77759e9798a68`. Source adequacy only; broker qualification remains pending. All 28 authored methods are UNRUN. T2, off-cliff, independent static review under the 20-minute bound. No candidate source was changed and no runtime was exercised.

P = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/isolated-grading-prototype`.
WORK = `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16`.

I read the complete registered brief, maker brief, maker report, manifest and patch, the complete new implementation/tests/contract, and the README/status appendices. I reused prior qualified dependency knowledge and reread the relevant Ledger transaction, permit, reconciliation and immutable-plan code, plus the owned immutable-observation boundary. Truncated combined reads were followed by focused reads. No broad re-review or repeat execution of the qualified 30+55+41 components occurred.

Verified review inputs, with SHA256 labels:

| Input under WORK | SHA256 |
|---|---|
| 5218/BRIEF-round9.md | `794833a76a2956cbf68bbee578f873bc84a25935dfde33e963170488dfc5207a` |
| 5217/BRIEF-round8.md | `e9e967b5046659d784faf621e394dbfe1418150a84d7a0ea5ea8de1b0b9af790` |
| 5217/round8/FINAL-TEXT.md | `aafeca94c46f8b80d07a29017382d4b2742d682bcb55ca2b2556081592dc4edc` |
| 5217/round8/ARTIFACT-MANIFEST.json | `22dad54d36b20a302fe4fd8caf12cce08e35819ad1491ff9c2890b7a13d24dc5` |
| 5217/round8/BROKER.patch | `41f56ed7d6d35769e208084e64233620ec73c559a43cc8b7b2dc8613d7e69b78` |

Verified candidate pins:

| Path under P | Bytes | SHA256 |
|---|---:|---|
| grading/broker.py | 15262 | `05a028995f9298783826ec70976b75913ab5aa4b5ab7283ba269d0bbb7301120` |
| tests/test_broker.py | 22594 | `e8428b2debad661ddd431c2d30b1b49f29b56954165750a66799854eb30216f3` |
| BROKER-CONTRACT.md | 11244 | `65fc5220eb15321a196f700f7c02330010caf56ad59ba22ac7433d6581371ff2` |
| README.md | 4985 | `47a691dfa5830fff1c54b8ae82d69ac981a94111caf8cac28816e79c5875519e` |
| COMPONENT-STATUS.md | 9749 | `f6eb063c19c6ce0a20362bb111483f5f26c49e9b1f32cc4f0dbc66144e78c9a0` |

Ancestry and scope checks support the disclosed chronology: start `14f1d07c8cbfe9bbc0de75cbbeba69edcb5ef550`, then tests-first `522302219da95f24a400a572a6cad81595e251aa`, then frozen implementation `6286d35b7f7b87e358ff8bc5fec77759e9798a68`. Tests-first contains the contract and 21 methods but no broker module. Seven later methods and the pre-execution expiry/rollback correction are disclosed. Final scope is exactly the five paths above. The explicit starting-to-final diff for all 19 frozen prior implementation/test/fixture/document paths returned exit 0 with empty output; whitespace checking also returned exit 0 with empty output. Candidate status remains only the pre-existing untracked AUTHORIZATION.md, untouched.

Prioritized findings: none meeting the specific-claim/evidence/falsifiable-consequence bar in this component. No implementation cure is requested. The following are the substantive reasons for the bounded source verdict, not runtime results.

1. Real durable liability precedes the fake send. Broker.dispatch at broker.py:258–270 calls the actual Ledger.issue_permit, checks its internally returned permit against the exact request/model/slot, and only then invokes TestProvider.start. Ledger.issue_permit returns its permit after its transaction context commits; reserve and attempt are adjacent journal events in that transaction. The broker never accepts an uploaded permit. Ledger retains maxima after completion or explicit not_sent. A transport exception preserves the uncertain slot and produces no retry/refund path.
2. Duplicate, concurrent and restarted dispatch cannot obtain a new attempt for an existing ledger call. The ledger's serialized transaction decides replay from durable history before a permit is returned. Broker returns replayed without transport work when that result is None. Its local ownership is insufficient to finish a pre-restart call; explicit reconciliation requires retained fake evidence. A missing or closed provider log cannot establish not_sent. Close only cancels this instance's finite fake records and clears local ownership; it does not clear durable liability.
3. The frame boundary is bounded and closed. Exact bytes go through strict JSON; the prompt is bounded ASCII TEST text, and call/trial/step/prompt digest/request/provider/model must match the pinned binding before ledger work. No callback, endpoint, caller usage, cost, time, served-model or verdict field can enter through a frame. Exact owned provider/clock classes exclude arbitrary uploaded callables and subclasses. Binding and script pins are correspondence checks supplied by the builder, not authenticated custody.
4. Returned answers and returned metadata are checked against retained fake observations. Broker._evidence at broker.py:232–250 checks every identity/model/hash, exact integer counters, all slot ceilings and fake money arithmetic, then compares literal retained prompt/response lengths/digests and the independently recomputed retained metadata. Finish also checks the returned answer digest and waits for Ledger.complete to return before marking completion. Reconcile accepts an explicit evidence digest, not a caller usage record. Within-bound forged usage therefore still fails. Over-limit observations remain unknown rather than being clamped.
5. Timeout and cancellation claims match the simulation. Monotone fake elapsed time controls finish; at the wall boundary it cancels and retains unknown. The finite provider has no background work. Late synthetic evidence uses the configured recorded duration, and evidence beyond the slot ceiling cannot reconcile. Exact-bound evidence may reconcile explicitly, as disclosed. This establishes no real-provider timeout, interruption, cancellation or billing property.
6. Raw TEST prompt/response content remains in the private fake exchange. Ledger evidence carries bounded identities, counters and an observation digest reference. Broker result bytes contain only call/state; BrokerError strings are fixed private codes. Private observations use the qualified recursively frozen representation. Debug exception chains remain private implementation diagnostics, not a public response contract. Public polling stays with the unchanged ledger, and no broker path invokes score or fabricates stored pipeline effects.

I specifically traced restart binding substitution. The broker binding digest is not durable in the ledger. A privileged builder can re-pin a different step/prompt for an unattempted approved call; that is the expressly admitted fixture-authority limitation. For an already attempted call, a newly supplied matching frame still reaches ledger replay and causes no new send. Reconciliation with the old provider record compares its retained request/call/trial/step/prompt to the new binding and refuses if the latter changed. With no provider record, it remains unknown. I found no untrusted frame/evidence operation that reassigns an existing attempted call to another step or prompt. Fabricating a replacement fake log or changing private objects would require the same builder authority that owns this test fixture. Durable binding and authenticated evidence remain mandatory future work; they are not established by this review.

The use of Ledger._plan_raw, _plan and _slots is a narrow private dependency: the digest is compared to the exact immutable plan bytes, request/trial/slot values are checked against that plan, and constructor snapshot verifies the open journal. It does not edit frozen dependency code. A stable plan-accessor adapter remains documented interface debt; the present use did not reveal a conflicting source interpretation.

The test source provides meaningful causal assertions, subject to execution. tests/test_broker.py:75–93 inspects exact committed maxima and uncertainty from a fresh connection at send time, and denies an actual SQLite COMMIT while asserting zero sends and zero durable reservation. Lines 200–211 separately deny the completion COMMIT and inspect fresh uncertainty/zero actual usage before reconciliation. The concurrency witness uses separate Ledger connections and checks actual send count and durable reservation. Restart, not_sent, lost answer, exact/over-bound timeout, forged within-limit usage, changed provider metadata and pending-transcript witnesses inspect resulting state rather than merely asserting that a mock was called.

I found no recurrence of the earlier basis setup-domain error by source inspection. Setup uses deterministic standard JSON for the Boolean-bearing public basis, hashes those exact bytes into the plan, and uses integer-wire-compatible request/plan/binding/script data. This is a source compatibility assessment, not a successful setup run. The absence of broker.py at the older base makes an import failure an invalid causal RED baseline.

Before qualification, root's separately authorized sole runtime interval should:

1. Run the positive setup/success witness first, then all 28 broker methods at the exact frozen pins, retaining actual failures versus setup errors. Do not count prior 126 qualified methods again as broker evidence. Any setup error must be repaired and independently re-reviewed before claiming semantic RED/GREEN.
2. Use isolated temporary source copies for precise negative controls, preserving the frozen candidate: move fake start before the permit COMMIT and require the committed-liability/COMMIT-denial witnesses to fail; remove the retained-exchange checks in _evidence and require the within-bound forged-usage reconciliation witness to fail; bypass completion-commit success and require the actual completion-COMMIT-denial witness to fail. A missing import, syntax error or setup error is not a passing negative control.
3. Exercise one focused restart-binding probe: dispatch once, reopen with a re-pinned changed step/prompt binding for that same approved slot, then verify replay/no new send and refusal of the old retained evidence under the substituted binding. Also retain the existing missing-log restart witness. This directly measures the distinction traced above without treating privileged builder pins as authenticated authority.

No tests, imports, project helpers, AST execution, SQLite/provider state machine, concurrency fixture, live resources, network/provider calls, hidden/secret access, spend, host changes, publication or subagents were used in this review. Static file reads, hashing and Git inspection were the verification instruments. Root remains the sole executor. There is no unfinished requested static scope.

This report qualifies only bounded source adequacy for a finite fictional broker. Durable broker binding/provider-log recovery, authenticated clock/provider/evidence/approval/custody, real tokenization/pricing/elapsed cancellation, runner/guest/host isolation, trusted collector and complete call-to-basis-to-score provenance, signer/exporter/validator and the complete public pending/error/release front door remain open. Concealed exposure policy remains UNSELECTED; mechanism/platform acceptance remains not_assessed.

Recorded stop: independent round-9 static review delivered. Broker runtime remains UNRUN and awaits root's separate authorization. The complete identical report is saved at `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5218/round9/FINAL-TEXT.md`.
