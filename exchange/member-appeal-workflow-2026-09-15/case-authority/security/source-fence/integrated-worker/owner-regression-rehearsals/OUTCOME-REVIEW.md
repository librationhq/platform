# Independent audit of the two actual owner regressions

T0/off-cliff, saved-evidence audit by `/root/retention_schedule_review`, maker of
none of the subjects, tests or launchers. No rerun, target import, SQL or Docker
action. Only this report was written.

**Both bounded regressions passed on the combined candidate03 selection:**
expiration 8/8 in 1.089 seconds and stale 6/6 in 1.096 seconds. Child exits were
zero; each result has zero failures, errors, skips, expected failures and
unexpected successes. I read both actual test transcripts and result records,
checked their output hashes, reconstructed their exact prepared module/schema
selections, and audited the saved command/inspection/cleanup evidence.

| Actual artifact | SHA256 |
| --- | --- |
| expiration/run01/parent-results.json | `dc9960db76056df830c914bf06e7fa8fee1d4d5010e9d6f9b86e6ecaee49a538` |
| expiration/run01/child-results.json | `3ad23e82ec11e019a93ae8cdd9d58a7d1576803f1bde68a15e86f5a248dff316` |
| expiration/run01/tests.txt | `fadd89b2e1a4da78c05843ba3cbf0635fd1c30fd6a7d35be6bb599888a5d7016` |
| stale/run01/parent-results.json | `82e8ee835991b8f05d4fb81e03f1b3aa350156254a4f075c7c25e51c1de6801e` |
| stale/run01/child-results.json | `94cc54eff18e34bd7d4b332fee551c1125e8db338b7ae5f9daf25b35454ed33d` |
| stale/run01/tests.txt | `5daa0ea793b104e8d9bb5e158be3ef878516ad20a13031ff436b5d5db91f4df5` |

Both child terminals are empty (SHA256
`e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`).
Parent/child elapsed times are 22.339/2.104 seconds for expiration and
20.093/2.095 for stale. These are the finite fixtures' durations, not production
capacity or latency claims.

Each applied exactly its reviewed 137 SQL files in order, with all 137 `psql`
commands successful. Each loaded the exact 61-module candidate03 composition,
its real test and the test-only owner boundary: 63 selected modules. All selected
origins match their actual file/hash bindings, including worker
`29c203d863fc3cc28551e314350aaf10c4e741549d6ffa5d52fad46f63cd668d`
and boundary `c5fa956a8bcd09cb279d0c3b7fec17b3773fbefaf9335362ea59f4fae40a2160`.
The eight/six discovered test IDs exactly match the frozen selections. I
independently rehashed all 404 observed runtime files in each result. Each
records 439 module origins and 12 packaged native images before/13 after,
including the actual Pydantic core. Actual `_ssl`, `_hashlib`, `ssl` and mock
stdlib origins match the reviewed inputs. No input/runtime/startup drift or
cache creation is recorded. Native enumeration retains the readiness report's
limited scope; this is not complete native-library or TLS qualification.

Saved ownership inspections identify expiration container
`e932eb11f2a60fba8ca6ad41b3f717646eb7535c425976e85edf86cdec258398`,
label `062afef8c215462c9b143fa2156c200f`, on `127.0.0.1:9853`; stale container
`aa9ef49e62670d65e09c68bc0eba4d13c3077296f2e8b65e24877cc3cd5ce683`,
label `adc6c9a7525c4db0929674b20d42ca47`, on `127.0.0.1:9854`.
The cached image, explicit loopback bindings, absence of host bind mounts and
resource limits agree with the admitted lifecycle. Both owned child processes
were reaped. Both exact IDs were removed with successful `rm -f -v`, followed
by successful empty name listings. No interruption or incomplete cleanup is
reported. Early `pg_isready` nonzero responses precede its successful readiness
response; they are not schema/test failures.

This evidence carries the reviewed fourteen contracts onto the new composition:
current-state expiration and stale-owner behavior, real late/deferred SQL
failures, durable prefixes, rollback and retry, source/row-lock ordering in
the selected schedules, duplicate prevention, connection closure and the
untouched strict assertions. Structural approval/assignment seeds remain
fictional fixtures. The preserved old narrower 8/6 runs remain separate evidence.

No publisher execution, all-writer ordering, stale enumeration freshness,
authenticated approval/assignment journey, human resolution, heartbeat,
provider delivery, ambiguous network commit, protected retention, checkpoint,
seal/proof, landing or complete-platform acceptance is established here.
