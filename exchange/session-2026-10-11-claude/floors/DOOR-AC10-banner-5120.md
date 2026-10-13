*Saved verbatim by the orchestrating hand from door 5120's SubagentHandback message (DOOR-AC10-banner, round 1, REFUSED on the landing order: the package's facts false on a base carrying MB-1; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 22:13 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5120: the banner door on AC-10's landing package (fifth cut)

- **Model:** Opus 5.5 (`claude-opus-5-5`), as my harness states. I cannot see the run's effort level.
- **Clock** (`TZ=Asia/Kolkata date`): opened 21:50:18 IST, closed 22:08:04 IST, 2026-10-13.
- **Abbreviations:** `<H>` is the hand's worktree, `<W>` is AC-10's worktree, `<S>` is the session scratchpad, `<L>` = `<S>/5021/land`, `<F>` = `<H>/exchange/session-2026-10-11-claude/floors`.
- **What I wrote:** report-only, and only three scratch files under `<S>/5120/` (`msg-659.txt`, `check_landing.out`, `banner-wrapped-5120.txt`). I did not run the window. There was no fetch, pull or push. I used `gh` for two reads only (`api …/commits/main`, `pr list`). No containers, and no `cd` in any chain.
- **The two checks I ran:** `evals/check_landing.py` and the person-data guard, both from `<H>`. Their files equal main's: `git -C <H> diff --stat 659efeedd -- evals/check_landing.py packages/spine/pii.py packages/spine/tests/test_fictional_register.py` printed nothing.
- **State at close:** `<W>` HEAD `dd03c699c6cd655817424d6db86c9a7ef0fd74cb`, `status --porcelain --ignored` 0, the same at open and close. `<H>` porcelain 0; its tip moved to `17c49f3bb` (the hand's commit) during my run.
- **GitHub (reads):** main is `659efeedd75dd62cc3b7788e26a494ca2550ed14` (#327). The one open PR is #329, RULINGS-1.
- **Walls:** I opened no walled path. The one `git grep` I ran excluded the walls and printed only a count.
- **Door 5075's original round 8:** I compared it with 8b by a script that printed line numbers only. The original holds the email-shaped spellings, and I did not print them.

## The bytes this report judges (sha256, measured at 21:50 and again at 22:06; both equal the brief's table and `<L>/SUMS-ac10.txt`)

| file | sha256 |
|---|---|
| `land/filled/land-msg-ac10.filled.txt` | `06e86d1303e648f6bcb08d10cb0566ca7cfe6bcbd9aab0e0c428f1c4b160b7cf` |
| `land/filled/banner-ac10.filled.txt` | `bc6654fa4ca2b966406e58e9f33b268479b2b4c3a26df5caa02f6f737411241e` |
| `land/log-entry-landing-ac10.txt` | `828c156278d886526b3389691918374363b73840e8318b88408ffc3676a6c6bb` |
| `land/filled/README-doors-ac10.filled.md` | `41e6676892cd98a2e4b0cee503402074fd00723270d1288a246023aa314f11b1` |
| `land/filled/README-makers-ac10.filled.md` | `e92bd5331ed9f192449b781c16af9fee2e50ca53d0128aa0092ae4ade298e5bb` |
| `land/free-tree-window-ac10.sh` | `aff88f6a4d420a1f54062b465068c1fe324fe0ec5d09de0d21c42f98bc1bd618` |
| `r6/resolve_5021.py` | `84eeedcfaabfd557ed1170f553b5b9fcd20414d02c8772c00bc37b62ede0ba47` |
| `land/land-msg-ac10.txt` | `b20064314af643f16fe4301ca8782d50d20f53840f5c310f3ef459f15cd02b04` |
| `land/banner-ac10.txt` | `37dca1b5156422880f45995b7a7738d114dfe8b7f744bde62666de495e8a39a1` |
| `land/README-doors-ac10.md` | `6621d0f302cc3c95401791b41f3e780168b4ca7f88e4443b4befb2833cc40bac` |
| `land/README-makers-ac10.md` | `f8f82d2d76e013212bc64426f14f6cb60f5cb72069be1ef023604f76c40a7102` |

## The mandate, item by item

**1. The shas, and filled versus template.**
- All eleven shas equal the table.
- **The message.** A word diff of template against filled differs in two tokens: `(__DOOR_5074_R8__)` became `(evidence/doors/ac10-2026-10-13/DOOR-AC10-a-r8-5074.md)`, and `__MAKER_R9__` became `M-AC10-5021-round9-report.md`. Both are 73 lines.
- **The banner.** It differs in one token: `__DOOR_5074_R8__` became the same carried path.
- **The doors README.** `diff` shows only line 23 (`__R8_A_NAME__` became `DOOR-AC10-a-r8-5074.md`; `__R8_A_SHA16__` became `96e8dbdbb10e6a8c`).
- **The makers README.** `diff` shows only line 20 (`__R9_NAME__` became `M-AC10-5021-round9-report.md`; `__R9_SHA16__` became `93fe5a8d20537086`).
- These are exactly the fills the round-11 report names.
- **The window's message check, replayed.** On my copy filled with `659efeedd`, the three fills each appear once (`[1, 1, 1]`). Mapped back, the copy hashes to `b20064314af6…`, which is `PIN_MSG`.

**2. The message, fact by fact.**
- **The unit in its own words.**
  - `git -C <W> show dd03c699c:packages/spine/tests/test_ac10_crash_replay.py | sed -n 1,2p` reads "AC-10 — a worker killed at each of the five kill points, on both governed / wires, and the recovery that must follow." The quote is verbatim, with the wrap joined.
  - 0130's line 1 reads `-- 0130 — AN AMBIGUOUS SEND RECONCILES OR RESENDS ONCE (AC-10; §5.6/B-14).`, which is verbatim.
  - The schema/code split and the ceilings (attempt_count writable, a forged seal can only block, "the table owner or a superuser") are 0130's lines 99–143.
  - `resend_seal_immutable`, `delivery_resend_is_live` and `delivery_resend_is_once` (23514) are at 0130's lines 281, 294 and 335.
  - The WARNING/ERROR split (`CheckViolation`, `RaiseException`) is at `send.py` 1958–1981.
  - The share lock is at `send.py` 2013–2023.
  - PS-104 and PS-105 are rows on the branch's `PROVISIONAL_SETTINGS.md`.
- **The floor row.**
  - `git -C <H> show 659efeedd:exchange/MERGED_FLOORS_PROPOSAL.md | sed -n 62p` opens `| **AC-10** | 3,000 iterations = 12 durable boundaries × 250, …`.
  - It carries "1,000 = 5 kill points × 2 channels × 100" and "15-minute ambiguity reconciliation window" verbatim, and the merged column (12-boundary × 250, the 100 CMMS-race leg, the 15-minute reconcile-or-escalate).
  - It is the tenth `| **AC-n** |` row (lines 53–68 run AC-1 to AC-16).
- **The CMMS leg.**
  - `test_ONE_HUNDRED_concurrent_creates_yield_EXACTLY_ONE_row` is at `test_workorder.py:229`.
  - The file's net diff has no changed line that is not an added `#` comment.
- **The net diff.**
  - `git -C <W> rev-list --count a2eed0dfb..dd03c699c` gives `37`.
  - `git -C <W> diff --numstat a2eed0dfb dd03c699c` gives 19 rows summing to `+2819 -43`.
  - Each per-file pair in message line 5 equals its row: 0130 408/0; send.py 279/12; worker.py 97/2; restore_reach 68/7; the witness 1324/0; apply_harness 127/0; test_migrations 128/1; the matrix 7/1; the model 19/2; journey 3 55/9; journey 4 10/0; send_worker 3/1; workorder 19/0; stranger_sources 2/2; lexicon 9/0; DESIGN 2/2; PROVISIONAL 9/0; the register 246/0; the map 7/4.
  - `--name-status` gives `A` for 0130 and the witness only.
  - The 37 subjects are all "AC-10 …", and the history is linear.
- **The floor table's numbers.**
  - 400/301/151/148, SEED 20261011 and 0 FAILED are at `DOOR-AC10-a-r5-5074.md:133`, `DOOR-AC10-b-r5-5075.md:106`, `DOOR-AC10-a-r6-5074.md:109` and `DOOR-AC10-b-r6-5075.md:90`.
  - The maker's round-6 report carries the run, `M-AC10-5021-round6-report.md:94` (header line, 17 tests, `OK`), but not the split (see A2).
  - The witness's own labels are at `:560–572`.
- **The named exclusions.**
  - "SEALED — PENDING" is at the witness's `:13`.
  - The notice-level rail (`claim_for_send` leaves the item `claimed`; `proceed_to_wire` leaves it `executed` and the notice `approved`) is at `:101–108`.
  - The `ponytail:` lines in `send.py` are at `:1888–1897` (one lookup per row per beat, no cap and no timeout, latent; `accepted_at` stamped late) and `:1967–1972` (a `refused_other` row is said, never closed, so no task opens).
- **Anchor 110.**
  - `git -C <H> show 659efeedd:exchange/CHECKER_CHANGES.md | sed -n 756p` reads "  - The AC-10 unit, landing after, re-keys. Door 5086's A1: it renumbers to 0130, adds key `"0130"` and moves the anchor to 108." That line is in entry `## 32 (provisional)` (HARDENER-1, `:727`), so "Main's HARDENER-1 entry had expected 108" is true.
  - Main's literal is 107 (`test_migrations.py:1762` at `659efeedd`).
  - 0130 has three non-comment `ENABLE ALWAYS TRIGGER` lines (`:315`, `:362`, `:367`), and 107 + 3 = 110.
  - The tip's own literal is 110 (`:1858`), and the tip lacks 0129, so "the branch alone fails `test_migrations`" is true.
- **Entry 33.** The branch register's dated line (diff `:14`) reads "*Numbered **33** at landing (2026-10-13, the hand's assignment; round 7) …*". Main's last entry heading is `## 32 (provisional)` at `:727`.
- **Every door account, copied from the door's own text** (`sed -n`):
  - **Round 1:** `DOOR-AC10-a-5074.md:5` opens "**Verdict: REFUSED, on one blocking finding.**". Its `:137` B1 is the message's sentence. Door 5075's round 1 ends `SAFE`.
  - **Round 2:** `DOOR-AC10-b-r2-5075.md:134` B1 is the message's two sentences, verbatim.
  - **Rounds 3–5:** every report ends `SAFE`, and the tips match (`09c46cbf5`, `e4717859e`, `b53f41209`, `f2ae64dbd`, `b999170f4`).
  - **Round 6:** both reports' `:5` read "**Verdict: SAFE.**". Their "**None.**" lines are at 5074 `:128` and 5075 `:114`. 5075's `:130` carries "— NO" twice, once per journey.
  - **Round 7:** `DOOR-AC10-a-r7-5074.md:5` is "**Verdict: REFUSED, on one blocking finding, in the landing package; the branch delta is clean.**" and `:171` is "**B1. The landing window's origin check is not the hand's decision, and as built it admits a non-GitHub remote.**". 5075's round 7 has `:5` "**Verdict: SAFE.**", `:97` "**None.**" and `:120` "— NO".
  - **Round 8:** `DOOR-AC10-a-r8-5074.md:5` is "**Verdict: SAFE.**" and `DOOR-AC10-b-r8b-5075.md:7` is "**Verdict: SAFE, and I sign `dd03c699c`.**". All quotes are verbatim.
- **The carried-records paragraph.**
  - `CARRY_FIXED` holds 8 records (`:47–54`). With `DOOR_5074_R8`, `MAKER_R9` and two READMEs that makes 12, and `:220` refuses any other count.
  - The message lists 7 door-side files (6 reports + README) and 5 maker-side files (4 reports + README).
  - "19 branch-side paths, these twelve, fix_plan.md and session/HANDOFF_LOG.md" matches `:221–223` and `:300–301`.
- **The basis line.** Every cited line's opening:
  - At `659efeedd`: `RULINGS_2026-10-11.md:33` opens "**Ruling 242 — Act 3's floors' lists: as the ratified floors stand, all sixteen (item 5).**"; `RULINGS_2026-09-12.md:262` opens "## 13. THE AUTHORITY THAT REPLACES IT — RULED: A DECLARED BASIS PLUS A CHECKER"; `STANDING_AUTHORITY.md:143` and `:158` open rules 36 and 38.
  - In `<H>`, the 10-13 file's sha256 is `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`. `:7` opens "**259 — The ten standing authorities, granted.**", `:21` opens "**265 — Item 42, and the delegation it settles.**" and `:51` opens "**276 — Ruling 265's reach.**".
  - Ruling 276 records his selection of the general-delegation option over the landings the hand judges ordinary, so "his general delegation of 2026-10-13, rulings 265 and 276" is a fair account.
  - The file is not on main at `659efeedd` (`fatal: path … exists on disk, but not in '659efeedd'`). The window refuses unless it is on main at the pinned bytes (`:131`), and RULINGS-1 is #329, open.
  - The body's law list is also checked at `659efeedd`. Rulings 200 (`09-30:468`), 71 (`09-24:390`), 131 (`09-30:69`), 147 (`09-30:174`), 72 (`09-24:425`), 64 (`09-24:78`), 89 (`09-24:989`), 123 (`09-30:15`) and 235 (`10-11:5`) each open as the message describes. Every ruling the message names carries its line.
- **Rule 36.** The trailer cites only 242, 265, 276 and 13. Ruling 259 (class 7) appears only for the number: in the body, and in the entry's Basis paragraph as "the number 0130 is the hand's under ruling 259, class 7". Its file must be on main at the base (`:131`).
- **Ruling 241.** I listed every double-quoted span in the five texts: 24 in the message, 3 in the banner, 0 in the entry, 5 and 0 in the READMEs. Each is the witness, 0130, the floor row, a door, the register's "+N/−0", or test output. None is his words. The basis's paraphrases are unquoted.
- **Trailers.** `git interpret-trailers --parse` gives `Landing-Basis`, `Claude-Session` and `Co-Authored-By`. The last blank line is 70 of 73, so the trailers are contiguous.
- **check_landing.** `PYTHONDONTWRITEBYTECODE=1 python3 -P <H>/evals/check_landing.py --message <S>/5120/msg-659.txt` exits `0`. It prints the basis opening "founder 2026-10-11 · ruling 242 (exchange/RULINGS_2026-10-11.md:33 — …".
- **Person-data.** The message gives `['email']` with one "@", the trailer's, and `[]` once that address is set aside.

**3. The banner, wrapped by the window's own rule with my report path as the fill.** I filled `__BANNER_DOOR__` with `exchange/session-2026-10-11-claude/floors/DOOR-AC10-banner-5120.md` and `__DOOR_5074_R8__` with the carried path.
- 65 lines, the longest 78, `bad []`, 0 "@".
- 4,780 bytes with the blank line, sha256 `b5b1ae439bda830f06839196601bb0137e58c2e4d5c5892245428b40c0ceaca4`. The fill appears once.
- Only line 1 opens with `**`, which is the bold head and not a list marker.
- Every sentence holds against the bytes above at base `659efeedd` (+#329). The doors' sentence holds, including "in round eight both doors signed `dd03c699c`": 5074's round 8 read `436acf0de..dd03c699c` and ends SAFE, and 5075's 8b `:7` signs it by name.
- **But three sentences are false at the base the hand will fill (B1).**

**4. The entry.**
- 6 newlines, 0 "@", person-data `[]`, no placeholder.
- It reads "both signed round 8 at `dd03c699c`".
- The counts (37, 19, +2819 −43, 1,000 = 400/301/151/148, 33, 110) are as in item 2. Entry 33 falls under B1.

**5. The READMEs** (#327's shape, compared with `git show 659efeedd:evidence/doors/hardener-1-2026-10-12/README.md`).
- **The rows.** Each row's sha256/16 and last line equal `<F>`: r6 a `e03722c6b1e70824` SAFE; r6 b `efd9a258b901d098` SAFE; r7 a `d066b7315084c08c` REFUSED; r7 b `60a4d556322226e4` SAFE; r8 a `96e8dbdbb10e6a8c` SAFE; r8b `4f113008e4b714b3` SAFE; M6 `d20dec9e05588f01`, M7 `a59862d2b5842e07`, M8 `af462546aa077192`, M9 `93fe5a8d20537086`.
- **The 8b paragraph.**
  - The original's full sha256 is `7df9dcfc3189b435a7642d2f3346ceb57cdaa9c21f3a419420c553444e680e5a`.
  - A line diff of original against 8b differs only at the head (original line 1 against 8b lines 1–3) and at original lines 24, 30 and 36 (8b 26, 32, 38).
  - The verdict line, the RULING 123 line and the last line `SAFE` are equal.
  - The original has email-shaped strings at lines 30 and 36, and 8b has none. 8b's line 3 is door 5075's own dated note.
- **The quotes.** Door 5075's round-6 sentence equals `DOOR-AC10-b-r6-5075.md:130`'s tail.
- **The person-data lines.**
  - The guard gives `[]` for r6 a/b, r7 a, r8 a, r8b, M6, M8 and M9.
  - For r7 b and M7 it gives `['email']`, from the one trailer address (count 1), and `[]` with it set aside. Both READMEs say exactly this.
  - Both READMEs give `[]` raw. The doors README's one "@" is inside the escaped origin regex.

**6. The window, read whole** (`aff88f6a…`, 309 lines), with the resolver.
- **Refusals listed in rounds 9–11, each present:**
  - origin anchored: a real run refuses (`:103`), a dry run prints (`:101`);
  - push URLs: `git remote get-url --push --all origin` against the same regex, refuse or print (`:107–113`);
  - `BANNER_DOOR` and `DOOR_5074_R8` end SAFE (`:62–66`);
  - pins and last lines in `CARRY_FIXED` (`:72–75`), with r8b at `4f113008…` (`:51`);
  - basename collisions, including r8b (`:70–71`);
  - the message's pin through the fill mapping (`:84–93`);
  - the 0129 and no-`## 33` checks (`:126–128`);
  - the rulings pin and the 17 cites (`:131–157`).
- **Reachable under `set -euo pipefail`.**
  - Every test is either an `if`, a `[ … ] || { …; exit 1; }`, a `! cmd || …` or a `cmd && { …; exit 1; }`, whose failures `set -e` exempts.
  - Command substitutions are read whole before `grep`, and the remote reads fail closed to an empty compare (`:114`, `:117`).
- **The merge and the resolver.**
  - The merge is `--no-commit` and must exit 1 (`:168–169`), with exactly the three files conflicted (`:170`) and the 1/1/4 hunk shape (`:171–173`).
  - The resolver's hunk 4 refuses unless the dropped text equals the three-line `107` head (`resolve_5021.py:42–47`), and refuses a non-comment kept line above it (`:48–49`).
  - The anchor check requires the literal to equal the measured count, using the tree's own `strip_comments` (`:244–245`).
  - Then `merge --quit` (`:178–179`).
- **The carry.** The window copies, fills the READMEs (each placeholder exactly once, nothing left, `:184–196`) and runs `cmp` on every copy (`:197–198`). It then requires exactly 12 records (`:220`) and a staged set equal to the branch-side paths plus the 12 (`:221–223`, so 19 + 12). It runs the tree's person-data guard net of the one trailer address, and requires raw `[]` for the READMEs (`:256–264`).
- **The banner and the entry.** The banner is insertion-only (`:285–286`) and the entry append-only (`:288–292`). The read-back requires 0 removed lines (`:299`) and a residue of the staged files plus two `M` (`:300–301`).
- **`DRY_RUN=1`.**
  - Every write goes to a temporary `--shared` clone under `<L>` (`:160–162`), deleted by trap.
  - `MERGE_OUT` sits beside that clone (`:167`).
  - The run exits at `:307` before READY.
  - I found no write to `<clone>`.
- **`<L>/dryrun11/dry-run-b-0c39ea2ea.txt`** (133 lines) prints exactly the code's lines, in order:
  - `:101` and `:110` (both "would REFUSE", local stand-in), `:156` "17 cited lines", the resolver's hunk lines and `anchor: … 107,`;
  - `archmap`, 16 "= tip's blob", `:234` (246 lines, 58,751 bytes), `:246` (110 over 130 migrations), `:255`;
  - twelve `carried:` lines whose sha16 equal `<F>` and the filled READMEs (`41e6676892cd98a2`, `e92bd5331ed9f192`), and `:265` "31 paths = 19 + 12";
  - `:294–295`, then `:298` "+66 -0 / +6 -0", `:302` "33 lines", `:304`, the `-U0` diff (65 `+> ` lines) and `:306`.
- **The controls in `dryrun11/`** print the `:65`, `:112` and `:112` refusals verbatim.

**7. Rule 38.**
- The basis rests on the two round-8 reports. Both are carried (r8 a by input, r8b fixed), as are rounds 6–7 and maker rounds 6–9.
- `FLOOR-ENUMERATIONS.md` appears once in the five texts (`grep -c`: message 1, others 0), and only as provenance in an advisory line ("that file's landing is the founder's"). That is door 5074's own reading at `DOOR-AC10-a-r7-5074.md:159–167`. The register line it cites says the hand docketed the file, and `<H>`'s `cf8e4069a` reads "FLOOR-ENUMERATIONS.md added to the founder's next batch".
- The citations that cannot be retrieved are under A3.

## BLOCKING

**B1. As cut, the package cannot land in the order the brief and the hand's record name, after MB-1. On that base three of its facts are false, and the window refuses there only by accident, after it has merged, resolved, carried and staged in the real landing clone.**

- **The order.**
  - The brief says "landing after MB-1 … on the main of its turn".
  - `M-AC10-5021-round11-report.md:240` says "main's 9-hex sha once MB-1 (and #328) have landed".
  - `exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1651` gives the queue "RULINGS-1 → R-1 → MB-1 → AC-10 → …", and `:1709` says the hand "fills `EXPECT_BASE` … with main after MB-1".
- **What MB-1 changes that AC-10 also changes.**
  - MB-1's branch `claude/mb1-recut-5080` is at `db89321a7` (merge-base with `659efeedd`: `a2eed0dfb`). It changes `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` and `tools/stranger_sources.json` (`git diff --name-only a2eed0dfb db89321a7`, filtered to AC-10's paths, printed those three).
  - In `stranger_sources.json`, MB-1 moves journey 1's digest (line 17, `65c7ab56…` to `3daaecf5…`). AC-10 moves journeys 3 and 4 (lines 19–20), and AC-10's tip keeps journey 1 at `65c7ab56…`.
  - MB-1's landing carries that file at its tip's blob. `git show db89321a7:tools/stranger_sources.json | shasum` gives `017b8655f8e225c7`, the sha16 its package names (`M-MB1-LAND-5092-report.md:85`).
  - MB-1's landing message (`<S>/mb1-land/land-msg-mb1.round8.txt`) states that its register entries "32a–32e read as 33a–33e after HARDENER-1's 32".
- **What breaks on main after MB-1:**
  - (a) The message's line 5 says "Three files changed on both sides since a2eed0dfb", but there are four. Its "Every other branch-side file carries the tip's blob" would revert MB-1's journey-1 re-binding.
  - (b) "The register entry is 33, because HARDENER-1 holds 0129 and 32 on main" (the banner), "the hand numbers 33" (message line 18) and "numbered 33 (HARDENER-1 holds 32)" (the entry) would all make 33 a second unit's number beside MB-1's 33a–33e.
  - (c) The window's entry guard does not see it: `:128` matches `^## 33[ (]`, and MB-1's headings stay `## 32a…`.
  - (d) The window still fails closed, but late. Lines 17 and 19–20 are separated by unchanged line 18, so git merges the file cleanly (I reasoned this and did not run it). The refusal is then `:213` ("tools/stranger_sources.json on disk is not the tip's blob"), or earlier at `:170`/`:172` if the map's conflict shape moves. On a real run that comes after `:168–:199` have written into `<clone>`, which must then be discarded.
- **Why a banner door refuses this.** §4.8: the banner door checks every count against its evidence before the tree is touched. "33" and "three files" are true at `659efeedd` (+#329) and false at the base the hand will fill.
- **Doors 5074 and 5075 are not at fault.** They measured the merge at `659efeedd` and at #328. 5075's round-7 `:61` names MB-1 only in case MB-1 adds a migration.
- **Nothing unsafe can land.** The window refuses.
- **The cure is the hand's to choose; I commission nothing.**
  - (1) **Land AC-10 before MB-1.** Every byte here then holds, and the mirror of this finding falls on MB-1's package: its "33a–33e after HARDENER-1's 32" and its `stranger_sources.json`.
  - (2) **A sixth cut for main after MB-1.** The entry renumbered, `stranger_sources.json` resolved with both sides' lines (a merged binding door 5075 has not read), the map's shape re-measured, and the texts and pins re-cut and re-doored.
- This is this banner's first refusal (§4.8b).

## Advisory

- **A1. The `Claude-Session:` trailer names the earlier harness session.**
  - Message line 72 names session `01Chhd87…`.
  - The hand's commits in `<H>` since `9e9ec9cfd` (20:56:55 IST) carry `01YU286…`, as does my own attribution instruction. The last 60 commits split 30/30, with the switch between `f648babf0` (19:43:46) and `9e9ec9cfd`.
  - Precedent: RULINGS-1's round 13 moved its trailer to the current session (`DOOR-RULINGS1-banner-r5-5115.md:154`), and door 5106 recorded the same class on #327 as its A1 (`DOOR-R2-records-327-5106.md:132`).
  - It has no gate effect, because `check_landing` reads the trailer by its shape. Changing it moves `PIN_MSG`.
- **A2. The maker's share of the floor table rests on a carried claim, and the "rounds five" share rests on reports that are not carried.**
  - Message line 65 says "by door 5074 and by maker 5021, each … 400 driven once, …". The maker's round-6 report records only the header line and `OK` (`:94`). The split for that run is the maker's round-7 claim (`M-AC10-5021-round7-report.md:77`). Its earlier splits are rounds 3 and 4 (`M3:83`, `M4:61`), which are not carried.
  - The banner says "in each door's runs of rounds five and six"; the round-5 reports (`5074 r5:133`, `5075 r5:106`) are not carried.
  - The figures themselves are established by both carried round-6 door reports (`5074 r6:109`, `5075 r6:90`).
- **A3. Under rule 38's principle, the texts cite reports a reader cannot retrieve at the commit.**
  - These are the door reports of rounds 1–5 (the two refusal headings and the rounds 3–5 verdicts), this banner door's report and door 5075's original round 8. Each is disclosed as "not on main".
  - The basis rests on carried reports only.
  - Precedent: #327 carried its code doors only and does not name its banner door. RULINGS-1 carried its banner door's reports, because that door was its basis's signer.
  - One line saying where these become retrievable (the next records landing) would close it.
- **A4. `DOOR_5074_R8` and `MAKER_R9` are run-time inputs with no sha pin.**
  - They exist now: `96e8dbdbb10e6a8c…` and `93fe5a8d20537086…`.
  - The window checks existence, SAFE (door only), the path shape and `cmp` at copy. It fills the README sha16 from whatever file is present.
  - The filled doors README this door read (`41e66768…`) is not compared at run time.
  - Pinning both as `CARRY_FIXED` does would bind the carried bytes to the bytes the doors read.
- **A5. All four carried maker reports carry the machine account's name.**
  - The class is an account name in a path: a home-directory path at `M-AC10-5021-round6-report.md:3` and `M-AC10-5021-round7-report.md:3`, and the scratchpad's encoded path at `M6:62`, `M7:7`, `M8:7` and `M9:7`. No door report carries it.
  - The guard gives `[]` for it. The class exists on main already: 288 files under `evidence/` at `659efeedd` (`git grep -c -i`, walls excluded, count only).
  - The hand carried one as is under RULINGS-1's A2. The makers README is silent on it.
- **A6. One disposition word in the message is broader than the door's text.**
  - Message line 55 says "its A-r6-3 and A-r6-4 are not this unit's to cure".
  - A-r6-4 is HARDENER-1's (`DOOR-AC10-a-r6-5074.md:142`).
  - A-r6-3 is about this unit's own files, which "is legal. It is uneven practice." (`:137–141`). "Left as named" is the door's framing.

## Could not verify

- **The merge on main after MB-1.** I did not run it (no window run, and no writes in `<H>`). B1(d)'s exact refusal line is reasoned from the window's lines `:170–:172` and `:206–215` and from the two files' line numbers.
- **MB-1's final bytes at its landing.** I read its branch `db89321a7` and its round-8 message in `<S>/mb1-land/`. A later MB-1 cut could differ.
- **The real run.** It needs a clone whose fetch and push URLs are GitHub's. The maker's stand-in controls are local, and I did not repeat them.
- **The gate, CI, the records door and the merge.** These are out of my lane.
- **Whether the landing happens on 2026-10-13 IST, the date in the banner's head and the entry.** #327 landed on 2026-10-13 with a banner dated 2026-10-12, so the date is the record's date, not the merge's.
- **This report as the hand saves it.** I checked my text before handing it back: no email-shaped string, no home-directory path, no account name. The window does not run the person-data guard over the banner door's report.

REFUSED
