*Saved by the orchestrator from door 4741 (re-check of EM-1 v2's Errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 3 of 3 in that transcript.*

# DOOR 4741 — DELTA RE-CHECK of EM-1 v2's Errata 1 at r17 `d3c31be4`

## Basis
- **Who I am.** I am door 4741, Claude Opus 5.5. My definition pins extra-high effort, which I cannot observe. I refused v2 on B1. I made none of the Errata, nor its probe or after-text, and I spawned no agents.
- **Tip.** I judged at `d3c31be4c45adb9e415cb00cef0437f7988480dd`, in my own detached worktree `<S>/4741/wt3`, now removed.
- **Read whole:**
  - `PLAN-V2-ERRATA-1.md` (198 lines);
  - `<S>/4728/e1_pii.py` and `<S>/4728/j1_after.txt` (21 lines, sha256 `2add8394…37ab`);
  - PR-189 (3) and PR-187 (10);
  - PII-1's plan §1, §4 and §8;
  - EM-2's plan, for its fixtures and journey-1 sentence.
- **Ran:** my own `e1_door.py`, with no database and no container:
  - the route belt's guard at the tip, then with PII-1's §1 cure applied in memory, over eight probes assembled at run time (no value printed);
  - journey 1's before-block, with the Errata's after-text applied in memory.
- **Clock** (`date`): started 22:46:28 IST; worktree removed 22:49:41 IST.

## Findings (numbered as the charges)

**(1) B1 — cured.**
- **The ceiling is stated truly.** Measured today: `+1` followed by ten digits written together gives `kinds=[]` and the belt passes. With PII-1's cure in memory (its §1 pattern `|\+\d{8,15}(?!\d)` plus the anchored `ALLOWED_PHONE`, byte-equal to what `e1_pii.py` patches) it gives `['phone']` and a 422. The same holds with the number glued to a word.
- **The fiction forms still pass**, both with and without PII-1: the short form `+1`+555-01xx, and `+1`+area code+555-01xx written together. R1 passes too.
- **W-15 as reworded** states what is refused plus a normative "must never be sealed", after `PersonDataInNotice`. Formatted with the measured kinds, it contains no digits of the probe (`sentence-echoes-digits=False`).
- **I4b is assembled at run time** (`"".join(("+1","212","555","4242"))`), with no literal in source.
- **The three predicted outcomes hold:**
  - before the build: 404, so ASSERTION `404 != 422` (my v2 leg table measured every attempt at this tip answering 404);
  - after the build without PII-1: the belt passes, so red by the ceiling, which is disclosed;
  - on the PII-1 base: 422, green.
- **The rule is written:** "EM-1 lands only on a `main` that carries PII-1" (E1), with the same sentence added to §9. The route belt stays the single call to the guard, as PR-189 (3) requires.
- **One ceiling is left unsaid** (A3).

**(2) A1 — journey 1's exact bytes: cured, with one exception.**
- **Before-block.** Lines :92-101, sha256 `5fedc11a18e7a7124de5f28187e6da1eb34643f84c26b38de164aeff6ce775fb` — equal to the Errata's.
- **After-text applied:**
  - `AST equal with docstrings neutralised: True`;
  - `assert* calls 96 -> 96`;
  - only the module docstring changes;
  - 21 lines, with a final newline;
  - the longest line is 78, inside the surrounding bullets' 77–80 (the file's 188 is a table row);
  - all 4 struck spans are verbatim in the before-block, with whitespace normalized.
- **Every false clause is covered:** the SMS deflection seal as the missing half; "only the web surface's render…"; "reaches no terminal by any lawful path"; "anyone could advance an SMS card"; and the map dated as true when it was written.
- **The new words are true after the build.** A render or a named human's recorded attempt on a texted card moves the overlay. A texted tripwire card reaches a terminal only through that attempt and the handoff. PR-79 is 2026-09-29 (commit `83476e3d`).
- **But something still true is struck** (A1). The fourth strike also strikes "Not a lawful path, and not driven here: the render route is session-less and keyed by `report_id` alone, which the open queue serves". All of that is still true: the route has no session; `GET /api/console/queue` is open (test_console_route_guard.py:105) and serves `report_id`.

**(3) A2–A5, answered by E3–E5.**
- **E3 — cured.** The new marks read `DRAFT — not seated (SR-5; ruling 126)` with no ⚑. The dated lines under the ⚑ header carry none. The 24 existing ⚑ lines stay byte-identical.
- **E4 — cured, and true of the bytes.**
  - The Ledger's two reads (console_api.py:905 and :943) and the export (:1506) show `report.received`'s `actor_ref`; Ledger.tsx:198 renders it. The holds panel shows no number.
  - The desk is simulated only on the fictional campus (the `fake_auto` fake; `_fictional` refuses other campuses).
  - Nothing of the founder's is resolved.
- **E5 — cured.** S-2's own plan must count the fixtures that stage a card id no card row holds; the pin estimates stay estimates.

**(4) E6's order is consistent with both plans.**
- **EM-2 → PII-1 → EM-1.** PII-1 says it can go before or after r17 and must land before any unit adding E.164 fixtures.
- **EM-2's fixtures pass the cured guard.** EM-2 uses `+15550151…+15550157`, which PII-1's anchored rule admits. EM-1's own literal fixtures are of the same form.
- **No shared files.** PII-1's files do not overlap EM-1's; EM-1 imports `non_fictional_pii` unchanged.
- **Journey 1's order.** EM-2 re-binds journey 1 first (PR-187 (1)); EM-1's commit E checks the before-block digest on the `main` of its day.
- **The shard partition** is re-derived after PII-1 adds its module.

## BLOCKING
**None.**

## Advisory
- **A1. Narrow journey 1's fourth strike to its one false clause.**
  - Leave "Not a lawful path, and not driven here: the render route is session-less and keyed by `report_id` alone, which the open queue serves," unstruck. Strike only "so anyone could advance an SMS card by it and seal a false `surface: member_web` deflection.", and let the dated PR-79 sentence stand beside it.
  - As written, the strike marks true facts as superseded; "~~Not a lawful path~~" could be read as "now lawful".
  - The third strike likewise drops "named here, not asserted", which is still true. That loses words but claims nothing false.
  - The re-binding door judges the final bytes. Re-run the same four checks: the docstring-neutralized syntax tree, 96 → 96, the widths, and the spans.
- **A2. I4 and I4b cannot assert "nothing was staged for card (a)".**
  - I1 has already staged one attempt for (a) before I4 runs, so a literal count of zero is red forever once built.
  - Assert instead that (a)'s count of staged `redirect.contact_attempted` rows is unchanged by the refused call (v1's wording).
- **A3. State PII-1's own remaining blind spots.**
  - Even with PII-1 the guard does not see an eleven-digit run starting 1 with no `+`, or the `00` prefix. Measured with the cure in memory: both `kinds=[]`, the belt passes. PII-1's NOT CHECKED sentence names both.
  - Add one clause to E1's ceiling paragraph so that it does not read as complete after PII-1.

## Could not verify
- PII-1's landed `pii.py`: I measured its planned pattern in memory only.
- EM-1's route: it is not built, so the post-build outcomes are by the measured guard plus the measured route-absent 404.
- EM-2's final bytes of journey 1; vitest; the production database role; my own effort setting.

## Closure
- **Container.** I used none in this pass (`docker ps -a --filter name=spine-intake-test-pg-4741 -q | wc -l` → 0). I touched no other container.
- **Worktree.** `wt3` is removed (exit 0; 0 entries under `scratchpad/4741`). Its status was clean (`--porcelain --ignored` → 0 lines).
- **What I wrote.** Only `<S>/4741/e1_door.py`.
- **Processes.** No process of mine remains.
- **The harness refused nothing.**

SAFE
