*Saved verbatim by the orchestrating hand from door 5109's SubagentHandback message (DOOR-LOGIN-a: the ordinary door over LOGIN-LOG-1 at 5de732424); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 12:21 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5109: ordinary door over LOGIN-LOG-1 (maker 5105), report only

**Verdict: SAFE.** I found nothing blocking. After the cure the password no longer reaches the database. Every behaviour I drove gave the right answer. The sealed files moved only by the pin and the re-seal it needs, and that re-seal is exact. Whether rulings 259 (class 6) and 270 let a delegate re-seal §22 is the founder's question, as the brief says, and I do not answer it. Three advisories are conditions on the landing: A3 (a hedge promoted to a demand in a sealed file), A4 (cited records missing from the tip and from main) and A5 (the landing's commit shape).

**Unit and clock.** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/login1-5105`, branch `claude/login1-5105`.
- Start, 07:34:44 IST: HEAD `5de732424cec71e3a8c034db646921378af36215`, porcelain 0, four commits on `e397136c5` (ancestor check exit 0), 0 containers named 5109.
- Close, 08:06:04 IST: the same HEAD, porcelain 0, 0 containers named 5109.

**How I worked.**
- I exported the tip with `git archive 5de732424 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'` into my scratch, as `tip/`, `work/` (for sabotages) and `idx/` (a `git init` plus `git add -A -f` index: 1762 files, the same count as the tip's tracked set minus the walls).
- A `find` for walled names, `*DOSSIER*`, `crucible/ANSWERS*` and `.env` printed nothing.
- bcrypt 5.0.0 went into `scratchpad/5109/site` only. `python3 -c "import bcrypt"` in the user site still gives `ModuleNotFoundError`. The wheel is `cp39-abi3-macosx_10_12_universal2`.
- Every database run used `SPINE_TEST_WORKER=5109`, one module per shell call. I wrote nothing in H or W.
- No password or hash appears below. Every password I used is fictional (`fiction-pw-5109-*`, or `é`×40).

## 1. The witness as a witness
- **Red on main's code.** Main's `session.py` (`git show e397136c5:…`) was copied into `work/` and the module run there: `Ran 3 tests in 30.882s` · `FAILED (failures=4)`.
  - Three failures are the log subtests (right, wrong, unknown handle). A sample line: `DETAIL:  Parameters: $1 = '00000000-0000-4000-8000-000000000001', $2 = 'fiction-seat-5105', $3 = '<redacted>'`.
  - The fourth is `AssertionError: 500 != 401 : Internal Server Error` (the broken hash).
  - The 80-byte leg passed on main, because pgcrypto truncates too.
  - `grep -c fiction-pw-5105` over that capture gives 0: the witness redacts its own output.
- **Green at the tip:** `Ran 3 tests in 24.865s` · `OK`.
- **The positive control proves the log was live.** In my own drive at the tip (§2), with logging raised: 80 `Parameters:` lines, 6 naming `door-5109`, 2 naming `nobody-5109`, and 0 lines carrying any of my ten passwords. On main's code the same drive found the passwords in the log (right 2, wrong 16, unknown handle 2, other campus 4, …), with the same control counts.
- **`api/oidc.py` (+4 −2):** only the module docstring changed. An AST comparison with docstrings stripped (`scratchpad/5109/bin/astcmp.py`) prints `identical modulo docstrings: True`.
  - The same comparison on `session.py` differs in exactly three nodes: `import bcrypt`, `_password_matches` and `login`.
  - The T1 crossing never carries a password, and the 410/503 retirement lines are unchanged. Those are covered by `test_session_oidc` (40 OK), not by the new witness.
- What the witness would miss is in A1, A2 and A8. Proxy and deployment logs are outside the code. `RAISE NOTICE` cannot carry a password the database never receives (reasoned, not driven).

## 2. The cure's behaviour, driven by me
Driver: `scratchpad/5109/bin/drive_5109.py`. It seats with pgcrypto, raises logging after seating, and replaces `session.bcrypt` with a counting `checkpw`. Each case below is tip result, then main's result for the same case.

| Case | Tip | Main |
|---|---|---|
| right password | 200, cookie set, `operator_id` = the tenant-1 seat; 1 bcrypt call | 200 |
| wrong password | 401, flat sentence byte-equal to main's; 1 call | 401 |
| unknown handle | 401, same sentence; **0 calls** | 401 |
| disabled seat | 401, same sentence; 0 calls | 401 |
| tenant-1 handle with the other campus's password (same handle seated in a second fictional tenant) | 401; 1 call | 401 |
| handle seated only on the other campus | 401; 0 calls | 401 |
| broken hashes `$2a$`, `$2$`, cost 3, short | 401, flat; 1 call each | **500** |
| broken hash with a non-ASCII body | 401 | 401 |
| pgcrypto 80-byte, exact | 200 | 200 |
| pgcrypto 80-byte, same first 72 bytes + other tail | 200 | 200 |
| pgcrypto 80-byte, first 71 bytes + other | 401 | 401 |
| pgcrypto 72-byte, exact | 200 | 200 |
| pgcrypto 72-byte, first 71 bytes | 401 | 401 |
| pgcrypto 72-byte, plus a 73rd byte | 200 | 200 |
| multibyte 80 bytes / 40 chars | 200 | 200 |
| 81 bytes, cut falls mid-character | 200 | 200 |
| empty password | 422 | 422 |
| NUL byte | 422 (`storable_text`, before any connection) | 422 |
| 257 characters | 422 | 422 |

- The `[:72]` byte cut matches pgcrypto's truncation at every boundary I drove.
- No response body carried a password or a `$2` hash.
- 0 server-log lines carried a bcrypt hash body.
- The tenant predicate holds: `_SEAT_SELECT` still has `WHERE o.tenant_id = %s AND o.active AND`, and `UNIQUE (tenant_id, handle)` is in 0092.

## 3. The sealed pins and the re-seal
- **The pins.** `bcrypt==5.0.0` is in `pyproject.toml` (a list entry with a two-line reason comment), in the Dockerfile (`"bcrypt==5.0.0"` and the header "THE FIVE PINNED DEPS (…)"), in the workflow line `"bcrypt==5.0.0" "httpx==0.28.1"`, and in the identical line in §22's block.
- **The seal is exact.** `scratchpad/5109/bin/seal.py` imports the tip's `section22_manifest()`:
  - `sha256(manifest) = d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e` = `CANON_SECTION22_SHA256`;
  - `manifest == CANON_SECTION22_MANIFEST: True`;
  - all five blocks are byte-equal to their live files (`block==live: True` ×5);
  - only the workflow line moved, `694d3454…` → `34c88f30…`.
- **The checks pass.**
  - `python3 -P evals/check_pins.py`: exit 0, "§22 seal: ✓ intact (5 blocks)", vision and contract pins ✓.
  - `test_section22_seal`: `Ran 12 tests in 0.640s` · `OK` (T9 included).
  - `test_health_seam`, which contains `DockerfileDeclaration`: `Ran 31` · `OK`.
- **Nothing else moved.**
  - `3_Engineering.md` (difflib over the whole file) has exactly two hunks: line 1362 (the install line) and line 2191 → 2191–2195 (§18). The Card region is untouched.
  - The preserved row is byte-exact: exactly one tip line equals `"> " + main's row`, and 0 unquoted copies remain.
  - The Dockerfile has 2 hunks, `pyproject.toml` 1, the workflow 1 line, and `check_pins.py` 2 (the manifest line, plus the history entry and constant).
  - The history entry follows the 2026-09-24 entry's form and says "UNDER HIS STANDING AUTHORITY, NOT BY HIS HAND".
  - The §18 header's words are honest about whose keystrokes these were.
- **Sealed paths touched.** `SEALED` ∩ the diff is **five**: `.github/workflows/ai-code-gates.yml`, `3_Engineering.md`, `Dockerfile`, `evals/check_pins.py`, `packages/spine/pyproject.toml`. No other sealed path moved, and neither did `CAMPAIGN_CONTRACT.md` or `1_Vision.md`.
- **`check_landing.py`'s sealed rule.**
  - Run read-only from W (`python3 -B -P evals/check_landing.py --base e397136c5 --head 5de732424`): `✗ REFUSED — check(s) 1, 3`. Checks 1 and 3 refuse because none of the four commits carries a `Landing-Basis`. Append-only ✓, digests ✓, person-data ✓.
  - I then called the tip's own `check_sealed` on the five paths with a synthetic one-commit range (`scratchpad/5109/bin/sealed_rule.py`):
    - `founder 2026-10-13 · rulings 259 (class 6) and 270` → ok=True, "✓ 5 sealed path(s) touched, every commit in range declares the founder's own dated word";
    - `unattended · …` → REFUSED;
    - no basis → REFUSED.
  - So the declared basis meets the machine rule, provided every commit in the range carries it (A5).

## 4. Sabotages
Each sabotage was applied to `work/…/session.py` by `scratchpad/5109/bin/sab.py`, run, then restored. `cmp` against the tip blob was 0 after every one.

| Sabotage | Result |
|---|---|
| S1 (password back into SQL) | `FAILED (failures=4)`: 3 log subtests, plus the broken hash at 500 |
| S2 (no 72-byte cut) | `FAILED (failures=1)`: `401 != 200` (80-byte leg) |
| S3 (`ValueError` uncaught) | `FAILED (failures=1)`: `500 != 401` |
| S4 (password logged at debug) | `FAILED (failures=3)`: "the application's own log carried the password" ×3 |
| S5 (verifier always yes), witness + `test_session` | `Ran 21 tests` · `FAILED (failures=4)`: broken hash `200 != 401`, the status triple `(200, 200, 401)`, `test_login_is_an_anti_oracle` and `test_the_password_is_actually_verified` |
| Mine, O1 (`checkpw` arguments swapped) | `FAILED (failures=2)`: triple `(401, 401, 401)`, 80-byte 401 |
| Mine, O2 (plain string equality) | `FAILED (failures=2)`: the same two |
| Mine, O3 (`password[:72].encode()`, a character cut) | **`OK`, survives** (A1). Under O3 my drive gives 401 for both multibyte seats. |
| Mine, O5 (`print` of the password to stdout) | **`OK`, survives** (A2) |

## 5. The record
- Entry 32 is +15 −0, appended after entry 31 (the last on main). It names the five sealed paths and the rulings, and its door lines read OWED.
- `test_session_oidc.py`'s dated note is accurate: a plaintext at rest still fails closed, now by `ValueError` → 401, which I drove.
- `test_health_seam`'s count goes 4 → 5 with its reason; set equality is unchanged, so it is not a weakening.
- `python3 -B -P tools/archmap.py --check` prints "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (164 files, 155 `test*.py`).

## 6. Module runs at the tip, one per call
The witness ran in `tip/`; everything else in `idx/` (the same archive).

| Module | Result |
|---|---|
| new witness | 3 OK |
| `test_api` | 23 OK |
| `test_console` | 54 OK |
| `test_session` | 18 OK |
| `test_session_oidc` | 40 OK |
| `test_health_seam` | 31 OK |
| `test_section22_seal` | 12 OK |
| `test_suite_integrity` | 6 OK |
| `test_fictional_register` (indexed) | 13 OK |
| `test_stranger` (indexed) | 34 OK |
| `test_tenancy_guard` | 11 OK |
| pgcrypto-seat `test_disposition_preflight` | 6 OK |
| pgcrypto-seat `test_ledger_as_recorded` | 4 OK |
| pgcrypto-seat `test_console_text_boundary` | 8 OK |
| pgcrypto-seat `test_journey_2_operator_accepts` (a bound file) | 1 OK |

- **Person-data guard:** `✓ clean over 296 added line(s) in 12 file(s)`. 296 is the sum of the numstat additions: 1+6+2+4+24+15+4+34+3+3+190+10.
- **Ruling 123:** `tools/stranger_sources.json` binds 14 files. Re-hashed at the tip: 0 mismatches, none of the 14 in the diff, and the JSON itself untouched.
- **No other production path sends the password to SQL.** `git grep -e 'crypt(' -e password_hash 5de732424 -- packages web/src tools scripts infra ':!packages/spine/tests' …` finds only `session.py` (two docstrings, one comment, and the hash read at :708). In `db/` only migration 0092 matches, with 6 lines; I took the count only, not the content. `body.password` flows only to `session.py:711`. The 422 handler echoes no input (`app.py:54-72`).

## BLOCKING
**None.**

## Advisory
- **A1. The witness does not cover a multibyte password over 72 bytes.**
  - Sabotage O3 (`password[:72].encode()`, cutting characters instead of bytes) leaves the witness green, because its `LONG_PW` is ASCII.
  - Under O3 my drive refuses both legitimate multibyte seats (`é`×40, 80 bytes; and `a`+`é`×40, cut mid-character) with 401.
  - A grep finds no non-ASCII password in any test.
  - Cure (a maker's, red-first with O3 as the sabotage): one multibyte seat over 72 bytes in the witness.
- **A2. F2 only reads `logging` records that reach the root logger.**
  - Sabotage O5 (`print` of the password to stdout) leaves the witness green. A logger with `propagate=False` would also be missed (reasoned, not driven).
  - Either capture stdout and stderr, or name this ceiling in the witness's NOT WITNESSED block.
  - A password sent to SQL encoded (bytea, hex or base64) would also escape the substring check. That is reasoned, not driven.
- **A3. A hedge is promoted to a demand, in a sealed file and in the register.**
  - Entry 32 says "door 5029's A3 was the demand", and `check_pins.py`'s new history entry says "The door was 5029 (its A3)".
  - Door 5029's A3 (`exchange/session-2026-10-11-claude/floors/DOOR-AC16-b-r3-5029.md:131-134`) calls the login "pre-existing design, outside the unit", and says it is "worth a docket line beside QUEUE-AUTH-1; not this unit's to cure". It demands no pin.
  - The direct trace for this pin is item 51 and ruling 270's question ("item 51 needs the first").
  - The hand should correct this wording before landing, and carry it to the founder together with the seal question. It is a fact claim about 259 class 6's "when a door demands it".
- **A4. Three cited records are absent from both the tip and `main`.**
  - `exchange/RULINGS_2026-10-13.md` and `exchange/session-2026-10-11-claude/INV-LOGIN-LOG-1-5093.md` are tracked only on H's unpushed records commit `ee828ab2a`; `git ls-tree main` prints nothing for the rulings file.
  - Item 51 is not in the tip's `FOUNDER-BATCH-2026-10-11.md` (0 matches for `LOGIN-LOG-1`).
  - `check_pins.py`, the §18 row, the `pyproject.toml` comment and entry 32 cite these records. They must land with or before this unit.
- **A5. The commit shape and the authority question.**
  - `check_sealed` passes only if every commit in the range declares `founder <date>`. The four maker commits declare none (measured REFUSED, checks 1 and 3), so the landing must be one commit, or every commit must declare.
  - The machine cannot judge whether 259 class 6 and 270 count as "his word" for a §22 re-seal.
  - `check_pins.py:69-70` ("never a delegate") and `:184` ("A §22 change re-seals by his hand, in the same act, or it is a fork") stand unedited directly beneath an entry that says "NOT BY HIS HAND". The contradiction is disclosed, not resolved, and it is the founder's to settle.
- **A6. A behaviour change the maker did not name.**
  - A correct `$2b$` hash now signs in: 200 at the tip, 401 on main (pgcrypto refused it; measured).
  - No seat carries one, and the CHECK already admits `$2[aby]`. It is a benign correction and should be named in the record.
- **A7. Precondition for the gate on this machine.**
  - bcrypt is not in the user site, so `scripts/land.sh`'s oracle will go RED on import until it is installed. Installing it is a supplier act and the hand's call.
  - CI and the image install bcrypt from the pins. Neither was driven.
- **A8. Two passwords the witness sends but never checks for.**
  - It asserts absence only for PW, WRONG and GHOST_PW. BROKEN_PW and LONG_PW go through the same SQL but are not checked in the log. Low risk.

## Could not verify
- Whether rulings 259 (class 6) and 270 authorise a delegate's §22 re-seal. This is the founder's question by the brief, and I did not try to settle it.
- CI on Linux or Python 3.12, and a Docker build of `python:3.14-slim` with bcrypt. Neither was run.
- The timing shape: I counted bcrypt calls and did not time anything.
- Leaks of an encoded password, proxy or deployment logs, and `RAISE NOTICE`. Reasoned only.
- Which modules were in the maker's batches A and B. Neither its report nor its captures name them, so I ran four pgcrypto-seat modules of my own choosing.
- The full oracle and `land.sh`, which are on the never-line.

**Disclosures.**
- H's porcelain at close shows 2 modified and 11 untracked entries. The harness snapshot at my start showed 2 and 5. The six new untracked files are other workers' reports (5026, 5106, 5061, 5084, 4976, 5098); I wrote none of them.
- My scratch captures `sab_O5.out` and `drive_*.out` hold only fictional passwords and are not reproduced here.
- I read door 5029's round-3 report, lines 131-138, read-only.
- Everything I wrote is under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5109/`: the captures `*.out`, the scripts in `bin/`, and the copies `tip/`, `work/` and `idx/`.

SAFE
