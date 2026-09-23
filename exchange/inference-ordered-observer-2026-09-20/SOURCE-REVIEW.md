# Independent ordered-observer source review

2026-09-23. Reviewer: `ordered_observer_review`, author of none of the candidate product, predecessor product, schemas, or tests reviewed here. Report-only T0/off-cliff source inspection of a prospective T2 fictional U1 implementation. I read the goal objective, Card and task boundaries; no canon, Git, parked campaign package, service, database or target module was changed or executed by this review.

**No unresolved material source defect found in this frozen candidate.** It is suitable for independent test preparation and bounded qualification. This verdict is not a runtime pass, provider qualification, full-worker acceptance, Q5 safety-consumer acceptance, landing approval or platform completion.

The source contract is the founder-adopted Q5 amendment, particularly clauses 8–12, with the packet's explicit fictional, synchronous U1 boundary. The existing meter remains immutable; later actual facts must supplement it without a second call, settlement, health sample or usable late answer. The complete platform obligations remain broader than this packet.

## Exact basis

`BINDINGS.json`: `9b849e50d206bc9af5aa2eee8106c4504984ce181eb9862f2c5745d51d7974b6`.

`STATIC-VALIDATION.json`: `f536c7fcff72bdf2779651ec9d96156798e85ad56c35886350cfaf266fa46aaa`.

| Whole candidate | SHA-256 |
|---|---|
| `candidate01/client.py` | `877631f03078adc6003b0558ef19737519ca56da76a8eaac23067a6fb3eb5897` |
| `candidate01/composition.py` | `943d3f0498a9308895ad9d9a591e03bc3de8a1c808fe1d8f25c01da359a6cc07` |
| `candidate01/completion.py` | `a00ba8765112bed99a96edc09760838196c7ee418f7f69471f49656ab4ff86ad` |
| `candidate01/metering.py` | `ea751decf30530252ae39a090b796cd11a8f6c74f601ab6db304f17219f9f2de` |
| `candidate01/helper.py` | `fe833b2d6a49c991573937596838d2fcf03c4c4f206b0c158e675a88aea8da11` |
| `candidate01/observations.py` | `588d849bc9fdd0fdecb08b1ee67c2777c3337d041ebabc33f3426f1c40a34028` |
| `candidate01/spend.py` | `69db2309cc23f4795a7cb616f527083dfe97393a4ebd9dbab522b77b4fc10889` |
| `candidate01/attempts.py` | `fae6efd857595e767730c50186161da89a005c4605ced8155b4a22614673e0d6` |
| `candidate01/protocol.py` | `57bb74d7028d15a0db53ac1a7e8addfdda50cb73408c74678c807734060a8281` |
| `candidate01/schema.sql` | `7f21e029998367e62474dc41fb5a5b42ee1b3f1f682f77bc8790ab2cbfba8402` |

I read all nine whole Python candidates and the complete schema, the unchanged actual provider, relevant predecessor validators/terminal/health operations, and the final README/interface. Isolated standard-library AST, JSON and hash inspection independently checked 97 structured reference occurrences across 58 distinct paths, with no hash, declared-size or conflicting-reference errors. All nine published Python patches exactly reproduce their declared predecessor-to-candidate differences.

The static import traversal resolves 117 repository import edges across 25 nonempty product modules and four actual empty package initializers. It matches the maker's edge set and external import names, including nested and relative imports. No edge in that product closure imports the legacy pipeline. This is source closure evidence, not evidence of executed import origins or native-library qualification.

I independently verified exact AST identity, declared source lines and source-span hashes for the five relocations: `_MAX_OWNED_OUTPUT_BYTES`, `_own_output`, `BREAKER`, `ROUNDS`, and `STEPS_WITHOUT_AN_INPUT`. The whole attempt helper differs from its predecessor only in the protocol import. The new path therefore avoids importing a complete legacy collector merely to borrow constants or ownership serialization. Future worker integration must use these same homes and remove duplicate active assignments; that integration has not occurred here.

## Findings resolved before this freeze

1. **Final observation time was sampled after parsing/serialization.** That conflated observation and completion and could date actual wire facts later than they were published. The actual `stream_call` now publishes the same immutable final object after its bounded cleanup and before returning to provider assembly. The flight samples monotonic and wall clocks at that publication. Composition checks object identity and retains those times separately from output-ownership `done_at`, watchdog selection and database attribution. Successful return, handled failure and client process-control paths preserve the merged cleanup facts. The provider's unchanged assembly retains the same observation object.

2. **A field cursor could advance within a whole prefix already published.** Comparing only with the prior field's position admitted a newly present/changed field at an already-covered frame. Both live prefix validation and SQL ordering now require any new or changed accepted field position to exceed the previous complete frame count. Equal positions require equal values; positions cannot disappear/regress. A genuinely later accepted value may decrease, matching the existing cumulative observer rather than inventing a monotonic-value policy.

3. **SQL integral decimals and Python strict integers disagreed.** Format 2 facts and cursors now require integer JSON representation, preserving the original format-1 validator and its exact retry semantics. Historical late reads request `facts::text`, parse decimals without an intermediate binary float and convert only finite, bounded integral values. The typed facts validator then applies its field-specific bounds. This addresses admitted `1.0` and int64-scale decimal representations without rewriting historical rows. Actual driver evidence is still owed.

4. **The timestamp cure exposed a post-wire process-control loss.** After the client returned, an interruption during assembly/parsing used the unset client-control slot instead of the already-published final observation; object-identity validation then refused before settlement. Composition now preserves the actual published final object, falling back to the client's own control observation only when necessary. Interrupted positive output ownership becomes unusable local failure; already-negative outcome/error facts remain unchanged so their closed error vocabulary stays valid. The original control exception is rethrown after bounded settlement. No replacement observer or reconstructed wire data was introduced. This requires real post-wire and serialization-interruption qualification.

The maker also identified and cured a v1 helper compatibility gap: the new helper otherwise always selected the ordered terminal function. It now selects the old function only for an existing format-1 terminal and a snapshot carrying no ordered observation. The original locked exact ID/fact/meter comparison remains authoritative; an absent row takes the v2 path. A concurrent unexpected format change refuses rather than promoting history or replaying a call. Both SQL and helper-level historical retries need tests.

## Reviewed behavior and limits

The synchronous owner retains one `_Flight`, one actual `_Observer` and the existing watchdog. Prefixes publish only after processing a complete frame, including multiple usage locations. Missing, invalid and oversized later values preserve the last valid field and cursor while retaining their flags. The new optional cursor leaves the five-field `CallResult` unchanged and does not confer provider attestation or authority.

The watchdog holds its original clock lock when selecting expiry, freezes the flight prefix under the terminal lock, then performs the existing socket shutdown. No DB operation occurs in that notification; no transport worker, clock, POST or extended stream lifetime is added. Normal completion stops/joins the watchdog before provider parsing. Composition performs output ownership before the separate hard-deadline check. Subsequent database latency cannot turn a timely owned completion into a late one. An already-selected timeout supplies the original immutable terminal and cannot later become positive.

The selected timeout prefix and the final actual observation are compared by closed facts. Identical facts suppress a late row; additional refusal/failure/cleanup facts can warrant one without additional usage. The same final snapshot receives one observation UUID before persistence. Terminal COMMIT uncertainty retains the terminal and late identities; confirmed terminal followed by uncertain late COMMIT remains distinguishable. These are reconciliation inputs, not replay permission. A process crash can still lose unpersisted observations or IDs; no phase row or cursor proves otherwise.

The schema adds format metadata to the existing meter/observation tables without backfill or a second ledger. The terminal snapshot is stored with the sole original settlement/health transaction. Deferred checks link snapshot protocol, token/refusal/terminal/cleanup facts, identity projection and meter. The late entry checks original request/attempt/settlement/run linkage, retained fictional scope, actual admitted protocol, timeout outcome, cursor/whole-prefix ordering and additional facts. The partial unique index permits at most one format-2 final observation per attempt. Exact retries retain the same IDs and facts and do not resample health. Existing immutable-history, tenant RLS and no-truncate machinery remains. New functions revoke PUBLIC/spine_app execution; ordinary rehearsal grants must be explicitly bounded. Structural SQL checks are not evidence of remote provenance.

Version-1 terminal and observation entries preserve their old exact comparisons and prevent cross-format attachment. Existing history stays version 1. Format-2 late evidence does not rewrite the original outcome, accepted result, immutable estimate, health sample, first-terminal-transaction `logical_run_at` or pricing policy.

Spend removes an original reported field from the effective set only when the one validated same-observer record supplies a later accepted field cursor. Equal-position facts retain equal values; an unreported counterpart is supplemented independently. Unsequenced v1 disagreements remain unavailable. No-transport contradictions remain distinct from missing accounting. Current ratified rate selection, original UTC month, single-query snapshot, no-ceiling semantics and legacy/run exclusion rules are retained. The bound predecessor is the separately reviewed precision cure `spend-v2.py`, SHA `d19fb154cb5a88427b7444c75e86e20f09d7833fa3ce7c304a24923d708ec616`; the three exact decimal multiplications are retained. Its runtime qualification is not established by this source review.

## Evidence still required

The next step is independent tests, finite instrument review and actual loopback/PostgreSQL execution—not a landing. The essential discriminators are:

- A real buffered-frame/watchdog race using the actual observer, showing original timeout selection, true later field/refusal/cleanup evidence, identical-facts suppression, one POST and one terminal/health sample. Cover both protocols and per-field zero/missing/invalid/overflow behavior.
- Timely wire/parse/ownership followed by delayed settlement versus parsing/ownership beyond deadline; actual final-publication time must remain distinct. Exercise real control interruption after the client returns and during ownership, preserving prior negative facts and cleanup.
- Ordinary-role SQL negatives for wrong request/protocol/IDs, absent or regressing cursor, changed equal position, new/changed position within the old whole prefix, malformed/fractional v2 numerics, a second final identity, changed exact retry and cross-format attachment. Confirm minimal privileges and the deferred transaction boundaries through the actual driver.
- Pre-upgrade v1 records, exact SQL/helper retry, post-withdrawal historical reads, and lossless `1.0`/`9223372036854775807.0` reconciliation. No historical provenance backfill or new unsequenced creation through the new helper.
- Real terminal and late-observation COMMIT acknowledgment loss with exact-ID reconciliation and no second POST/sample. Preserve every immutable original and demonstrate original-month/pricing totals before and after projection and ordered field supplementation, including the precision regression.

The packet still lacks complete-worker integration/early visibility, accepted dependencies and U5 integration, the Q5 event and shared-queue refusal consumer, accountable-human delivery/retry, production model/version verification and purpose authority. Source approval of this packet does not discharge any of those obligations or the founder's reserved enactments, activation gates, unanswered choices or parked-package holds.

## Post-freeze correction — terminal numeric reconciliation still refuses

**This correction supersedes the no-unresolved-defect verdict above. The frozen candidate is REFUSED for qualification until this P1 defect is cured and independently reviewed.** The root's follow-up prompted examination of the complete terminal read path, beyond the late-observation reader. All candidate01 bytes and bindings above remain unchanged; this is new review evidence, not a rewritten approval.

The original settlement validator in `exchange/inference-attempt-store-2026-09-19/schema-v5.sql`, lines 355–360, already requires canonical integer text for tokens, latency and observation time. It rejects fractional representations before the strict `SettlementFacts` reader. No settlement-facts change is justified by this finding.

However, `terminal_meter_valid` in the bound terminal schema accepts bounded numerically integral JSON values, and `inference_identity_projection_valid` in `exchange/inference-stage-acceptance-2026-09-20/candidate02/schema.sql`, lines 115–118, does likewise. PostgreSQL JSONB numeric equality allows `1.0` to match `1`. Therefore the new v2 observer's strict integer representation and deferred equality checks do not prevent `identity_observation.identity_count=1.0`, or a meter reported count of `9223372036854775807.0` paired with the strict integer value in settlement/observer facts.

`candidate01/helper.py::_read` selects those JSONB columns through the driver's default decoded representation. `_convert` then constructs `IdentityProjection` from those values and serializes the already-decoded metering object. A numerically valid identity count of `1.0` fails the strict Python integer check. A decimal int64-scale meter value can become the binary float corresponding to `9223372036854775808` before serialization; historical reconciliation or nonpositive run projection consequently fails or receives an inaccurate value. The new late-observation text/Decimal reader does not protect this earlier terminal path. Both admitted v1 history and direct-SQL v2 rows are affected.

The narrow recommended cure is a preserved terminal-helper successor that reads identity/meter JSON as text, decodes numeric values losslessly and normalizes only finite, bounded integral fields before typed identity construction, metering storage and projection. Preserve original stored rows, exact numeric SQL retry semantics and strict settlement facts. If format-2 representation is additionally restricted, the restriction must cover the whole relevant terminal row, not only observer facts; it cannot retroactively strand v1 history. Independent tests must admit valid decimal-representation v1 history through actual SQL/driver paths, read/project it exactly, and cover the same v2 path or demonstrate its explicit rejection.

No candidate or database was executed during this follow-up. Source qualification remains refused pending the preserved cure and review; the earlier runtime obligations still stand.
