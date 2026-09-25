# DOOR 4480 — W-1, the console's refusal readers

- **Door:** worker 4480, Claude Opus 5.5. Independent checker. I built none of this unit and spawned no agents. This report is the only file I wrote outside my own scratch directory.
- **Unit:** branch `claude/w1-refusal-readers-4476`
- **Tip:** `6f0b39a6f82a5bd5a22b70c52f4f0e805de67c8c`, one commit over `3f0d8c1ca07f4fe443ca968bfa40658b3d9f413c`. The merge-base with `origin/main` is `3f0d8c1c`.
- **Maker worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/w1-4476`. It is at the tip and clean (`git status --porcelain` has 0 lines), both before and after this door. I wrote nothing there.
- **origin/main after fetch:** `8a6815b90922aa7e02735be76e6601055da89033`. It is three commits past the base: `d4f8ecca` (records), `58181190` (U11g: protect and console API) and `8a6815b9` (evidence).
  - `git diff --name-only 3f0d8c1c origin/main | grep -c '^web/'` → `0`.
  - Confirmed: main's movement touches no `web/` file. It touches `packages/spine/{api,notify,store,tests}`, `exchange/` and `evidence/`.
- **Where I ran things:** in a scratch worktree of the exact tip, whose web node_modules was an APFS clone (`cp -Rc`) of the maker's `web/node_modules`. I did not run them in the maker's worktree, so that it stayed write-free. The commit and the dependency bytes are identical. Both scratch worktrees were removed afterwards. `git worktree list | grep -c door4480` → `0`.

## Verdict

- **BLOCKING findings:** none.
- The unit does what it claims, exactly and only that.
  - The twelve readers now take the `post()` rule.
  - Every fallback sentence, comment, ⚑ line and A43/A44 marker line is byte-identical.
  - The witnesses are red before the fix (12) and green after it (24).
  - It cherry-picks cleanly onto current main, and it is green there.

---

## 1. Behaviour

### 1a. The rule at each of the twelve sites is the post() rule, and nothing else changed

- The post() helpers on main, unchanged by this unit:
  - `web/src/console/Dispatch.tsx:223-224`
  - `web/src/console/Holds.tsx:247-248`
- Each helper reads:

```
const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
throw new Error(detail || `${fallback} (${r.status})`)
```

- Each of the twelve sites gains the same expression over its own existing variable (`body` or `parsed`), directly under that site's `r.json()`. The throw's operand `body?.detail ||` / `parsed?.detail ||` becomes `detail ||`.
- The diff removes exactly 12 lines, all of them the old throws. It adds 12 rule lines and 12 new throws in source, plus 293 test lines. `git diff --numstat` total: `317 added, 12 removed`.

**Mechanical proof** (`scratchpad/door4480/reverse.py`, run over `git show` of both revisions):

- The script reverse-transforms the tip. It drops each new rule line (identified as the line directly under `const <var> = await r.json().catch(() => null)`) and restores `<var>?.detail ||` in the throw that follows.
- It requires the result to be byte-identical to main.
- It also extracts every string literal inside every `throw new Error(…)`, balanced and multi-line, on both sides, and compares the multisets per file.

```
  new rule console/CaseRoom.tsx:428 (var body)
  new rule console/CaseRoom.tsx:722 (var body)
  new rule console/CaseRoom.tsx:868 (var body)
console/CaseRoom.tsx: reverse(tip)==main byte-identical: True; throws main=3 tip=3; literal multiset identical: True (3 literals)
  new rule console/ConsoleShell.tsx:358 (var body)
console/ConsoleShell.tsx: reverse(tip)==main byte-identical: True; throws main=3 tip=3; literal multiset identical: True (1 literals)
  new rule console/Dispatch.tsx:732 (var parsed)
console/Dispatch.tsx: reverse(tip)==main byte-identical: True; throws main=3 tip=3; literal multiset identical: True (4 literals)
  new rule console/Escalations.tsx:181 (var body)
  new rule console/Escalations.tsx:415 (var body)
console/Escalations.tsx: reverse(tip)==main byte-identical: True; throws main=3 tip=3; literal multiset identical: True (4 literals)
  new rule console/Holds.tsx:578 (var parsed)
console/Holds.tsx: reverse(tip)==main byte-identical: True; throws main=3 tip=3; literal multiset identical: True (4 literals)
  new rule console/Ledger.tsx:203 (var body)
console/Ledger.tsx: reverse(tip)==main byte-identical: True; throws main=1 tip=1; literal multiset identical: True (1 literals)
  new rule console/Quarantine.tsx:192 (var body)
  new rule console/Quarantine.tsx:411 (var body)
console/Quarantine.tsx: reverse(tip)==main byte-identical: True; throws main=3 tip=3; literal multiset identical: True (4 literals)
  new rule console/Storm.tsx:212 (var body)
console/Storm.tsx: reverse(tip)==main byte-identical: True; throws main=1 tip=1; literal multiset identical: True (1 literals)
new rule lines: 12
ALL OK
```

- So nothing else in any of the eight files changed: no comment, no ⚑ line, no marker line, no sentence. Each rule line sits in the branch that is not ok, above the site's comment block. That keeps each A43/A44 marker line directly above its throw.
- The twelve throw lines are at the lines the brief names:
  - CaseRoom `:434` `the approval was refused`, `:729` `the refusal was refused`, `:870` `the read failed`
  - ConsoleShell `:362` `the switch was refused`
  - Dispatch `:734`
  - Escalations `:190` `the close was refused`, `:417`
  - Holds `:580`
  - Quarantine `:199` `the re-admission was refused`, `:413`
  - Ledger `:204`
  - Storm `:213`
  - Every read site's fallback is `the read failed (${r.status})`.

**Values the rule changes** (reasoned from the expression):

| `detail` value | Before | After |
|---|---|---|
| `null` or absent body, `{}`, non-JSON (a proxy page) | fallback | fallback (unchanged) |
| `""` | fallback | fallback (unchanged) |
| A non-empty string | shown verbatim | shown verbatim (unchanged) |
| A list or an object | `"[object Object]"` | fallback (the cure) |

- I checked every `detail=` in `packages/spine/api/*.py` on origin/main. All are strings: literals, `str(e)`, `_a_refusal(exc) -> str`, `_already_there(...) -> str`.
- The only non-string `detail` the console can meet is the validation handler's list (`app.py:77-81`). No readable server sentence is lost.

**Security:** the unit renders strictly less server-controlled text. Refusals render as React text nodes (for example `Quarantine.tsx:297` `<p className="refused" role="status">{refused}</p>`). `git grep` finds no `dangerouslySetInnerHTML|innerHTML|outerHTML|insertAdjacentHTML` in `web/src` at the tip.

### 1b. The grep: no `?.detail ||` reader remains

In `web/src` at the tip:

- `grep -rnE '(\?\.|\.)detail[[:space:]]*(\|\||\?\?)' web/src` returns 8 hits. All 8 are the new test files' explanatory comment `// reader written \`body?.detail || …\` put it on screen as "[object Object]".`, one in each `*.test.tsx` (Storm:227, Quarantine:510, Dispatch:502, Holds:442, Ledger:624, Escalations:449, ConsoleShell:900, CaseRoom:1097).
- There are zero code hits. Even the two `post()` helpers no longer spell `parsed?.detail ||`: their throw reads `detail ||`.
- `detail ||` in source (tests excluded) appears on exactly 14 lines: the 12 sites, plus `Dispatch.tsx:224` and `Holds.tsx:248` (the helpers). Each of the 14 is preceded by the typeof rule.

**The population, closed.** There are 19 `fetch(` call sites in `web/src` (tests excluded). There is no other transport: no `XMLHttpRequest`, `EventSource`, `sendBeacon`, `axios` or `WebSocket`.

- **15 render a body, all guarded to strings only:**
  - the 12 unit sites
  - the 2 `post()` helpers
  - the sign-in's 410 branch (`ConsoleShell.tsx:150-158`, `typeof body.detail === 'string' ? body.detail : 'This campus signs in through its identity provider.'`, which was already guarded on main)
- **5 never render a body:**
  1. `ConsoleShell.tsx:93`: whoami, `throw new Error(r.statusText)`. It lands in `.catch(() => setSeat({ at: 'error' }))`.
  2. `ConsoleShell.tsx:160`: sign-in, any non-ok other than 401/410, `throw new Error(r.statusText)`. It lands in `catch { setState('failed') }`.
  3. `ConsoleShell.tsx:510`: send-posture read, `Promise.reject(new Error(r.statusText))`. It lands in `.catch(() => setUnread(true))`.
  4. `ReportPage.tsx:46`: the member report. `throw new Error(await r.text())` reads the body, but `catch { setState('failed') }` discards it.
  5. `ReportPage.tsx:159`: `void fetch(.../deflection-rendered)`. The response is never read.
- I found five, which matches the maker's count. The maker's own list was not available to me, so I cannot confirm we named the same five, though no other candidates exist.
- The early branches for 401/403 inside the read sites throw fixed sentences before reading any body. They belong to sites already counted.

### 1c. Judgment: the list `msg` carries our own sentence, but the console shows the fallback (advisory)

**What the handler sends.** `app.py:77-81` on origin/main:

```
{"type": e["type"], "loc": e["loc"][:1], "msg": e["msg"] if e["type"] == "value_error" else "Invalid input."}
```

- So a list's `msg` is either the fixed `Invalid input.` or a `value_error`, meaning one of our validators' sentences.
- **Verified with pydantic 2.13.4** on a standalone model mirroring `ApproveIn`, through the handler's projection:

```
[{'type': 'value_error', 'loc': ('reason',), 'msg': 'Value error, a recorded reason is one line of plain text — the store refuses control characters (0107, as replaced by 0109), and this edge refuses them first, with words'}]
[{'type': 'string_too_long', 'loc': ('reason',), 'msg': 'Invalid input.'}]
[{'type': 'extra_forbidden', 'loc': ('actor',), 'msg': 'Invalid input.'}]
```

**Where a `value_error` sentence can reach the twelve readers:**

- **The reads.** A 422 can only come from a malformed path parameter, which gives `uuid_parsing` and so `Invalid input.`. The fallback hides nothing.
- **Approve, reject, close and re-admit** (`ApproveIn` / `RejectIn` / `ResolveIn` / `ReadmitIn`, `console_api.py:1669-1670`, `1763-1764`, `2020-2021`, `741-742`):
  - `_a_reason_is_one_plain_line` refuses `[\x00-\x1f\x7f-\x9f  ‪-‮⁦-⁩]`.
  - The reason inputs are `<input>` elements (for example `CaseRoom.tsx:562-568`). HTML strips only CR and LF from them, so a pasted TAB, C1 control or bidi control reaches the server.
  - The operator then reads `the approval was refused (422)` and is not told that the reason carries an invisible character. That is a refusal the operator could act on, and the fallback does not name it.
- **The freeze switch.** `FreezeIn` has no `_plain`. Its in-handler twin answers control characters with a string, which still passes through. Only a NUL arrives as a list, which is door 4472 A1.
- **Over-long reasons:**
  - No reason input has a `maxLength`. The freeze cap is 512 and the others are 2000.
  - An over-long reason gets `string_too_long` → `Invalid input.`, so the fallback loses nothing. The operator still cannot tell why the act was refused.
- **"printable ASCII" for a seat name:**
  - This is `_a_seat_is_a_name` on `/cards/{card_id}/assign` and `/assignments/{assignment_id}/reassign` (`console_api.py:2800-2808`, `2981-2989`).
  - It reaches the console only through Dispatch's `post()` helper, which has shown the fallback for a list since before this unit. **This unit does not change that case.**
  - It is the likeliest of these refusals to be hit. `AssignAct` gates only on `hasVisibleCharacter(assignee)` (`Dispatch.tsx:548-550`), so a seat name with a space is sent, refused, and shown as `the assignment was refused (422)`.

**Judgment:**

- Showing the fallback is the honest choice for this unit.
  - It is a true, already-marked sentence with the status.
  - It replaces `[object Object]`, which told the operator nothing.
  - No sentence that reached the operator before this unit is lost at any of the twelve sites.
- Rendering the raw `msg` would put unseated, developer-voiced text on the console, which cuts against ruling 90:
  - pydantic's `Value error, ` prefix
  - migration cites such as `(0107, as replaced by 0109)` and `(0049's own CHECK, refused here first, with words)`
- The maker was right not to do it.
- It is true that the fallback leaves two operator-actionable refusals unnamed: control characters in a reason, and the seat-name shape (the latter via `post()`, and not this unit's doing).

**Recommendation for Monday's seating batch** (one decision, with evidence above):

- Seat two operator sentences, delivered as client pre-checks that mirror the server predicates. This follows the precedent in `Dispatch.tsx:540-547`, where the card UUID is checked before it touches a path because the list 422 is a "worse sentence".
  - (a) A reason that carries a control or bidi character. It applies to the four `_plain` acts, plus the freeze reason's NUL.
  - (b) A seat name that is not `[!-~]{1,64}`, on assign and reassign.
- Add native `maxLength` to each reason input (512 for freeze, 2000 for the others). This needs no new words.
- Keep the server's refusal as the backstop, and keep the fallback as the reader's rule.
- I do not recommend "surface `msg` when `type === 'value_error'`". It would tie console copy to API validator strings, and those would first need operator-voiced rewrites seated anyway.

## 2. The seated words and the marks

- `git diff 3f0d8c1c 6f0b39a6 -- web/src/console/lexicon.ts | wc -c` → `0`
- `git diff origin/main 6f0b39a6 -- web/src/console/lexicon.ts | wc -c` → `0`
- The removed lines are the 12 throws listed in §1a. Removed lines carrying ⚑ or ⌁: `0`.
- Added lines carrying `??`: `0`. Added lines carrying ⚑ or ⌁: `0`.
- **Throw-literal sets:** identical per file on both sides (§1a, `literal multiset identical: True` ×8). No fallback sentence changed.
- **The `??` ban holds.** `test_console_lexicon.py:955-1062` pins the `??` sites on every console surface by equality (`FALLBACK_SITES`, eight entries). A new `??` would redden it. It is green: `Ran 17 tests … OK`.

## 3. Tests

**Web suite at the tip** (scratch worktree at `6f0b39a6`, `npm --prefix web test`), verbatim:

```
 Test Files  10 passed (10)
      Tests  281 passed (281)
   Start at  14:40:07
   Duration  29.87s (transform 1.47s, setup 0ms, import 4.16s, tests 74.91s, environment 10.05s)
```

- All 24 `W-1 — a LIST detail is no sentence, never "[object Object]"` legs are green (`grep -c 'W-1'` → `24`).
- The only other noise is jsdom's pre-existing `Not implemented: Window's scrollTo() method`.

**Baseline** on origin/main `8a6815b9` (no cherry-pick): `Tests  257 passed (257)`. 257 → 281 is +24, as claimed.

**Build at the tip** (`npm --prefix web run build`, which is `tsc -b && vite build`), exit 0, last lines verbatim:

```
dist/index.html                   0.42 kB │ gzip:   0.29 kB
dist/assets/index-rEseP39a.css   15.28 kB │ gzip:   3.86 kB
dist/assets/index-DSDjigwY.js   337.79 kB │ gzip: 100.26 kB

✓ built in 415ms
```

**Sabotage, re-driven.**

- Change: `Quarantine.tsx:199` restored to `throw new Error(body?.detail || \`the re-admission was refused (${r.status})\`)`, applied with `sed` in my scratch worktree.
- Run: `npm --prefix web test -- src/console/Quarantine.test.tsx`, exit 1. Verbatim:

```
 FAIL  src/console/Quarantine.test.tsx > W-1 — a LIST detail is no sentence, never "[object Object]" > the re-admission: a LIST detail earns the existing fallback
AssertionError: expected '[object Object]' to contain 'the re-admission was refused (422)'

Expected: "the re-admission was refused (422)"
Received: "[object Object]"

 ❯ src/console/Quarantine.test.tsx:543:20
 Test Files  1 failed (1)
      Tests  1 failed | 29 passed (30)
```

- Restored with `git checkout -- web/src/console/Quarantine.tsx`. Line 199 reads `throw new Error(detail || …` again. `git status --porcelain` → 0 lines, and node_modules is ignored, as a real directory.

**Red-first, re-driven** (beyond the mandate, to test the maker's "12 failed" claim):

- Setup: main's eight readers (`git checkout 3f0d8c1c -- <8 .tsx>`) under the tip's tests. Full suite: `Test Files  8 failed | 2 passed (10)` / `Tests  12 failed | 269 passed (281)`.
- The 12 failures are exactly the twelve LIST legs. Each fails for the right reason, for example:
  - `expected '✕ no case — [object Object]' to contain 'the read failed (422)'`
  - `expected '[object Object]' to contain 'the switch was refused (422)'`
  - `expected 'the queue could not be read — [object…' to contain 'the read failed (422)'`
- All 12 STRING legs pass on the unfixed code too. They guard the passthrough and do not witness the fix, which is what they claim.
- Restored with `git checkout HEAD -- <8 .tsx>`. Porcelain → 0.

**Python modules**, from the tip's root with `SPINE_TEST_WORKER=4480` and `PYTHONDONTWRITEBYTECODE=1`. None of the five needs a database: none imports psycopg, and `test_suite_integrity` has no subprocess or docker. So no container was started.

```
packages.spine.tests.test_console_lexicon          Ran 17 tests in 0.317s  OK
packages.spine.tests.test_console_design           Ran 20 tests in 0.128s  OK
packages.spine.tests.test_console_panel_sentences  Ran 16 tests in 0.099s  OK
packages.spine.tests.test_door_files               Ran 9 tests in 0.003s   OK
packages.spine.tests.test_suite_integrity          Ran 6 tests in 26.285s  OK
```

**Container:** `docker ps -a --filter name=spine-intake-test-pg-4480` printed the header only (`CONTAINER ID   IMAGE     COMMAND   CREATED   STATUS    PORTS     NAMES`). There was nothing to remove. I touched no other container.

## 4. Landing

- **Setup:**
  - `git fetch origin`
  - `git worktree add --detach <scratch>/wt-land origin/main` (HEAD `8a6815b90922aa7e02735be76e6601055da89033`)
  - `git cherry-pick --no-commit 6f0b39a6` → exit 0
- **Result:**
  - No conflict: `git diff --name-only --diff-filter=U` is empty.
  - 16 files are staged: `16 files changed, 317 insertions(+), 12 deletions(-)`.
  - `git diff 6f0b39a6 -- web/ | wc -c` → `0`. The landed `web/` tree is byte-identical to the tip's.
- **Web tests on the landed tree** (node_modules APFS-cloned from the maker's worktree, no network install): `Test Files  10 passed (10)` / `Tests  281 passed (281)`, with 24 W-1 legs green.
- **Build on the landed tree:** exit 0. Same bundle, `dist/assets/index-DSDjigwY.js   337.79 kB │ gzip: 100.26 kB`.
- **Python modules on the landed tree:** all five OK, the same counts as at the tip (17, 20, 16, 9, 6). This matters because main moved four `packages/spine/tests` files, none of them among these five.
- **Clean-up:** the worktree was removed with `git worktree remove`, with no `--force` needed.
- **Per the landing rule:** the landing branch should be cut from current main and the maker's commit cherry-picked. The rehearsal above shows that is clean at `8a6815b9`.

## 5. Claims beyond evidence

**Held (each reproduced independently):**

- Twelve sites gain the rule's own line directly after `r.json()`, and each throw becomes `detail ||`.
- Every fallback sentence, comment, ⚑ line and A43/A44 marker line is byte-identical. The whole-file reverse transform is byte-identical ×8.
- `lexicon.ts` is untouched.
- No `??` was introduced.
- 24 new tests, 257 → 281.
- `Tests 281 passed (281)`.
- The build (with `tsc -b`) is green.
- lexicon 17, design 20, panel_sentences 16 and suite_integrity 6 are OK. I add `test_door_files` 9, OK.
- A sabotage is red with `Received: "[object Object]"`. I drove Quarantine `:199`. The maker drove the freeze reader, and its log `w1-sabotage-vitest.txt` shows `1 failed | 280 passed (281)`.
- Red-first shows 12 failed.
- The unit answers door 4466 A5 (the twelve readers, including `ConsoleShell.tsx:361`, which that door says the U2f maker had omitted) and door 4472 A1 (the freeze reader's `[object Object]`).
- Main's movement touches no `web/` file.

**Held with a note:**

- The commit calls the rule "the rule the post() helpers … already kept". It is exactly that rule. Door 4466 A5 had suggested one shared helper; the maker chose the rule's own line at each site. That divergence is deliberate, stated in the commit, and harmless. See advisory A4.

**The known stale texts outside the unit** (advisory):

- **Comments that overstate at the tip.** Each says the fallback is "reached when a response carries no `detail` at all". A list, or any non-string `detail`, reaches it too:
  - `web/src/console/CaseRoom.tsx:430-431`
  - `web/src/console/CaseRoom.tsx:726-727`
  - `web/src/console/Escalations.tsx:186-187`
  - The helpers' doc comments (`Dispatch.tsx:209-211`, `Holds.tsx:234-236`) say "carries no sentence at all" and stay true.
- **`packages/spine/tests/test_console_panel_sentences.py:83`** still quotes the old literal ``a `new Error(body?.detail || …)` FALLBACK``.
  - The file's blob is identical at base, tip and origin/main (`d6297ed3…`).
  - The claim it makes still holds in substance, because what follows `Error(` is still an identifier (`detail`), so the Error arm still cannot see these fallbacks. Only the quoted literal is stale.
- **Unit to name:** fold both into the web unit that carries Monday's seating decision (it touches these same readers), or a comment-only follow-up **W-1b**. Not this unit: its discipline was byte-identical comments, which is why the maker rightly left them.

---

## BLOCKING findings

None.

## Advisory (non-blocking under ruling 89)

- **A1 — Seating batch (ruling 90).** See §1c. My recommendation:
  - seat two sentences (control characters in a reason; the seat-name shape), delivered as client pre-checks after the `Dispatch.tsx:540-547` precedent;
  - add native `maxLength` on the reason inputs (512 for freeze, 2000 for the others);
  - do not render the list's raw `msg`, whose `Value error, ` prefix and migration cites were verified above.
- **A2 — The stale comments** at `CaseRoom.tsx:430-431`, `:726-727` and `Escalations.tsx:186-187`, and the old literal at `test_console_panel_sentences.py:83`. Route them to W-1b or the seating unit (§5).
- **A3 — A class guard for the next reader.**
  - The 24 witnesses protect the twelve existing sites only. A thirteenth reader written `body?.detail ||` would pass every test.
  - A static scan would close the class: forbid `?.detail ||` on `web/src/console/*.tsx`, or require each `detail ||` throw to be preceded by the typeof rule. It could live beside the `??` pin in `test_console_lexicon.py`.
  - Low cost. Suggested for the same follow-up unit.
- **A4 — One helper or 14 copies.**
  - The rule now appears as 14 identical-shape lines, which is simple and readable.
  - A shared `refusalDetail(body)` would make the rule a single place, but it adds an export the lexicon and panel scans would need to learn.
  - No action needed unless A3's scan proves awkward.
- **A5 — `ReportPage.tsx:46`** (member surface, outside the console). `throw new Error(await r.text())` reads the raw body into an Error message that the `catch {}` then discards.
  - It is harmless today, since nothing renders it, and `create_report`'s validation refusal is the fixed string `Invalid report input.`.
  - It becomes a latent raw-body renderer if anyone later shows `err.message`. Low priority.

## Could not verify

- **No browser run.** That pasted TAB, C1 or bidi characters survive into an `<input>` value is argued from HTML's value sanitization (which strips only CR and LF), not measured. This bears only on A1's reachability.
- **The `value_error` msg shape** was verified with pydantic 2.13.4 on a standalone model mirroring `ApproveIn`, through the handler's projection copied verbatim. It was not verified through a live FastAPI route.
- **The maker's five.** Not available to me (no maker report file). My independent enumeration also finds five, but I cannot confirm they are the same five.
- **Where the tests ran.** They ran in a scratch checkout of the identical commit with cloned node_modules, not literally inside the maker's worktree. I chose that to honour "write nothing there". The maker's worktree is at the same HEAD with 0 porcelain lines.

## Cost

- Agents spawned: 0. About 175k tokens in this door's context.
- **Deliberately not done:** a live-API run of the list 422 through a database container. None of the five modules needed one, and the handler's projection was checked directly.
- **Scratch evidence:** `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/door4480/`. It holds:
  - the `tip-*`, `land-*`, `main-vitest.txt`, `redfirst-vitest.txt` and `sabotage-vitest.txt` logs;
  - `reverse.py`.
- **Tracked files left changed:** none. Scratch worktrees left: none. Containers: none.

SAFE
