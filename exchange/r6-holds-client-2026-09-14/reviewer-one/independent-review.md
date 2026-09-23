# Independent three-Holds client review — REFUSE

15 September 2026. Reviewer one; T0/off-cliff, report-only. I authored none of the
submitted source. This refusal concerns the frozen consumer, not the separately
reviewed server, and grants no enactment, landing or door identity.

## Exact subject and reconstruction

| Artifact | SHA-256 |
|---|---|
| README.md | `aeb06738fca59ace9ee26e417f510cbcf39b9a5532d92ba8a786c3251b91447f` |
| COPY.md | `b19043836aee621093abb2dd5013c7b4c366caa99a3859c1c47529914ac1fb5d` |
| source-manifest.json | `920179e9ac3b3e06a45e015c14c39957cb483668ee90514e689663eb2a6d707c` |
| Own seven-target delta | `f2d88e169cfafe6ecacbd2e871b32c1181c8ea4ad5bc1aa11f04730c588d5476` |
| Cumulative 46-target patch | `6d01d0cd8d2bba3063bec480e127427d43cd60e332faa98550123eee41e28d47` |
| Holds.tsx | `3635bb8c96a2219ba76d0e48793621a3ee18f7d9f2ae4dd5c095d619dd5003aa` |
| holdsReview.ts | `a8c36f922ab3ae86ee6ee4982d9ca89a823c13fca117d0285b9a399b51999e4a` |

Independently verified all 46 candidate hashes, the seven-target delta against
the exact 41-source session predecessor, and the cumulative patch reversed to
its declared original identities then applied forward. Every reconstruction has
zero fuzz/offset and exact final hashes. This checks original identities against
the frozen manifest; it is not a fresh inventory of all actual product files.
`source-verification.json` retains the finite source list and patch output. All
46 source copies were rehashed unchanged after testing.

The server contract/precision were read, including the raw/stored-reason and
direct-return receipt qualifications: server patch
`88a5499af1e7a40be362a5c919051c22b7da0f2fe715ebdb2373fa9338a0a6d8`,
precision `2a2320c46f844aa3190c92ddd25b9c5a00b73632d9ffd991e3954993cb3efb1e`.
Shared dependencies are unchanged: ReviewConfirm
`ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1`,
actionResponse `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d`,
consoleSession `e114ca4e6ae66f7605f91cfaa09f310bad49387981454226942f46e903460f77`,
shared CSS `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0`.
Their provenance is a dependency, not transferred approval of this consumer.

## Findings

**F1 — P2: a successful reread can remove the focused editor without recovery.**
[Holds.tsx:330](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r6-holds-client-2026-09-14/candidate/web/src/console/Holds.tsx:330>)
captures the old focus owner only when `!data`. A valid read that removes an
unsubmitted audience target unmounts its review through the row rendering at
lines 414–424, without arming the otherwise appropriate disconnected-owner/BODY
recovery at lines 337–344. Independent reproduction: open discharge review,
start Reload holds, focus its final button while that read waits, then return
valid same-card data with that audience removed. The old final is disconnected,
cannot send, and focus becomes BODY instead of a remaining useful control.
The paired outside-input control preserves focus and text.

The two-case witness is `probes/read-removal-focus.test.tsx`
(`79689d74362de4e33d0e5b6783fe2dcd91cb52e12b6a4183a45aef3fdefe5810`);
log `read-removal-focus.txt`
(`94f6406e44193b9ffff31eaa303522e21f0a078cf017e34260f5c6c80476e72d`):
one failure, one passing control. Capture the relevant existing focus owner for
successful read replacement too, and recover only if it actually disappears and
focus has fallen to BODY. Preserve outside focus and still-connected drafts.
This is an in-place current-read defect, distinct from navigation durability.

**F2 — P2: retained review facts are presented as current/resulting facts.**
[Holds.tsx:402](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r6-holds-client-2026-09-14/candidate/web/src/console/Holds.tsx:402>)
reuses the unchanged `ReviewFacts` for pending, refused, unknown and completed
attempts. Lines 233–259 label review inputs “Current obligation status,”
“Current notice state,” “Current open tasks,” and proposal fields “Resulting …”
or “Recorded hold after this action.” Independent diagnostic cases demonstrate
retained “Current obligation status: unserved” and “Resulting obligation status:
discharged” under both an unknown result and a successful receipt whose ensuing
current read removes the obligation. These are the historical review and its
proposal, not a new current observation; the proposed result is especially
ambiguous under an unknown outcome.

Root independently raised this semantic concern before these two diagnostic
cases. The main unknown/completed classifier is correct; this finding does not
claim a fabricated successful receipt or an unlocked unknown retry. Qualify the
retained block, for example “Facts reviewed before this request,” and label
proposal-derived states explicitly as proposed. Cover all three acts and stored
reason/actor projections, keeping actual receipt evidence separately identified.
These are narrow presentation corrections, not a new authority or reconciliation
mechanism. The diagnostic passes establish the undesirable rendering, not its
acceptability.

## What the bounded checks support

The earlier wrong-card Holds finding is cured: a same-status 200 with another
card UUID is rejected before any private row, reason input or action appears.
Source and probes support exact five-field actor matching; semantic UUID target
comparison; distinct act/target keys; exact raw reason transmission; separately
validated Python-strip projections; and task-set/time comparison retaining
microseconds. Stale reasons retain their existing multiline alphabet. Notice
ending still allows unavailable content. All three preparation/final URLs map to
their own contract, including `/stale/…`, not Contact's `/escalations/…`.

Independent controls demonstrate simultaneous pending requests on different
audience targets, retention of an unknown after a sibling receipt and reread,
same-actor/new-generation late401 isolation, immediate current preparation401
redaction of an already-open sibling final, conservative classification of an
otherwise valid receipt under unlisted201, and rejection of substituted raw
reason/actor receipts. Known refusals permit a fresh review; they do not silently
retry. Source inspection and selected maintained cases cover current GET,
preparation and final401 before body decoding and changes to each actor field.

Final selected evidence: 13 independent binding/ownership cases pass (two are
F2 diagnostics), the F1 pair is 1 pass/1 fail, and 12 selected maintained DOM
cases pass (24 deliberately skipped). This is **27 selected cases: 26 passes,
one failure**, with diagnostic passes distinguished above. Strict TypeScript
over all finite source copies and both independent probe files exits 0. I did
not repeat the maker's 257-case suite or adopt it as my own result.

The first binding run had a reviewer expectation error: it required a lock after
an old, well-formed401 refusal became known. The supported behavior allows fresh
preparation after that refusal while preserving the new session/draft/focus.
The original source/log and corrected run are retained. Initial TypeScript also
caught a missing harness `vite/client` raw-import declaration and an unused
probe import; both were corrected only in this owned harness, with the initial
diagnostics retained. No product defect is inferred from those attempts.

`verification.json` binds all logs, configurations and final probes. Final
binding probe: `d6631efe10e0baa3de8619c5b02f5b0afbe804c93cac78ccc5581c477f8ef44f`;
its log: `6c35f728ca55ed3557d1f1a3188effa05689316b2d404f81c0e9c2856562defd`.

## Independent D10 classification

Basis: the exact Q6 design/control candidates named in the source manifest and
`exchange/wording-enactment-2026-09-14/evidence-candidate/files/A43_PANEL_SENTENCES.md`
lines 598–642, SHA `967dcde79ea274c7eca472f5ff2a526e4820c5e7b8b5687768d951abd4227d9b`.
Founder selection of bounded delegation is not initial safeguard enactment.

| COPY.md family | Classification of these exact occurrences |
|---|---|
| Six selected review/final controls | Q6 selected direction; enactment remains owed. No invented founder wording approval. |
| Three proposed reason labels, reason-length instructions, reload/loading/review-change/refusal/recovery labels | D10 routine instructions or truthful implementation limits. Lengths mean code points, not a promise of universal Unicode visibility equivalence. |
| Four consequence paragraphs | Founder-reserved consequential copy, including the cardless branch even though this UI exposes no such task browser. Factually consistent with the bound contract; not approved for enactment here. |
| Three primary recorded outcomes | D10 factual receipt acknowledgments only in the validated200 branches. They establish neither delivery, contact, underlying repair nor closure. |
| Neutral references, operator identity, content/source and timestamp labels, machine enums, missing-instruction text | D10 factual field labels. Current/resulting/recorded projection labels in retained blocks fail truthfulness as specified in F2; no blanket approval of the family. |
| Event-staging qualification and scoped empty-read sentence | D10 existing evidence/read limits. Neither is a sealed-evidence or terminal-clearance assurance. |
| Public row labels, current obligation status disclaimer, in-flight discharge admission and unavailable ending admission | D10 descriptions of the current returned record and existing local action boundary. They grant no new discharge/ending eligibility or delivery proof. |
| Guarded signed-out admission | D10 existing read-authorization limit on this genuinely guarded Holds route, using the unchanged shared text; not a new permission rule. |
| Existing emergency-handoff timer/copy | Preserved legacy dependency; no R3/R6 or consequential-copy approval from this review. |

F2 must be corrected before approving truthfulness of the complete new copy.
Any exact successor wording still needs its ordinary source-bound review; this
report neither authors a policy amendment nor manufactures another founder
choice for an engineering correction.

## Limits and stop

The frozen session-v1 public401 loop/focus findings remain separate unsatisfied
composition dependencies. They were not repeated here and are not excused by
these guarded Holds checks. Navigation/remount durability, durable unknown
reconciliation, historical complete-review proof, R3 handoff and terminal-hold
enforcement remain open as declared. No provider, database, actual browser,
served model, native assistive-technology, full platform or full oracle claim.

Writes were confined to this reviewer-one directory and its finite copies;
existing Node/dependencies were used without installs. No maker/product/canon,
Git, protected/parked source, account or service changes. **Recorded stop:**
frozen consumer refused on F1/F2; findings returned to root, no continuation or
landing armed by this review. Earlier independent findings/verdicts remain intact.
