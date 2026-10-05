# ACT0 E-R2 host connection — source-only diagnosis

T1 apparatus analysis, off the execution and activation cliffs. D operated the failed attempt and now reports its source diagnosis; a different checker/root must qualify any repair. No import, connection, native probe, source change or retry occurred.

## Conclusion

**The helper admitted requested host publication without verifying effective publication, and its readiness used a different transport from the witness.** The retained container inspection has NetworkSettings.Ports equal to {"5432/tcp": []}. HostConfig.PortBindings nevertheless contains the requested selected loopback mapping. The helper checks only the latter.

Docker-exec pg_isready returned accepting connections on the container's Unix socket. All 128 migrations also used Docker exec psql. Their success is compatible with an unavailable host endpoint. The first host psycopg connection then failed in class setup; zero methods ran.

The internal network is the leading transport cause candidate: the actual network-create argv includes --internal, the captured network gateway is empty, and effective publication is empty. This report does not claim a measured Docker-engine rule or prove --internal is the exclusive cause. Effective host publication was absent at the retained inspection; no later host-publication or server-listening observation exists.

## Decisive source and evidence

| Source | Exact identity | Relevant lines |
|---|---|---|
| source/act0-tmpfs-cure-2026-10-05/packages/spine/tests/db_util.py | 28876 / bf2b795d58cc29e953b8a5e331ab0ffe41044052afc4bfe9e075d91bdd12d158 | 387–390: internal network and requested loopback publication; 400–416: inspection guard; 417–427: readiness, migrations, READY; 523–530: selected DSN |
| source/act0-owned-support-2026-10-04/act0_runner.py | 12935 / 99bcafeac32f10729a32707eba40a5070df7064db9eb31eead636d01304cc9dc | 133–154: exact config/source/provenance; 191–217: suite before final cleanup |
| witnesses/act0-first-source-2026-10-03/test_activation_enclosure.py | 25999 / 32163f196525d504b88169e639840daf8380332d3f7231242b5eb0d5d0f0fcd3 | 50–51: cleanup registered, then start; 53: selected DSN; 70: first host connection |

Paths above are relative to the prepared record. The current materialized sources and three contracts passed the unchanged postcheck. CONFIG is 1455 / 6b0c446615ad7b44fb427b5a9d6b77ee1e9c02d745444e12f2aed0c289d32332; SOURCE-MANIFEST is 20286 / 17f9f2b3d0f7753da4208a8e14f52beb72180305550a04a626d9b245dbdb8fa7; RUN is 1902 / be8a838fad6cd5f591f4b9c5081a1f5d62a75d712ea4a706592f06b1feda2d94.

The closed private task/RESULT.json is 1483464 / affe335c2c28d153a80d145096dbba076c26fec6bc4e6d2f4f53c77b3909ea60. Its container_verify stdout is 7883 / f31ea49148c3e92cead5534f7beb73181c90ef6f739aaa5a49e00c50bb459977. Inspection recorded Running=true, OOMKilled=false, requested PortBindings, empty effective Ports and one selected network. The ready request has no host argument and its stdout names the Unix socket. There are 128 successful migration operations, followed by acknowledged cleanup; none proves host TCP listening.

The complete retained stderr is 1167 / 73e1f9e227901fedf527633457b948907ff51c38d8ebb5f7a7ed4c4af942dd92. The setup trace blob is 809 / a04481ba2ec26b00490e0646be7b9123eaeb04e10f9d05d18542c682f18d1377. They identify psycopg OperationalError, Connection refused at witness line 70. Original handle 40615 reached native exit 1 and was reaped. No method or verifier call ran.

## Alternatives and limits

- There is no recorded owned removal before the setup connection. The helper returns READY after migrations; the witness registers cleanup before starting, and the runner's stop is in the suite's finally path. Recorded retirement follows the migration sequence. Premature owned cleanup is not supported by this evidence.
- Successful local readiness and 128 SQL applications do not establish host readiness. Extending waits or repeating the same local readiness check would not cure the missing-publication proof.
- The image listening address and any later server death were not observed. Running/non-OOM state is an inspection-time fact, not a final server-liveness proof. No server log, SHOW listen_addresses or later inspection was acquired.
- The first combined result display was truncated. The diagnosis uses complete selected inspection/source/trace projections and prior closed codec/source joins, not a claimed whole display of raw commands.

## Smallest complete next assignment

Assign a different maker one finite owned-helper transport cure: make the already selected loopback publication operative, and require exact effective NetworkSettings.Ports as well as the existing requested HostConfig.PortBindings, network identity, labels, image and mount predicates. Preserve the witness, four selectors, old failures, bounds, source enclosure and acknowledged cleanup.

Removing the hardcoded --internal is a concrete minimal candidate to review, not an authorized edit or proven cure. It changes a frozen apparatus property; N/root must explicitly check it against the unchanged no-provider/outbound-denial and owned-resource promises before adoption. Do not add a proxy, global firewall claim, new controller or broadened resource selection.

The unchanged witness's first real host psycopg connection is already the decisive check of the intended transport. After source/oracle and literal-operation qualification, one fresh owned four-E baseline can establish that connection and actual method behavior. Do not relabel effective-port metadata or Docker-exec readiness as host reachability. If effective publication remains absent, fail setup before expensive migration work; do not retry or count that as a behavioral red.

The bounded resource retirement and source closure remain accepted at their own scopes. This source diagnosis grants no runtime, product cure or behavior acceptance.
