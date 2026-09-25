*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# MAKER 4505 — P-2c: path one checks the algorithm; the signer-crafted witnesses; the operator tool's anchor pinned; the id-newline forgery closed

**Worker 4505 · Claude Opus 5.5 · maker. Spawned no agents.** Written 2026-09-24 13:09 UTC (18:39 IST), read from the clock and converted in Python.
Scratch: `scratchpad/4505/`. It holds the probes, the drives, the run logs and the sabotage logs.

## 0. What was pushed

- **Base.** I ran `git fetch origin claude/p1b-cli-row-continue-4503`, then `git rev-parse origin/claude/p1b-cli-row-continue-4503`, which printed `096edf1d720224137f1bf916a71220f438263a97`. That is the pin, so I did not stop.
- **Worktree.** `~/Work/.libration-platform-worktrees/p2c-4505` holds the branch `claude/p2c-pathone-strict-4505`, cut from `096edf1d`. I left it in place.
- **Two commits.** Both carry the three trailers exactly as briefed.
  - `17b4a13e86b38021b80f1cf1e91e7056523775eb`: the unit.
  - `f143af81afdee92f6606e714dc1f05958d5b842e`: the default-certificate-directory fix, with its witness (§ "Beyond the brief" 1).
- **Branch pushed.** `git ls-remote origin refs/heads/claude/p2c-pathone-strict-4505` printed `f143af81afdee92f6606e714dc1f05958d5b842e	refs/heads/claude/p2c-pathone-strict-4505`.
- **Trailers.** `git log -1 --format=%B | git interpret-trailers --parse` gives the same three lines on both commits:
  ```
  Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
  ```
- **What I did not do.** No pull request. No push except this branch.
- **Container.** `spine-intake-test-pg-4505` was removed (`docker rm -f -v`). Afterwards `docker ps -a --filter name=spine-intake-test-pg-4505 -q | wc -l` printed `0`.

## 1. Files (`git diff --numstat 096edf1d..HEAD`; sha256 of the blob at HEAD, first 16 hex)

| file | + | − | sha256 |
|---|---|---|---|
| packages/spine/proof/TSA_CHARTER.md | 11 | 0 | 2e9d67b518b5966a |
| packages/spine/proof/tsa.py | 98 | 50 | ffb177a21a49f275 |
| packages/spine/proof/verify.py | 62 | 21 | 83f423cdd9630d12 |
| packages/spine/store/anchor.py | 23 | 3 | c218c9e47011b3c7 |
| packages/spine/tests/local_tsa.py (new) | 40 | 0 | cbcedbba1bcb196a |
| packages/spine/tests/test_proof_export.py | 2 | 24 | 64f7e2ea208a63be |
| packages/spine/tests/test_third_party_verifier.py | 63 | 0 | 7d3e89d2dcf7a252 |
| packages/spine/tests/test_tsa_charter.py | 332 | 20 | 7e1883adfad19416 |
| verifier/EXPORT_FORMAT.md | 43 | 3 | f297e8f0a22ab37d |
| verifier/README.md | 12 | 3 | adcf23e516affdf4 |
| verifier/verify_libration_export.py | 92 | 42 | 5313121ca7a0887e |

**Tests added.**
- `test_tsa_charter` goes from 6 tests to 8. The two new ones are `test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE` and `test_the_trust_anchor_is_the_PIN_never_the_system_bundle`.
- `test_third_party_verifier` goes from 19 tests to 20. The new one is `test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE`.

**No test was weakened, skipped or deleted.** Three things in existing test code did change, and none of them changes an assertion:
- `TheTsaCharterHolds` gained a `setUp` that points `tsa.CA_BUNDLE` at the public roots. The existing legs read the two captured public tokens, and the new default (the pin) cannot verify those.
- `_composed_only` now builds its shim through `_ess_shim`.
- `_authority` takes its widened digests from the helper, which adds sha512-256.

**One test-helper move (item 6).**
- `test_proof_export` lost the 22-line `_generate_local_tsa` body. It now re-imports the helper under the same name, so its three importers still work (checked in item 6).
- It also lost its now-unused `import subprocess`.

## 2. Item by item

### Item 1 — path one is algorithm-strict on all four readers

**The cure.** Each reader checks openssl's `Verification: OK` exactly as before. It then reads the verified token's own `Hash Algorithm:` line, using the same read the composed path uses: the line right before the first `Message data:` in `ts -reply -in R -token_out -text`. If that line is not exactly `sha256`, the reader refuses with the class `imprint algorithm not sha256`. Path one still verifies the same things (chain, signature, imprint bytes). How each reader does it:
- **`tsa.verify`.** The existing read is lifted into `_signed_imprint`, which both paths call. A path-one refusal raises `CalledProcessError(1, "ts-verify", stderr="imprint algorithm not sha256")`.
- **The CLI.** The read is lifted into `signed_imprint`, and it logs `token: ts-verify OK but imprint algorithm not sha256`.
- **`proof/verify.py`.** `_verify_rfc3161` became `_token_refusal`. It returns the class (`ts-verify failed` or `imprint algorithm not sha256`), or `None` when the token verifies.
- **`store/anchor.py`.** New `token_refusal` returns the same classes. `verify_token` is now `token_refusal(...) is None`, so its bool API is unchanged.

**The CLI's loop.** A token refused for its OWN imprint now makes `verify_token` return `False` at once. That covers path one's algorithm read, and the composed path's algorithm or equality check. Before, the loop fell through to the next `--ca`. So the loop can no longer accept what the composed path refused, and any-verifies across CAs holds for genuine tokens only.

**Which path decides, in what order, after the cure.** Proved by `scratchpad/4505/drive_order.py`, whose output is in `drive_order.out`. An argv-recording openssl records every call.
- **`tsa.verify`.** Path one (`ts -verify`, pinned CA) runs first.
  - On OK, the algorithm read decides: accept or `ts-verify: imprint algorithm not sha256`. The composed path never runs.
  - A path-one failure that is not the ESS wrinkle raises openssl's own error.
  - Only `ess cert id not found` reaches the composed path, which runs `ts -reply -token_out -out`, then `cms -verify` (pin only), then `ts -reply -token_in -token_out -text`. It then decides on the algorithm, then on equality.
- **The CLI.** For each `--ca` in order: path one, then the algorithm read. On the ESS wrinkle only, the composed path runs. A content refusal on either path returns `False` at once. A chain or extraction failure moves on to the next `--ca`.
- **`proof/verify.py` and `store/anchor`.** Path one only, then the algorithm read. They have no composed path, and that was already true before this unit.

Verbatim from `drive_order.out`, shimmed legs:
```
===== sha3-256 over D
  tsa.verify, pin CA                                   -> ts-verify: imprint algorithm not sha256
                                                          openssl calls: ['ts -verify [CA]', 'ts -reply -token_out -text']
  tsa.verify, ESS forced for CA                        -> imprint-check: imprint algorithm not sha256
                                                          openssl calls: ['ts -verify [CA]', 'ts -reply -token_out -out', 'cms -verify [CA]', 'ts -reply -token_in -token_out -text']
  CLI --ca CA                                          -> REFUSE | token: ts-verify OK but imprint algorithm not sha256
                                                          openssl calls: ['ts -verify [CA]', 'ts -reply -token_out -text']
  CLI --ca COPY(forced) --ca CA                        -> REFUSE | token: cms chain OK but imprint algorithm not sha256
                                                          openssl calls: ['ts -verify [COPY]', 'ts -reply -token_out -out', 'cms -verify [COPY]', 'ts -reply -token_out -text']
  in-tree _token_refusal (verify_export's reader)      -> imprint algorithm not sha256
                                                          openssl calls: ['ts -verify [ca(tmp)]', 'ts -reply -token_out -text']
  store/anchor token_refusal (verify_token's reader)   -> imprint algorithm not sha256
                                                          openssl calls: ['ts -verify [CA]', 'ts -reply -token_out -text']
```
- **The loop stops.** After the composed refusal on COPY, the loop makes no `ts -verify [CA]` call. On `096edf1d`, that second CA's path one ACCEPTED the token (red-first, below).
- **Unshimmed legs (the composed path reached with no shim).** These use an authority whose ESS list names a certificate outside the chain, as in door 4501 drive D. Verbatim:
  ```
  ===== sha3-256 over D (ESS mismatch)
    tsa.verify, pin CA   -> imprint-check: imprint algorithm not sha256
                            openssl calls: ['ts -verify [MISMATCH-CA]', 'ts -reply -token_out -out', 'cms -verify [MISMATCH-CA]', 'ts -reply -token_in -token_out -text']
    CLI --ca MISMATCH-CA -> REFUSE | token: cms chain OK but imprint algorithm not sha256
  ```
  The genuine sha256 token from the same authority is `VERIFIED path: cms-verify …` and `ACCEPT`.

### Item 2 — witnesses that bite, offline, no database

`test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE` reads each token through seven legs:
1. `tsa.verify`, path one
2. `tsa.verify`, the composed path, forced
3. the CLI, path one
4. the CLI, composed, forced
5. the CLI loop `--ca COPY(forced) --ca CA`
6. the in-tree `_token_refusal`
7. `anchor.token_refusal`

It asserts the whole table, class included.

**Tokens.**
- **Minted by the widened local authority:** genuine sha256 over D, sha3-256 over D and sha512-256 over D.
- **Signer-crafted** with door 4501's recipe (the local authority's key via `openssl cms -sign -binary -nodetach -econtent_type 1.2.840.113549.1.9.16.1.4 -md sha256 -nosmimecap -signer tsa.crt -inkey tsa.key -certfile ca.crt -outform DER`, wrapped as a granted reply):
  - c1: sha256-labelled, 64 bytes, D‖pad
  - c2: 33 bytes, D‖00
  - c4: pad‖D
  - c11: an EMPTY sha256 imprint, with D's rows planted in the TSA name
  - a crafted sha256-over-D control
- **One deviation, disclosed:** the crafted tokens add `-cades`. Without it, path one refuses even the crafted control at the ESS attribute (`scratchpad/4505/probe1.out`: `cades=False c10 sha256 D (control) rc=1 ['Verification: FAILED']` versus `cades=True … rc=0 ['Verification: OK']`). The path-one legs would then measure nothing. With `-cades`, path one reaches its own imprint compare.

**The expected table.**

| tokens | tsa.verify: path one; composed | CLI: path one; composed; loop | in-tree and anchor |
|---|---|---|---|
| genuine and crafted control | `VERIFIED path: ts-verify`; `VERIFIED path: cms-verify …` | ACCEPT on all three | `VERIFIED` |
| sha3-256 and sha512-256 | `ts-verify: imprint algorithm not sha256`; `imprint-check: imprint algorithm not sha256` | `REFUSE | token: ts-verify OK but imprint algorithm not sha256`; `…cms chain OK but imprint algorithm not sha256` ×2 | `imprint algorithm not sha256` |
| c1, c2, c4, c11 | `openssl ts -verify: message imprint mismatch`; `imprint-check: imprint does not equal the digest` | `REFUSE | token: ts-verify failed vs <CA> (not the known ESS wrinkle)`; `…cms chain OK but imprint does not equal the digest` ×2 | `ts-verify failed` |

**Sabotages, each shown red.** Driver: `scratchpad/4505/sabotage.py`. Each sabotage is one replacement asserted to hit once, run in its own process, then `git checkout HEAD --` with an empty porcelain asserted. Output is `sabotage.out`, logs are in `sab/`. HEAD was `f143af81`.
```
S1-tsa-containment       test_tsa_charter           rc=1 Ran 8 tests in 4.911s FAILED (failures=1) :: ['test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE']
S1-cli-containment       test_tsa_charter           rc=1 Ran 8 tests in 4.834s FAILED (failures=1) :: ['test_PATH_ONE_…']
S2-tsa-every-row         test_tsa_charter           rc=1 Ran 8 tests in 5.319s FAILED (failures=1) :: ['test_PATH_ONE_…']
S2-cli-every-row         test_tsa_charter           rc=1 Ran 8 tests in 5.773s FAILED (failures=1) :: ['test_PATH_ONE_…']
S3-tsa-pathone-alg       test_tsa_charter           rc=1 Ran 8 tests in 5.465s FAILED (failures=1) :: ['test_PATH_ONE_…']
S3-cli-pathone-alg       test_tsa_charter           rc=1 Ran 8 tests in 5.060s FAILED (failures=1) :: ['test_PATH_ONE_…']
S3-intree-alg            test_tsa_charter           rc=1 Ran 8 tests in 5.281s FAILED (failures=1) :: ['test_PATH_ONE_…']
S3-anchor-alg            test_tsa_charter           rc=1 Ran 8 tests in 4.966s FAILED (failures=1) :: ['test_PATH_ONE_…']
S4-cli-loop-continues    test_tsa_charter           rc=1 Ran 8 tests in 5.420s FAILED (failures=1) :: ['test_PATH_ONE_…']
restored: porcelain empty; HEAD f143af81afdee92f6606e714dc1f05958d5b842e
```
What each sabotage let through (the `-` side of the table):
- **S1, containment restored with the sha256 check kept:** c1, c2 and c4 are `VERIFIED path: cms-verify` in `tsa.verify`, and `ACCEPT` on the CLI's composed and loop legs.
- **S2, every row-shaped line read instead of the first block:** c11 is `VERIFIED` and `ACCEPT`.
- **S3, path one's algorithm read dropped, one reader at a time:** sha3-256 and sha512-256 are `VERIFIED path: ts-verify`, `ACCEPT | token: ts-verify OK (CA <CA>)`, and `VERIFIED` in-tree and in the anchor.
- **S4, the CLI loop reads on past a content refusal:** the loop leg gains `/ token: ts-verify OK but imprint algorithm not sha256`, the second-CA pass the cure forbids.

### Item 3 — the operator tool's trust anchor

**The anchor.**
- **The pin.** `tsa.CA_BUNDLE` is now `None`, meaning "no override". `tsa.pinned_ca()` returns `SPINE_TSA_CA`, else `<SPINE_LOCAL_TSA_DIR>/ca.crt`. These are the same semantics as `worker.py`'s pin on the U11e chain (`env.get("SPINE_TSA_CA") or os.path.join(where, "ca.crt")`, a49ce80e:1898, read-only). tsa.py names no system path.
- **No pin and no override.** `verify` raises `anchor: no pinned CA: set SPINE_TSA_CA or SPINE_LOCAL_TSA_DIR, or override with --ca` before any openssl runs.
- **Override.** `CA_BUNDLE`, or `--ca` on the chartered act, overrides the pin. Each `verify` call made under an override logs a WARNING: `tsa: CA OVERRIDE — verifying against <path>, not the pin (SPINE_TSA_CA / SPINE_LOCAL_TSA_DIR)`.
- **The chartered act.** `__main__` now uses argparse. The positionals are unchanged, `--ca` is new, and `logging.basicConfig` is set.
- **The composed `cms -verify`.** It now carries `-no-CApath -no-CAstore`; see the measurement below.
- **Docs.** The docstring and TSA_CHARTER.md say all of this.

**Witness: `test_the_trust_anchor_is_the_PIN_never_the_system_bundle`.**
- **The system bundle.** It is played by `SSL_CERT_FILE`/`SSL_CERT_DIR` in two ways:
  - made UNREADABLE (a chmod-000 file and directory);
  - made to trust ONLY a second authority, which is named `Other TSA` apart. The name matters; see below.
- **The two pins:** `SPINE_LOCAL_TSA_DIR`, and `SPINE_TSA_CA` set over another directory.
- **The legs:** `tsa.verify` on path one and on the forced composed path, and the CLI with `--ca` the pin.
- **The results:**
  - The pinned authority's token is `VERIFIED` or `ACCEPT` everywhere.
  - The second authority's token is `openssl ts -verify: certificate verify error` on path one and `openssl cms -verify: certificate verify error` on the composed path, or `REFUSE` in the CLI.
  - With no pin and `tsa.OPENSSL` set to `/nonexistent/openssl`, the result is the `anchor:` class above. That proves no openssl ran.
  - The override verifies the other authority's token and refuses the pinned one, and exactly 2 WARNING records name it.

**The measurement that shaped it** (`scratchpad/4505/probe3.out`).
- **The default directory is consulted beside `-CAfile`.** On OpenSSL 3.6.3, `cms -verify -CAfile X` also reads openssl's default certificate directory:
  ```
  cms -CAfile system bundle env=DIR only                           rc=0 CMS Verification successful
  cms -CAfile system bundle env=DIR only  -no-CApath -no-CAstore   rc=4 CMS Verification failure
  cms -CAfile system bundle env=DIR only  -no-CApath               rc=4 CMS Verification failure
  cms -CAfile system bundle env=DIR only  -no-CAstore              rc=0 CMS Verification successful
  ts -verify -CAfile system bundle env=DIR only  rc=1 Verification: FAILED
  ```
- **A same-named CA masks that lookup.** With `-CAfile` a local CA whose subject equals the foreign authority's CA subject (`CN=Export TSA CA`, which every `_generate_local_tsa` authority shared), the directory is never reached (`cms -CAfile local A env=DIR only rc=4`). My first probe (`probe2.out`) was masked this way, and so was the first version of the witness. On `17b4a13` a sabotage dropping the flags from tsa.py stayed green (`Ran 1 test in 1.153s` / `OK`).
- **The fix, in the second commit.**
  - The helper takes `name=`, and the witness names the second authority apart.
  - It adds CLI legs.
  - It adds the same two flags to the CLI.
- **Both flag-drops now go red:**
  ```
  S5-tsa-system-default    test_tsa_charter  rc=1 Ran 8 tests in 5.104s FAILED (failures=2) :: ['test_PATH_ONE_…', 'test_the_trust_anchor_is_the_PIN_never_the_system_bundle']
  S6-tsa-override-silent   test_tsa_charter  rc=1 Ran 8 tests in 5.105s FAILED (failures=1) :: ['test_the_trust_anchor_is_the_PIN_never_the_system_bundle']
  S7-tsa-default-dir       test_tsa_charter  rc=1 Ran 8 tests in 5.217s FAILED (failures=1) :: ['test_the_trust_anchor_is_the_PIN_never_the_system_bundle']
  S7-cli-default-dir       test_tsa_charter  rc=1 Ran 8 tests in 4.751s FAILED (failures=1) :: ['test_the_trust_anchor_is_the_PIN_never_the_system_bundle']
  ```
  S7-tsa lets through `('trusting only the other authority', …, 'composed', 'theirs'): 'VERIFIED …'`. S7-cli lets through `('trusting only the other authority', 'the CLI, --ca the pin', 'composed', 'theirs'): 'ACCEPT'`.

### Item 4 — the id-newline forgery

**The rule, identical in both verifiers.**
- **The check.** A `checkpoint_id` whose printed text is not `str.isprintable()` makes its row malformed with `[checkpoint_id] not printable`. That covers a newline, a carriage return, a line or paragraph separator, and any other control or format character.
- **Where it is asked.** It is asked LAST, after the four fields, so it never masks a root or token defect. (Asked first, a row with a non-printable id and a non-base64 root would have made the CLI's whole bundle UNUSABLE.)
- **Naming.** A non-printable id is never printed, whichever defect its row is named for. The row is `row #<i>` in its `malformed:` line and `#<i>` in its `unverified:` line.
- **Row tuples.** Both verifiers now carry `(name, row, defect)`, and the name is computed once.
- **The UNUSABLE line.** It names the first three rows, then `; and <n> more`. Both `ponytail:` comments are removed and replaced with plain comments.
- **Side effect.** A right-to-left override or a terminal escape in an id is now malformed as well. Door 4504 had measured the RTL id "printed verbatim".

**Witness: `test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE`.**
- **The ids tried:** a newline id carrying a forged `anchored: card C at 2001-01-01T00:00:00Z (checkpoint forged)`, the same with `\r` and with ` `, `x\x1b[2Kforged`, and `x‮forged`.
- **The shapes:** each id as the only defect, and beside a null token. Every case sits before the good row.
- **What is asserted:**
  - GREEN;
  - exactly `malformed: checkpoint row #0 <defect>`, the good `anchored:` line, and `unverified: checkpoint #0 [timestamp] …`;
  - `forged` appears in neither verifier's output;
  - the CLI and the in-tree verifier agree.
- **The 10,000-row bundle.** It has 10,000 null-token rows whose ids carry newlines. Asserted exactly:
  - CLI: exit 2, with stdout `UNUSABLE: the bundle cannot be read (ValueError: no checkpoint row can be read — row #0 [tsa1_ref] null; row #1 [tsa1_ref] null; row #2 [tsa1_ref] null; and 9997 more)\n`;
  - in-tree: `unusable`, with the same detail.

Sabotages:
```
S8-cli-id-raw            test_third_party_verifier  rc=1 Ran 20 tests in 26.382s FAILED (failures=1) :: ['test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE']
S9-intree-id-raw         test_third_party_verifier  rc=1 Ran 20 tests in 24.705s FAILED (failures=1) :: ['test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE']
S10-cli-uncapped         test_third_party_verifier  rc=1 Ran 20 tests in 24.757s FAILED (failures=1) :: ['test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE']
```

### Item 5 — docs

- **`EXPORT_FORMAT.md`, the P-1b dated section.**
  - "carries no id" now reads "carries no id, or a falsy one (`""`, `0`)".
  - The "before" sentence is now truthful: a null `root_hash` was skipped silently, and numeric-string and float seqs were coerced by `int()` and read.
  - It states the null-root move: RED at MERKLE (exit 1) becomes UNUSABLE (exit 2), and both refuse.
- **`EXPORT_FORMAT.md`, two new dated paragraphs.**
  - Path one's algorithm rule. It includes "refused whatever other `--ca`" and one added sentence on the composed path's default directory.
  - The id rule, with the three-row cap.
- **`README.md:42-44`.** Scoped to checkpoint rows: a bundle with some rows and none readable is unusable on their account; zero rows is `RED [merkle]`; a file, event or leaf defect is still unusable. It also has one sentence on the id rule.
- **README layer 4.** Its parenthetical gained two sentences: one on path one's algorithm, one on the default directory.
- **`verify.py`.**
  - The `VerifyResult` docstring lists `canonical`, `chain`, `truncation`, `merkle`, `timestamp`, `coverage` and `unusable`, plus the `malformed:` lines.
  - The module header gained a P-2c paragraph.
- **CLI header.**
  - "~300 lines" is gone twice: "audits this one file", and "appears in this file's code exactly once".
  - Layer 4 now names the algorithm read, the refuse-outright rule and the default directory.
  - It gained a P-2c paragraph on the id rule.
- **`TSA_CHARTER.md`.** One dated paragraph covers the algorithm rule, the pin, the default locations and the logged `--ca` override.
- **`tsa.py`.** The docstrings were updated.
- **Not taken.** Door 4501 A1's second option (documenting the laxity) was not taken.

### Item 6 — DB-free helper (done; it was cheap)

- **The helper.** `packages/spine/tests/local_tsa.py` has `_generate_local_tsa(d, digests="sha256", name="Export TSA")` and `WIDE = "sha256,sha384,sha512,sha3-256,sha512-256"`. `test_tsa_charter` imports it, and `test_proof_export` re-exports it.
- **Measured:**
  ```
  after importing test_tsa_charter: psycopg/DB modules loaded = []
  test_proof_export re-exports the helper: True
  ```
- **The three other importers still import the name from `test_proof_export`:** `test_worker_seams.py:43`, `test_console_ledger.py:53` and `test_third_party_verifier.py:44`. The last is green.
- **Not a test module.** The file is not a `test*.py` module, so the shard partition does not see it.

### Item 7 — runs (one module per process, `SPINE_TEST_WORKER=4505`)

Runner: `scratchpad/4505/run_modules.sh`, logs in `green-*/` and `red*/`.

**Green on `f143af81`** (the pushed tip, `porcelain=[]`):
```
test_tsa_charter rc=0 Ran 8 tests in 5.222s OK
test_proof_verify rc=0 Ran 14 tests in 18.976s OK
test_third_party_verifier rc=0 Ran 20 tests in 22.827s OK
test_suite_integrity rc=0 Ran 6 tests in 25.015s OK
test_proof_export rc=0 Ran 2 tests in 17.235s OK
test_walk_join rc=0 Ran 1 test in 17.867s OK
test_full_loop_rehearsal rc=0 Ran 1 test in 19.194s OK
```
**Green on `17b4a13` too**, in the same order: `Ran 8 … OK`, `Ran 14 … OK`, `Ran 20 … OK`, `Ran 6 … OK`, `Ran 2 … OK`, `Ran 1 … OK`, `Ran 1 … OK`.

**Red-first, cure reverted.** I checked out the four product files at `096edf1d` (`tsa.py`, `verify.py`, `anchor.py`, the CLI), kept the new tests, ran, then restored with `git checkout HEAD --`. Porcelain was empty after, at `f143af81`.
```
test_tsa_charter rc=1 Ran 8 tests in 2.820s FAILED (errors=2)
test_third_party_verifier rc=1 Ran 20 tests in 24.293s FAILED (failures=1)
```
- **What the literal revert shows.** Both `test_tsa_charter` errors are `TypeError: expected str, bytes or os.PathLike object, not NoneType`, because the old code has no pin or no-override meaning for `CA_BUNDLE = None`.
- **The informative red-first.** `scratchpad/4505/redfirst_adapter.py` runs the same reverted code, exposed under the new names with nothing added to its decisions. `None` maps to the old default (the system bundle), or to the pin with `REDFIRST_ANCHOR=pin`:
  ```
  adapter(system) rc=1 Ran 8 tests in 4.827s FAILED (failures=2)
  adapter(pin)    rc=1 Ran 8 tests in 4.233s FAILED (failures=1, errors=1)   (pin mode serves the PATH_ONE test only)
  ```
- **The old code's actual values, from `red2-096edf1d/*.log` and `red-096edf1d/*pin.log`:**
  - sha3-256 and sha512-256: `'VERIFIED path: ts-verify'`, `'ACCEPT | token: ts-verify OK (CA <CA>)'`, and the loop `'ACCEPT | token: cms chain OK but imprint algorithm not sha256 / token: ts-verify OK (CA <CA>)'`. In-tree `'VERIFIED'`, anchor `'VERIFIED'`.
  - Pin witness: the pinned token `openssl ts -verify: certificate verify error` (the system bundle was the anchor), and `('trusting only the other authority', …, 'composed', 'theirs'): 'VERIFIED …'` in `tsa.verify` and `'ACCEPT'` in the CLI.
  - Id witness: `'malformed: checkpoint row #0 (checkpoint x', 'anchored: card 8c603d77-… at 2001-01-01T00:00:00Z (checkpoint forged)) [tsa1_ref] null'` and `'unverified: checkpoint x', 'anchored: card … (checkpoint forged) [timestamp] …'`, with forged `True`.

**Checker.**
```
$ python3 evals/check_landing.py --base 096edf1d --head HEAD
check_landing: base 096edf1d  head HEAD  2 commit(s)  11 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 778 added line(s) in 11 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
exit=0
```

**Other checks.**
- **Marks.** Deleted lines carrying ⌁ or ⚑: `0`. Added lines: `0`.
- **Person data.** My own scan of added lines for email, URL, phone, key and domain shapes had one hit, a filesystem path (`/opt/homebrew/etc/openssl@3/cert.pem`). Every id is a fictional uuid. Digests are hashes of fictional phrases. Keys and certificates lived in temp directories and were never printed or committed.
- **Sealed set.** No sealed file was touched: the 12 the checker knows, plus `ai-code-gates.yml`, `.gitignore`, `AGENTS.md`, `CLAUDE.md`, `1_Vision.md` and `CAMPAIGN_CONTRACT.md`, none of which is among the 11 paths.

## 3. Beyond the brief (each disclosed; each revertible with the whole)

1. **The stranger's CLI.** Its composed `cms -verify` now passes `-no-CApath -no-CAstore`, so the composed path trusts only `--ca`. This is the same measured leak as item 3. On a system whose default certificate directory holds roots (I believe Debian/Ubuntu's `/usr/lib/ssl/certs`, but have not measured it), the ESS fallback trusted every root there beside `--ca`. It is witnessed and sabotaged red (S7-cli).
   - **Costs:** LibreSSL's `cms` rejects the flag (measured: `rc=1`), so the composed path fails closed there. OpenSSL 1.1.1 lacks `-no-CAstore`, so it would fail closed too (not measured). README already requires OpenSSL 3.x.
2. **A second commit** (`f143af81`) carries that fix and the unmasked witness. I did not amend `17b4a13`: history is append-only.
3. **The CLI loop returns `False` on a content refusal**, rather than trying the next `--ca`. This is how I read "must not reach an acceptance the composed path refused". Its cost: a genuine token wrongly refused by the composed read is no longer retried on a later bundle. The LibreSSL `<SPACES/NULS>` false RED (door 4501 A4) is the only known way that happens, and it fails safe.
4. **`_generate_local_tsa` gained `name=`,** and README and EXPORT_FORMAT gained the default-directory sentences.
5. **`-cades` in the crafted recipe** (item 2), with the reason given there.

## 4. Not done, and why

- **Not run: `test_proof_merkle`, `test_worker_seams`, `test_console_ledger`.** They call `anchor.verify_token` or `verify_export`, or import `_generate_local_tsa`, but the brief's list does not allow them. My change refuses only a token whose algorithm is not sha256 there, and every token those modules mint is `-sha256`. **Not established by a run; the door should run them.**
- **The default-directory behaviour on OpenSSL 3.0.x (CI's)** is not measured (no network). The flags exist in 3.0.
- **Door 4501 A4** (the LibreSSL `<SPACES/NULS>` false RED), **A6** (the stale `tsa.py:140-156` citation in `test_fictional_register.py:602`, now staler) and **A8** (non-NULL parameters) are untouched, as outside the brief.
- **The chartered act's `--ca`** was not driven end to end: it needs egress.

## 5. Problems outside the unit

1. **Walls.** One of my `git grep` calls ran without the walled-path exclusions and printed one line from `sheets/GATE_B_CHECKLIST.md:65`, a line mentioning `packages/spine/proof/tsa.py`. I did not open the file and used nothing from it. Every later grep excluded the walled paths. I cite it by path only.
2. **The in-tree verifier and `store/anchor.verify_token` have no ESS fallback.** A genuine Sectigo-shaped token (ESS list outside the chain) is `ts-verify failed` there, and `VERIFIED` in `tsa.verify` and the CLI (`drive_order.out`, the "ESS mismatch" legs). This was already so before the unit (door 4465 A5 called it moot for the local authority), but it is a divergence if a public authority is ever pinned.
3. **`card_id` and event `seq` are printed raw in RED first lines and in `anchored:`/`unverified:` lines.** A newline there could add trailing lines under a RED first line. The first line and the exit code stay honest. I did not establish a GREEN-reachable shape: card ids come from the producer's uuid column.
4. **`worker._checkpoint_over`'s lenient decode (door 4504 A1)** lives on the U11e chain, outside this base. It is untouched.
5. **Landing.** This stacks on `096edf1d` (P-1b), which sits on P-2b and P-2, not on `main`. The landing needs the re-cut and cherry-pick per the landing-branch rule. I did not attempt it.

## 6. Revert

```
git revert --no-edit f143af81afdee92f6606e714dc1f05958d5b842e 17b4a13e86b38021b80f1cf1e91e7056523775eb
```

Cost: this worker only, about 0.4 million tokens (the harness counter went from ~14.96M to ~14.60M left). One git fetch and one push; one worktree, kept; one test container, removed; no sub-agents.
