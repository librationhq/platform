# DOOR 4465: N1c — every token verified before it is stored (door 4460 A1, A4, A5)

- **Reviewed tip:** `claude/n1c-verified-sign-4462` @ `11a5981fd2b44f0296157a1c912344879ccc8fa4`, one commit over `b1df72fa` (N1b).
  - Maker's worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/n1c-4462`: HEAD identical at start and end; `git status --porcelain` empty both times; ignored set byte-identical (20 `__pycache__/` entries); `find -newer MARKER` → **0**. I wrote nothing there.
- **Checker:** worker 4465, Claude Opus 5.5. I built none of this and spawned no agents. Ruling 89: only BEHAVIOUR or SECURITY blocks.
- **Scope:** `git diff --numstat b1df72fa 11a5981f` → `19 0 anchor.py`, `120 23 test_worker_seams.py`, `30 11 worker.py` — the maker's counts.
  - `worker.py` hunks: the import (`:252`) and inside `assemble_signer` only (`@@ -1622 … -1646`). `anchor.py`: one added function (`@@ -95,0 +96,19`). So `beat`, `_seal`, `checkpoint_card`, `run_forever` are untouched.
  - `test_living_loop.py`: `git diff b1df72fa 11a5981f -- …` → 0 lines.
- **Evidence:** `…/scratchpad/doors/n1c-4465-evidence/` — `T_*.txt` (baseline), `B0_seams_verbose.txt`, `S1.txt`, `S2b.txt`, `S2b_n1b_test.txt`, `db_check.py/.out`, `log_check.py/.out`, `net_check.out`, `CP_*`, `CP2_*`, `CP3_*`.
- **Where:** baseline in the maker's worktree (`PYTHONDONTWRITEBYTECODE=1`). Sabotages and in-process scripts in a scratch worktree detached at the tip (blobs `20accd81…`, `0327e16e…`, `dc13bf73…` identical to the maker's). Landing in a scratch worktree of `origin/main`. Both scratch worktrees removed.

---

## 1. Behaviour

**`verify_reply` is a correct RFC-3161 reply-against-query check.** `anchor.py:96-112` runs `openssl ts -verify -queryfile <q> -in <r> -CAfile <ca>` and needs rc 0 AND `Verification: OK` — the same shape as `verify_token` (`:79-93`) and `proof/verify.py:128-140`. Measured (`db_check.out`, N):

| Probe | Result (verbatim) |
|---|---|
| reply vs its own query | `verify_reply(asked)=True` |
| same digest, a second query (new nonce) | `verify_reply(again)=False`; openssl: `Verification: FAILED`, `nonce mismatch` |
| the same reply through `verify_token` (digest only) | `verify_token(reply, digest)=True` — the maker's measurement holds: the digest path cannot see the nonce |
| a query over another digest | `False` |
| the other authority's CA | `False` |
| reply with its last 8 bytes zeroed | `False` |
| signer certificate expired (E below) | openssl: `Verify error:certificate has expired` |

- **Against `proof/tsa.py::verify`'s two paths (`:79-128`).** Path one there is the same openssl routine with `-digest … -sha256`: signature, chain, ESS id, imprint, and no nonce, as its docstring says. `-queryfile` is that plus the nonce and the imprint's algorithm, both taken from the query. `make_query` sets no `-tspolicy` (`anchor.py:72-73`), so there is no policy check; this part is openssl source knowledge, not measured beyond the table. Path two (the Sectigo ESS-id fallback) has no counterpart here. The local openssl TSA does not need it: every good boot and beat in this door verified on path one (A5).
- **openssl and the CA resolve like the siblings.** `verify_reply` uses bare `"openssl"` from PATH, `_TIMEOUT` and `-CAfile`, exactly like `anchor.py:72,90,137` and `proof/verify.py:137`. `proof/tsa.py:48-50` and `verifier/verify_libration_export.py:324` resolve by discovery instead; here PATH gives `/opt/homebrew/bin/openssl` (`OpenSSL 3.6.3`), so all of them agree.
  - The CA path is `os.path.join(os.path.abspath(tsa_dir), "ca.crt")`, fixed at boot (`worker.py:1640,1646`).
  - Measured R: boot with the relative spelling `good` from its parent, then `chdir('/')`, then sign → `sign after chdir: ok, verify_token=True`.

**A refused token lands in `errors["chain"]` and nothing is stored.** `checkpoint_card` signs before its transaction opens (`anchor.py:181-183`), so a `sign` that raises writes no leaf and no checkpoint. `organ()` records `f"{type(exc).__name__}: {exc}"` (`worker.py:1184-1187`). Measured over the 4465 database, every count `… WHERE tenant_id = %s`:

| Case (after a good boot) | Beat `errors` (verbatim) | checkpoints / card_merkle / events |
|---|---|---|
| E: signer cert expired | `{'chain': "ValueError: the authority's ca.crt refused the token"}`, `chain_key=False` | `0 / 0 / 1` (before: `0 / 0 / 0`, 1 staged) |
| K: `tsa.key` removed | `{'chain': "CalledProcessError: Command '[…]' returned non-zero exit status 1."}` | `0 / 0 / 1` |
| M: `ca.crt` removed (recipe `certs=./ca.crt`) | `CalledProcessError…`: the SIGN fails, as the maker said | `0 / 0 / 1` |
| Maker's tests (a) crt+key swapped, (b) ca swapped | green: `errors == {"chain": "ValueError: …refused the token"}`, `stored() == []` | — |

**The card is retried without a new event.**
- E: `unanchored after beat1: 1`. `_unanchored_cards` (`worker.py:1091-1109`) keys on missing leaves.
- After restoring `tsa.crt`: `errors={} chain={'sealed': 0, 'quarantined': 0, 'anchored': 1, 'anchoring': 'on'}`, `checkpoints 1 / card_merkle 1`, `stored verifies vs boot CA: [True]`.

**The report shape on a refused beat: judged honest enough (advisory A1).** Through the real loop (`run_forever(once=True)`, `log_check.out`):

`beat: {"lifecycle": {"expired": 0}, "last_inch": {…}, "workorder": {…}, "stale": {…}, "errors": {"chain": "ValueError: the authority's ca.crt refused the token"}}`, with `events=1 checkpoints=0`.

- The fold committed (events 0→1), and no beat line ever reports it: this beat drops `sealed`, and the next one says `sealed: 0`. A reader cannot tell the fold advanced.
- Why I do not block on it:
  1. The sentence names the token, not the fold.
  2. The record (`spine.events`) is the truth, and no product code reads `out["chain"]`. The report goes only to `_log_beat` (`worker.py:1671-1682`) and `run_forever`'s return; `_mark_beat` writes only `last_beat_at`.
  3. The shape is `organ()`'s existing either/or. Any `_seal` exception already dropped the fold counts, for example the lost-key `CalledProcessError` that door 4454 measured (B1). N1c makes this shape more frequent; it does not introduce it.

**The boot's trial sign goes through the same wrapper.** `worker.py:1657` calls the closure defined at `:1648-1655`, which `:1668` returns to `main()`.
- S1 changed one line inside that closure, and it turned both the boot's foreign-CA refusal and both beat tests red (§3).
- E: rebooting over the expired cert gives `SystemExit: worker: SPINE_LOCAL_TSA_DIR names '…/expiry', whose trial sign failed (the authority's ca.crt refused the token) — a worker told to anchor refuses to run on a broken authority`.

**The pinned literals are byte-identical.**
- The literal `test_living_loop.py` pins (at `:1653`) lives at `worker.py:1808-1809`, outside every N1c hunk. `anchoring unconfigured — {sign_reason}` at `:1781` is also outside.
- All three trees are green (§3, §4).
- Nothing else pins the changed refusal sentences. I grepped `scripts infra crucible tools verifier Dockerfile REHEARSAL.md packages evidence` (walled names excluded) and got nothing.

## 2. Security (no finding)

- **No network.**
  - The added lines have 0 hits for `@|555|\+1…|.edu|.com|.org|http|urllib|socket|stamp(`.
  - After a real `assemble_signer` and one verified sign: `proof.tsa/urllib.request loaded before sign=[] after=[]` (`net_check.out`).
  - The trial query and reply only pass through `TemporaryDirectory` files and local `openssl ts`.
- **Refusal messages** carry the directory as spelled, plus the resolved path, plus a fixed sentence or a class name. Examples: E's reboot line above, and R: `names 'absent-4465' (/private/var/folders/…/absent-4465), which holds no tsa.cnf — …`.
  - `except ValueError` (`:1659`) prints `str(exc)`. On this path the only possible `ValueError`s are the wrapper's two fixed sentences: nothing decodes text, and env values cannot carry NUL (A6).
- **The sign-failure text (existing behaviour).** K, verbatim:
  ```
  CalledProcessError: Command '['openssl', 'ts', '-reply', '-config', '/var/folders/m_/…/T/libration-door4465-ovapwcfr/keyloss/tsa.cnf', '-section', 'tsa', '-queryfile', '/var/folders/m_/…/T/tmp2p7bi606/req.tsq', '-out', '/var/folders/m_/…/T/tmp2p7bi606/resp.tsr']' returned non-zero exit status 1.
  ```
  - It is the argv and the exit status only: 383 chars, `PRIVATE`=False, `BEGIN`=False.
  - `CalledProcessError.__str__` never includes captured stdout or stderr, and the key is named inside `tsa.cnf`, never on the command line, so no key byte can reach this text. `TimeoutExpired` has the same shape (code reading).
  - It puts host paths into the beat log, not into the export or the database (A3, low).
- **Fixtures.** Tenants `…0000000000a6` and `…a7` ("Worker Seams Swap College", `synthetic=true`); no email and no phone.
  - `_campus` (`test_worker_seams.py:56-73`, the old setUp statements moved into a helper) binds the tenant through `%s` in every INSERT and in `set_config`.
  - `stored()` (`:261-266`) and the existing SELECT (`:236-237`) filter `WHERE tenant_id = %s`.
- **Temp directories:** 0 `libration-seams-*` and 0 `libration-door4465-*` remain.

## 3. Tests (`SPINE_TEST_WORKER=4465`, port 9966, `SPINE_LOCAL_TSA_DIR` unset)

Baseline, run from the maker's worktree root, one module per process, in the mandated order:

| Module | Verbatim |
|---|---|
| `test_tenancy_guard` | `Ran 11 tests in 16.461s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 23.926s` / `OK` |
| `test_worker_seams` | `Ran 9 tests in 16.859s` / `OK` |
| `test_proof_export` | `Ran 1 test in 16.204s` / `OK` |
| `test_proof_merkle` | `Ran 2 tests in 15.778s` / `OK` |
| `test_console_ledger` | `Ran 9 tests in 17.515s` / `OK` |
| `test_full_loop_rehearsal` | `Ran 1 test in 17.356s` / `OK` |
| `test_send_worker` | `Ran 17 tests in 17.218s` / `OK` |
| `test_living_loop` (last) | `Ran 18 tests in 25.778s` / `OK` |

A verbose `test_worker_seams` run gave `Ran 9 tests in 16.948s` / `OK`, with the nine names the maker lists.

**Sabotages** (scratch worktree at the tip; each restored with `git checkout -- <path>`, then `porcelain lines: 0`):

| # | Sabotage | Verbatim |
|---|---|---|
| S1 | The wrapper returns the reply unverified (`if False and not verify_reply(…)`) | `Ran 9 tests in 16.821s` / `FAILED (failures=3)`: `…CANNOT_SIGN_REFUSES_the_boot … FAIL` (`SystemExit not raised : …/foreign`); `…ANOTHER_ca_after_boot… FAIL` and `…ANOTHER_signer_after_boot… FAIL`, both `AssertionError: {} != {'chain': "ValueError: the authority's ca.crt refused the token"}` |
| S2b | The no-`tsa.cnf` refusal replaced by `raise SystemExit("x")` | `Ran 6 tests in 0.596s` / `FAILED (failures=2)`: `…BROKEN_authority_refuses_BEFORE_any_connection … FAIL` (`'holds no tsa.cnf' not found in 'x'`), plus the named-directory test |
| S2b′ (control) | The same sabotage, with N1b's own test file (bare `assertRaises`) | the tripwire test `… ok`, `Ran 1 test in 0.259s` / `OK`. The pin is what catches it, so A4 is closed |

**The door's third case (E, `db_check.out`).** openssl can backdate here: `openssl x509 -req … -not_before <now−2h> -not_after <now−1h>` over the same `tsa.csr` and CA gave `backdate rc=0`, and the new cert reads `notBefore=Sep 24 04:47:40 2026 GMT | notAfter=Sep 24 05:47:40 2026 GMT | Certificate will expire rc=1`. Swapped in after a good boot, the token was refused, nothing was stored, and the card was retried after the restore (§1).

**Container.** `docker ps -a --filter name=spine-intake-test-pg-4465` printed nothing. The last module (`test_living_loop`, on a combined tree) had already removed it through `db_util.stop_db` (`docker rm -f -v`). No `docker rm` was needed, and nothing was refused.

## 4. Landing order

- **As mandated.** `git fetch origin main` gave `origin/main` = `98c1fdd5`. That carries N1 (as `fe303489`) and N2 (as `dc4e613b`), but **no N2b**.
  - In a scratch worktree there: `cherry-pick --no-commit b1df72fa` → `rc=0 unmerged=0`, then `11a5981f` → `rc=0 unmerged=0`. All four blobs are identical to the tip.
  - `test_worker_seams`: `Ran 9 tests in 17.453s` / `OK`. `test_living_loop`: `Ran 18 tests in 26.154s` / `OK`.
- **`origin/main` moved during the review, and it now carries N2b.** The reflog shows `2026-09-24 12:19:33 +0530 … fast-forward` to `2ef3f6eb` (commits `9b53a528`, `5e1a40f1`, `2ef3f6eb`). Its tree `20557e51…` equals the N2b landing tip `219312a2`, and a re-fetch still shows `2ef3f6eb`.
  - On those bytes: N1b → `rc=0 unmerged=0`, N1c → `rc=0 unmerged=0`.
  - `worker.py`, `anchor.py` and `test_worker_seams.py` are identical to the tip. `test_living_loop.py` differs only by N2b's own 23/7 lines, and N1b's pop sits at `:1667`.
  - `test_worker_seams`: `Ran 9 tests in 16.864s` / `OK`. `test_living_loop`: `Ran 18 tests in 24.799s` / `OK`.
- **Extra, conflict check only:** N2c (`298078c5`) picked on top → `rc=0 unmerged=0` (the pop moves to `:1672`). Not run.
- Scratch worktrees removed; `git worktree list | grep -c 4465` → 0.

## 5. The wall lapse

- Recorded as disclosed: one early repo-wide grep (file names only; `sheets`, `exchange` and `.git` excluded) read every other file under the tree.
- Checks, names only (my `find` read directory entries and opened no file):
  - `find <worktree> -path ./.git -prune -o ( -name '*DOSSIER*' -o -path './crucible/ANSWERS*' -o -name '.env' -o -name '.env.*' -o -name '*.env' ) -print` → nothing.
  - `ls crucible | grep -c '^ANSWERS'` → 0.
  - Top-level `.env*` → 0.
- So no file matching those three patterns exists under the tree, and the grep could have read none (advisory, for the record).

## 6. Which of the maker's claims held

**Held:**
- Nine modules OK.
- The line counts, and 6 → 9 tests.
- S1 red on exactly three tests.
- S2b proves the pin (and my S2b′ control confirms it).
- The nonce witness, including "`verify_token` alone accepts it".
- With the recipe, a missing `ca.crt` fails the SIGN (M), so "has no ca.crt" needs a `tsa.cnf` that embeds no CA.
- The sign-failure text carries the command line and paths (K), and nothing more.
- `beat`, `_seal`, `checkpoint_card` and `run_forever` are untouched.
- The false `ponytail:` is removed.
- The refusal names the directory as spelled, plus the resolved path when it differs.

**Held in substance:** "RED-first reproduced the door's measurement." I did not re-run N1b's bytes. S1 is the equivalent: it gives `{}` where the tip gives the error.

**Not driven:** S2a (not described in the brief and not mandated).

**One precision (A2).** The docstring says "a key, a cert or a CA swapped or expired AFTER [boot]". That holds for each file swapped alone and for expiry. It does not hold when all three are swapped together.

---

## BLOCKING findings

None.

## Advisory

- **A1. A refused beat drops the fold's counts.** Measured: events went 0→1, and no beat line ever shows it as `sealed`.
  - The smallest cure is a per-card catch in `_seal` that returns `{**folded, "anchored": n, …}` together with the refusal sentence.
  - `organ()` records a report OR an error (`worker.py:1184-1187`), so the sentence must also reach `errors["chain"]`: let `organ` accept both, or have `beat` lift it. Otherwise the beat would look clean.
  - The same cure covers the mid-loop case: if card 1 is anchored and card 2 is refused, today card 1's anchor goes unreported.
- **A2. A whole-authority swap after boot is accepted.**
  - Measured (W): `tsa.crt`, `tsa.key` and `ca.crt` all copied from another authority → `errors={}`, `anchored: 1`. The stored token verifies against the directory's new `ca.crt` (`[True]`), not against the CA the boot proved (`[False]`).
  - The code states what it checks ("the directory's `ca.crt`"), and N1b stored this case too, so it is not a regression.
  - Cure, if wanted: read `ca.crt`'s bytes at boot and verify against that pin. That is door 4460 A3's line (D-7's `SPINE_TSA_CA`). Until then, tighten the docstring's "a key, a cert or a CA swapped" sentence.
- **A3. On a sign failure, the beat log carries openssl's argv (existing behaviour).** It contains absolute authority and temp paths; no key and no stderr. To match the boot's class-only posture, the wrapper could catch `SubprocessError` from `reply` and re-raise a fixed sentence plus the class name. Low.
- **A4. One sentence covers every verification failure.** Expiry, a foreign CA and a nonce mismatch all read "the authority's ca.crt refused the token". With `REHEARSAL.md`'s 1-day certificates (door 4460 A2), expiry is the likeliest cause after 24 hours, yet the sentence points at the CA. A reason class such as `certificate has expired`, which carries no secret, would help an operator. The class-only posture is also a defensible choice.
- **A5. No ESS-id fallback.** `verify_reply` has no counterpart to `proof/tsa.py`'s path two, so if this wrapper ever wrapped a third-party signer, a Sectigo-shaped token would be refused. That cannot happen today: `assemble_signer` only builds the local authority.
- **A6. Nit.** `except ValueError` (`worker.py:1659`) is wider than "`sign`'s own refusal". A private subclass would make the comment exact. No other `ValueError` is reachable on this path today.

## Could not verify

- A real `TimeoutExpired` from a hung openssl (code reading only).
- openssl's `-queryfile` checks beyond the measured probes: the policy and TSA-name behaviour comes from openssl's source, not from a run.
- `test_suite_integrity` on the combined trees (not mandated; green on the tip).
- S2a.
- Any real TSA (walled).
- The full oracle, `land.sh`, `crucible/boot.sh` and `test_fictional_register.py` were not run.

## Walls and cost

- **Walls.**
  - I opened no walled path and no `.env`, and printed no key and no person data.
  - No network, except the mandated `git fetch origin main` (twice).
  - I touched only `spine-intake-test-pg-4465`, which is now absent. No `pkill`, no `&`.
  - No tracked file is left changed, and the maker's worktree has 0 files newer than the marker.
- **Cost.**
  - 0 agents spawned; about 160k context tokens.
  - 17 test-module processes: 9 baseline, 1 verbose, 3 sabotage or control, 4 on the combined trees.
  - 3 in-process scripts: `db_check` (6 scenarios, 5 beats), `log_check` (1 loop beat) and `net_check`.

SAFE
