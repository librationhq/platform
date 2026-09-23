# Independent Holds–Freeze composition review ONE — 2026-09-15

**APPROVED for the exact bounded composition.** No material composition defect found. This is T0/off-cliff exchange evidence, not a repeat approval of the whole parent, a door identity, enactment or landing.

I authored neither `compose.py`, the joined runtime, nor the six selected test changes. I previously reviewed the two component deltas; those reports remain component evidence. This review independently verifies their joining and adds cross-family probes. No current composition peer verdict was read, and root's four-method run is not counted as my evidence.

## Bound subject and composition

| Artifact | SHA-256 |
| --- | --- |
| Source manifest | `a67da42b052d708127f7b3b6846604b81248b11411f7042677561179e5a17ef8` |
| Seven-target patch | `b3d88b264522b0c6f679f81767be9c4106723233d977697762678f216139bf9c` |
| Joined console_api.py | `b733426a9eaea35ed52779df92c6550e50afdb47c110dd32f0782b0a6c74419b` |
| compose.py | `778e335a3530d954e322dd48616cf9c3d0b38446c1ed6f4cce9518b1c523e90e` |
| README | `425e3c9fe5083f93b03f887a76b64ba1a70e682038101e3b93db767781b4406f` |
| Root evidence manifest | `ef43aa526291a457c26f65f9dbe99e41f2254e33adab2d3418c5bd7c2510577d` |

The named common61 (`b72e9e4e…7df11`), Holds v2 (`0a9708b8…dc054`) and Freeze (`44ee8322…34361b`) source maps verify. Independent byte reconstruction establishes that substituting only `_holds_review_or_act` reproduces the complete approved Holds API; substituting only `_move_switch` reproduces the complete approved Freeze API. Applying both substitutions in either order reproduces the joined API exactly. The six disjoint test entries are identical to the respective approved component entries; the remaining56 sources are identical to common61. No third runtime change or overlapping test edit is present.

The seven-target patch independently reconstructs from the common61 sources with zero fuzz/offset, including both newly added test modules. All63 selected sources verify,60 Python files compile, and ordinary loading across the six named modules finds86 distinct defined methods. This is discovery, not execution of the53+33 component matrices. `source-check.json` retains the exact paths, digests, inventory and reconstruction result. I inspected the composition script rather than executing its writer against the frozen packet.

## Independent actual PostgreSQL evidence

**2/2 independent methods passed**, zero failures/errors;17.826s including cleanup. They exercise four cross-family sequences using a one-slot application-role pool, with owned tenant context asserted at entry to both real review helpers:

- For each of audience discharge, notice resolution and stale-task resolution, first prepare Holds and Freeze. A deferred Freeze trigger raises actual `P0001/composition_freeze_deferred` after the route body completes. Freeze returns409 and preserves the full prior switch/episode state. While that fault remains installed, the Holds act succeeds with its own reviewed reason and no freeze episode. After removing the fault, the original Freeze review succeeds, and a fresh lift succeeds. Exactly the two successful switch acts create episodes.
- A deferred `XX000/composition_holds_deferred` during notice resolution returns500 after the route body completes. Notice, queued delivery and staging changes roll back. While that fault remains installed, Freeze and Lift both succeed. After removing it, the original Holds review succeeds, withdraws the queued row and creates exactly its two staging events, without another freeze episode.

Thus a failed unit does not leave an unusable owner, partial business result or reason contamination for the other family in these measured paths. Each method uses one physical `spine_app` backend (NOSUPERUSER/NOBYPASSRLS) across both families. Return is idle with empty tenant, owner, freeze-actor and freeze-reason settings. These are two sequential-request/client-pool scenarios, not a proof of every simultaneous cross-family lock schedule or a server transaction-pooler.

Runtime: Python3.12.14, historical127 fictional migrations, cached image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Worker4318/loopback9819 passed absence/port/image preflight; no pull;1GiB/2CPU/256PIDs. Only the owned fixture was created and removed with volumes after matching label `holds-freeze-integration-review-one-20260915-4318`. Final worker absence passed. All287 bound runtime inputs remained unchanged. Fault triggers existed only in this disposable fixture.

## Scope and evidence

No new runtime strings, authority or schema change is introduced by joining the two exact functions. Existing component exception mappings remain different and intact: the measured Freeze P0001 is409, while the measured Holds XX000 is500. No new D10 consequence classification or enactment follows from this composition. Quarantine, restore-reach and overflow-classification successors were not added.

This does not qualify current migration/P0 composition, strict wire/event behavior, an actual server pooler, complete role/zone/purpose authority, untimed R6 UI, real campuses/providers, the full oracle/platform or landing. No product/canon/Git/protected/parked/privilege/activation action occurred. Component limitations and prior refusal history remain intact.

Independent artifacts: `source-check.json` SHA `7a651cf556808cd95047943b60b18ff25e7200037b381a04fa5ec4011411cbcd`; `probes.py` SHA `29c28c0aee545a511978aa902d966efb138b255594722f8649c09c97d98c2e69`; `pg01/results.json` SHA `56f0432a9bae3ec44f75549015bdd96c58a0631dffc52efee33da135b2bacd08`; `pg01/tests.txt` SHA `ae84c994b07585726636d080da67555a12b4dc9c2661b37466a87deb02fa19dd`. `report-manifest.json` binds the complete owned evidence. The bounded review stops here for root's adjudication.
