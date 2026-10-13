*Saved verbatim by the orchestrating hand from maker 5021's round-12 SubagentHandback message (AC-10's package, sixth cut, on door 5120's refusal: the order guard, the session trailer, every carried record pinned, rounds 1–5 carried — 25 records; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:23 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. Its stand-in `gh` served only the dry run's one open-PR read in scratch; the window carries no bypass.*

MAKER 5021: AC-10 round 12, the package's sixth cut at `<S>/5021/land/`, on banner door 5120's refusal. The branch is unchanged at `dd03c699c`.

**Result.** Every change the brief asked for is made, and all 23 carried records pass the person-data guard.

**One thing differs from the brief.** Dry run (b) against the real `gh` refuses with `REFUSE: a PR is open`: PR #329 (RULINGS-1) is open. To run it through to the read-back I used a stand-in `gh` on PATH.
- The stand-in answers only the window's one open-PR read, with 0.
- That output is what is pasted below.
- The window itself has no bypass.

`<S>` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad`.

**State**
- W HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, porcelain 0, 0 containers named 5021.
- Nothing pushed, no fetch, no `gh` writes. `gh pr list` was read twice: once by the window, once to name the open PR.
- Nothing in H, no module runs, no `cd` in chains.
- Clock 22:14:01 → 22:21:59 IST.
- I read door 5120's report whole: 228 lines, ends REFUSED; B1 and A1–A6.

## Changes, before → after (diffs in `land/dryrun12/*.r11-to-r12.diff`)

**(1) The order: AC-10 lands after R-1 and before MB-1**
- **Window, two new refusals** beside the 0129 and `## 33` checks, both read from HEAD:
  - `! grep -q '^## 32a' <<< "$REG_HEAD" || { echo "REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1"; exit 1; }`
  - `[ -z "$(git ls-tree --name-only HEAD evidence/doors/mb-1-2026-10-12)" ] || { echo "REFUSE: main already holds evidence/doors/mb-1-2026-10-12/: AC-10 lands before MB-1"; exit 1; }`
- **Reordering:** the `gh pr list` refusal now sits last before the merge. The base checks run before it, so a base that carries MB-1 is named even while a PR is open. Every refusal still precedes any write.
- **Message:** "This landing's base is main at __BASE_SHA__. " is followed by "AC-10 lands after R-1 and before MB-1: R-1 stages only records under exchange/, and the window refuses a base that carries MB-1's register entries or its evidence directory."
- **Banner:** "A MERGED STATE. This landing is main at its base merged with" → "A MERGED STATE. AC-10 lands after R-1 and before MB-1, and this landing is main at its base merged with".
- **Entry:** "AC-10 lands as a merged state:" → "AC-10 lands after R-1 and before MB-1, as a merged state:".
- **Doors README:** a new last line, "AC-10 lands after R-1 and before MB-1, and the window refuses a base that carries MB-1."
- "after MB-1" now appears in none of the package files (`grep -c` gives 0 for all six).

**(2) A1: the trailer**
- `Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN` → `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3`.

**(3) A4: every carried record is pinned, and the two inputs are gone**
- `DOOR_5074_R8` (`96e8dbdbb10e6a8c…`, ends SAFE) and `MAKER_R9` (`93fe5a8d20537086…`) are now in `CARRY_FIXED` with their sha256 and last lines.
- The window's inputs are now `EXPECT_BASE`, `LANDMSG` and `BANNER_DOOR` only.
- The placeholders are filled in the templates:
  - `__DOOR_5074_R8__` → `evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r8-5074.md`;
  - `__MAKER_R9__` → `M-AC10-5021-round9-report.md`;
  - the READMEs' name and sha16 cells.
- The window now copies the pinned READMEs as they are and `cmp`s them. It maps back only `__BASE_SHA__` before checking `PIN_MSG`, and fills only `__BANNER_DOOR__` in the banner.
- The templates and `land/filled/` are now byte-equal; only `__BASE_SHA__` (message) and `__BANNER_DOOR__` (banner) stay open.

**(4) A3: rounds 1–5 carried**
- `CARRY_FIXED` gains:
  - the ten door reports of rounds 1–5 (`DOOR-AC10-a-5074.md`, `-a-r2-` to `-a-r5-`, `-b-5075.md`, `-b-r2-` to `-b-r5-`), with last lines a-r1 REFUSED and b-r2 REFUSED, the rest SAFE;
  - the maker's rounds 3–5.
- Each went through the guard first. All return `[]`; there is no literal SSH remote and no other kind.
- The walled names that appear are only exclusion pathspecs or the doors' own disclosures (names, never content).
- Carried now:
  - **door reports, 16:** both doors, rounds 1–8, door 5075's round 8 as its re-issue 8b;
  - **maker reports, 7:** rounds 3–9;
  - **READMEs, 2.**
  - **25 in all.** The window requires exactly 25. The staged set is 19 + 25 = 44, and the residue is 46.
- **Message, records paragraph:**
  - lists all sixteen door reports and maker reports 3–9;
  - "Three reports refused and are carried as history: door 5074's rounds 1 and 7, and door 5075's round 2";
  - "these twelve" → "these twenty-five".
- **Message, doors opening:** "The reports of rounds 1 to 5 are at … files not on main; the reports of rounds 6 to 8 are carried" → "Every report of rounds 1 to 8 is carried under evidence/doors/ac10-2026-10-13/, door 5075's round 8 as its re-issue 8b."
- **Message, banner-door sentence:** now adds "That report and door 5075's original round 8 stay in the hand's records, files not on main." A3 asked for one line saying where these become retrievable; I state only what is true, because the next records landing is not mine to name.
- **Banner:** "The six reports are carried … the refusal as history, beside maker 5021's reports of rounds six to nine" → "Every door report of rounds one to eight is carried with this landing under rule 38, the three refusals as history, beside maker 5021's reports of rounds three to nine".
- **Entry:** "door reports of rounds 6 to 8 … the round-7 refusal as history … rounds 6 to 9" → "every door report of rounds 1 to 8 … the three refusals as history … rounds 3 to 9".
- **Doors README, rewritten** (16 rows, each with what it judged, its last line and sha16):
  - a section quoting each refusal's verdict or B1 and the cure's signer (5074 r1 → r2; 5075 r2 → r3; 5074 r7 → r8);
  - the 8b paragraph kept;
  - a line that door 5074's round-1 report carries the account name once.
- **Makers README, rewritten:** 7 rows; rounds 1–2 and 10–12 named as not carried, files not on main.

**(5) A5: the account name, said plainly in the makers README**
- The new paragraph: "All seven reports carry this machine's account name inside paths: a home-directory path, or the session scratchpad's encoded path. That is one or two occurrences in each, eleven in all. Door 5074's round-1 report under `evidence/doors/ac10-2026-10-13/` carries it once. The person-data guard returns `[]` for it, and the class already exists on main: door 5120 counted 288 files under `evidence/` at `659efeedd` that carry it. The hand carries it here as that existing class, unredacted. RULINGS-1's README did not say so; this one does."
- Counted by script, never printed: M3 2, M4 2, M5 1, M6 2, M7 2, M8 1, M9 1; door 5074 r1 1; every other door report 0.

**(6) A6: the advisory's framing**
- "- its A-r6-3 and A-r6-4 are not this unit's to cure;" → "- its A-r6-3 (dated sentences re-keyed in place in some of this unit's files and kept in others, which the door calls legal and uneven) is left as named, and its A-r6-4 is HARDENER-1's;"

**(7) A2: the floor table names carried sources**
- Message runs line: "(17 tests, the floor table of 1,000 rows: 400 …)" → "(17 tests; the floor table of 1,000 rows as both doors' round-6 reports record it, DOOR-AC10-a-r6-5074.md:109 and DOOR-AC10-b-r6-5075.md:90: 400 …)".
- Banner: the maker's share stays. Rounds 3–5 now ride, so the maker's splits (M3, M4, M7) and the doors' round-5 and round-6 reports are all carried.

**(8) Pins**

| | before | after |
|---|---|---|
| message | `b2006431…` | `32d66b276d81938887f6329883a430dfb3a0dc0c9ed958b9ca806f672889c006` |
| banner | `37dca1b5…` | `e4d2bf9a18709323a9a9868107dcd28dff8b6c4d68165cfc9b9809e879ab18c7` |
| entry | `828c1562…` | `a6539d479b3e8154e90daa388cceef2d77c58f878582c2be030498add48eccaa` |
| doors README | `6621d0f3…` | `8a6ffb2f934ec5c3fd93d28c25fb3ce3ef5cad280ac7ccf966d94db5cad5381b` |
| makers README | `f8f82d2d…` | `8f8c9af25afe2d91e5e663655fd2b7217c4966a74a66431a3a8c7f8f721388f6` |
| window | `aff88f6a…` | `39f21759ad99debecfe1a704ec725db2134d8f4724d08a7f8544c184bca77dc0` |
| resolver | `84eeedcf…` | `84eeedcf…` (unchanged) |

The banner wraps to 65 lines, longest 78, with 0 bad lines under four `__BANNER_DOOR__` fills.

## Dry run (b), whole

- **With the real `gh`** (`land/dryrun12/dry-run-b-0c39ea2ea.txt`), exit 1:
```
  origin: <L>/stand/github.com/librationhq/platform.git — a real run would REFUSE it (anchored: …); a dry run goes on
  push: <L>/stand/github.com/librationhq/platform.git — a real run would REFUSE them; a dry run goes on
  rule 36: 17 cited lines open as cited, on main at this base
REFUSE: a PR is open
```
- **With the stand-in `gh`.**
  - The stand-in is `<S>/5021/r12/gh-standin/gh` on PATH. It answers only `pr list --repo librationhq/platform --state open --json number -q length` with `0`, as main after R-1 would, and refuses any other call.
  - The run is on the stand-in `0c39ea2ea` (`659efeedd` + the rulings file, no MB-1), with `BANNER_DOOR` a stand-in (`floors/DOOR-AC10-a-r4-5074.md`).
  - Exit 0, `land/dryrun12/dry-run-b-0c39ea2ea-gh-standin.txt`. `<L>` = `<S>/5021/land`.
```
  origin: <L>/stand/github.com/librationhq/platform.git — a real run would REFUSE it (anchored: ^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$); a dry run goes on
  push: <L>/stand/github.com/librationhq/platform.git — a real run would REFUSE them; a dry run goes on
  rule 36: 17 cited lines open as cited, on main at this base
exchange/CHECKER_CHANGES.md hunk 1: ours 34 lines, theirs 245 lines -> 280 lines
  map Total: main's | **Total** | **65** | **92** | **233** | **64** | **52** | | unit's kept: | **Total** | **65** | **95** | **234** | **64** | **52** |
ARCHITECTURE_MAP.md hunk 1: ours 2 lines, theirs 2 lines -> 3 lines
packages/spine/tests/test_migrations.py hunk 1: ours 18 lines, theirs 79 lines -> 97 lines
packages/spine/tests/test_migrations.py hunk 2: ours 4 lines, theirs 12 lines -> 16 lines
packages/spine/tests/test_migrations.py hunk 3: ours 6 lines, theirs 22 lines -> 29 lines
  anchor: main's assertion dropped:                 for s in stripped), 107,
packages/spine/tests/test_migrations.py hunk 4: ours 5 lines, theirs 12 lines -> 14 lines
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
  = tip's blob: db/apply_harness.py
  = tip's blob: db/migrations/0130_an_ambiguous_send_reconciles_or_resends.sql
  = tip's blob: design/console/DESIGN.md
  = tip's blob: exchange/PROVISIONAL_SETTINGS.md
  = tip's blob: packages/spine/notify/restore_reach.py
  = tip's blob: packages/spine/notify/send.py
  = tip's blob: packages/spine/tests/delivery_receipt_model.py
  = tip's blob: packages/spine/tests/test_ac10_crash_replay.py
  = tip's blob: packages/spine/tests/test_delivery_receipt_matrix.py
  = tip's blob: packages/spine/tests/test_journey_3_recipient_guided.py
  = tip's blob: packages/spine/tests/test_journey_4_maintainer_recovers.py
  = tip's blob: packages/spine/tests/test_send_worker.py
  = tip's blob: packages/spine/tests/test_workorder.py
  = tip's blob: packages/spine/worker.py
  = tip's blob: tools/stranger_sources.json
  = tip's blob: web/src/console/lexicon.ts
  register: HEAD's 196398 bytes are a byte-prefix; the tail is the branch's entry byte for byte (246 lines, 58751 bytes)
  test_migrations.py: one ALWAYS assertion, stripped), 110, — the measured count over 130 migrations (0001–0130) is 110
  ALLOWED_WEAKENINGS: 65 keys, no duplicate, 0129 and 0130 each once
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-5074.md  d9b0f5e3c04e8cdd  pii []  ends REFUSED
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r2-5074.md  5426d98b4738a9f0  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r3-5074.md  164c4e490710d5f7  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r4-5074.md  fb8ca5ec072a15cc  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r5-5074.md  0fac70782bcb7d4d  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r6-5074.md  e03722c6b1e70824  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r7-5074.md  d066b7315084c08c  pii []  ends REFUSED
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r8-5074.md  96e8dbdbb10e6a8c  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-5075.md  f6bd123193bbe3c2  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r2-5075.md  16a3fdf138b0393c  pii []  ends REFUSED
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r3-5075.md  deb71fb2408a298e  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r4-5075.md  8f5f927ab31950be  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r5-5075.md  4e9b9148385fdec3  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r6-5075.md  efd9a258b901d098  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r7-5075.md  60a4d556322226e4  pii ['email'] (the trailer address only)  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/DOOR-AC10-b-r8b-5075.md  4f113008e4b714b3  pii []  ends SAFE
  carried: evidence/doors/ac10-2026-10-13/README.md  8a6ffb2f934ec5c3  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round3-report.md  d783737dfc0edbe7  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round4-report.md  50574a1aae5b0424  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round5-report.md  3632c7204fc35ca6  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round6-report.md  d20dec9e05588f01  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round7-report.md  a59862d2b5842e07  pii ['email'] (the trailer address only)
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round8-report.md  af462546aa077192  pii []
  carried: evidence/makers/ac10-2026-10-13/M-AC10-5021-round9-report.md  93fe5a8d20537086  pii []
  carried: evidence/makers/ac10-2026-10-13/README.md  8f8c9af25afe2d91  pii []
  staged: 44 paths = 19 branch-side + 25 carried records; the working tree equals the index
banner inserted directly under the Now anchor at fix_plan.md line 19 (65 lines + 1 blank, longest 78; no line opens with a number, a list marker, a heading or a quote; person-data [] for the banner and the entry), above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
the entry appended to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — product landing: an ambiguous send reconciles or resends once, and a kille
=== read-back (DRY RUN: in the temporary clone) ===
  fix_plan: +66 -0   log: +6 -0   (removed must be 0)
  residue: 46 lines (the staged branch-side files and carried records + fix_plan + log), as expected
  inserted bytes: fix_plan.md block sha256 8a9870a31a507916, log entry sha256 88b7a9f92fa7c8d5
  (then the -U0 diff: 65 "+> " banner lines + 1 blank, and the 6-line entry — in the file; its text is the banner and entry as committed, with the stand-in BANNER_DOOR path)
DRY RUN — every refusal passed (the origin as printed above); the merge, the carry, the banner and the entry were made and read back in a temporary clone (deleted); <clone> was not written
```
- The `-U0` diff in the file is the inserted banner and entry. Their changed sentences are quoted under "Changes" above. No `dry.*` directory is left, and the stand-in's porcelain is 0.

## Controls (each refused before any write)

| Control | Setup | Exit | Output |
|---|---|---|---|
| **`## 32a` on main (new)** | Dry run on a `--shared` copy whose `main` (`2d72a8893`, a local stand-in commit) appends an MB-1-shaped `## 32a (provisional)` heading to the register; its origin is the copy itself; copy deleted after | 1 | origin and push lines, then `REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1` |
| Push URL to a mirror | Real run in a throwaway; fetch URL is GitHub's | 1 | `REFUSE: a push URL of origin is not the GitHub remote: https://mirror.example.org/github.com/librationhq/platform.git` |
| `pushInsteadOf` | Real run in a throwaway | 1 | `REFUSE: a push URL of origin is not the GitHub remote: https://mirror.example.org/librationhq/platform.git` |
| Banner door not SAFE | `BANNER_DOOR` = the round-7 refusal; dry run | 1 | `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/floors/DOOR-AC10-a-r7-5074.md` |
| Wrong SHA | Dry run, message filled to match | 1 | `REFUSE: HEAD 0c39ea2ea != 659efeedd` |

The signing-report control of earlier rounds is gone with the `DOOR_5074_R8` input. Each signing report is now pinned by sha and last line in `CARRY_FIXED`.

## Checks
- `check_landing.py --message` on the filled message: exit 0. It printed the basis "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …".
- `git interpret-trailers --parse`: `Landing-Basis:`, `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3`, `Co-Authored-By:`.
- Person-data:
  - banner `[]`, entry `[]`, both READMEs `[]`;
  - message `['email']`, the trailer only;
  - the 23 carried reports `[]`, except r7 b and M7, which return `['email']` from the trailer address alone and `[]` with it set aside.

## `land/filled/`, refreshed: equal to the templates

| sha256 | bytes | file | placeholders left |
|---|---|---|---|
| `32d66b276d81938887f6329883a430dfb3a0dc0c9ed958b9ca806f672889c006` | 14861 | `land-msg-ac10.filled.txt` | `__BASE_SHA__` |
| `e4d2bf9a18709323a9a9868107dcd28dff8b6c4d68165cfc9b9809e879ab18c7` | 4674 | `banner-ac10.filled.txt` | `__BANNER_DOOR__` |
| `8a6ffb2f934ec5c3fd93d28c25fb3ce3ef5cad280ac7ccf966d94db5cad5381b` | 7407 | `README-doors-ac10.filled.md` | none |
| `8f8c9af25afe2d91e5e663655fd2b7217c4966a74a66431a3a8c7f8f721388f6` | 4621 | `README-makers-ac10.filled.md` | none |

The entry (`a6539d47…`) has no placeholders.

## SUMS (`land/SUMS-ac10.txt`, 54 lines)
- The 19 branch-side files at `dd03c699c`: unchanged.
- The **23 carried records**. All 23 were verified equal to the hand's files by a script.
  - **Door reports:** a-r1 `d9b0f5e3c04e8cdd`, b-r1 `f6bd123193bbe3c2`, a-r2 `5426d98b4738a9f0`, b-r2 `16a3fdf138b0393c`, a-r3 `164c4e490710d5f7`, b-r3 `deb71fb2408a298e`, a-r4 `fb8ca5ec072a15cc`, b-r4 `8f5f927ab31950be`, a-r5 `0fac70782bcb7d4d`, b-r5 `4e9b9148385fdec3`, a-r6 `e03722c6…`, b-r6 `efd9a258…`, a-r7 `d066b731…`, b-r7 `60a4d556…`, a-r8 `96e8dbdb…`, b-r8b `4f113008…`.
  - **Maker reports:** M3 `d783737dfc0edbe7`, M4 `50574a1aae5b0424`, M5 `3632c7204fc35ca6`, M6 `d20dec9e…`, M7 `a59862d2…`, M8 `af462546…`, M9 `93fe5a8d…`.
- The package (texts, READMEs, window, resolver) as in the pins table, and the four filled texts.

The round-11 copies are kept in `land/round11/`.

## What the hand fills at landing
- **`EXPECT_BASE`** and **`__BASE_SHA__`**: main's 9-hex sha after R-1 and before MB-1. The window refuses unless:
  - HEAD, the remote's `main` and the message's base sentence agree;
  - the rulings file is on main at `475970897b525c61…`;
  - main's last migration is 0129;
  - main holds no `## 33`, no `## 32a` and no `evidence/doors/mb-1-2026-10-12/`;
  - no PR is open. #329 is open now, so the real run must wait for it.
- **`BANNER_DOOR`**: door 5120's round-2 report path once it ends SAFE. The window fills `__BANNER_DOOR__`.
- **The real run** goes in a fresh landing clone whose fetch and push URLs are both GitHub's. Then `scripts/land.sh <filled message>` runs from that clone.

**Doors owed:** banner door 5120, round 2, on `land/filled/` plus the entry.

dd03c699c6cd655817424d6db86c9a7ef0fd74cb
