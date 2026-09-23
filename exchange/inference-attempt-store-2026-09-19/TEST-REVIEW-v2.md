# Independent corrected attempt-store regression review

2026-09-19. Reviewer `/root/qualification_store_source_review`. T0/off-cliff,
source-only review. I authored none of the tests, fixture or implementation.
No target import, execution, SQL, Docker, provider/network or Git action occurred.

**Approved for the separately reviewed finite eight-method rehearsal at the
corrected composition below. No material test defect found.** This supersedes
the test-selection approval in `TEST-REVIEW.md`
(`4873b3949d75d98806fe5e7a1a22574e5fea7589841858f00dc50fcc854df4f3`),
which remains unchanged historical evidence. The separate source refusal of
schema-v2 remains preserved; this report does not approve executing it.

| Artifact | SHA-256 |
| --- | --- |
| `tests/test_attempt_store_v2.py` | `f52915eed7acfe66b93e732d379305931d235129a6acd12ae23a9e100f10aefa` |
| `tests/PREPARATION-v2.json` | `207d3bbec1ca73a340bfac941a986e4be851e2c5c456d9faf799f820a2f84830` |
| `tests/BINDINGS-v2.json` | `333aec406cbe692de56f2c8a9cbcb5513e714eccb535083f0fef53a434347c8b` |
| Unchanged fixture | `e66da03c7c92cce2046d036732038653708a5f7dbb5420b5516e01c78e895ed8` |
| `schema-v3.sql` | `234698d9d0f25a33a5296d10198d1c84c02c68017b08d7aea17d768a5a8d5315` |
| `helper-v2.py` | `d15602b3d3c18e2777549055fd9451858db8598d051ef0df3a87d1eceead07c3` |
| `tests/deadline-controls-v2.patch` | `37f4826b7aaad3985ca0fff186ec5c15b15c21f624e7192fc0721b2bb9f1e1ed` |
| `tests/CORRECTION-v2.md` | `a9d4b43b712a927f7feb3aebfa072359701937d7bec3f0ba297726b2e279cd24` |

Read the complete test and source deltas against the previously fully read
subjects, the correction rationale and independent `SOURCE-REVIEW-v3.md`
(`5fc72b71d26a224982d1535bab840baf0c4da27a7a48b1b3ec2bee19236a51d0`).
The test patch is exact using its packet-relative filenames. Independent AST
comparison confirms seven unchanged test methods, every prior helper unchanged,
and the eighth original method's entire body preserved before one appended call
to the new helper. No prior threshold, withdrawal, fault, ordinary-role,
replacement or actual 120-second lease assertion is removed or weakened.

Final preparation/bindings contain 209 structured reference occurrences over 190
paths; all hashes and declared lengths match. Eight exact method IDs, 26 whole
modules, four empty packages, 139 SQL inputs and port 9876 remain. Only the helper
and test module change in the import inventory; only index 137 changes in the SQL
sequence, selecting schema-v3. The resulting inventory digests are
`d8aabfeccda8544dbc9f4864f80346a2066c8f156769076214d45fa2d40d9257`
for modules and `31e45230c221e675670390556e66bf0692f42959311e9e8eb0cca2d441832eaf`
for ordered SQL. The predecessor 135-input basis and qualification schema/fixture
remain exact. No target or product-clock replacement is introduced.

The new helper operates on the otherwise unused moonshot window after every
original anthropic-floor assertion has completed. It retains the complete
anthropic snapshot and requires it unchanged at the end. This prevents added
negative controls from moving the original breaker threshold or making its
existing four-sample witness pass for a different reason.

Both `first_progress` and `hard_timeout` with actual attempt/call admission but
declared `transport_started=False` are settled through the real helper and SQL.
Their usage is explicitly unknown, with no request/terminal/refusal observation.
Each must retain exact facts in its terminal row, append no sample, preserve
the existing window/open time, clear its own acquired probe, and reconcile the
same terminal ID without any further state change. These are fictional closed
observations with stated latencies; they do not execute a transport deadline.

The positive discriminators then set transport entry true but request writing
false. Both deadline causes and `socket_error` must still append one false sample
and clear the owned probe. A blanket removal of all deadline or connection
failures from health would fail these assertions. The original separate
replacement schedule still verifies that a historical release or genuine delayed
sample does not clear or renew a successor tuple. This review does not describe
every possible cross-product of the new no-sample cases and replacement schedules
as individually executed.

Mirrored Python and direct SQL negative controls reject claimed remote outcomes
or refusal facts without transport entry. Direct SQL uses a real admitted,
unsettled probe; the exact validator message, absent terminal row and unchanged
health are required. A valid local-deadline settlement then succeeds, separating
fact validation from an incidental missing identity/permission failure. The
completed/declined cases also violate existing terminal consistency and are
honestly described as robustness checks, not unique discriminators of the new
guard; truncated, invalid-output, transport/refusal and deadline-plus-refusal
cases exercise the new boundary directly.

The v3 source changes only the mirrored consistency guard and sampling predicate.
The tests meaningfully distinguish the reported defect while preserving actual
ownership, retries, rollback, withdrawal and live-probe coverage. The independent
source review and this test review still require the exact finite launcher,
actual execution and a saved-outcome audit before any behavioral claim.

All prior scope limits remain: fictional unverified qualification and explicit
trusted-runner facts; no production issuer, actual provider observation producer,
before-wire/current-source authority, accepted attempt/run association, late
safety consumer, coherent legacy-worker deployment, activation, landing or whole
platform qualification. This report grants no runtime pass. Corrected test review
closed; proceed only with the separately assigned launcher readiness review.
