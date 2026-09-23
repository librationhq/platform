# Independent ordered-observer test preparation review

2026-09-23. Reviewer `/root/ordered_observer_review`, independent of the source and test authors. T0/off-cliff, report-only review of prospective T2 fictional qualification. No target module import, test, SQL, socket, Docker, provider call, Git mutation or parked-package action was performed by this reviewer.

**Approved as an exact test preparation for the bounded ordered-observer qualification described here, subject to separate instrument review and execution authority. No runtime pass or landing approval is established.** The tests exercise the intended concrete paths and preserve the prior obligations. This verdict covers the exact bytes below; it does not establish that they execute successfully.

## Frozen basis and independent checks

| Artifact | SHA-256 |
| --- | --- |
| `PREPARATION.json` | `fd961c324f803a2a7fe09b9160b52afdee19a7fc141d8cbb50c63b873265d174` |
| `BINDINGS.json` | `cd49a7f6a19b6836c6fe223fbdf33a9f97601cc77ee422395d09a09811cffcfe` |
| `test_ordered.py` | `98e62101cd4277a29b1b7145e5cac1450e828904e05ad3f722cf92845608183d` |
| `test_effective_compat.py` | `513890fec4b0af3f2dc3c91f305648919d22d578701dd8228367a7d4e51547b8` |
| `wire_fixture.py` | `f4570e82166cebc2756167daf32ea32cd49d31058c664f1cc2ec6fdc3603b983` |
| `legacy-bootstrap.sql` | `4bdfa2bb5741087c910f9bb92d224bb37171d142fe7262454c98bda875ccba97` |
| `fixture.sql` | `04f505123e56c336c8a089a556c6875bdd1c0dad4943c436f82c97e28ac57af7` |
| `README.md` | `70b534e24acf22d15cd30759ca8f94a516f400437184e4ddd1fd80b1dea9b0fc` |
| `OBLIGATIONS.json` | `09e974c0075d36e940b498cdb98a163d9dd5df2b429342e6480a68e438cacef0` |

The selected source is ordered `BINDINGS-v2.json`, SHA `7488164740ca6f16b78cf1d85aef7d9c341aa0f683bf870f18d511cda486adb7`, reviewed in `SOURCE-REVIEW-v2.md`, SHA `9ee70bbbbdb2c18324f5e86f04f6cfd400cd968aa43cc971668086e355228146`. The original source report and superseded numeric-read refusal remain preserved.

I read the full new suite, compatibility changes, whole relay and bootstrap, fixture grants, README and obligation map. I independently used isolated standard-library AST/hash inspection to verify 303 structured reference occurrences covering 261 distinct paths, with zero byte/hash mismatches. Both unified patches exactly reconstruct their declared predecessor-to-successor differences.

The selection contains 48 whole module aliases and four actual empty initializers. Its 12 replacements and three additions exactly match `selection_delta`; no old alias is silently dropped. Every selected ordered product source and declared unchanged product dependency matches its source binding. The module inventory digest independently reproduces `002a562a3db08c1fc3414debc95f566b181add1abaa7b40518c7f0e433a64041`.

All 149 predecessor SQL inputs remain byte-identical and in their original order, followed by the pre-upgrade bootstrap, ordered schema and two-function fixture grant. The 152-entry digest independently reproduces `c13fa2d28872232f0175861c41ea09d42d24c48ae180e681b484d3f0de31ec47`. This is a selection check, not PostgreSQL execution evidence.

All 29 original IDs remain in the original order, followed by eight new IDs; all 37 are unique and resolve to explicit methods in the selected class sources. I independently checked every AST-preservation claim in `OBLIGATIONS.json`: the original 22 test modules are unchanged, six effective method bodies are unchanged, and the seventh has exactly the disclosed compatibility edits. Helper changes are material and explicitly accounted for; unchanged method bodies alone would not prove unchanged behavior. The manifest's 206 absolute selected `from` symbols resolve, as do two additional relative imports in `runs.py` that my traversal resolves separately. No source extraction or target import was used for this audit.

## What the tests establish if they pass

The original accounting, policy precision, permission, history, atomicity, concurrency and lost-acknowledgment assertions remain. Five effective-spend cases deliberately create unsequenced v1 value fixtures by causing a real attempted dispatch's terminal INSERT to roll back, then using the ordinary old SQL entry. They do not rewrite a committed v2 row. Their cursor removal is explicit, including unchanged facts; those fixtures make no same-observer producer claim. The two numeric price cases still exercise ordinary real v2 dispatch. The retained terminal missing-input/no-call cases exercise optional-null metering through the new reader.

The separate bootstrap is an actual installation-order witness: it invokes predecessor entries before the ordered schema is installed. I independently recomputed its embedded manifest commitment, and checked the five explicit transactions each carry the tenant, local nonce and admission declaration; the tenant fence exists before first admission. Issuer/runner transitions are outside transactions. No trigger, constraint or history guard is disabled. Its identity, qualification envelope, metadata and wire facts are declared synthetic SQL inputs, not a capture or remote-attestation claim.

The bootstrap saves both JSONB values and exact JSONB text. Tests compare original columns before and after upgrade/read/retry/projection, stripping only newly added columns from comparisons and checking their version semantics separately. Exact Python integer/type assertions discriminate the int64 decimal-read defect; text comparisons prevent a rounded driver value or numeric JSONB equality from masking a representation rewrite. Withdrawal occurs before historical read/retry/nonpositive projection. The v2 numeric control uses real wire facts and a declared INSERT fault before ordinary SQL admits numerically equal decimal metadata. Invalid metadata and observer/settlement representations are separately challenged.

The timing tests hold actual selected `_Flight` publication boundaries with a scoped profile. They do not replace the clock, observer, output, owner, product callable or progress callback. Each hold is outside the flight terminal-selection lock, and the actual watchdog selects its decision. The final facts/cursor are checked for identity with the actual final publication, while the immutable terminal retains its selected prefix. JSON comparisons normalize the expected serialization only; object-identity checks remain separate.

The six-second experiments exercise actual liveness expiry. The hard-timeout experiment publishes seven real OpenAI-compatible content frames at approximately 4/8/12/16/20/24/28 seconds, then pauses final usage publication until the actual thirty-second hard expiry. Each content frame traverses the real progress predicate; the watchdog is not told to progress by the test. Prefix frame 9 and later incoming-field frame 10 discriminate whole-prefix ordering, retained last-valid flags and a legitimate lower cumulative count. These are controlled publication schedules over actual HTTP frames, not naturally slow-network claims.

The parser-delay test crosses the hard deadline after the actual final wire publication and requires timeout. The separate settle-entry delay crosses the same deadline after timely parse/output ownership, then performs real SQL and usable-result acceptance while retaining the original success and latency. It explicitly does not claim a natural thirty-second database wait. Original settlement and new ordered-observation lost-acknowledgment cases provide the real database transport evidence.

Post-wire process-control cases inject and rethrow the same `SystemExit` at actual parser/output-ownership entries. Both a real refusal and a real provider `rate_limit_error` retain their negative outcome/error; the latter discriminates the previously flawed blanket conversion to `local_failure`. Actual facts survive and no second observation or health sample is invented.

Ordinary ordered SQL controls include changed incoming and newly present outgoing positions inside the old whole prefix, missing/regressing positions, changed counts at equal positions, wrong request/terminal identities, malformed/fractional representations and cross-format use. A valid control then persists, exact retry remains single, changed retry and second final identities refuse. The earlier v1 tests retain their separate unsequenced conflict semantics.

For actual lost late-COMMIT acknowledgment, the profile copies the coordinator's fixed UUID tuple at the concrete `persist_observation` call before any SQL. The relay then checks the actual eight-parameter Bind and drops only a real server `CommandComplete COMMIT` plus idle `ReadyForQuery`. Fresh read and retry use the same UUID and unchanged row, with no additional POST or health sample. The relay retains the original 13/7 and new 14/8 parameter paths, existing exact accepted-result binding, numeric loopback ports and bounded socket/thread cleanup.

## Corrections made before this freeze

Review caught representation-only list/tuple assertion mismatches, the missing newly-present outgoing cursor negative, insufficient negative-error interruption coverage, missing exact text preimages, and the missing timely-owned/delayed-settlement discriminator. The author corrected those in this first frozen preparation. The author also corrected stale helper/parameter names before freezing.

My initial assertion that one early progress frame switches the watchdog to hard-only timeout was wrong. Root inspected the actual `_deadline_locked` implementation: the live deadline is `last_progress + 6`, bounded by `started + 30`. I re-read that source and withdrew my claim. The final test's periodic real progress schedule exercises the actual rule; it does not alter the product to fit our earlier assumption. The checked sleep loops now sample one remaining duration and stop before it is nonpositive.

## Boundaries and remaining evidence

The measured predecessor test duration is cited by its preserved independent outcome. The new preparation estimates roughly 228 seconds before added setup/SQL overhead; that is not a runtime measurement. The proposed 300-second child and 420-second parent instrument allowance preserves product 6/30-second settings, the 45-second fixture peer bound and all cleanup rules. I independently checked the parent successor's exact two-literal delta; the complete launcher still requires its own readiness review.

All eleven original forbidden code identities and network/runtime boundaries remain in the preparation. The legacy pipeline is still loaded as part of inherited test support, while its prohibited execution paths remain guarded; it is not restored as a dependency of the reviewed ordered product closure. Actual runtime import origins, trace/audit/native enforcement, exact SQL application, all 37 test outcomes, cleanup and independent outcome audit remain required.

A separate inherited defect was confirmed during this review: the selected acceptance helper's `_same_history` still compares default-driver JSONB values against integer projections for an ordinary-SQL usable-result row with integral decimal int64 metering. Such an exact usable-result retry can refuse after float rounding. This packet does not test or cure that distinct positive-result-history case; root and the maker have the finding for a separate bounded correction. The terminal/late decimal tests here exercise the newly reviewed terminal reader and nonpositive projection. This approval must not be cited as establishing general decimal-history compatibility for the acceptance helper.

No complete-worker, production model/version, Q5 event/shared-queue safety delivery, responsible-human recovery, activation, platform-completion or landing claim follows from this preparation. No unresolved blocker was found for executing this exact bounded suite once its instrument and authority are ready.

## Superseding finding — original preparation approval withdrawn

2026-09-23, before any execution. The test author subsequently found a concrete bootstrap collision that this review missed: the original bootstrap repeats `(step='u1', rank=0, authority='FOUNDER_RATIFIED', ratified_at='2199-01-01')`, already installed by the selected effective-spend legacy bootstrap. Migration 0105's `one_route_per_step_and_rank_per_authority` constraint forbids that duplicate. The original 152-unit recipe therefore fails before creating its new historical fixture. The approval above is withdrawn for `PREPARATION.json` / `BINDINGS.json`; it must not enable execution. This preserved report before this append had SHA-256 `5941b3fde910ca5f624baba49261c1cdcef2d7f1556510b8b69663371606f3ff`.

The original source and test code remain unchanged. A separate `TEST-REVIEW-v2.md` reviews the preserved one-literal bootstrap successor and its new selection. That separate verdict does not retroactively approve this original recipe. No original or corrected SQL has been executed by this reviewer.
