*Saved by the orchestrator from door 4720 (U-CU, ordinary)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4720: the ride-back's window's end as built (U-CU, maker 4721), tip `6d4a0260`

## Basis

**What I judged**
- Branch `claude/gh-ride-back-windows-end-4721`, tip `6d4a02602ae22eab89decebf29dc8a3e8dd9a2f2`, three commits on U-RP's `f35b8ad4`: `2dedd20d` (the witnesses), `f6d8f6b5` (the product) and `6d4a0260` (the map).
- `git diff --numstat f35b8ad4 6d4a0260` names five paths only:
  - `test_verification.py` 348/0;
  - `ride_back.py` 28/0;
  - `worker.py` 31/5;
  - `console_api.py` 17/8;
  - `ARCHITECTURE_MAP.md` 2/1.

**Where I ran**
- Everything ran from my own detached worktree, `S/4720/wt`, made from W2's store at `6d4a0260` and moved only with `checkout --detach`: to `2dedd20d` for the red run, to `f6d8f6b5` for its map check, and back to the tip. It is removed.
- W2 stayed at `e07a3e9b`, clean. The maker's worktree stayed at `6d4a0260`, clean, and I only read from it.
- `web/node_modules` was copied from the maker's worktree after its lock file hashed `b30a7670…`.
- Worker 4720, one container, sequential runs, every long run in the foreground.
- Records checkout C is at `6f18995b`.
- Clock: the machine's, 11:53–12:26 IST.

**What I read whole:** the coordinator's message; the maker's brief and REPORT; PR-171 and PR-172; plan v3 §1.8 and §5's U-CU rows; the errata's §1.8 and its C3/C4 rows (both files were already read whole for U-RP); `closable` and `_terminal` whole; the class `RideBackWindowsEnd` whole; `test_suite_integrity`'s guards.

**The maker's facts:** every one I re-derived holds. They are listed under each item. Nothing in the coordinator's message was wrong against the bytes.

## 1. Red first, re-run by me

- **At `2dedd20d`**, class `RideBackWindowsEnd`: `Ran 4 tests in 19.285s` / `FAILED (failures=2)`, FAIL 2, ERROR 0, wall 20.0 s.
  - C1 FAIL at `test_verification.py:3803` and C4 FAIL at `:4007`, each `('active', 'work_done', 'protect_complete') != ('closed_unverified', …)`.
  - C2 and C3 are `ok`, green at birth as their docstrings declare.
- **At the tip**, `test_verification`: `Ran 47 tests in 177.264s` / `OK`, wall 177.9 s.
  - That is 20 `Attestation`, 23 `RideBack` and 4 `RideBackWindowsEnd`, every one `ok`.

## 2. The maker's σ, re-applied

- Each diff is `S/4721/runs/sigma/<n>.diff`, `cmp`-equal to its record copy under `scratch-4721-runs/sigma/`.
- I applied each with `git apply`, uncommitted. The diff I applied is byte-equal to the maker's.
- Each ran `RideBackWindowsEnd` and `RideBack` together, 27 tests in about 161 s.
- After each: `restored: status clean at 6d4a0260`, 5 of 5.

| σ | red, as run by me | the other 26 |
|---|---|---|
| C1: the close move removed from `moves` | C1 `:3803` and C4 `:4007`, the tuple stays `work_done` | green (failures=2) |
| C2, mandatory: `closable` also names a newest `answered`/`no` | C2 `:3878` `('closed_unverified', …) != ('active','work_done',…)` | green (failures=1) |
| C3: `closable` names `IN ('lapsed','sent')` | C3 `:3920`, closed while the window was open | green (failures=1) |
| C4: `protect_complete` dropped | C4 `:3984` `[{'card_id': …, 'layer': 'guard', 'detail': 'close_unverified'}] != []` | green (failures=1) |
| A7: approve's lapsed refusal removed | C1 `:3794` `200 != 409` | green (failures=1) |

Every σ reddens only its own witness, and all 23 of `RideBack` stay green under each.

## 3. `closable` against §1.8

**What it reads** (`ride_back.py:482–506`)
- It is one SELECT: `spine.cards` joined to a LATERAL newest-ask subquery built on `_NEWEST_ASK` (`ORDER BY a.created_at DESC, a.ask_id DESC LIMIT 1`), joined on the tenant.
- Its filters: `c.tenant_id = %s`, `('active','work_done')`, `protect_complete`, and newest state `lapsed` only.
- It returns `dict(fetchall())`, which is `{card_id: ask_id}`, ordered by the card's `created_at`.
- The dict feeds the move's payload `{"ask_id": ask}`. The late-binding trap is avoided with `lambda _card, ask=ask:`.

**The read before the engine's lock (the `ponytail:` mark) is sound.**
- A newest `lapsed` ask can stop being the newest only if a newer ask is INSERTed.
  - The only product writer is `approve`, and it refuses on a lapsed newest ask. σ A7 shows C1 witnessing that refusal.
  - The row trigger admits no move out of `lapsed`.
- The attestation is refused while the lapsed ask is the newest.
- Everything else that could change between the read and the commit is re-asked by the engine under the card's lock, through `close_unverified`'s guard: `ACTIVE ∧ WORK_DONE ∧ PROTECT_COMPLETE ∧ terminals_unblocked` (overlay, obligations, in-flight notice, `stale_pending`), at `model.py:316–317`.
  - A refusal there is a visible `held` entry at `guard`. My drive (step 5) showed one.
- The only writer the lock would not catch is a fixture INSERT, which only tests make.

## 4. `_terminal`'s change (`worker.py:1410–1650`)

**The move**
- `closing` is read inside the asserted cursor.
- It joins the early return (`and not closing`), the export's card choice (`… or list(closing)`), and `moves` as `close_unverified` with `expect_base="active"` and `expect_resolve="work_done"`.
- The commit loop adds `checkpoint_id`, `export_sha256` and `_actor("worker.terminal")` to every move's payload, exactly as `seal_proof` receives them.
- Driven (step 3): the seal is `{ask_id, checkpoint_id, export_sha256, _actor: system_job/worker.terminal}`. C1 asserts that the checkpoint exists and that the published verifier's GREEN chain carries the seal.
- `closed` rides out only when non-zero.

**Running `_seal` when `closed` is non-zero is lawful.**
- It is the same fold-and-anchor the organ already runs for `resolved` and `returned`, so the seal is folded and anchored in the same beat. Driven: the ledger shows `verification.unobtainable` right after the proof beat.
- It changes no incumbent beat:
  - on a campus with no `ride_back_asks`, `closing` is `{}`;
  - so the early return, the moves, the out dict and the `_seal` condition are identical, and the only addition is one SELECT;
  - the three exact-`terminal`-dict modules are byte-unchanged from `f35b8ad4` (`git diff --quiet` exit 0) and green at the tip: `test_terminal_organ` 28 OK 23.4 s, `test_worker_seams` 19 OK 104.1 s, `test_living_loop` 20 OK 33.3 s.

**The two things that must never close:**
- A No is never closable: C2 and its mandatory σ.
- An open window is never closed: C3 and its σ.

## 5. The class construction

**How it works**
- `RideBackWindowsEnd(RideBack)` (`:3666`) overrides `SLOTS` with four entrances.
- `locals().update(dict.fromkeys(name for name in vars(RideBack) if name.startswith("test_")))` (`:3729`) binds each inherited `test_*` name to `None`, so the loader skips them.
- Its database comes from the inherited `setUpClass`, which calls `start_db()` and makes a fresh container on every run I made.

**No witness is masked.**
- All 23 `RideBack` tests run in `RideBack`; the subclass collects exactly C1–C4, for 47 in all.
- The binding sits above the four new `def`s, so it cannot mask them.

**It works on CI's Python.** A pure-Python probe of the same idiom (`S/4720/locals_probe.py`) collects only the subclass's own test on 3.12.14, 3.14.3 and 3.9.6. The real module could not be imported under 3.12 here, because psycopg is absent for it.

**`test_suite_integrity` (6 OK) is green but cannot see either fact.**
- Its collection guard compares test names, not class-qualified names. Every masked name is also collected under `RideBack`, so this binding can never show up as an orphan.
- Its DB guard walks each `ClassDef`'s own AST. This class's body names neither `DSN` nor `.connect(`, so the guard neither flags it nor sees its inherited `start_db`.
- The invariant holds at runtime; the guard is blind to inheritance.

**Honest?** Yes: the class docstring says it plainly (`:3691–3698`). The idiom itself carries no comment where it stands (A1).
- A plain subclass with its own `setUpClass` would still inherit the 23 tests.
- A shared mixin would mean editing `RideBack`, a witness file.
- So this is the least-change form.

## 6. The docstring edit, and the stale sentences

**`console_api.py`'s count**
- "~~TWENTY-FIVE~~ TWENTY-NINE", dated 2026-09-30, words only.
- `grep -c '^@router.post('` gives 29. By reading each decorated function's signature, all 29 carry `Depends(require_operator)`, including the four newly named:
  - `/emergency-handoff/artifacts` (`:3570`);
  - `…/artifacts/{artifact_id}/revoke` (`:3595`);
  - `/emergency-handoffs/{episode_id}/claim` (`:3633`);
  - `/cards/{card_id}/ride-back` (`:3405`).
- `test_console_route_guard` 9 OK.

**The stale sentences the maker names, still stale:**
- `test_console_holds.py:84–88`: "`late_not_campus`, `merge`, `close_unverified`, `seal_proof` and `reterminalize` have none" (no production caller).
- `test_console_holds.py:163–165`: "no production caller commits `resolve_pending_proof` or `seal_proof`".
- `console/holds.py:31–38`: "exactly ONE has a production caller".
- The last two were already stale for `seal_proof`. PR-171 (4) assigns them to a later words-only commit.

## 7. Modules at the tip, run by me

**The six U-RP's builder did not run:**
- `test_console_holds`: `Ran 25 tests in 20.301s`, OK, 20.9 s.
- `test_stale_clock`: `Ran 21 tests in 16.441s`, OK, 16.7 s.
- `test_paging`: `Ran 12 tests in 15.895s`, OK, 16.5 s.
- `test_confession`: `Ran 53 tests in 21.289s`, OK, 21.8 s.
- `test_console_dispatch`: `Ran 23 tests in 17.274s`, OK, 17.6 s.
- `test_overlay_release`: `Ran 11 tests in 33.125s`, OK, 33.8 s.

**The rest:**
- `test_verification` 47 OK, 177.9 s (item 1).
- `test_terminal_organ`, `test_worker_seams`, `test_living_loop` (item 4).
- Journeys 1–5: 19.677 / 18.695 / 27.749 / 25.666 / 18.336 s, each `Ran 1 test`, OK.
- `test_statespec` 34 OK, 3.2 s.
- `test_human_act_actor` 10 OK, 16.7 s.
- `test_assignment_words` 5 tests, **FAILED (failures=1)**, exit 1, 15.6 s. It is the canon leg only: `:115`, `'verification.negative' : canon/store drift — only in DB: ['verification.negative']; only in canon's table: []`.
- `test_suite_integrity` 6 OK, 34.5 s.
- `test_archmap` 13 OK, 5.1 s.
- `test_tenancy_guard` 11 OK, 16.9 s.
- `test_fictional_register` 13 OK, 10.3 s.
- `test_console_route_guard` 9 OK, 0.6 s.
- `test_stranger` 34 OK, 4.8 s.

**Other commands:**
- `tools/archmap.py --check` at the tip: "byte-equal to regeneration", exit 0.
- `npm --prefix web test`: `Test Files 11 passed (11)`, `Tests 370 passed (370)`, exit 0, 31 s.

## 8. My U-RP advisories A1 and A7, restated for the pair

**A1 (the lapsed hold): answered by U-CU, driven through the product's routes** (`S/4720/drive/drive_cu.py`: `Ran 2 tests in 17.858s` / `OK`).
- A sent ask past its window lapses on the next beat.
- While it is the newest, attest answers 409 `'reporter_ride_back': the newest ride-back ask is 'lapsed'` and approve answers 409 `…: lapsed`.
- The next proof beat reports `terminal {"resolved": 0, "returned": 0, "held": [], "closed": 1}`; the tuple is `closed_unverified`, the seal is staged, and the card leaves the queue (`total 0`).
- On a lapsed card with an open escalation task: `held [{layer: guard, detail: close_unverified}]`. A named human answers the task by the stale route (200), and the next proof beat reports `closed: 1`.
- So every hold now has a bounded end or a named human's lever, as C4 shows for a reopened protect track.
- **The one condition:** the terminal organ runs only with the proof authority configured, as every terminal does (X-11).

**A7 (red intermediates)**
- The pair's red intermediate commits:
  - U-RP `4ca3790f`: journey 1 and archmap red;
  - U-RP `411ceb32`: journey 1 red;
  - U-CU `2dedd20d`: C1 and C4 red, by design;
  - U-CU `f6d8f6b5`: `archmap --check` exit 1, "committed: **98 modules · 494 public symbols** / generated: … 495" (measured by me);
  - every commit before the hand's enactment: the canon leg.
- PR-172 (2) now governs this: red intermediate trees land as disclosed history. The pair's landing must list them.

## 9. Bound and sealed, from `f35b8ad4`

- `git diff --quiet f35b8ad4 6d4a0260` over the 14 bound files and `tools/stranger_sources.json` → exit 0.
- Over the 12 `SEALED` paths, `1_Vision.md`, `CAMPAIGN_CONTRACT.md`, `CLAUDE.md`, `tools/session.py`, `ARCHITECTURE.md` and `exchange/` → exit 0.
- `test_verification.py` changes in one hunk only, `@@ -3665,0 +3666,348 @@`: purely appended, so `RideBack`'s bytes are untouched.

## 10. Anything new

- After the close, the holds read still carries the `lapsed` row: `holds_rows` suppresses only a Yes. The closed card's panel is therefore silent rather than calm, while the queue drops the card. It is harmless (A3).
- A card that `closable` names but the guard holds (overlay or open task) re-runs the whole-tenant export and verify every proof beat until it closes. That is `_terminal`'s existing `ponytail:` ceiling, now with one more kind of card in it (A4).
- Maker 4721's could-not-verify item: `RideBack`'s own lapsed cards (W-AT's second card, W-LAPSE's, W-TOK's `late`) are probably now closed at later proof beats. `RideBack` is green either way. I did not measure it.

## What a person sees

**The reporter** (fictional, 555-01xx)
- Once the window has run out, the old link answers `404 {"detail":"no such notice page"}`.
- The reporter's own report read answers 404 "Nothing to tell on this report." before and after the close.
- The reporter is told nothing about the card closing. No seated word covers this, and the page is the member design round's surface.

**The operator**
- **While the ask is lapsed:**
  - the holds read shows `ride_back [{state: lapsed, window_ends_at: …}]` and the web panel is silent, not calm;
  - the queue shows `active / work_done / protect_complete`;
  - attest and approve are refused in the words above, which name the lapsed ask. Plain enough.
- **After the proof beat:**
  - the card leaves the queue;
  - the ledger shows `verification.unobtainable`, rendered "by worker.terminal · a system job" (keys `ask_id`, `checkpoint_id`, `export_sha256`; values do not travel; the lexicon is `null`, so the literal shows raw);
  - attest answers the store's tuple sentence (`found ('closed_unverified', 'closed_unverified')`);
  - approve answers `not_work_done`.
- **A card held at `guard`** is visible in the maintainer's beat report as `terminal.held`, and the lever is the stale lane's named answer.

**The maintainer** sees the beat report's `lifecycle.ride_back.lapsed`, then `terminal.closed: 1`. The published verifier's GREEN chain carries the close (C1).

**Judgment:** honest throughout. Nothing says "verified"; the close is told as the window's end, by a system job, over a checked export. What the operator should do next is implicit (the card is gone from the queue). For the reporter, it is unsaid.

## BLOCKING
**None.**

## Advisory
- **A1. The silencing idiom works and masks nothing, but it is unmarked where it stands, and two guards are blind to it.**
  - `test_verification.py:3729` carries no comment of its own; the explanation is only in the class docstring (`:3691–3698`).
  - `test_suite_integrity`'s collection guard (names, not classes) and its DB guard (per-`ClassDef` AST, no inheritance) cannot see the binding or the inherited `start_db`.
  - A later words-or-structure commit by a different agent could add a comment on the line, or teach the DB guard to follow bases.
  - A hazard to name: a future `test_*` in this class that is defined above `:3729` and shares a `RideBack` name would be silently dropped, and neither guard would notice.
- **A2. The bounded end holds only with the proof authority configured.** On a deployment without `sign` and the CA, a lapsed card waits, as every terminal does (X-11). My U-RP A1 is answered for the pair, under this condition.
- **A3. After the close, `holds_rows` still returns the lapsed ask.** A closed card's panel is silent rather than showing anything. It is harmless; a shape or words item for the operator-screens work (ruling 147).
- **A4. Guard-held closable cards re-export every proof beat.** That is `_terminal`'s existing whole-tenant ceiling, whose upgrade path is already named.
- **A5. The pair's red intermediate commits** (item 8) must be listed in the landing's disclosure, under PR-172 (2).
- **A6. Stale sentences, words-only and owed later (PR-171 (4)):** `test_console_holds.py:84–88` and `:163–165`, and `console/holds.py:31–38`, still say `close_unverified` and `seal_proof` have no production caller.
- **A7. From U-RP, still owed:** W-TOK's σ wording (the window read at two sites). The maker re-measured the same result: as worded, green; both sites dropped, red.

## Could not verify
- The real test module under Python 3.12: psycopg is absent for 3.12 on this machine. Only the idiom's probe ran on 3.12.
- The doctrine's S2: the end-to-end set was not run under any σ.
- The maker's `TOK` and `TOK2` σ runs. Not repeated this round; I ran their equivalents for U-RP.
- Whether `RideBack`'s own lapsed cards are closed at later proof beats.
- Completing a reopened protect track by the notice's expiry. C4 and my drive use the discharge only.
- The full oracle, shard 3's real wall, and CI speed.
- **Runtime projection, arithmetic only:** PR-132's shard-3 673.8 s − the old module figure of 18.8 s + 177.3 s ≈ **832 s** against the 1,800 s cap.
- Whether a production deployment configures the proof authority.

## Closure
- **Container:** `spine-intake-test-pg-4720` is absent (count 0).
- **Volumes:** 6 before, 7 after. The one new volume, `e93d2918…`, is held by `spine-intake-test-pg-4722` (bypass door 4722's live container), which I only listed. None is mine and none is gone.
- **Processes:** none of mine is alive.
- **Scratch worktree:** removed through W2 (`worktree remove` exit 0), absent from `worktree list`. W2 is at `e07a3e9b`, clean. The maker's worktree is at `6d4a0260`, clean.
- **Scratch files:** only under `S/4720/`: `sigrun-cu.sh`, `locals_probe.py`, `drive/drive_cu.py`, `runs/cu-red`, `runs/cu-tip`, `runs/cu-sigma/<n>/applied.diff` and `run.log`, `runs/drive_cu.log`, `runs/archmap-f6d8.log`, and the `cu-volumes-*.txt` lists.
- **Walls:** no foreground sleep this round; every run was waited on in the foreground. No harness refusal. No network, `gh`, push, stash or `pkill`; no other worker's container touched.
- **Cost:** one door, no sub-agents, about 33 minutes. Tokens were not measured.

SAFE
