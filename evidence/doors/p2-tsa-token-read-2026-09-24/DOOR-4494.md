# DOOR 4494 — P-2: the chartered `tsa.verify` composed path reads the signed token, never the reply's unsigned status (door 4483 B1's sibling)

**Worker 4494 · Claude Opus 5.5 · independent checker, report-only · spawned no agents.**
Under ruling 89 (2026-09-24) only a BEHAVIOUR or SECURITY finding blocks. Everything else here is advisory.
Evidence directory: `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/door4494/` (named `door4494/` below).

## Tip pinned
- Branch `claude/p2-tsa-token-read-4491` at **`b4b853c6adb7830cd5d37d792609dd604a50c21d`**, one commit over `origin/main` **`829dc8de`** (merge-base `829dc8de`, `rev-list --count` = 1). The diff touches 2 files, +134/−5: `packages/spine/proof/tsa.py`, `packages/spine/tests/test_tsa_charter.py`.
- The worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/p2-4491` was clean before and after (`git status --porcelain` empty, HEAD `b4b853c6`, `tsa.py` sha256 equal to `HEAD:` blob `32020233…`). My only write there was the sanctioned sabotage, restored with `git checkout`. The ignored-file set is unchanged, and `find -newer` finds no file other than the restored `tsa.py`. I redirected bytecode to scratch with `PYTHONPYCACHEPREFIX`.
- `origin/main` after `git fetch origin` is still **`829dc8de`**. That fetch is the single network operation I made; item 5 required it. It was git only, with no TSA contact.
- `tsa.OPENSSL` resolves to `/opt/homebrew/bin/openssl`, which reports `OpenSSL 3.6.3 9 Jun 2026 (Library: OpenSSL 3.6.3 9 Jun 2026)`. `tsa.CA_BUNDLE` = `/opt/homebrew/etc/openssl@3/cert.pem`. The other openssl on PATH is `/usr/bin/openssl`, `LibreSSL 3.3.6`.

## VERDICT: SAFE. No blocking finding.

## BLOCKING findings
**None.**

---

## 1 · The cure, driven offline: it holds

**Independent reproduction.** Script `door4494/drive1.py`, output `door4494/drive1.out`. I wrote it without using the maker's helpers:
- I pulled the signed token out with openssl itself (`ts -reply -in sectigo.tsr -token_out`).
- I wrapped it in a new TimeStampResp with my own DER writer. The status is `granted`, and its statusString is `ok\n` plus openssl-shaped hexdump rows of a fabricated digest. The fabricated digest is `sha256(b"door 4494: a history no authority ever stamped")` = `4ff0da1c…eae2e`, fictional bytes.
- I forced the composed path with my own `/bin/sh` shim.
- `cmp` confirms the signed token inside every forgery is byte-identical to the genuine one: "signed token byte-identical to sectigo.tsr's (6627 bytes, sha256 819cadd6bd2bcf5a…)".
- `reply_text(forged)` prints the planted rows before `TST info:` (`True`). The token-only text of the forgery starts `'Version: 1'`, and the fabricated hex is not in it (`False`).

**Results (verbatim from `drive1.out`):**

| code | path | call | result |
|---|---|---|---|
| `origin/main` 829dc8de | this machine's own path, no shim | `verify(forged, FABRICATED)` | **VERIFIED**: `'path: cms-verify + imprint-bytes (the ESS-id wrinkle, documented above)' … 'imprint == digest: OK'`. This reproduces maker 4474's measurement with my own bytes and digest. |
| main | own path | `verify(deep, FABRICATED)`. The status plants a whole fake `TST info:` section, headers included. | VERIFIED |
| main | forced composed | `verify(dforged digicert, FAB)` | VERIFIED. The hole was not specific to Sectigo once the path was reached. |
| **tip** b4b853c6 | own path | `verify(forged, FABRICATED)` / `verify(deep, …)` | **REFUSED**: `cmd='imprint-check' stderr='messageImprint does not equal our digest'` (both) |
| tip | own path | `verify(genuine sectigo, real)` / `verify(genuine digicert, real)` | VERIFIED `path: cms-verify + imprint-bytes …` / VERIFIED `path: ts-verify` + `Verification: OK` |
| tip | forced composed (my shim) | `verify(forged, FAB)`, `verify(deep, FAB)`, `verify(dforged digicert, FAB)` | **REFUSED, `cmd='imprint-check'`** (all three; asserted) |
| tip | forced composed | genuine sectigo, real / genuine digicert, real | VERIFIED `path: cms-verify …` + `imprint == digest: OK` (both; asserted) |
| tip | forced composed | genuine sectigo, `ab*32` | REFUSED `cmd='imprint-check'` |
| tip | own path and forced | `verify(timed, real)`, where the status carries `Time stamp: Jan  1 00:00:00 2001 GMT` | `verify(timed) == verify(genuine): True`, `'2001' in it: False` (both paths) |

`tsa.OPENSSL` after the patch block: `/opt/homebrew/bin/openssl`, so the patch was restored.

**This machine's path is the composed one for Sectigo.** `openssl ts -verify -digest <real> -sha256 -in sectigo.tsr -CAfile <bundle>` gives `…ESS routines:find:ess cert id not found:crypto/ess/ess_lib.c:334:` / `Verification: FAILED`. DigiCert gives `Verification: OK`.

**The new command prints only the signed TSTInfo on the openssl the repo resolves.** `openssl ts -reply -in token.der -token_in -token_out -text` has stdout starting `Version: 1`, then `Policy OID`, `Hash Algorithm: sha256`, `Message data:` rows, `Serial number`, `Time stamp`, `Accuracy`, `Ordering`, `Nonce`, `TSA`, `Extensions:`. There is no status block. `Using configuration from …` goes to stderr, which the code discards (`.stdout`). LibreSSL 3.3.6 gives the identical TSTInfo-only output. The spelling without `-token_out` (`-token_in -in tok.der -text`) prints a made-up `Status info: / Status: Granted. / Status description: unspecified` block first on both builds.

**Placement.** At `tsa.py:106-124` the order is: token extraction (`:108-110`, `check=True`), then `cms -verify` on `str(token)` (`:111-115`, `check=True`), then the new read on the same `str(token)` (`:121-124`, `check=True`, `.stdout`). All three run inside one private `TemporaryDirectory`. A failed read raises, so it fails closed. `reply_text` is called only by `__main__` (`:168`). Its docstring (`:143-145`) now says it is "The RECORD only, never a verification input".

**Path one is byte-identical.** I compared AST source segments from `git show origin/main:` and `HEAD:`:
- the `try/except` of `verify` (path one) has sha256 `7894c343…c01c` on both sides;
- the token extraction and `cms -verify` statements are byte-identical;
- `make_query` and `stamp` are byte-identical.

---

## 2 · The containment check: judged a FOLLOW-UP (advisory A1), not blocking

**The parse.** `tsa.py:129-136` concatenates `ln[11:59]` of every line matching `\s*[0-9a-fA-F]{4} - ` and refuses only if `digest_hex.lower() not in hexdump.lower()`. It never reads `Hash Algorithm:`. The cure did not change these lines; they are context in the diff.

**Driven with signed tokens.** Script `door4494/drive2.py`, output `door4494/drive2.out`. I used a local test authority built with the repo's own recipe from `test_proof_export.py:_generate_local_tsa`, plus `digests=sha256,sha384,sha512`. Its keys lived in a temp dir that was removed at exit (`temp dir (keys) removed: True`) and were never printed. D = `8275d50c…2aef`. The composed path was reached with the shim and `tsa.CA_BUNDLE` pointed at the local CA, both only inside `with` blocks.

| signed token | path one `ts -verify -digest D -sha256` | TIP composed `verify(tsr, D)` | MAIN composed |
|---|---|---|---|
| sha256 over D (control) | `rc=0 'Verification: OK'` | VERIFIED | VERIFIED |
| sha256 over another digest (control) | `rc=1 'Verification: FAILED'` | REFUSED `imprint-check` | REFUSED |
| **sha512 over D‖pad** | `rc=1 'Verification: FAILED'` | **VERIFIED** `imprint == digest: OK` | VERIFIED |
| **sha512 over pad‖D** | FAILED | **VERIFIED** | VERIFIED |
| **sha512 with D at a nibble offset** (`0`+D+`0`×63) | FAILED | **VERIFIED** | VERIFIED |
| **sha384 over D‖16 bytes** | FAILED | **VERIFIED** | VERIFIED |

**Reachability in production.** For Sectigo, the ESS routine fails before any imprint comparison. I measured `ess cert id not found` with a wrong sha256 digest and with a sha512-length digest against the recorded `sectigo.tsr`. So on 3.6.3 every Sectigo token reaches the composed path, whatever its imprint or hash algorithm. The maker's containment note is correct: (a) and (b) both happen as described.

**(a) Accidental match.** The platform only issues sha256 queries (`tsa.py:63`, `store/anchor.py:72`). For a sha256 token, 64 hex characters contained in a 64-hex-character imprint means equality. For third-party sha384 or sha512 tokens, the chance of a match is at most 65·16⁻⁶⁴ ≈ 2⁻²⁵⁰ per token, which is negligible. Other TSTInfo fields that print hexdump-shaped rows, such as extensions and the TSA name, are chosen by the authority, not the requester. The nonce prints on a single `Nonce: 0x…` line and cannot match the row pattern.

**(b) Chosen match.** This is real, and I drove it above. It is still not a security finding, for three reasons:
1. **It gives no capability the public authority does not already give everyone.** To get a signed imprint that contains D, the requester must hold D when they ask. Any such requester can ask the same public TSA, at the same instant, for an exact sha256 token over D; `tsa.make_query` is exactly that request, and TSAs never check preimages. The genTime is the authority's signed "now", so nothing can be backdated. A bundle editor with no access to an authority, which is the B1 threat, can no longer reach any byte the check reads (item 1). "Planting" inside a signed imprint therefore means asking for a stamp, not forging one. The cure's claim, "a planted imprint no longer verifies a fabricated digest", holds for the threat it names.
2. **This unit did not introduce it.** `origin/main` accepts the same four tokens (MAIN column). The unit strictly narrows what the check reads, from unsigned-plus-signed bytes to signed bytes only. Under door 4470's statement of the ruling-89 bar ("an attack path that did not already exist"), nothing new opens.
3. **`tsa.verify` has no production caller.** Callers are the hand-run chartered act (`tsa.py:152-170`), which verifies tokens it just requested with its own sha256 query, and the tests (grep over `packages/ verifier/ scripts/ api/`).

**The words are wrong, and that is advisory A1.** `tsa.py:90`, a docstring line this unit re-wrote, still says "a byte-equality check of the messageImprint against our digest". `TSA_CHARTER.md:27` says "byte-equality of the messageImprint". The code does containment and never checks the algorithm, and the two paths disagree on the same token: path one refuses a sha512 token over D‖pad and the composed path accepts it.

**Follow-up cure**, for the owner of `tsa.py` and of `verify_libration_export.py`'s composed path, which has the identical containment:
- require `Hash Algorithm: sha256` in the token's text;
- require the concatenated imprint rows to equal the digest;
- witness: a local-authority sha512 token over D‖pad (the `drive2.py` shape) must refuse on the forced composed path while the sha256 control still verifies.

The cheaper alternative is to make the words true: say "presence in the signed imprint" and state that the algorithm is not checked.

---

## 3 · Security: clean
- **No network.** I ran `test_tsa_charter` under `sandbox-exec -p '(version 1)(allow default)(deny network*)'`: `Ran 5 tests in 0.837s` / `OK`. Control: inside the same sandbox a connect gives `PermissionError [Errno 1] Operation not permitted`; outside it gives `ConnectionRefusedError [Errno 61]`. The module contains no `stamp(`, `make_query`, `urlopen` or `http`. `tsa.AUTHORITIES` is used only for names (`:111`, `:127`). No added line mentions `urllib`, `socket`, `BEGIN`, `PRIVATE` or `.key`.
- **Shim confinement.** `_composed_only` (`test_tsa_charter.py:82-93`) writes the shim into the test's `TemporaryDirectory` and returns `mock.patch.object(tsa, "OPENSSL", …)`. That patch is used only as a context manager, at `:157` and `:178`. The shim answers only `ts -verify`; it `exec`s the real openssl for everything else. The module contains no other assignment or patch of `tsa.OPENSSL` or `tsa.CA_BUNDLE`.
- **No key material or person data** in the diff. The fabricated inputs are hashes of fictional phrases.
- **⌁ / ⚑:** 0 changed lines carry either mark, and neither mark appears in the two files.
- **`TSA_CHARTER.md` is untouched** (0 diff lines). Checked against the cured behaviour, the VERIFICATION paragraph (`:21-30`) partly holds:
  - "Both paths refuse a tampered token, a wrong digest, and a broken chain" still holds. A wrong digest is refused on both paths (item 1). Tampering or a broken chain fails `cms -verify`, which is unchanged.
  - "byte-equality of the messageImprint" was not literally true on main either (A1).
  - The charter never says where the imprint is read from, so the cure contradicts nothing in it.

---

## 4 · Tests, re-run from the worktree root, one module per process, `SPINE_TEST_WORKER=4494`
Invocation: `python3 -m unittest packages.spine.tests.<m>`, the oracle's own form.
- `test_tsa_charter`: `Ran 5 tests in 1.213s` / `OK` (all 5 listed `ok` under `-v`)
- `test_suite_integrity`: `Ran 6 tests in 26.786s` / `OK`
- `test_proof_verify`: `Ran 9 tests in 16.612s` / `OK`
- `test_third_party_verifier`: `Ran 10 tests in 16.174s` / `OK`

**Sabotage, in place.** I replaced `tsa.py:121-124` with `text = reply_text(tsr)`, which is exactly main's line. Result: `Ran 5 tests in 0.584s` / `FAILED (failures=1)` with `AssertionError: CalledProcessError not raised : a PLANTED imprint verified a digest no authority signed`, raised at `test_tsa_charter.py:154` (this machine's own path). The forced-path assertion at `:164-167` also bites on that line whatever the environment: under the shim, main verified the forgery (item 1). The time pin stayed green under the sabotage, which confirms the maker's "green before the cure too". Restored with `git checkout -- packages/spine/proof/tsa.py`; after that `porcelain:[]` and HEAD was `b4b853c6`.

**Container.** `docker ps -a --filter name=spine-intake-test-pg-4494` showed `spine-intake-test-pg-4494 Up 47 seconds`, still running after the modules had finished. `docker rm -f -v spine-intake-test-pg-4494` returned rc=0, and a second listing was empty. I touched no other container.

---

## 5 · Landing: clean
- Scratch worktree of `origin/main` (829dc8de) created under `door4494/land`. `git cherry-pick --no-commit b4b853c6` returned rc=0 with **no conflict**.
- P-1 is not on main (`merge-base --is-ancestor e9a6f1b2 origin/main` gives NO). Cherry-picking `e9a6f1b2` alone after the unit **conflicts**, but only in P-1's own files: `verify.py`, `test_proof_verify.py`, `test_third_party_verifier.py`, `EXPORT_FORMAT.md`, `README.md`, `verify_libration_export.py`. It builds on P-1's first commit `f0f6d09a`. The unit's two files stayed cleanly staged, and P-1 touches neither of them.
- With P-1 whole (`f0f6d09a` then `e9a6f1b2`): **no conflict in either order**, and both orders give the same combined tree **`8f179b86400504fe1773926b0783e4b0129daa3e`**.
- `test_tsa_charter` on the combined bytes: `Ran 5 tests in 0.910s` / `OK`.
- The scratch worktree was removed (`git worktree remove --force` + `prune`; 0 remaining, directory gone).

---

## 6 · Claims beyond evidence: which of the maker's claims held
**Held (measured by me):**
- RED on 829dc8de: the re-wrapped Sectigo reply answered `imprint == digest: OK` for a fabricated digest on this machine's own path (3.6.3) and on the forced composed path.
- `-token_in -token_out -text` starts at `Version: 1` on 3.6.3 and LibreSSL 3.3.6, and the other spelling prints a made-up status block.
- The read runs after extraction and `cms -verify`, both with `check=True`, on the same `token.der`.
- `reply_text` is now for the record only.
- Path one is byte-identical.
- The witness asserts the plant precedes `TST info:`, refuses on both paths with `cmd == "imprint-check"`, and the genuine reply verifies there.
- The time pin is standing and was green before the cure.
- The test counts are 5/6/9/10 OK, and the sabotage message is verbatim.
- Outside the unit:
  - `verify_libration_export.py:160-162` on main still reads the reply's `-text`. I drove it: main's `verify_token(forged sectigo, FABRICATED)` returns **`True`**, logging `'token: cms-verify + imprint-bytes OK (the ESS wrinkle path; CA /opt/homebrew/etc/openssl@3/cert.pem)'`. On the combined bytes with P-1 it returns **`False`** (`'token: cms chain OK but messageImprint != root digest'`). The genuine reply is `True` on both.
  - `e9a6f1b2` is unlanded.
  - The fallback is containment with no `Hash Algorithm` check. A sha512 token or a nibble-offset match passes where path one refuses (drive2).
  - The DB modules never stop their container.

**Did not hold:**
- The docstring's "byte-equality" (`tsa.py:90`, re-written by this unit) and the charter's "byte-equality" (`:27`) are not what the code does (A1). This is disclosed in the brief but not in the code.

**Unverified by me:**
- "CI's may not trip the wrinkle". The forced-path witness makes the test independent of that.

## Advisory (none blocks)
- **A1: containment and the "byte-equality" wording** (item 2). Follow-up cure and witness as described there, for both `tsa.py:129-136` and `verify_libration_export.py`'s composed path. The verifier's own doc (`:26-29`, "presence, byte for byte … for sha256 tokens the imprint IS exactly those 32 bytes") is honest about presence but silent on the algorithm.
- **A2: the stranger-facing verifier on main is still open to the unsigned-status forgery**, as driven in item 6. This is the more consequential sibling, and it closes only when P-1 lands. P-1 and P-2 combine cleanly in either order (tree `8f179b86…`), so neither needs to wait for the other.
- **A3:** the DB test modules leave `spine-intake-test-pg-<id>` running after they finish. Confirmed; I removed mine.
- **A4 (nit):** `test_tsa_charter.py:98` still has a local `import tempfile`, which the new module-level import at `:27` makes redundant.
- **A5:** under the LibreSSL fallback (`/usr/bin/openssl`, used when Homebrew is absent), path one refuses both recorded tokens with `certificate verify error … unable to get local issuer certificate` before the composed path is reached. Path one is unchanged, so this was the same before. The maker's LibreSSL claim is about the command's output only, and it holds there.

## Could not verify
- A real Sectigo sha384/sha512 token, because the walls forbid network access. A1's reachability against Sectigo rests on the measured order (ESS failure before the imprint check) plus the local-authority drive, not on a Sectigo token. I did not measure whether Sectigo accepts sha512 queries.
- Behaviour on CI's (ubuntu) openssl. Not run. The forced-path witness covers the read's logic in any environment. The `-token_in -token_out -text` semantics (TSTInfo read from the token, then printed) are reasoned from openssl's `ts` app, not measured on 3.0.x.
- A parser differential between `d2i_PKCS7` (`ts -token_in`) and the CMS parser (`cms -verify`) on crafted eContent encodings. Not probed. The read is on the same bytes `cms -verify` passed, and any parse failure raises.

## Cost
One Opus 5.5 door (worker 4494). No sub-agents spawned. One `git fetch`, no TSA contact. One test container, created by the test modules and removed.

SAFE
