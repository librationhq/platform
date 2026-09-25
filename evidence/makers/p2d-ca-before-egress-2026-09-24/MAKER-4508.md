*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# MAKER 4508: P-2d. The chartered act checks its CA before any egress; the stranger's CLI says why it cannot run on LibreSSL; the path-one refusal has a witness

**Worker 4508 · Claude Opus 5.5 · maker under ruling 89. I spawned no agents.**
Section 1 was written at 2026-09-24 13:45 UTC (19:15 IST), before any code or test. The time was read from the clock and converted in Python.

## 1. Failure modes, enumerated before the code

**CURE** means this unit changes product bytes. **WITNESS** means a test leg here would go red if the failure came back. **NAMED** means I state the failure and do not change it, with the reason.

### 1a. The chartered act (`packages/spine/proof/tsa.py`, `__main__`)
| # | Failure | Today (f143af81) | Disposition |
|---|---|---|---|
| A-1 | No pin env (`SPINE_TSA_CA`, `SPINE_LOCAL_TSA_DIR`) and no `--ca` | `mkdir outdir`, then `make_query`, then the DigiCert POST, which writes `digicert.tsr`. Only then does `verify` raise `anchor: no pinned CA …` as a traceback. | **CURE + WITNESS.** The anchor is resolved first. The act exits non-zero with `anchor: no pinned CA …`. No request is sent and nothing is created under `outdir`. |
| A-2 | A pin or `--ca` that names a missing file, a directory, or an unreadable file (for example `SPINE_LOCAL_TSA_DIR` without `ca.crt`) | Egress happens first, then openssl fails to load the CAfile | **CURE + WITNESS.** The same resolution requires a readable regular file. Witnessed with the missing `ca.crt` in the dir and with `--ca` naming a directory. |
| A-3 | `--ca` given twice | argparse keeps the last one silently | **NAMED, not cured.** The act takes ONE bundle. The override warning names the file actually used on every use. |
| A-4 | `--ca ""` (empty) | Falls back to the pin (empty is falsy) | **NAMED.** The pin is the safer anchor. With no pin either, A-1's refusal applies. |
| A-5 | The CA exists but does not hold the authority's root | Egress, then `digicert.tsr` is overwritten, then `verify` raises | **NAMED, not cured.** A token can only be verified after it has been fetched. The upgrade is to stamp into the temporary directory and copy into `outdir` only after verify passes. That was not asked for, so it is left to a later brief. |
| A-6 | The target file is missing | `outdir` is created, then `FileNotFoundError` is raised before any egress | **NAMED.** Nothing is sent. The default `outdir` already exists in the tree. |
| A-7 | Partial egress (DigiCert is written, Sectigo fails) | A new `digicert.*` sits beside the stale `sectigo.*` and `DIGEST.txt` | **NAMED.** Outside this unit: the act is run by a hand, and git holds the record. |
| A-8 | `tsa.verify` called in-process with no pin | Refused with `anchor:` before any openssl runs | Unchanged. It keeps its existing witness (`test_the_trust_anchor_is_the_PIN_never_the_system_bundle`). |

### 1b. The stranger's CLI: the openssl-version gate (`verifier/verify_libration_export.py`, `main`)
| # | Failure | Today (f143af81) | Disposition |
|---|---|---|---|
| G-1 | No openssl on PATH and no `--openssl` | `UNUSABLE: no openssl binary found (pass --openssl)`, exit 2 | Unchanged. |
| G-2 | `--openssl` names a path that does not exist, is not executable, or is a directory | `FileNotFoundError` or `PermissionError` traceback from inside `verify_token` (exit 1, a crash that reads as a failure) | **CURE + WITNESS** (a nonexistent path). The probe catches `OSError` and prints one `UNUSABLE:` line, exit 2. |
| G-3 | LibreSSL, for example stock macOS `/usr/bin/openssl` 3.3.6 | Path one refuses genuine tokens (`ess signing certificate error`). The forced composed path fails on a swallowed `-no-CAstore` usage error. Either way the result is `RED [timestamp]`, exit 1, which blames the bundle. | **CURE + WITNESS** (a stub printing `LibreSSL 3.3.6` that otherwise execs the real openssl, so without the gate the verdict would be GREEN). The result becomes `UNUSABLE: … (found LibreSSL 3.3.6) …`, exit 2, and only `version` is invoked. |
| G-4 | OpenSSL 1.1.1 (no `-no-CAstore`) | Not measured with a real 1.1.1. The composed path would fail the same way. | **CURE + WITNESS** (a stub printing `OpenSSL 1.1.1w  11 Sep 2023`). |
| G-5 | OpenSSL 3.x | Works | **WITNESS** (a stub printing `OpenSSL 3.6.3` must proceed to GREEN, exit 0). |
| G-6 | OpenSSL 4.x or later | Works or does not; not measured | **Refused by design** under the brief's "not OpenSSL 3.x". A `ponytail:` ceiling comment names the upgrade: widen the pattern once 4.x is measured on `ts -verify` and `cms -verify -no-CAstore`. Not witnessed. |
| G-7 | `--openssl` names a wrong binary that runs (`echo`) | Garbage calls, then a false RED or a traceback | **CURE + WITNESS.** The line names what the binary printed. |
| G-8 | Version text in an unexpected shape: several lines, a banner first, lowercase, non-printable or non-UTF-8 bytes | n/a | **CURE by construction + WITNESS** (a two-line stub whose second line would forge a verdict). Only the first line is read. Non-printable text is printed through `ascii()`. Decoding uses `errors="replace"`. stdout stays ONE line. |
| G-9 | `openssl version` exits non-zero | n/a | **CURE** (`returncode` is required to be 0). Not witnessed separately. |
| G-10 | `openssl version` hangs | n/a | **CURE** (the existing 30 s `TIMEOUT` leads to `UNUSABLE`). Not witnessed, because a witness would cost 30 s per run. |
| G-11 | The CLI is run with no `--ca` | argparse refuses (`required=True`) with usage on stderr, exit 2, before the probe | Unchanged. NAMED. |
| G-12 | The binary is swapped between the probe and its use | n/a | **NAMED.** Out of scope: the stranger owns the machine and the binary they name. |

### 1c. The path-one refusal (the CLI's `verify_token`, `return False` after `ts-verify OK but imprint algorithm not sha256`)
| # | Failure | Disposition |
|---|---|---|
| P-1 | The content refusal becomes `continue`, so every later `--ca` re-reads a token whose own imprint already refused. The verdict is the same (the text read does not depend on the CA). The `--explain` transcript lies: it shows N CAs consulted. | Product unchanged (`return False` is already right). **WITNESS added:** the PATH_ONE table gains the leg `--ca CA --ca COPY` on path one. The algorithm rows must show exactly ONE transcript line. |
| P-2 | A path-one failure for a non-ESS reason moves on to the next CA | Correct semantics (chain-class). The same leg records it. The crafted rows (openssl's own `message imprint mismatch`, which the CLI does not classify as content) show both CAs consulted. **NAMED.** Classifying openssl's error strings as content is not asked for and would be brittle. |
| P-3 | A genuine sha256 token must accept on the FIRST CA | **WITNESS:** the controls in the same leg read `ACCEPT | token: ts-verify OK (CA <CA>)`, one line. |

## 0. The commit
- **The base is verified.** `git fetch origin claude/p2c-pathone-strict-4505` and `git rev-parse origin/claude/p2c-pathone-strict-4505` printed `f143af81afdee92f6606e714dc1f05958d5b842e`.
- **Worktree:** `~/Work/.libration-platform-worktrees/p2d-4508`, branch `claude/p2d-ca-before-egress-4508`, cut from `f143af81`.
- **Commit:** `435a85d9ddc42cab6305ea8538571f49b13302f5` (one commit; parent `f143af81afdee92f6606e714dc1f05958d5b842e`).
- **Pushed:** `git push -u origin claude/p2d-ca-before-egress-4508` printed `* [new branch] claude/p2d-ca-before-egress-4508 -> claude/p2d-ca-before-egress-4508`.
- **The remote ref is confirmed.** `git ls-remote origin refs/heads/claude/p2d-ca-before-egress-4508` printed `435a85d9ddc42cab6305ea8538571f49b13302f5 refs/heads/claude/p2d-ca-before-egress-4508`. No pull request.
- **Trailers** (`git log -1 --format=%B | git interpret-trailers --parse`), verbatim:
  ```
  Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
  ```
- **Container:** `spine-intake-test-pg-4508` was removed with `docker rm -f -v`. Afterwards `docker ps -a --filter name=spine-intake-test-pg-4508 -q | wc -l` printed `0`.

## 2. Files (`git diff --numstat f143af81..HEAD`), with blob sha256 (first 16 hex) at HEAD and at f143af81
| file | + | − | sha256 @435a85d9 | sha256 @f143af81 |
|---|---|---|---|---|
| packages/spine/proof/tsa.py | 25 | 8 | `aefb760b441c58bd` | `ffb177a21a49f275` |
| packages/spine/tests/test_third_party_verifier.py | 57 | 0 | `83b2e0ee02e9a15d` | `7d3e89d2dcf7a252` |
| packages/spine/tests/test_tsa_charter.py | 79 | 3 | `50ddf86422ebd848` | `7e1883adfad19416` |
| verifier/EXPORT_FORMAT.md | 7 | 0 | `03e63cce1aebe8b8` | `f297e8f0a22ab37d` |
| verifier/README.md | 3 | 0 | `53ed07d6a3068d4d` | `adcf23e516affdf4` |
| verifier/verify_libration_export.py | 23 | 1 | `1be52029251ccf14` | `5313121ca7a0887e` |

`git diff --stat f143af81..HEAD`: `6 files changed, 194 insertions(+), 12 deletions(-)`.
- **No deleted line carries ⌁ or ⚑.** `git diff f143af81..HEAD | grep -E '^-' | grep -c '⌁\|⚑'` printed `0`. None of the six files carries either mark.
- **No sealed file touched.** The only test deletions are three lines in `test_tsa_charter.py`: the docstring line changed to add the act bullet, the `LOOP …` docstring line reworded, and the PATH_ONE `in_tree` tuple context. No test was weakened, skipped or deleted. Every expected cell stayed, and three were added.

## 3. The cures (short)
**A1** (`tsa.py`). The anchor resolution moved out of `verify` into `_anchor()`, which both `verify` and the act now call. It also refuses a CA that is not a readable regular file:
```python
def _anchor() -> str:
    ca = CA_BUNDLE or pinned_ca()
    if CA_BUNDLE: log.warning("tsa: CA OVERRIDE — …", CA_BUNDLE)
    if not ca: raise CalledProcessError(1, "anchor", stderr="no pinned CA: set SPINE_TSA_CA or SPINE_LOCAL_TSA_DIR, or override with --ca")
    if not (os.path.isfile(ca) and os.access(ca, os.R_OK)):
        raise CalledProcessError(1, "anchor", stderr=f"CA {ca} is not a readable file")
    return ca
# the act, right after `CA_BUNDLE = args.ca`, before mkdir / make_query / stamp:
    try:  # no CA, no egress: nothing sent, nothing written (P-2d)
        _anchor()
    except subprocess.CalledProcessError as no:
        raise SystemExit(f"{no.cmd}: {no.stderr}")   # exit status 1, message on stderr
```
**A4** (`verify_libration_export.py`, `main`). This runs after the existing "no openssl binary found" check and before the CA checks and before the bundle is read:
```python
    # ponytail: 3.x only, as measured; widen once 4.x is measured on
    # `ts -verify` and `cms -verify -no-CAstore`
    try:
        r = subprocess.run([openssl, "version"], capture_output=True, text=True, errors="replace",
                           stdin=subprocess.DEVNULL, timeout=TIMEOUT)
        ver = r.stdout.partition("\n")[0]
        found = ver if ver and ver.isprintable() else ascii(ver)
        usable = r.returncode == 0 and re.match(r"OpenSSL 3\.", ver)
    except (OSError, subprocess.TimeoutExpired) as e:
        found, usable = f"nothing runnable: {type(e).__name__}", False
    if not usable:
        print(f"UNUSABLE: this verifier requires OpenSSL 3.x (found {found}); name one with --openssl PATH")
        return 2
```
The usage docstring's `--openssl` line says 3.x. `verifier/README.md` ("What you need") and `verifier/EXPORT_FORMAT.md` (a dated P-2d paragraph) say it in one sentence each. The import set is unchanged (`re` and `subprocess` were already imported), so `test_z_the_tool_imports_NO_libration_code` holds.

**A2.** No product change: the `return False` is already right. The PATH_ONE table gains the column `by_cli(tsa.OPENSSL, [ca, copy])`, which is `--ca CA --ca COPY` on path one. The token-level `--explain` transcript is `verify_token`'s `log`, which `main` binds to `print` under `--explain`. Its expected cells:
- genuine and crafted control: `ACCEPT | token: ts-verify OK (CA <CA>)`
- sha3-256 and sha512-256: `REFUSE | token: ts-verify OK but imprint algorithm not sha256`. This is ONE line: COPY is never read.
- crafted c1, c2, c4, c11: `REFUSE | token: ts-verify failed vs <CA> (not the known ESS wrinkle) / token: ts-verify failed vs <COPY> (not the known ESS wrinkle)`. These are two lines. openssl's own `message imprint mismatch` is chain-class to the CLI (failure mode P-2, named).

## 4. The witnesses: red first, then green (verbatim)
**Red-first on f143af81's product bytes.** The tests were written first. `git diff --quiet HEAD -- packages/spine/proof verifier` held, and was echoed as `product bytes = f143af81`.
```
test_tsa_charter rc=1
FAIL: test_the_chartered_ACT_resolves_its_anchor_BEFORE_any_egress (packages.spine.tests.test_tsa_charter.TheTsaCharterHolds.test_the_chartered_ACT_resolves_its_anchor_BEFORE_any_egress)
Ran 9 tests in 5.390s
FAILED (failures=1)
```
What it showed:
- **Every refusal leg hit the recorder and created `outdir`:**
  ```
  -  'no pin, no --ca': ('the witness sends nothing',
  -                      ['http://timestamp.digicert.com'],
  -                      True)}
  ```
  The same appeared for `SPINE_LOCAL_TSA_DIR without ca.crt` and `--ca a directory`. The recorder raised, so nothing left the machine.
- **The control leg was the same on both sides.**
- **The A2 leg is GREEN on f143af81,** as expected: the product already returns. Its red is S3 below.

```
test_third_party_verifier rc=1
FAIL: test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything (packages.spine.tests.test_third_party_verifier.TheStandaloneVerifier.test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything)
Ran 21 tests in 26.161s
FAILED (failures=1)
- {'LibreSSL 3.3.6': (0, 'GREEN', ['ts'], True),
-  'OpenSSL 1.1.1w': (0, 'GREEN', ['ts'], True),
-  'OpenSSL 3.6.3 (proceeds)': (0, 'GREEN', ['ts'], True),
-  'a banner first, not printable': (0, 'GREEN', ['ts'], True),
-  'echo': (1, 'RED [timestamp]', [], False),
-  'no such file': (1, '', [], False)}
```
Here `echo` gave a false RED that blamed the bundle, and `no such file` was a traceback (exit 1, empty stdout).

**Final, on 435a85d9, one module per process, `SPINE_TEST_WORKER=4508`.** Before the runs, `HEAD 435a85d9ddc42cab6305ea8538571f49b13302f5 porcelain=[]`.
```
test_tsa_charter rc=0 Ran 9 tests in 5.200s OK
test_third_party_verifier rc=0 Ran 21 tests in 26.228s OK
test_proof_verify rc=0 Ran 14 tests in 19.431s OK
test_suite_integrity rc=0 Ran 6 tests in 25.114s OK
```
**A real LibreSSL, beside the stubs** (the gate runs before the bundle or the CA is read):
```
$ python3 verifier/verify_libration_export.py /nonexistent/proof.json --ca /nonexistent/ca.pem --openssl /usr/bin/openssl
UNUSABLE: this verifier requires OpenSSL 3.x (found LibreSSL 3.3.6); name one with --openssl PATH
exit=2
$ … --openssl /opt/homebrew/bin/openssl
UNUSABLE: CA bundle not found: /nonexistent/ca.pem
exit=2
```
The second run passed the gate and reached the CA check.

## 5. Sabotages on 435a85d9
Each was one replacement asserted to hit once, run in its own process, then reverted with `git checkout HEAD -- <file>`, with `git status --porcelain` asserted empty after every revert. The driver is `scratchpad/4508/sabotage.py` and the output is `scratchpad/4508/sabotage.out`. Verbatim:
```
S1-act-anchor-check-dropped        test_tsa_charter           rc=1 Ran 9 tests in 5.905s FAILED (failures=1) :: ['test_the_chartered_ACT_resolves_its_anchor_BEFORE_any_egress']
S1b-anchor-readability-dropped     test_tsa_charter           rc=1 Ran 9 tests in 5.147s FAILED (failures=1) :: ['test_the_chartered_ACT_resolves_its_anchor_BEFORE_any_egress']
S2-cli-version-gate-dropped        test_third_party_verifier  rc=1 Ran 21 tests in 26.435s FAILED (failures=1) :: ['test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything']
S2b-cli-gate-accepts-LibreSSL      test_third_party_verifier  rc=1 Ran 21 tests in 26.246s FAILED (failures=1) :: ['test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything']
S2c-cli-gate-reads-every-line      test_third_party_verifier  rc=1 Ran 21 tests in 26.307s FAILED (failures=1) :: ['test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything']
S2d-cli-gate-OSError-uncaught      test_third_party_verifier  rc=1 Ran 21 tests in 26.218s FAILED (failures=1) :: ['test_y_an_openssl_NOT_3x_is_UNUSABLE_and_SAYS_so_before_reading_anything']
S3-cli-pathone-refusal-continues   test_tsa_charter           rc=1 Ran 9 tests in 5.227s FAILED (failures=1) :: ['test_PATH_ONE_reads_the_algorithm_and_SIGNER_CRAFTED_imprints_refuse_EVERYWHERE']
restored: porcelain empty; HEAD 435a85d9ddc42cab6305ea8538571f49b13302f5
```
**S3 is door 4506's D3.** It is the path-one `return False` after `ts-verify OK but imprint algorithm not sha256`, changed to `continue`. It was matched by its 24/20-space indentation, which the composed path's `return False` does not share. The run was repeated alone, then reverted with `porcelain=[]`. The new column's cell changed from one line to two:
```
                      'REFUSE | token: ts-verify OK but imprint algorithm not '
-                      'sha256 / token: ts-verify OK but imprint algorithm not '
```
The same happened for sha512-256. On f143af81 the door's D3 stayed at `Ran 8 tests … OK`. Here it is red.

## 6. `python3 evals/check_landing.py --base f143af81 --head HEAD` (rc=0), verbatim
```
check_landing: base f143af81  head HEAD  1 commit(s)  6 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 435a85d declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 194 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

## 7. Beyond the brief (each is small, and each is named)
- **The readability check applies to in-process `tsa.verify` too, because `_anchor()` is shared.** A CA path that is missing, a directory, or unreadable now refuses as `anchor: CA <path> is not a readable file` before openssl runs. Before, openssl's own CAfile-load failure refused it. Both refuse; nothing that verified before refuses now. The existing trust-anchor witness is unchanged and green.
- **G-2: `--openssl` naming a missing or unrunnable path was a traceback (exit 1).** It is now one `UNUSABLE:` line, exit 2. Witnessed ("no such file", red-first).
- **G-7 and G-8 legs:** `echo` as openssl, and a two-line version whose first line holds an ESC. The verdict stays ONE line, and the ESC prints via `ascii()`.
- **The CLI's usage docstring** now says `--openssl` must be OpenSSL 3.x.
- **Only the A2 column was asked for, but I also recorded the crafted rows' truth in it.** On path one, openssl's `message imprint mismatch` moves to the next CA (P-2, named not cured).

## 8. What the brief asked that I did not do, and why
- **The A2 transcript does not NAME the CA in the algorithm-refusal line.** "Exactly one CA consulted" is shown by the transcript having exactly one line, where the sabotage has two. I did not change the log wording, because other readers' tables pin it.
- **No OpenSSL 1.1.1 and no OpenSSL 4.x binary was run.** 1.1.1 is witnessed by a stub only, and its lack of `-no-CAstore` is from its documentation, not measured. 4.x is refused by the gate's deliberate ceiling (the `ponytail:` comment), which is the strict reading of "not OpenSSL 3.x".
- **G-10 (a hanging `openssl version`) is cured but not witnessed.** A witness would cost 30 s, the CLI's fixed `TIMEOUT`.
- **A-3, A-5, A-6 and A-7 are named, not cured** (see section 1). A-5 is the valuable one: the act still overwrites `<name>.tsr` before `verify` passes when the CA is readable but wrong. The upgrade is to stamp into the temporary directory and copy into `outdir` only after verify. A later brief can ask for it.

## 9. Problems outside the unit
- **Running the act in-process leaves a root handler behind.** The witness runs `runpy.run_path(tsa.py, run_name="__main__")`, and the act's `logging.basicConfig` adds a root handler that stays for the rest of that test process. Output is unchanged: the override warnings already printed through Python's last-resort handler, 19 `CA OVERRIDE` lines in the red log against 20 in the green. No assertion depends on it (`assertLogs` in the trust-anchor test still passes).
- **With `--ca`, the act now logs the override once more than before,** because its pre-egress `_anchor()` call logs. That makes three lines per run rather than two, which is by design: the override is logged every time it is used.
- **The CLI's default `shutil.which("openssl")` resolves to LibreSSL on stock macOS without Homebrew.** Such a stranger now gets `UNUSABLE … pass --openssl` instead of a false RED. Choosing a better default is not this unit's call.

## Revert
`git revert 435a85d9ddc42cab6305ea8538571f49b13302f5` (one commit; it restores f143af81's bytes for all six files).

## Walls
- **Never-open paths:** I never opened `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*` or any `.env`. My one repository-wide `git grep` excluded them.
- **Sealed set:** no sealed file was edited (check_landing: sealed set ✓).
- **Network:** git only (fetch, push, ls-remote). The chartered act's endpoints were never contacted: a recorder replaced `urlopen` in every leg, red and green.
- **Where I wrote:** only the worktree, `scratchpad/4508/` and this report.
- **Agents and landing:** I spawned no agents and did no landing, merge or pull request.

Cost: this worker only, about 190k tokens.
