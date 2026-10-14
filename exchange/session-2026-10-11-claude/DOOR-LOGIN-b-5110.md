*Saved verbatim by the orchestrating hand from door 5110's SubagentHandback message (DOOR-LOGIN-b: the ruling-64(b) door over LOGIN-LOG-1 at 5de732424); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:21 IST, 2026-10-13. Disclosure: the text below is the agent's own, with ONE exception the first save did not state and this header now does (added 2026-10-14, after door 5132's A7): the hand inserted the line at this file's :156, labelled "**Recount (hand, 08:34 IST):**", on 2026-10-13 before the save was committed, to correct a count the door's sentence above it got wrong; it is the hand's sentence, not the door's, and nothing else was added or removed.*

# DOOR 5110: ruling 64(b) bypass door over LOGIN-LOG-1 (maker 5105), `claude/login1-5105` at `5de732424cec71e3a8c034db646921378af36215`

**Clock** (`date`): start Tue Oct 13 07:39:17 IST 2026, close Tue Oct 13 08:12:04 IST 2026.

**The unit worktree (W)** is `/Users/deepankerseth/Work/.libration-platform-worktrees/login1-5105`:
- At start: porcelain `0`, HEAD `5de732424cec…`, branch `claude/login1-5105`. At close: porcelain `0`, HEAD unchanged.
- Base: `e397136c5` = `origin/main`. Four commits: `889897b04` (witness only, 190 lines), `4658b898e` (pin and re-seal), `ece8bbe77` (session.py only), `5de732424` (records).

**Containers:** 0 named 5110 at start and 0 at close. Each run started and removed `spine-intake-test-pg-5110` through `db_util`.

**The hand's tree (H):** I wrote nothing there. Every file I wrote is under `…/scratchpad/5110/`. H's porcelain did change during my run: three `??` door reports appeared (`DOOR-R2-records-327-5106.md`, `DOOR-TERM1-b-r6-5061.md`, `floors/DOOR-AC5F1-b-r2c-5098.md`). Other hands saved those; they are not mine.

**Method.** I exported the tip, the base and commit 1 with `git archive … ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. `find` over the exports shows no `*DOSSIER*`, `crucible/ANSWERS*` or `.env` file. bcrypt 5.0.0 went into `scratchpad/5110/site` only; `python3 -c "import bcrypt"` without it answers `ModuleNotFoundError`. The interpreter is Python 3.14.3. No password or hash is printed anywhere below.

## Charge 1: the sealed files, byte by byte

**SEALED ∩ diff = 5 paths.** Computed from `tools/session.py` `SEALED` (lines 108–121) against `git diff --name-only -z e397136c5 5de732424`: `.github/workflows/ai-code-gates.yml`, `3_Engineering.md`, `Dockerfile`, `evals/check_pins.py`, `packages/spine/pyproject.toml`. That is the four declarations plus the seal root.

**Each sealed file's whole diff against main:**
- **Workflow:** one hunk. `"httpx==0.28.1"` becomes `"bcrypt==5.0.0" "httpx==0.28.1"` inside the `gates` install step. No job, step, flag, `needs:` edge, matrix value or GRANT moves.
- **`3_Engineering.md`:** two hunks.
  - The byte-identical line in the §22 workflow block.
  - In §18, one line is replaced by five: a dated header, a blank, the old in-force row with a `> ` prefix, a blank, and the new row.
  - Read back by script: the tip carries `"> " + old row` verbatim (`True`) and no unquoted old row (`False`). Exactly one unquoted `- **§22 executable manifest` row remains.
  - The Card region is byte-identical (sha prefix `e6859954cfd6defc`).
- **`Dockerfile`:** two hunks only. The count comment (FOUR becomes FIVE), and `"procrastinate==3.9.0"` becomes `"procrastinate==3.9.0" \` plus `"bcrypt==5.0.0"`. No image line, step or flag moves.
- **`pyproject.toml`:** one hunk, two comment lines plus `"bcrypt==5.0.0",`. `tomllib` parses it and gives 5 dependencies.
- **`check_pins.py`:**
  - AST compare (`scripts/astdiff.py`): node-type multiset delta `{}`. The only AST differences are the two constants `CANON_SECTION22_MANIFEST` (workflow line `694d3454…` becomes `34c88f3081f4b41da4ec0043642da4a554c07dc526d00286439f4e54a2f99a98`) and `CANON_SECTION22_SHA256` (`ae2e290f…` becomes `d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e`).
  - `_BEGIN`/`_END` regexes, `section22_manifest`, `check_section22` and `main` are unchanged. The pin's reach is not weakened: no wider regex, no dropped line, no tolerance.
  - The dated history entry is a comment only.

**Seal re-derived with the file's own `section22_manifest()`** (`scripts/seal.py`):
- At the tip: `sha256(derived manifest) = d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e`, `derived == CANON_SECTION22_MANIFEST: True`, workflow file sha256 `34c88f3081f4b41d…`.
- At the base: `ae2e290f6285936c…` and `694d3454a53a1b88…`.
- Both moved digests hold, and the other four blocks are unmoved (`9abdd5c7…`, `adb83571…`, `581bd90c…`, `b80673ab…`).

**`check_sealed`, driven** (`scripts/sealed2.py`, synthetic trailers over the real five paths and four shas):

| Basis | Result |
|---|---|
| `founder 2026-10-13 · rulings 259 (class 6) and 270` | ADMIT (`✓ 5 sealed path(s) touched, every commit in range declares the founder's own dated word`) |
| `founder 2026-10-13 · anything at all` | ADMIT |
| `founder 2026-02-30 · …` | REFUSE |
| `unattended · …` | REFUSE |
| no basis | REFUSE |
| the maker's four commits as committed | REFUSE |

So the check admits only a well-formed `founder <real date>`, but it does **not** read whether the rulings are named. Its own docstring leaves that to a person (`check_landing.py:452`).

## Charge 2: the checkers before and after

- **`test_health_seam` `DockerfileDeclaration`:**
  - AST: one constant `4`→`5` plus its message. The assertion multiset is 93 before and 93 after. Exact equality `len(declared) == 5` is kept, and the set equality image == declared is unchanged.
  - Driven: count flipped back to 4 gives `AssertionError: 5 != 4`. A sixth pin in the Dockerfile only gives `Items in the first set but not the second`. Both restored with `cmp` equal.
  - A sixth pin in the workflow only passes this test and `check_pins` (driven, exit 0), but the drift guard refuses it (driven: `drift: ✗ .github/workflows/ai-code-gates.yml diverged`). That is the guard as it was before this unit; nothing here changed it.
- **`test_session_oidc`:** docstring only. Docstring-stripped AST diff is 0 lines; assertion multiset 94 = 94.
- **`test_section22_seal`:** unchanged file. Its T9 reads only the one unquoted `- **§22 executable manifest —` row (lines 506–513), so the quoted old row is outside its reach by design, the same pattern as the 2026-08-29 quoted row.
- **`oidc.py`:** docstring only (AST diff 0, raise count 7 = 7).
- **`session.py`:** adds `import bcrypt`, `_password_matches`, the hash-first select and `row[1:]`. Raise count 17 = 17.
- **The new witness:** 10 assertion/raise sites (`assertEqual` 7, `assertTrue` 1, `subTest` 1, raise 1). It measures what it claims:
  - the server log (`docker logs`) **and** root-logger records, for the right password, a wrong one and an unknown handle;
  - a positive control requiring both handles in a `Parameters:` line;
  - F3, a broken hash (`$2a$`): 401 with the identical sentence;
  - F4, an 80-byte pgcrypto seat: 200.
  - The control bites (driven): `log_statement none` / `log_min_duration_statement -1` gives `CONTROL FAILED: the handles bound beside the password never appeared…`, not a green.
- **Red on main** (commit 1 export): `Ran 3 tests in 36.417s` · `FAILED (failures=4)`. These are three leak subtests (`DETAIL … <redacted>`) plus `500 != 401`. Captures hold 0 occurrences of the fictional password strings.

## Charge 3: the bypass hunt

- **SQL:** `git grep -n 'crypt(' 5de732424 -- packages/spine ':!packages/spine/tests'` finds two lines, both comments or docstrings: `session.py:498` and `:655`.
  - The new login query binds `(tenant_id, body.handle)` only.
  - A grep for every SQL call near password, secret or digest names outside tests finds no other path.
  - `LoginIn` is the only password model (`session.py:596–604`, max 256 characters). `storable_text` refuses NUL and lone surrogates before any connection opens.
  - Because the password never reaches SQL, no `RAISE NOTICE`/`WARNING`, trigger or `log_min_messages` setting can carry it.
  - `password_hash` is `NOT NULL` and `UNIQUE (tenant_id, handle)` (0092:51,58; no later `ALTER`). No column-level grant on operators.
- **OIDC:** `api/oidc.py` +4 −2 is a docstring sentence saying bcrypt joined the declared dependencies. The code is AST-identical.
- **Server log vs file log:** if logging went to a file, `docker logs` would see nothing and the control would fail red. The failure direction is closed.
- **Timing** (`scripts/timing.py`, N=60 each, interleaved, one run per tree, crude):

| Tree | Real seat, wrong password: median / p10 / p90 ms | Unknown handle: median / p10 / p90 ms | Gap |
|---|---|---|---|
| Base | 14.92 / 13.89 / 18.42 | 10.98 / 10.07 / 14.8 | 3.94 ms |
| Tip | 17.86 / 15.16 / 22.4 | 13.6 / 11.19 / 19.34 | 4.26 ms |

  The shape is the same (an unknown handle skips the hash on both trees), which matches the maker's claim "the same as today".
- **`checkpw` on `[:72]`** (`scripts/probe.py`, pgcrypto in container 5110):
  - `pgcrypto: crypt(p73, h72) = h72 (73rd byte ignored): True`; control `crypt(p71, h72) = h72: False`; `bcrypt: checkpw(p73[:72], h72): True`.
  - So a 73-byte password sharing the first 72 bytes authenticates under **both** the old and the new path. That is bcrypt's own law and not a widening. Using it still requires the first 72 bytes of the secret.
  - Non-ASCII seats hashed by pgcrypto (accents, CJK, emoji, a cut inside a 2-byte character, `ÿ`×20) all verify under both.
  - Stored values that pass `^\$2[aby]?\$` but are not hashes (`$2$`, `$2a$`, `$2b$`, `$2y$`, `$2y$06$…`, `$2b$04$…`, `$2a$`+plaintext) give `ValueError`, which the code turns into 401.

## Charge 4: the sabotages, each restored

Every row ends with `restored; cmp equal: True`. Final `diff -rq tip sab` exit 0.

| Sabotage of `session.py` | Result |
|---|---|
| S1: password back into SQL | `FAILED (failures=4)` (3 leaks plus `500 != 401`) |
| S2: no 72-byte cut | `FAILED (failures=1)` `401 != 200` |
| S3: `ValueError` not caught | `FAILED (failures=1)` `500 != 401` |
| S4: `logging.info` of the password | `FAILED (failures=3)` `1 != 0 : the application's own log carried the password` |
| S5: verifier always yes | witness `FAILED (failures=2)`; `test_session` `FAILED (failures=2)` (`test_login_is_an_anti_oracle`, `test_the_password_is_actually_verified`). 3 + 18 = 21 tests and 2 + 2 = 4 failures, matching the maker |
| Mine: stored hash compared as a string (`pw == stored`) | `FAILED (failures=2)` `(401, 401, 401)` and 80-byte 401 |
| Mine: `checkpw` arguments swapped | `FAILED (failures=2)`, same shape |
| Mine: `ValueError` branch answers yes | `FAILED (failures=1)` broken hash `200 != 401` |
| Mine: `hashpw(...) == stored` (correct but not constant-time) | `OK` (see A4) |
| Mine: `print(..., password, file=sys.stderr)` | `OK`. The capture held 6 lines carrying the fictional password strings (counted, never printed; see A1) |

## Charge 5: ruling 123

**RULING 123:** `scripts/r123.py`. 14 bound files; `bound ∩ diff: []`; `tools/stranger_sources.json` not in the diff; `db_util.py` untouched; `check_source: PASS (returned contract with 14 files)` on the indexed tip.

## Charge 6: modules at the tip, once each, one per shell call (`SPINE_TEST_WORKER=5110`)

| Module | Result |
|---|---|
| New witness | `Ran 3 tests in 34.138s` · `OK` |
| `test_api` | `Ran 23 tests in 43.413s` · `OK` |
| `test_session` | `Ran 18 tests in 20.650s` · `OK` |
| `test_session_oidc` | `Ran 40 tests in 41.202s` · `OK` |
| `test_health_seam` | `Ran 31 tests in 19.867s` · `OK` |
| `test_section22_seal` + `DockerfileDeclaration` | `Ran 16 tests in 0.366s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 40.294s` · `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 12.282s` · `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 4.773s` · `OK` |

On `test_fictional_register`: the plain export gave `errors=5`, all `git ls-files` exit 128 because the export has no `.git`. That is environmental. The indexed copy is a `git init` plus commit of the export, 1762 files, equal to the tip's non-walled tree.

Further checks:
- `evals/check_pins.py`: vision, contract and floors ✓; `• §22 seal: ✓ intact (5 blocks)`; canonical set ✓; exit 0.
- `run_drift_guard()` and `run_card_guard()` called directly (not the full oracle): five `drift: ✓`, `card: ✓ intact`.
- `tools/archmap.py --check`: `byte-equal to regeneration`.
- Person-data guard (check 5, called directly): `• person-data: ✓ clean over 296 added line(s) in 12 file(s)`; recount `296 over 12 paths`. Added lines carry 0 bcrypt-hash-shaped and 0 key-shaped strings.

## BLOCKING

**None.**

## Advisory

- **A1. The witness's application-log check (F2) reads only Python logging records that reach the root logger.**
  - Driven: a `print(..., file=sys.stderr)` of the password stays green (`OK`), with 6 password-bearing lines in the process's stderr.
  - A non-propagating logger would escape the same way.
  - The shipped code prints nothing, so no path is open today. A fd-level capture of stdout and stderr around the three logins would close the gap.
- **A2. Whether the hand may move the §22 seal is not mine to decide.** These are the facts the hand carries to the founder:
  - `evals/check_pins.py:69–71`: "WHO MAY MOVE IT: the founder … never a delegate". Line 184: "A §22 change re-seals by his hand, in the same act, or it is a fork."
  - `exchange/RULINGS_2026-09-24.md` ruling 64: "NOT amended … `check_pins.py` … and, by ruling 20, every sealed file". Line 1029: "No sealed file is touched by the hand (87: his acts, his commit)."
  - Against those: ruling 259 class 6 ("the hand may pin a dependency from a short allowlist named once, when a door demands it") and ruling 270 (bcrypt named; its question cites item 51).
  - The demand `check_pins.py:167` cites ("The door was 5029 (its A3)") reads, in door 5029's own words (`floors/DOOR-AC16-b-r3-5029.md:131–134`): "Worth a docket line beside QUEUE-AUTH-1; not this unit's to cure." That is a recommendation, not a demand for a pin.
  - `check_sealed` will admit the landing under any `founder <real date>` and requires that basis on **every** commit in the range. The maker's four commits as they stand are refused.
  - My part is answered: what moved is exactly what the pin needs and nothing else.
- **A3. Three cited records are not on the branch.** `check_pins.py`, the §18 row and register entry 32 cite `exchange/RULINGS_2026-10-13.md`, `INV-LOGIN-LOG-1-5093.md` and door 5029's report. None is tracked at `5de732424`; the first two are tracked on H's local branch. The maker disclosed the rulings file. All of them must reach main with or before this landing, or the citations resolve to nothing.
  - **Recount (hand, 08:34 IST):** my sentence above was wrong. `git -C H ls-files` returns only `RULINGS_2026-10-13.md`; `INV-LOGIN-LOG-1-5093.md` and door 5029's report are untracked in H. All three are still absent at the tip.
- **A4. Nothing pins constant-time comparison.** A `hashpw(...) == stored` sabotage stays green. The practical impact is low, because an attacker cannot steer bcrypt's output bytes. Recorded as an observation only.
- **A5. The local gate needs bcrypt installed.**
  - The local gate interpreter must have `bcrypt==5.0.0`. Without it `session.py` fails at import and the oracle goes RED (fails closed). CI installs it from the workflow.
  - Revert note: `pgcrypto verifies a bcrypt-minted $2b$ hash: False`. Today there is no set-password path, so no such hash exists. But reverting `ece8bbe77` after any `$2b$` hash had been written would lock that seat out, failing closed.
- **A6. Nothing ties the workflow's install line to `pyproject.toml`.** This predates the unit. A workflow-only pin passes `check_pins` and `DockerfileDeclaration`; it is caught only by the drift guard, and then by the seal once the §22 block moves too. Both driven. The guard is the seal pair, not a declaration test.
- **A7. The login docstring's latency figure was not reproduced here.** It keeps "~6-10ms faster". On this machine the measured gap is about 4 ms on both base and tip. The text predates the unit; the maker changed only `crypt()`→`bcrypt` in that sentence.

## Could not verify

- No CI run, no Python 3.12, no Linux. The Docker image build was not driven, so whether a bcrypt 5.0.0 wheel resolves for the image's platform is not established.
- bcrypt's PyPI upload date (2025-09-25, the maker's figure) was not checked. The wheel came from the local pip cache.
- The full oracle was not run (outside my lane).
- Door 5109's parallel findings were not read.
- The timing figures are one run per tree on one machine. They are a shape, not a statistical claim.
- A deployment's own log configuration is outside the code and was not measured.
- Whether rulings 259 class 6 and 270 reach `evals/check_pins.py` and the §22 seal is the founder's question (A2), recorded as could-not-judge.

SAFE
