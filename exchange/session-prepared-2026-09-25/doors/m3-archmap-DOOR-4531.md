# DOOR 4531: M-3, the architecture map generated from the tree (ordinary door; maker 4529)

*Written 2026-09-25 02:24 IST (2026-09-24 20:54 UTC, read from `date -u` in the writing session). Door 4531, Claude Opus 5.5. I built none of this. I spawned no agents. Every sabotage below was made in my own detached worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4531` and undone with `git checkout -- .`. The final `git status --short` there is empty, and HEAD is `eb58d6f3d36d7e874126ce678da9481ce698c8a0`. My scratch files are only under `<scratchpad>/4531/`. I opened no walled path. Every search I ran either stayed inside the diff's three files or excluded the walls.*

## 0. The commit pinned

- `git rev-parse HEAD origin/main origin/claude/m3-archmap-4529` returns `eb58d6f3d36d…` for HEAD and the branch, and `2a52b6a9ca79…` for `origin/main`. The three commits are `ca81aaf6` → `02e5664c` → `eb58d6f3`, and all three sit on `2a52b6a9`.
- `git diff --stat origin/main..eb58d6f3` gives: `ARCHITECTURE_MAP.md | 1404 +`, `packages/spine/tests/test_archmap.py | 137 +`, `tools/archmap.py | 406 +`, `3 files changed, 1947 insertions(+)`.
- `git diff --diff-filter=DM --name-only origin/main..eb58d6f3` prints nothing. **E\* is untouched: no test is deleted and no existing file is modified.**
- The maker's §2 hashes and line counts reproduce exactly: `59b7d020938f21c8` (406 lines), `a401c8beb3da963c` (137 lines), `d05920054de6401d` (1404 lines).

## 1. The verdict in brief

The guard does what its law says, both at this tree and under every sabotage I made against the generator and the map:
- a stale or edited map goes red;
- a generation stamp or a machine path goes red;
- nondeterminism goes red across hash seeds;
- the generator imports only the stdlib-only explorer, executes nothing else, and reads nothing outside `packages/spine/` and `db/migrations/`;
- the module is swept by shard 4/6 and runs in about 2.2 s on Python 3.12.

I checked every section of the map against an independent derivation. All agree, except that one §7 row under-reports: see A1.

There is **no BLOCKING finding.** The advisories are real:
- the read-spy is blind to `open()` and `read_bytes()` (A2);
- a non-literal router prefix makes a stale map stay green (A3);
- other code shapes are dropped silently (A4);
- a refused shape kills the whole shard process (A5);
- the drift message repeats a leaked value into the log (A6);
- the stamp tooth covers only the header (A7).

## Item 1. The guard and `--check`, run; red first

```
$ python3 -m unittest packages.spine.tests.test_archmap -v        # 3.14.3, at eb58d6f3
... test_only_the_explorer_is_imported ... ok
... test_the_committed_map_is_the_tree ... ok
... test_the_generator_reads_only_its_walk ... ok
... test_the_map_leaks_no_private_symbol_person_shape_path_or_stamp ... ok
Ran 4 tests in 2.631s
OK
$ python3 tools/archmap.py --check
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration        (exit=0)

# red first — `git checkout -q ca81aaf6` in my worktree, then back to eb58d6f3
ls: ARCHITECTURE_MAP.md: No such file or directory
AssertionError: False is not true : ARCHITECTURE_MAP.md is missing. regenerate: python3 tools/archmap.py > ARCHITECTURE_MAP.md
Ran 4 tests in 2.705s
FAILED (failures=1)                                                 exit=1
```

## Item 2. Sabotages: the guard bites each time (each undone with `git checkout -- .`)

| σ | One-hunk sabotage | Map regenerated? | Result line |
|---|---|---|---|
| σ4a | map: `**88 modules` → `**89 modules` (line 13) | n/a | `--check`: `differs from regeneration at line 13` exit=1; unittest `FAIL: test_the_committed_map_is_the_tree`, exit=1 |
| σ4b | map: one trailing space after the last newline | n/a | `FAIL … differs from the tree at line 1405`, exit=1 |
| σ4c | map: LF → CRLF | n/a | `FAIL … at line 1405: committed: <end of file> generated: <end of file>`, exit=1 (red; the message is unhelpful, see A8) |
| σ4d | map: final newline deleted | n/a | same as σ4c, exit=1 |
| σ1a | generator: `rows.sort()` in `routes()` → `pass` | no | `FAIL … differs from the tree at line 1152`, exit=1 |
| σ1a′ | the same | yes | `OK`: a deterministic reorder, correctly green (not staleness) |
| σ1b | generator: `_modules()` returns `list({…})` (hash order) | yes, `PYTHONHASHSEED=1` | seed 1 `exit=0`; seed 2 and seed 3 `exit=1` (`differs … at line 15`); unset seed (the default) `exit=1` ×3 |
| σ2a | generator: `datetime.now().isoformat()` in the header | no / yes | both: `FAIL test_the_committed_map_is_the_tree` (line 2) **and** `FAIL … the header carries a date or a sha`, exit=1 |
| σ2b | generator: a date-only `*as of <today>*` line at the end of §8 | yes | **`OK`, exit=0**: see A7 |
| σ3 | generator: `"root: " + str(ROOT)` in §7's body (not the header) | yes | `AssertionError: True is not false : map line 1321 carries an absolute path`, exit=1 |
| σ3′ | the same | no | F1 `differs … at line 1321` and F4 `line 1321 carries an absolute path`, exit=1 |
| σ5a | generator: `(ROOT/"START_HERE.md").read_text(…)` in `generate()` | n/a | `FAIL … Lists differ: ['START_HERE.md'] != []`, exit=1 |
| σ5b | the same read via builtin `open()` | n/a | **`OK`, exit=0**: see A2 |
| σ5c | the same read via `Path.read_bytes()` | n/a | **`OK`, exit=0**: see A2 |
| σ10 | product: `(ask pat@example.edu)` (fictional) added to `walk.py`'s docstring first line | no | F1 `differs … at line 773` **with `generated: The walk orchestrators (ask pat@example.edu) — …` printed**; F4 `map line 773 carries an email address`, exit=1: see A6 |

I also reproduced the maker's S2 (σ5a) and S5 shape (σ3). Nothing outside the three files names `archmap` or `ARCHITECTURE_MAP`. `git grep -ln "archmap\|ARCHITECTURE_MAP"`, with the walls excluded, prints only those three. So doctrine §1 (S2), that no E\* refuses these sabotages, holds by construction.

## Item 3. The sweep, the runner's own way

This is `evals/statespec_shards.py` loaded by path. Its import has no side effects: the lock and the signal handlers live in `main()`. I called its `discover()`, `partition(mods, 6)` and `check_complete()` at CI's `SPINE_SHARDS: 6` (`.github/workflows/ai-code-gates.yml`: matrix `[1..6]`, `python-version: "3.12"`):

```
modules: 124 | check_complete: clean
test_archmap in shard 4/6 (21 modules): test_console test_archmap test_cascade_wire test_console_approve test_console_instruction test_console_quarantine test_criteria_declared test_door_files test_full_loop_rehearsal test_intake_interstitial test_migration_release test_notify_dispatch test_pii test_proof_verify test_reassess test_runs_domain_separation test_send_worker test_stale_clock test_tenant_coherence test_tsa_charter test_worker_seams
```

**Wall time**, in the runner's child command form (`SPINE_TEST_WORKER=4 <py> -m unittest packages.spine.tests.test_archmap`), measured with `time.monotonic()` around the process:
- Python 3.12.14: 2.25 s and 2.24 s (`Ran 4 tests in 2.101s` / `2.112s`).
- Python 3.14.3: 2.48 s and 2.87 s.

With `test_door_files`, the other DB-free module of the same shard: `Ran 13 tests in 2.411s` / `OK`, exit 0.

I did not run the full shard: see Could not verify. None of the 21 shard-4 modules starts a thread (`grep -cE "threading\.Thread|ThreadPoolExecutor|daemon=True"` is 0 for each), so the F3 spy cannot catch a stray read from another module in the shared process.

## Item 4. Determinism: locale, working directory, hash seed, interpreter

I regenerated to stdout from `cwd=/` under three interpreters, two locales and three seeds, 18 runs in all. Every run was exit 0 and hashed `d05920054de6401d`, and `cmp` reported EQUAL against the committed map:

```
Python 3.14.3 / 3.12.14 / 3.9.6  ×  LC_ALL=C | en_US.UTF-8  ×  PYTHONHASHSEED=0 | 7 | random   → all EQUAL
```

`--check` and the test file run directly from `cwd=/` passed under both locales on 3.14.3 and 3.12.14, and `--check` passed on 3.12 with `LC_ALL=C PYTHONHASHSEED=99` from `cwd=/private/tmp`. I found no symlinks under the walk (`find packages/spine db/migrations -type l` prints nothing). `.gitignore` ignores nothing inside the walk (`git check-ignore` on a probe `.py` and `.sql` in the walk prints nothing).

## Item 5. Leaks: a grep of the committed map

The map was grepped at the tip:
- `/Users/`: 0 lines.
- `/(home|private|tmp|var|opt|root|etc)/`: 0 lines.
- `@`: 1 line (1146). It is the route section's own description of the decorator shape, `@<receiver>.<verb>("<path>")`, and no address.
- Runs of ten or more digits: 0.
- `HH:MM` times: 0.
- `555-01`: 0. `example.`: 0.
- ISO dates: 5 lines (382, 686, 1254, 1264, 1381). All are ruling dates inside the tree's own docstrings, which the map quotes. None is a generation stamp. The header carries none.

## Item 6. Each section's source, checked against an independent derivation (ast and grep; no import of product modules)

- **§1.** My own `ast` walk over `git ls-files packages/spine` (outside `tests/`) gives `modules 88 public symbols 391 | test files 130 test*.py 124`. The map says `**88 modules · 391 public symbols**` and `**130 files** … 124 match`.
- **§2.** My own lexer handles `--`, `/* */`, `''` escapes and **dollar-quoted bodies**. It gives totals `[57, 58, 189, 56, 52]`, the same as the map's line 1099, and `per-file disagreements: []` over 124 of 124 files. The regex ceiling the maker named (a `$$` body with a lone apostrophe) does not bite today, and neither do the `/* */` comments `_NOISE` does not strip.
- **§3.** `7144 reachable states · 29492 transitions · 45 actions` equals the design's `7144 · 29492 · 45`.
- **§4.** `grep` finds 9 `@app.` decorators in `api/app.py`, 1 `@target.get` inside `mount_console` (app.py:1355), 35 in `console_api.py` and 5 in `session.py`, which is 50. The map says `**50 routes**`, split the same way. There is one mount (`/assets`, app.py:1351).
- **§5.** The `organ(` calls in `beat()` are 10, in the same order as the map's 10 rows.
- **§6.** `grep` finds exactly two `wire:` declarations (`notify/email.py:52`, `notify/sms.py:44`), the same two as the map. The worker's `## WHAT THIS PROCESS MAY NOT INVENT` section is quoted whole (an `==` check against `ast.get_docstring` gives True). The first-line keyword list has 9 entries, and my recount is 9.
- **§7.** `hashlib.sha256` is the only constructor (11 sites, from grep). The table names agree. **But `proof/tsa.py` shows `—` under openssl, although it runs `openssl ts -reply/-query/-verify` and `openssl cms -verify` through `[OPENSSL, …]` (tsa.py:107, 122, 170, 184, 191, 219):** see A1.
- **§8.** The docstrings of `tests/test_walk_join.py` and `walk.py` are quoted whole (`==` against `ast.get_docstring`: True for both).

**Imports and execution** (`tools/archmap.py`):
- The generator imports `ast`, `enum`, `re`, `sys` and `pathlib` (archmap.py:25–31). Its one product import is `from packages.spine.statespec import explore as ex, model` (archmap.py:152).
- `explore.py` imports `collections`, `dataclasses` and `.model`. `model.py` imports `enum`, `dataclasses` and `typing`. Neither has `os.environ`, `open(`, `subprocess`, a socket or `exec` (grep).
- `packages/__init__.py`, `packages/spine/__init__.py` and `packages/spine/statespec/__init__.py` are 0 bytes each.
- The generator contains no `subprocess`, `exec`, `eval`, `os.` or `environ`.
- Every content read goes through `_read` (archmap.py:56–59), except `--check`'s read of the map itself (archmap.py:387). Directory listings are `rglob` over `packages/spine`, `glob` over `tests/` and `glob` over `db/migrations`.
- F5 (`test_only_the_explorer_is_imported`) passes: a fresh interpreter ends with exactly the five `packages.*` modules and no psycopg, fastapi, starlette or pydantic.

## Item 7. The maker's §6 reading choices: which are sound, and what a stranger would misread

- **Routes by AST rather than `app.routes`: sound.** Importing the app pulls in psycopg and FastAPI, and the SPA route exists only when `web/dist` does. The count is correct under its stated definition (Item 6). What a stranger would misread:
  - the design (§2.5) says "`app.routes` (49 today)". The map's 50 counts decorators, including a conditional catch-all and any router whether or not it is included. The map's header states this, but the register entry should say that the design's source was replaced, and why.
  - the §6 claim that the generator "refuses … rather than silently misprinting" is broader than the code. See A3 and A4.
- **Migration laws over code, with comments and literals stripped: sound, and verified** by an independent lexer (Item 6). A stranger who greps the raw text gets 57/58/193/58/77 (the maker's figure; I did not re-derive it). The map's header states the regexes, so the difference is explained in the map itself.
- **State model** (enums sorted by name, members in lifecycle order, closed literals by family): **sound.**
- **Organs in `beat()` order; the "Runs" column shows private callee names: sound.** The private-symbol tooth only matches §1's `- \`def _x\`` lines, so these do not trip it. The ceiling is that only top-level statements of `beat()` are read (A4).
- **Seams quoted, never classified: mostly sound, and a stranger would misread two things:**
  - the "Modules whose docstring's first line names a seam, an adapter or a stub" list *is* a keyword classification. Its disclosed miss, `proof/tsa.py`, is the TSA seam itself.
  - the design's "(real / fake, by the seam's own declaration)" has no per-seam column in the map. Only the worker's quoted section carries it. The register entry should say so rather than imply full delivery.
- **Proof chain by names: sound as a definition. Its openssl column under-reports `proof/tsa.py` (A1).** The design's "checkpoints, anchors, the verifier's paths" is delivered through `spine.checkpoints`, `store/anchor.py`, the six verifier layers and the files `verify.py` names.
- **Tests listed by name only; `corpus/` and `golden/` not listed: sound.**
- **Working tree, not `git ls-files`: sound for CI**, which checks out a fresh clone. Locally, a stray untracked `.py` under `packages/spine/` reds the local gate. That is fail-closed, and the maker disclosed it.
- **No quote of `START_HERE.md`: sound.** It lies outside the walk and would not be drift-checked.
- **The consequence for the hand** stands, and it is the unit's real running cost. From now on, every landing that adds a test module or a migration, or changes a public symbol, a route, an organ or a module's docstring first line, must regenerate the map in the same commit. Parallel landings conflict on the map by construction. `check_landing`'s `ALWAYS_APPEND_ONLY` is only `("fix_plan.md", "session/HANDOFF_LOG.md")` (evals/check_landing.py:199), so rewriting the map in place is not refused there.

## BLOCKING

**None.**

## Advisory

- **A1. §7 prints `—` under openssl for `proof/tsa.py`, which does run openssl. A present, silent under-report in the map.**
  - `chain()` counts an argument list only when its first element is the literal `"openssl"` (archmap.py:324–326). `tsa.py` builds its lists as `[OPENSSL, "ts", …]` and `[OPENSSL, "cms", …]`, where `OPENSSL` is resolved by discovery (tsa.py:50–52, 107, 122, 170, 184, 191, 219). So the map row reads `| \`proof/tsa.py\` | \`sha256\` | — | — |`.
  - Because the map never recorded tsa's verbs, a new verb there cannot turn the drift test red either.
  - Cure, either one: accept a first element that is a `Name` whose id is `OPENSSL`, or narrow the column's stated definition to "argument lists whose first element is the literal `openssl`" and name tsa.py as outside it.
- **A2. F3's read-spy watches only `Path.read_text`. A read through `open()` or `Path.read_bytes()` outside the walk stays green.**
  - σ5b (`open(ROOT / "START_HERE.md", …).read()` in `generate()`) gives `OK`, exit=0. σ5c (`.read_bytes()`) gives `OK`, exit=0. σ5a (`read_text`) is red.
  - At this tip every content read does go through `_read` (Item 6), so the law is met. The gap is in the witness.
  - Two ways to close it:
    - also patch `builtins.open`, or `io.open_code` / `Path.open`;
    - or add an AST assertion over `tools/archmap.py` that `read_text` appears only in `_read` and `main`, and that `open(` and `read_bytes` do not appear at all.
  - Separately, `_read`'s guard is a string-prefix test. `_read("packages/spine/../../README.md")` read 3366 characters without refusal. Only literal and globbed paths reach it today, so this cannot be exploited from the tree. A `Path.resolve()` plus `is_relative_to` check would close it.
- **A3. A router prefix that is not a literal is silently dropped. A later change to its value then leaves the map byte-equal: a stale map that stays green, for a code shape not present at this tip.**
  - The code is `prefix[…] = getattr(kw.get("prefix"), "value", "")` (archmap.py:191).
  - σ7 moved `session.py`'s literal into `_PREFIX = "/api/console"` / `APIRouter(prefix=_PREFIX, …)` and regenerated. The five session routes lost `/api/console` (`git diff`: 5 rows changed). I then set `_PREFIX = "/api/elsewhere"`. The unittest gave `OK`, exit=0, and `--check` said `byte-equal to regeneration`, exit=0.
  - Both routers use literal prefixes today (`console_api.py:236` and `session.py:190`, both `"/api/console"`), so this is latent. It is not blocking. But it contradicts the maker's §6 claim that unreadable shapes are refused. A route *path* that is not a literal IS refused (σ6b: `archmap: packages/spine/api/session.py:621 route path is not a literal`).
  - Cure: a single `raise` when a `prefix=` keyword is present and is not a `str` constant.
- **A4. Other shapes are dropped silently. Each change reds the drift test once; the regenerated map is then wrong and green.**
  - A decorator on a dotted receiver is skipped (archmap.py:211). σ8, `@_ns.router.post(`, gives `**49 routes**`.
  - An `organ(` call nested inside an `if`, `with` or `try` in `beat()` is skipped (archmap.py:255, top-level statements only). σ9 gives `**9 organs**`.
  - Neither shape exists today. Refuse them as the other unreadable shapes are refused, or name them in the section headers as ceilings.
- **A5. A refused shape raises `SystemExit` inside `generate()`, and that kills the whole shard process, not just this module.**
  - σ6 appended `router.add_api_route("/api/console/sabotage", lambda: None)` to `session.py` and ran `SPINE_TEST_WORKER=4 python3 -m unittest …test_archmap …test_door_files`. The result was exit=1 and zero `Ran` lines. The only output was `archmap: packages/spine/api/session.py:862 registers a route by \`add_api_route\`, a shape this map cannot read; teach routes() first`. `test_door_files` never ran.
  - In shard 4, `test_archmap` is the second module, so the 19 modules after it would go unreported.
  - This fails closed: the shard is red, never green. It is still a blunt failure. Raise an ordinary exception from `routes()` and `seams()`, and keep `SystemExit` to `main()`.
  - The vocabulary risk is real: `_UNREAD_ROUTES` includes the bare attribute `route`, and "route" is this product's core verb. Any future `x.route(...)` method call anywhere under `packages/spine/` would trigger this.
- **A6. The drift test's failure message prints the whole differing line. A value that reaches the map through the tree is repeated into the CI log.** This contradicts the test module's own docstring ("A failure message names a line NUMBER and a shape's CLASS, never the matched text", test_archmap.py:25–26).
  - σ10 printed `generated: The walk orchestrators (ask pat@example.edu) — …` (fictional).
  - `eb58d6f3` cured F4's message; F1's (test_archmap.py:67–70) and `--check`'s (archmap.py:393–396) still print full lines.
  - The source already carries the value, so the log is a second copy, not a first leak. Either narrow the docstring's claim, or have F1 print the committed line only when F4's shapes do not match it.
- **A7. F4's stamp tooth scans only the header. A date-only stamp anywhere else stays green on the day it is generated.**
  - σ2b (`*as of <today>*` appended to §8, regenerated) gives `OK`, exit=0. F1 turns red only on a later calendar day.
  - The header scope is deliberate, because the quoted docstrings carry ruling dates (Item 5). The cheap cure is to also scan the generator's own string literals, not the quoted text, for date-producing calls (`datetime`, `date.today`, `time.`). An AST check on `tools/archmap.py` would do it.
- **A8. Smaller points.**
  - For a whitespace-only or line-ending difference, the drift message reads `line 1405: committed: <end of file> generated: <end of file>` (σ4c, σ4d). It is red but tells the reader nothing. `repr()` of the tail bytes would.
  - `_NOISE` does not strip `/* */` comments. It does not matter today: my block-comment-aware lexer agrees on all 124 files. It is an undisclosed ceiling beside the `$$` one.
  - `ast.unparse` output (organs, seams, wires) can in principle differ between Python versions. Today 3.9, 3.12 and 3.14 agree byte for byte. If a hand regenerates on 3.14 and CI checks on 3.12, a future unparse change would show as a false red. Name the regenerating interpreter in the regenerate line, or in the register entry.
  - F4 reds on any fictional email or `555-01xx` in a docstring first line or in the three quoted docstrings. That is lawful in the tree but forbidden in the map. A future author will meet it as a surprise. The failure message could say "reword the docstring's first line".
  - The maker's draft register entry says "three teeth" (plus F1, that is four tests: correct). It says "No existing check is touched", which is true (Item 0). The bypass door, not I, answers the bypass question.

## Could not verify

- **Linux byte-equality under CI's Python 3.12.** No Linux host or container was given to me, and I started none. Everything in the generator is pure Python with explicit UTF-8, codepoint sorts, `as_posix()` and no symlinks in the walk. I established it on this Mac only (Item 4). CI's shard-4 job is the first Linux witness.
- **The full shard 4/6 run and its wall time.** It builds `spine-intake-test-pg-4`, which is shared across worktrees and opens with `docker rm -f`, and the brief gave me no container. I established the module's own time (about 2.2 s on 3.12) and its placement, not the shard's total.
- **`evals/check_landing.py`, `test_suite_integrity` and `test_fictional_register` over this range.** The brief did not name them and I did not re-run them. The maker reports all three green (its §3); that remains the maker's claim.
- **The bypass question** (does any existing check weaken, skip or acquire a bypass?). That is the bypass door's mandate. I only established that nothing but three added files changed.

SAFE
