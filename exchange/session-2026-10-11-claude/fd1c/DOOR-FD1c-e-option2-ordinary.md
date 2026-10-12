*Saved verbatim by the orchestrating hand from worker 4941's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:01 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4941: FD1c option 2 (door 4897's B2), `e31361ace` over `410cb41a0`

**Tree state.** HEAD was `e31361ace3ad5c98b1fcc892747d4d236453735f` both before and after, and `status --porcelain --ignored` printed `0` lines both times.

**How I ran.** `python3 -P -m unittest packages…` on its own fails with `ModuleNotFoundError: No module named 'packages'`, so every run added `PYTHONPATH=<tree>` and used `cd <tree> &&`. I disclose the cd: the `&&` stops the chain if it fails. Local Python is 3.14.3; CI runs 3.12, so this is not the same oracle.

## 1. Option 2, driven
I wrote my own probe that subclasses `NativeFrontDoor` and ran it on `git archive` copies of the tip and the base. Verbatim:
- **Row deleted:** tip `status=200 rescue=True forms=1 words_back=True set_cookie=True delta=0`; base `status=403 … words_back=False`.
- **Expired** (the row is present and its issued clock has expired): tip `status=200 … delta=0`, and the row afterwards is `None`; base `status=503`.
- **Restart** (`_serve(T1)`), ISSUED row: tip `status=200 rescue=True`; base `503`.
- **Cookie-less POST:** tip `200 … delta=0`; base `403`.
- **Another attempt's cookie on a COMMITTED attempt:** tip `200 … delta=0`; base `403`.
- **COMMITTED row its own cookie proves, after a restart:** `status=503 rescue=False forms=0` on both.
- **Issuance closed** (cap of 1): tip `status=503 rescue=True forms=0 readonly=3 words_back=True set_cookie=False`; base `403`.
- **Binding-wide clock expired:** tip `503 rescue=True readonly=3 words_back=True`.
- **Resend:** `status=303 location_is_fresh_receipt=True delta=1 fresh_state=COMMITTED`.
- **Authority stopped:** `503 … words_back=False`.
- **Database failure inside submit** (mocked): `status=503 words_back=False readonly=0`.
- **COMMITTED, then CLOSED, own cookie:** re-POST gives `200 title: ['Send a report'] sentence: True forms: 1`; the resend gives `303 reports delta: 1`. The receipt GET gives `503 ['Receipt cannot be confirmed']`. Base answers the re-POST `503`.

## 2. Red first, then green, then sabotages
- **Red:** the tip's test file on the base code gave `Ran 5 tests in 16.705s` / `FAILED (failures=4)`:
  - (a) `AssertionError: 403 != 200`
  - (c) `403 != 503`
  - (b) `503 != 200`
  - (d) `403 != 200`
  - (e) passed, as the guard it is meant to be.
- **Green on the tip:** `Ran 5 tests in 17.157s` / `OK`.
- **The maker's S1:** `AssertionError: 403 != 200` / `FAILED (failures=1)`.
- **The maker's S3:** `AssertionError: 503 != 200` / `FAILED (failures=1)`.
- **My M1** (the fresh form drops the words): `AssertionError: '' != 'The ramp at the east entrance of Loop Hal[70 chars]9f7)'`.
- **My M2** (read-only words not escaped): `AssertionError: '<script>alert(' unexpectedly found in …`.
- After every sabotage the file was restored, and the restore printed `restored-identical: True`.

## 3. Design against B2
- **The three loss modes B2 names now keep the words:**
  - Slow composer and intervening issuance: the window no longer deletes anything (base `web_attempts.py:426-456`; the slow-composer witness is green on the tip).
  - Deletion and restart: rescued (item 1).
- **Honest ceilings:**
  - The unbound deployment, because there is no origin to check.
  - JSON and no-Origin requests, which are deliberate.
  - Malformed bodies.
  - A COMMITTED row deleted at its ~30-day clock: the words survive, but the page calls them "unsent". See A2.
- **Gaps:**
  - The authority stopped and a database failure in submit both still lose the words (A4).
  - A CLOSED row that its own cookie proves sent is offered as unsent (A1).

## 4. The changed status
- **Tip,** with no cookie:
  - oversize `413`
  - unknown field `400`
  - text/plain `415`
  - no csrf `403`
  - JSON `403`
  - no Origin `403`
  - wrong Origin `403`
- Every one printed `echo=False form=False set_cookie=False`, with the delta at `0` and the live row still `ISSUED`. **Base:** all `403`.
- **Nothing is weakened.** The status depends only on the request's own bytes. A random cookie of valid shape already made the server read the body, so there is no new lever.

## 5. The 503 page
The page says "Check them and send again", and two lines later the standing text says "Do not resend automatically". There is no form. A frightened reader gets two opposite instructions and no button. See A3.

## 6. The sentence register
- `test_console_panel_sentences` scans only `CONSOLE = REPO / "web" / "src" / "console"` (`:132`), `*.tsx` (`:312`).
- `test_member_surface_floor` scans `WEB = … "web" / "src"` (`:65`).
- `notice_templates` is keyed by `urgency_key` and `harm_correction` (`0103:228-238`), so it holds notice bodies.
- So no guard owes a register row for this sentence; I agree with the maker's reading.
- **Ruling 147** (`:174`): until his design round, member pages are "built functional and accessible … and carry the same mark". The page carries `MARK` through `document()`. The ruling binds the page, not the wording.
- **Ruling 214** (`:504`) names "the emergency line, the receipt, her status door and the STOP confirmations". This sentence is none of those.

## 7. Modules on the tip
| run | result |
|---|---|
| test_fd1c_native_gate | `Ran 21 tests in 49.105s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 19.505s` / `OK` |
| test_api | `Ran 23 tests in 35.585s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 34.652s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 17.480s` / `OK` |
| `tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

- **test_access_matrix:** tip and pristine base both `Ran 6 tests` / `FAILED (failures=3)` (the no-write, granted-cell and `6 != 5` totals failures). `diff` of the two outputs, with timings and paths stripped, printed nothing (rc `0`).
- **test_stranger:** tip and base both `Ran 34 tests` / `FAILED (errors=44)`, and both count `44 Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- **Journey 1:** `fb3aea824dd8ecfc0c6017b2…` on both the tip and the base.

## 8. Prose
The one member-facing sentence added is `RESCUE` (`member_front_door.py:49`). The only address the delta adds is `https://elsewhere.example.edu`. No real person, provider or account is named.

## BLOCKING
**None.**

## Advisory
- **A1. A proven-sent CLOSED attempt is offered as "unsent" and resent as a duplicate.** Not reachable on the tip.
  - CLOSED is set only from COMMITTED (`web_attempts.py:823`, `AND state='COMMITTED'`).
  - The exclusion at `:591` tests `== "COMMITTED"` only.
  - The `AttemptDead` docstring (`:50`) says a CLOSED attempt "earned nothing", which is false.
  - Driven in item 1: re-POST `200`, resend delta `1`.
  - `git grep` finds no caller of `close_source_mapping` or `erase_attempt`, so this is latent. I weighed it as blocking.
  - **Cure:** `row["state"] in ("COMMITTED", "CLOSED")`, plus a red-first witness, before any lifecycle caller lands.
- **A2. A sent report can be called unsent when the cookie is lost or the row has gone.** This covers a lost cookie on a COMMITTED attempt, the ~30-day ceiling, and an erasure.
  - "Your earlier draft could not be sent" invites a duplicate.
  - **Proposed wording, true in every case (the hand decides):** "That page could not send your draft. If you already have a receipt for it, it was received. Your words are below, not yet sent from this form."
- **A3. The 503 variant needs its own lead sentence.**
  - Proposed: "Your earlier draft could not be sent, and a new form cannot open right now. Your words are below, unsent; copy them somewhere safe and send them later from the report page."
- **A4. Two remaining paths still lose the words.**
  - The authority stopped (the lease at `:575`, outside the wrap) and a database failure: both reach the bare `unavailable()` at `member_front_door.py:476-477`.
  - **Cure:** in that handler, when `values` is set and the request is a same-Origin HTML page, return `unavailable(<an unsent lead> + readonly_words(values))`.

## Could not verify
- Python 3.12 behaviour; I ran 3.14.3 only.
- Real-browser behaviour of a cookie-less resubmission (session restore, bfcache under `no-store`).
- After my last run (test_stranger on the base copy), a container `spine-intake-test-pg-4941` was `Up 2 minutes`. I could not tell which module left it. I removed it with `docker rm -f -v`.
- At the end: container count for 4941 `0`; scratch deleted, with `0` entries matching 4941; subject tree `0` lines.

SAFE
