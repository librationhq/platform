# Independent review one — member intake client v2

**APPROVED for the exact prospective three-target client, within the technical scope below.** The reproduced v1 P2 receipt-validation defect is closed in this version. No new material defect was found. This is T0/off-cliff, exchange-only review; it does not approve reserved wording enactment, backend integration, browser/AT behavior, deployment or complete R3.

I authored none of the selected client targets. The v1 refusal, failed probe and line-reference correction remain unchanged. I read my original report/probes, the v2 README, source/evidence manifests, both patches, all selected source changes and finite harness/config inputs. No peer report was read.

## Exact subject and reconstruction

The supplied hashes match: source manifest `37b445985dedc484d88f5c219c86330a77cac2285608251fa1069c1ad18ed558`, README `5b87e5a890e008c3c2b57714d01267ef035693d4b370fa43c68a36beb06974d5`, and maker evidence `3a019836e2eddf0a2bbc9d77a2b5a155619f3abc162e5ffaebe905f41ce0464f`.

| Selected target | SHA256 |
|---|---|
| `web/src/ReportPage.tsx` | `a5063a45eadb49107079d9e17117f83038a178089b48824ce9d440bec94ee585` |
| `web/src/reportSubmission.ts` | `5c2b2e8d100f0220f22a61a24c3ac24e3f77815a1286174911c12193b285ea86` |
| `web/src/ReportPage.test.tsx` | `e0f70e88af2ae94ec34f4a2bae1f21ab33aed3fecd9883c2c7ef69a2931d04ca` |

I reconstructed all three targets with exact context matching from both bases: cumulative `candidate.patch` (`637b6a419382e9501ebcf33df2b34c08aa75af00b767ca5659caeb44d1b23c59`) against the bound current ReportPage/two absent files, and `cure.patch` (`b0f9a18402f2f698ca2dadbda83ad569cc05a736b637af6a3b5c8f877075a97a`) against frozen v1. Every output matches. The original nine-test file remains an unchanged byte prefix of the fourteen-test successor.

## Closure and cumulative behavior

[reportSubmission.ts:36](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/v2/files/web/src/reportSubmission.ts:36>) now requires a primitive string before enum membership. My original malformed JSON array probe was copied without changing its bytes or assertions. It now passes: `["pending"]` leaves the owner uncertain, keeps the original request ID and narrative, retains no receipt, and displays no Received claim. This directly closes my v1 finding; the maker's new regression is additional evidence.

The cumulative owner still freezes external request identity/body, suppresses concurrent sends, survives route remounts, checks an echoed request ID when supplied, and separates accepted receipt from admission/human responsibility. Only deliberate separate-report intent creates a new request after uncertainty. An earlier-unconfirmed warning survives that choice. Local preparation failure is distinct from a attempted transport; server details stay out of the surface. Affirmative-only submission and guidance remain independent of receipt completion, and guidance performs no legacy contact/render mutation.

The [focus effect:15](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/v2/files/web/src/ReportPage.tsx:15>) now handles pending activity and explicit return to editing while preserving focus outside the form/status region. The tests below challenge actual DOM state rather than infer focus success from the new branches alone.

## Actual independent execution

Existing Node 22.23.2 and Vitest 4.1.10; finite TypeScript exited 0. **21/21 methods passed:** 14 ordinary maker methods, 4 unchanged prior independent methods, and 3 new independent methods. No assertions were weakened. Tests took 2.07 seconds in Vitest, 2.358 seconds process wall time; types took 0.755 seconds. [Run results](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/v2/reviewer-one/run01/results.json>) bind inputs and logs.

The three new [focus/retry controls](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/v2/reviewer-one/focus-retry.test.tsx>) passed:

- A transport failure followed by a malformed retry preserves one request object and identical bodies across three attempts, suppresses an extra in-flight send, and preserves external focus during the second failure before valid recovery.
- A response that completes while the page is unmounted recovers on remount without stealing retained navigation focus or issuing another request. Initial editing does not autofocus; deliberate new-report action focuses its field.
- Acceptance that removes a focused read-only narrative moves focus to the retained status region.

The four prior probes also pass, including delayed JSON-body ownership across remount, affirmative guidance after a false server redirect flag, and the 20,000/20,001-character owner boundary. The supplied root baseline02/candidate01 logs and snapshots separately bind 9 pass/5 fail on v1 runtime versus 14 pass on v2. Those are root executions, not additional independent runs.

Forty-five external bound inputs and nine reviewer inputs/copies were unchanged after execution. The harness, copied inputs, config, cache and logs are confined to this reviewer directory. Dependency reuse is a symlink, not a read-only mount; no complete dependency-tree immutability claim is made. No installation, network, browser, database, Git, product/canon edit or broad scan was used.

## Limits of approval

All execution uses stubbed fetch and jsdom. The prospective request/receipt interface still needs coupled HTTP/backend validation; optional request-ID echo is not an unconditional echo contract. Browser/native keyboard behavior, AT, layout, language and full-app safety-line integration remain unqualified. No bounded pending-request timeout, reload/tab-close recovery or campus/session-switch handling is added here. Application-state text cleanup is not physical browser-memory erasure.

Affirmative/help/responsibility and separate-report consequence wording remains reserved. This technical approval supplies neither D10 wording approval nor guard/authority enactment. Source-generation, durable source transfer, protected access, contact/dispatch and complete R3 qualification remain separate. This report supersedes my refusal only for the exact v2 technical subject above; it does not rewrite the v1 record.
