# Independent session v2 recheck — bounded ACCEPT

15 September 2026. T0/off-cliff, report-only. I authored none of this successor.
**Accept the two-source cure for public401 convergence and owned revocation
focus.** No new material defect was established in that delta. This is not
approval of every retained consumer, complete session recovery, R6, enactment or
landing. The original refusal remains intact at SHA
`5f9adfbbea6d6f7bcb9765190013e2e4c4f6e19a640163b5f77a2e2810f201ca`.

## Bound sources

| Subject | SHA-256 |
|---|---|
| v2 README | `5ae4163d9585c7f17229b21077d8ddbabddcd7c526b0df239673e1cd875e8d95` |
| v2 source manifest | `21436bd666f7f410caf6ef9d5abe0d94f6293751311fce54f330b9f0dc44fc6b` |
| Narrow public-refusal-only.patch | `b354df3133caa8ccc55f348c04e8a57179b9c7e172d5063ea3c85970f717d96b` |
| Cumulative 42-target patch | `4a6d7e20cc6cab5374abd1db95bfccefee982bbd7822042e203317c97543d836` |
| ConsoleShell.tsx | `fc0f9978e52408774eea5a80676a16fec7ef7f0cdb7312ee005f559771fc390c` |
| CampusSends.tsx | `58bcf70341e5a50ee54babe59122afc981c8f811c86de1710ddf1a213c818ae0` |
| Unchanged consoleSession.ts | `e114ca4e6ae66f7605f91cfaa09f310bad49387981454226942f46e903460f77` |

All 42 finite candidate hashes match. The narrow patch reconstructs from the
exact frozen predecessor; reversing the cumulative patch recovers its declared
original identities, and applying it forward reproduces all candidate hashes.
Every pass used zero fuzz and zero offset. Original identities were checked
against the frozen manifest, not a fresh broad product inventory. All sources
and the original refusal/probes were rehashed unchanged after testing.
`source-verification.json` binds the finite list and patch outputs.

Only two runtime sources, one existing test and one new test source differ.
The helper, legacy Holds, shared confirmation, response helper, parsers and CSS
remain exactly the predecessor bytes. The separate new Holds consumer was not
composed into this review and gains no approval from it.

## Findings resolved and boundary checked

At ConsoleShell.tsx:254–257, the child callback now requires the captured state
to be admitted, while the existing expected-generation comparison rejects stale
origins synchronously. Unseated, loading and error callbacks cannot repeatedly
revoke absent authority. The callback also depends on admission state, so a
genuine loading-to-admitted transition within the same generation receives an
effective callback. An independent delayed-WhoAmI case demonstrates that a
current admitted public401 still revokes after an earlier startup401; late
loading reads cannot undo it.

CampusSends.tsx:120 and 157–164 capture the actual focused node and recover only
after its disconnection with BODY still focused. The previous automatic focus
claim is removed. Independent current guarded401 cases demonstrate both Shell
fallback for a removed sibling control and preservation of an outside input,
before the delayed response body is decoded. The original outside-focus probes
also pass.

CampusSends.tsx:126–149 and 170 permit an explicit public reread to settle in a
revoked visit, using exact visit and latest read serial. They do not change the
revoked-aware action predicate, visibility of private attempts, or pending/
unknown latches. Independent cases verify out-of-order public reads, hidden raw
review text, unchanged unknown ownership, and a same-actor new generation that
retains the neutral prior-request latch. A→B→A and same-actor/new-generation
cases reject old401 responses, preserve the fresh draft/focus, then correctly
revoke on a current401. No public success restores action authority or proves
which request committed.

## Actual checks and test-premise review

| Selected check | Result |
|---|---|
| Original eight independent loop/focus probes, byte-identical | 8/8 pass |
| New independently authored boundary cases | 7/7 pass; one is a diagnostic of the existing limit below |
| All 23 new maker cases, after source review | 23/23 pass |
| Three variants surrounding the changed CampusSends assertion | 3/3 pass; other 47 cases deliberately skipped |
| Strict TypeScript on the 42-source copy and independent probes | Exit 0, no diagnostics |

Thus 41 selected cases pass, with the diagnostic distinguished from approval.
The maker's 705-case run was neither repeated nor adopted as this review's own
execution. Existing Node22.23.2/Vitest4.1.10 and dependencies were used, with
owned caches and no installation.

The changed existing assertion is justified: its public-read branch starts with
BODY focused and uses `fireEvent.click` without focusing Reload. No focused
control disappears, so that scenario must not demand unsolicited admission
focus. Its preparation/final branches retain their recovery assertions. The
new tests separately cover an actually focused Reload button, an outside input
and a removed editor. The 23-case matrix covers startup, unseated, error and
admitted public origins; queue stays public without acquiring revocation power.

Original probes remain:
`public-refusal.test.tsx` SHA
`7aacdd718a4733e8ecba7b094560075171763a43317f2987acdf8f7bc2359480` and
`public-states.test.tsx` SHA
`0a2c0c5cd1ff40ae32fc428575d593137f72f4cc9398ff09b04d6c05e650811a`.
Their v2 log is `original-eight.txt`, SHA
`6e9288c89efbd0e0100fcf33a550baebfecaa817d850f6b774b3f941f6ce3620`.
The new final probe is `successor-boundaries.test.tsx`, SHA
`cb87442bebfe18fc69f483bfee556e2f6e00abe236ae392364159c31de4a47dc`;
its log SHA is `ff61b4ef179d6e15ec1492b73311462f3c12147b430952b11a3b021b7fa3247b`.
`verification.json` binds all commands' configurations, sources and captures.
All executions passed. The first seven-case source/log are retained; I
strengthened its raw-text witness to prove the private text existed first and
avoid whitespace-normalizing queries, then reran those seven cases and typing.

## Explicit limits and wording

**Existing recovery-flow focus limitation, outside this cure:** the diagnostic
independently reproduces focused `Reload operator session` disappearing on
WhoAmI401 and a focused sign-in control disappearing on successful sign-in,
leaving BODY. The responsible `useSeat.refresh`/`SignIn` paths are unchanged;
the new callback applies to child-origin revocation, not those deliberate
identity-read/login transitions. This remains a P2 recovery-flow issue and bars
a claim that the whole session-recovery experience is focus-qualified. It does
not falsify the bounded child-revocation cure accepted here. Root's actual
browser observation is consistent; this report does not borrow that run.

No new visible sentence or consequential wording is introduced by the narrow
delta. The existing admission remains truthful: a public posture reread does
not verify the operator. Its renewed aggregate display is the same existing
public read boundary, not a new read grant. Existing D10 classification and its
reserved initial enactment do not transfer into blanket source approval;
Campus C1–C4 remain unratified consequential candidates.

Legacy Holds/Ledger wrong-card acceptance, legacy Quarantine performer/unknown
recovery, whole-surface navigation durability, historical review proof, direct
export401 observation and the other expressly retained duties remain open.
The separate Holds client has its own refusal and pending cure. Public
redaction does not cancel an in-flight request or erase an obligation.

No actual browser, API/database service, provider, account, served-model, native
assistive-technology, oracle or complete-platform qualification is claimed.
Writes were confined to this v2/reviewer-one directory; no maker/product/canon,
Git, protected or parked content changes. **Recorded stop:** bounded cure
accepted on these exact bytes and evidence; report returned to root. No further
execution, enactment or landing is armed by this review.
