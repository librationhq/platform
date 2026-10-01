# QG-1 partial red evidence — independent root byte check

Clock: 2026-10-01 15:14:14 UTC, read through the clock tool before this record. T0, off-cliff records-only verification. No product implementation or completed witness acceptance is declared.

## Sources and measured failures

Candidate W: `/Users/deepankerseth/.codex/worktrees/qg1-session-guard/Libration AI Platform`, branch `codex/qg1-session-guard-20261001`, original base `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. W is still being edited by the separate witness maker. The files below are in W/exchange/qg1-witness-2026-10-01. Root read their JSON and failure output directly; these are not inferred from a worker summary.

| evidence | bytes | SHA256 | observed result |
|---|---:|---|---|
| W1-first.json | 1700 | c472731b79790f1513423a994e57b9614bb76392862471f238ffae27d11b1049 | JourneyOne reaches an actual fictional card and its anonymous notices read returns 200, expected 401; one assertion failure, no test error; wall 18.085 s, cleanup exit 0 |
| W3-matrix.json | 34434 | 165b244ed099158036199da8518782557dc0650d541f1542f4bd9b8104563feb | One session-matrix test reaches 36 failed subtests across four protected routes and nine credential/context cases; wall 16.873 s, cleanup exit 0 |
| W6-census.json | 18136 | c1b69b0b2a0cab19e913944a2663c949454ddb18b97be520daff3c0a5af064a5 | 20 tests: ten assertion failures, ten passes, no errors; wall 0.829 s, cleanup exit 0 |

W3's notice calls use an unknown card and return 404 instead of the required flat 401. That measures authorization ordering, not notice-content disclosure. W1 supplies the existing-card disclosure counterexample. The other W3 routes return 200. The nine cases are absent, malformed, invalid signature, expired, foreign tenant, missing seat, disabled seat, caller-supplied query identity and removed browser session.

W6 fails route totality, repeated shared mounts in either order, nested and guarded shared mounts, duplicate route occurrences, two explicit cycle refusals, bounded enumeration and depth refusal. Its ten passes retain incumbent controls. Root compared the AST source segment of `_resolved` to HEAD; it remains identical (segment SHA256 e70d0668a7b3f7a855323b661b9faff67b3b12a72771396c1767d67454de587a). Thus the witness maker has not made the route walker it tests.

W1-first did not record the exact tested source hashes. Do not retroactively attach current hashes to that run. W3 and W6 carry per-file source hashes, including different stages of the witness source; they are not a complete final nine-file candidate attestation. The final candidate and remaining runs must name their exact bytes. No green product, full oracle, stranger clone, bound-manifest acceptance or landing is claimed.

## Scope and preserved assertions

Root inspected the six ancillary Python diffs (test_api, test_console_ledger, test_console_notices, test_full_loop_rehearsal and Journeys One/Three). Added login/refusal controls preserve their existing content, schema and reporter-shielding assertions. The old anonymous console-data expectations in JourneyOne are replaced under ruling 213; its four data routes leave SESSIONLESS and its public disclosure sets become empty. JourneyThree adds anonymous refusal then authenticates before existing content assertions. No product path is modified. The nine modified paths match the witness brief at this observation; this is a live worktree observation, not final acceptance.

## Private rail evidence ceiling

Root read main's `useSeat` and `ConsoleShell`. ConsoleShell owns its session state internally; there is no production refresh/logout control after sign-in. An outer test-controlled SessionRead around the whole shell would unmount the entire shell, and therefore would not by itself prove that the private ThisSeat wrapper responds to an internally observed context change.

The witness maker has been directed to retain actual-router loading/out/error checks, direct SessionRead retirement controls on reachable production components, equal-identity/delayed-response/disposal controls where reachable, and a separate verified composition claim. It must name what each mutant actually tests and disclose the private-rail reach limit. No product export, mock React state or invented refresh seam is authorized to hide the gap. The independent checker must judge the final evidence. This is an engineering evidence limit, not a founder decision or an amendment of the promised behavior.

## Unfinished

UI controls, final candidate hashes/commit, remaining targeted runs, independent witness acceptance, a distinct product maker, ordinary/bypass/design/landing doors, bound-file act 1 and green CI remain owed. The prepared product-maker brief is conditional and has not been activated.
