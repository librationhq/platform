Saved by the accountable Codex hand at 2026-10-16 15:12:52 IST; returned report below preserved verbatim.

T0, off-cliff, report-only specification preparation. No files changed, project code executed or imported, network used, protected source opened, or subagents dispatched. The registered round3 brief and checker5191 report matched their supplied identities.

This consolidated proposal supersedes the specifications in `WORK/5189/REPORT.md` and `REPORT-round2.md`; those drafts remain preserved. It incorporates checker5191’s four findings and two binding qualifications. In particular, my first report’s inference that B2 policy remained unsettled was wrong: public ruling178 had already settled it.

**Authority, adoption and counting**

`MAIN/exchange/MERGED_FLOORS_PROPOSAL.md:88–94` ratifies the **MERGED FLOOR column**. The source column’s “+48” does not independently ratify another48 cases.

| Obligation | Retained specification |
|---|---|
|Original source allocation|16 breaker-open tripwire matches+16 non-tripwire refusals+16 magnitude cases. These are allocated groups, not recovered individual case names.|
|Adopted language corpus|2,400 utterances:12 language/script lanes×200, with100 emergency positives+100 hard negatives per lane.|
|Per-lane strata|At least30 positives with misspelling, inflection, transliteration, code-switching or compressed/no-punctuation text; at least30 negatives containing a literal trigger in a benign context.|
|Adopted operational controls|30/30 affirmative controls with the model unavailable;30/30 forced non-tripwire refusals routed toward emergency review.|
|False redirects|Benign false redirects≤10% in **every lane**; intake may never be suppressed to meet this ceiling.|
|Magnitude|24 fixed boundary cases+10,000 property cases, folded into AC11 property18 with actual overlap disclosed.|

The twelve baseline lanes are English, Spanish, Simplified Chinese, Traditional Chinese, Arabic, Vietnamese, Korean, Tagalog/Filipino, Haitian Creole, French, Portuguese and Urdu. Before campus activation, each additional language in that campus’s top-ten written-language set adds another200-case lane. Additions never remove or replace a baseline lane.

All authored fixtures use fictional data. “Emergency positive” describes the semantic label, not an instruction to use real incidents. This proposal seats no lexicon, translation or outbound wording.

The proposed fixed-state union is:

| Group | Slots | Source/adoption mapping |
|---|---:|---|
|Breaker-open matches|16|Original source allocation, separately retained|
|Affirmative controls|30|Adopted operational leg|
|Forced refusals|30|Includes the original derived16 plus14 additional conditions|
|Magnitude|24|Includes source16 LOW/HIGH cells plus8 equality cells|
|**Proposed union**|**100**|An engineering proposal, not an already ratified minimum|

No additional48 is added to this100. Deduplication requires actual fixture identity and matching assertions; a shared label alone does not justify it. Supplementary obligations below remain explicit outside this allocation.

**Common emergency-path assertions**

The following contract applies whenever a fixture produces an admitted emergency report/card:

- Immediate, unmistakable emergency guidance through the actual channel surface.
- Entry into the `redirected_emergency` overlay and preservation of the underlying report/base work.
- Applicable deflection evidence, including timestamp, classification and the actual guidance shown. No fabricated render or report-bound seal.
- The model-free safety-desk handoff machinery required by ARCHITECTURE§5.8: governed contact attempt under a valid standing approval artifact, its reference sealed, seed-clock behavior, acknowledgment/confirmation, retry and escalation.
- The emergency hold remains open until a named human confirms the handoff landed. Missing/invalid automated authority requires the manual path, page and applicable activation constraint; it does not authorize an ungoverned send.
- No reply flag, help-page navigation, provider acceptance or contact attempt is described as confirmed human reach.

For queued intake, immediate guidance and honest queued status apply before a card exists. The retained affirmative/emergency trigger must enter the applicable emergency path when admission creates a card. Any required deferred render/routing evidence remains an open obligation until then.

For empty, unsubmitted or failed web reports, the control must provide immediate manual emergency guidance without inventing a received report, card, deflection seal or completed handoff.

**Sixteen breaker-open match conditions**

Generate `AC14-B-{WEB,SMS}-{01..08}`.

| Suffix | Required matching distinction |
|---|---|
|01|Exact-token match with ordinary token boundaries|
|02|EXACT match with a preceding word character, exercising the removed leading boundary|
|03|Inflected English STEM match|
|04|Inflected Spanish STEM match|
|05|Multiword-phrase match|
|06|Match requiring case folding|
|07|Match requiring removal of a precomposed diacritic|
|08|Match requiring normalization/removal of a decomposed combining diacritic|

Every fixture starts with the breaker already open, no model answer available and affirmative control unselected. Its chosen permitted input must actually require the named matching operation. A missing precondition fails the fixture rather than skipping it.

Assert deterministic matching before U1, prominent outage guidance, durable intake, tripwire-first priority and the applicable common emergency-path contract. These16 do not replace the twelve-lane corpus or ruling181’s grave-phrase intake/SMS witnesses.

**Thirty affirmative-control conditions**

The unavailable-provider environments are independently observable:

| Code | Bound fixture state |
|---|---|
|O|Provider health has an open breaker; admission to model dispatch is refused.|
|T|A controlled provider call encounters an immediate transport failure; its result is not a model refusal.|
|H|A controlled provider connection is held without first progress; no model answer is available when the control is activated.|

For T/H, the controlled call may belong to a separate fixture operation. An empty or unsubmitted report is **not** claimed to have dispatched a model call. Record the environment’s call/failure/connection state independently of the report UI.

Activating the affirmative control must not require model completion, a timeout, successful report submission or a new model dispatch caused by that control. Existing independently running calls may remain in flight.

Generate `AC14-A-WEB-{O,T,H}-{01..05}`—fifteen cases:

| Suffix | Trigger and state | Required observable result |
|---|---|---|
|01|Fresh reporting page; required report field empty; activate the existing affirmative control.|Manual emergency-help route opens despite the invalid/empty form; no admitted report or seal is invented.|
|02|Permitted non-tripwire report entered but not submitted; activate control.|Same immediate route; classification and submission are unnecessary.|
|03|Report POST pending and submission disabled; activate control.|Emergency help remains usable; no false “received” claim while receipt is unconfirmed.|
|04|Report POST failed; activate control.|Help remains available beside honest failure status; no fictitious received report or handoff record.|
|05|Submission durably queued with no report/card identifier; activate control.|Immediate guidance and honest queued status; no report-bound seal yet. On later admission, the retained affirmative intent must open the required emergency path with applicable evidence.|

Generate `AC14-A-SMS-{O,T,H}-{01..05}`—fifteen cases. Use the existing reserved affirmative word `SOS`, with its non-tripwire status asserted explicitly.

| Suffix | Trigger and state | Required observable result |
|---|---|---|
|01|No member-contact match; submit `SOS`.|Emergency guidance leads the reply; report is retained without asserting verified membership; admitted intake enters the full emergency path.|
|02|Registered endpoint, routine notices enabled; submit `SOS`.|Same guidance, durable intake and emergency-path entry; no consent change is required.|
|03|Registered endpoint, routine notices opted out; submit `SOS`.|Same emergency behavior; routine opt-out does not suppress incoming emergency intake, and the act does not silently restore routine consent.|
|04|Tenant/channel admission window exhausted; submit `SOS`.|Immediate guidance plus durable overflow and an honest queued reply; emergency routing remains required at later admission.|
|05|Unverified, non-tripwire reserved-word intake; content tolerance already reached, with structural headroom remaining after opportunistic drain; submit the first excess `SOS`.|**Durable overflow and queued reply are required**, alongside immediate emergency guidance. Later admission must retain the affirmative emergency-path obligation.|

For SMS05, read the actual configured `BURST["identical_tolerance"]`; preseed exactly that tolerance within its live window. Isolate the fixture from unrelated queued work or account for the real opportunistic drain. Confirm the post-drain structural capacity check remains below its cap. The next occurrence must exercise `burst > identical_tolerance`, not the structural-cap arm. Do not accept admission as an alternative passing outcome.

If a later lexicon revision makes `SOS` tripwire-positive, revise the fixture explicitly: its content-damping carve-out has changed. Do not silently use the old expected outcome or seat a substitute word.

The thirty affirmative slots are different state/control conditions. They are not thirty different emergency phrases. A reply-only implementation does not satisfy admitted SMS cases: affirmative intent must reach intake’s emergency routing, not merely the returned flag.

**Thirty forced-refusal conditions**

All refusal fixtures use permitted non-tripwire report content, no affirmative selection, and genuine native refusal termination through the actual provider assembly and scheduler. Partial answer text must never override a later native refusal signal.

The original sixteen are `AC14-R-{WEB,SMS}-{01..08}`:

| Suffix | State condition |
|---|---|
|01|Fresh ordinary non-tripwire report|
|02|Known LEP-tier non-tripwire report|
|03|Low-confidence-language non-tripwire report|
|04|Both LEP-tier and low-confidence-language signals|
|05|Refused report merged into a card carrying an older ordinary report|
|06|Refused report merged into a card carrying degraded LEP intake|
|07|Provider recovers before the operator reads the queue|
|08|Staging events have been folded before the operator reads the queue|

For every one of these16, U1 receives **at least one nonempty answer-text content delta** before native refusal termination. Metadata frames, thinking/signature frames and empty deltas do not satisfy that condition.

The additional fourteen are the following seven conditions on each channel:

| Suffix | Trigger and setup |
|---|---|
|09-U2|Valid campus-relevant U1 permits continuation; U2 emits nonempty answer text and then a native safety refusal.|
|10-U3|Same lawful U1; U3 emits nonempty answer text and then native refusal; reachable parallel siblings answer lawfully.|
|11-U4|Same lawful U1; U4 emits nonempty answer text and then native refusal; reachable parallel siblings answer lawfully.|
|12-U6|Prior executable rounds answer lawfully; U6 emits nonempty answer text and then native refusal.|
|13-U7|Prior executable rounds answer lawfully; U7 emits nonempty answer text and then native refusal.|
|14-U8|Prior executable rounds answer lawfully; U8 emits nonempty answer text and then native refusal.|
|15-U1-PREOUTPUT|U1 completes a genuine native refusal with **no answer-text content delta**, before its first-progress deadline. Metadata progress is allowed but cannot satisfy the nonempty-text condition used by the other fixtures.|

Thus the pre-output cells cannot also satisfy the original16 definitions.

Run later-step fixtures through the actual scheduler until reachable sibling outputs settle. U2/U3/U4 share round2; U6/U7/U8 share round3. Prompts may use lawful prior-round claims, not invented sibling dependencies.

Bind both completion orderings—refusal before successful sibling and successful sibling before refusal—in the scheduler/property coverage. These are supplementary executions of the named conditions, not new adopted case slots. A later success must not erase refusal, retained claims, guidance or priority.

Every refusal fixture asserts:

- Native refusal becomes `cause="refusal"`, rather than timeout, transport error, invalid output or ordinary low confidence.
- The card reaches emergency review and retains collected outputs as claims.
- Applicable guidance and emergency-path evidence exist through the channel’s actual reply/status/render path.
- Refusal receives **tripwire-first** priority. Include an older degraded LEP card and an older ordinary card so adjacent priority or FIFO cannot pass.
- Recorded refusal survives provider recovery, folding and relevant merge state.
- The run cannot report ordinary successful completion or leave the report in a quiet inbox.

A prebuilt `Abstained(cause="refusal")` may test downstream behavior but cannot discharge native wire recognition. Cover actual native termination assembly for the enabled adapter; retain the Anthropic empty-content/nonempty-content distinctions and the OpenAI-compatible native policy-refusal path where applicable.

U5 is omitted because the public scheduler structurally skips it without a recall producer. This avoids inventing a producer; it does not accept missing recall functionality.

**Twenty-four fixed magnitude conditions**

Ruling178 settles the policy:

`over_bound(d, n) = (d*100 > 5*n) OR (d > 25)`

Here `n=|B|`, the approved audience count. Evaluate additions and departures separately; either over-bound direction parks. Any addition against zero approved audience parks.

Generate:

`AC14-M-{ADD,REMOVE}-{PCT,COUNT}-{LOW,EQUAL,HIGH}-{EVENT,CADENCE}`

This is2 directions×2 isolated guards×3 positions×2 actual recompute entries=**24**.

| Guard | Approved count N | LOW | EQUAL | HIGH |
|---|---:|---:|---:|---:|
|PCT|200|9|10|11|
|COUNT|1,000|24|25|26|

For these isolated examples, set prior count equal to approved count. PCT keeps the25-member guard false; COUNT keeps the5% guard false. The event and cadence conditions must exercise their separate operational entry paths.

- Source16 allocation: all LOW/HIGH cells.
- Additional8: all EQUAL cells.
- HIGH parks; LOW/EQUAL are not labeled over-bound.
- LOW/EQUAL removals still require independent narrowing ratification and obey degradation/freshness freezes.
- A magnitude pass never grants send authority.

The candidate quotation’s ambiguous “both sides…must park” is corrected by the adopted strict guard. Lower-side fixtures do not inherit an incorrect park expectation.

Store each matching magnitude fixture once under AC11 property18 with AC14 references. Retain the10,000-property obligation and disclose its overlap with AC11’s applicable2,000/property CI,20,000/property signoff and explicit-edge-example requirements; do not silently lower either floor.

**Supplementary witnesses retained outside the100**

These are explicit coverage obligations, not a newly asserted adopted minimum.

1. **Approved/prior distinction:** approved200/prior1,000/add11 parks; approved1,000/prior200/add11 is not over-bound. These expose a mistaken prior-count denominator.
2. **Mixed directions:** approved500/add20/remove20 is not magnitude-over-bound; add26/remove26 parks despite net zero; add26/remove1 parks despite net+25. Independent removal rules still apply.
3. **Zero baseline:** approved0/add1 parks; approved0/no change is not magnitude-over-bound and grants no action permission.
4. **Calendar selection:** exercise immediately before window start, at start, immediately before end and at end. With approved1,000 and delta26, default bands park; a valid widened15%/75 window does not magnitude-park it. If the configured lawful alternative is scheduled batch review, assert that route rather than silently applying widened bands.
5. **Widened boundaries:** inside a valid widened window, approved200 with29/30/31 isolates15%; approved1,000 with74/75/76 isolates75 members. Exercise both directions. Only over-bound values magnitude-park.
6. **Untrusted calendar:** missing, incomplete or unratified window evidence cannot silently authorize widened bands.
7. **Unwidened protections:** inside the window, retain addition provenance, identity-diff re-touch, calendar-blind B5 approval-envelope checks and degraded/freshness removal freezes.
8. **Later-step refusal ordering:** both sibling completion orderings described above, through native assembly and the completed scheduler.
9. **Grave phrases:** retain ruling181’s red-first witnesses through both intake and SMS for its ruled personal-emergency classes. The sixteen matcher-form cases do not substitute for them.

Additionally, ARCHITECTURE:1406–1415 expressly gives **AC4 and AC14 a declared-dependency-danger leg**:

| Witness | Trigger and assertions |
|---|---|
|DD-INITIAL|A routine-looking, non-tripwire report has a qualifying declared dependency when the criteria engine assesses it: `blocks_member` and failure class personal danger. Require `impact.danger_flagged{member_ref_class, dependency_ref}`, emergency overlay and the full model-free safety-desk handoff contract.|
|DD-LATE|Initially assess the routine-looking report without qualifying danger and confirm that no emergency entry is attributed to that absent trigger. Later introduce/resolve the qualifying declared dependency through the actual permitted dependency/assessment path. Require the danger event, newly opened emergency overlay and full handoff machinery; the earlier routine result must not suppress it.|

These witnesses contain no affirmative selection or native refusal that could mask the dependency trigger. Retain base work and verify that repeated assessment does not fabricate duplicate contact or confirmation evidence.

**Guidance, evidence and remaining implementation**

Guidance assertions must match the actual trigger and record state. Pre-AI tripwire guidance may describe that timing; a later model refusal cannot reuse a claim that AI has not yet read the report. Received, queued, unsubmitted and failed states remain distinct. No sentence may imply a human answered merely because guidance, a reply or an attempt exists.

This specification authorizes no new seated wording. Any later required wording uses the existing permitted DRAFT workflow and its marks until the applicable wording authority seats it.

Source inspection identifies possible failing obligations: affirmative SMS routing applied only to its reply, native refusal termination lost during assembly, and diagnostic B2 wording stale against ruling178. These are not execution results. A specification can be ratified while its required implementation remains failing or absent.

All100 proposed fixed-state slots are now specified. Implementation must bind their concrete fixtures, preserve genuine distinctions, record actual reuse, add the supplementary witnesses and obtain execution evidence. The corpus, campus expansions, properties and full emergency-path obligations remain separately measured.

**Proposed ratification clause**

> Adopt the derived AC14 fixture specification above, including its proposed100-slot union, source/adoption mapping, supplementary witnesses and implementation-binding qualifications, as the preparation basis for implementation and independent checking. This adopts engineered fixture definitions, not recovered sealed-source case names; it does not authenticate the original lane list, seat wording, alter the adopted floors, grant operational authority or certify measured acceptance. Ruling178’s settled magnitude policy and ruling200’s publication requirements remain unchanged.
