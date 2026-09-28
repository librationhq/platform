# Governed fake — focused ordinary correction verification 4651

2026-09-29. **Both original ordinary-review operability gaps are closed at the exact r3 candidate.** The explicit SQLite constructor correction passes the unchanged ownership guard; the corrected five commit messages pass all-five. This supplements the original bounded behavioral SAFE and its preserved failure record. It is not the distinct bypass review, whole Cut-B review, a producer/worker/PG-authority result, full oracle or admission/landing authorization.

T0, no real-use cliff. No agents spawned. I made no source/index/ref/checkouts changes. Final W2 is `7acd5fd66d79cf45c97e04146c090835837ce603`, tree `9fdfd14017a831d1f82a5249b976d6b3b2f027e5`, branch `codex/governed-handoff-root-r3`. The original `5812028b06d3aaf058dcfaba2546aff80d535894` and intermediate r2 `2c5163e269c922037fe1eebc11d010470bf80303` remain on their original named branches; I verified those refs directly without changing them.

## Exact source correction

The only tracked content difference between original581 and final7acd is exactly two occurrences of `sqlite3.connect(self.path)` changed to `sqlite3.Connection(self.path)` in the new races test. Normalizing those two spellings restores the whole original test file byte-for-byte. All46 assertion-call ASTs are identical in order; closing contexts, owned temporary paths, SQL queries, methods and negative assertions remain unchanged. No import alias, hidden helper, exemption, fake PostgreSQL start or guard change was added.

The final test SHA256 is `538c955ec2285c5ebbd968853c0ce9a46f2e1ef15d392c55c559c2c65784ac3e`. Product fake remains exactly `3d1ecd30d9db5bcce0f88137600c72be63e628888187a6557c360ed47e5e4ee7`. The ownership guard itself is byte-identical to581. The constructor explicitly opens the same SQLite file; isolation still comes from the fresh per-test file and cleanup, not spelling. The supplied actual corrected-source pure run demonstrates the constructor works with the unchanged closing/query/assertion lifecycle.

I independently checked all four original→r2 reconstruction pairs and all five r2→r3 pairs: each pair has the identical Git tree named in the root receipts. Final r3 and r2 have exactly the same complete tree. No product/source fix was hidden in the second metadata reconstruction. I read both reconstruction scripts as text; neither was executed by this review.

## Evidence and focused independent checks

Whole supplied corrected-source outputs show r2's10 pure SQLite tests PASS in0.143s, with clean/unchanged source, child reaped/group gone and empty fixture root. Its34 static tests PASS in45.252s, including the formerly failing ownership guard. These are root's executions, not new measurements by me. Their applicability to r3 is supported by verified whole-tree identity. I did not repeat the10 stock or13 prior independent SQLite controls, nor any broad test suite.

The first reconstruction did **not** fix trailers: the preserved r2 all-five output refuses all five messages because a semicolon immediately follows `founder 2026-09-29`. The final r3 replaces that boundary with whitespace before the separator. Both the original four invalid-prefix refusals and this five-message intermediate refusal remain unchanged. A parser recognizing a trailer key was not sufficient to satisfy the landing-basis grammar; the actual final checker is the evidence.

I independently ran only two DB-free checks on exact final7acd, each in an owned process group with180-second maximum:

- The unchanged `test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE`: **1PASS**,1.029s unittest time; process80505, exit0,1.127186083002016s wrapper time.
- `evals/check_landing.py --base 76ba356a48290a665aaa9a988f574b219e00e9ba --head 7acd5fd66d79cf45c97e04146c090835837ce603`: **all five PASS**, five commits/four paths; process80506, exit0,0.6704284170118626s.

Both processes were reaped, their groups positively absent, no timeout. Final source/head remained unchanged and tracked status clean. Full stdout/stderr, argv, results, immutable source comparisons and exact correction diff are saved in the accompanying artifact directory. The supplied root r3 checker also passes and remains a separate input receipt. No SQLite fixture, PostgreSQL, Docker, network, browser, web build or full oracle was run in this correction review; no resources remain acquired.

## Disposition and limits

The original report remains11,744 bytes/SHA256 `9b43858fd9f661c2b1972585760a77b9a51e5d56b9c532fc56d922be2a7171a3`; original manifest remains `29c2c22f91cb3f0539a900b60b04cd4c66d85e2b34090571fddcd6dca143af41`. This separate supplement closes only its two named integration corrections. Original behavioral findings and finite process-exit/store-authority limits remain: the fake does not authenticate PostgreSQL epochs, institutional actors, actual provider delivery, hostile-host integrity or universal power-loss recovery.

No remaining issue was found in these two corrections. This does not broaden the prior standalone-fake signature into producer/worker integration, full Cut-B acceptance, distinct bypass adequacy, E*/S2/register/capability status or external landing. PR63/PR76/token-maintenance/sealed/vault/provider/real-use/external and all other holds persist. **STOP after this handback.**
