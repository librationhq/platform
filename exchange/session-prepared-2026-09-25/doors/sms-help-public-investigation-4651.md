# R-S1.sms-help — source and evidence investigation 4651

Codex independent T0, report-only investigation, 2026-09-28. **The HELP-filing mechanism is already present in exact R10, with dedicated tests and a complete earlier independent unit review. No new HELP-filing code unit is justified by the historical RED cell.** The remaining concrete boundary is authenticated real-provider intake and actual reply delivery, which the public record separately holds at the wire gate. This account makes no capability/status/admission recommendation.

## Authority and the historical cell

Source is `25b48aef2bdf9ff39e5f97ef9dab211c354ff136`, tree `15bb061cb1a7ac63765df02cffec658fdf252f5b`. Read the complete `exchange/CAPABILITY_LEDGER.md:333` cell: it names ruling 19, describes the former early HELP return that filed nothing, gives no mechanism/witness, carries floor `n/a`, cites INV-JP-1, and remains RED. That description is historical evidence, not an accurate description of the current route. The original account itself qualifies the HELP finding as **read, not driven** (`evidence/investigations/for-the-co-founder-2026-09-25/INV-JP-1.md:180,211`).

The exact public acceptance basis is `exchange/RULINGS_2026-09-02.md:34`: return the carrier HELP reply and file a card marked as a HELP keyword so a human can read it. This is a behavioral obligation, not a newly inferred numeric floor. Ruling 71 (`exchange/RULINGS_2026-09-24.md:390–419`) retains SMS/email Phase1 demonstration on disclosed fake wires and forbids connecting real wires without the founder's word. The scoped public-ruling HELP search found the ruling-19 sentence, not a later waiver. No held reference was opened and no new message wording, consent promise or member tier is selected.

## Current mechanism and existing coverage

`packages/spine/api/app.py:272–290,697–803` defines a JSON sandbox input, explicitly unauthenticated. It validates text shape, trims/uppercases the keyword, and selects the tenant from configured `SPINE_TENANT_ID`, not from an untrusted body. The route establishes and asserts session tenant before a tenant-scoped contact EXISTS lookup. A match adds only `endpoint_matched` provenance; `_witnessed_tier():130–141` remains `unverified`. Neither a spoofable From string nor a roster match is authenticated membership.

STOP/START and their existing synonyms run first; INFO remains reply-only. HELP now reaches ordinary `submit_report` with unchanged raw content and server-derived `sms_keyword: HELP`, `source: member_sms`, relay chain and timestamp. Only after durable admission or overflow storage does it return the existing HELP reply, with truthful `admitted` or `queued` disposition. Errors are not caught and converted to success. `_conn` uses autocommit; the damper owns admission/overflow transaction boundaries (`intake/damper.py:739–782,855–877`); `intake/intake.py:145–176` writes card, report and `report.received` staging together. Staging is not itself proof that the folding worker ran or that a person read the result.

The complete 160-line `test_sms_help.py` contains four concrete methods:

1. `SmsHelp.test_HELP_files_a_marked_card_visible_to_human_intake` — matched and unmatched fictional senders, whitespace/mixed-case HELP; exact raw report, unverified tier, relay/match/HELP provenance and matching staging; normal console GET returns the card and readable HELP text.
2. `test_INFO_remains_reply_only` — unchanged response and no report/overflow growth.
3. `test_a_database_failure_is_not_a_successful_HELP_reply` — injected connection failure yields HTTP500, no report; it does not exercise every post-connect/commit failure timing.
4. `test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it` — real structural cap, durable overflow and visible backlog, no premature card, then real `drain_tick` and normal queue read after fixture window configuration is temporarily zeroed. This is not a measured elapsed-time or permanent-flood guarantee.

Consent is distinct from HELP. `_sms_consent():911–975` performs tenant-scoped, transactional supersede-before-insert updates and endpoint suppression for matched or unmatched numbers, preserving repeat idempotence. HELP does not invoke it. Existing `test_sms_inbound` covers STOP order/index refusal, repeat idempotence, anti-oracle replies, START, safety-line placement, and fixed malformed-input refusals (`:128–204,217–248,315–393`). `test_channel_suppressions` independently covers unmatched endpoint suppression. Malformed inbound text is rejected before the route, so a malformed body containing STOP records no consent act; provider-side handling is not thereby established. No refusal here permits inventing broader cross-channel consent.

## Existing complete unit evidence and correspondence to R10

Read the complete maker report `makers/sms-help-MAKER-4637.md` (28,934 bytes; SHA256 `4c57413dbae2fd37613999fff1fb995d647beb405c49881cc44335b402e41e4a`) and complete door report including its final follow-up `doors/sms-help-DOOR-4638.md` (22,152 bytes; SHA256 `fe22e127723379cec95fa5293907e8fd6ee9d1e9597c85a6f4ac323b49c6f293`). These are recorded earlier observations, not new runs by me.

`local-integration-inventory-r10.json` binds its `sms_help` unit to final source `8ea5a6f808ef42f62c34a4b4e9053f964b1a0c9c` and four picks: `135bb251` red-first tests, `df88ac68` route cure, `4aca8539` fixture cleanup, `8ea5a6f8` docstring correction. Its verification head is exact R10. All named Git objects exist.

Door 4638 records original-product red at `135bb251`: four methods, four failures across three methods (two matched/unmatched subtest failures), 15.502s. At `4aca8539` it records focused four-method GREEN in 15.523s and combined `test_sms_help`, `test_sms_inbound`, `test_intake`, `test_intake_interstitial`: 37 tests GREEN in 60.618s. Its follow-up explicitly extends bounded SAFE to `8ea5a6f8` after a docstring-only diff and executable-AST equality; it did **not** rerun the functional tests at that follow-up. All provider, writer-role, timing, human-reading and admission limits remain in that report.

I independently compared pinned unit/R10 source, without imports or execution. Exact source segments for `sms_inbound`, `_sms_consent`, `_witnessed_tier`, `_conn`, `SmsInboundIn` and `SmsInboundOut` are unchanged. Whole `test_sms_help.py`, `test_sms_inbound.py`, intake writer/worker, console queue reader and SMS protocol bytes are unchanged. Thus the existing unit evidence pertains to the preserved HELP logic and these witness bytes.

This is **not whole-tree equality or a fresh R10 test result**. Entire app.py differs through other composed work. Damper differs by a historical-measurement comment; intake tests add a tripwire witness and comment; interstitial tests add a documentation correction. The tripwire dependency itself changes in the separate ruled anchor unit. `unit-to-R10-nearby-delta.patch` retains those differences; `unit-evidence-provenance.json` records exact equality/non-equality. Combined-source behavior belongs to the separately recorded integration checks, not to this source comparison. No oracle result was inferred or runtime duplicated.

## Smallest defensible remaining boundary

The concrete unestablished claim is **“a real carrier HELP request is authenticated, produces the marked intake artifact, and its compliant reply actually reaches the sender.”** Current source cannot establish it: input accepts sandbox JSON without a provider signature (`app.py:272–281`), and `notify/sms.py` is only a protocol with no network implementation. Returning reply text is not an outbound message or evidence of receipt.

This is already separated publicly as G-I-1g/G-I-2g and I-1/I-2 (`CAPABILITY_LEDGER.md:212–213,239–240`). `WIRE_GATE_CHECKLIST.md:109–127` ties account/number verification and signing credentials to the founder's wire gate, with the real adapter and form/signature middleware following it. Ruling71 preserves that hold. Carrier-required wording, real credentials, member authentication and real sends must not be guessed from the existing HELP constant.

Safe characterization already available is the preserved sandbox route→durable store→human-reader contract and its known failure/queue limits. A later separately commissioned adapter witness may use a local fake boundary, but no such work, test, path ownership, new response promise or real-message permission is proposed here. The existing RED label alone supplies no reason to reimplement filing or bypass the unrelated PR63 block.

## Receipts and release

Companions pin 18 explicitly admitted public source files, necessary excerpts, exact unit/report provenance, nearby source differences and workspace state. Some interactive combined reads were truncated; the complete HELP test and both whole reports were read separately, and load-bearing authority/handler passages were reread narrowly. A guessed intake filename search produced no match; the damper import identified the actual `intake/intake.py`. No runtime failure is hidden in these navigation results.

Only this scratch report and source receipts were written. No executable test or implementation was authored; no source/ref/checkout change, project import, runtime, DB/TSA/container/network/dependency operation, real message, held-source read, ledger/register/admission mutation or approval workaround occurred. W2 remains clean `452bc9c79443b44a71e70373ec014683884e6b08`; no resources or background work exist from this task. Released; explicit stop awaiting root.
