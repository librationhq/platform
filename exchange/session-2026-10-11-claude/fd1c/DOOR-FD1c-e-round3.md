*Saved verbatim by the orchestrating hand from worker 4941's third SubagentHandback message, round 3 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:50 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4941, round 3: `217e84054` (two commits over `80ed230a3`)

**Verdict: SAFE.** The receipt sentence and the commit-time cure work in every case I drove, and every module named is green. One thing for you to decide before landing: the module's legacy-intake test passes with exactly one report to spare (A1). The rename that made the module green is not a durable fix.

**Tree:** HEAD `217e84054d0514811bfbedde067aee60ca9d7c05`, `0` porcelain lines before and after. Numstat 5/5, 2/1, 7/3, 79/1, as the brief says.

**Method:** a probe of my own on a `git archive` copy of the tip, with `PYTHONPATH` set as in earlier rounds.

## 1. The 503 lead now carries the receipt sentence
The rendered lead (`member_front_door.py:54`): "Your draft could not be sent from that page, and a new form cannot open right now. If you already have a receipt for it, it was received. Otherwise your words are below, unsent: copy them somewhere safe and send them later from the report page."

| case | result |
|---|---|
| cap closed, lost cookie on COMMITTED | `status=503 closed_lead=True received=True readonly=3 delta=0` |
| stopped authority, COMMITTED own-cookie resend | `503 closed_lead=True received=True readonly=3 delta=0` |
| database fault, COMMITTED own-cookie resend | `503 closed_lead=True received=True readonly=3 delta=0` |

None of the three is told anything false any more.

## 2. An error at the COMMIT itself
- **Red on `80ed230a3`** (the tip's test file laid over that code): `Ran 2 tests` / `FAILED (failures=3)`.
  - Commit-time witness `(landed=True)`: `Lists differ: ['The ramp at the east entrance of Loop Ha[105 chars], ''] != []`
  - Commit-time witness `(landed=False)`: the same, `[106 chars]`.
  - The other new witness: `'If you already have a receipt for it, it was received.' not found`.
- **The maker's sabotage** (`committing or` removed): the same two `Lists differ` failures, `FAILED (failures=2)`. The file was restored afterwards and printed `restored-identical: True`.
- **Green:** the two whole-module runs in item 5.
- **The window.** `committing = True` (`web_attempts.py:652`) is set after the last write. Only the `cursor`, `transaction`, `ExitStack` and `lease` exits follow it, and none of those raises `Unavailable`. The check is at `:659`. I drove both edges:
  - **An error between the last write and the flag** (sqlstate 23514): `503 closed_lead=True received=True readonly=3 delta=0 row=ISSUED`. The transaction rolled back, so "unsent" is true.
  - **The COMMIT landed and the fresh read then failed:** `503 … unsent=False readonly=0 delta=1 row=COMMITTED`, title `['Receipt cannot be confirmed']`. That is honest.

## 3. Test order
- **Whole module, default order:** `Ran 25 tests in 58.543s` / `OK`, then `Ran 25 tests in 56.630s` / `OK`.
- **Methods in reverse order:** `Ran 25 tests in 58.207s` / `OK`.
- **`-k` subset:** `Ran 12 tests` / `OK`.
- **Headroom, measured.** Just before the legacy test there were `window before legacy test: 19 of cap 20`.
- **The legacy test is the fragile one.** Its premise is that a stopped web authority does not block legacy intake. Yet it asserts `admitted` without controlling the damper's shared 60-second window, while every other report-landing test raises the limit for itself.
  - Run alone after 20 landed reports, it fails: `Tuples differ: (200, 'queued') != (200, 'admitted')`.
  - With its body wrapped in `self._admitting()`: `Ran 1 test` / `OK`.

## 4. AST comparison of the test module
- **What I counted:** methods of `NativeFrontDoor`, compared with `ast.dump`; and assertions as every `self.assert*(…)` call, compared as a multiset of source text.
- **Base:** `31` methods, `0` changed, and the `Page` class is identical.
- **Assertions:** `204 -> 221` from round 2. Removed `0`, added `17`.
- **Round-2 methods changed:** `[]`. Tests: `23 → 25`.

## 5. Modules on the tip
| run | result |
|---|---|
| test_fd1c_native_gate | `Ran 25 tests` / `OK`, twice |
| test_journey_1_member_reports | `Ran 1 test in 21.009s` / `OK`; sha256 `fb3aea824dd8ecfc…` |
| test_api | `Ran 23 tests in 37.907s` / `OK` |
| test_health_seam | `Ran 31 tests in 17.428s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 36.685s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 20.404s` / `OK` |
| archmap `--check` | `byte-equal to regeneration` |

## BLOCKING
**None.**

## Advisory
- **A1. The rename leaves one report of headroom.** It is order-dependent and depends on timing.
  - Any future report-landing test whose name sorts before `test_web_…`, or a faster machine, turns the module red.
  - **Cure, which I recommend:** the base test raises the limit for itself by wrapping its body in `with self._admitting():`, as shown in item 3. Then drop the renames' `ponytail:` comment (`:905`).
  - This edits a base test, so it is a checker change and needs its ruling-64 register entry.
- **A2. When the COMMIT definitively failed, the person's words are dropped.**
  - Once the fresh read shows the attempt still ISSUED (it locks the row with `FOR UPDATE`), "unsent" is known to be true. Yet the witness pins `readonly == []` for that case.
  - **Cure:** in the `CommitUnconfirmed` handler, when the fresh read proves ISSUED and the request is a same-Origin page request, answer `unavailable(RESCUE_CLOSED + readonly_words(values))`. This is low priority.

## Could not verify
- Behaviour under Python 3.12.
- Headroom on the CI machine.
- End state: container count for 4941 `0`, scratch deleted (`0`), tree `0` lines (12:49 IST).

SAFE
