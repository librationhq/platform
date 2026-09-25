# DOOR 4510: P-2d. The chartered act resolves its trust anchor before any egress; the stranger's CLI gates on OpenSSL 3.x; the path-one refusal has a witness

**Worker 4510 · Claude Opus 5.5 · door (checker) under ruling 89. I made none of this unit and I spawned no agents.** Written 2026-09-24 14:12 UTC (19:42 IST); the time was read from `date` in the writing command.
Abbreviations: `<W>` is my worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4510` (removed at the end). `<S>` is my scratch `…/scratchpad/4510/`. `<td>` is a temporary directory, substituted by my drivers.

## 0. The commit pinned
- `git fetch origin`, then `git rev-parse origin/claude/p2d-ca-before-egress-4508` printed `435a85d9ddc42cab6305ea8538571f49b13302f5`. It printed the same again at the end, after the worktree was removed.
- `git log --oneline -3 435a85d9`: `435a85d9 proof: the chartered act checks its CA before any egress; … (P-2d)` / `f143af81 proof: the composed path trusts only the pin or YOUR --ca … (P-2c)` / `17b4a13e …`. The parent is `f143af81afdee92f6606e714dc1f05958d5b842e`.
- `git diff --stat f143af81..435a85d9`: the six files named in the brief, `6 files changed, 194 insertions(+), 12 deletions(-)`.
- The worktree was `git worktree add <W> 435a85d9` (detached). Before each run on the tip, and after every sabotage revert, it was `porcelain=[]` and `HEAD=435a85d9ddc42cab6305ea8538571f49b13302f5`. It was removed with `git worktree remove` (rc=0).
- Container `spine-intake-test-pg-4510` was removed with `docker rm -f -v`. Afterwards `docker ps -a --filter name=spine-intake-test-pg-4510 -q | wc -l` printed `0`.

## 1. The verdict in brief
**SAFE.** I found no BEHAVIOUR or SECURITY defect in the diff.
- **The act.** Run as a real process against a local listener that records every hit, it refuses before any egress: no pin, a missing, mode-000 or directory CA, or a pin dir without `ca.crt`. In each case the listener saw 0 hits, `outdir` was absent, the exit was 1 and the `anchor:` line was on stderr. With a pin (a local authority answering at the listener), it still stamps both authorities, verifies both, and writes all five files, rc=0.
- **The gate.** Every non-3.x openssl I drove gets one `UNUSABLE:` line and exit 2 after only `version` was asked: stubs, the real LibreSSL, `echo`, a missing path, a directory, a non-executable file, and a hang (2 s patched, 30 s shipped). A 3.x proceeds to GREEN over a real export.
- **D3 bites.** It was red with `Ran 9 tests … FAILED (failures=1)`, then reverted.
- **Red-first reproduced.** On f143af81's product bytes, both new witnesses fail as the maker claims.
- **Nothing calls `tsa.verify`/`_anchor()` in product code** on this tree or on `origin/main`. The only importer is `test_tsa_charter.py`.
- **The residue is advisory (A1–A7).** Two items weigh most: the `os.access(R_OK)` conjunct has no witness (A1), and A-5 is a follow-up, not a block (A2).

## Item 1. No egress before the anchor: COVERED
The driver is `<S>/act_driver.py`, with output in `<S>/act_driver.out`.
- It runs `python3 packages/spine/proof/tsa.py <target> <outdir> [--ca …]` as a subprocess with `cwd=<W>`.
- The target is a fictional record.
- A `sitecustomize.py` shim (`<S>/site/`) redirects any `urlopen` to a local `ThreadingHTTPServer` on 127.0.0.1 and records it. It also refuses and records any non-loopback DNS lookup or connect. The real endpoints were never called.
- The listener records every request. For the ordinary legs it answers with a LOCAL authority made by the repo's own `_generate_local_tsa` (`openssl ts -reply`).

Verbatim (trimmed to the refusal legs, the ordinary legs, and one override line):
```
== R1 no pin, no --ca
  rc=1
  listener hits=[]
  shim=[]
  outdir=ABSENT
  stderr(last 2): anchor: no pinned CA: set SPINE_TSA_CA or SPINE_LOCAL_TSA_DIR, or override with --ca
== R2 SPINE_TSA_CA a missing path
  rc=1  listener hits=[]  shim=[]  outdir=ABSENT
  stderr(last 2): anchor: CA <td>/missing.crt is not a readable file
== R3 SPINE_TSA_CA mode 000
  rc=1  listener hits=[]  shim=[]  outdir=ABSENT
  stderr(last 2): anchor: CA <td>/locked.crt is not a readable file
== R4 SPINE_LOCAL_TSA_DIR without ca.crt
  rc=1  listener hits=[]  shim=[]  outdir=ABSENT
  stderr(last 2): anchor: CA <td>/no-ca/ca.crt is not a readable file
== R5 --ca mode 000 (no pin)
  rc=1  listener hits=[]  shim=[]  outdir=ABSENT
  stderr(last 2): tsa: CA OVERRIDE — verifying against <td>/locked.crt, not the pin (SPINE_TSA_CA / SPINE_LOCAL_TSA_DIR) | anchor: CA <td>/locked.crt is not a readable file
== R6 --ca a directory (pin readable)
  rc=1  listener hits=[]  shim=[]  outdir=ABSENT
  stderr(last 2): tsa: CA OVERRIDE — verifying against <td>, not the pin (SPINE_TSA_CA / SPINE_LOCAL_TSA_DIR) | anchor: CA <td> is not a readable file
== G1 pin SPINE_LOCAL_TSA_DIR, local authority
  rc=0
  listener hits=['POST /timestamp.digicert.com (69 bytes)', 'POST /timestamp.sectigo.com (69 bytes)']
  outdir=['DIGEST.txt', 'digicert.tsr', 'digicert.txt', 'sectigo.tsr', 'sectigo.txt']
  stdout: digest sha256(<td>/record.md) = 1aedde20… | digicert: 2317 bytes from http://timestamp.digicert.com | path: ts-verify | Verification: OK | … | sectigo: 2317 bytes from https://timestamp.sectigo.com | path: ts-verify | Verification: OK | …
== G2 pin SPINE_TSA_CA, local authority
  rc=0  listener hits=['POST /timestamp.digicert.com (70 bytes)', 'POST /timestamp.sectigo.com (70 bytes)']
  outdir=['DIGEST.txt', 'digicert.tsr', 'digicert.txt', 'sectigo.tsr', 'sectigo.txt']
== G3 --ca the authority, no pin
  rc=0  listener hits=['POST /timestamp.digicert.com (70 bytes)', 'POST /timestamp.sectigo.com (70 bytes)']
  outdir=['DIGEST.txt', 'digicert.tsr', 'digicert.txt', 'sectigo.tsr', 'sectigo.txt']
```
(Where legs are shown on one line, the multi-line output is joined with two spaces; nothing else is changed.)

- **The listener has teeth.** I ran the same driver over f143af81's product bytes (`<S>/act_driver_parent.out`). R1, R3 and R5 each showed `listener hits=['POST /timestamp.digicert.com (70 bytes)']` (69 bytes for R3 and R5) and `outdir=[]` (created, empty). The run ended in `urllib.error.HTTPError: HTTP Error 503` from my listener.
- **By reading, the order is right.** `tsa.py:234` sets `CA_BUNDLE = args.ca`. Then `:235-238` calls `_anchor()` and raises `SystemExit(f"{no.cmd}: {no.stderr}")` (exit status 1, stderr). That comes before `outdir.mkdir` at `:240`, `make_query` at `:245` and `stamp` at `:248`.

## Item 2. Callers of `_anchor()` / `tsa.verify`: COVERED (with one sub-item not verifiable as asked; see Could not verify)
- **Only the test module imports the tsa module on the tip.** `git grep -n -P "^\s*(from|import) .*\btsa\b" -- '*.py' ':!sheets' ':!exchange' ':!*DOSSIER*' ':!crucible/ANSWERS*'` printed `packages/spine/tests/test_tsa_charter.py:54:from packages.spine.proof import tsa  # noqa: E402`, and nothing else.
- **No caller outside that test on either tree.** `git grep -n -P "\btsa\.(verify|_anchor|pinned_ca|stamp|make_query|reply_text)\b"`, with `test_tsa_charter.py` filtered out, gave rc=1 on 435a85d9. The same import and call grep over `origin/main` (`bd48f85c`), with the same filter, gave rc=1.
- **The worker's boot pin does not route through `tsa.py`.** `store/anchor.py` imports only `base64, hashlib, os, subprocess, tempfile`, `store.merkle` and `tenancy` (`anchor.py:27-36`). `worker.assemble_signer` (`worker.py:1603-1673`) builds its own pin, `os.path.join(where, "ca.crt")`, and verifies with `anchor.verify_reply`.
- **The terminal organ and the console on `origin/main` do not route through it either.** Main's `worker.py:131` reads the pin itself, and `_terminal` (`worker.py:1226`, `:1308`) calls `proof.verify.verify_export(trusted_ca_pem=…)`.
- **No script, workflow or product file runs `proof/tsa.py`.** A grep for `proof/tsa|proof\.tsa|verify_libration_export` (docs, evidence and records excluded) finds only comments (`damper.py:323,345`, `test_fictional_register.py:602,605`) and the verifier's own file.
- **In-process `tsa.verify`: the refusal class is unchanged.** I loaded f143af81's `tsa.py` (via `git show`) and the tip's side by side over the two committed captures, with digest `d8dcadd7…` from `evals/records/tsa/DIGEST.txt` (`<S>` shown as `<S>`):
  ```
  readable bundle        f143af81: ['VERIFIED path: ts-verify', 'VERIFIED path: ts-verify']
  readable bundle        435a85d9: ['VERIFIED path: ts-verify', 'VERIFIED path: ts-verify']
  a directory            f143af81: ['CalledProcessError[openssl ts -verify]: …ts_verify_cert:certificate verify erro', …]
  a directory            435a85d9: ['CalledProcessError[anchor]: CA <S> …', …]
  a missing path         f143af81: ['CalledProcessError[openssl ts -verify]: …', …]   435a85d9: ['CalledProcessError[anchor]: CA <S>/nope.pem …', …]
  mode 000               f143af81: ['CalledProcessError[openssl ts -verify]: …', …]   435a85d9: ['CalledProcessError[anchor]: CA <S>/locked.pem …', …]
  no pin, no override    f143af81 and 435a85d9: ['CalledProcessError[anchor]: no pinned CA: set SPINE_TSA_CA or SPINE_LOCAL_TSA_DIR, or override with --ca', …]
  ```
  Nothing that verified before refuses now, and every refusal is still a `CalledProcessError`. Only `cmd` and `stderr` changed, from openssl's to `anchor`. One exotic case is newly refused: a CA given as a pipe (`/dev/fd/N`) fails `isfile`. On f143af81 such a pipe could have served only the first of the act's two verifies.
- **Runs on 435a85d9, one module per process** (`SPINE_TEST_WORKER=4510`, `SPINE_TSA_CA` and `SPINE_LOCAL_TSA_DIR` unset; `<S>/green.out`):
  ```
  HEAD 435a85d9ddc42cab6305ea8538571f49b13302f5 porcelain=[]
  test_tsa_charter rc=0 Ran 9 tests in 5.520s   (log line 25: OK)
  test_third_party_verifier rc=0 Ran 21 tests in 26.537s OK
  test_proof_verify rc=0 Ran 14 tests in 19.901s OK
  test_suite_integrity rc=0 Ran 6 tests in 25.753s OK
  test_worker_seams rc=0 Ran 9 tests in 16.524s OK
  test_living_loop rc=0 Ran 18 tests in 24.161s OK
  ```
  (The last stdout line of `test_tsa_charter` is the in-process act's own `digest sha256(…) = …` print, so its `OK` sits at log line 25.)
- **`test_terminal_organ` does not exist on 435a85d9.** `git ls-files | grep -i -E "test_terminal|terminal_organ"` gave rc=1. It exists on `origin/main`. The branch is stacked: its merge-base with `origin/main` is `829dc8de`; `origin/main` is 11 commits past it (count = `git rev-list --count 829dc8de..origin/main`), and the branch is 8 commits past it.

## Item 3. The version gate: COVERED
The driver is `<S>/gate_driver.py`, with output in `<S>/gate_driver.out`.
- The bundle and CA paths are nonexistent, so any leg that passes the gate stops at the next check.
- Each stub logs every argv[1] it receives to `<stub>.calls`, and outside `version` it execs the real `/opt/homebrew/bin/openssl`.

Verbatim (`stderr` was empty on every leg):
```
== stub LibreSSL 3.3.6                      rc=2 0.6s calls=['version'] stdout_lines=1
  stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found LibreSSL 3.3.6); name one with --openssl PATH
== stub OpenSSL 1.1.1w                      rc=2 0.5s calls=['version'] stdout_lines=1
  stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found OpenSSL 1.1.1w  11 Sep 2023); name one with --openssl PATH
== stub OpenSSL 3.6.3 (should pass the gate) rc=2 0.6s calls=['version'] stdout_lines=1
  stdout: UNUSABLE: CA bundle not found: /nonexistent-4510/ca.pem
== stub OpenSSL 3.0.13 (ubuntu 24.04 shape) rc=2 0.5s calls=['version'] stdout_lines=1
  stdout: UNUSABLE: CA bundle not found: /nonexistent-4510/ca.pem
== stub OpenSSL 4.0.0 (a future 4.x)        rc=2 0.6s calls=['version'] stdout_lines=1
  stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found OpenSSL 4.0.0 1 Apr 2027); name one with --openssl PATH
== stub OpenSSL 3.6.3 but exit 1            rc=2 0.5s calls=['version'] stdout_lines=1
  stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found OpenSSL 3.6.3); name one with --openssl PATH
== stub prints nothing                      rc=2 … stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found ''); name one with --openssl PATH
== stub non-UTF-8 bytes                     rc=2 … stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found �� OpenSSL 3.6.3); name one with --openssl PATH
== stub CR then a forged verdict            rc=2 … stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found LibreSSL 3.3.6); name one with --openssl PATH
== stub hangs (exec sleep 100)              rc=2 30.1s calls=['version'] stdout_lines=1
  stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found nothing runnable: TimeoutExpired); name one with --openssl PATH
== echo                                     rc=2 0.1s stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found version); name one with --openssl PATH
== a missing path                           rc=2 0.1s stdout: UNUSABLE: … (found nothing runnable: FileNotFoundError); name one with --openssl PATH
== a directory                              rc=2 0.1s stdout: UNUSABLE: … (found nothing runnable: PermissionError); name one with --openssl PATH
== a non-executable file                    rc=2 0.1s stdout: UNUSABLE: … (found nothing runnable: PermissionError); name one with --openssl PATH
== real /usr/bin/openssl                    rc=2 0.1s stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found LibreSSL 3.3.6); name one with --openssl PATH
== real /opt/homebrew/bin/openssl           rc=2 0.1s stdout: UNUSABLE: CA bundle not found: /nonexistent-4510/ca.pem
```
- **A short timeout.** I loaded the module with `importlib` and set `m.TIMEOUT = 2`: `UNUSABLE: this verifier requires OpenSSL 3.x (found nothing runnable: TimeoutExpired); name one with --openssl PATH` / `rc=2 after 2.0s (module TIMEOUT set to 2)`. Afterwards `pgrep -f "sleep 100" | wc -l` printed `0`: no orphan left.
- **Over a real export.** `<S>/gate_green.py` builds the test module's own fixture once (`TheStandaloneVerifier.setUpClass`, container 4510, a local authority) and tears it down after. Output in `<S>/gate_green.out`:
  ```
  == real /opt/homebrew/bin/openssl  rc=0  stdout: GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED — …)
  == stub OpenSSL 3.6.3              rc=0 calls(first 3 of 4)=['version', 'ts', 'ts']  stdout: GREEN: 1 anchored card(s); …
  == stub OpenSSL 4.0.0              rc=2 calls(first 3 of 1)=['version']  stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found OpenSSL 4.0.0 1 Apr 2027); name one with --openssl PATH
  == stub LibreSSL 3.3.6 (execs the real 3.6.3 otherwise)  rc=2 calls(first 3 of 1)=['version']  stdout: UNUSABLE: … (found LibreSSL 3.3.6); …
  == real /usr/bin/openssl (LibreSSL 3.3.6)  rc=2  stdout: UNUSABLE: this verifier requires OpenSSL 3.x (found LibreSSL 3.3.6); name one with --openssl PATH
  ```
- **Nothing is verified before the gate.** Every refused stub logged `['version']` and nothing else. In `main()`, the gate (`verify_libration_export.py:511-525`) comes before the CA check (`:526`) and `verify_export` (`:531`). Only argparse, the `--head` parse (`:494`) and "no openssl binary found" (`:502`) come earlier.
- **The LibreSSL premise, measured on the committed DigiCert capture with the same bundle.** `/usr/bin/openssl ts -verify … -CAfile /etc/ssl/cert.pem` printed `…ts_rsp_verify.c:253:Verify error:unable to get local issuer certificate` / `Verification: FAILED`. `/opt/homebrew/bin/openssl`, same arguments, printed `Verification: OK`. LibreSSL's `cms -verify … -no-CApath -no-CAstore` printed `Usage cms [options] cert.pem ...`, while Homebrew's printed `CMS Verification successful`.
- **OpenSSL 4.x is weighed in A3.** It fails closed with the remedy named. It is advisory.
- **Docs against code:** see item 8. `README.md:28-31` ("exit 2 means the bundle or your environment was unusable") agrees with the gate's exit 2.

## Item 4. The A2 witness bites: COVERED
- I applied D3 in `<W>` only (`<S>` inline script, `assert s.count(old) == 1`). `git diff` showed `-                    return False` / `+                    continue`, on the path-one refusal at `verify_libration_export.py:239-241`.
- Then one process ran `test_tsa_charter` (`<S>/D3.log`):
```
rc=1
FAIL: test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE (…TheTsaCharterHolds.…)
Ran 9 tests in 5.602s
FAILED (failures=1)
   'sha3-256 over D': (…
                       'REFUSE | token: ts-verify OK but imprint algorithm not '
-                      'sha256 / token: ts-verify OK but imprint algorithm not '
                       'sha256',
   'sha512-256 over D': (…
-                        'sha256 / token: ts-verify OK but imprint algorithm not '
```
- I reverted it with `git checkout HEAD -- verifier/verify_libration_export.py`, and `porcelain=[]` followed.

## Item 5. The named-not-cured residue (A-5): COVERED. Judged a follow-up, not a block
- **Measured (the driver's leg A5).** The pin was readable but was ANOTHER local authority's CA. The listener answered with the first authority. `outdir` was pre-seeded with `digicert.tsr` = `THE OLD RECORD\n`:
  ```
  == A5 pin readable but WRONG CA, outdir pre-seeded
    rc=1
    listener hits=['POST /timestamp.digicert.com (69 bytes)']
    outdir=['digicert.tsr']
    digicert.tsr now 2317 bytes, old record kept: False
    stderr(last 2): … subprocess.CalledProcessError: Command '['/opt/homebrew/bin/openssl', 'ts', '-verify', '-digest', '1aedde20…', '-sha256', '-in', '<td>/out-9/digicert.tsr', '-CAfile', '<td>/other/ca.crt']' returned non-zero exit status 1.
  ```
- **Why it does not block:**
  - The diff does not touch it: `stamp`/`verify` ordering at `tsa.py:246-251` is identical on f143af81.
  - The unit's claim ("resolves its trust anchor before any egress") holds. A wrong-but-readable CA can only be told apart after a token exists.
  - The act is "run by a hand, never a gate" (`tsa.py:224`).
  - No wrong verdict is produced: exit 1 with a traceback.
  - The overwritten default record (`evals/records/tsa/`) is git-tracked and recoverable, and a tampered capture makes `test_tsa_charter` fail loudly.
- **The cost is real** (A2): the record directory is left inconsistent, with a new `.tsr` beside the stale `.txt` and `DIGEST.txt`. I endorse the maker's cure: stamp into the temporary directory and copy into `outdir` only after both verify. That also cures A-7.

## Item 6. Red-first honesty: COVERED
- **Setup.** `git checkout f143af81 -- packages/spine/proof/tsa.py verifier/`. `git hash-object` confirmed the four product/doc files equal f143af81's blobs, and both test files equal 435a85d9's.
- **The runs.** One module per process, with my loopback shim also on `PYTHONPATH` as a belt beside the test's own recorder. Its log stayed empty: no urlopen reached it, and there was no non-loopback lookup or connect.
```
test_tsa_charter rc=1
FAIL: test_the_chartered_ACT_resolves_its_anchor_BEFORE_any_egress (…)
Ran 9 tests in 5.529s
FAILED (failures=1)
-  'no pin, no --ca': ('the witness sends nothing',
-                      ['http://timestamp.digicert.com'],
-                      True)}
   (the same for 'SPINE_LOCAL_TSA_DIR without ca.crt' and '--ca a directory')
test_third_party_verifier rc=1
FAIL: test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything (…)
Ran 21 tests in 27.707s
FAILED (failures=1)
- {'LibreSSL 3.3.6': (0, 'GREEN', ['ts'], True),
-  'OpenSSL 1.1.1w': (0, 'GREEN', ['ts'], True),
-  'OpenSSL 3.6.3 (proceeds)': (0, 'GREEN', ['ts'], True),
-  'a banner first, not printable': (0, 'GREEN', ['ts'], True),
-  'echo': (1, 'RED [timestamp]', [], False),
-  'no such file': (1, '', [], False)}
```
- **Result.** Both match the maker's report §4. The PATH_ONE module's other 8 tests stayed green on the parent (`failures=1` of `Ran 9`), consistent with the maker's claim that the A2 column is green on f143af81; its red is D3 (item 4).
- **Restored** with `git checkout 435a85d9 -- packages/spine/proof/tsa.py verifier/`: `porcelain=[]`, and `git diff --quiet 435a85d9` held.

## Item 7. The deterministic checker: COVERED
```
$ python3 evals/check_landing.py --base f143af81 --head 435a85d9
check_landing: base f143af81  head 435a85d9  1 commit(s)  6 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 435a85d declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 194 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
rc=0
```
- **Marks rule.** `git diff f143af81..435a85d9 | grep -E '^-' | grep -v '^---' | grep -c -E '⌁|⚑'` printed `0`: no deleted line carries either mark. `git grep -c -E '⌁|⚑' 435a85d9 -- <the six files>` gave rc=1, so no mark appears anywhere in the six files.
- **Sealed set.** I parsed `SEALED` from `tools/session.py` with `ast`: 12 paths. The intersection with the 6 changed paths is `[]`. The brief's extra names (`1_Vision.md`, `CAMPAIGN_CONTRACT.md`) are not among the changed paths either.
- **Person data.** My own scan of the added lines for `@`, `.edu`, `.com` and phone shapes hit one line, `exec {shutil.which("openssl")} "$@"` (a shell argv, not person data).
- **Trailers** (`git log -1 --format=%B 435a85d9 | git interpret-trailers --parse`), three:
  ```
  Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
  ```

## Item 8. Docs: COVERED (true to the code; precision nits in A5)
- **`verifier/EXPORT_FORMAT.md:419-424` (the P-2d paragraph) is true to the code**, as far as I checked each clause:
  - "asks `openssl version` before it reads the bundle": `:511-531`.
  - "anything else" gets "one `UNUSABLE:` line naming what it found, exit 2": the item 3 legs.
  - "LibreSSL's `ts -verify` refuses genuine tokens and its `cms` has no `-no-CAstore`": measured in item 3.
- **`verifier/README.md:12-15` is true**, with one nit. The version is found and named, the exit is 2, and the remedy is `--openssl PATH`. The nit: "checked first" is not literally first, because argparse, `--head` and "no openssl binary found" precede it (A5).
- **The usage docstring (`verify_libration_export.py:103-104`) is true:** "any other is UNUSABLE, and says what it found".
- **There is no exit-code TABLE in `EXPORT_FORMAT.md`.** Its exit codes are prose (`:43`, `:102`, `:373`, `:382`, `:423`), and each agrees with the code. The docstring's `:78` "2 = unusable input" is pre-existing and not in this hunk. It is narrower than the README's "bundle or your environment" (A5).
- **`tsa.py`'s `_anchor` docstring (`:74-78`) is true:** "a readable file, or an `anchor` refusal before any openssl runs".

## BLOCKING
**None.**

## Advisory
- **A1. The readability conjunct `os.access(ca, os.R_OK)` (`tsa.py:87`) has no witness.**
  - My sabotage replaced `if not (os.path.isfile(ca) and os.access(ca, os.R_OK)):` with `if not os.path.isfile(ca):` (one hit), and ran one process. `test_tsa_charter` stayed at `Ran 9 tests in 5.216s` / `OK` (`<S>/sab_rok.log`). It was reverted to `porcelain=[]`.
  - The live code is right: legs R3 and R5 in item 1 refuse a mode-000 CA with 0 hits. Without the conjunct, a mode-000 CA would be POSTed and then fail inside openssl, which is the pre-P-2d shape.
  - Suggested: a mode-000 leg in `test_the_chartered_ACT_resolves_its_anchor_BEFORE_any_egress`, skipped when run as root. The maker's A-2 claimed witnesses for a missing `ca.crt` and a directory only, so there is no overclaim.
- **A2. A-5 is a real follow-up and not this unit's defect** (item 5).
  - A readable but wrong CA overwrites `outdir/<name>.tsr` with an unverified token before `verify` raises. It leaves a traceback and a record directory whose `.tsr` no longer matches its `.txt`/`DIGEST.txt`.
  - Measured: the pre-seeded 15-byte record became a 2317-byte unverified token.
  - The cure is the maker's: stamp into the temp directory and copy after both verify. That cures A-7 (partial egress) at the same time. A later brief should order it before the next real chartered act.
- **A3. OpenSSL 4.x is refused by design** (`verify_libration_export.py:508-509`, the `ponytail:` ceiling).
  - A stranger whose only openssl is a 4.x reads `UNUSABLE … (found OpenSSL 4.0.0 …); name one with --openssl PATH`, exit 2. That fails closed (never a false GREEN or RED), so it is not a security or behaviour defect of this unit. It is a false UNUSABLE for any 4.x that in fact verifies.
  - Whether a 4.x is shipping today is not established here (no network).
  - Suggested: measure a 4.x on `ts -verify` and `cms -verify -no-CApath -no-CAstore` and widen the pattern. The docs say "3.x", and "any other" covers 4.x, but they do not name it.
- **A4. G-9's line reads oddly, and G-9/G-10 carry no test witness.**
  - An openssl that prints `OpenSSL 3.6.3` but exits 1 gets `requires OpenSSL 3.x (found OpenSSL 3.6.3)`, with the non-zero exit unnamed. Suggested: name it, for example `(found … , exit 1)`.
  - G-9 (non-zero exit) and G-10 (hang) are cured but have no test. My drives in item 3 show both refuse, with exit 2 and one line.
- **A5. Doc precision nits** (item 8):
  - `README.md:13` "checked first": argparse, `--head` and the no-binary check precede it.
  - `verify_libration_export.py:78` "2 = unusable input" (pre-existing): a wrong openssl is the environment, as `README.md:30-31` says.
  - `tsa.py:24` "ponytail: six functions": there are now 7 top-level `def`s (count = `grep -c -E '^def '`: 6 on f143af81, 7 on 435a85d9).
  - `TSA_CHARTER.md:43-45` does not yet say the act refuses before egress.
- **A6. Landing shape.**
  - The branch is stacked on `829dc8de`, which is 11 commits behind `origin/main` `bd48f85c` (count = `git rev-list --count 829dc8de..origin/main`).
  - `test_terminal_organ.py` exists only on main, so I could not run it here. By grep, no file on main imports `proof.tsa` or calls `tsa.verify`, so this diff cannot reach it.
  - The landing cut (from current main, per the landing-branch rule) must run it with the stack applied.
- **A7. The maker's disclosed out-of-unit items stand, confirmed.**
  - The in-process act leaves a root logging handler, and its `digest sha256(…)` print lands on the test's stdout (the last line of my `test_tsa_charter` log).
  - With `--ca`, the override is logged once more before egress. By reading, that is three lines per full run (`tsa.py:236`, and `:167` once per authority). My G3 capture kept the last two stderr lines, and both are override lines.
  - A pipe CA (`/dev/fd/N`) is now refused by `isfile` (item 2). This is exotic, and on f143af81 it could have served only one of two verifies.

## Could not verify
- **`test_terminal_organ` on 435a85d9, as the brief asked.** The module is absent from that tree (`git ls-files | grep -i -E "test_terminal|terminal_organ"` gave rc=1). It exists on `origin/main` only. My substitute is structural: zero importers of `proof.tsa` on either tree (item 2).
- **A real OpenSSL 1.1.1 or 4.x binary.** Both were driven by stubs only. That 1.1.1's `cms` lacks `-no-CAstore` is the maker's and door 4506's reading, not measured here.
- **The gate on Linux / CI `ubuntu-latest`.** I drove only a stub printing the Ubuntu 24.04 version shape (`OpenSSL 3.0.13 30 Jan 2024 (Library: …)`); it passed the gate. A real Ubuntu binary was not run.
- **The act against the real DigiCert and Sectigo endpoints.** Forbidden by the walls. My listener, answering with a local authority, stood in for both.
- **Whether any OpenSSL 4.x is released and shipping today.** No network.

Cost: this worker only, about 165k tokens (my estimate from the context counter: about 141k by the start of report-writing, plus the report). No agents spawned.

SAFE
