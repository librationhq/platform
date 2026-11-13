*Carried by the landing engine, the account's home directory written as `<HOME>` (ruling 287), 1 time; the original's sha256 is `577fd93fee49d541`, as this directory's README records.*

*Saved verbatim from the report of maker 7358 on J3-STALE; nothing below this line is added or removed.*

#7358 — MAKER: J3-STALE re-cut onto main `ee6dc5920`: the doored module carried, two base clauses cut, the map regenerated, a manifest in main's form, on `claude/j3-stale-recut-7358`

**Status: COMPLETE.** Branch `claude/j3-stale-recut-7358`, head `94f6e241b81a65888857cd69872397bf247e4fba`, three commits on M. The module at c1 is T's blob; c2 cuts two clauses the re-cut made false (text only, `ast`-equal to D's and T's on 3.12 and 3.14). Green on main merged with the head on 3.12 (r3, `Ran 1 test in 247.724s`, `OK`) and 3.14 (r2, `Ran 1 test in 120.962s`, `OK`); σD1a red at J3:288 and σD2 red at J3:242 on M's fixture. Both dries pass; check 6 clean on a landing-shaped commit; scans clean. Rows not run are named in §8 and §13 and left to CI. No STOP clause met.

Worker 7358 (Opus 5.5, high), stream C, under root 6319. `shasum -a 256` of the brief printed `23ec9d726c3a3178fd55454a515dd65e969a3d915a468978c96a88e1a63d5499`, the value I was given. STARTED records `2026-11-11T22:16:37.921096+00:00`; mandatory stop 2026-11-12T03:16:37Z, hard stop 03:26:37Z, each extended by the one gate wait, 173 s (§14): 03:19:30Z and 03:29:30Z. Times are UTC from the system clock unless marked IST.

Notation. W is the reviews folder; `W/7358/` is mine. C = `<HOME>/Work/libration-worktrees/j3-stale-recut-7358/clone` (a fresh clone of origin borrowing the hand's object store read-only); S = `.../j3-stale-recut-7358/s` (my scratch trees, stand-ins and engine archive). M = `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33`; MB = `7d9185acef112b0da5b3123350f9de6e9428066c`; T = `60b4fba78a81a16e684737ba9d50256043beaa73`; D = `46749bcdc39343d38050fb2931a0af5c494ebc4f`; HD = my head. `J3:n` is line n of the module (294 lines at T, D and HD). `evidence/…`, `scripts/…`, `msgs/…`, `saves/…` are under `W/7358/`.

## 1. Main, the date, preflight (`evidence/preflight.txt`)

- `shasum -a 256 W/7358/BRIEF.md` → `23ec9d72…d5499` (whole value in the file).
- `date` → `Thu Nov 12 03:47:47 IST 2026` (the local date of the dries: 2026-11-12).
- `git ls-remote` at 22:17:47Z: `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33	refs/heads/main`; `60b4fba78…	refs/heads/claude/j3s-cure-7163`; `46749bcdc…	refs/heads/claude/j3s-prep-7131`; `25f0f8eee…	refs/heads/claude/j3s-prep-7118`; `0e2af68c7…	refs/heads/land-a-new-end-to-end-test-refuses-journey-three-s-forged-ap`; RP-1 `bde2eca1d`, BARE-HELP-DANGER `c299282a8`, BC2 `ab4a40f27`, ALARM `1184e02d9`, hr2 `a50f329de` and `4233faa4d`, ENGINE-ADMITS-CODEX `14cc13949`, J4 `945413d6e` (all as the brief names them). `ls-remote rc=0`.
- `gh pr list --state open` printed nothing, `gh rc=0`: no open pull request, so no wait.
- GATE-ACTIVE absent; DRAIN absent. 3.12: `3.12.14 psycopg 3.3.4`; 3.14: `3.14.3 psycopg 3.3.4`. `docker ps -a … | grep -c 7358` → `0`. Load `{ 124.86 117.96 109.07 }`; swap `used = 6843.88M` of `8192.00M`.
- The clone: `git clone --reference "$H"` refused (`reference repository … as a linked checkout is not supported yet`, clone=128); I cloned with `--reference` to H's common git dir (`…/Libration AI Platform/.git`), read-only through alternates (`clone=0`, HEAD `ee6dc5920…`). Fetched by explicit refspecs only (main, the cure, both preps, #363's landing branch, `+refs/heads/claude/*`): `fetch=0`; `origin/claude/j3s-cure-7163` = T and `origin/claude/j3s-prep-7131` = D (rev-parse). `git for-each-ref | grep -c codex/` → `0`.

Re-measured before the final dries: see COMPLETION.json (`final_dries`, its first line `main at the final dries: …`) and `evidence/main_final.txt`. Main stood at M at every read up to this file's close: 22:17:47Z (preflight), 23:04:46Z (the rehearsal dries), 02:14:08Z (`evidence/main_close.txt`, with `gh pr list --state open` empty, `gh rc=0`).

## 2. The stack (`evidence/stack.txt`, `scripts/stack_7358.py`)

`git merge-base M T` → `7d9185ace…` (= MB). `git log MB..T`: 8 commits. MB..M: `30` commits, `30` distinct stable patch-ids.

| commit | subject | patch-id (16) | same patch in MB..M | refs containing it |
|---|---|---|---|---|
| `7be346692` | test: a witness for G-J3-f — journey 3's forged approvals refused | `e093590df43a7515` | - | j3-stale-approvals-6803, -6850, -6877, -6891, j3s-cure-7163, j3s-prep-7118, j3s-prep-7131 |
| `6af036c7f` | test: G-J3-f's guard leg reads the whole database, not four tables | `5b87df7a7305f626` | - | -6850, -6877, -6891, j3s-cure-7163, j3s-prep-7118, j3s-prep-7131 |
| `10ac161aa` | test: G-J3-f's approvals come from two live sessions, and the digest has a control | `7db9a80a0cec09c3` | - | -6877, -6891, j3s-cure-7163, j3s-prep-7118, j3s-prep-7131 |
| `c8b1370e3` | test: G-J3-f's docstring names each citation's file, and says two claims in its own words | `ce8782a5ae5846d8` | - | -6891, j3s-cure-7163, j3s-prep-7118, j3s-prep-7131 |
| `25f0f8eee` | landing: add tools/landing/manifests/j3-stale.toml and regenerate the map for this unit | `13d1a15f43ef2617` | - | j3s-cure-7163, j3s-prep-7118, j3s-prep-7131 |
| `46749bcdc` | landing: make the J3-STALE manifest true in any landing order | `98e6f4693044d7d1` | - | j3s-cure-7163, j3s-prep-7131 |
| `720bbc099` | test: j3's docstring dates its line citations, and one comment drops main | `eaef91742eacd7fc` | - | j3s-cure-7163 |
| `60b4fba78` | landing: j3-stale's manifest takes the text cure and its population | `029b3cd7b974c1ee` | - | j3s-cure-7163 |

Every containing ref is the unit's own history (all `origin/claude/…`). No commit of MB..M carries any of these patches. **No stack (S4 not met).** #363's landing branch `0e2af68c7` contains none of them (a squash).

## 3. The branch and its commits (`evidence/commits.txt`)

Branch `claude/j3-stale-recut-7358` in C, created at M (`switch=0`), porcelain 0 after each commit. Each commit was first built as a scratch commit (`git commit-tree`, under `refs/scratch/c1`, `c2`, `c3c`) and the branch commit's tree equals it.

| commit | parent | tree | subject | numstat | msgs file sha256 | `%B` sha256 |
|---|---|---|---|---|---|---|
| c1 `8f40880aca98a3b71badc164edc86f559ce72913` | M | `e3916ad1…` (= scratch `85773d7dd`'s) | test: add journey three's stale-approvals end-to-end test and regenerate the map | `2 1` map, `294 0` module | `cb94b4878177ebe4…` | `357b8a12048b563f…` |
| c2 `5ac05415ca81b44dea4daeecbb3d8916fdf212a5` | c1 | `49dc0295…` (= scratch `1fe88ace4`'s) | test: cut the base clause from the stale-approvals test's docstring and a comment | `2 2` module | `25f70855ea66f65b…` | `21458021958623ba…` |
| c3 `94f6e241b81a65888857cd69872397bf247e4fba` | c2 | `d76edf30…` (= scratch `182ffe487`'s) | landing: add tools/landing/manifests/j3-stale-recut.toml for this unit | `103 0` manifest | `b1c54dc0cf655411…` | `8f1a8e13779c239b…` |

Author of each: the unit's own author line (`git log -1 --format='%an <%ae>' T`, the same name and address; printed in `evidence/commits.txt` by name only here). Each message ends with the brief's two trailer lines. The shape is the brief's (c1, c2, c3).

**Files at HD** (`git diff --numstat --no-renames M HD`):

| path | over M | lines | bytes | sha256 (16) | blob (12) |
|---|---|---|---|---|---|
| `ARCHITECTURE_MAP.md` | +2 −1 | 1704 | 96094 | `762be9ae2df4fec5` | `72ca9f176977` |
| `packages/spine/tests/test_journey_3_failure_stale_approvals.py` | +294 | 294 | 19946 | `b655b2766887a469` | `7624fc41f84f` |
| `tools/landing/manifests/j3-stale-recut.toml` | +103 | 103 | 10680 | `bd7564f3a1ef63e7` | `567b8dd7e46f` |

**The map.** `scripts/regen_map.py` (the tree's own `tools/archmap.py`, its stdout written whole): `archmap generate exit=0 bytes 96094 | --check exit 0 archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. `git diff -U0 M c1 -- ARCHITECTURE_MAP.md`: two hunks, the count line (`**179 files** … 170 match` → `**180 files** … 171 match`) and one added row `` - `test_journey_3_failure_stale_approvals.py` ``. `git diff --name-only M c1` is exactly the map and the module. `tools/archmap.py --check` at HD under `-I -B`, both interpreters (`evidence/archmap-check.txt`): `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `# exit 0` on 3.12 and on 3.14.

**Manifest name.** `j3-stale-recut.toml`, by main's precedent for a re-cut (`pg-1-recut.toml`, `fd1-recut.toml`, `wp0-recut.toml`); the id stays `J3-STALE` as the brief orders, so the tag and glob find REC's saves of this unit. T's `j3-stale.toml` is not carried.

## 4. The module's bytes (`evidence/byteproof.txt`, `evidence/byteproof-c2.txt`)

- At c1: `blob HEAD c04cbdc9a8997f1a24f1173fc0e5e37f45ecf424 T c04cbdc9a8997f1a24f1173fc0e5e37f45ecf424 D 3e10a1dca3edf4912006c1ec6c62702bad23c799`.
- At HD (after c2), blob `7624fc41f84f981640c294697fabcfedb2ae4ab8`; `git diff -U0 T HD`: two hunks, `@@ -96 +96 @@` and `@@ -110 +110 @@`, numstat `2 2`, lines `294` → `294`.
- **`scripts/ast_7163.py`** (docstrings removed, `ast.dump` compared), at HD, each interpreter:
  - 3.12: D vs HD `equal True` (`e6e22f485e237661` both), T vs HD `equal True`; control one-byte code change (`401`→`403` at J3:242, `scripts/plant_7358.py`) `equal False`, exit 1; control docstring word (J3:2) `equal True`, exit 0.
  - 3.14: D vs HD `equal True` (`d5c8611c2afab1ba` both), T vs HD `equal True`; the same two controls `equal False` and `equal True`.
- **`scripts/astdoc_7195.py`** (docstrings blanked): `stripped-equal True` for D→HD and T→HD on both; `docstrings changed ['<module>']`. Its control `scripts/astctl.py`: code statement appended → `stripped-equal False`; docstring letter changed → `stripped-equal True source differs True`, on both.
- **The comment hunk (J3:110)** is outside the AST; `scripts/tok_7358.py` (token streams without COMMENT tokens and the module docstring): T vs HD `code tokens 1447 1447 equal True | comment lines differing [110]`; control code1 `equal False`.
- **Asserts** (`scripts/assert_weaken.py`, `AW_FILE` the module), D→HD and T→HD: `asserts at A in functions present at A: 17 | unmatched: 0`; `functions at both revs: 1 | ast-unequal outside [] : []`. No assert weakened, none unmatched.

## 5. The sweep of the module's sentences on M (`evidence/cites.txt`, `evidence/moved.txt`)

**The 22 cites** (`scripts/cites_7358.py`, rows read from 7163's `cites_7163.py` unchanged; control: a planted wrong token reads `at B False`): `cites 22 land at B 22 land at M 6`.

| J3 | cite at `7d9185ace` | class at M | at M (`scripts/moved_7358.py`, token found) |
|---|---|---|---|
| 5 | `CAPABILITY_LEDGER.md:337` (G-J3-f) | CITE-MOVED | `:339`; the row still reads RED, "Owed: a witness that refuses both" |
| 5 | `:233` (J-3.stale-approval) | CITE-MOVED | `:235` |
| 7 | `DOOR-4551.md:137-138` | CITE-TRUE-AT-M | same span, text equal |
| 13 | `test_living_loop.py:109` (`SEAT`) | CITE-MOVED | `:111` |
| 17 | `:696-700` (`_sign_in`) | CITE-MOVED | `:713-717`; it still clears the cookie jar first (`:714`) |
| 20 | `:116` (`OTHER_SEAT`) | CITE-MOVED | `:118` |
| 35 | `console_api.py:1855-1856` (the echo) | CITE-MOVED | `:1960-1961`, still `"approved_by": operator.handle` |
| 41 | `notify/confession.py:1120` (the lease) | CITE-TRUE-AT-M | same, text equal |
| 46 | `db_util.py:27` (the DSN) | CITE-MOVED | `:35`; its user is still `postgres` (a token test, nothing printed) |
| 49 | `console_api.py:357` (autocommit) | CITE-MOVED | `:363` |
| 54 | `test_living_loop.py:1119-1132` (⑩'s 422 loop) | CITE-MOVED | `:1136-1149` |
| 55 | `:1146-1154` (the two response fields) | CITE-MOVED | `:1163-1171` |
| 59 | `:551-554` (`window_at` stub) | CITE-MOVED | `:571` |
| 60 | `:107` (`NOW`) | CITE-MOVED | `:109` |
| 60 | `:566` (`now=NOW`) | CITE-MOVED | `:583` |
| 60 | `:415` (the session secret) | CITE-MOVED | `:432` (token test, nothing printed) |
| 74 | `console_api.py:1850` (`approver_ref`) | CITE-MOVED | `:1955` (in `console_approve_notice`, which starts at `:1886`) |
| 80 | `notify/compose.py:892-896` | CITE-TRUE-AT-M | same, text equal |
| 81 | `:851` | CITE-TRUE-AT-M | same, text equal |
| 82 | `console_api.py:2674` (the guard) | CITE-MOVED | `:2779` |
| 85 | `notify/confession.py:517-522` | CITE-TRUE-AT-M | same, text equal |
| 93 | `notify/compose.py:892-896` | CITE-TRUE-AT-M | same, text equal |

`moved 16 found at the named span 16`; control (every span shifted by 40 lines) `found … 0`. FALSE-NOW among the cites: none. **Reconciled:** 7160's 13 FALSE rows (read at `07d9a787f`) are the 13 `test_living_loop.py` and `console_api.py` rows above, each found again (7160 gave their lines at `07d9a787f`; mine are at M, the same lines except where M moved the file again). Three more move at M that held at `07d9a787f` and `8d58c293a`: the two ledger cites (main changed `exchange/CAPABILITY_LEDGER.md`, numstat `21 18` MB..M) and `db_util.py:27` (SUITE-SPEED; numstat `269 21` MB..M). 7163's 22-cite table: all 22 land at MB again.

**Every other sentence, read against M** (the docstring, the `TRACED` comment and the method's comments):

| where | claim | class at M | why |
|---|---|---|---|
| J3:4-10 | G-J3-f owes the witness; this module is it; no ledger row moves | TRUE-AT-M | ledger `:339` RED, owed |
| J3:12-31 | the loop signs in as `SEAT`; `_sign_in` clears the jar; both seats; the limits | TRUE-AT-M | `test_living_loop.py:111`, `:118`, `:713-714` at M |
| J3:33-37 | the leg table | TRUE-AT-M | the module's own asserts; the echo at `console_api.py:1961` |
| J3:39-50 | what the snapshot does not see; the superuser DSN; autocommit | TRUE-AT-M | `db_util.py:35` user `postgres`; `_conn` autocommit at `console_api.py:363`. Under SUITE-SPEED each class's `postgres` database is a clone of a per-process template in the same cluster (`db_util.py` `_clone`, `CREATE DATABASE postgres TEMPLATE …`); the snapshot reads the connected database only, which is "the class's database", and the template is "outside the class's database" by the docstring's own words |
| J3:52-57 | journey 3's ① and ⑨; ⑩'s two fields; the route-guard census | TRUE-AT-M | `test_journey_3_recipient_guided.py` and `test_console_route_guard.py` unchanged MB..M (`git diff --stat` lists neither); ⑩ at `:1136-1171` |
| J3:57-61 | the seams: stubbed model, prompts, `window_at`, `NOW`, test-TSA, fixed secret, no wire or mail | TRUE-AT-M | `_beat(self, *, wire=None, mail=None, …)` at `test_living_loop.py:575`; `now=NOW` `:583` |
| J3:62-66 | no organ after the fixture; out of scope | TRUE-AT-M | the module's own code |
| J3:68-94 | the red table | a past measure, by its heading | σD1a and σD2 re-measured on M (§6); the rest not re-measured (§13) |
| J3:96 | "Each `file:line` above names the lines of commit `7d9185ace`, this unit's base." | **FALSE-NOW (the re-cut's own clause)**: `7d9185ace` is not this re-cut's base | cured in c2 by cutting ", this unit's base" |
| J3:104 | modules, not classes | TRUE (its own code) | |
| J3:110-111 | "The tables the confession path is traced to touch at this unit's base." | **FALSE-NOW (the re-cut's own clause)** | cured in c2 by cutting " at this unit's base"; the set stays true at M: `notify/confession.py` and `notify/compose.py` are unchanged MB..M (`git diff --quiet` exit 0) and `console_authorize_confession`'s AST is equal at MB and M (`ast equal MB vs M: True`) |
| J3:118-120, 132-133, 145, 155-159, 183, 189-191, 211-212, 223, 233, 251, 267-268, 276 | comments on the module's own code or Postgres's catalog | TRUE (its own code) | |

**The cures (c2)**, text only, the brief's rule (cut, never add): J3:96 `…commit \`7d9185ace\`, this unit's base.` → `…commit \`7d9185ace\`.`; J3:110 `…traced to touch at this unit's base. The` → `…traced to touch. The`. Line count 294 → 294, each hunk one line for one line. No line number, sha or claim added. The `ast` proof above is the cured file's.

**Docstring readers.** `git grep` for `__doc__`, `getdoc` and `ast.get_docstring` (walled paths left out) finds none that reads this module: `tools/archmap.py:114` reads non-test modules only; `test_capability_ledger.py:515` reads witnesses its ledger names, and G-J3-f names none; `test_tenancy_guard.py:138`, `:232`, `:701` and `test_criteria_expand.py:707`, `:777` subtract docstrings before scanning code; the argparse users read their own.

## 6. The module on today's main, and the sabotages (`evidence/progress.txt`, `evidence/runs/`)

The merged tree: `git merge-tree --write-tree M HD` → `d76edf30f6a45c0c2a8ff5e1f18480bd4511d374` = HD's tree (my head is on M; `evidence/merged-tree.txt` shows the same equality at c1 and at c2). Runs use a scratch commit of it with parents M and the head (`refs/scratch/mrg2` at c2, `mrg3` at HD), in worktrees `S/mrg` and `S/sab`. Driver `scripts/drive.py` (W/7349's, re-pointed), worker 7358, one module per process, `-P`, cwd the tree, GATE-ACTIVE polled every 5 s during a module, my containers removed after each row.

| row | py | target | tree (head of the scratch commit) | start → end (UTC) | load1 start → end | swap at start | Ran | result | exit (driver) | failing line |
|---|---|---|---|---|---|---|---|---|---|---|
| r1 | 3.12 | test_journey_3_failure_stale_approvals | main merged with the head `315b6f25b8a6` | 2026-11-11T22:44:01+00:00 → 2026-11-11T22:45:53+00:00 | 238.70 → 206.7 | `total = 8192.00M  used = 6747.88M  free = 1444.12M  (encrypted)` | `Ran 1 test in 100.804s` | `OK` | 0 |  |
| s1 | 3.12 | sabD1a | the same, sabotage tree `2c7f2c4fda08` | 2026-11-11T23:05:57+00:00 → 2026-11-11T23:08:48+00:00 | 181.23 → 189.12 | `total = 8192.00M  used = 6667.88M  free = 1524.12M  (encrypted)` | `Ran 1 test in 161.231s` | `FAILED (failures=1)` | 0 (wrapper); unittest exit 1 | J3:288; C: card B's sealed approver is not the seat that approved it |
| s2 | 3.12 | sabD2 | the same, sabotage tree `2c7f2c4fda08` | 2026-11-11T23:28:59+00:00 → 2026-11-11T23:30:56+00:00 | 152.76 → 157.29 | `total = 8192.00M  used = 6595.88M  free = 1596.12M  (encrypted)` | `Ran 1 test in 108.071s` | `FAILED (failures=1)` | 0 (wrapper); unittest exit 1 | J3:242; B: the confession route answered a cookieless caller |
| r2 | 3.14 | test_journey_3_failure_stale_approvals | main merged with the head `2c7f2c4fda08` | 2026-11-11T23:51:01+00:00 → 2026-11-11T23:53:13+00:00 | 113.43 → 147.02 | `total = 8192.00M  used = 6555.88M  free = 1636.12M  (encrypted)` | `Ran 1 test in 120.962s` | `OK` | 0 |  |
| h1 | 3.12 | test_journey_3_failure_stale_approvals | head merged with BC2 `ab4a40f27` `60f91a267520` | 2026-11-12T00:13:21+00:00 → 2026-11-12T00:15:13+00:00 | 116.58 → 140.9 | `total = 8192.00M  used = 6515.88M  free = 1676.12M  (encrypted)` | `Ran 1 test in 104.707s` | `OK` | 0 |  |
| r3 | 3.12 | test_journey_3_failure_stale_approvals | main merged with the head `2c7f2c4fda08` | 2026-11-12T00:35:32+00:00 → 2026-11-12T00:39:48+00:00 | 277.65 → 275.77 | `total = 8192.00M  used = 6483.88M  free = 1708.12M  (encrypted)` | `Ran 1 test in 247.724s` | `OK` | 0 |  |
| h2 | 3.12 | test_journey_3_failure_stale_approvals | head merged with hr2 `4233faa4d` `b7378d6cccfe` | 2026-11-12T00:49:00+00:00 → 2026-11-12T00:49:37+00:00 | 95.30 → 117.0 | `total = 8192.00M  used = 6467.88M  free = 1724.12M  (encrypted)` | `Ran 0 tests in 24.566s` | `FAILED (errors=1)` | 5 |  |
| h3 | 3.12 | test_journey_3_failure_stale_approvals | head merged with LOGIN-LOG-1 `f710c05e2` `63a81c602500` | 2026-11-12T00:50:12+00:00 → 2026-11-12T00:50:18+00:00 | 98.31 → 94.52 | `total = 8192.00M  used = 6467.88M  free = 1724.12M  (encrypted)` | `Ran 1 test in 0.000s` | `FAILED (errors=1)` | 1 |  |
| h2b | 3.12 | test_journey_3_failure_stale_approvals | head merged with hr2 `4233faa4d` `b7378d6cccfe` | 2026-11-12T00:50:18+00:00 → 2026-11-12T00:53:21+00:00 | 94.52 → 106.16 | `total = 8192.00M  used = 6467.88M  free = 1724.12M  (encrypted)` | `Ran 1 test in 174.189s` | `OK` | 0 |  |
| h4 | 3.12 | test_journey_3_failure_stale_approvals | head merged with the alarm `9ca1d62ca` (tree key M, folder s/m) `a5c779a32c9f` | 2026-11-12T00:54:53+00:00 → 2026-11-12T00:58:15+00:00 | 96.13 → 112.77 | `total = 8192.00M  used = 6459.88M  free = 1732.12M  (encrypted)` | `Ran 1 test in 196.566s` | `OK` | 0 |  |
| q1 | 3.12 | test_archmap | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:00:17+00:00 → 2026-11-12T01:00:55+00:00 | 97.63 → 100.93 | `total = 8192.00M  used = 6459.88M  free = 1732.12M  (encrypted)` | `Ran 13 tests in 32.680s` | `OK` | 0 |  |
| q2 | 3.12 | test_suite_integrity | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:08:28+00:00 → 2026-11-12T01:11:34+00:00 | 81.15 → 72.8 | `total = 7168.00M  used = 5851.19M  free = 1316.81M  (encrypted)` | `Ran 6 tests in 179.396s` | `OK` | 0 |  |
| q3 | 3.12 | test_gate_shards | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:11:36+00:00 → 2026-11-12T01:11:53+00:00 | 72.57 → 74.29 | `total = 7168.00M  used = 5851.19M  free = 1316.81M  (encrypted)` | `Ran 15 tests in 14.599s` | `OK` | 0 |  |
| q4 | 3.12 | test_fictional_register | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:11:54+00:00 → 2026-11-12T01:13:19+00:00 | 74.29 → 79.28 | `total = 7168.00M  used = 5851.19M  free = 1316.81M  (encrypted)` | `Ran 13 tests in 79.952s` | `OK` | 0 |  |
| q5 | 3.12 | test_capability_ledger | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:13:20+00:00 → 2026-11-12T01:13:37+00:00 | 80.86 → 84.64 | `total = 7168.00M  used = 5851.19M  free = 1316.81M  (encrypted)` | `Ran 3 tests in 4.259s` | `OK` | 0 |  |
| q6 | 3.12 | test_corpus | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:13:38+00:00 → 2026-11-12T01:19:52+00:00 | 84.64 → 102.16 | `total = 7168.00M  used = 5851.19M  free = 1316.81M  (encrypted)` | `Ran 53 tests in 365.859s` | `OK` | 0 |  |
| q7 | 3.12 | test_door_verdict | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:20:23+00:00 → 2026-11-12T01:22:55+00:00 | 97.42 → 101.84 | `total = 7168.00M  used = 5843.19M  free = 1324.81M  (encrypted)` | `Ran 58 tests in 148.314s` | `OK` | 0 |  |
| q8 | 3.12 | test_crucible_boot | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:23:26+00:00 → 2026-11-12T01:30:27+00:00 | 97.91 → 103.77 | `total = 7168.00M  used = 5835.19M  free = 1332.81M  (encrypted)` | `Ran 38 tests in 415.434s` | `OK` | 0 |  |
| q9 | 3.12 | test_tenancy_guard | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:31:29+00:00 → 2026-11-12T01:33:58+00:00 | 96.77 → 118.87 | `total = 7168.00M  used = 5835.19M  free = 1332.81M  (encrypted)` | `Ran 11 tests in 145.387s` | `OK` | 0 |  |
| q10 | 3.12 | test_human_act_actor | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:38:31+00:00 → 2026-11-12T01:40:26+00:00 | 98.57 → 138.56 | `total = 7168.00M  used = 5819.19M  free = 1348.81M  (encrypted)` | `Ran 10 tests in 108.700s` | `OK` | 0 |  |
| q11 | 3.12 | test_reason_visible | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:43:58+00:00 → 2026-11-12T01:46:20+00:00 | 82.34 → 117.15 | `total = 7168.00M  used = 5811.19M  free = 1356.81M  (encrypted)` | `Ran 22 tests in 136.364s` | `OK` | 0 |  |
| q12 | 3.12 | test_intake_interstitial | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:49:21+00:00 → 2026-11-12T01:50:56+00:00 | 89.19 → 97.82 | `total = 7168.00M  used = 5811.19M  free = 1356.81M  (encrypted)` | `Ran 4 tests in 88.422s` | `OK` | 0 |  |
| q13 | 3.12 | test_stranger | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:50:57+00:00 → 2026-11-12T01:51:29+00:00 | 97.82 → 99.62 | `total = 7168.00M  used = 5811.19M  free = 1356.81M  (encrypted)` | `Ran 34 tests in 27.629s` | `OK` | 0 |  |
| q14 | 3.12 | test_stranger_ceremony | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:51:29+00:00 → 2026-11-12T01:55:57+00:00 | 99.62 → 124.42 | `total = 7168.00M  used = 5803.19M  free = 1364.81M  (encrypted)` | `Ran 14 tests in 264.444s` | `OK` | 0 |  |
| q15 | 3.12 | test_session_tool | main merged with the head `2c7f2c4fda08` | 2026-11-12T01:57:29+00:00 → 2026-11-12T02:02:21+00:00 | 86.92 → 113.19 | `total = 7168.00M  used = 5803.19M  free = 1364.81M  (encrypted)` | `Ran 186 tests in 289.850s` | `OK` | 0 |  |
| q17 | 3.12 | test_notice_templates | main merged with the head `2c7f2c4fda08` | 2026-11-12T02:03:13+00:00 → 2026-11-12T02:04:48+00:00 | 99.03 → 110.55 | `total = 7168.00M  used = 5803.19M  free = 1364.81M  (encrypted)` | `Ran 47 tests in 87.847s` | `OK` | 0 |  |
| q18 | 3.12 | test_migration_release | main merged with the head `2c7f2c4fda08` | 2026-11-12T02:05:20+00:00 → 2026-11-12T02:08:29+00:00 | 88.32 → 112.14 | `total = 7168.00M  used = 5803.19M  free = 1364.81M  (encrypted)` | `Ran 18 tests in 187.279s` | `OK` | 0 |  |

## 7. The unlanded heads, head by head (`evidence/heads.txt`, `evidence/xtrees.txt`)

Grep of the module and `test_living_loop.py` for a verdict, count, digest or pinned figure another unit could move: the module asserts only its own routes' status codes, equalities of its own snapshots and the verifier's events; it borrows no count, digest or contract (it reads no `tools/stranger_sources.json`). `scripts/heads_7358.py` (own paths over each head's merge base with M; shared with M..HD; watched paths; `git merge-tree --write-tree --name-only HD head`):

| head | sha | shares with M..HD | watched paths it changes | `merge-tree … HD head` | what it does to this module | run |
|---|---|---|---|---|---|---|
| RP-1 | `bde2eca1d` | the map | `test_journey_3_recipient_guided.py` (+10, a docstring paragraph only), `tools/stranger_sources.json` (that module's digest) | exit 1, conflicts the map and `exchange/CHECKER_CHANGES.md` (the latter between RP-1 and main, not mine) | changes journey 3's contract digest and adds a docstring paragraph to its recipient-guided test; its code change is the SMS inbound handler in `api/app.py` (+7) and a new `reply_thread.py`. This module borrows nothing from journey 3's module, reads no contract digest, and files its reports through `/api/reports`, not SMS (`_report`, `test_living_loop.py:719-725` at M). J3:52's neighbour sentence (journey 3's ① and ⑨) stays true: RP-1 deletes no line of that module | not run: no borrowed helper or driven route changes |
| BARE-HELP-DANGER | `c299282a8` | the map | none | exit 0 | changes journey 1's tests and contract and the SMS HELP reply; in intake, `tripwire.py` holds a text whose every word is HELP and `RESERVED_WORD_VERSION` moves `v1.14`→`v1.15`. The module's two report texts contain no HELP, and it asserts nothing about the reserved-word version | not run: the intake change reaches only all-HELP texts, by its diff |
| BC2 | `ab4a40f27` | the map | `notify/confession.py` (2 2, a docstring), `test_living_loop.py` (2 2, a docstring), `tools/stranger_sources.json` | exit 1, the map and `CHECKER_CHANGES.md` | the beat's send clock (`worker.py`, `notify/send.py`); the borrowed `_beat` and the confession path run through it | run h1, 3.12, scratch merge `60f91a267` (`ab4a40f27` + c2): `Ran 1 test in 104.707s`, `OK` |
| hr2-tell-first | `4233faa4d` (and `a50f329de`, same five paths) | the map | `notify/confession.py` (+148 −4), `notify/correction.py`, `notify/restore_reach.py` | exit 1, the map | changes the confession path this module's legs B and C drive | run h2, 3.12, scratch merge `b7378d6cc` (`4233faa4d` + c2): `Ran 0 tests in 24.566s`, `FAILED (errors=1)`, an ERROR in `setUpClass` at `db_util.py:232` (`0001_tenants_and_rls.sql failed: psql: error: connection to server on socket … failed`), the container not yet accepting connections: the fixture, not the module. One re-run (h2b), same tree: `Ran 1 test in 174.189s`, `OK`. a50f329de, hr2's other head with the same five paths, not run |
| LOGIN-LOG-1 | `f710c05e2` | the map | `api/session.py` (+40 −10) | exit 1, the map and `CHECKER_CHANGES.md` | changes the sign-in route the borrowed `_sign_in` posts to | run h3, 3.12, scratch merge `63a81c602` (`f710c05e2` + c2): `Ran 1 test in 0.000s`, `FAILED (errors=1)`: the module fails to import because LOGIN-LOG-1's `api/session.py:191` imports `bcrypt`, a dependency that head adds (`packages/spine/pyproject.toml`, CI's pin `bcrypt==5.0.0`) and neither local interpreter has (`ModuleNotFoundError: No module named 'bcrypt'` on 3.12 and 3.14). I may not write in the 3.12 venv, so the module on this merge is **not established**; CI installs the pin on that unit's own pull request. Not the module's red: the import fails before any of its code runs |
| the alarm | `9ca1d62ca` (origin's `claude/stopped-beat-alarm-recut-8124` moved from the brief's `1184e02d9` during my run; `1184e02d9` is its ancestor; read by `ls-remote` after r3 ended at 00:39:48Z, fetched, and the alarm's tree rebuilt on it before its run) | the map | `api/console_api.py` (+19 −3) | exit 1, the map and `CHECKER_CHANGES.md` | changes the console routes file the module drives | run h4, 3.12, scratch merge `a5c779a32` (`9ca1d62ca` + HD): `Ran 1 test in 196.566s`, `OK` |
| ENGINE-ADMITS-CODEX | `14cc13949` (no later re-cut by 8186 on origin at my fetch) | none | none | exit 1, `CHECKER_CHANGES.md` and `tools/landing/CATALOGUE_MAP.md` (between it and main) | none on this module; it changes the engine, so a later dry of this unit runs its engine | not run |
| J4 | `945413d6e` | the map | none | exit 1, the map | none on this module (one new test module); both regenerate the map: For root 3 | not run |
| two more heads on origin, not named by the brief | rulings-record-a43 `ea6ccbb1b`, gate-poll-union `dbe2cd8d5` | none | none | exit 0; exit 1 on `CHECKER_CHANGES.md` (theirs with main) | none | not run |

Each run's tree is my head (at c2 for BC2, hr2 and LOGIN-LOG-1, which differs from HD by the manifest alone; at HD for the alarm, rebuilt on its new head) merged with that head in a scratch worktree, the map regenerated by the tree's own `tools/archmap.py`, any other conflicted file taken at the unlanded head's side (`scripts/mkx_7358.sh`; `evidence/xtrees.txt`: each `porcelain 0`, the module's blob `7624fc41f8…` in each). I cured nothing for any head.

## 8. The module search and the owed rows

`scripts/search.py` (W/7349's) at HD over M (`evidence/search/`, raw greps `grep_0*.txt`, classes `classes.txt`): `20 A; 0 B; 171 test modules`. Patterns (`scripts/patterns.txt`, mine): the map, the manifests folder, the module's name, tree walks, the shard deal. The A list: test_archmap, test_capability_ledger, test_console, test_corpus, test_crucible_boot, test_door_verdict, test_fictional_register, test_human_act_actor, test_intake_interstitial, test_landing_engine, test_migration_release (walk read by hand), test_notice_templates (walk read by hand), test_pipeline, test_reason_visible, test_session_tool (walk read by hand), test_stranger (by hand), test_stranger_ceremony (by hand), test_suite_integrity, test_tenancy_guard, test_workorder. The raw grep adds test_gate_shards (it calls the shard deal over the test folder).

| module | 3.12 on main merged with HD | 3.14 |
|---|---|---|
| test_archmap | Ran 13 tests in 32.680s; OK (q1, 2026-11-12T01:00:17+00:00) | not run (the clock) |
| test_capability_ledger | Ran 3 tests in 4.259s; OK (q5, 2026-11-12T01:13:20+00:00) | not run (the clock) |
| test_console | NOT RUN: left to CI (A26, A57.1) | not run (the clock) |
| test_corpus | Ran 53 tests in 365.859s; OK (q6, 2026-11-12T01:13:38+00:00) | not run (the clock) |
| test_crucible_boot | Ran 38 tests in 415.434s; OK (q8, 2026-11-12T01:23:26+00:00) | not run (the clock) |
| test_door_verdict | Ran 58 tests in 148.314s; OK (q7, 2026-11-12T01:20:23+00:00) | not run (the clock) |
| test_fictional_register | Ran 13 tests in 79.952s; OK (q4, 2026-11-12T01:11:54+00:00) | not run (the clock) |
| test_gate_shards | Ran 15 tests in 14.599s; OK (q3, 2026-11-12T01:11:36+00:00) | not run (the clock) |
| test_human_act_actor | Ran 10 tests in 108.700s; OK (q10, 2026-11-12T01:38:31+00:00) | not run (the clock) |
| test_intake_interstitial | Ran 4 tests in 88.422s; OK (q12, 2026-11-12T01:49:21+00:00) | not run (the clock) |
| test_landing_engine | NOT RUN: left to CI (A26, A57.1) | not run (the clock) |
| test_migration_release | Ran 18 tests in 187.279s; OK (q18, 2026-11-12T02:05:20+00:00) | not run (the clock) |
| test_notice_templates | Ran 47 tests in 87.847s; OK (q17, 2026-11-12T02:03:13+00:00) | not run (the clock) |
| test_pipeline | NOT RUN: left to CI (A26, A57.1) | not run (the clock) |
| test_reason_visible | Ran 22 tests in 136.364s; OK (q11, 2026-11-12T01:43:58+00:00) | not run (the clock) |
| test_session_tool | Ran 186 tests in 289.850s; OK (q15, 2026-11-12T01:57:29+00:00) | not run (the clock) |
| test_stranger | Ran 34 tests in 27.629s; OK (q13, 2026-11-12T01:50:57+00:00) | not run (the clock) |
| test_stranger_ceremony | Ran 14 tests in 264.444s; OK (q14, 2026-11-12T01:51:29+00:00) | not run (the clock) |
| test_suite_integrity | Ran 6 tests in 179.396s; OK (q2, 2026-11-12T01:08:28+00:00) | not run (the clock) |
| test_tenancy_guard | Ran 11 tests in 145.387s; OK (q9, 2026-11-12T01:31:29+00:00) | not run (the clock) |
| test_workorder | NOT RUN: left to CI (A26, A57.1) | not run (the clock) |

**`evals/check_landing.py --base M --head HD`** on 3.12 (`evidence/check_landing_head.txt`): `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`; `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`; `• trailers: ✗ REFUSED 3 commit(s), parsed by \`git interpret-trailers --parse\`` (each: `no landing-basis trailer — git parsed 2 trailer(s): co-authored-by, claude-session`); `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`; `• person-data: ✓ clean over 399 added line(s) in 3 file(s) …`; `• T3 trail: ✓ chain verifies over 33 row(s) at head (33 at base, its bytes kept as a prefix); 0 governed path(s) touched`; `check_landing: ✗ REFUSED — check(s) 3`, `exit=1`. Check 3 alone, on a maker head: KNOWN-ROOT.

## 9. The saves (`evidence/saves.txt`, `evidence/lane.txt`, `evidence/privpath.txt`)

**Found by search**: `grep -l -E 'J3-STALE|j3s-|j3-stale'` over every `W/NNNN/BRIEF.md`, then each brief's heading read. The unit's own: 6803, 6811, 6812, 6813, 6835, 6842, 6843, 6850, 6861, 6868, 6869, 6877, 6887, 6891, 6896, 6903, 6904, 7118, 7131, 7160, 7163, 7184, and **8167** (investigator, a decision for five old units, J3-STALE first; root's 21:46 IST ruling rests on it). Registered with no report: 6866 and 6867 (fresh doors of round 2, folders hold only BRIEF, ADMITTED-SOURCES, REGISTRATION) and 6884 (a round-3 precheck, the same). The other hits (6468, 6615, 6618, 7190, 7191, 7193-7198, 7201, 7202, 7207, 7240, 7323, 8069) are briefs of other units naming J3-STALE in passing, by their headings.

**Carried from REC, never re-made** (22): each `CARRIED … sha256 REC X here X equal True | first line the unit form True | body == W/<n>/FINAL.md True` (all 22 rows `True` three times). **New** (1): `INV-J3-STALE-disposition-8167.md`, 34513 bytes, sha256 `9e893b1e2ea2c41d…`, `in REC False`, `body == W/8167/FINAL.md True`. My own save, `M-J3-STALE-recut-7358-report.md`, is written at the close (§ Close).

**The lane test** (`scripts/lane_8080.py`: the carried form screened by the installed screen in `--textfile` mode, read against M, and main's `carry.guard`; plus `scripts/privpath_7358.py` for main's "no home or temporary path" half, the pg-1-recut manifest's header rule): lane iff screen exit 0, NEW 0, guard passes, and no tilde working-folder path. Temporary-folder hits in 6903:242, 6896:379,443 and 6904:217 are a search pattern or a code literal naming a system folder, with no path into it (read by me, masked), the case T's header left alone; 6812:169 and 6842:133 hold `/Users/` only inside a search pattern or the placeholder `/Users/<user>`.

| save | bytes | sha256 (16) | screen at M | NEW | guard | tilde lines | placed (manifest at HD) |
|---|---|---|---|---|---|---|---|
| `DOOR-J3-STALE-banner-7184.md` | 32356 | `0507328d027f1918` | `{'PRIOR': 5}` | 0 | passes | 0 | lane |
| `DOOR-J3-STALE-review-bypass-r2-6869.md` | 46281 | `f442e7da1e752837` | `{'NEW': 18, 'PRIOR': 10}` | 18 | passes | 1 | not_carried |
| `DOOR-J3-STALE-review-bypass-r4-6904.md` | 39777 | `e4444b8ebda7055e` | `{'NEW': 2, 'PRIOR': 10}` | 2 | passes | 1 | not_carried |
| `DOOR-J3-STALE-review-ordinary-r2-6868.md` | 40896 | `c7b01c042b3a10c1` | `{'PRIOR': 11}` | 0 | passes | 2 | not_carried |
| `DOOR-J3-STALE-review-ordinary-r4-6903.md` | 49601 | `afe6470845a47f9d` | `{'PRIOR': 4}` | 0 | passes | 0 | lane |
| `DOOR-J3-STALE-review-precheck-r2-6861.md` | 40418 | `de3090470f302c61` | `{'NEW': 4, 'PRIOR': 11}` | 4 | passes | 1 | not_carried |
| `DOOR-J3-STALE-review-precheck-r3-6887.md` | 54633 | `81d45742d9977a11` | `{'NEW': 2, 'PRIOR': 14}` | 2 | passes | 0 | not_carried |
| `DOOR-J3-STALE-review-precheck-r4-6896.md` | 55598 | `3dabb74b236e32ce` | `{'NEW': 2, 'PRIOR': 11}` | 2 | passes | 0 | not_carried |
| `DOOR-J3-STALE-witness-bypass-6813.md` | 15404 | `e60ffae8a749bf03` | `{'PRIOR': 4}` | 0 | passes | 0 | lane |
| `DOOR-J3-STALE-witness-bypass-r2-6843.md` | 34943 | `97e062eca43b69da` | `{'PRIOR': 12}` | 0 | passes | 1 | not_carried |
| `DOOR-J3-STALE-witness-ordinary-6812.md` | 18232 | `4e36ca30629aa8fe` | `{'NEW': 1, 'PRIOR': 5}` | 1 | REFUSED ['phone'] | 0 | not_carried |
| `DOOR-J3-STALE-witness-ordinary-r2-6842.md` | 26914 | `a526a6aef744c2ac` | `{'PRIOR': 8}` | 0 | passes | 1 | not_carried |
| `DOOR-J3-STALE-witness-precheck-6811.md` | 16409 | `d69490b722fb9de7` | `{'NEW': 1, 'PRIOR': 7}` | 1 | passes | 0 | not_carried |
| `DOOR-J3-STALE-witness-precheck-r2-6835.md` | 15896 | `2f45ac2eeaa7599d` | `{'NEW': 3, 'PRIOR': 2}` | 3 | passes | 1 | not_carried |
| `INV-J3-STALE-disposition-8167.md` | 34513 | `9e893b1e2ea2c41d` | `{'NEW': 6, 'PRIOR': 5}` | 6 | passes | 0 | not_carried |
| `INV-J3-STALE-sweep-7160.md` | 30034 | `3a03255989430727` | `{'PRIOR': 4}` | 0 | passes | 0 | lane |
| `M-J3-cure-7163-report.md` | 23118 | `1f29651ec641101c` | `{'NEW': 1, 'PRIOR': 5}` | 1 | passes | 0 | not_carried |
| `M-J3-STALE-prep-7118-report.md` | 36463 | `5e78a7164447239f` | `{'PRIOR': 8}` | 0 | passes | 0 | lane |
| `M-J3-STALE-prep-r2-7131-report.md` | 22815 | `2c733d301747326d` | `{'PRIOR': 5}` | 0 | passes | 0 | lane |
| `M-J3-STALE-review-r2-6850-report.md` | 35973 | `2fa7698602e605f8` | `{'NEW': 3, 'PRIOR': 9}` | 3 | passes | 1 | not_carried |
| `M-J3-STALE-review-r3-6877-report.md` | 40500 | `bc4a3e15b4525a2e` | `{'NEW': 7, 'PRIOR': 24}` | 7 | REFUSED (other class) | 2 | not_carried |
| `M-J3-STALE-review-r4-6891-report.md` | 32246 | `b851f100d362efab` | `{'NEW': 2, 'PRIOR': 10}` | 2 | passes | 0 | not_carried |
| `M-J3-STALE-witness-6803-report.md` | 16376 | `32979049d2d68bb4` | `{'NEW': 2, 'PRIOR': 8}` | 2 | passes | 0 | not_carried |

**7184's save** (the signing door on a gone main): its carried bytes pass the screen with NEW 0 and the guard, and hold no private path, so the lane test places it in the lane, as a fixed carried row; its report dates itself to main `8d58c293a` in its own heading. It is not the signing door of this landing: root's prep adds that (`signing_door`), and the engine refuses a signing door whose file is a fixed carried row, so the new one needs another name (`DOOR-J3-STALE-banner-r2-NNNN.md` by the engine's pattern).

`scripts/savecheck` result: `scripts/savecheck_8080.py W/7358/saves` (header line + empty line + `W/<worker>/FINAL.md`, compared by `cmp`; role door, investigator or maker by the save's prefix): before my own save was re-written at the close it printed `SAVES 24 FAIL 1`, the one failing row my own draft save (`cmp DIFFERS`), every other row `cmp equal | first line the unit form True`; its control (`--plant DOOR-J3-STALE-banner-7184.md`, one byte changed) `SAVES 1 FAIL 1 (control)`. The run after my save was written from this file is in COMPLETION.json's neighbour `evidence/savecheck-final.txt`.

## 10. The manifest, its field witnesses, and the dries

`tools/landing/manifests/j3-stale-recut.toml` at HD, 103 lines, generated by `scripts/gen_manifest_7358.py` from my two hand halves (`scripts/manifest_head.toml`, `scripts/manifest_tail.toml`) and the lane test's rows. Form: suite-speed's and proof-tenant-checkpoint's (no `[[decisions]]` rows: the advisories stand in their reports; `merge_note` and `what_does_not_change` kept or dropped as below).

- `[unit]`: id `J3-STALE`; title T's (it states the test's ordinary path); branch mine; `tip = "self"`; base M; `rulings = "64 241"` (ruling 64: the bypass doors' written question; 241: the reason two docstring sentences were re-worded, and the screens; no register entry and no contract digest, so not 235, 286 or 123). The engine's law list adds 13, 123, 278, 279, 287, 290 and rules 36, 38 itself (dry's `land-msg.txt`).
- `[deps]` empty. `[merge]` `mechanics = "merge"`, **one row**: `ARCHITECTURE_MAP.md`, `regenerate-map`, `clean_ok = true`.
  - **Both-sides set** (`evidence/both-sides.txt`): MB..M ∩ MB..T = `ARCHITECTURE_MAP.md`; on the re-cut, `merge-base(M, HD)` = M, so M..M ∩ M..HD = `[]` today, and the map row covers any later unit that regenerates the map (J4 above all).
  - **The register row the brief asked about: the engine does not admit it for a unit that writes no register entry.** With `exchange/CHECKER_CHANGES.md` `register-append` `clean_ok = true` in the manifest, both dries refused (`evidence/dries-p1.txt`): `p1-i dry exit=1: REFUSE: the tip's register addition carries no entry heading`, the same on ii (`tools/landing/merge.py:62-68`). Without it, stand-in ii (main plus one register append) dries clean: the register is changed on main's side only, so it is never both-sides (`tools/landing/merged.py`, `both = (theirs & ours) - set(rows)`).
- `[basis]`: `kind = "unattended"`, T's gloss, `session` my trailer's, `co_author = "Claude Opus 5.5"`; cites `exchange/RULINGS_2026-09-24.md:78` opening `## 64 · ` and `exchange/RULINGS_2026-10-11.md:29` opening `**Ruling 241 — `, each line read at M by program (first characters `## 64 · INSTRU`, `**Ruling 241 — w`).
- `[records]`: tag `J3-STALE`; glob `exchange/session-2026-10-11-claude/*-J3-STALE-*`; `final_maker` `M-J3-STALE-recut-7358-report.md` `at-dry`; lane and not_carried as §9.
- `[substance]`: `what_it_is`, `what_it_does_not_do`, `what_does_not_change`, `checker_moves`, `revert`. Cut from T's: every sentence narrating cures, doors or rounds, "at the unit's base" clauses, and the merge note (the engine prints the merge facts). The revert line is the reviewed-reversal form; my first draft ended with "this manifest and every record the landing wrote stay", which I cut (the engine's own reversal text says what to preserve).
- **The field rule** (`check_fields`) runs inside `check`: exit 0 on every dry below.

**The dries** (`scripts/final_dries_7358.sh`: `scripts/standin.sh` and `scripts/dry.sh`, W/7349's re-pointed; main's engine is each stand-in clone's own `tools/landing` at its main; the hand a fresh byte copy of REC, `diff -rq` exit 0, plus `INV-J3-STALE-disposition-8167.md` and my save). Stand-in (i): a bare origin whose main is M; (ii): M plus one single-parent `land:` commit appending one fictional register entry (`## 99 (provisional, stand-in-7358) …`). Both on local date 2026-11-12. The pair in this report is the **rehearsal** with a draft of my save in place (441 bytes, sha256 `8e62ae76afae72b0…`), since a report cannot hold the digest of its own save; the **final** pair, with this report's real save, is in COMPLETION.json (`final_dries`), run on the same date after this file was closed.

- main for the rehearsal: `date` → `Thu Nov 12 04:34:46 IST 2026`; `git ls-remote` → `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33	refs/heads/main`.
- `rehearsal-i check exit=0: CHECK: every pre-merge refusal passed for J3-STALE on main at ee6dc5920; register entry 56 is next; nothing written`
- `rehearsal-i dry exit=0: PACKAGE ff0523852ec76ff0 — the texts are in <S>/dry/runs/rehearsal-i-out; the signing door's report must quote this line.`
- `rehearsal-ii check exit=0: CHECK: every pre-merge refusal passed for J3-STALE on main at 7d3e9e078; register entry 57 is next; nothing written`
- `rehearsal-ii dry exit=0: PACKAGE 45ae88b47039b2e2 — the texts are in <S>/dry/runs/rehearsal-ii-out; the signing door's report must quote this line.`
- Each dry: `ARCHITECTURE_MAP.md: main's side, then regenerated by the tree's own \`tools/archmap.py\`; 1 row(s) the unit added kept`; clone porcelain after `0` (i and ii).
- **Merge rows from the two name lists at the dry** (`evidence/merge_rows_rehearsal.txt`): merge base of main and HD = M; `git diff --name-only <base> <main>` empty; the both-sides set empty; the manifest's one row, the map.
- **Main's check 6 on a landing-shaped commit** (`evidence/check6_rehearsal.txt`): tree `d76edf30…` (`git merge-tree --write-tree M HD`), parent M, message the dry's `land-msg.txt`, commit `bcfe17fdb`: `• T3 trail: ✓ chain verifies over 33 row(s) at head (33 at base, its bytes kept as a prefix); 0 governed path(s) touched`; `check_landing: ✓ all six checks clean`; `exit=0`. The unit touches no governed path and owes no T3 trail row.
- Earlier proofs of the manifest on scratch commits before c3 (`evidence/dries-p1.txt`, `-p2.txt`, `-p3.txt`): p1 with the register row, `dry exit=1: REFUSE: the tip's register addition carries no entry heading` on i and ii; p2 without it, both `exit=0` (`PACKAGE d854bc27ecb70a5e`, `47ae51e30bbfcbfd`); p3 with the revert clause cut, both `exit=0` (`PACKAGE 37948e206cb97cba`, `18c2fe411b4fef5a`); c3's tree equals p3's scratch tree.
- **The generated texts read** (the rehearsal's `land-msg.txt`): the hand fields appear as typed; `The numbers.` gives `1 \`def test_\`` in the module and `0134 (PG-1-RECUT #374) stays main's last`; `The doors.` names 4 door reports carried with the signing door's placeholder; `The records lane … carries 6 reports, 3 door and 3 maker or investigator, of the 23 other reports`. No hand sentence asserts main's state since the base (the base is M).

## 11. The CI shard (`evidence/shard.txt`, `evidence/ci-runs.txt`, `evidence/ci-jobs.txt`)

- Main's partition code (`evals/statespec_shards.py`: `discover`, `partition`, `check_complete`, imported from each tree by `scripts/shard_7358.py`, never re-typed) with CI's width (`.github/workflows/ai-code-gates.yml`: `SPINE_SHARDS: 6`, matrix `shard: [1, 2, 3, 4, 5, 6]`), on M's test folder and on my merged tree's: `A modules 170 B modules 171 width 6`; `shard sizes A [29, 29, 28, 28, 28, 28] B [29, 29, 29, 28, 28, 28]`; **`test_journey_3_failure_stale_approvals: shard in B 4`**; `modules whose shard differs A->B: 95` (the round-robin by name moves every module after it by one; the list is in the file).
- The limit: the workflow sets no `timeout-minutes` (`grep -c` → 0); the oracle's own cap on the statespec row is `timeout=1800` (`evals/run_evals.py:267`).
- Main's last push run: `gh run list --branch main --event push --limit 3` → `43109291664` (`land: \`start_db()\` builds …`, success, `16m49s`, head `ee6dc5920…`). `gh run view 43109291664 --json headSha,jobs`, start to completion per job: shard 1 `386 s`, shard 2 `445 s`, shard 3 `619 s`, **shard 4 `999 s`**, shard 5 `622 s`, shard 6 `632 s`, all success.
- **Plainly:** by the API's figures shard 4 took 999 s of job wall on M against the oracle row's 1800 s cap, so it had 801 s to spare on that run. Adding the module changes shard 4's set (95 modules move), so the new shard 4's time is not established; the module's own wall on this Mac was `Ran 1 test in 100.804s` (3.12) on a loaded host. Whether CI's new shard 4 stays under 1800 s is CI's measure, not mine.

## 12. The screens and scans (`evidence/r241.txt`, `evidence/scans-range.txt`)

- Installed screen `W/6319/tools/r241_screen.py`, sha256 `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (the pin), range `C HD --frm M`: `FAILING HITS: 8 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 7} | T1 1 T2 7 | messages 3`, exit 0. `--textfile` per message: c1 `FAILING HITS: 1 | by class: {'NEW': 1}` (a run of 40 characters across c1's lines 3-4, by the screen's JSON; no span printed); c2 `FAILING HITS: 0`; c3 `FAILING HITS: 0`. The c1 row is a wording point for root's ledger (A57.3, A58.1); the commit stands (no amend).
- `push_scan.py C M HD S/eng M`: `push set ee6dc5920..94f6e241b: 19 objects {'commit': 3, 'tree': 12, 'blob': 4}; commits 3`; `walled paths: 0`; `hits by class: {'person-data:email': 3}` at the three messages, each the `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>` trailer (one address per message, by `grep -n` of each `%B`). exit 0.
- `wall_paths.py C M HD S/eng`: `wall paths: 0 of 3 changed paths; control-character paths: 0`, exit 0.
- `person_terms.py C M HD`: `person terms: NEW 0, INHERITED 0, over 19 new object(s) of ee6dc5920..94f6e241b`, exit 0.

- **This file**, screened by the installed screen with `--textfile` before its close (`evidence/screens-final-1.txt`, then re-runs): the first reading showed NEW rows in three sentences of my own (§5's docstring-readers paragraph, For root 3 and slip 7); I located each by its line alone, never printing a span, and re-worded those sentences until the screen printed `FAILING HITS: 12 | by class: {'PRIOR': 12}`. The reading of the closed file is in `evidence/screens-final-2.txt`, named in COMPLETION.json.
- **`person_terms.py --file`** over this file's draft and the 24 saves then in `W/7358/saves/`: `person terms: NEW 0 in 25 file(s)`, exit 0. The run over the closed file and my final save: `evidence/screens-final-2.txt`.
- No walled path was opened, listed or hashed; every search named its paths or left out the walled ones. No secret or person data is printed here.

## 13. What I could not establish, and what I did not do

**Not established:**
- The module on Linux Python 3.12 (CI's image): my 3.12 is the macOS venv of `W/6406` (CI's pins), my 3.14 is Homebrew's. CI judges the rest (A26, A57.1).
- Whether CI's new shard 4 (28 modules by the deal's `shard sizes`, this module among them; 95 modules change shard) stays under the 1800 s row cap (§11).
- The module on my head merged with LOGIN-LOG-1 (§7: neither local interpreter has that unit's new `bcrypt` dependency, and I may not write in the 3.12 venv).
- The red table's other rows (D1b, P1, D1y, P2, D1x, P3, P4, P6(i)-(v), P8-P11, W1, DUP, count-only) on M's fixture: only σD1a and σD2 were re-measured, as the brief orders.
- That my sweep tables are complete: the classing of each sentence is my reading of it against M, and the tokens of the cite check are 7163's reading of each sentence.
- Root's own `check` and `dry` with the real saves in REC, CI's verdict, and any open pull request at the slot: my dries ran on stand-ins, and a stand-in reads no open pull request.

**What the brief asked that I did not do, and why:**
- The module on 3.14 for the search list: not run (the clock); on 3.12 the rows of §8 marked NOT RUN, left to CI (A26, A57.1).
- The module on my head merged with RP-1, BARE-HELP-DANGER, ENGINE-ADMITS-CODEX, J4, a50f329de and the two heads the brief does not name: not run, because none changes a borrowed helper or a route the module drives (§7).
- No push, no `run`, `gate` or `records` outside my stand-ins, no write in H or REC (the brief's orders).
- Module rows of the search list not run are left to CI (A26, A57.1), never claimed.

## 14. Waits and re-runs

**Gate waits** (GATE-ACTIVE or an oracle): 1; total 173 s. My deadline extends by it: mandatory stop 2026-11-12T03:19:30Z, hard stop 03:29:30Z. During it no test of mine ran: the driver killed its row (q19, `test_pipeline`) on the marker, and I then stopped the driver.

**Load waits** (root's test rule: a module starts under a one-minute load of 100, or after twenty minutes at or over it; they count against my clock): 21 ended, total 9466 s; each, verbatim from the driver:

- `LOADWAIT end 2026-11-11T22:44:00+00:00 (started 2026-11-11T22:23:40+00:00) seconds 1221 load1 238.7`
- `LOADWAIT end 2026-11-11T23:05:57+00:00 (started 2026-11-11T22:45:54+00:00) seconds 1203 load1 181.23`
- `LOADWAIT end 2026-11-11T23:28:59+00:00 (started 2026-11-11T23:08:49+00:00) seconds 1210 load1 152.76`
- `LOADWAIT end 2026-11-11T23:51:00+00:00 (started 2026-11-11T23:30:57+00:00) seconds 1203 load1 113.43`
- `LOADWAIT end 2026-11-12T00:13:20+00:00 (started 2026-11-11T23:53:14+00:00) seconds 1206 load1 116.58`
- `LOADWAIT end 2026-11-12T00:35:32+00:00 (started 2026-11-12T00:15:14+00:00) seconds 1218 load1 277.65`
- `LOADWAIT end 2026-11-12T00:49:00+00:00 (started 2026-11-12T00:39:49+00:00) seconds 551 load1 95.3`
- `LOADWAIT end 2026-11-12T00:50:12+00:00 (started 2026-11-12T00:49:41+00:00) seconds 31 load1 98.31`
- `LOADWAIT end 2026-11-12T00:54:52+00:00 (started 2026-11-12T00:53:22+00:00) seconds 90 load1 96.13`
- `LOADWAIT end 2026-11-12T01:00:17+00:00 (started 2026-11-12T00:58:16+00:00) seconds 120 load1 97.63`
- `LOADWAIT end 2026-11-12T01:08:28+00:00 (started 2026-11-12T01:00:56+00:00) seconds 451 load1 81.15`
- `LOADWAIT end 2026-11-12T01:20:23+00:00 (started 2026-11-12T01:19:53+00:00) seconds 30 load1 97.42`
- `LOADWAIT end 2026-11-12T01:23:26+00:00 (started 2026-11-12T01:22:55+00:00) seconds 30 load1 97.91`
- `LOADWAIT end 2026-11-12T01:31:28+00:00 (started 2026-11-12T01:30:28+00:00) seconds 60 load1 96.77`
- `LOADWAIT end 2026-11-12T01:38:30+00:00 (started 2026-11-12T01:34:00+00:00) seconds 271 load1 98.57`
- `LOADWAIT end 2026-11-12T01:43:57+00:00 (started 2026-11-12T01:40:27+00:00) seconds 210 load1 82.34`
- `LOADWAIT end 2026-11-12T01:49:21+00:00 (started 2026-11-12T01:46:21+00:00) seconds 181 load1 89.19`
- `LOADWAIT end 2026-11-12T01:57:29+00:00 (started 2026-11-12T01:55:59+00:00) seconds 90 load1 86.92`
- `LOADWAIT end 2026-11-12T02:03:13+00:00 (started 2026-11-12T02:02:43+00:00) seconds 30 load1 99.03`
- `LOADWAIT end 2026-11-12T02:05:19+00:00 (started 2026-11-12T02:04:49+00:00) seconds 30 load1 88.32`
- `LOADWAIT end 2026-11-12T02:09:00+00:00 (started 2026-11-12T02:08:30+00:00) seconds 30 load1 96.75`
- `KILLED q19 v312 test_pipeline at 2026-11-12T02:10:14+00:00 on marker; started 2026-11-12T02:09:01+00:00; no result`
- `WAIT end 2026-11-12T02:13:09+00:00 (started 2026-11-12T02:10:16+00:00) seconds 173 total 173 (written by me: the driver was stopped inside this wait; the marker read present at 02:12:55Z by poll.py and absent at 02:13:09Z by test -e)`

Load-wait starts recorded: 21, each with its end.

**An oracle at one start.** The driver's record line at h3's start (00:50:12Z) reads `oracle 1`; its hold, read just before, had passed with none. h3 ended in 6 s on an import error (§7). No other start read an oracle (`oracle 0` on every other START line of `evidence/progress.txt`).

**Re-runs, each named:** h2 → h2b (one re-run of a fixture error, §7); r1 → r3 (3.12 again on the merge with HD, since r1 read c2's merge); q19 (`test_pipeline`) killed by the driver on the marker, not re-run.

## 15. For root

1. **Wording-ledger rows (CITE-MOVED, not edited; A57.3).** Sixteen of the docstring's 22 cites name lines of `7d9185ace` that sit elsewhere at M, each claim still true at M: J3:5 ledger `:337`→`:339` and `:233`→`:235`; J3:13 `test_living_loop.py:109`→`:111`; J3:17 `:696-700`→`:713-717`; J3:20 `:116`→`:118`; J3:35 `console_api.py:1855-1856`→`:1960-1961`; J3:46 `db_util.py:27`→`:35`; J3:49 `console_api.py:357`→`:363`; J3:54 `test_living_loop.py:1119-1132`→`:1136-1149`; J3:55 `:1146-1154`→`:1163-1171`; J3:59 `:551-554`→`:571`; J3:60 `:107`→`:109`, `:566`→`:583`, `:415`→`:432`; J3:74 `console_api.py:1850`→`:1955`; J3:82 `:2674`→`:2779` (`evidence/moved.txt`). The docstring's last line dates them to that commit; under your choice for this round I cut only the clause "this unit's base" and added nothing. If you overrule (undated cites at M, or 7160's Form B), that is a new claim and takes a check and a door.
2. **#363's landing branch** `land-a-new-end-to-end-test-refuses-journey-three-s-forged-ap` is on origin at `0e2af68c7ed11030543c61c3b558e7a2e58d692c` (my `ls-remote`). The manifest's title is T's, so the landing branch land.sh derives from it is very likely that same name: keep the commit on `claude/keep-*` and delete that branch on origin and in your landing clone before the gate. I did not touch it.
3. **Order with J4.** J4 `945413d6e` and this head share one path, `ARCHITECTURE_MAP.md`, and `merge-tree` conflicts there alone. The map row (`regenerate-map`, `clean_ok = true`) resolves the map in either order. The unit that lands later needs a fresh dry, and its PACKAGE line changes. I built nothing on J4's head and opened none of its working files.
4. **What the signing door must carry:** branch `claude/j3-stale-recut-7358`, head `94f6e241b81a65888857cd69872397bf247e4fba` (three commits over M, §3); the module's byte proof (§4: c1's blob = T's `c04cbdc9a8…`; HD's blob `7624fc41f8…` equal to D's and T's by `ast` modulo docstrings on 3.12 and 3.14, the comment hunk by tokens, 17 asserts matched, 0 unmatched); the two dries (COMPLETION.json holds the final pair with my real save; §10 holds the rehearsal pair). `signing_door` is absent at dry and added at your prep. **Its file name cannot be `DOOR-J3-STALE-banner-7184.md`**: that save is now a fixed lane row, and `tools/landing/checks.py` refuses a signing door that is a fixed carried row; the next banner door's save takes `DOOR-J3-STALE-banner-r2-NNNN.md`.
5. **Saves to place in REC before any dry of yours**: `INV-J3-STALE-disposition-8167.md` (new; not_carried by the lane test, NEW 6) and my own `M-J3-STALE-recut-7358-report.md`, both from `W/7358/saves/`. The other 22 are already in REC, byte-equal. If you would rather not record 8167's report for this unit, cut its not_carried row and do not copy the file (the glob would otherwise find it and require a row).
6. **The placements moved since T's manifest.** By the lane test read against M (not MB): 7163's report, T's final maker, is now not_carried (`NEW 1`; main's rulings corpus grew since `07d9a787f`); 6842, 6843 and 6868, held by T for tilde paths, stay held for that reason alone (their screen rows are now PRIOR only); 7184 enters the lane. 6813 stays in the lane ending REFUSED (a report is placed by its bytes, never its verdict).
7. **The register row the brief asked about is refused by the engine** for a unit that writes no register entry (`REFUSE: the tip's register addition carries no entry heading`, `tools/landing/merge.py:62-68`); the manifest carries the map row only, and stand-in ii (a register append on main) dries clean without it.
8. **c1's commit message holds one NEW run** of 40 characters by the installed screen (`--textfile`, lines 3-4); the range mode classes it BRANCH-MESSAGE. A wording-ledger row (A57.3, A58.1); I did not amend.
9. **Attribution.** The harness gave the same two trailer lines the brief names (session `01BemyGLTurcBMVsMK6kagpj`); the commits carry them, and `[basis].session` is that link.
10. **Two observations, no owner established:** the ledger row G-J3-f at M (`:339`) still anchors D1 at `console_api.py:1761`, which at M is a line of `console_withdraw_notice` (its `def` at `:1728`), not the approve route (7184's A6); and BC2, when it lands, changes only a docstring sentence in `confession.py` and one in `test_living_loop.py` of this module's borrowed files (`git diff` of its merge base), and the module was green on my head merged with BC2 (§7).

## 16. Slips, disclosed

1. **The brief's `--reference "$H"` refused** (`reference repository … as a linked checkout is not supported yet`, clone=128; nothing written). I referenced H's common git dir instead, as door 7184 did; read-only, through alternates.
2. **A zsh `set --` loop did not split its words** (8167's slip 3, paid again): my first read of four temp-folder contexts printed `No such file or directory` and empty lists. Nothing was taken from it; I re-read them with a Python reader, home path masked.
3. **c1's message was screened after its commit, not before.** Its NEW row (§12) is in a committed message; I did not amend (the brief bars it). c2's and c3's messages were screened after their commits too, each `FAILING HITS: 0`.
4. **The first manifest draft carried a register row** that the engine refused at dry (`evidence/dries-p1.txt`); I dropped it on a new scratch commit before committing c3. My second draft's revert line carried a clause I then cut, also before c3 (`evidence/dries-p2.txt`, `-p3.txt`).
5. **One `sleep` chain** was refused by the tool before it ran; nothing ran.
6. **`_repoint.py` refused one of its own specs** (an occurrence count I had typed wrong); it wrote nothing for either file, and I re-ran it with the counts the file holds.
7. **Seen on my screen:** ledger rows at M, the living-loop file at M bar its secret line, `_conn`, the confession route, the module, T's manifest, six masked temp-folder contexts, two segments per tilde path; the DSN and secret lines through token tests only. Only names, line numbers and identifiers reach this file.
8. **Two runs read trees one commit short of HD:** r1 (3.12) ran on main merged with c2, and three of the four unlanded-head merges (BC2, hr2, LOGIN-LOG-1) were built on c2; each differs from HD by the manifest file alone (`git diff --name-only c2 HD` is that one path). r3 re-ran 3.12 on the merge with HD itself.
9. **The lead's save list** did not name 8167; I added its report as a save (§9) and placed it by the lane test. Root may cut it (For root 5).
10. **The handoff's errors ledger** (THE_HANDOFF §8 and its curated index 8.8, read from my clone at main) I read late, at 00:23:37Z, after my first records and command chains, against the brief's order. Its rows E-2 (a pipe hiding a status), E-3 (a `cd` in a chain), E-4 and E-11 (a figure from memory, a time by estimate) are the ones my commands and this report are written against.
11. **A `cd` in a command chain** (E-3's class, paid again): one chain that wrote the four heads-result files opened with `cd /tmp 2>/dev/null;`. Every write in it named an absolute path under `W/7358/fill/`, and `ls` of that folder after it lists the files written there; nothing was written in `/tmp` by it.

DRAFT operator words added: none.
Words a member reads: none.

## 17. Self-check, each class as checked

- An executable byte of the module changed: no (§4: c1 blob = T's; HD `ast`-equal modulo docstrings to D and T on both interpreters, tokens equal outside comments).
- A both-sides path with no merge row: none (§10, `evidence/both-sides.txt`; the map row stands for later units).
- The map merged by hand: no (`tools/archmap.py` wrote it; `--check` exit 0 on both).
- An assert weakened or a bound widened: no (17 matched, 0 unmatched; no test code changed).
- A cite or sentence the re-cut or a moved main made false left standing: the two "this unit's base" clauses cut; the 16 moved cites are dated and listed for the ledger (For root 1).
- A cure that adds a claim, a line number or a sha: no (two cuts, §5).
- A claim about failure or cleanup with no witness: the manifest's failure claims are the module's own asserts (σD1a, σD2 measured); it carries no cleanup claim.
- Narration of doors, rounds, counts or rulings in a repository byte or message: the manifest keeps T's gloss and two `what` lines that name the bypass doors' question and a ruling's reason (signed by door 7184 at T); no other narration. The texts check (`check_fields`, inside `check`) passed.
- A hand sentence asserting main's state since the base: none (the base is M).
- A Revert line a literal reading turns red: the line names one path that goes and one that returns by its tool; the engine's text says what is preserved.
- A save re-made where REC holds it: none (22 carried byte for byte).
- A module list copied rather than searched: searched (§8).
- A count typed rather than generated: the tables of §2-§11 and §14 are generated by `scripts/*_7358.py` or quoted from run files.
- A run claimed from a log without its `Ran` line: every run row quotes its `Ran` line.
- Two database lanes under one worker id: one driver at a time (the second started after the first printed `DRIVER DONE`); `docker ps -a` lists no container of mine at the close.
- A `codex/*` ref in my clone: `git for-each-ref | grep -c codex/` → see the close line below.
- A dry pair straddling a date: the rehearsal pair and the final pair each on 2026-11-12 (IST).

**Revert of my work:** the branch exists only in C (not pushed). To drop it: `git -C <C> switch main`, then `git -C <C> branch -D claude/j3-stale-recut-7358`. To undo my commits on it: `git -C <C> revert 94f6e241b 5ac05415c 8f40880ac`. After a landing, the landing's own reviewed reversal applies.

**Branch sha pushed:** none (the brief: root pushes). Head `94f6e241b81a65888857cd69872397bf247e4fba` on `claude/j3-stale-recut-7358` in C.

COMPLETE
