# DOOR 4506: P-2c. Path one checks the imprint's algorithm on every reader; signer-crafted witnesses; the operator tool's trust anchor pinned; the id-newline forgery closed

**Worker 4506 · Claude Opus 5.5 · door (checker) under ruling 89. I built none of this and spawned no agents.** Written 2026-09-24 13:34 UTC (19:04 IST); the time was read from the clock and converted in Python.
Scratch: `scratchpad/4506/`. It holds the drivers, the outputs, the run logs and the sabotage logs.

## 0. The commit pinned

- **The remote tip matches the pin.** I ran `git fetch origin`, then `git rev-parse origin/claude/p2c-pathone-strict-4505 origin/claude/p1b-cli-row-continue-4503`. It printed `f143af81afdee92f6606e714dc1f05958d5b842e` and `096edf1d720224137f1bf916a71220f438263a97`. I re-checked with `ls-remote` just before writing, and the tip was still `f143af81…`.
- **My worktree.** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4506` was checked out detached at `f143af81`. I used it for the parent run in item 5 and restored it afterwards. It has now been removed: `worktree list | grep -c door-4506` printed `0`.
- **The diff reviewed.** `git diff 096edf1d..f143af81` has 11 files, `778 insertions(+), 166 deletions(-)`. These are exactly the 11 paths the brief names.
- **Commits.** `17b4a13e` is the unit and `f143af81` is the default-certificate-directory fix. Their parent chain is `096edf1d` (P-1b), then `a20742df` (P-2b).
- **Container.** `spine-intake-test-pg-4506` was removed with `docker rm -f -v`. Afterwards `docker ps -a --filter name=spine-intake-test-pg-4506 -q | wc -l` printed `0`.
- **Walls.** Every grep excluded the walled paths. I never opened any walled path, including the one named in the maker's disclosed slip. No sealed file was edited, and nothing was committed or pushed. The only network use was `git fetch origin` and `git ls-remote`. My sabotage edits were reverted, and porcelain was asserted empty after each one.

## 1. The verdict in brief

**SAFE.** I found no blocking defect. Each claim below was driven by me, not taken from the maker's report.
- **Algorithm read.** All four readers now refuse sha3-256 and sha512-256 tokens minted by the local authority, with the class `imprint algorithm not sha256`. They also refuse a signer-crafted token with an unknown algorithm, and a genuine sha256 token whose `Hash Algorithm:` line was removed or re-spelled. Genuine sha256 tokens are accepted.
- **The read is of the signed token.** A sha3-256 token whose reply carries a planted `Hash Algorithm: sha256` in its unsigned status is refused. The same planted reply read without `-token_out` would have passed.
- **Trust anchor.** With `SSL_CERT_FILE` and `SSL_CERT_DIR` trusting only a second, differently named authority, that authority's token is refused on path one and on the forced fallback, in both `tsa.verify` and the CLI. It is also refused in-tree and in `store/anchor`. Every `cms -verify` in both files carries `-no-CApath -no-CAstore`.
- **The id rule.** On 20 id shapes × 2 placements, the two verifiers agree and never print forged text. `café-1`, in both precomposed and decomposed form, stays GREEN and is printed. The UNUSABLE line is capped at three named rows.
- **Red-first.** Reproduced on the parent's own product code with no adapter: sha3-256 and sha512-256 were `VERIFIED` or `ACCEPT` on path one on every reader, and the CLI loop accepted on the second bundle.
- **Test runs.** All 10 modules are green on `f143af81`, including the three the maker did not run. `check_landing` is clean.
- **Advisories.** Nine are listed below. The most useful:
  - A1: without `--ca`, the chartered act stamps (egress) before it finds it has no CA.
  - A2: the CLI's path-one `return False` has no witness that bites. It makes no difference to any verdict, only to the log transcript.
  - A4: on LibreSSL the tool fails closed without saying why.

## Item 1 — The algorithm read: COVERED

**My own driver** is `scratchpad/4506/d1/driver1.py`, with output in `driver1.out`.
- **Setup.** The authority was built with `_generate_local_tsa(td, digests=WIDE)`. I minted the tokens myself with `openssl ts -query … -<alg> -cert` and `ts -reply -config tsa.cnf`, using OpenSSL 3.6.3.
- **Recording.** A recording `openssl` shim sits in front of every reader. Where a leg's openssl is the one on `PATH` (in-tree and anchor), the shim is put first on `PATH`.
- **The pin.** `SPINE_TSA_CA` is the local CA, and `CA_BUNDLE` is `None`.

Output, verbatim (trimmed to three token rows plus the probes):
```
openssl: OpenSSL 3.6.3 9 Jun 2026 (Library: OpenSSL 3.6.3 9 Jun 2026)
===== genuine sha256 over D
  tsa.verify, path one (pin CA)        -> VERIFIED path: ts-verify
                                          calls: ['ts -verify [CA]', 'ts -reply -text']
  tsa.verify, composed forced          -> VERIFIED path: cms-verify + imprint-bytes (the ESS-id wrinkle, documented above)
                                          calls: ['ts -verify [CA]', 'ts -reply -out', 'cms -verify [CA] -no-CApath -no-CAstore', 'ts -reply -token_in -text']
  CLI --ca CA, path one                -> ACCEPT | token: ts-verify OK (CA <CA>)
  CLI --ca CA, composed forced         -> ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA <CA>)
  CLI --ca COPY(forced) --ca CA        -> ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA <COPY>)
  in-tree _token_refusal               -> VERIFIED
  store/anchor token_refusal           -> VERIFIED
  store/anchor verify_token (bool)     -> True
===== sha3-256 over D (minted)
  tsa.verify, path one (pin CA)        -> REFUSED cmd=ts-verify stderr='imprint algorithm not sha256'
                                          calls: ['ts -verify [CA]', 'ts -reply -text']
  tsa.verify, composed forced          -> REFUSED cmd=imprint-check stderr='imprint algorithm not sha256'
                                          calls: ['ts -verify [CA]', 'ts -reply -out', 'cms -verify [CA] -no-CApath -no-CAstore', 'ts -reply -token_in -text']
  CLI --ca CA, path one                -> REFUSE | token: ts-verify OK but imprint algorithm not sha256
                                          calls: ['ts -verify [CA]', 'ts -reply -text']
  CLI --ca CA, composed forced         -> REFUSE | token: cms chain OK but imprint algorithm not sha256
                                          calls: ['ts -verify [CA]', 'ts -reply -out', 'cms -verify [CA] -no-CApath -no-CAstore', 'ts -reply -text']
  CLI --ca COPY(forced) --ca CA        -> REFUSE | token: cms chain OK but imprint algorithm not sha256
                                          calls: ['ts -verify [COPY]', 'ts -reply -out', 'cms -verify [COPY] -no-CApath -no-CAstore', 'ts -reply -text']
  in-tree _token_refusal               -> imprint algorithm not sha256
                                          calls: ['ts -verify [tmpCA]', 'ts -reply -text']
  store/anchor token_refusal           -> imprint algorithm not sha256
                                          calls: ['ts -verify [CA]', 'ts -reply -text']
  store/anchor verify_token (bool)     -> False
===== sha512-256 over D (minted)
  (identical to sha3-256, row for row)
===== sha3-256 token, reply statusString planted 'Hash Algorithm: sha256\nMessage data:'
  (identical to sha3-256, row for row: every reader refuses, class `imprint algorithm not sha256`)
===== genuine sha256 over D   [text rewrite ('Hash Algorithm: sha256\n', '')]
  tsa.verify, path one (pin CA)        -> REFUSED cmd=ts-verify stderr='imprint algorithm not sha256'
  … every leg REFUSED / REFUSE with `imprint algorithm not sha256`; store/anchor verify_token (bool) -> False
===== genuine sha256 over D   [text rewrite (…, 'Hash Algorithm: SHA256\n')]   … every leg refused, same class
===== genuine sha256 over D   [text rewrite (…, 'Hash Algorithm: sha-256\n')]  … every leg refused, same class
===== genuine sha256 over D   [text rewrite (…, 'Hash Algorithm: sha256 \n')]  … every leg refused, same class
===== genuine sha256 over D   [text rewrite (…, 'Hash algorithm: sha256\n')]   … every leg refused, same class
===== crafted, UNKNOWN oid 1.2.3.4 over D      … every leg refused, `imprint algorithm not sha256`
===== crafted, sha256 over D (control)         … every leg VERIFIED / ACCEPT / True
```
(The text rewrite applies only to the `-token_out -text` read. The "UNKNOWN oid" token was signed with the authority's own key by the charter's `_crafted` recipe, which includes `-cades`.)

**Does the planted-status leg have teeth?** Yes (`d1/teeth.py`). The reader's own partition was run on the same planted reply, with and without `-token_out`:
```
[] head ends sha256: True
['-token_out'] head ends sha256: False
ts -verify on planted sha3 reply: 0 Verification: OK
```
A reader of the reply's text would have accepted this sha3-256 token. Every reader reads the token's text.

**Raw argv** (`d1/rawargv.py`, verbatim). This confirms `-token_out` on every text read, and that the order matches the maker's `drive_order.out`:
```
tsa.verify via openssl
   ts -verify -digest 673fce3c…1add8 -sha256 -in <td>/r.tsr -CAfile <td>/ca.crt
   ts -reply -in <td>/r.tsr -token_out -text
CLI via openssl
   ts -verify -digest 673fce3c…1add8 -sha256 -in <tmp>/resp.tsr -CAfile <td>/ca.crt
   ts -reply -in <tmp>/resp.tsr -token_out -text
tsa.verify via openssl-ess
   ts -verify -digest 673fce3c…1add8 -sha256 -in <td>/r.tsr -CAfile <td>/ca.crt
   ts -reply -in <td>/r.tsr -token_out -out <tmp>/token.der
   cms -verify -inform DER -in <tmp>/token.der -CAfile <td>/ca.crt -no-CApath -no-CAstore -purpose timestampsign -out /dev/null
   ts -reply -in <tmp>/token.der -token_in -token_out -text
CLI via openssl-ess
   ts -verify … -CAfile <td>/ca.crt
   ts -reply -in <tmp>/resp.tsr -token_out -out <tmp>/token.der
   cms -verify -inform DER -in <tmp>/token.der -CAfile <td>/ca.crt -no-CApath -no-CAstore -purpose timestampsign -out /dev/null
   ts -reply -in <tmp>/resp.tsr -token_out -text
in-tree _token_refusal
   ts -verify -digest 673fce3c…1add8 -in <tmp>/token.tsr -CAfile <tmp>/ca.crt
   ts -reply -in <tmp>/token.tsr -token_out -text
anchor.token_refusal
   ts -verify -digest 673fce3c…1add8 -in <tmp>/resp.tsr -CAfile <td>/ca.crt
   ts -reply -in <tmp>/resp.tsr -token_out -text
```
The call orders reproduce `drive_order.out`:
- `tsa.verify`: path one, then the algorithm read. The composed path runs only after the ESS error, and there the algorithm is checked before equality.
- CLI: per bundle, path one, then the algorithm read. On the ESS error: `ts -reply -out`, `cms -verify`, then the text read.

**End to end through a real bundle** (`d4/door_tpv.py` `test_door_1…`, output in `door_tpv.out`). An authority widened with `WIDE` stamped the fixture's own checkpoint digest, and that token replaced `tsa1_ref`:
```
--- sha256: CLI exit 0
   CLI|     token: ts-verify OK (CA …/ca.crt)
   CLI| GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED …
--- sha3-256: CLI exit 1
   CLI|     token: ts-verify OK but imprint algorithm not sha256
   CLI| RED [timestamp]: card 5b21c7d0-… — the RFC-3161 token does not verify over the root+range digest against your CA bundle(s), by either
   CLI| unverified: checkpoint d1368547-… [timestamp] over card 5b21c7d0-…'s root
   in-tree| ok=False failed_layer=timestamp detail=['card 5b21c7d0-…: the RFC-3161 token does not verify over the root+range digest against the pinned CA', "unverified: checkpoint d1368547-… [timestamp] over card 5b21c7d0-…'s root"]
--- sha512-256: CLI exit 1   (identical to sha3-256)
```

**Code read** (`git diff 096edf1d..f143af81`):
- `tsa.py` `_signed_imprint`: `head.endswith("\nHash Algorithm: sha256")` over the text before the first `\nMessage data:\n`.
- The same predicate appears in the CLI's `signed_imprint`, in `verify.py` `_token_refusal` and in `anchor.py` `token_refusal`.
- Only fixed-form lines (`Version:`, `Policy OID:`) precede that line in openssl's TSTInfo rendering, so the line tested is openssl's own rendering of the signed algorithm.

## Item 2 — The CA loop: COVERED

My driver is `d2/loop.py`, with output in `d2/loop.out`. Authority A was widened; authority B is named "Door Other TSA". A recording shim can force the ESS error, or an extraction failure, for B only. Verbatim:
```
sha256    --ca B --ca A (B: path-one chain failure)          -> ACCEPT | token: ts-verify failed vs <B> (not the known ESS wrinkle) / token: ts-verify OK (CA <A>)
                                                                calls: ['ts -verify [B]', 'ts -verify [A]', 'ts -reply -text']
sha256    --ca B(forced ESS) --ca A (B: cms chain failure)   -> ACCEPT | token: cms-verify failed vs <B> / token: ts-verify OK (CA <A>)
                                                                calls: ['ts -verify [B]', 'ts -reply -out', 'cms -verify [B]', 'ts -verify [A]', 'ts -reply -text']
sha256    --ca B(forced ESS, extraction fails) --ca A        -> ACCEPT | token: could not extract token from reply / token: ts-verify OK (CA <A>)
sha3-256  --ca B --ca A (B: path-one chain failure)          -> REFUSE | token: ts-verify failed vs <B> (not the known ESS wrinkle) / token: ts-verify OK but imprint algorithm not sha256
sha3-256  --ca B(forced ESS) --ca A (B: cms chain failure)   -> REFUSE | token: cms-verify failed vs <B> / token: ts-verify OK but imprint algorithm not sha256
sha3-256  --ca B(forced ESS, extraction fails) --ca A        -> REFUSE | token: could not extract token from reply / token: ts-verify OK but imprint algorithm not sha256
```
- **Chain and extraction failures move on to the next `--ca`.**
- **A content refusal returns `False` at once.** In item 1, `CLI --ca COPY(forced) --ca CA` makes calls only against `[COPY]`, and no `ts -verify [CA]` follows.

**Weighing the maker's stated cost: ADVISORY, not a defect.**
- **The text read cannot depend on the CA.** Whether the algorithm is `sha256`, and what the imprint rows are, depend only on the token bytes and the openssl binary. So once a text read refuses, no other `--ca` can change what that read says.
- **The one CA-dependent case.** Bundle 1 goes composed (the ESS error) and its equality read mis-renders a genuine token, while bundle 2's path one (openssl's own byte compare) would pass.
- **The only known mis-rendering renderer is LibreSSL** (door 4501 A4). On LibreSSL the composed path now stops earlier, at `cms -verify` (item 6). That is logged `cms-verify failed vs <CA>`, a chain-class failure that moves on, so the "not retried" stop is unreachable there.
- **On OpenSSL 3.6.3 no genuine sha256 token was refused**, in any leg of items 1–3.
- **The direction is fail-safe:** a refusal, never an acceptance. It is documented in EXPORT_FORMAT's P-2c paragraph.

**Sabotage D3** (the CLI's path-one algorithm refusal changed from `return False` to `continue`) stays green:
```
D3-cli-loop-reads-on         test_tsa_charter           rc=0 Ran 8 tests in 4.577s OK :: []
```
This mutant gives the same verdict, because every later bundle's path one refuses on the same text read. Only the transcript differs, so it is not a security gap (A2).

## Item 3 — The trust anchor: COVERED

My driver is `d3/anchor_drive.py`, with output in `d3/anchor_drive.out`.
- **The pin** is `CN=Export TSA CA` (`SPINE_TSA_CA`).
- **The "system" trusts ONLY `CN=Door Foreign TSA CA`:** `SSL_CERT_FILE` is its CA, and `SSL_CERT_DIR` holds its hashed link.

Verbatim, `<other>` substituted:
```
== teeth: the environment does make openssl trust the other authority where defaults are read
  cms -verify theirs -CAfile PIN (no flags)               rc=0 CMS Verification successful
  cms -verify theirs -CAfile PIN -no-CApath -no-CAstore   rc=4 806139FC01000000:error:17000064:CMS routines:cms_signerinfo_verify_cert:certific
  ts -verify theirs -CAfile PIN (no flags) rc=1 Verification: FAILED
== the four readers, SSL_CERT_FILE/SSL_CERT_DIR trusting ONLY 'Door Foreign TSA CA'; pin = Export TSA CA
  path one         ours   tsa.verify -> VERIFIED path: ts-verify
                          CLI --ca PIN -> ACCEPT | token: ts-verify OK (CA <PIN>)
  path one         theirs tsa.verify -> REFUSED ts -verify: 806139FC01000000:error:17800064:time stamp routines:ts_verify_cert:cer
                          CLI --ca PIN -> REFUSE | token: ts-verify failed vs <PIN> (not the known ESS wrinkle)
  composed forced  ours   tsa.verify -> VERIFIED path: cms-verify + imprint-bytes (the ESS-id wrinkle, documented above)
                          CLI --ca PIN -> ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA <PIN>)
  composed forced  theirs tsa.verify -> REFUSED cms -verify: 806139FC01000000:error:17000064:CMS routines:cms_signerinfo_verify_cer
                          CLI --ca PIN -> REFUSE | token: cms-verify failed vs <PIN>
  in-tree _token_refusal ours   -> VERIFIED
  anchor.token_refusal   ours   -> VERIFIED
  in-tree _token_refusal theirs -> ts-verify failed
  anchor.token_refusal   theirs -> ts-verify failed
== no pin, no override
   env={} -> anchor: no pinned CA: set SPINE_TSA_CA or SPINE_LOCAL_TSA_DIR, or override with --ca
   env={'SPINE_TSA_CA': ''} -> anchor: no pinned CA: set SPINE_TSA_CA or SPINE_LOCAL_TSA_DIR, or override with --ca
   env={'SPINE_TSA_CA': '', 'SPINE_LOCAL_TSA_DIR': ''} -> anchor: no pinned CA: set SPINE_TSA_CA or SPINE_LOCAL_TSA_DIR, or override with --ca
== pinned_ca() resolution
   ['SPINE_LOCAL_TSA_DIR'] -> <pinned>/ca.crt
   ['SPINE_LOCAL_TSA_DIR', 'SPINE_TSA_CA'] -> <other>/ca.crt
== override logs
LOG WARNING tsa: CA OVERRIDE — verifying against <other>/ca.crt, not the pin (SPINE_TSA_CA / SPINE_LOCAL_TSA_DIR)
   theirs under override -> path: ts-verify
```
- **The environment has teeth.** A flagless `cms -verify` does trust the other authority. Every reader refuses it on both paths.
- **No openssl runs without a pin.** The no-pin legs set `tsa.OPENSSL=/nonexistent/openssl` and got the `anchor:` class, not a `FileNotFoundError`, so the refusal came before any openssl call.

**Grep of every `cms -verify`** (`git grep -A3 '"cms"' -- packages/spine verifier`):
```
packages/spine/proof/tsa.py:178:            [OPENSSL, "cms", "-verify", "-inform", "DER", "-in",
packages/spine/proof/tsa.py-179-             str(token), "-CAfile", ca, "-no-CApath", "-no-CAstore",
verifier/verify_libration_export.py:261:                [openssl, "cms", "-verify", "-inform", "DER", "-in",
verifier/verify_libration_export.py-262-                 str(token), "-CAfile", str(ca), "-no-CApath", "-no-CAstore",
```
- **No `cms -verify` without the flags.** The only other `cms` call is `cms -sign` in the test.
- **No system path in any reader.** `git grep` for `cert.pem|/etc/ssl|ca-certificates|ca-bundle|SSL_CERT` in `proof/`, `store/` and the CLI finds only a comment at `tsa.py:47` about where CI's openssl lives. Every system-bundle path in the tree now sits in `test_tsa_charter.py`'s `_PUBLIC`, which is used as a named override.

**The callers** (`git grep` over `*.py *.sh *.yml`, walled paths excluded):
- **`tsa.verify`.** Called only by the chartered act (`tsa.py:211-236`, `__main__`) and `test_tsa_charter`. `worker.py:251-252` imports `checkpoint_card, local_tsa_signer, make_query, verify_reply` from `store/anchor`, and none of those changed. Nothing imports `proof.tsa` at boot or in the loop.
- **`anchor.verify_token` / `token_refusal`.** Called only by `test_proof_merkle.py:207-218`, `test_proof_verify.py:636` and `test_tsa_charter`. `worker.py` uses `verify_reply` (unchanged).
- **`verify_export`.** Called by `test_console_ledger`, `test_full_loop_rehearsal`, `test_proof_export`, `test_proof_verify`, `test_third_party_verifier` and `REHEARSAL.md:726` (a doc). Each passes `trusted_ca_pem` explicitly, and none touches `tsa.CA_BUNDLE`.
- **Who can now hit `anchor: no pinned CA`.** Only the chartered act run without `--ca` and without a pin env. There it happens after egress (A1).
- **No script, CI job or runbook runs the act.** I grepped for `python3 … proof/tsa.py` and `-m packages.spine.proof.tsa`.

**The three modules the maker did not run, plus the seven the maker did.** Run by me on `f143af81`, one module per process, `SPINE_TEST_WORKER=4506`, verbatim:
```
HEAD f143af81afdee92f6606e714dc1f05958d5b842e porcelain=[]
test_tsa_charter rc=0 Ran 8 tests in 4.978s OK
test_proof_verify rc=0 Ran 14 tests in 20.816s OK
test_third_party_verifier rc=0 Ran 20 tests in 24.252s OK
test_suite_integrity rc=0 Ran 6 tests in 24.625s OK
test_proof_export rc=0 Ran 2 tests in 16.903s OK
test_walk_join rc=0 Ran 1 test in 17.018s OK
test_full_loop_rehearsal rc=0 Ran 1 test in 17.467s OK
test_proof_merkle rc=0 Ran 2 tests in 16.679s OK
test_worker_seams rc=0 Ran 9 tests in 17.129s OK
test_console_ledger rc=0 Ran 9 tests in 17.307s OK
```
- **Every module that uses the helper is in that list.** The users of `_generate_local_tsa`, by `git grep`: `test_console_ledger`, `test_full_loop_rehearsal`, `test_proof_export`, `test_proof_merkle`, `test_proof_verify`, `test_third_party_verifier`, `test_tsa_charter`, `test_walk_join` and `test_worker_seams`.
- **The re-export and the DB-free claim hold:**
  ```
  DB-ish modules loaded: []
  re-export is the same object: True
  ```

## Item 4 — The id rule: COVERED

My harness is `d4/door_tpv.py` `test_door_4_ids`, over the `TheStandaloneVerifier` fixture, with output in `d4/door_tpv.out`.
- **The ids.** 20 ids, each in two placements: as the only row (its id replaced), and as a copy of the good row inserted first.
- **Per case.** Both verdicts are taken with the fixture's `_verdicts`. "forged" is searched in the CLI's full stdout and in the in-tree detail. Lines are printed with `ascii()`.

Verbatim (trimmed; each non-printable id's inserted-first case printed exactly the same three lines as shown for LF):
```
--- LF                     | the ONLY row (id replaced)   | CLI UNUSABLE       tree UNUSABLE       | agree=True | 'forged' printed=False | stdout lines=1
--- LF                     | copy inserted first          | CLI GREEN          tree GREEN          | agree=True | 'forged' printed=False | stdout lines=4
      'malformed: checkpoint row #0 [checkpoint_id] not printable'
      'anchored: card 5b21c7d0-… at 2026-09-24T13:24:55Z (checkpoint d1368547-…)'
      "unverified: checkpoint #0 [timestamp] over card 5b21c7d0-…'s root"
--- CR / CRLF / U+2028 / U+2029 / U+0085 NEL / VT / FF / U+001E / ESC[2K / U+202E / NUL / NBSP / ZWSP U+200B
    (each: ONLY row -> CLI UNUSABLE tree UNUSABLE, agree=True, 'forged' printed=False, stdout lines=1;
           inserted first -> CLI GREEN tree GREEN, agree=True, 'forged' printed=False, the same three lines)
--- cafe-1 precomposed     | the ONLY row (id replaced)   | CLI GREEN          tree GREEN          | agree=True | 'forged' printed=False | stdout lines=2
      'anchored: card 5b21c7d0-… at 2026-09-24T13:24:55Z (checkpoint caf\xe9-1)'
--- cafe-1 decomposed      | the ONLY row (id replaced)   | CLI GREEN          tree GREEN          | agree=True | 'forged' printed=False | stdout lines=2
      'anchored: card 5b21c7d0-… at 2026-09-24T13:24:55Z (checkpoint café-1)'
--- ascii space | int 7 | empty | arabic   -> GREEN in both, agree=True; printed as 'id with spaces', '7', '#0' (falsy), 'معرف-1'
--- cap n=3: CLI exit 2 stdout='UNUSABLE: the bundle cannot be read (ValueError: no checkpoint row can be read — row #0 [tsa1_ref] null; row #1 [tsa1_ref] null; row #2 [tsa1_ref] null)\n'
             in-tree unusable detail='no checkpoint row can be read — row #0 [tsa1_ref] null; row #1 [tsa1_ref] null; row #2 [tsa1_ref] null'  same=True
--- cap n=4: CLI exit 2 stdout='UNUSABLE: … row #2 [tsa1_ref] null; and 1 more)\n'   in-tree … '; and 1 more'  same=True
--- cap n=10: CLI exit 2 stdout='UNUSABLE: … row #2 [tsa1_ref] null; and 7 more)\n'  in-tree … '; and 7 more'  same=True
--- cap, printable ids: 'UNUSABLE: the bundle cannot be read (ValueError: no checkpoint row can be read — row #0 (checkpoint cp-0) [tsa1_ref] null; row #1 (checkpoint cp-1) [tsa1_ref] null; row #2 (checkpoint cp-2) [tsa1_ref] null; and 2 more)\n'
```
- **The id is never printed through `--explain`.** In the CLI, no `log(` call prints an id or name (`grep -n "log(" verifier/verify_libration_export.py`: only CA paths and fixed text). Ids reach stdout only through `malformed:`, `anchored:` and `unverified:` lines, and there only via `printable()` or the position.
- **The fixture's own witness passes on the tip** (item 3's run, `Ran 20 … OK`). It also asserts that a non-printable id beside a null token is named for `[tsa1_ref] null`, which means the id is asked last.
- **Sabotage D4** (the in-tree id rule removed) goes red:
  ```
  D4-intree-id-rule-dropped    test_third_party_verifier  rc=1 Ran 20 tests in 22.495s FAILED (failures=1) :: ['test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE']
  ```

## Item 5 — Red-first honesty: COVERED

**The literal parent run.** I checked out `096edf1d` in my worktree and laid the tip's tests over it: `git checkout f143af81 -- packages/spine/tests/`. The product files are the parent's. Verbatim:
```
HEAD 096edf1d720224137f1bf916a71220f438263a97 porcelain=[A  packages/spine/tests/local_tsa.py M  packages/spine/tests/test_proof_export.py M  packages/spine/tests/test_third_party_verifier.py M  packages/spine/tests/test_tsa_charter.py ]
test_tsa_charter rc=1 Ran 8 tests in 2.769s FAILED (errors=2)
test_third_party_verifier rc=1 Ran 20 tests in 22.418s FAILED (failures=1)
ERROR: test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE (…)
TypeError: expected str, bytes or os.PathLike object, not NoneType
ERROR: test_the_trust_anchor_is_the_PIN_never_the_system_bundle (…)
TypeError: expected str, bytes or os.PathLike object, not NoneType
FAIL: test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE (…)
```
The id witness's diff on the parent shows the forged line printed: `'(checkpoint x', 'anchored: card baa771de-… at 2001-01-01T00:00:00Z (checkpoint forged)) '` and `True` (forged printed). This matches the maker's literal revert.

**The informative red-first, run directly on the parent's own code with no adapter** (`d5/red_parent.py`, output in `d5/red_parent.out`). To compare like with like, `tsa.CA_BUNDLE` was set to the pin. Verbatim:
```
worktree HEAD 096edf1d720224137f1bf916a71220f438263a97
parent has token_refusal: False | parent tsa.CA_BUNDLE: /opt/homebrew/etc/openssl@3/cert.pem
===== sha3-256 over D
  tsa.verify path one (CA_BUNDLE=pin)  -> VERIFIED path: ts-verify
  tsa.verify composed forced           -> REFUSED imprint-check: imprint algorithm not sha256
  CLI --ca CA path one                 -> ACCEPT | token: ts-verify OK (CA <CA>)
  CLI --ca CA composed forced          -> REFUSE | token: cms chain OK but imprint algorithm not sha256
  CLI --ca COPY(forced) --ca CA        -> ACCEPT | token: cms chain OK but imprint algorithm not sha256 / token: ts-verify OK (CA <CA>)
  in-tree _verify_rfc3161              -> True
  anchor.verify_token                  -> True
===== sha512-256 over D
  (identical to sha3-256)
===== the anchor on the parent
  tsa.verify(ours) with the parent's default CA_BUNDLE -> REFUSED ts -verify
  CLI --ca PIN composed forced, SSL_CERT_DIR trusts the other; THEIR token -> ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA <PIN>)
  tsa.verify CA_BUNDLE=PIN composed forced, same env; THEIR token -> VERIFIED path: cms-verify + imprint-bytes (the ESS-id wrinkle, documented above)
```
The CLI and `tsa` legs fail on the parent as the maker claims, and the same legs refuse on the tip (items 1 and 3).

**Restored.** I then ran `git reset --hard` in my detached worktree and `git checkout f143af81`. Porcelain was empty and HEAD was `f143af81…`.

**My sabotages on the tip.** Each is one replacement asserted to hit once, run in its own process, then `git checkout HEAD --` with porcelain asserted empty:
```
D1-anchor-alg-dropped        test_tsa_charter           rc=1 Ran 8 tests in 4.753s FAILED (failures=1) :: ['test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE']
D2-cli-default-dir-back      test_tsa_charter           rc=1 Ran 8 tests in 4.804s FAILED (failures=1) :: ['test_the_trust_anchor_is_the_PIN_never_the_system_bundle']
D3-cli-loop-reads-on         test_tsa_charter           rc=0 Ran 8 tests in 4.577s OK :: []
D4-intree-id-rule-dropped    test_third_party_verifier  rc=1 Ran 20 tests in 22.495s FAILED (failures=1) :: ['test_an_UNPRINTABLE_checkpoint_id_forges_no_line_and_UNUSABLE_stays_ONE']
restored: porcelain empty; HEAD f143af81afdee92f6606e714dc1f05958d5b842e
```
D3 is discussed in item 2 and A2. The maker's S4 sabotaged the composed-path stop. My D3 sabotaged the path-one stop, which no leg observes.

## Item 6 — LibreSSL: COVERED (graded ADVISORY)

**CLI on the fixture's genuine bundle with `/usr/bin/openssl` = `LibreSSL 3.3.6`** (`d4/door_tpv.py` `test_door_6…`), verbatim, paths trimmed:
```
--- LibreSSL path one ['--explain']: exit 1
          token: ts-verify failed vs …/libration-tpv-tsa-…/ca.crt (not the known ESS wrinkle)
      RED [timestamp]: card 5b21c7d0-… — the RFC-3161 token does not verify over the root+range digest against your CA bundle(s), by either path
      unverified: checkpoint d1368547-… [timestamp] over card 5b21c7d0-…'s root
--- LibreSSL composed forced []: exit 1
      RED [timestamp]: card 5b21c7d0-… — the RFC-3161 token does not verify over the root+range digest against your CA bundle(s), by either path
      unverified: checkpoint d1368547-… [timestamp] over card 5b21c7d0-…'s root
--- LibreSSL composed forced ['--explain']: exit 1
          token: cms-verify failed vs …/libration-tpv-tsa-…/ca.crt
      RED [timestamp]: …
```

**Why** (`d6/lib.py`, verbatim, trimmed):
```
$ /usr/bin/openssl ts -verify -digest 6b6b…1dbf -sha256 -in r.tsr -CAfile ca.crt
  rc=1 out='Verification: FAILED'
  err='…:error:2FFFF065:time stamp routines:CRYPTO_internal:ess signing certificate error:…/libressl-3.3/crypto/ts/ts_rsp_verify.c:300:'
$ /usr/bin/openssl cms -verify -inform DER -in tok.der -CAfile ca.crt -no-CApath -no-CAstore -purpose timestampsign -out /dev/null
  rc=1 out=''
  err='Usage cms [options] cert.pem ...\nwhere options are\n-encrypt       encrypt message\n…'
$ /usr/bin/openssl cms -verify -inform DER -in tok.der -CAfile ca.crt -purpose timestampsign -out /dev/null
  rc=0 out=''
  err='Verification successful'
```

**The parent's CLI on the same LibreSSL** (`d6/lib_cli.py`, the CLI blob `6cf82c81b4` at `096edf1d`):
```
  token 0 (digest ends 3f) LibreSSL path one          -> REFUSE | token: ts-verify failed vs <CA> (not the known ESS wrinkle)
  token 0 (digest ends 3f) LibreSSL composed forced   -> ACCEPT | token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA <CA>)
  (tokens 1 and 2: the same)
```

**Grade: advisory (A4).**
- **The fallback fails closed.** It gives RED [timestamp], exit 1, and a false RED is never an acceptance.
- **The stranger is not told plainly why.** The verdict says the token "does not verify … by either path". Even `--explain` says only `cms-verify failed vs <CA>`, and openssl's usage text, the real reason, is swallowed.
- **The change is reachable only when forced.** LibreSSL 3.3.6's path one fails on this authority's genuine tokens with `ess signing certificate error`, not `ess cert id not found`, so the composed path is never reached naturally. That path-one refusal is the same on the parent and the tip (door 4494 A5 saw the same for the captures).
- **The README already requires 3.x** (`verifier/README.md:12`: `openssl (the ordinary CLI; 3.x)`). But the CLI's default is `shutil.which("openssl")` (`verify_libration_export.py:499`), which on stock macOS is LibreSSL.

## Item 7 — The deterministic checker: COVERED

```
$ python3 evals/check_landing.py --base 096edf1d --head f143af81
check_landing: base 096edf1d  head f143af81  2 commit(s)  11 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · f143af8 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  · 17b4a13 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 778 added line(s) in 11 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
exit=0
```
- **Marks.** Counted with Python over `git diff 096edf1d..f143af81`: `added lines: 778 removed lines: 166`, and `marks ⌁/⚑ on removed: 0 on added: 0`.
- **Sealed set.** `tools/session.py` `SEALED` parsed as a list of 12. `touched sealed: []`.
- **Person data.** My scan of the 778 added lines found email 0, url 0, domain 0 and key-ish 0. The one phone-shaped match was an OID (`"1.2.840.113549.1.9.16.1.4"`), not a phone number. Every id in the tests is a generated uuid or a fictional phrase.
- **Trailers** (`git log -1 --format=%B <c> | git interpret-trailers --parse`). Both `17b4a13e` and `f143af81` carry exactly these three:
  ```
  Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
  ```
- **Nothing was weakened.** The test count went from 6 to 8 (`test_tsa_charter`) and from 19 to 20 (`test_third_party_verifier`). Removed `def test_` lines: `0`. Removed lines carrying assert, fail or skip: `0`. `import subprocess` was removed from `test_proof_export`, and an AST check shows that module no longer uses the name `subprocess`.

## Item 8 — Docs: COVERED (true to the code, with three precision nits: A5, A6, A7)

Each doc claim below was checked against a run or against the code:
- **EXPORT_FORMAT P-2c, algorithm.**
  - "its checkpoint anchors nothing (`unverified: … [timestamp]`; `--explain` says `imprint algorithm not sha256`)": confirmed end to end (item 1, `door_tpv.out`).
  - "`openssl ts -verify` adds nothing of its own": confirmed (item 3 teeth: `ts -verify theirs -CAfile PIN (no flags) rc=1`).
  - The measured leak through `SSL_CERT_DIR`: confirmed (`rc=0 CMS Verification successful` without the flags).
  - "refused whatever other `--ca` bundle is tried": true of the outcome. See A6 for the mechanism on path one.
- **EXPORT_FORMAT P-2c, the id rule.** "Other or Separator … the ASCII space alone passes", asked after the four fields, named by position, three rows then `and <n> more`: all confirmed (item 4; NBSP and ZWSP are malformed, ASCII space is not).
- **EXPORT_FORMAT, the corrected P-1b "before" sentence.** Measured on the pre-P-1b CLI (`a20742df`, extracted to scratch; `d4/door_docs.out`), verbatim, trimmed:
  ```
  every row root_hash null                 a20742df (pre-P-1b)  exit 1 | RED [merkle]: card 24495614-… — no checkpoint carries this card's recomputed Merkle
  every row root_hash null                 096edf1d (P-1b)      exit 2 | UNUSABLE: the bundle cannot be read (ValueError: no checkpoint row can be read — row #0 (checkpoint b9a9ef20-4
  seq_from a numeric string                a20742df (pre-P-1b)  exit 0 | GREEN: 1 anchored card(s); …
  seq_to a float                           a20742df (pre-P-1b)  exit 0 | GREEN: 1 anchored card(s); …
  null root_hash row beside the good one   a20742df (pre-P-1b)  exit 0 | GREEN: 1 anchored card(s); …
  ```
  The sentence is now true: a null `root_hash` was skipped silently, a numeric-string or float seq was coerced and read, and an all-null bundle moved from RED [merkle] (exit 1) to UNUSABLE (exit 2).
- **README.** "Of the checkpoint rows, only a bundle that has some and not one readable is unusable…; no rows at all is `RED [merkle]`" matches the code and door 4504 A4. The layer-4 sentences match the code.
- **CLI header and `verify_token` docstring.** They match the code, except "refused outright" (A6).
- **`verify.py`.** The `VerifyResult` docstring's layers (`canonical`, `chain`, `truncation`, `merkle`, `timestamp`, `coverage`, `unusable`) match `_fail` usage, and the P-2c header paragraph matches.
- **`tsa.py` and `TSA_CHARTER.md`.** The pin, the logged override and "switched off beside it" match the code (item 3). One exception: "the pin the terminal's `verify_export` reads/uses" names a terminal that does not read `SPINE_TSA_CA` in this base or on `origin/main` (A5).

## BLOCKING

**None.**

## Advisory

- **A1. Without `--ca`, the chartered act stamps before it knows it has a CA.** `tsa.py:222-236` calls `stamp(endpoint, tsq, tsr)`, which writes `outdir/<name>.tsr` (default `evals/records/tsa/`). Only then does it call `verify(...)`, which raises `anchor: no pinned CA …` when neither `--ca` nor a pin env is set.
  - The cost: a hand who runs the act the old way spends egress to DigiCert. The act then leaves a freshly overwritten `digicert.tsr` in the working tree, with a stale `.txt` and `DIGEST.txt`, and a traceback.
  - No wrong verdict results, and the act is "run by a hand, never a gate". The cure is one line: resolve `CA_BUNDLE or pinned_ca()` before the loop and exit with the message, or make `--ca` required in the act.
  - This is by reading only; the act needs egress, which I may not use.
- **A2. The CLI's path-one `return False` (`verify_libration_export.py:235-240`) has no witness that bites.** Sabotage D3 (`return False` → `continue`) keeps `test_tsa_charter` at `Ran 8 tests … OK`.
  - It makes no difference to any verdict. The algorithm read does not depend on the CA, so every later bundle refuses too, and only the `--explain` transcript differs.
  - If the transcript rule matters, add a loop leg `--ca CA --ca COPY` on path one to the PATH_ONE table.
- **A3. The CA loop's "not retried" cost is advisory, not a behaviour defect** (item 2).
  - Genuine sha256 tokens are never refused on OpenSSL 3.6.3.
  - The only known renderer quirk (LibreSSL, door 4501 A4) can no longer reach the text read, because `cms -verify` fails first as a chain-class failure and the loop moves on.
- **A4. LibreSSL fails closed without saying why** (item 6).
  - The forced fallback went from `ACCEPT` on the parent to `REFUSE | token: cms-verify failed vs <CA>`, with openssl's usage error swallowed. The verdict reads as if the bundle were bad.
  - LibreSSL 3.3.6's path one already refuses this authority's genuine tokens (`ess signing certificate error`) on both commits, so the new failure is reachable only when forced.
  - Suggested: when `openssl version` is not OpenSSL 3.x, print `UNUSABLE: …requires OpenSSL 3.x (found LibreSSL …); pass --openssl`, rather than RED. OpenSSL 1.1.1 (no `-no-CAstore`) would fail the same way; not measured.
- **A5. The docs point ahead to a terminal pin that is not in this base.** `tsa.py:55-56` and `:64-66`, and `TSA_CHARTER.md:40-41`, call `pinned_ca()` "the pin the terminal's `verify_export` reads/uses".
  - In this base and on `origin/main` (`cc207fd5`), nothing but `tsa.py` reads `SPINE_TSA_CA`. The terminal pin exists at `a49ce80e` (U11e-c), which is not an ancestor of `origin/main`.
  - The sentence becomes true when U11e lands. Until then "mirrors the terminal's pin (U11e-c)" would be exact.
- **A6. "Refused outright" overstates the mechanism for path one's byte mismatch.**
  - The claim appears in the `verify_token` docstring ("A token refused for its OWN imprint (algorithm, bytes) is refused outright") and in EXPORT_FORMAT ("refused whatever other `--ca` bundle is tried").
  - On path one, a byte mismatch is `ts-verify failed vs <CA> (not the known ESS wrinkle)`, and the loop moves on (the witness's c1/c2/c4 path-one leg). The outcome, refusal, holds on every bundle; the "outright" stop happens only for the composed path's bytes and for both paths' algorithm.
- **A7. `str.isprintable()` follows the running Python's Unicode table.** A code point unassigned in one Python and assigned in a later one reads differently; `intake/damper.py:310-345` records this kind of drift for `\w`.
  - Within one interpreter the two verifiers agree (item 4), and newline, CR, C0/C1 and bidi controls are non-printable in every version.
  - EXPORT_FORMAT's "Other or Separator" could name "as Python's `str.isprintable()` in the running interpreter" as the reference, and it already does in parentheses. Nit.
- **A8. Landing shape.** The branch stacks on P-1b, P-2b and P-2, not on `origin/main` (`cc207fd5`). Per the landing-branch rule it needs a re-cut from current main and cherry-picks of `a7ea1b19`… through `f143af81`. My `check_landing` ran against `096edf1d` only.
- **A9. The maker's disclosed out-of-unit items stand, confirmed by reading.**
  - The in-tree `_token_refusal` and `anchor.token_refusal` have no ESS fallback, and they call `openssl` from `PATH`, which is LibreSSL on a stock mac.
  - `card_id` and event `seq` still print raw in RED and `anchored:`/`unverified:` lines.
  - Door 4501 A4, A6 and A8, and door 4504 A1, are untouched.

## Could not verify

- **OpenSSL 3.0.x (CI's).** I did not verify the default-directory behaviour or the new witnesses there. Only OpenSSL 3.6.3 (Homebrew) and LibreSSL 3.3.6 (`/usr/bin`) were available.
- **OpenSSL 1.1.1.** I did not verify how the composed path fails without `-no-CAstore` there.
- **The chartered act end to end** (`--ca`, egress, records). The network wall forbids it. A1 is by reading `tsa.py:222-236`.
- **The maker's belief about Debian/Ubuntu's default certificate directory** (`/usr/lib/ssl/certs` holding roots) is unmeasured.
- **The cherry-pick onto `origin/main`** was not tested (A8).
- **The full oracle** was not run (never-line). Only the 10 named modules ran, one per process.
- **The maker's walled-path slip.** Per the brief, I did not open `sheets/` to check it. Whether anything from it was used is not established by me.

Cost: this worker only, about 0.2 million tokens (the harness counter went from ~15.00M to ~14.80M left). One `git fetch` and one `ls-remote`; one worktree, removed; one test container, removed; no sub-agents.

SAFE
