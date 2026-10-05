# ACT cached relay implementation review — 2026-10-05

N checked A's frozen source; N authored the earlier plan, D challenged that plan, and root adjudicates. Tier T2, off execution/activation. Verdict: useful partial source checkpoint with concrete corrections required. No complete capability, apparatus or runtime readiness is accepted.

## Frozen scope and actual reads

Package source/act0-fixed-cached-relay-2026-10-05: MANIFEST.json 4292/a64e772f3ce08944d4bbefd19d25f17c058464cc3ff6c942dee38597132583a0; HANDOFF.md 6957/980aad19d7a91e78df24a4d869fe323ee3c019c6d2d25a4c10b67d4b02a304d4; STATIC-CHECKS.json 2018/8c1b2878fef538f0ba808a58f76e88c23dfa2065d64c8097616d60b4c6bb34f4. All 17 declared files/194471 bytes were mechanically authenticated in 738b60. This is a source tuple, not an independently accepted commit or native result.

870894 read complete manifest/handback. 6031ca read complete host relay, Perl child and control contract. de992f read complete helper/runner diffs, inverses and static record. 9227df read complete changed owner methods and runner run path, with necessary preserved cleanup interfaces. 7da689 completed changed configuration selection. 738b60 reconstructed each current helper/runner byte buffer from its exact predecessor and declared unified diff; all 23 unchanged helper and 10 unchanged runner top-level AST units matched. AST/compile checks were inert: no import, Perl evaluation, archive traversal, socket/process/container/SQL operation or source mutation occurred.

Changed source identities: act0_relay.py 15522/48bfca2a3d8b260135fd860901f598ffe5d75a277c34302b39ceacd7aff063e4; act0_relay_child.pl 3978/d557a6cf7c956e1327f3b98e53ddf93affe51a9d629380bc1f17fc2c6aaf5d7d; helper 30236/b2a43b31c444e0ebeefc50f8391f4de766045aa94738aaf84d13bba8adb23f05; runner 13192/5b48e391bd38e695a89c775a434d35fa87925e3081b601fbe16134783150cf05. Capture remains 30340/0fb77ef07476b405616c2d94bbb4df93a0921326e334e6ebef32f33c47e3c2fd. PLAN remains 11697/412febee7b396a66bfb2298d9b592ee2538c2a383bd80a3a7391c6022d234f55. Reader qualification is separate in the existing fixed-Perl command/source doors; it is not repeated here.

## Required finite corrections

1. Runner owner shadowing: participant_alive closes over the ACTOwner handle at lines 176–184, but line 223 replaces owner with a snapshot dictionary. Line 228 then invokes participant_alive. With a non-current live thread, dictionary.relay_thread_is_owned raises AttributeError before saving the result. Retain distinct owner handle and snapshot locals; the live/quarantined path must produce truthful evidence, not lose its result.

2. Accepted socket acquisition: _run accepts a real client at relay lines 239–240, but _acquire registers it only after correlation and hash construction at lines 130–139. An exception before registration leaves no pending proc=None record. With no other child, the quarantine loop can return without retained registry custody of that accepted socket. Retain the accepted handle as pending before fallible preparation and keep uncertain acquisition explicit. Popen failure after current registration already retains its proc=None record.

3. Snapshot coherence: evidence takes _lock, while _run mutates returncodes, counters, hash states, queues, ACK/retired and terminal fields outside that lock. A live snapshot can mix states and cannot serve as one coherent count/hash/lifecycle observation. Synchronize actual mutation and snapshot or refuse live snapshots with shaped evidence; do not claim the current lock supplies that property.

These findings were sent directly to A/root before any successor. The frozen bytes remain historical. No runtime failure is asserted.

## Implemented source versus remaining proof

The real child uses bounded queues, partial sysread/syswrite, separate wire stdin/stdout and a pinned -e program. Client-first and server-first EOF preserve reverse traffic until queued bytes drain. Host polling separately drains bounded stderr; correlated START/END carries actual child PID and counts, and native Docker-client exit0 plus host-side hashes are required for exchange retirement. Missing ACK, nonzero child, reset/write/acquisition errors quarantine rather than fabricate success. These are source observations, not syntax, byte-forwarding or SQL results.

Host ACK/hash checks establish host-to-child accounting; they do not independently prove child-to-database byte hashes. Real peer byte comparisons, delayed reverse traffic, backpressure/fault/overlap controls, wrong-thread/generation controls and genuine host psycopg proof remain unbuilt in CONTROL-CONTRACT.md. The registered Thread is constructed by Relay.start and excluded by exact object identity; stronger owner/generation/construction refusal coverage still needs its actual discriminators before acceptance.

A stop join timeout latches relay quarantine, and ACTOwner catches it, latches owner QUARANTINED and refuses container removal/reuse. The original thread may subsequently finish normal ACK/socket retirement; quarantine does not freeze every connection mutation. This must stay distinct from earned owner retirement. No later successful thread exit clears owner quarantine. The outer original-process-handle carrier remains a separate prerequisite.

Schema2 pins five subjects, unchanged 128 migrations and external admission. Network-none/no Docker publication is a prospective explicit successor. Actual Config.Env must equal separately approved startup input; host clean environment alone proves nothing about pre-interpreter container initialization. The supplier role/pin schema is an admission interface, not proof of actual Perl/loader/Socket/Fcntl closure. No approval record is manufactured in the package.

Effective startup, observed suppliers, host import closure, numerical applicability, controlled endpoint/carrier implementation and exact native operation/custody remain unqualified. Original witness/carrier identity, selectors, ordinary helper branch and removal acknowledgement mechanisms remain preserved. No E result, isolation, floor, product or landing claim is accepted. This record discloses technical source findings only; private captures/configuration and concrete account paths are excluded.
