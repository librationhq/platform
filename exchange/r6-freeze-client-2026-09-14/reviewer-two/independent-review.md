# Independent campus-send consumer review

2026-09-14. Reviewer two; delegated report-only T0/off-cliff. I authored none of this consumer or its shared dependencies. **Bounded technical approval of the frozen preparation candidate: SAFE TO LAND within the scope below.** No new implementation defect meeting the material-refusal bar was found. This is not permission to publish unratified consequential copy: **C1–C4 remain reserved and unratified**, and no actual landing, enacted authority, complete freeze release or full R6 acceptance is claimed.

## Exact subject and independently checked dependencies

| Artifact | SHA-256 |
|---|---|
| Cumulative 11-target candidate.patch | `f2ea6920de554e7c511d080d655cb1fff5ef600419dd4e668d2f6acf8d3487bd` |
| Own eight-target consumer-only.patch | `7900975312d31de0daf8d7dd4510f5e5e7207df0b57c79e4dadc35762ac482e2` |
| source-manifest.json | `8845c9413c4fa3c744bc628099710c95638c06bd8d2c3c13a6dd4b6f86faa5a4` |
| ConsoleShell.tsx | `c5f57548f16f6158fef708effd8a646ac12c2ccbcc292ddc584bf1e5c0a833a8` |
| CampusSends.tsx | `836bc6f763f1a3d973f893d10d788cd7218eb7a59bd91d41d29418c5eaca3925` |
| freezeReview.ts | `4181cc7610a39aa292fa7694471a66c53dc5722ca553db59fda6eed839b15e84` |
| campus-sends.css | `f43ad87b05f1cfe9d32149875611617d003e342014ff5e58c0369f469002d4bb` |
| Shared ReviewConfirm.tsx, unchanged | `ea36ea82e30dc681d9ece82eee894f2640a28f2b00cdce1d7a0ee96ed5e272e1` |
| Shared actionResponse.ts, unchanged | `f248f5ded7020663985728f51b8c0beda14b54635df64c200a9049f9a0a5653d` |
| Shared console-shell.css, unchanged | `f04a743e14ab2163ba16b7ee4e34e73fafbb64295b789cd11908c0b08f6dffe0` |
| Server core v2 patch | `2da52926728fad3a1dcb3a4af71406d1c1cf77728c19a242ee2a84881ae7480e` |
| Server core v2 manifest | `f6bee08db51647e8c7009f497fb77af9ed4f1f29a9b5dee4d756184a190216e4` |
| Posture v2 patch | `55bbf933fcb1e1a5723d82af24060e3f8caabe8684a023e645918b87a59de108` |
| Posture v2 manifest | `d5a1bd3f782ca1111ad7dc038afa6a9e52dd8f906f340d3a8975f0d00339f1ae` |
| Actual posture reader inspected | `21b25c83db8dedbf2765505c82c94076507a90e69d90fd517db703c6987ff5a2` |
| CONTRACT.md | `d31c5e306ae8df3a1a272a8797d209ab52e5a30ec8d0615909e61bd6733e00bc` |
| COPY-AND-COVERAGE.md | `63f57e213c92be484e9de57767630f3374a84faa75e79f14166b7d8e456470a6` |

I read the contract, maker README and copy inventory; examined the actual Shell, consumer, parser and CSS changes; inspected the relevant existing session and send/worker code and the new posture reader. My finite preparation script independently checks all listed original/candidate files, declared finite inputs and source bases, both server patch/manifest pairs, and reconstructs both the 11-target cumulative and eight-target own patch using `/usr/bin/patch --fuzz=0` in this reviewer directory. Every resulting source matches. A final check after testing confirmed the frozen originals and my runtime copies still match the manifest. The complete test/support source map is in `source-verification.json`; not every hash is repeated here.

The posture packet's cumulative historical basis names core v1, while this consumer explicitly needs core v2. I inspected the actual reader and core helper as separate dependencies; this review does not transfer the posture packet's old cumulative composition into proof of the final composed server. Root owns that separate composition and real API verification.

## Source and integration assessment

The consumer's wire assumptions agree with the reviewed core v2 and the inspected posture v2 representation. Review/final bodies contain raw reason and, for finalization, the server commitment; they add no client actor or tenant authority input. Complete five-field actor equality and exact reviewed target spelling are retained, including valid uppercase UUIDs. The server's whole `campus + ' · ' + display_name` seat relationship is compared without splitting separator-bearing names. Public posture cannot seat an operator or establish an attempted act's result.

Posture parsing checks the exact key set, boolean fence relationship, global precedence and source-dependent nullability. Open posture requires absent attribution. Global/unavailable requires no actor/reason/time; campus_record is restricted to the campus scope and is explicitly presented as a current row, without an episode proof. The inspected reader supplies that distinction through a current episode pointer or its guarded legacy fallback. This review checks compatibility with that wire and source meaning, not the complete pointer migration's correctness.

The final parser requires the exact envelope, intended act, target, episode UUID, tenant/scope/action/actor/raw reason, valid timestamp and proposed fence values. A fresh campus freeze without a controlling global stop additionally requires episode attribution matching this actual receipt, including exact instant agreement to microseconds. An independent controlling global actor or unavailable legacy global attribution is correctly permitted: a campus episode does not become the global stop's author. The result receipt and standing attribution have separate labeled presentations.

`recordedTime` validates calendar/time/offset fields before `sameTime` uses Date.parse for millisecond position plus the remaining microseconds. My independently generated Python cases below verify pre-epoch and offset behavior; no current-time/newer-than-old-episode rule is invented. The raw reason uses the existing visible/plain-line alphabet and Python-compatible codepoint count. Existing stored reasons are not silently restricted to the new proposal limit.

The mounted CampusSends parent owns the synchronous attempt array and same-campus pending/uncertain latch, with UUID letter-case normalized only for latch scope. Complete identity and session-generation visits own private review/result presentation. Current 401 revokes before awaiting its body and propagates to the Shell; old visits cannot revoke the current visit. Public reads use serial generations and are invalidated by a verified result. Results of old actions may settle their internal record but cannot publish a current person's receipt, reread their posture or reclaim focus.

At final activation, presentation moves to the parent rather than leaving a second outcome in a soon-unmounted child. Pending, refusal, uncertainty and success remain attributed to the actual reviewed actor/target/reason; a definite refusal permits only fresh review. Unknown results keep both directions unavailable for the same campus across reads and identity visits. A successful receipt permits a separately reviewed subsequent act, with the earlier receipt retained. The one-shot focus request is consumed during layout, including when an old visit's result cannot be displayed.

The Shell now structurally validates successful WhoAmI, copies the actor, checks the generation both before and after asynchronous body parsing, and clears sibling acting props when this consumer revokes the current session. It does not claim to retrofit unrelated legacy components' own 401 handling. Untimed native review/final behavior reuses exact shared source; the local CSS selects only the stop final and its existing account line. I did not infer real keyboard, screen-reader, contrast or reflow qualification from jsdom.

## Independent finite probes — 8 passed

Command from the repository root:

```
/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node web/node_modules/vitest/vitest.mjs run --configLoader runner --config exchange/r6-freeze-client-2026-09-14/reviewer-two/vitest.config.mjs
```

**8/8 passed**, one independently authored suite, Vitest 4.1.10, 1.10 seconds reported duration. Existing Node22/dependencies, jsdom and mocked HTTP only. I did not run or claim the maker's 159 cases, strict TypeScript result, root's browser/API evidence or another reviewer's verdict.

1. **Independent exact-time oracle:** Python 3.12 generated 180 timestamp pairs (90 equal, 90 one-microsecond-different) across year 0099, the 1900 non-leap century, pre-epoch 1969, leap-day 2000, 2026, 9998, three unusual positive/negative offsets, and five fractional values. The candidate matched every Python datetime equality. This is one test over 180 observations, not 180 independent tests.
2. **Malformed success at microsecond precision:** a 200 with standing episode time one microsecond different from the actual receipt remains UNKNOWN, creates no recorded-episode UI, and cannot unlock either direction after a matching aggregate reread and same-campus lowercase re-entry.
3. **False causal downgrade:** a fresh no-global-stop freeze result claiming only campus_record attribution remains UNKNOWN with the same retained lock.
4. **Changed receipt spelling:** a semantically equal but differently spelled receipt tenant fails the exact reviewed-wire check and remains UNKNOWN; same-UUID identity re-entry does not bypass that uncertainty.
5. **Positive global-unavailable control:** an actual campus lift episode under a legacy global stop is accepted and focused, while the global actor remains unavailable and Sends remains frozen. No invented global operator is displayed.
6. **Late old final 401/body:** after another campus/identity visit has a current private draft, the old final's 401 and subsequently resolved error body do not revoke that visit, erase its draft, display the old refusal or steal its input focus. Exactly one final was sent.
7. **Shell asynchronous body barrier:** in StrictMode, an already-returned older successful WhoAmI whose body resolves only after a current final 401 cannot reseat a person or steal focus from Reload operator session. Sibling acting identity remains absent and no act is re-enabled.
8. **Wrong-status error array:** a structurally valid Pydantic-style array delivered at 409 remains UNKNOWN, not a definite refusal; a later opposite-state public read cannot authorize another intended change.

The runtime source is an exact finite copy. Sibling modules in the Shell test are mocked only at their render boundaries; that probe establishes Shell propagation/generation, not complete sibling behavior. No new defect or failing witness arose in these independent runs, so no candidate cure or negative control was silently discarded. Earlier maker failures remain their separately identified evidence.

## Complete D10 classification

I independently classify the actual rendered new/changed copy, using the selected D10 boundary at `/Users/deepankerseth/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md:38–48` and approved Q6 design/control-label packets. D10 source digest at this review: `2ec9dda0a3a1a5e6c3e52f0b84558a6fdf78e1ed9ba7547acb6973dc8ce8bff9`. This classification does not claim that the delegation or its safeguard has been enacted. New routine wording is maker-authored, not founder-authored.

**Reserved C1–C4, not approved here:**

| ID | Exact candidate | Independent classification and basis |
|---|---|---|
| C1 | Stops new sends and release of held sends for this campus. Messages already being sent may still arrive. | Consequence of authorizing the stop; reserved. The inspected per-recipient move-to-sending fence and held release support the stated current implementation boundary. It does not claim provider recall. Exact publication requires the founder's choice. |
| C2 | Removes this campus’s send stop. Eligible queued and held sends may resume automatically. It does not resend messages already sent. | Consequence of authorizing resumption; reserved. The worker retries pending work and revalidates/releases eligible held work. This cannot be treated as neutral button help merely because the flow already exists. |
| C3 | Removes this campus’s stop, but the platform-wide stop still blocks sends. It does not resend messages already sent. | Consequence under a continuing global stop; reserved. It preserves separate scope and avoids a promise that the aggregate fence opens. |
| C4 | Why this campus’s send stop is being removed, in your words | Reserved change to what the person is asked to attest. It removes the old implicit safety assertion; that is a desirable proposed correction, but the semantic change is not approved through routine-copy delegation. |

These appear at editing/review and in retained reviewed context as documented. C1–C3 describe the **current** send path; the promised future independently approved correction-under-freeze mechanism remains unbuilt and must trigger requalification of this consequence. This consumer neither removes that committed mechanism nor grants a bypass. This report supplies no ratification of C1–C4.

**Selected/inherited wording:** Q6's exact pairs “Review campus send stop” / “Stop campus sends” and “Review campus send resumption” / “Resume campus sends”, plus “Back to edit” and “Cancel review”, remain exact. “Why this campus stops, in your words” is inherited. The existing line “signs {display_name} · reason required · recorded as an episode” gains the exact reviewed handle in parentheses; that identity clarification is routine and changes no reason or evidence obligation. The actual reviewed actor is shown, not inferred from whichever person is currently seated when a callback arrives. Existing Shell sign-in/masthead/sandbox copy and the standing “This seat”, “Sends”, “open”, “frozen”, “Last beat”, “no heartbeat recorded”, “could not read”, and signed-out admission retain their existing uses.

**Delegated routine new wording, with concrete conditions:**

| Exact text/value set | Assessment |
|---|---|
| Campus; Campus reference; Current campus stop; Current platform stop; Proposed campus stop; Proposed send posture; Acting operator; Your reason; Campus stop; Platform stop; stopped; not stopped | Neutral labels for validated current/reviewed fields. Proposed state is explicitly distinguished from a completed act. “Open” continues to mean the two-switch permission predicate, not physical safety, staffed attention or actual delivery. |
| Current campus switch record; Attribution source; Current recorded episode; Current campus switch record; episode attribution is not established.; Controlling scope; platform; campus; Recorded by; Recorded reason; Record timestamp | Evidence/source labels matched to validated source and scope. The full campus_record sentence labels limited current-row evidence and receives no episode seal. The episode label depends on the supplied causal-source contract, not timestamp ranking guessed in the client. |
| Platform sends are stopped. Attribution is unavailable in this record. | Routine factual limitation, only global/unavailable with actor/reason/time null. It does not assert no episode exists. I independently support this classification rather than borrowing the posture maker's reviewers. |
| Recorded episode; Recorded action; frozen; unfrozen; Episode timestamp | Exact validated receipt labels; the recorded action is distinct from current aggregate/global attribution. |
| This timestamp is the database transaction’s start time. It is not the exact time the switch changed. | Routine evidence-limit explanation consistent with the preserved database semantics. It replaces an unwarranted “Since” interpretation; no historical timestamp or clock is rewritten. |
| Reload send posture; Reload operator session; The operator session could not be verified. Reload the operator session before acting. | Routine recovery instructions. A posture reload is neither authentication nor request reconciliation; a successful validated WhoAmI is required to reseat identity. The session sentence makes no speculative claim about why verification failed. |
| The campus send review could not be verified. Review it again before confirming.; The campus send review is unavailable.; The proposal changed. Return to editing and review it again. | Routine preparation/changed-review limits. These do not claim an already-issued final was refused or authorize a final without a new review. |
| Use one visible line of plain text, up to 512 characters.; The campus send review is being read. | Routine input/preparation instructions matching the existing raw reason predicate/count. Preparation does not act. |
| The campus send change is awaiting a result.; The campus send result could not be verified. This attempt will not be repeated here.; A previous request for this campus still needs its recorded outcome checked. | Routine outcome/retention limits, supported within the mounted parent. The last sentence withholds another visit's private context. “Here” must not be promoted to a claim of durability after parent destruction. |
| The campus send change was refused. Check the reason and review it again. | Routine definite-refusal recovery, emitted for admitted 422 validation issues; malformed/wrong-status arrays remain unknown. Actual valid server refusal strings are displayed as received under the declared status set, not newly authored or blanket-approved by this row. |
| The campus send stop was recorded as an episode.; The campus send resumption was recorded as an episode. | Routine narrow receipt statements after exact 200 validation. They establish neither provider delivery/recall, folded chain proof, safety, nor historical full-actor/proposal proof. |

Internal `seat unavailable` / `seat invalid` exceptions are not rendered as product copy; they select the existing failure posture. Dynamic actor, reason, timestamp and identifier values are rendered as data, not ratified prose. The new session generation and attribution labels change no campus consent, audience access, outward content, privacy guarantee or retention authority. The retired “no episode recorded” display must not be reintroduced for unavailable attribution.

## Limits and remaining work

Parent destruction, full navigation and document reload still lose local attempt memory; the server still lacks per-request reconciliation and persisted full outer-review evidence. These are real unfinished acceptance conditions under Q6, not satisfied by the coherent current posture or by an episode somewhere in history. Full release requires those conditions to be addressed explicitly rather than silently waived.

This review does not certify the separately reviewed posture migration, its legacy upgrade or combined server execution. It checks the source/wire dependencies it names. Root separately owns the real full Shell/browser/API/database integration; none of those results is borrowed here. Native keyboard/assistive technology, focus across real navigation, contrast/reflow, complete visual quality and complete sibling flows remain outside my jsdom evidence. C1–C4 must be settled under their reserved authority. Full oracle, required safeguards, independent door, enactment and deployment remain owed as applicable.

I wrote only this reviewer lane and its finite runtime. No server/service was started. Actual product/canon/Git/index/refs/remotes, protected scanner, vault/hold-close material, parked packages, accounts/providers and real data were not changed or advanced.

## Evidence and stop

`evidence-manifest.json` binds the own scripts, captures and packet documents without a circular report hash. Key digests:

- Source/reconstruction verification: `cc4eef2786c87f4fc997f8fe2248ce523501b0e742df2f5bd701d73faf277a41`.
- Independent eight-probe source: `5b6e3fcac16eac5b6206488d8f8aff279a4c14cf3102066a5a80c3487827e899`.
- Test capture: `482031ef9efc85c14eb6538496660d1f61ac96587a2870f61b7e3d182168f55a`.
- Python timestamp derivation source: `34a9e095b36ea419bac053978824f5a8c69e5b39432fb61e5da6d83cf1184e6f`.
- Python timestamp pairs: `794fe27569cc4a013d657546683d444971342ed8572ba2f1491ff9186bbe1a72`.

Explicit stop: bounded technical consumer review complete, sources frozen and no new finding requiring a cure. The verdict below applies only to this report-only preparation subject; it neither ratifies reserved wording nor establishes complete platform/phase/landing acceptance.

**SAFE TO LAND**
