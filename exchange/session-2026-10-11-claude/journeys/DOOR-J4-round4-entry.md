*Saved verbatim by the orchestrating hand from worker 4952's SubagentHandback message (round 4; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:16 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 4952, round 4: CHECKER_CHANGES entry 32 on `e1580479`: SAFE.** Every line I could check matches the bytes and my reports d1–d3. I found three wording faults, none blocking; the corrected lines are at the end.

The worktree showed 0 porcelain lines before and after, and HEAD is `e1580479…`. The commit adds only `exchange/CHECKER_CHANGES.md` (+30/−0) and no code. No database was used; containers for 4952: `0`. Scratch is deleted.

**Checked true:**
- **The module.** It is new (`A` in name-status), 348 lines, with 52 `assert*` calls. No test module that exists on main changed.
- **The two changed expected values.** #2's change matches the source bytes (d2:30–31). #3's 422 → 409 change matches d3:22.
- **The map.** `ARCHITECTURE_MAP.md` is +2/−1 across `a2eed0dfb..f60cb870`, and archmap is byte-equal (d3:27).
- **Product, including the escalation predicate.** Every product claim matches d1:8–19, d1:30–33, d2:8–13 and d3:8.
- **Canon.** `ARCHITECTURE.md:288–289` holds the quoted sentence.
- **My verdicts as quoted.** d1:54 contains "The sweep reported `routed_tasks: 1`", "The same drive on main escalates both" and "the widening ruling 74 refused". d1:74 is REFUSED. d2:39–40 and d3:30–31 are "**None.**", and d2:54 and d3:42 are SAFE. d1:36–38, d2:16, d2:20 and d2:29 are also quoted correctly.
- **The maker's own report lines** cited as r1:23/34/36, r2:28–31/43 and r3:13/20–21/29 match.
- **The ceilings.** The six fixture lines, the `u2i-graph/v1` seeding at lines 195–205, and the container leak (d2:46, d3:35) match. Ruling 245 (i) is at `RULINGS_2026-10-11.md:45` ("Keep the refusal; canon gains a pointer"), the owed canon sentence is at :47, and ruling 235 is at :5–7.
- **"No bypass door on record"** was true when the entry was written.
- **The revert, newest first.** Simulated with `git merge-tree` in a scratch clone, reverting #3, then #2, then #1 applies cleanly at each step (exit 0) and returns to main plus this entry alone.

## Verdict on the entry
Three corrections, none blocking:
1. **The 409 assertion is not quoted from the source.** The entry shows `ast.unparse`'s form, `['detail']` on one line. The source at lines 260–261 reads `self.assertEqual((nowhere.status_code, nowhere.json()["detail"]),` / `(409, UNKNOWN_DESK))`.
   Correct to: "…changed `(422, UNKNOWN_DESK))` to `(409, UNKNOWN_DESK))` in `test_route_override.py:260–261` (d3:22)".
2. **"Reverting #2 alone restores B1" is wrong as a procedure.** Reverting #2 alone over the tip conflicts in `console_api.py`, `route/apply.py` and `test_route_override.py` (merge-tree exit 1).
   Correct to: "Reverting #2 alone does not apply over #3. B1 is the one line `AND s.payload ? 'ack_deadline'` in `escalation.py`: removing it alone restores the defect (d2:16)".
3. **The verifier's GREEN is quoted from #1 but sits under "Modules at #3".**
   Correct to: "…(driven on #1, d1:23; the module's verifier leg ran green again at #3, d3:26)".

SAFE
