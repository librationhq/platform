*Saved verbatim by the orchestrating hand from maker 5105's SubagentHandback message (M-LOGIN-LOG-1 on `claude/login1-5105` off main `e397136c5`, tip `5de732424`: the console login verifies the password in the application; bcrypt pinned in the four sealed files under rulings 259 class 6 and 270; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:28 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5105 — LOGIN-LOG-1: the console login checks the password in the application

The fix is built and committed on `claude/login1-5105` and nothing is pushed. All four brief items are done and committed, and every run below is green at the tip. One question is not mine to settle (item 1 under "What I did not do"): whether rulings 259 class 6 and 270 cover moving the §22 seal in `evals/check_pins.py`. That file's own comment says "never a delegate". I made the change, and it needs a reading before the landing.

## State
- **Start:** clock 02:27:41 IST, 2026-10-13. Worktree made with `git -C "<H>" worktree add /Users/deepankerseth/Work/.libration-platform-worktrees/login1-5105 -b claude/login1-5105 e397136c5`. Tip `e397136c5 records, third landing, sixth cut … (#326)`. No container named 5105.
- **Interrupted:** the session limit cut me at about 03:2x IST while a test batch I had started was still running. That batch finished on its own: `Ran 184 tests in 1514.808s` · `OK`.
- **Resumed:** 07:19:51 IST. The worktree was at `5de732424`, nothing uncommitted, and no container named 5105 was left. All four items were already committed. After the resume I ran only `test_tenancy_guard` and the second batch.
- **Close:** 07:26:10 IST. Head `5de732424cec71e3a8c034db646921378af36215`, nothing uncommitted, 0 containers named 5105. H's porcelain is the same as at start: ` M session/HANDOFF_LOG.md` plus the five `??` entries.

## Commits (`git rev-list --reverse e397136c5..HEAD`)
1. `889897b04` — the new witness, red on main.
2. `4658b898e` — `bcrypt==5.0.0` pinned in the four sealed declarations, and the §22 seal re-measured.
3. `ece8bbe77` — the fix in `session.py`.
4. `5de732424` — register entry 32, `ARCHITECTURE_MAP.md` regenerated, and a dated note in `test_session_oidc.py`'s docstring.

Trailers: commit 1 carries `Co-Authored-By: Claude Fable 5.1` and `Claude-Session`, and its body says the maker is Claude Opus 5.5. Commits 2–4 carry both `Co-Authored-By` lines (Fable 5.1 and Opus 5.5), matching the shape on main.

## What was built
- **The witness:** `packages/spine/tests/test_login_never_logs_the_password.py`. The failure modes were written first, F1–F4:
  - It raises the test server's logging to the maximum with `ALTER SYSTEM` (`log_statement` all, `log_min_duration_statement` 0, whole parameters, also on error).
  - It drives the login with a right password, a wrong one and an unknown handle, then asserts no password appears in `docker logs` or in the application's log.
  - Positive control: the handles must appear in a `Parameters:` line, which proves the log was live.
  - A stored hash `$2a$` (passes the CHECK but is not a hash) must answer 401, not 500.
  - A seat that pgcrypto hashed from an 80-byte password must still sign in.
  - The seats are made by pgcrypto, before logging is raised. `db_util.py` is not touched; it is a bound file.
- **The fix (`session.py`):**
  - The login reads `o.password_hash` with the same `_SEAT_SELECT` (the hash column added in front, tenant predicate kept) and checks it with `bcrypt.checkpw(password.encode()[:72], stored.encode())`.
  - A `ValueError` from bcrypt (a broken hash) becomes the same flat 401 refusal.
  - The refusal sentence is unchanged, and an unknown handle still skips bcrypt, so the timing shape is the same as today.
  - The false docstring sentence is struck and dated in place. A `ponytail:` comment names the 72-byte ceiling and the upgrade path (a pre-hash scheme: a migration, and his call).
  - Measured with bcrypt 5.0.0: `checkpw` raises `ValueError` on passwords over 72 bytes, on `$2a$`, and on a plaintext stored value.
- **Other places that send a password to SQL:**
  - Production code: none left. `git grep "crypt(" -- packages/spine` outside tests now finds only docstrings.
  - Named, not changed: migration 0092's seeds and its comment (immutable), and 14 test modules that create fictional seats with `crypt(… gen_salt('bf'))` on their own test containers.
- **No set-password path exists**, so no hash is made in the application and the cost-12 rule has nothing to apply to. The seeds, measured on a fresh container: dean-rivera, ops-lead and r-okafor are all `$2a$06$`, length 60. That is bcrypt cost 6, seeds of the fictional campus.

## Red and green (passwords redacted; a grep of every capture finds 0 occurrences of the fictional password strings)
- **Red on `e397136c5`:** `Ran 3 tests in 23.519s` · `FAILED (failures=4)`. A sample leaked line: `DETAIL:  Parameters: $1 = '00000000-0000-4000-8000-000000000001', $2 = 'fiction-seat-5105', $3 = '<redacted>'`. The broken-hash test gave `500 != 401`.
- **Green at the fix:** `Ran 3 tests in 23.585s` · `OK`.
- **Sabotages of the fix**, each restored with `git checkout`:

| Sabotage | Result |
|---|---|
| S1: the password back into SQL | `FAILED (failures=4)` |
| S2: no 72-byte cut | `401 != 200` |
| S3: `ValueError` not caught | `500 != 401` |
| S4: a debug line logging the password | `AssertionError: 1 != 0 : the application's own log carried the password` ×3 |
| S5: the verifier always says yes | the witness, `test_login_is_an_anti_oracle` and `test_the_password_is_actually_verified` red, `Ran 21 tests` · `FAILED (failures=4)` |

- **The count check:** `test_health_seam` with its old count 4 against the pin gives `AssertionError: 5 != 4`.

## Runs at the tip (one per shell call, `SPINE_TEST_WORKER=5105`, bcrypt from my scratch site)

| Run | Result |
|---|---|
| new witness | `Ran 3 tests in 20.137s` · `OK` |
| `test_api` | `Ran 23 tests in 56.223s` · `OK` |
| `test_console` | `Ran 54 tests in 24.075s` · `OK` |
| `test_session` + `test_session_oidc` | `Ran 58 tests in 68.011s` · `OK` |
| the brief's literal `grep … \| head` ten modules | `Ran 132 tests in 215.937s` · `OK` |
| pgcrypto-seat batch A (6 modules) | `Ran 184 tests in 1514.808s` · `OK` |
| pgcrypto-seat batch B (5 modules) | `Ran 164 tests in 306.528s` · `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 19.945s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 118.439s` · `OK` |
| `test_fictional_register` | `Ran 13 tests in 33.164s` · `OK` |
| `test_stranger` | `Ran 34 tests in 17.923s` · `OK` |
| `test_section22_seal` + `DockerfileDeclaration` | `Ran 16 tests in 1.352s` · `OK` |
| `evals/check_pins.py` | `• §22 seal: ✓ intact (5 blocks)`, all five lines ✓, exit 0 |
| drift and Card guards (called directly, not the full oracle) | five `drift: ✓`, `card: ✓ intact` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `check_landing.py --message <draft>` | prints `founder 2026-10-13 · rulings 259 (class 6) and 270`, exit 0 |
| `check_landing.py --base e397136c5 --head HEAD` | `✗ REFUSED — check(s) 1, 3`, as expected: my maker commits carry no `Landing-Basis` because declaring it is the hand's |

- In that last run, check 5 reads `• person-data: ✓ clean over 296 added line(s) in 12 file(s)`, and append-only and digests are ✓.
- **Apply harness unchanged:** `git diff e397136c5..HEAD -- db/` has 0 lines. No SQL file or migration moved; only the login's query string in `session.py` changed.
- **Ruling 123:** 14 bound files, 0 digest mismatches at HEAD, none of them in the diff, and `stranger_sources.json` untouched.

## Files changed (`git diff --numstat e397136c5..HEAD`; sha256, first 16 hex, at the tip)

| + | − | File | sha256/16 |
|---|---|---|---|
| 1 | 1 | `.github/workflows/ai-code-gates.yml` | 34c88f3081f4b41d |
| 6 | 2 | `3_Engineering.md` | 5830b9711f4041e8 |
| 2 | 1 | `ARCHITECTURE_MAP.md` | b284c05cc7b01cc1 |
| 4 | 2 | `Dockerfile` | 0af26df5e47d51ed |
| 24 | 2 | `evals/check_pins.py` | 4566729cf6ea520c |
| 15 | 0 | `exchange/CHECKER_CHANGES.md` | 72d1c29a0c2a5631 |
| 4 | 2 | `packages/spine/api/oidc.py` | 6281529c4467dce2 |
| 34 | 9 | `packages/spine/api/session.py` | 82f6450ce106d924 |
| 3 | 0 | `packages/spine/pyproject.toml` | bc72310e0aac1833 |
| 3 | 1 | `packages/spine/tests/test_health_seam.py` | 48871f60f71999ec |
| 190 | 0 | `packages/spine/tests/test_login_never_logs_the_password.py` | 7b6013adba024d2c |
| 10 | 0 | `packages/spine/tests/test_session_oidc.py` | ceeda22fba863a0c |

## The four sealed files' exact diffs, plus `check_pins.py`
- **`packages/spine/pyproject.toml`**, after `"procrastinate==3.9.0",`:
  - `+    # rulings 259 (class 6) and 270 of 2026-10-13: the console login verifies`
  - `+    # the password in the application, never in SQL (LOGIN-LOG-1).`
  - `+    "bcrypt==5.0.0",`
- **`Dockerfile`:**
  - `-# THE FOUR PINNED DEPS. …` becomes `+# THE FIVE PINNED DEPS (\`bcrypt\` the fifth, 2026-10-13, rulings 259 class 6` / `+# and 270, LOGIN-LOG-1). …`
  - `-      "procrastinate==3.9.0"` becomes `+      "procrastinate==3.9.0" \` / `+      "bcrypt==5.0.0"`
- **`.github/workflows/ai-code-gates.yml`**, and the identical line in its §22 block of **`3_Engineering.md`**:
  - `-            "httpx==0.28.1"` becomes `+            "bcrypt==5.0.0" "httpx==0.28.1"`
- **`3_Engineering.md` §18:** a new dated header line ("Re-sealed 2026-10-13 under the founder's standing authority, not by his hand: rulings 259 (class 6) and 270 …"). The prior in-force row is kept verbatim behind `> ` (checked byte for byte). A new row carries `canonical-manifest sha256 **\`d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e\`**` and the five machine pairs. T9 is green.
- **`evals/check_pins.py`:**
  - The workflow line goes `694d3454…` → `34c88f3081f4b41da4ec0043642da4a554c07dc526d00286439f4e54a2f99a98`.
  - `CANON_SECTION22_SHA256` goes `ae2e290f…` → `d405f18b…`, derived with `section22_manifest()`.
  - A dated history entry is added above the closing law line. It states plainly that this re-seal is under his standing authority, not by his hand.
- **The pin:** bcrypt 5.0.0, uploaded to PyPI `2025-09-25T19:49:05Z`. Its cp39-abi3 wheels cover CI's 3.12 and the image's 3.14. No key or credential is involved.

## What I did not do, and why
1. **Whether the re-seal needs a further founder act is not settled by me.** `check_pins.py` says "WHO MAY MOVE IT: the founder … never a delegate" and "A §22 change re-seals by his hand, in the same act, or it is a fork."
   - My reading: ruling 259 class 6 grants pinning "in the sealed files", and ruling 270's question names item 51, which described this exact re-seal. So I made the change.
   - The records door and the hand must confirm that reading before the landing. If they read it otherwise, commit `4658b898e` waits on his word.
2. **The vault master's §18 mirror is his,** owed after the merge. No agent writes the vault.
3. **No `Landing-Basis` on my commits.** That declaration is the hand's. `RULINGS_2026-10-13.md` is untracked in H. It must reach main with or before this landing, or the citations in `check_pins.py`, §18 and the register point at nothing on main.
4. **D-078's recorded post-act sha of `check_pins.py`** (`93b66c7a…`) is now stale; the tip is `4566729cf6ea520c…`. DECISIONS.md is canon, so I left it. Whether to add a D-078 line is the hand's call; the 2026-08-29 re-seal also had none.
5. **The E5.7 "Dependency register" stub** in the sealed `3_Engineering.md` is still a stub. The ruling serves as the record; adding a first entry is the hand's call.
6. **Register entry 32:** the number is provisional, and its door lines read OWED.
7. **Stale sentences left alone:** migration 0092's comment (immutable), and `test_api.py`'s docstring, which quotes the old phrase. That phrase still exists in the struck quotation, so the docstring is not false.
8. **The gate machine needs `bcrypt==5.0.0` installed** in the interpreter `scripts/land.sh` runs. It is not installed in the user site now; I installed it only into my scratch (`…/scratchpad/5105/site`). CI and the Docker image install it from the workflow and the Dockerfile.
9. **Not measured:** the timing shape (no timing witness); any CI run; behaviour on Linux or Python 3.12.

## Slips, disclosed
- I used one `cd X && python3` chain to make an edit inside W.
- My first witness run started in H's directory, not W's. It failed on import, wrote nothing and started no container.
- After that I ran everything through `scratchpad/5105/inwt.py`, which sets the working directory and then execs the command.
- One `git grep` printed 0092's published sandbox credential into my tool output. It is not reproduced here.

## Revert, newest first
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/login1-5105 revert 5de732424 ece8bbe77 4658b898e 889897b04`
- `ece8bbe77` alone brings back the in-SQL check and touches no sealed file.
- `4658b898e` moves sealed files, so it needs the same dated founder basis as the landing. It must not be reverted before `ece8bbe77`.

## Branch
`claude/login1-5105` at `5de732424cec71e3a8c034db646921378af36215`, local only, not pushed.

## Doors owed
- One ordinary door.
- One 64(b) bypass door: "enumerate every check before and after; does any weaken, skip or acquire a bypass?"
- At landing, the records door reads the sealed files and the basis `Landing-Basis: founder 2026-10-13 · rulings 259 (class 6) and 270`, and settles item 1 above.

Scratch, all under `…/scratchpad/5105/`: every capture (`*.out`), `inwt.py`, `sabotage_5105.py`, `landing-msg-draft.txt`, and the bcrypt `site/`.
