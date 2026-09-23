# Independent Holds v2 recheck — REFUSE

15 September 2026. T0/off-cliff, report-only. I authored none of the candidate.
The original focus and temporal-label findings are cured, but the new reload
mechanism lets a cancelled preparation disable a newer successful review.
This is a bounded consumer refusal, not a server or session-v2 re-decision.
Original v1 report SHA `c13d94555a2eea97c2d7529313668cfbe121252c94a7e51e6be5b6cb619ab170`
and its failing evidence remain unchanged.

## Exact subject

| Subject | SHA-256 |
|---|---|
| README.md | `5f0218787e8d57fbe515046a24c0c825f464be1cc19075cc4cefcad5a8d1ccdb` |
| source-manifest.json | `18ed55b7e51b5e134ab29d7998d684f044bcc4a542e5f9ad28b156f8562bc633` |
| Holds.tsx | `4b8a5139671219801e7891a86e3785cf20e21efe5c3fc95de34b4b6ffa9595d7` |
| holds-only.patch | `b9c7ce58043d231202c4a3d91bb0b2b1ae419fde597c68aaf85d976c76c164d4` |
| successor.patch | `db0a34aea8358056e9ddfafa3933cf6ab2da44237f8979401b63d316fabc4e95` |
| Cumulative candidate.patch | `22ad228d686f28cad13995d7d7470d1c4dbab60ed647d99014d18c0fe8656de8` |
| COPY-DELTA.md | `79e19397e3f48ccfc4b9786c3f31505090d7c1ae9bd23bd19653b9bbcfa1cf6c` |

Verified all 48 candidate hashes, the four-target Holds reconstruction, the
six-target successor reconstruction, and cumulative reverse/forward
reconstruction. Every pass has zero fuzz/offset and exact expected hashes;
original identities were checked against the frozen manifest, not a broad
product inventory. `source-verification.json` contains the finite source list,
checks and patch output. All sources were rehashed unchanged after tests.

The only own runtime change is Holds.tsx. The two session overrides are the
previously independently reviewed exact sources: Shell
`fc0f9978e52408774eea5a80676a16fec7ef7f0cdb7312ee005f559771fc390c` and
CampusSends `58bcf70341e5a50ee54babe59122afc981c8f811c86de1710ddf1a213c818ae0`.
The strict Holds parser, shared ReviewConfirm, response helper and CSS remain
the unchanged v1 dependencies. Their prior review is not approval of this new
reload side effect.

## New finding — P2: cancelled preparation mutates newer review eligibility

At [Holds.tsx:375](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r6-holds-client-2026-09-14/v2/candidate/web/src/console/Holds.tsx:375>)
and line 378, an old preparation calls `requireRead` after decoding its response.
Lines 359–363 test only the current identity/card origin and attach the recovery
requirement to the target and captured read. They do not test whether that
preparation was cancelled or superseded. ReviewConfirm correctly discards its
cancelled promise continuation, but the parent recovery mutation has already
happened. It changes `ready`, invalidating the newer review's epoch and disabling
its final control.

The independent witness establishes this order explicitly:

1. Preparation A receives response headers and enters its delayed JSON decoder.
2. The operator cancels A, enters reason B and obtains a valid preparation B.
   B's distinct final control is enabled and focused.
3. A's older body finishes as a recognized409 or malformed200.
4. B becomes disabled and gains `Reload holds for a new review`, despite no
   change to B's proposal. Its final click sends zero requests. A valid old200
   control leaves B usable and sends the single intended final.

The three-case probe yields **two failures and one passing control**. This is
an unnecessary invalidation/recovery loop, not an unauthorized write or a
secret leak. Recovery side effects need the live preparation's ownership, so a
cancelled/superseded response cannot impose them on newer work. Preserve the
separate current-origin401 revocation and actual final-outcome settlement rules.
This is an engineering correction, not a new founder policy decision.

Final probe `probes/cancelled-preparation.test.tsx`:
`75e76a00518ec67e258e864b0e9e5f05bc854eecd1c9d08d3f3f5d012384e735`.
Qualified failure log `cancelled-preparation-qualified.txt`:
`4cd9f21d3d0e580fd833b6f52d07c49208e79bd5529101c26c67cf01478c5f30`.

## Cures and controls that passed

The original byte-identical two-case focus probe now passes: valid target
removal recovers to Reload holds, while outside focus/draft survives. Capturing
accepted-read focus does not itself move focus unless that exact node disappears
and BODY owns focus. Its original source hash remains
`79689d74362de4e33d0e5b6783fe2dcd91cb52e12b6a4183a45aef3fdefe5810`.

Independent controls also pass for two-task→one-task preparation mismatch,
failed503 recovery followed by successful reread, exact multiline reason
retention alongside a separate unknown target, old-generation409 isolation, and
out-of-order explicit reads. They require a fresh explicit preparation; neither
a read nor recovery automatically repeats the consequential action. Unknown
latches are not cleared by an empty or failed read.

Read the whole named actual-live README, including its stale2→1 observation and
limits. The new explicit recovery addresses that ordinary sequence without
relaxing task membership or receipt checks. Its API/browser/PG run is root's
separate evidence; no such runtime was used here.

| Final selected check | Result |
|---|---|
| Original independent focus pair | 2 pass |
| Cancelled-preparation race | 2 fail, 1 pass |
| Independent recovery/identity/read-order controls | 3 pass |
| New maker recovery/temporal cases | 20 pass |
| Two changed maintained scenarios | 2 pass; 34 skipped |
| Exact composed ConsoleShell Holds401 scenarios | 10 pass; 50 skipped |
| Strict TypeScript on finite sources and independent probes | Exit 0 |

Forty selected scenarios: **38 pass, two fail**. No 705-case/full-oracle repeat.
The ten Shell cases cover all three preparations/finals, their focus recovery
and guarded Holds GET401. They are component/mock evidence, not a generalized
promise for arbitrary custom parents that discard focused controls without
owning recovery. Existing explicit session-reload/sign-in focus limitations
remain separate.

The first race source/log delayed the whole response and showed the same two
failures. I preserved it, then tightened the witness to headers-before-cancel
and delayed body only. An incomplete Response mock in that refinement caused a
probe TypeScript diagnostic; it was replaced with an actual Response whose JSON
method is mocked. Both intermediate source/logs and that diagnostic remain;
the final three cases and strict typing were rerun. No candidate bytes changed.
`verification.json` binds every capture and distinguishes these attempts.

## Copy classification and limits

Independently classify the exact COPY-DELTA temporal headings and all 13
reviewed/proposed label replacements as D10 routine factual distinctions.
`Proposed effect` correctly qualifies the unchanged consequence paragraphs.
`Record returned for this request` appears only for a validated successful
response. Prepared/retained Python-strip projections now say Proposed and do
not imply a write. The 12 action/outcome combinations and projection case pass.
The two reload strings are routine instructions for the implemented recovery
path, subject to the race defect above; they do not promise that rereading fixes
every incompatible response. **The four action consequences remain
founder-reserved**, and initial wording/guard enactment is not granted here.

Durable remount reconciliation, historical full-review proof, selected R3
handoff, complete terminal enforcement, suppression-cause wording and other
declared integration duties remain open. This review claims no browser,
assistive-technology, API/PG, served-model or full-platform qualification.

Only this v2/reviewer-one directory was written, using existing Node/dependencies
and owned caches. No product/canon/Git, service, protected/parked or oracle work.
**Recorded stop:** frozen v2 refused on the new cancellation/recovery race;
report and preserved probes returned to root. Original refusals remain intact;
no source cure, enactment or landing is armed by this report.
