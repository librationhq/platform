*Saved by the orchestrator from door 4818's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4818: the ordinary door on MB-1, the receipt's door (`GET /r/{receipt}`). Witnesses by maker 4766, build by maker 4795.

## Basis
- **Who I am.** I am door 4818, the ordinary door for this unit, running as Claude Opus 5.5 under my definition. The brief says that definition pins extra-high effort, while the founder asked for high. I ran as defined and cannot read back the effort the harness actually served.
- **What I made.** None of what I judge: not the plan (4732), not its door (4740), not the witnesses (4766), not the build (4795). I spawned no agent, pushed nothing, used no `gh` and no network, and edited no tree outside `<S>/4818/`.
- **Tips.**
  - Judged: `claude/mb1-receipt-door-build-4795` = `c9d9b1cc26536a7b36501d8d67e0cf443e8c2131`, tree `cdf1b668ee63a17534119ca6044ffb145a5d2a1e`. I read it from W2's object store in my own detached worktree `<S>/4818/wt` and never opened the maker's worktree.
  - Witness tip: `604cfc7d1cfa08911b16f6aebc1dafbfa29f94de`.
  - r17 base: `d3c31be4c45adb9e415cb00cef0437f7988480dd`.
  - W2's `origin/main` read at `e1273607aef850f73a6adba3d08d67d7eda3bcd3`.
  - C's HEAD: `41d84ca7b`.
- **Commits checked.** The three builder commits on `604cfc7d` (`ee9df716`, `99de2f64`, `c9d9b1cc`) and the six witness commits on `d3c31be4`.
  - The builder's diff is 4 paths, +388 −75.
  - The whole range is 9 paths, +1305 −139.
- **Read whole.**
  - Both briefs.
  - At the tip: THE_HANDOFF §2, §3, §4.7 and §8 (with 8.8); TESTING_DOCTRINE; STANDING_AUTHORITY (rules 28 and 34–38, and the build-phase entries); CHECKER_CHANGES entries 12, 14, 23 and 24.
  - Rulings 69, 100, 116/117, 122–125 and 137–149 (144 and 147 closely), plus ruling 187 and its batch in C.
  - In C: PLAN-V2, door 4740's re-check, the witness maker's brief and report, the builder's brief and report.
  - At the tip: `receipt_door.py`, `test_member_door.py`, `test_journey_1_member_reports.py`, both rewritten teeth, and W1/W1b.
  - Every changed hunk of `app.py`, `ReportPage.tsx` and the map.
- **Web.** Both `web/package-lock.json` files hash to `b30a76703eeea7bf…`, so I copied `web/node_modules` from 4721's tree. I ran no `npm ci`.
- **Database.** Worker 4818, container `spine-intake-test-pg-4818`, sequential runs only.
- **Python.** 3.14.3 throughout, plus 3.12.14 (`/opt/homebrew/bin/python3.12`) for the stand-alone `read()` probe.
- **Clock** (`date`, the machine's clock, IST): Thu Oct 1 07:29:41 at start; 08:40:02 at closure.

## 1. Red first, then green — by my own runs
- **At `604cfc7d`, clean, product unchanged.** `Ran 25 tests in 74.975s` · `FAILED (failures=8, errors=1)`, wall 75.8 s, `web/dist` absent. The nine named reds, at the lines claimed:
  - M1, M4, M5 and M7 fail in `_file` at `test_member_door.py:137`: "unexpectedly None : the web receipt carries no key to her report's status".
  - M2 fails at `:337`: `Tuples differ: (404, []) != (404, ['If this is an emergency, call 911 or cam[186 chars]ed'])`.
  - M6 is an ERROR at `:596`: `ImportError: cannot import name 'receipt_door' from 'packages.spine.api'`.
  - J1 fails at `:470`.
  - The deflection tooth fails at `:262` (`… not found in '{"detail":"Not Found"}'`).
  - The preflight tooth fails at `:155`.
- **Vitest at `604cfc7d`.** `Tests 3 failed | 372 passed (375)`: W1 at `a11y.test.tsx:618`, W1's no-receipt case at `:632`, W1b at `:644`.
- **At the tip `c9d9b1cc`:**
  - `Ran 25 tests in 83.386s` · `OK` (wall 84.2 s).
  - **With `web/dist` present** (the gate's condition, since `land.sh` builds first): `Ran 25 tests in 87.984s` · `OK`. This fills 4766's could-not-verify.
  - Vitest: `Test Files 11 passed (11)` · `Tests 375 passed (375)`.
  - Build: `✓ built in 535ms`.
- **The builder touched no witness byte.** `git diff --quiet 604cfc7d c9d9b1cc -- packages/spine/tests web/src/a11y.test.tsx tools/stranger_sources.json` exited 0.

## 2. Ruling 144 against the bytes, driven on my own container
My probes are in `<S>/4818/probe4818.py`; the logs are `logs/probe.log` and `logs/probe-P10.log`. Every run said `OK`.

**What the code does** (`receipt_door.py`):
- `read` (:167–183) takes no connection. It requires `len == 43`, then `b64decode(…, altchars=b"-_", validate=True)` (non-ASCII raises `ValueError`), then 32 bytes, then that the bytes re-encode to the input exactly, then `compare_digest` on the MAC.
- `status` (:222–246):
  - It calls `assert_session_tenant`, then runs one statement.
  - The statement is keyed `WHERE r.tenant_id = %s AND r.report_id = %s` and joined `ON t.tenant_id = r.tenant_id AND t.synthetic`.
  - The state is `BASE_KEY[base] or RESOLVE_KEY[resolve]`, with `merged → "unknown"` (:131).
- The route (`app.py:505–540`) returns the refusal page before any `_conn()`. It sets `set_config`, catches `psycopg.Error` and returns 503, and its log line carries only the exception's type.

**What I drove:**
- **P1, odd characters.** At each of the 43 positions I substituted and inserted é, ü, NUL, tab, LF, CR, space, NBSP, fullwidth A, zero-width space, an Arabic-Indic digit, an emoji, `%`, `+`, `/`, `=`, `.` and DEL. I also deleted each character and tried case-swapped, reversed and padded forms: 1,596 variants in all.
  - Sent percent-encoded through the route with `_conn` patched to fail: **0 opened, 0 connections**. 1,510 got the refusal bytes; the 86 containing `/` never reach the door (the router splits them).
  - Also through `read()` with 43 lone surrogates: 0 opened.
  - A fully percent-encoded copy of her own receipt opens (200). That is a transport spelling of the same string, not a second receipt.
- **The same `read` bytes under 3.12 and 3.14.** I extracted them by `ast` (`read_probe.py`). Both versions print `tokens 200 substitutions 1178200 opened 0; other campus opened 0; length/padding variants opened 0`.
- **P2, one refusal for every cause.** Forged, signed-over-no-report, bare report id, and her valid receipt with the campus flag off all give **1 distinct body, status 404 and 1 distinct header set**. Exactly 1 connection was opened, by the signed-over-no-report link: it is refused after asking.
- **P5, two campuses, read as `spine_app`.**
  - `T1 receipt on T1` 200 and `T2 receipt on T2` 200.
  - 404 for `T1-key over T2 report on T1`, `T2 receipt on T1`, `T1 receipt on T2` and `T2-key over T1 report on T2`.
- **P6, the role, on a `spine_app` connection with `default_transaction_read_only = on`.** A write would have turned into a 503; none did.
  - An owner that is a `space` node (Loop Hall) renders the D4 draft, not "given to Loop Hall".
  - A `duty_seat` label `Desk <i>Two</i> & "Co"` renders escaped (`&lt;i&gt;Two&lt;/i&gt;`, no raw `<i>`).
  - With `non_fictional_pii` returning a hit, the page falls back to D4.
- **P7, tenant and outage.**
  - `status()` on a session set to another tenant raises `ValueError`.
  - A real refused connection (`SPINE_DATABASE_URL` at port 1) gives 503, the UNAVAILABLE sentence, and one log line, `receipt door: the status read failed (OperationalError)`. Neither the log nor the body carries the receipt, report or card.
- **P8.** With `token` forced to raise, the POST returns 200 with `receipt None` and the report saved once; the warning names no id. `/openapi.json` has no `/r/` path and no GET on `/api/reports/{report_id}`.
- **P9.** `render` over all 10 keys, filled and unfilled (20 pages):
  - "DRAFT, not locked" appears exactly once per page and `lang=en` is present;
  - the safety line is first and the title second;
  - every non-seated sentence ends "DRAFT — not seated";
  - no card id appears.
- **P10.** A verdict-error return reads REENTERED_TRIAGE on the fictional campus (200). With the flag off it gets the refusal bytes (404) and no REENTERED_TRIAGE. This is the evidence for B1.

## 3. The sabotages, each applied uncommitted to my copy of the tip and restored
Diffs and logs are in `<S>/4818/sigma/`. All 38 runs were restored with `cmp_equal=True clean=True` (`git show HEAD:<f> | cmp`, then `git status --porcelain` empty).

**The witness maker's table, re-derived on the builder's bytes.** Python σ ran the four modules (25 tests); web σ ran `a11y.test.tsx` (33 tests). Each went red where the table says:

| σ | result | red at |
|---|---|---|
| M1a (mint omitted) | `failures=7` | member_door `:137`, J1 `:470`, preflight `:155` |
| M1b | `failures=4` | `:178`, J1 `:728`, preflight `:176` |
| M1c | `failures=4, errors=3` | `:170` (text/plain 500); ERROR `ValueError: this session has no tenant context` at J1 `:566`, deflection `:274`, preflight `:165` |
| M1d | `failures=3` | `:178`, J1 `:728` |
| M2a, M2b | `failures=1` each | `:170` |
| M4a / M4b | `failures=1` each | `:422` / `:434` |
| M5a | `failures=3` | `:178`, J1 `:728` |
| M5b | `failures=1` | `:178` |
| M5c | `failures=1` | `:556` |
| M6a | `failures=2` | `:597`, `:170` |
| M6b / M6c | `failures=1` each | `:606` / `:612` |
| M7a / M7b | `failures=1` each | `:170` / `:582` |
| J1a | `failures=3` | J1 `:728`, deflection `:289`, preflight `:170` |
| J1b | `failures=3` | `:170`, J1 `:572`, preflight `:181` |
| read restricted to `member_web` | `failures=1` | deflection `:280` |
| W1 href from `report_id` | | `:619` |
| W1 mark removed | | `:622` **and W1b `:646`** (the builder's one difference, confirmed: `ReceiptLink` is shared) |
| W1 draft unmarked | | `:621` |
| W1 old clause kept | | `:623` and `:632` |
| W1b link removed | | `:644` |
| W1b link with no receipt | | `:655` (`<a href="/r/null">`) |

**The four uncaught hunks.** Each gives `Ran 25 tests … OK` under the witnesses (U1 83.1 s, U2 80.5 s, U3 80.4 s, U4 81.0 s), as the builder said. I ran the same four against my probes:
- **U1, the domain prefix dropped.** My probes stay OK too.
  - Not a landing risk today. The email-stop MAC carries its own domain (`send.py:1306`), and the session signs ASCII base64url text (`session.py:307`), so nothing else signs a raw tenant‖uuid under this key.
  - A later witness owes a known-answer vector (fixed secret, campus and report → an exact 43-character receipt). That vector would also catch a silent format change that voids every receipt outstanding.
- **U2, the role-type filter always true.** My P6 goes red at `probe4818:193`: a `space` owner prints as the role.
  - Low risk, because the code is right at the tip.
  - But this filter is the only guard keeping a non-role label (a space, an `external_maintainer`'s name) out of `{owner role}`; `non_fictional_pii` catches only emails and phones.
  - Owed: M5's routed case with an `owner_ref` naming a non-role node, expecting D4.
- **U3, `include_in_schema` removed.** P8 goes red at `:232` (`['/r/{receipt}']`). Not a landing risk: only the path template would be published. Owed: one assertion on `/openapi.json`.
- **U4, the mint's except narrowed.** P8 goes red at `:221` (an ERROR: the RuntimeError escapes).
  - Low risk: nothing in `token()` raises on a lawful path.
  - The harm if it regressed would be a 500 after the report is saved, which invites a duplicate report.
  - Owed: P8's case (mint raises → 200, `receipt: null`, the report saved once).

**The two witnessing gaps:**
- **S:50's place-filled `received` branch.** It renders mechanically: under σ M1b, M1's page read "We have your report about Loop Hall. It is with the campus. …". I could not establish a lawful path to it, so it stays unwitnessed, as disclosed.
- **The `isascii` step.** My own σ O1 (`validate=True → False`) is OK under the witnesses and under my probes (O1p). The re-encode check alone refuses every non-canonical spelling, and M2b witnesses that check. So no separate witness is owed; the ASCII and validate layers are redundant with it.

**My own sabotages:**
- **O2: a 404 that varies for "signed, but no report".** Red at `:397`, `:422` and `:556`.
- **O3: an outage served as the refusal.** Red at `:577`.
- **O4: the escape dropped from drafts.** OK. It is an equivalent mutant today: `html.escape` changes none of the door's constants (I checked: `[]`).

## 4. The receipt
- **Construction.** `_mac` (:151–156) is `hmac.new(session._secret(), b"libration.receipt\x00" + tenant.bytes + report, sha256).digest()[:16]`. The token is `urlsafe_b64(report.bytes + mac).rstrip("=")`, 43 characters, so `read(receipt) == report` (M2 asserts it).
- **D-1's obligation** appears verbatim in the docstring: the joined-lines match against PLAN-V2's quoted text is `True`.
- **The `ponytail:` comment** (:152–153) names its ceiling, one key and no keyring, and points to the "Before any real campus" line. That ceiling is honest, and the obligation is stated, together with the access-log obligation (:40–42).
- **What a leaked `SPINE_SESSION_SECRET` lets a stranger do with receipts, said plainly.**
  - With the campus's id, they can mint a valid receipt for any report on a fictional campus. Report ids are served to anyone by the open queue (Q-13), so they can open every report's status page: its state, place label and owner role. They get no words of hers, no person and no new id.
  - The same secret already forges operator sessions (`session.mint_token`) and email-stop links (`send._stop_key` reads the same variable). The receipt's marginal loss under a leak is therefore small today.
  - Rotation voids every receipt (D-1).
  - Unnamed in the module: receipts never expire (F-6, his), and with the variable unset each process signs with its own ephemeral key (`session.py:285–295`), so a receipt fails across workers and after a restart (A5).

## 5. Words and screen
- **The seated sentences are byte for byte.** M6 passes at the tip. My own two re-checks by table cell: S:51's cell `==` `SEATED['routed']` is `True`, and S:54's cell `==` `SEATED['closed_unverified']` is `True`. S:55's first sentence `== SEATED['not_campus']` is also `True`.
- **Drafts.** Every draft under `DRAFTS`, and D11 and D12, renders through `_drafted` with "DRAFT — not seated" (P9 checked all 20 renders). D15 on the web is marked too (W1 at `:621`).
- **The hand's words.** `TITLE`, `REFUSED`, `UNAVAILABLE` and `REENTERED_TRIAGE` are marked in code as his to strike (:64, :70–74). The block's "any campus" claim is false for `REENTERED_TRIAGE` (**B1**).
- **"DRAFT, not locked"** appears once per server page, through `ride_back._html` (P9), and once on the web (W1 `marks()==1`; the σ at `:622`).
- **Language.** `lang=en` is in `_html` (`ride_back.py:803`). The page says nothing to a member about language; the "honest sentence" lives only in the docstring (A7; ruling 187's LA-1).
- **Readability floor**, by the floor's own extractor on planted base and tip copies (`<S>/4818/floor.py`):
  - member surface 40 sentences, 38 short, 95.0000 % → 44 sentences, 42 short, 95.4545 %;
  - ReportPage 28 → 32 sentences;
  - `test_readability_floor` passed in the guard run below.
- **Matrix 3.1.1's "N/O generators show no explicit html language" is false at this source.** `lang=en` is at `app.py:1281` (in `_notice_html`) and `:1415` (in `_email_stop_html`), and `web/index.html` has `<html lang="en">`. The builder's drafted correction is true.

## 6. The route swap
- **One route replaced in place.** `GET /api/reports/{report_id}` is gone and `GET /r/{receipt}` is still named `report_read` (`app.py:505–506`). The map's route rows read 63 at `d3c31be4`, 63 at `604cfc7d` and 63 at `c9d9b1cc`.
- **`worker.py:1462–1463`** ("the reporter's read says the card is back (`api/app.py::report_read`)") stays true: the `returned` key renders `REENTERED_TRIAGE` (J1 `:825–826`).
- **No caller of the old GET remains** in `web/src`, `tools`, `evals`, `scripts` or product code.
- **The guard set at the tip** (`test_suite_integrity`, `test_fictional_register`, `test_pii`, `test_tenancy_guard`, `test_capability_ledger`, `test_console_route_guard`, `test_access_matrix`, `test_readability_floor`, `test_archmap`): `Ran 79 tests in 106.904s` · `FAILED (failures=1)`. The one failure is `test_the_LEDGER_tells_the_truth`, "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes": red by design.
- **`test_access_matrix`** is in that green set; it has no route row, so nothing moves in it.
- **`test_api`:** `Ran 23 tests in 38.362s` · `OK`.
- **The ledger control, reproduced from the builder's diff rather than trusted.**
  - `drafted.diff` sha256 is `fb6e48bf4476c085…` and the drafted file's is `08eedb5fa8edb34f…`, both as claimed.
  - `git apply --check` exits 0, and the applied file is `cmp`-equal to the drafted file.
  - `test_capability_ledger`: `Ran 3 tests in 0.624s` · `OK`.
  - Restored with `cmp` 0 and a clean tree.
  - Row counts by the table: tip AMBER 59 / RED 64 → drafted AMBER 60 / RED 63, and the header lines agree.

## 7. The bound file: journey 1 (ruling 123)
- **The refusal is recorded first, and I reproduced it twice.**
  - On a planted copy of the tip (`check_source_probe.py`):
    - the tip's contract gives `REFUSED — source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`;
    - the contract re-bound to `ed6c17f0…` gives `PASS, 14 files bound`;
    - the same digest with its last hex +1 gives `REFUSED`.
  - At the tip, `test_stranger`: `Ran 34 tests` · `FAILED (errors=44)`, all 44 on that same refusal.
- **Only journey 1 moved.** Journey 1 is the only one of the 14 bound files whose tip digest differs from the contract: `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` → `ed6c17f0460381d31afd36a3d05f4f4e4752f0cd0f474e8b0e14060e5b86aa16`. The other 13 are equal at base and tip, and `tools/stranger_sources.json` is unchanged.
- **I read the file whole (935 lines) and judged its change as behaviour, not words.**
  - ① now requires a receipt.
  - ④'s member-surface list drops the GET read (an exact list). ④ also opens her receipt on a second client (200, whole page), and her report id at `/r/` must equal the bytes of a link that opens nothing.
  - `SESSIONLESS` swaps `GET /api/reports/{report_id}` for `GET /r/{receipt}`, 23 → 23, still exact set equality.
  - The census asks `/r/{receipt}` with her receipt and still finds no contact, words or id there.
  - ⑥ and ⑥b go from 404 and JSON to whole-page status equality at five points; the kept-words loop is byte-unchanged.
  - Each old assertion's subject is still asserted with equal or greater strictness. The old "says nothing until back in triage" property is replaced by ruling 144's "says that one report's status".
  - The E\* id `JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG` is unchanged.
- **I sign the bytes:** `packages/spine/tests/test_journey_1_member_reports.py` at `c9d9b1cc`, sha256 `ed6c17f0460381d31afd36a3d05f4f4e4752f0cd0f474e8b0e14060e5b86aa16`. B1's cure must not touch this file; if it does, this signature lapses.
- **What this means for ruling 123.** Unlike EM-1's words-only re-binding, this one binds a journey whose asserted behaviour changed. A GREEN replay of the six required ids will afterwards also attest the receipt's door. The pinned set inside the bound file moved too: the `SESSIONLESS` swap and ④'s list are D-10 (2).
- **What the landing owes.** Ruling 123's five conditions for the re-binding, plus the register entries and the bypass door's NO for D-10 items (2)–(4): the census moves, the preflight REPLACE and the deflection rewrite. That is A10. Door 4819 answers ruling 123's own question; I do not.

## 8. Rule 36, instruments, seconds, partition, ledger, closure
- **Rule 36, by `git grep` for `^## N `.**
  - Rulings 69, 100, 144 and 147 are present at both `d3c31be4` and `origin/main`; the trailer's `6192c2f3` is an ancestor of `origin/main` and carries `## 144 `.
  - Ruling 187 is in C only: `exchange/RULINGS_2026-09-30.md:420`, entered by `558a8130d` at 2026-10-01 02:54:15 +0530, before the builder's commits at 03:24:15 +0530. It is **not** at `d3c31be4` and not on `origin/main` (A1).
  - The PR-184 cited in D-1 is on `origin/main` but not at `d3c31be4`; at landing on today's `main` it is lawful.
- **The map.** `archmap --check`: "ARCHITECTURE_MAP.md is byte-equal to regeneration". Its numstat is 15 additions and 4 deletions. Modules 98 → 99, public symbols 495 → 501 (+7 in `receipt_door`, −1 for `ReportReadOut`).
- **The partition**, from planted copies with `SPINE_SHARDS: 6` as the workflow sets it:
  - `modules 153 -> 154`; sizes `[26, 26, 26, 25, 25, 25] -> [26, 26, 26, 26, 25, 25]`; `check_complete []`; `moved 77 of 153`;
  - `test_member_door` lands in shard 5. J1 (1), deflection (1) and preflight (3) are unmoved.
  - Every shard gains 13 modules dealt from other shards. So **every shard's wall moves**, by amounts I cannot compute without per-module times.
- **Seconds, one run each on a shared machine (load average 4–15).**
  - `test_member_door` alone: `Ran 6 tests in 18.435s` (new, shard 5).
  - J1: 20.945 → 21.431 s (shard 1).
  - Deflection: 17.653 → 18.418 s (shard 1).
  - Preflight: 17.771 → 18.032 s (shard 3).
  - The builder's 1,539.7 s is the sum of 13 incumbent modules run in one process, not an added cost. Those modules sit in shards 1–6; `test_governed_handoff` is in shard 6, unmoved.
  - The absolute shard walls against the 1,800 s cap are unmeasured (Could not verify).
- **Ledger and matrix.** The drafted rows say what the bytes do: J-1 AMBER with `route:GET /r/{receipt}` and M1; J-1.interrupted RED → AMBER in D-14's words; J-1.outsider AMBER with D-1 verbatim; and 59 → 60 / 64 → 63. The drafted matrix row M and the 3.1.1 correction are true at source.
- **Dev mode.** `web/vite.config.ts` proxies only `/api`, so `/r/…` under `vite dev` serves the SPA, as `/n/` does.
- **The builder's departures, each verified.**
  - The import is placed in the top block (`app.py:33`); no cycle.
  - `isascii` is left to `b64decode`; O1 and the probes above show the re-encode check is the operative guard.
  - `ReceiptLink` is shared, so the W1 mark σ also reddens W1b `:646`.
  - There is exactly one `ponytail:`.
- **The builder's two disclosed slips.**
  - The `cd /tmp` changed nothing.
  - Its floor reads through C's tree were discarded; my figures above come from the tip's own extractor over planted copies, so no figure rests on that slip.

## What a person sees
- **A web reporter on the fictional campus.**
  - The banner says "Received. Your report is on the record.", then "Keep this link to see what happens to your report. We cannot give it to you again. DRAFT — not seated", the link "Your report's status", and "DRAFT, not locked".
  - The status page always opens with "If this is an emergency, call 911 or campus safety now." and the heading "Report status". Then come one state sentence, "You do not need to report it again." while her report is still open, "Anyone with this link can see this page, so keep it to yourself.", and the mark.
  - At each step, as rendered from the tip:
    - received → "We have your report. It is with the campus. This page will say what happens next." (draft);
    - routed → "Your report about Loop Hall has been given to Loop Facilities." (seated);
    - done → "The work you reported at Loop Hall has been recorded as done.";
    - proven → "Your report about Loop Hall is closed. The fix held.";
    - turned away → "Your report is not something the campus can act on." plus the D8 draft;
    - reopened → the D9 draft;
    - back in triage → REENTERED_TRIAGE.
  - The page names no id, no person and none of her words.
- **A broken, guessed, old or other-campus link** gets the hand's single refusal page.
  - A link mangled to contain `/` never reaches the door. It gets the SPA or the router's 404 instead (A12).
- **When the database is down,** a valid link gets "This page cannot be shown right now. Please try again later." (503).
- **On a campus that is not fictional,** there is no link and every link gets the refusal page.
- **A texter gets nothing new. The emergency deflection** carries the same link at its foot (D-9).

## BLOCKING
**B1. A false statement in product text that lands: `REENTERED_TRIAGE` is said to be shown on any campus, and the bytes show it on the fictional campus only.**
- **Where:**
  - `packages/spine/api/receipt_door.py:29–31` (docstring): "`TITLE`, `REFUSED`, `UNAVAILABLE` and `REENTERED_TRIAGE` are the hand's words under ruling 100, shown on any campus, his to strike or amend".
  - The block comment at `:64`, "THE HAND'S WORDS, UNDER RULING 100 (any campus; his to strike or amend)", heads `REENTERED_TRIAGE` (:75–79).
- **The bytes.** `REENTERED_TRIAGE` is printed only by `render()` for the `returned` key (:276–277). `render()` is fed only by `status()`, whose statement joins `spine.tenants … AND t.synthetic` (:203–204). A non-fictional campus therefore gets `refused_page()`.
- **Driven (P10).** A verdict-error return reads REENTERED_TRIAGE at 200 on the fictional campus. With `synthetic=false` the same receipt gets 404, the refusal bytes, and no REENTERED_TRIAGE.
- **Why it matters.** The sentence carries forward a pre-MB-1 fact (the old read served it on any campus) that MB-1 itself changed; this is §3.15's announcing-sentence pattern. A next reader counting what a reporter on a real campus is told would count a telling that no longer exists (see A6, on ruling 117).
- **Where it came from.** PLAN-V2 §3 lists `REENTERED_TRIAGE` under "Shown on any campus", and the builder's report repeats it. Both are claims, not landed bytes.
- **Why it blocks.** The standing brief blocks on "a false statement in something that lands", and r17 doors 4784 and 4746 blocked on landed docstrings and comments for the same reason.
- **Cure (the minimum that lifts it).** A words-only edit of `:29–31` and `:64`, by the builder or another maker (never this door), saying `TITLE`, `REFUSED` and `UNAVAILABLE` show on any campus and `REENTERED_TRIAGE`, the hand's words too, shows only on the fictional campus's status page.
  - Neither journey 1 nor the module's first docstring line may change, so the map and my signature stand.
- **Re-check.** Small: an AST-equality check outside docstrings and comments, M6, `archmap --check`, and the four witness modules.

## Advisory
- **A1. Ruling 187 is cited in landing bytes (`receipt_door.py:33–34`) but is on no rulings file at or before any base yet.**
  - It is recorded only in C (`558a8130d`, 2026-10-01 02:54:15 +0530), "by date only".
  - Under rule 36's letter, the landing must come after a records landing carries 187 to `main`, or the parenthesis must go.
  - The landing door should check this at the base it lands on.
- **A2. U1 (the MAC's domain prefix) has no witness; mine do not catch it either.**
  - Owed by a later witness unit: a known-answer receipt for a fixed secret, campus and report.
- **A3. U2, U3 and U4 have no witness in the unit. My probes show each can be witnessed** (P6(a) red `:193`; P8 red `:232` and `:221`).
  - U2 matters most: the filter is the only guard on `{owner role}`.
  - Owed: M5's case of an owner that is not a role, an OpenAPI assertion, and a forced mint failure.
- **A4. S:50's place-filled branch is unwitnessed.**
  - It renders under σ M1b. Whether any lawful path reaches it is not established.
  - A witness is owed the day such a path exists.
- **A5. Two ceilings are unnamed in the module:**
  - receipts never expire (F-6, his);
  - with `SPINE_SESSION_SECRET` unset, each process's ephemeral key means a receipt fails on another worker and after a restart.
  - Add one line each beside D-1.
- **A6. Ruling 117's telling is now fictional-only.**
  - Before MB-1 the verdict-error return was readable on any campus, through a public-id read that nothing linked.
  - After MB-1, a real campus gives no receipt and refuses every page (D-5, needed under SR-5 because the page carries drafts).
  - "Never left with silence" on a real campus now waits on his seating of the status words. Name it in the digest.
- **A7. The status page is English and tells the member nothing about that.**
  - Ruling 187's "says plainly when it is English" (LA-1) should include this page.
- **A8. The banner change reaches every campus, not only the fictional one.**
  - The removed clauses are "A named person owns what happens next; you can ask about this report with that reference."
  - The second was false. The first is an unseated promise removed.
  - This is plan-designed and witnessed (W1 at `:632`); give it a digest line under ruling 100's promise line.
- **A9. Lean.** `Status.card_id` (:189) has no reader in this unit; it is held for VR-3.
- **A10. The landing owes register entries D-10 (1)–(4) and the bypass door's NO over them, not only ruling 123's re-binding.**
  - The census moves inside the bound journey are a pinned-set move.
  - The two rewritten teeth are checker changes.
- **A11. The builder's report repeats B1's false claim** ("The hand's words under ruling 100, on any campus … `REENTERED_TRIAGE`"). Any record that quotes it should be corrected with the cure.
- **A12. A mangled link that contains `/` shows the SPA (with `web/dist`) or the router's 404, not the refusal page.**
  - It discloses nothing.
  - It is the design door's to weigh: that person sees the report form instead of "This link does not open a report here."

## Could not verify
- **The absolute per-shard walls after the 77-module re-deal, against the 1,800 s cap.** I ran no shard and no oracle; my seconds are single runs on a loaded machine.
- **CI's Python 3.12 for the whole suite.** Only the stand-alone `read()` probe ran under 3.12.14.
- **A real browser or assistive technology, and the deploy's access log.**
- **Whether any lawful path reaches S:50's place-filled branch.**
- **Ruling 123's second question.** It is door 4819's; I did not answer it.
- **That the refusal record predates door 4819's answer.** I did not read 4819.

## Closure
- **Container and volume.** `spine-intake-test-pg-4818` was created and removed by `db_util` (`docker rm -f -v`) for each run. At closure, `docker ps -a … | grep -c 'pg-4818'` → `0`. I touched no other container.
- **Processes.** None of mine is running; all three background tasks completed.
- **Worktree.** Clean at removal: `git status --porcelain` showed 0 lines, and every σ was `cmp`-restored. Removed with `git -C <W2> worktree remove --force` (the force removes only the copied `node_modules`, `web/dist` and `tsbuildinfo`). `worktree list | grep -c 4818` → `0`.
- **Written, only under `<S>/4818/`:** `run.py`, `sigma.py`, `probe4818.py`, `read_probe.py`, `check_source_probe.py`, `shards.py`, `floor.py`, `pages.py`, `logs/`, `sigma/` (38 diffs and logs, plus `RESULTS.jsonl`), and the `git archive` copies `planted/` (tip) and `planted-base/` (r17), plus `tipfiles/`.
- **Harness refusals:** none.
- **My slips, disclosed.**
  - One call ran `(cd <S>/4818/planted && python3 -B -m unittest … )`, a `cd` in a command chain inside a subshell, on my planted copy. It changed nothing and was not repeated; later planted runs took the root as an argument. Its result (`Ran 13 tests … OK`) is superseded by the guard run in my worktree.
  - One `git show $c:ARCHITECTURE_MAP.md` failed on zsh's `:A` modifier and was re-run as `${c}:…`.

REFUSED
