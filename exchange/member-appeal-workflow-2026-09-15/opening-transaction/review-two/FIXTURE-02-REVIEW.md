# Independent sequence-fixture correction and rerun readiness

**Approve the narrow fixture correction and root's one prospective `dbtest02` run on owned worker4340/127.0.0.1:9841.** The first run remains a failure. The omitted implicit sequence privilege escaped my earlier fixture-readiness review; that review and every original input/output remain preserved. This successor does not change implementation, schema or assertions, and does not establish a passing candidate verdict. No runtime was executed by this reviewer.

Read the complete414-line failed transcript, parent/child results, exact fixture diff, successor README/bindings/patch, full historical0096 and0116, and exact successor runner/manifest deltas. All18 ERROR records terminate at candidate line240's staging INSERT with `InsufficientPrivilege: permission denied for sequence event_staging_staging_seq_seq`. They include subtests, not18 distinct methods. All five FAIL records are consistent with that omission:

- The four linked-target subcases all fail, leaving the subsequent expected four units at zero.
- The downstream staging-wait test receives the sequence error after its observed wait, before reaching the required final401.
- Three write-fault subcases receive42501 before their intended23514 CHECK rejection: staging, responsibility and association.

Only two top-level methods passed: current identity/target refusal and owned-transaction refusal. The suite ran16 methods, zero skips, in6.480 seconds; the parent records23.850970958010294 seconds and child exit1. No further implementation defect is established by these blocked assertions, and unexercised behavior remains unestablished.

Historical0096 adds `staging_seq bigserial NOT NULL`, whose implicit default requires `nextval` on the named sequence. Historical0116 grants sequence privileges to `spine_app`; the independent NOINHERIT fictional role receives none through that grant. Table INSERT alone is insufficient. The sole SQL addition is USAGE on this exact sequence, plus one comment. It permits the existing default rather than supplying sequence values or bypassing it. No SELECT/UPDATE sequence privilege, broad sequence grant, role inheritance or schema change is added. This is the minimum privilege class for that default; it is not a production privilege plan.

| Exact artifact | SHA-256 |
| --- | --- |
| Original `tests/fixture.sql` | `7db0db5651badbb4549927807e7298b626035d7a27a90cb974a8cbdf93b92851` |
| `tests02/fixture.sql` | `877463f9fdcaaa65724f1fafdc5e505d14978e71b2baa4fec72c0a614514842f` |
| `tests02/BINDINGS.json` | `fd4be8240b7f10fac0435ff4f71837d486d2f8b20cf944dd3e58512ff33f6099` |
| `run_db02.py` | `4fce09020c3a7c33ee9f9cbe4505738905adf9f042c7f4075a9a57824ad70773` |
| `DB-BOUND-FILES-02.json` | `396271c3465ab1e58c6cd5fd27aec975145d768106eb73cbeb06a85d907591c3` |
| `dbtest01/results.json` | `979742822d963d7b2de14a6d5fc03394870ba7c434a84053a116ab66167d21bf` |
| `dbtest01/child-results.json` | `e19305bc3610830056041dda7014c6cc8a4cbcc81cb94643abed9dd0cc39df39` |
| `dbtest01/tests.txt` | `87ff7633e3824814c7496875385c479641ac855858f787a510d7c2bdd7a6edfc` |

Both145-file manifests match their current inputs; the failed run records all130 SQL paths in exact order and all12 exact imports, clean complete drift checks, child reaping, worker absence and removed scratch. I separately observed scratch absent and terminal empty; worker absence is the reviewed instrument's record, not a separate Docker inspection. Root's consumed exec10542/exit1 is orchestration provenance. The successor manifest replaces only the fixture path/hash and final SQL path. All12 imports, first129 SQL files and16 test methods are unchanged. The runner changes only its manifest filename at two sites and bound digest; owned disposal and limits are identical.

All13 correction-packet artifact hashes match. One nonblocking documentation correction: its binding record spells `dbtest01/RESULTS.json`; the actual runner-created filename is lowercase `results.json`, as cited above. This case-insensitive host resolves both, but portable references must use the actual spelling. The runtime manifest is unaffected.

The original candidate remains `8f777e67…`, schema `ac1cf5cf…`, and tests `642f0f8e…`; their full digests remain in the prior source/readiness reports and both bound manifests. New success still requires the unchanged complete suite, zero failures/errors/skips, stable inputs and owned cleanup. Private structural persistence alone does not qualify protected references, public acceptance, burst handling, human routing, proof sealing, activation or landing.
