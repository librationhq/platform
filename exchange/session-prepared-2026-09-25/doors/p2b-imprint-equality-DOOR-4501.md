# DOOR 4501 — P-2b: the two composed verifiers require sha256 and EXACT imprint equality

**Worker 4501 · Claude Opus 5.5 · independent checker, report-only · spawned no agents.**
Charter: ruling 89 (2026-09-24). Only a BEHAVIOUR or SECURITY defect blocks; everything else is advisory.
Written 2026-09-24 11:4x UTC (17:1x IST), from `date -u` converted in Python.
Evidence directory: `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4501/` (called `4501/` below). Every drive script and its full output are there.

## 0. The commit pinned

```
$ git -C "…/Libration AI Platform" fetch origin
$ git … ls-remote origin refs/heads/claude/p2b-imprint-equality-4499 refs/heads/claude/base-p12-2026-09-24 refs/heads/main
af40ddbc999619b4a60776c5852b62217e8b7898	refs/heads/claude/base-p12-2026-09-24
a20742df22123758c9722ce1326dc178d84c2356	refs/heads/claude/p2b-imprint-equality-4499
f2bdb7b766f16fdae1eb9c3dccc036bf62153528	refs/heads/main
```
- The remote tip of `claude/p2b-imprint-equality-4499` is **`a20742df22123758c9722ce1326dc178d84c2356`**, as briefed. Its parent is `af40ddbc999619b4a60776c5852b62217e8b7898`, which is the tip of `origin/claude/base-p12-2026-09-24`.
- Patch-ids (`git show X | git patch-id --stable`) match the brief. `a7ea1b19` = `f0f6d09a` = `a5995bba…`. `72beca0d` = `e9a6f1b2` = `3a62a8bf…`. `af40ddbc` = `b4b853c6` = `19cce60c…`.
- **Main has moved.** `origin/main` is now `f2bdb7b7`, one commit past `829dc8de`, the main this base was cut from (`git merge-base --is-ancestor f2bdb7b7 af40ddbc` exits 1). That commit is records-only (`evidence/NEXT_FREE.md`, `evidence/doors/records-4-…/DOOR-4484.md`, `exchange/DOCKET-…`, `exchange/PRESUMED_RULINGS.md`, `exchange/RULINGS_2026-09-24.md`, `exchange/digests/cost-ledger-…`). It shares no path with this unit (`(none)`). See A7.
- I reviewed exactly `git diff af40ddbc..a20742df` in my own worktree `…/.libration-platform-worktrees/door-4501`, created at `a20742df` and **removed** at the end (`worktree remove rc=0`, `worktree entries named door-4501: 0`, directory gone). I never touched the maker's worktree `p2b-4499`.
- `git diff --numstat af40ddbc..a20742df` gives: `4 0 TSA_CHARTER.md`, `32 14 tsa.py`, `61 6 test_third_party_verifier.py`, `78 1 test_tsa_charter.py`, `3 0 EXPORT_FORMAT.md`, `4 0 README.md`, `28 12 verify_libration_export.py`. These equal the maker's claimed counts for all 7 files.

## 1. The verdict in brief

**SAFE. I found no blocking finding.**
- **Both composed paths now accept only a token whose rendered `Hash Algorithm:` line is exactly `sha256` and whose first imprint block equals the digest.** Those paths are `tsa.verify`'s fallback and the CLI's layer-4 fallback.
- **The new rule is strictly narrower than the old one.** Anything it accepts, the old containment rule also accepted.
- **B1 (door 4494 A1) is closed on both surfaces.** B1 is a digest riding inside a longer signed imprint. I checked every way I could build one:
  - the maker's sha512 shapes;
  - the same shapes reaching the composed path with no shim, through a real ESS mismatch;
  - tokens that openssl's TSA refuses to mint but the pinned CA's own signing key can sign with `cms -sign`: a sha256-labelled imprint of 64, 33, 31 or 0 bytes containing D.

  All of them are refused on `a20742df`. On `af40ddbc` they verified.
- **Path one is byte-identical to the parent.** Its algorithm laxity is real. `ts -verify -digest D -sha256` verifies a sha3-256 or sha512-256 token over D. It is pre-existing, and it is reachable directly without the composed path. It gives no forger any capability: the existence proof of D is the same whatever the label says. I rule it advisory (A1).
- **The witnesses are honest but do not pin two of the cure's own properties** (A2):
  - With the sha256 check kept, restoring containment leaves both witness modules green (S1b and S3).
  - Reading every row-shaped line instead of the first block has no biting witness either.

  I built a token that bites each: c1/c2/c4 for the first, c11 for the second.

## Item 1. The parse — COVERED

**What openssl prints.** I minted tokens with the repo's own recipe (`test_proof_export._generate_local_tsa`, digests widened; keys in a temp dir, never printed). Output file: `4501/drive1_parse.out`. Here is the sha256 token over D = `6cf31532…5535e`, from `ts -reply -in R -token_out -text`:
```
--- OpenSSL 3.6.3: `ts -reply -in R -token_out -text` rc=0 stderr='Using configuration from /opt/homebrew/etc/openssl@3/openssl.cnf'
    |Version: 1|
    |Policy OID: tsa_policy1|
    |Hash Algorithm: sha256|
    |Message data:|
    |    0000 - 6c f3 15 32 89 1b da 0b-6f c7 50 db 83 70 db 5e   l..2....o.P..p.^|
    |    0010 - 12 b2 b0 99 28 f1 e9 ca-65 a5 2d 5b 7e a5 53 5e   ....(...e.-[~.S^|
    |Serial number: 0x02|
    |Time stamp: Sep 24 11:17:20 2026 GMT|
    …
    |TSA: DirName:/CN=Export TSA|
    |Extensions:|
    parse: alg-sha256=True joined='6cf31532…5535e' equal-D=True
    tsa.py spelling (-token_in -token_out -text) identical to the CLI's: True (rc=0)
--- LibreSSL 3.3.6: … rc=0 stderr=''
    |Version: 1|
    |Policy OID: 1.2.3.4.1|
    |Hash Algorithm: sha256|
    |Message data:|  (same two rows)
```
- **The sha512 token (over D‖pad)** prints `|Hash Algorithm: sha512|` and four rows `0000`–`0030` on both builds (`parse: alg-sha256=False`).
- **sha3-256 and sha512-256:** OpenSSL 3.6.3 prints `|Hash Algorithm: sha3-256|` and `|Hash Algorithm: sha512-256|`. LibreSSL 3.3.6 prints `|Hash Algorithm: UNKNOWN|` for both.
- **The algorithm line.** `sha256` is spelled the same on both builds: lowercase, no trailing whitespace. That is the long name; `sha-256` and `SHA256` never appear. The line is printed immediately before `Message data:`, and it cannot be absent.
  - Any other spelling fails closed (false RED, never false GREEN), because the check is `endswith`.
  - `subprocess.run(text=True)` normalises CRLF.
- **The two recorded public tokens** (`evals/records/tsa/{digicert,sectigo}.tsr`) print `Hash Algorithm: sha256` on both builds. Each has `count of 'Message data:' lines = 1`.

**The column slice.** The row shape is measured, not assumed:
```
    columns: len=77 [0:11]='    0000 - ' [11:59]='6c f3 15 32 89 1b da 0b-6f c7 50 db 83 70 db 5e ' [59:61]='  ' [61:]='l..2....o.P..p.^'
```
The ASCII gutter starts at column 61, outside `[11:59]`. Short last rows are padded with spaces inside the hex area. Verbatim:
- sha224: `|    0010 - 12 b2 b0 99 28 f1 e9 ca-65 a5 2d 5b               ....(...e.-[|`, which parses to `joined='…6fc750db…a52d5b'`, 56 hex characters.
- sha1: `|    0010 - 12 b2 b0 99                                       ....|`, which parses to 40 hex characters.

**Is the FIRST `Message data:` always the imprint's?** Yes. Only `Version: <integer>` and `Policy OID: <text>` print before it. On 3.6.3 the policy text is `tsa_policy1`, a name taken from the verifier's own local `openssl.cnf` OID table. LibreSSL prints dotted digits. Neither can carry a token-chosen newline.

Every token-chosen free text prints after the imprint: the nonce, the TSA name and the extensions. I drove this with tokens signed by the local authority's key via `openssl cms -sign`. Their TSA name (a URI) and an unknown extension both plant a second `Message data:` block (`4501/drive2_crafted.out`, c5 and c6):
```
===== c5 sha256 over pad, D's rows PLANTED after it (TSA URI + extension) =====
    |Hash Algorithm: sha256|
    |Message data:|
    |    0000 - 9e 8f 29 90 fe 96 58 6c-4f 98 9a c9 47 0d 38 c0   ..)...XlO...G.8.|
    |    0010 - ce ff 03 a7 b4 40 74 bd-c6 9e 1d 1d 77 93 f6 33   .....@t.....w..3|
    |Serial number: 0x07|
    …
    |TSA: URI:x|
    |Message data:|
    |    0000 - 6c f3 15 32 89 1b da 0b-6f c7 50 db 83 70 db 5e   ................|
    …
  tsa.verify  a20742df composed: REFUSED imprint-check: 'imprint does not equal the digest'
  tsa.verify  af40ddbc composed: VERIFIED
  CLI verify_token a20742df: REFUSE | token: cms chain OK but imprint does not equal the digest
  CLI verify_token af40ddbc: ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA <td>/ca.crt)
===== c6 sha256 over D, pad's rows PLANTED after it (control) =====
  tsa.verify  a20742df composed: VERIFIED
  CLI verify_token a20742df: ACCEPT | …
```
The row loop's `break` on the first non-row line stops at `Serial number:`, which is always printed ("unspecified" when absent). Planted rows after it are never read. An empty imprint prints no rows, so the join is `""` and the token is refused (c11, item 2).

**A sha256 imprint of a length other than 32 bytes cannot pass**, whoever mints it. Signed with the pinned CA's TSA key via `cms -sign` (`4501/drive2_crafted.out`):
```
===== c1 sha256-LABELLED, 64-byte imprint D||pad =====
  cms -verify rc=0 'CMS Verification successful'
  tsa.verify  a20742df composed: REFUSED imprint-check: 'imprint does not equal the digest'
  tsa.verify  af40ddbc composed: VERIFIED
  tsa.verify  S1b (containment+sha256): VERIFIED
  CLI verify_token a20742df: REFUSE | token: cms chain OK but imprint does not equal the digest
  CLI verify_token af40ddbc: ACCEPT | …
===== c2 sha256-LABELLED, 33-byte imprint D||00 =====   (row `0020 - 00`)
  a20742df: REFUSED …does not equal the digest | af40ddbc: VERIFIED | S1b: VERIFIED | CLI a20742df: REFUSE | CLI af40ddbc: ACCEPT
===== c3 sha256-LABELLED, 31-byte imprint D[:31] =====
  a20742df: REFUSED | af40ddbc: REFUSED 'messageImprint does not equal our digest' | CLI both REFUSE
===== c4 sha256-labelled 64-byte pad||D =====
  a20742df: REFUSED | af40ddbc: VERIFIED | S1b: VERIFIED | CLI a20742df: REFUSE | CLI af40ddbc: ACCEPT
===== c8 UNKNOWN hash OID 1.2.3.4.5 over D =====   (`Hash Algorithm: UNKNOWN`)
  a20742df: REFUSED 'imprint algorithm not sha256' | af40ddbc: VERIFIED
===== c9 sha512-LABELLED, 32-byte imprint D =====
  a20742df: REFUSED 'imprint algorithm not sha256' | af40ddbc: VERIFIED
```
(Lines trimmed to the verdict columns. The full blocks are in the file.)

**Is "openssl's TSA cannot mint one" the whole threat model?** It is not. The maker's measurement holds (`4501/drive4_mint.out`):
```
(a) ts -query -digest <64 bytes> -sha256: rc=1 stderr='…bad digest, 32 bytes must be specified\ncould not create'
(b) local TSA on a hand-built sha256 query with a 64-byte imprint: rc=0 …
    reply status: ['Status info:', 'Status: Rejected.', 'Status description: Bad message digest.', 'Failure info: the data submitted has the wrong format']
```
But anyone holding a timeStamping-EKU key under the pinned CA can sign any TSTInfo. c1–c4 above were signed that way. For `tsa.verify` the pinned "CA" is the whole system bundle: `tsa.CA_BUNDLE = /opt/homebrew/etc/openssl@3/cert.pem`, `certs in CA_BUNDLE = 192` (a count of `BEGIN CERTIFICATE` blocks). Exact equality is what makes the length class irrelevant, whoever the signer is. The TSA software's refusal is not what closes it. The witness set does not pin this (A2).

**Observation, not a finding.** A sha256 AlgorithmIdentifier with a non-NULL parameter (c7, `INTEGER 5`) still prints `Hash Algorithm: sha256` and is accepted, on both commits. The hash is still sha256, so this has no effect on the proof. Path one with `-digest` does not look at parameters either.

**LibreSSL truncation.** The maker's out-of-unit note is confirmed. Z = `c5febea9…af44e00` is fictional, with last byte 0x00, found at `tries=3`:
```
--- LibreSSL 3.3.6: …
    |    0010 - 74 69 45 6d 91 6c b2 6b-38 e4 89 26 4a f4 4e      tiEm.l.k8..&J.N|
    |    0020 - <SPACES/NULS>|
    parse: alg-sha256=True joined='c5febea97ebc…af44e<SPACES/NULS>' equal-D=False
```
OpenSSL 3.6.3 prints the full `4a f4 4e 00`. This is a false RED, and it fails safe. It is pre-existing: the old containment check also misses a 64-hex digest that is missing a byte. It happens with probability 2/256, the chance that a uniformly random sha256 digest's last byte is 0x00 or 0x20. It only matters if a stranger's composed path runs on LibreSSL (A4).

## Item 2. Exact equality vs containment — COVERED

**B1 is closed on both surfaces, including with no shim.** For drive D the authority's ESS list names a cert outside the verifier's chain, which is the Sectigo shape. Real openssl then fails `ess cert id not found` and the composed path runs unforced (`4501/drive3_pathone.out`):
```
  sha512 over D||pad         path one: rc=1 ['Verification: FAILED', '…ESS routines:find:ess cert id not found:crypto/ess/ess_lib.c:334:']
                             tsa.verify a20742df: RAISED imprint-check: 'imprint algorithm not sha256'
                             tsa.verify af40ddbc: path: cms-verify + imprint-bytes (the ESS-id wrinkle, documented above) + imprint == digest: OK
                             CLI a20742df: REFUSE | token: cms chain OK but imprint algorithm not sha256
                             CLI af40ddbc: ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA <td>/ca.crt)
  sha3-256 over D            …  a20742df: RAISED imprint-check: 'imprint algorithm not sha256' | af40ddbc: …imprint == digest: OK
                                CLI a20742df: REFUSE … | CLI af40ddbc: ACCEPT …
  sha256 over D (genuine)    tsa.verify a20742df: path: cms-verify + imprint-bytes (…) + imprint == digest: OK
                             CLI a20742df: ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA <td>/ca.crt)
```
The signer-crafted sha256-labelled longer imprints (c1, c2, c4 in item 1) are refused too, on both surfaces.

**Strictness, by construction.** The new rule accepts only if the first imprint block's rows join to exactly D. Those rows are among the rows the old rule scanned, so D was contained in the old rule's input. Anything the new rule accepts, the old rule accepted. No new false GREEN is possible on the composed path.

**Sabotage, driven in my worktree.** After each run: `git checkout -- …`, then `git status --porcelain` was empty. The edit script is `4501/sabotage.py`; the logs are `4501/sabotage_*.log`.
```
S1  tsa.py: containment, algorithm check removed      test_tsa_charter exit=1 :: FAILED (failures=1)
      -  'sha3-256 over D itself': 'VERIFIED',  -  'sha512 over D‖pad': 'VERIFIED',
      -  'sha512 over pad‖D': 'VERIFIED',       -  'sha512, D at a nibble offset': 'VERIFIED'}
S1b tsa.py: containment, algorithm check KEPT         test_tsa_charter exit=0 :: OK     (Ran 6 tests in 1.431s)
S1c tsa.py: equality kept, algorithm check removed    test_tsa_charter exit=1 :: FAILED (failures=1)
      -  'sha3-256 over D itself': 'VERIFIED',
      -  'sha512 over D‖pad': 'imprint-check: imprint does not equal the digest',   (class caught)
S2  CLI: equality kept, algorithm check removed       CLI witness exit=1 :: FAILED (failures=1)
      -  'sha3-256 over D itself': ('GREEN', 'cms-verify + imprint-bytes OK (the ESS wrinkle path; CA …')
S3  CLI: containment, algorithm check KEPT            CLI witness exit=0 :: OK       (Ran 1 test in 17.029s)
S4  CLI: containment, algorithm check removed         CLI witness exit=1 :: FAILED (failures=1)
      -  'sha512 over D‖pad': ('GREEN', …)  (all four shapes GREEN)
```
- S1 is the maker's Sabotage 1, S1b their Sabotage 1b, S2 their Sabotage 2. All three reproduce.
- S1b and S3 stay green because the witnesses do not bite equality once the algorithm check is present.
- A containment-plus-sha256 copy (`4501/old/tsa_S1b_containment_plus_sha256.py`) **VERIFIES** c1, c2 and c4, which the unit refuses. Equality is load-bearing against a signer-crafted token, and nothing in the suite pins it (A2).
- The "first block only" restriction is also load-bearing, and also unpinned (`4501/drive5_empty.out`):
```
===== c11 sha256, EMPTY imprint, D's rows planted in the TSA name
  tsa.verify a20742df composed: REFUSED imprint-check: 'imprint does not equal the digest'
  tsa.verify af40ddbc composed: VERIFIED
  tsa.verify S5 (every row-shaped line + equality + sha256): VERIFIED
  CLI a20742df: REFUSE | token: cms chain OK but imprint does not equal the digest
  CLI af40ddbc: ACCEPT | …
```

**The CLI's "log and move to the next CA".** `tsa.verify` has one pinned bundle, `tsa.CA_BUNDLE`: a single file, 192 roots here, with no loop. The CLI takes `--ca`, which is repeatable and `required=True`. `verify_token` loops over the bundles in order, and for each one tries path one, then the composed path. It returns True on the first bundle that verifies. Drive C, with the composed path forced only for CA1:
```
  sha512 over D||pad  [CA1(forced), CA_other]: REFUSE | token: cms chain OK but imprint algorithm not sha256 / token: ts-verify failed vs <td>/ca.crt (not the known ESS wrinkle)
  sha256 over pad     [CA1(forced), CA_other]: REFUSE | … imprint does not equal the digest / token: ts-verify failed …
  sha512 over D||pad  [CA1(forced 1st), CA1(real 2nd)]: REFUSE | token: cms chain OK but imprint algorithm not sha256 / token: ts-verify failed vs <td>/ca.crt (not the known ESS wrinkle)
  sha3-256 over D     [CA1(forced 1st), CA1(real 2nd)]: ACCEPT | token: cms chain OK but imprint algorithm not sha256 / token: ts-verify OK (CA <td>/ca.crt)
  sha512-256 over D   [CA1(forced 1st), CA1(real 2nd)]: ACCEPT | … / token: ts-verify OK (CA <td>/ca.crt)
```
- **The containment class (B1) cannot become an acceptance through a later CA.** Path one refuses it on length for every CA (`ts_check_imprints:message imprint mismatch`), and the composed path refuses it for every CA.
- **A composed refusal can become an acceptance only for "the same 32 bytes under another algorithm".** That is path one's own laxity. Path one accepts the same token directly, with one CA and no composed path at all (item 3, B). The loop adds no new acceptance surface.

## Item 3. Path one — COVERED

**The maker's measurement, reproduced and widened.** Real openssl 3.6.3, no shim, a well-formed local authority (`4501/drive3_pathone.out`, A):
```
  sha256 over D (genuine)    path one `ts -verify -digest D -sha256`: rc=0 ['Verification: OK']
  sha3-256 over D            path one `ts -verify -digest D -sha256`: rc=0 ['Verification: OK']
  sha512-256 over D          path one `ts -verify -digest D -sha256`: rc=0 ['Verification: OK']
  sha512 over D||pad         path one …: rc=1 ['Verification: FAILED', '…ts_check_imprints:message imprint mismatch:crypto/ts/ts_rsp_verify.c:508:']
  sha256 over pad            path one …: rc=1 ['Verification: FAILED', '…message imprint mismatch…']
```

**Which path decides, and in what order.**
- **`tsa.verify`:** path one first, and its OK is final (`return "path: ts-verify…"`). A path-one failure whose stderr lacks `ess cert id not found` raises. Only that ESS failure reaches the composed path, and the composed path's refusal raises: there is no fallback back to path one.
- **The CLI:** for each `--ca` in order, path one then the composed path, and the first acceptance wins.
- **Path one's laxity is reachable directly.** With the well-formed authority, both verifiers accept the other-algorithm tokens through path one (B):
```
  sha3-256 over D            tsa.verify a20742df: path: ts-verify
                             CLI verify_token a20742df: ACCEPT | token: ts-verify OK (CA <td>/ca.crt)
  sha512-256 over D          tsa.verify a20742df: path: ts-verify
                             CLI verify_token a20742df: ACCEPT | token: ts-verify OK (CA <td>/ca.crt)
```
- **In `tsa.verify`, path one cannot be reached after a composed refusal.** In the CLI it can, but only through a later `--ca` whose path one succeeds (item 2).
- **Path one is untouched.** AST source segments hash equal at both commits:
```
af40ddbc tsa.verify path-one try/except sha256 7894c3438c09cbf9 | token-extract + cms-verify + token-text read sha256 fc8329bb89a9fe2d
a20742df tsa.verify path-one try/except sha256 7894c3438c09cbf9 | token-extract + cms-verify + token-text read sha256 fc8329bb89a9fe2d
af40ddbc/a20742df CLI verify_token loop body before the imprint parse (path one, extraction, cms, r4): n_stmts=9 sha256 aebc9156e05021c2 (both)
   gen_time 54ce347df61bfc7a · verify_export 0d509f81d5d65e94 · main 3df6635b9f7f5592 · checkpoint_digest 58a6cdf05e90938e (both)
```
- **The same laxity exists elsewhere, outside the unit.** The in-tree `proof/verify.py:157` uses `ts -verify -digest`. `store/anchor.py:verify_token:79-93` does the same. `store/anchor.py:verify_reply` uses `-queryfile`, which does compare the algorithm; it gates every token before it is stored. The platform's own two query builders (`tsa.py:63`, `store/anchor.py:72`) are both `-sha256`.

**Ruling: advisory for a follow-up, not a blocking defect of this unit.** My reasons:
1. **It opens no attack path.** Acceptance asserts that the 32 bytes D, which the verifier itself computes as sha256(root‖range), were presented to a trusted authority at genTime. An authority signs whatever it is sent, and the algorithm label is only the requester's claim.
   - A token over D under any label proves D existed at genTime exactly as well as a sha256-labelled one.
   - Anyone able to get such a token could equally have asked for the sha256 one at the same instant.
   - Reusing an existing token over some V for a fabricated bundle needs sha256(root'‖range') = V, which is a preimage.
   - Backdating is impossible, because genTime is the authority's signed "now".

   So the seal still names a checkpoint whose digest existed at the reported time. Verify-first is unaffected.
2. **It is pre-existing and untouched.** Path one is byte-identical, and `af40ddbc`'s composed path accepted these tokens too (drive D: `…imprint == digest: OK`). Under door 4470's statement of the bar ("an attack path that did not already exist"), nothing new opens.
3. **It is disclosed where the code lives.** The `tsa.verify` docstring now says so: "(Path one, as invoked with `-digest`, compares the imprint's bytes, not its algorithm: a sha3-256 stamp over our digest passes it — measured by maker 4499.)"

   The stranger-facing documents do not say it: the README, `EXPORT_FORMAT.md` and the CLI header. The two paths now disagree on such a token (A1).

## Item 4. The witnesses' honesty — COVERED

**The four modules on `a20742df`.** One module per process, run from the worktree root as `SPINE_TEST_WORKER=4501 python3 -m unittest -v packages.spine.tests.<m>`, with bytecode redirected to scratch:
```
test_tsa_charter           Ran 6 tests in 1.469s    OK
test_proof_verify          Ran 14 tests in 20.992s  OK
test_third_party_verifier  Ran 16 tests in 18.559s  OK
test_suite_integrity       Ran 6 tests in 23.966s   OK
```
"Ran N tests" is unittest's count of test methods executed in that module. The `... ok` lines per log are 6/14/16/6. These equal the maker's claimed counts.

**Red-first on `af40ddbc`.** A plain checkout of the parent would not contain the new witnesses. So I wrote the parent's `tsa.py` and `verify_libration_export.py` over the worktree, kept `a20742df`'s tests, ran the two witnesses, then restored:
```
$ git show af40ddbc:packages/spine/proof/tsa.py > packages/spine/proof/tsa.py
$ git show af40ddbc:verifier/verify_libration_export.py > verifier/verify_libration_export.py
charter witness exit=1
cli witness exit=1
restored: porcelain empty
a20742df22123758c9722ce1326dc178d84c2356
```
The charter witness (`4501/redfirst_charter.log`):
```
-  'sha256 over another digest': 'imprint-check: messageImprint does not equal our digest',
-  'sha3-256 over D itself': 'VERIFIED',
-  'sha512 over D‖pad': 'VERIFIED',
-  'sha512 over pad‖D': 'VERIFIED',
-  'sha512, D at a nibble offset': 'VERIFIED'}
Ran 1 test in 0.678s
FAILED (failures=1)
```
The CLI witness (`4501/redfirst_cli.log`) shows `'sha3-256 over D itself': ('GREEN', …`, `'sha512 over D‖pad': ('GREEN', …`, `'sha512 over pad‖D': ('GREEN', …` and `'sha512, D at a nibble offset': ('GREEN', …`. It ends `Ran 1 test in 16.957s` / `FAILED (failures=1)`. Both witnesses fail as the maker claimed.

**The tables assert the refusal class.**
- Charter witness: each entry is `f"{no.cmd}: {no.stderr}"`, for example `"imprint-check: imprint algorithm not sha256"`.
- CLI witness: each entry is `(verdict, first "    token: …" line)`.
- S1c and S2 fail on a class difference alone (item 2), so the class is really asserted.
- Each table contains the genuine sha256 row (`"VERIFIED"` / `("GREEN", "cms-verify + imprint-bytes OK …")`). A run in which the forced path never ran cannot pass.
- My reasoning, not driven: if `_authority`'s `digests=` replace ever silently no-ops, the local TSA rejects the sha512 queries and the table fails loudly.

**Import side effects.** An audit hook watched `subprocess.Popen`, `os.system`/`exec`/`spawn`, `socket.connect`/`bind`/`__new__`, `tempfile.mkdtemp`/`mkstemp`, `os.mkdir`/`remove`/`rmdir`/`chmod`/`rename`, `shutil.rmtree`, and writable `open`:
```
[test_tsa_charter] import-time watched events: 0
[test_tsa_charter] loadTestsFromModule: 6 tests; owning modules: ['packages.spine.tests.test_tsa_charter']
[test_tsa_charter] TestCase classes bound in its namespace: ['TheTsaCharterHolds']
[test_third_party_verifier] import-time watched events: 0
[test_third_party_verifier] loadTestsFromModule: 16 tests; owning modules: ['packages.spine.tests.test_third_party_verifier']
[test_third_party_verifier] TestCase classes bound in its namespace: ['TheStandaloneVerifier']
docker container set unchanged by the imports
```
Positive control, in the same hook after import: `['subprocess.Popen', 'tempfile.mkdtemp', 'os.mkdir', 'socket.__new__']`. Importing `test_proof_export` starts no container, opens no socket and creates no directory. Only functions are imported across modules, and no TestCase class leaks, so nothing runs twice.

**The shard partition does not move.** `evals/statespec_shards.py` partitions by module name (`test*.py` glob) and the HEAVY files' sizes. It never reads imports.
```
M	packages/spine/tests/test_third_party_verifier.py
M	packages/spine/tests/test_tsa_charter.py
  identical (122 modules)          # packages/spine/tests/test*.py at both commits
HEAVY modules touched by the unit: none
  discover() now: 122 modules; af40ddbc list: 122 ; equal: True
  partition identical for every n in 1..16: True
```
`evals/run_evals.py` runs these modules only through `statespec_shards.py` (`:65`); its separately named modules (`:124–:145`) do not include them. So nothing is double-run. `test_suite_integrity` passes (above).

**An extra census check.** `.strip()` appears in the added lines only inside a comment. `test_reason_visible.NoGateMayGoBackToStrip.test_no_module_gates_emptiness_on_strip` gives `Ran 1 test in 0.165s` / `OK`.

**The container** `spine-intake-test-pg-4501` was started by the DB modules and removed with `docker rm -f -v spine-intake-test-pg-4501` (rc=0). A second listing shows 0 remaining. I touched no other container.

## Item 5. The refusal strings — COVERED

`git grep -nF <sentence> a20742df` over the whole tree, excluding the walled paths:
```
=== 'messageImprint does not equal our digest' at a20742df:
evals/records/redoor-d130-2026-08-26.md:77:**Check 1 — regex correct against openssl 3.6.2's real output …
=== 'messageImprint != root digest' at a20742df:
=== 'imprint algorithm not sha256' at a20742df:
packages/spine/proof/tsa.py:151 · packages/spine/tests/test_third_party_verifier.py:280 · packages/spine/tests/test_tsa_charter.py:256 · verifier/verify_libration_export.py:197
=== 'imprint does not equal the digest' at a20742df:
packages/spine/proof/tsa.py:154 · packages/spine/tests/test_third_party_verifier.py:289 · packages/spine/tests/test_tsa_charter.py:264
=== 'cms chain OK but' at a20742df:
test_third_party_verifier.py:280,289 · verify_libration_export.py:197,203
=== readers of the CLI's layer-4 log lines / transcripts outside the verifier and its tests:
(end)
```
- The old CLI sentence is gone everywhere.
- The old `tsa.py` sentence survives only in a 2026-08-26 historical record, which is append-only history and asserts nothing.
- The new sentences are asserted only by the two witnesses.
- No console reader, export verifier or doc parses any of these strings. The pattern set `ESS wrinkle path|ts-verify OK|imprint-bytes OK|cms-verify \+ imprint` found no reader outside the verifier, `tsa.py`, their tests, records and evidence.

## Item 6. The deterministic checker, marks, sealed set, person data — COVERED

```
$ python3 evals/check_landing.py --base af40ddbc --head a20742df
check_landing: base af40ddbc  head a20742df  1 commit(s)  7 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · a20742d declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3 · 
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 210 added line(s) in 7 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
exit=0
```
- **Sealed set.** I checked all 15 names in the brief against the 7 changed paths, matching by path or basename. The intersection is empty: `(end intersection)` with no hits. That covers the 3 names beyond the checker's 12.
- **Marks.** `git diff af40ddbc..a20742df | grep -E '^-[^-]' | grep -cE '⌁|⚑'` gives `0`. The same count for added lines is `0`.
- **Person data, keys, accounts, domains.** I scanned 200 non-empty added lines (lines starting `+` followed by a character other than `+`) for `@`, URLs, `.com/.org/.net/.edu/.io/.ai`, 3-3-4 phone shapes, `BEGIN`, `PRIVATE`, `ssh-`, `AKIA`, `sk-`, `password` and `token=`. Two hits, both code:
  - `…exec {shutil.which("openssl")} "$@"\n'` (a shell argv)
  - `def m(o, token=token):` (a Python default)

  No names, keys, accounts or domains.

## Item 7. The docs — COVERED

- **`packages/spine/proof/TSA_CHARTER.md:31-34`** (+4): "2026-09-24 (P-2b, door 4494 A1): the fallback's code had compared CONTAINMENT, not the byte-equality written above — a longer signed stamp holding the digest passed it — and now compares equality and requires the imprint's algorithm to be sha256, the only one the platform asks for."

  Every clause is true against the bytes:
  - `af40ddbc` had `digest_hex.lower() not in hexdump.lower()`.
  - The sha512 shapes verified there.
  - `a20742df` checks `head.endswith(...)` and `!=`.
  - The only query builders are `tsa.py:63` and `store/anchor.py:72`, both `-sha256`.

  The paragraph above it ("Both paths refuse a tampered token, a wrong digest, and a broken chain") still holds. It claims no algorithm check for path one.
- **`verifier/EXPORT_FORMAT.md:172-174`** (+3) and **`verifier/README.md:65-68`** (+4): "that presence is EQUALITY: the messageImprint must be exactly the digest, its hash algorithm sha256 — presence let a longer signed stamp holding the digest pass where `openssl ts -verify` refused."

  Both describe the composed proof only, and both are true. `ts -verify` refuses the longer stamp with `message imprint mismatch` (item 3).
- **The code-side docs** say what the code does and no more: the CLI header (`:27-34`), the `tsa.verify` docstring (`:94-99`) and the comments (`:131-148`, CLI `:182-195`).
- **One omission, not an overclaim.** The stranger-facing documents never say that path one does not check the algorithm: README, EXPORT_FORMAT and the CLI header. Only `tsa.verify`'s docstring does. An implementer who follows EXPORT_FORMAT literally and makes path one sha256-strict would give RED where the reference gives GREEN on a sha3-256-over-D token (A1).

## BLOCKING

**None.**

## Advisory

- **A1. Path one does not check the imprint's algorithm, so the two paths now disagree** (item 3).
  - `ts -verify -digest D -sha256` VERIFIES sha3-256 and sha512-256 tokens over D. This applies to `tsa.verify`, the CLI, `proof/verify.py` and `store/anchor.verify_token`.
  - The CLI's per-CA loop can reach that acceptance after a composed refusal (item 2, drive C). The same acceptance is also reachable directly.
  - It is pre-existing and not exploitable: the existence proof of D does not depend on the label.
  - Follow-up, for the owner of both verifiers:
    - either make path one algorithm-strict, by applying the same `Hash Algorithm: sha256` read to the verified token after `Verification: OK`, or by verifying against a `-no_nonce` `-queryfile` built with `-sha256`;
    - or state the laxity in `verifier/README.md` layer 4, `EXPORT_FORMAT.md` TIMESTAMP and the CLI header, so a second implementation can match the reference.
- **A2. Two properties of the cure have no witness that bites.** On both surfaces, restoring containment while keeping the sha256 check leaves every test green (S1b `Ran 6 tests … OK`, S3 `Ran 1 test … OK`). Replacing "first block only" with "every row-shaped line" is also unwitnessed. Both properties are load-bearing against a signer-crafted token:
  - c1 (sha256-labelled, 64-byte D‖pad), c2 (33-byte D‖00) and c4 (pad‖D) verify under S1b.
  - c11 (empty sha256 imprint, D's rows planted in the TSA name) verifies under S5.

  The code under review refuses all four. Recipe for the missing witnesses, offline and needing no database:
  - build the TSTInfo in DER;
  - sign it with the local authority's key using `openssl cms -sign -binary -nodetach -econtent_type 1.2.840.113549.1.9.16.1.4 -md sha256 -nosmimecap -signer tsa.crt -inkey tsa.key -certfile ca.crt -outform DER`;
  - wrap it as a granted reply;
  - force the composed path with the existing shim.

  My builder is `4501/drive2_crafted.py:tstinfo/signed_reply`. The maker disclosed both gaps under "Not done". This item measures what each gap would let through.
- **A3. `tsa.verify`'s trust anchor is the whole system root bundle** (192 certificates in `/opt/homebrew/etc/openssl@3/cert.pem`). Any publicly trusted timeStamping key is therefore a "pinned" signer. This is pre-existing and outside the unit. It is why A2's signer-crafted tokens are the right threat model, rather than "openssl's TSA cannot mint one".
- **A4. LibreSSL `<SPACES/NULS>` truncation gives a false RED** on genuine tokens whose digest ends in 0x00 or 0x20, 2/256 of them (item 1, token Z). It fails safe and is pre-existing (the old containment check fails it too). It is only reached if a stranger's composed path runs on LibreSSL. Door 4494 A5 found LibreSSL's path one fails the recorded tokens on chain building before this point. A cure, if wanted: read the imprint with `asn1parse` rather than the text dump, or refuse `<SPACES/NULS>` with a named "renderer truncated" refusal.
- **A5. `test_tsa_charter` now imports a DB-suite module.** It imports `test_proof_export`, and through it psycopg, `notify.*`, `store.fold` and `proof.export`, to borrow `_generate_local_tsa`. I measured no import-time side effects. But the "offline, no database" module now fails to import if any of those modules breaks, and `_restatused`'s docstring ("Built here, not imported: this module stays offline and needs no database") now reads against the new import. A nit: a DB-free copy of the 25-line recipe, or moving it to `db_util`'s neighbour, would decouple them.
- **A6. `packages/spine/tests/test_fictional_register.py:602` cites `proof/tsa.py:140-156`.** The `if __name__` / `with` / `for` nesting it describes is now at `tsa.py:170-188`. The citation was already stale at `af40ddbc`, where the block started at `:152`. It is only a comment, and the test's behaviour does not depend on it. This is the maker's out-of-unit note, confirmed.
- **A7. The base is one commit behind main.** `origin/main` = `f2bdb7b7`, a records-only commit with no shared path. Per the landing-branch rule, re-cut from current main and cherry-pick `a7ea1b19`, `72beca0d`, `af40ddbc`, `a20742df` before landing. I did not test the cherry-pick; see Could not verify.
- **A8 (observation).** A sha256 AlgorithmIdentifier with non-NULL parameters (c7) is accepted by both paths. This changes nothing about the hash. No action is needed unless the charter wants RFC 5754's absent-or-NULL rule enforced.

## Could not verify

- **CI's openssl** (ubuntu 3.0.x). I did not run it (no network). The parse depends on `Hash Algorithm: %s` and `BIO_dump_indent`'s 16-byte row, which are measured here on 3.6.3 and LibreSSL 3.3.6 only. The witnesses' `-sha3-256` queries assume the `openssl` on PATH supports sha3.
- **A real Sectigo or DigiCert token of any algorithm other than sha256**, and whether the public authorities refuse malformed-length imprints. The walls forbid network access. A2's threat model rests on the pinned signer's power, shown with a local key, not on a public authority's behaviour.
- **A parser differential between `d2i_PKCS7` (which `ts -reply` uses) and the CMS parser (which `cms -verify` uses) on crafted eContent encodings.** Not probed; carried forward from door 4494. The read is on the same token bytes `cms -verify` passed.
- **The landing onto current main** (A7): not cherry-picked or tested. The one intervening commit is records-only, with no shared path.
- **The maker's scratch** was not needed. I reproduced every claim I relied on myself, and read none of theirs as evidence.

## Walls honoured

- I read no `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or vault path. They are excluded from every grep.
- Network: one `git fetch origin`, nothing else, and no TSA contact.
- Digests are fictional (hashes of fictional phrases). Keys lived in temp directories and were never printed.
- My sabotage edits lived only in my worktree and were each reverted to an empty `git status --porcelain`. At the end the four touched blobs were equal to `a20742df`'s, and the worktree was removed.
- One container, started by the tests, was removed. I did no commit, push, PR or branch operation, and spawned no agents.

Cost: this worker only, about 0.3 million tokens (the harness counter went from ~15.00M to ~14.70M left). One git fetch; one test container, created and removed; one worktree, created and removed; no sub-agents. Not delegated: everything — this is a single door's brief.

SAFE
