*Saved verbatim by the orchestrating hand from door 5088's round-2 SubagentHandback message (DOOR-MB1-b round 2: the ruling-123 and 64(b) door re-reads its own refusal's cure over `98d3f142b..db89321a7` on `claude/mb1-recut-5080`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:08 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5088, round 2: MB-1 re-cut `claude/mb1-recut-5080`, `98d3f142b..db89321a7`

I am worker 5088, report-only. I built none of this and edited, committed, pushed and fetched nothing. Every write went under `<scratchpad>/5088/r2/`.

The cure holds. Every leak shape from round 1 and door 5087's two shapes now fail in the modules that should catch them, so my ruling-123 answer this round is **NO**. One ceiling remains and is advisory: a change made inside the shared page shell (`ride_back._html`) passes every test I ran.

## Opening (measured)
- **Clock** (`date`, IST): started Mon Oct 12 11:42:54, closed 12:04:24.
- **W:** HEAD is `db89321a77e298cbfa467c5c88e9bcd054e9a361`, porcelain was 0 lines at start and close, and there were 0 containers named 5088 at start and close.
- **H:** porcelain shows the hand's 5 entries, unchanged.
- **Exports:** made with `git archive db89321a7` and `git archive 98d3f142b`, each `-- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`. Grepping both tar listings for walled names gives `0` and `0`.
- **Indexed copy:** `git init` plus `add -A` lists 1,776 files.
- **The round:** 8 commits, all by the hand's git identity. Diffstat: `7 files changed, 186 insertions(+), 5 deletions(-)`.
- **What I read whole:** the round-2 diff of `packages` and `tools`, the maker's round-2 report, and the register from `:853` to its end.

## Item 1: is B1 cured? Yes.
**How the new check works.** `_page_html(texts)` (journey 1 `:295`) builds the expected bytes from the expected sentences. It calls `ride_back._html` directly, not `receipt_door.render`. `_page_headers` (`:323`) is the exact header set. Both are asserted at ④ (`:615-619`), at all five `shown` calls (`:788-794`) and in `test_member_door`'s `_says` (`:197-202`).

**Sabotages, each applied to the export's `app.py` and restored** (`cmp` against the `db89321a7` blobs exits 0 for `app.py`, `ride_back.py` and `test_member_door.py`):

| shape | journey 1 | test_member_door |
|---|---|---|
| another report's id, hidden span, every page (my B1) | `FAILED` at `:615`: `"<!do[631 chars]</p><span hidden>dec22888-…[24 chars]tml>" != "<!do[631 chars]</p></body></html>"` | `FAILED (failures=1)`, M5 `:475` |
| the same, keyed past `received` | `FAILED` at `:865` via `shown` `:788` (a ⑥/⑥b step, the closed page) | not run |
| report id as `uuid.hex` (5087) | `FAILED` at `:615` | `FAILED (failures=2)`, M1 `:260` and M5 `:475` |
| card id in an `X-Card` header (5087) | `FAILED` at `:617`: `Lists differ: [… ('x-card', …)…]` | `FAILED (failures=2)`, M1 `:260` and M5 `:475` |

**The ceiling the maker's `ponytail:` names, measured.** I added a constant `<span hidden>shell-5088</span>` inside `ride_back._html` (at `ride_back.py:809`).
- Journey 1: `Ran 1 test in 21.108s` / `OK`.
- `test_verification.RideBack`, the ride-back page tests: `Ran 23 tests in 142.089s` / `OK`.
- So an addition inside the shell is invisible to the byte compare.
- By reading `test_verification._page` and `:3590-3607`, the shell's only other witnesses are `lang`, `title` and `legend` equality, `scripts == 0`, and `assertIn` on the page's words.

**What a shell-borne leak needs.** The shell's arguments are the page's own lawful words. To leak new data, the shell would have to read process state (environment, globals). That is a new path, not a refusal main had: main's member read was JSON and never passed through the shell. This is A1.

## Item 2: is B2 cured? Yes. The narrowing is undone.
**How the new check works.** Deflection's `read()` (`:282-287`) and preflight's `status()` (`:170-171`) assert two things:
- the page equals `_page_html(_page_texts(…))`, the page its own words make;
- the header set is exactly the page's own.

Together with the callers' unchanged words comparisons, that covers the whole page.

**Re-driven:**
- My channel-keyed sabotage (her words in a hidden span, only when `source_channel <> 'member_web'`): deflection `FAILED` at `read` `:282`, called at `:292`, `"…</p><span hidden>Fictional channel fixture</sp[13 chars]tml>" != "…</p></body></html>"`.
- The hex id: preflight `FAILED` at `status` `:170`, called at `:176`.

**I agree with the maker's claim** that this is stronger than comparing against a web report's page. An addition shared by both channels would pass a cross-channel comparison, but it fails a comparison against the page's own words.

**Is there a leak shape main's whole-answer JSON refused that the tip now admits? None that I found.**
- An addition outside `<p>`/`<h1>`, an attribute or a comment fails the byte compare.
- A change inside `<p>`/`<h1>` fails the words compare.
- A JSON body gives `_page_html(...)` = `None`, which no page equals.
- A header fails the header-set compare. Main never compared headers.
- The only gap is the shell, which main's member read never passed through.

## Item 3: ruling 123, the re-binding
- **The contract.** The round-1 contract against round 2 is equal in keys, `reviewed_base`, `required_ids` and the 14 names in order. Only journey 1's digest differs, `d7fee6f1…` → `3daaecf52295e689aec5ecfcd7a806b3c2572c149e5466a7e8a9c6a11e4becc2`.
- **The digest.** `shasum -a 256` of the tip's journey 1 gives `3daaecf52295e689…`, and `wc -c` gives `56994`.
- **Red first.** I put the round-1 contract over the round-2 bytes and ran `check_source` at 11:50:05: `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- **Then green.** I restored the contract (`cmp` 0) and ran it at 11:50:15: `PASS: 14 files, required_ids 6 reviewed_base ac26388c`.
- **Assertion multiset by AST,** round 1 → round 2:

| module | calls | removed | added | tests |
|---|---|---|---|---|
| journey 1 | 98 → 102 | 0 | 4 (the byte and header pairs at ④ and in `shown`) | 1 |
| test_member_door | 52 → 54 | 0 | 2 | 6 |
| test_deflection_channel | 43 → 45 | 0 | 2 | 12 |
| test_disposition_preflight | 50 → 52 | 0 | 2 | 6 |

  No module has a skip or expectedFailure marker. The raw fixture loops are kept, ahead of the byte compare.
- **Which commit touched journey 1:** only `cc0f717eb`, among the round's commits.

## Item 4: the rest
- **M5's returned case (`8df989ea3`), red first.** I leaked her report id on the returned page only, in `app.py`.
  - With `07ca60559`'s `test_member_door` (the only differences from the tip are that test file, by 14 lines, and the `receipt_door.py` docstring): `Ran 6 tests in 18.463s` / `OK`. That was the hole.
  - At the tip: `FAILED` at M5 `:525`, `'<report id>' unexpectedly found in "<!doctype html>…"`.
- **Docstrings (`3738c2061`, `b1dea6292`).** They are words only (+8 −1 in `receipt_door.py`), and they name the never-expiring receipt, the ephemeral key when the session secret is unset, and the role-label ceiling.
- **The A2/A3 correction note (`a8fb39ad1`).** It is accurate. It quotes my 5.043s run. It narrows "nothing had ever run" to "in any record either hand found", and it says the `(cherry picked …)` line was written by hand.
- **The register is append-only.** Its numstat is `75 0`, and `head -n 853` of the round-2 file `cmp`s equal to the round-1 file (exit 0).
- **The round-2 note (`db89321a7`).**
  - It quotes my B1 and B2 headings verbatim, and 5087's SAFE.
  - It quotes every added assertion and every red.
  - Its revert list matches `rev-list 98d3f142b..db89321a7` newest first: `db89321a7 a8fb39ad1 324283015 b1dea6292 3738c2061 8df989ea3 07ca60559 cc0f717eb`.
  - The joint-revert warning holds for the contract, because `cc0f717eb` is the only round-2 commit touching journey 1.
- **The EM-1 resolution, recomputed.**
  - EM-1 = `a947eb415`, and its journey 1 is unchanged since `50385f18f` (`diff --quiet` exit 0).
  - `git merge-file` (EM-1's file, main's file, the tip's file) gives 1 conflict, at `:103-146`.
  - Replacing that block with the maker's round-1 hunk (29 lines) gives sha256 `74bcd2e4f9b8b4c52507e3ba5a1d5d015e156d08493ef50d4e3c24c7707fe697`, 57,830 bytes. That is confirmed.
- **The drafted ledger (round 2, sha256 `4c1673778ab28a3f`).** Checked in the indexed copy: the tip ledger gives the one J-1.outsider refusal, the drafted ledger gives `[]`, and AMBER 60→61, RED 63→62.

## Item 5: modules (round-2 tip export, `SPINE_TEST_WORKER=5088`, Python 3.14.3, one per call)
| module | result |
|---|---|
| test_member_door | `Ran 6 tests in 20.393s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 23.789s` / `OK` |
| test_deflection_channel | `Ran 12 tests in 19.177s` / `OK` |
| test_disposition_preflight | `Ran 6 tests in 23.023s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 40.834s` / `OK` |
| test_migrations | `Ran 10 tests in 0.464s` / `OK` |
| test_stranger (indexed copy) | `Ran 34 tests in 4.631s` / `OK` |

**The person-data guard:** the tip's `non_fictional_pii` over round 2's added lines (one `git diff --no-renames --text` per path) gives kinds `[]` for all 7 files, **186 lines in total** (75, 8, 13, 7, 55, 27, 1).

## Item 6: close
- W's HEAD is `db89321a7…` and its porcelain has 0 lines, both unchanged.
- There are 0 containers named 5088.
- Both exports, the indexed copy, the tars, and the single-file and merge copies are deleted. No `__pycache__` was written this round (`find` gives 0). Logs stay in `<scratchpad>/5088/r2/`.

## RULING 123 ANSWER
NO

- **The instrument is not weakened.** The contract moves one digest, and the refusal and the pass reproduce.
- **Journey 1's five ⑥/⑥b steps and ④ now compare the whole page and its exact headers** against bytes built from the expected sentences, independently of the renderer. That is at least what main's whole-answer `untold`/`told` refused, and more, because main never compared headers. My B1 shape fails at ④ (`:615`) and, keyed past `received`, at a ⑥/⑥b step (`:865` via `:788`).
- **The only residue is the shared shell** (A1). Main's member read never passed through it, so it is not a refusal lost.
- **The bound bytes are reviewed by me.** I read the round-2 journey 1 hunks whole: +55 −0, all in `cc0f717eb`. Condition 1, an ordinary door signing `3daaecf5…`, is door 5087's this round, and I have not seen it.

## BLOCKING
**None.**

## Advisory
- **A1. The shared shell has thin coverage and the member page now inherits it.**
  - A constant hidden element added inside `ride_back._html` passes journey 1 (`OK`) and `test_verification.RideBack` (`Ran 23 … OK`). That is measured.
  - By reading, the shell's only witnesses are `lang`, `title` and `legend` equality, a script count of zero, and word containment.
  - A shell that read process state (for example an environment secret) would put it on every member page and ride-back page with no test refusing it.
  - This is not a weakening relative to main, but it is the next cure: the maker's own `ponytail:` upgrade, a literal shell inside the test.
- **A2. The joint-revert warning names one coupling and misses two others.**
  - It says `324283015` and `cc0f717eb` revert together, which is the contract coupling.
  - It does not say that `07ca60559` imports `_page_html` and `_page_headers`, which `cc0f717eb` adds.
  - It does not say that `8df989ea3`'s case runs through `_says`' byte compare.
  - Reverting `cc0f717eb` alone would also break deflection and preflight at import. The full newest-first list already avoids this.
- **A3. The raw fixture loops now add no case** (the maker says so, and the byte compare subsumes them). Keeping them weakens nothing. Removing them would be a checker change, and that call is the hand's.

## Could not verify
- Door 5087's signature on `3daaecf5…` this round (condition 1), and the founder's digest.
- The maker's 07:23:07 and 07:23:31 readings. I reproduced both outcomes myself at 11:50.
- Whether the other ride-back readers (`test_access_matrix`, `test_human_act_actor`, `test_tenant_coherence`) would see a shell change. I did not run them under the sabotage.
- CI's Python 3.12; every run here was 3.14.3. The full oracle and a real `tools/stranger.py` replay were not run (the never-line).
- **Disclosure:** no walled path was opened.

SAFE
