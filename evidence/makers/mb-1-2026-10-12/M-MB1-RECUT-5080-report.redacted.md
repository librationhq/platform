*Labelled copy made by maker 5092 at 02:38:30 IST, 2026-10-14, and re-made at 17:47:51 IST, 2026-10-15, for MB-1's landing: the original is `exchange/session-2026-10-11-claude/journeys/M-MB1-RECUT-5080-report.md` in the orchestrating hand's checkout, committed on its local session branch at `35ffbfaad` (2026-10-13 03:14:58 IST; not pushed), sha256 302a34a7f6da18f50affcb263be554ae45b686923b6c1a3b8756e0e252c383e2. The person-data guard (`packages/spine/pii.py`, which check 5 of `evals/check_landing.py` applies to every added line) refuses the original, so this copy replaces exactly 1 occurrence of the Codex lane's commit-author address (an email address the person-data register does not admit) by `[address redacted]` and exactly 1 fiction-digit telephone number written in E.164 form, which the guard refuses by its shape (PII-1's disclosed over-refusal), by `[number redacted]`; and, on the hand's instruction on the account name, it replaces this machine's home path by the token `<HOME>`, exactly 1 time as a path and exactly 1 time in the encoded form a scratchpad path gives it (its slashes written as hyphens); nothing else differs.*

*Saved verbatim by the orchestrating hand from worker 5080's SubagentHandback message (M-MB1-RECUT, MB-1 re-cut onto main as claude/mb1-recut-5080; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:13 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5080: MB-1 re-cut onto main (report)

Worker 5080. I committed only to my own branch, `claude/mb1-recut-5080`. I did not push, fetch, run `gh`, edit another worktree, edit `exchange/CAPABILITY_LEDGER.md` or spawn an agent.

**Clock** (`date`, IST):
- Started Mon Oct 12 02:12:13.
- The harness session limit stopped me at about 02:30. I resumed at 05:35:18.
- Closed at 06:05:49.

**What needs your attention first:**
1. **`test_capability_ledger` is red at the head**, by design (ruling 125). J-1.outsider still names the route MB-1 deletes. My drafted rows (§9) make it pass in memory. Until the hand applies them at landing, the oracle is red.
2. **No door has read this re-cut**, and no campaign door has read the cure's bytes. Two doors are owed: a fresh ordinary door and a fresh 64(b)/123 door.
3. **The appeals branch extends the route this unit deletes.** It also adds a second per-report capability beside MB-1's receipt. Which one survives is your call (§11).
4. **Two narrowings stand, measured** (in register entries 32c and 32d). `test_disposition_preflight` and `test_deflection_channel` now compare `<p>`/`<h1>` text only. With a report id leaked in a hidden `<span>` they both stay OK. Journey 1 and `test_member_door` refuse that leak.

## State
- **At start (step 1):** `git -C H worktree add …/mb1-recut-5080 -b claude/mb1-recut-5080 a2eed0dfb` printed `HEAD is now at a2eed0dfb Integrate the reviewed delivery-receipt matrix (DL1) (#323)`. HEAD was `a2eed0dfb42a3416b5ef437168285d245d555c81`, porcelain 0 lines, containers named 5080: 0.
- **At the resume (05:35:18):**
  - HEAD `68e10fd35`, porcelain 0, containers 0. No run or commit was lost.
  - Done before the stop: steps 1–4 (picks through `68e10fd35`; partition measured), step 5's four green runs, σ3 in both modules, and σ3b in journey 1.
  - In my scratch copy, σ3b was still applied. Its journey-1 log was complete, so I continued with `test_member_door` under σ3b.
- **At close:** HEAD `98d3f142b09674b487f5176daaf3cfbb2903492c`, porcelain 0, containers named 5080: 0. Not pushed. `web/node_modules` from `npm ci` is left in the worktree; git ignores it.

## Commits (oldest first)
| # | sha | subject (short) | source |
|---|---|---|---|
| 1 | `aa3d4f281` | test: journey 1 walks the receipt's door … | `-x 858887d9b`, clean |
| 2 | `5e7839e2e` | test: the receipt's door — M1, M2, M4, M5, M7 and M6 … | `-x 8dfae0daf`, clean |
| 3 | `c7464ab08` | test: the channel-neutral read-back … (deflection) | `-x 37c76b59c`, clean |
| 4 | `a6cd038ac` | test: the reporter's read becomes her receipt's status … (REPLACE) | `-x 151d4c83f`, clean |
| 5 | `9eff425d9` | test: W1 and W1b … | `-x 5364070bd`, clean |
| 6 | `33082948d` | chore: ARCHITECTURE_MAP.md regenerated | `-x 604cfc7d1`, "Auto-merging", no conflict, but wrong (below) |
| 7 | `38db00f19` | feat: the receipt's door — GET /r/{receipt} … | `-x ee9df716f`, clean |
| 8 | `62e7d7e31` | feat: the web receipt links her report's status … | `-x 99de2f643`, clean |
| 9 | `e176afe09` | chore: ARCHITECTURE_MAP.md regenerated | `-x c9d9b1cc2`, "Auto-merging", no conflict, but wrong |
| 10 | `1eb503ebb` | chore: ARCHITECTURE_MAP.md regenerated on main's base … | mine |
| 11 | `474625022` | MB1: correct receipt scope comments and strengthen raw exclusions | `--no-commit ed1a78abb`, message rewritten (below) |
| 12 | `68e10fd35` | evidence: the Codex checkpoint's MANIFEST.md and STATIC.json move … | mine (step 3) |
| 13 | `284e8cb7a` | tools: the named replay re-binds journey 1 … | mine (step 7) |
| 14 | `398223c8d` | evidence: MB-1's plan, makers', Codex lane's and doors' records carried … | mine (step 10) |
| 15 | `98d3f142b` | register: MB-1's five checker changes … 32a–32e | mine (step 8) |

**The map picks (6, 9) merged with no conflict and still left the map wrong.**
- On r17 the tests' count line moved 162/153 → 163/154. Main had already made that same move for its own new module, so git kept 163/154.
- `archmap --check` then refused: `differs from regeneration at line 1000 … committed: **163 files** … generated: **164 files**`. A `diff` against a scratch regeneration showed that one line only.
- I did not amend the picks (append-only). The regeneration is its own commit, `1eb503ebb`. After it: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- The two picked messages still say "153 → 154", which is false on this base. They were kept verbatim under `-x`.

**The Codex pick (11):**
- Author `Codex <[address redacted]>` and date `Fri Oct 2 20:01:33 2026 +0530` are kept. The committer is Deepanker Seth.
- The index equalled `ed1a78abb` on all five paths (`diff --cached --quiet` exit 0).
- The new basis line is exactly the brief's. The body carries the three sha256:
  - `6289ae207c958d5970afb0b5089c2d5ab5221c610cace09a5df35b01ea607747  packages/spine/api/receipt_door.py`
  - `d7fee6f1287b7f35099d4587810821da53035a49f93a6f90fe7969f3efa5fe83  packages/spine/tests/test_journey_1_member_reports.py`
  - `674e49cb9a0845fd1dd16368b6be9b28548a7c0ec99ea45e32cfe71b59208526  packages/spine/tests/test_member_door.py`
  - These equal the independent verdict's `:85-87`.
- The original's Codex-Session and Codex attribution trailers are kept. The original basis is quoted in the body, not as a trailer.
- I wrote the `(cherry picked from commit ed1a78abb92bc3299539648a7369d1f5227869e2)` line by hand, because `--no-commit` drops it.

**Trailers:** `check_landing.check_trailers` over `a2eed0dfb..HEAD` printed `• trailers: ✓ 15 commit(s)`. Every commit of mine carries `Landing-Basis: founder 2026-09-30 · ruling 144 …`, then `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5`.

**The full deterministic checker** (`evals/check_landing.py --base a2eed0dfb… --head 98d3f142b…`, exit 0) printed:
- `sealed set: ✓`
- `append-only: ✓`
- `trailers: ✓ 15`
- `digests: ✓ 0 claim(s) added`
- `person-data: ✓ clean over 5448 added line(s) in 30 file(s)`
- `check_landing: ✓ all five checks clean`

## Step 3: the numstat
**`a2eed0dfb..e176afe09`+`474625022` (MB-1's own content)** equals the investigator's figures exactly: 11 files, +1386 −142, file by file, including the map's 17/5.
- The ten non-map files are byte-equal to `ed1a78abb` (`git diff --quiet ed1a78abb HEAD -- <10>` exit 0).
- The map's 22 changed lines are the same text on both bases except one: the count line is 163→164 / 154→155 here, where it was 162→163 / 153→154 on r17 (`diff` of the changed lines).

**The whole branch** (`git diff --shortstat`): `30 files changed, 5448 insertions(+), 143 deletions(-)`. The other 19 files are:
- the contract (+1 −1);
- the register (+128);
- two moved Codex files;
- 15 carried records and 2 READMEs.

The move (`68e10fd35`) is two R100 renames, and `cmp` against the `ed1a78abb` blobs exits 0 for both.

| + | − | sha256 (16) | file |
|---|---|---|---|
| 17 | 5 | ca6a32381020a397 | ARCHITECTURE_MAP.md |
| 53 | 67 | 4b65f9979e11edb5 | packages/spine/api/app.py |
| 299 | 0 | 6289ae207c958d59 | packages/spine/api/receipt_door.py |
| 30 | 8 | 32775799a224ab5b | packages/spine/tests/test_deflection_channel.py |
| 28 | 11 | a523106e35c20d21 | packages/spine/tests/test_disposition_preflight.py |
| 164 | 47 | d7fee6f1287b7f35 | packages/spine/tests/test_journey_1_member_reports.py |
| 632 | 0 | 674e49cb9a0845fd | packages/spine/tests/test_member_door.py |
| 23 | 4 | 087435666efe6234 | web/src/ReportPage.tsx |
| 83 | 0 | 885b595ba0535f3e | web/src/a11y.test.tsx |
| 1 | 1 | d40c643222716eb8 | tools/stranger_sources.json |
| 128 | 0 | 0450013398f5df14 | exchange/CHECKER_CHANGES.md |
| 15 | 0 | e34ae2edddf98edf | evidence/makers/mb1-receipt-door-2026-10-01/codex-finite-cure/MANIFEST.md |
| 42 | 0 | af290d37a7465df2 | …/codex-finite-cure/STATIC.json |
| 30 | 0 | a548065eec5e2576 | evidence/doors/mb1-receipt-door-2026-10-01/README.md |
| 30 | 0 | da01c1ff2c2b1e4b | evidence/makers/mb1-receipt-door-2026-10-01/README.md |

The 15 carried records are listed in §10.

## Step 4: the partition
Measured with `evals/statespec_shards.py`'s own `discover`, `partition(mods, 6)` and `check_complete`. CI sets `SPINE_SHARDS: 6`. Main was measured from a `git archive` of `a2eed0dfb` via `SPINE_TESTS_ROOT`.
- **Main:** 154 modules, widths `[26, 26, 26, 26, 25, 25]`.
- **Branch:** 155 modules, widths `[26, 26, 26, 26, 26, 25]`, problems `[]`.
- `test_member_door` lands in **shard 5**, beside the heavy `test_damper`. The other heavy modules sit at confession 1, workorder 2, pipeline 3 and console 4.
- **78 of main's 154 modules change shard:** every module alphabetically after `test_member_door`. `test_stranger` moves 1 → 2.
- Journey 1 (1), deflection (1), preflight (3), console (4), api (2) and ledger (4) are unmoved.
- Door 4818's r17 figures (153→154, 77 moved) are superseded.

## Step 5: the cure, run for the first time
Every run used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5080 PYTHONPATH=<tree> python3 -P` and a scratch wrapper that `os.chdir`s to the tree and runs `unittest`. Python is 3.14.3.

**Green runs** at `68e10fd35`, whose product and test bytes are those of the final head:
- `test_member_door`: `Ran 6 tests in 42.850s` / `OK`, then `Ran 6 tests in 32.907s` / `OK`. The first ran with a `cd` slip, disclosed below.
- `test_journey_1_member_reports`: `Ran 1 test in 50.227s` / `OK`.
- `test_deflection_channel`: `Ran 12 tests in 32.739s` / `OK`.
- `test_disposition_preflight`: `Ran 6 tests in 39.210s` / `OK`.
- 6+1+12+6 = **25**, builder 4795's "Ran 25". `test_member_door` alone has 6 tests, not 25.

**The reds.** I built a scratch copy with `git archive HEAD`. Its baselines were journey 1 `Ran 1 test in 59.074s` / `OK` and `test_member_door` `Ran 6 tests in 34.921s` / `OK`. After each sabotage I restored the file, and `cmp` against the `git show HEAD:` blobs exited 0 for all three files.
- **(a) σ3, a card id in a `<span>` on the reopened page:**
  - Journey 1 `FAILED (failures=1)` at `:820` via `shown` `:738`: `AssertionError: '<card id>' unexpectedly found in "…<span><card id></span>…" : her status page before her card is back in triage discloses fixture data`.
  - `test_member_door` `FAILED (failures=1)`: M5 at `:499` ("opened again"), `her status page opened again shows '<card id>'`.
- **(b) σ3b, the same on the not_campus page:**
  - Journey 1 `FAILED (failures=1)` at `:810` via `:738`: `… : her status page of her closed report discloses fixture data`.
  - `test_member_door` `FAILED (failures=1)`: M5 at `:489` ("turned away").
- **(c) A report-id leak, `<span hidden>{report_id}</span>` on every status page** (in `app.py`'s route):
  - Journey 1 `FAILED (failures=1)` at ④ `:573`: `… : her receipt page discloses fixture data`.
  - `test_member_door` `FAILED (failures=2)`: M1 `:248` (`her status page before any beat shows '<report id>'`) and M5 `:463` (`with no owner found`).
  - A variant keyed to the not_campus, reopened and returned pages, so it reaches `shown` and not ④: journey 1 red at `:810` via `:738`.
- **(d) The missing-registration control,** M5's second-campus `_page_absent` line removed: `test_member_door` `FAILED (failures=1)` at M5 `:562` via `_says` `:187`, `AssertionError: '<receipt>' not found in {…} : the page has no raw non-disclosure fixture`. Journey 1 has no registration concept, so (d) applies to `test_member_door` only.
- **No hole among (a)–(d).**
- **What the sabotages did show:** under the state-keyed report-id leak, `test_deflection_channel` (`Ran 12 tests in 27.805s` / `OK`) and `test_disposition_preflight` (`Ran 6 tests in 24.417s` / `OK`) stay green. Their rewritten comparisons read `<p>`/`<h1>` text only. Disclosed in register entries 32c and 32d.
- **The stated ceiling remains:** the raw loops exclude known fixture values only.

## Step 6: PII-1 on the role fallback
`_role` (`receipt_door.py:221`) keeps a role-typed node's label only if `non_fictional_pii(label)` is empty. Otherwise the status falls back to the draft sentence, which also drops the place. I drove `_role` once per label with a fake connection, patching only `graph_release_in_force` and the guard (main's `pii.py` against r17's), then rendered the routed page:
- `Loop Facilities`, `Loop Facilities, Dana Example` (a fictional name), `Loop Facilities 555-0142`, `Loop Facilities +13125550142` and `Loop Facilities dana@example.edu`: kinds `[]` under both guards. The label is kept and printed: "Your report about Loop Hall has been given to <label>."
- `Loop Facilities [number redacted]` (fiction digits, `+` straight before a bare ten): **main** returns `['phone']`, so the role is None and the page reads "Your report has been given to the people responsible for it. DRAFT — not seated". **r17** returns `[]`, kept. That is PII-1's anchored `ALLOWED_PHONE` plus the E.164 branch: its disclosed over-refusal of `+NPA55501xx`, now reaching this page, fail-safe.
- **Ceiling, measured:** the guard checks no names. A seat label carrying a person's name prints on the page. Only `ROLE_TYPES` (seat, team or unit nodes) stands between a person and `{owner role}`.

## Step 7: the re-binding and the EM-1 collision
- **Red first** (`tools/stranger.py::check_source` from this worktree, at `68e10fd35`, 05:40:25): `REFUSED (Refused): source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
- **The edit:** `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d` → `d7fee6f1287b7f35099d4587810821da53035a49f93a6f90fe7969f3efa5fe83`.
- **Green** (05:40:35): `PASS: 14 files, required_ids 6 reviewed_base ac26388c`.
- **Field check:** the keys, `reviewed_base`, `required_ids` and file order are equal. Only journey 1's digest differs.
- **Later run:** `test_stranger` at the head: `Ran 34 tests in 6.794s` / `OK`.

**The resolved hunk for the integrator.** I ran `git merge-file`: base main's journey 1, ours EM-1 re-cut `50385f18f`, theirs this head. It gives one conflict, lines 103–146.
- **Resolution:** EM-1's whole J-1.distress bullet, then MB-1's J-1.interrupted bullet. Each already carries its own dated correction, so no new words are needed.
- **Checks:** the resolved file differs from MB-1's only by EM-1's bullet. Its diff from EM-1's equals MB-1's diff from main, apart from line numbers.
- **The resolved file:** sha256 `3da3905f9f98d2b5a77ad0550efb340409e2c111b5e0599e6e2eccd41ba22fe4`, 54,902 bytes. That is valid only over exactly those two tips, and it is owed a door and a re-binding.
- **The hunk** (replacing the conflict block):
```
  * **J-1.distress, the missing half**: ~~the SMS deflection seal,~~ the retry
    ladder, the ten lanes and SEC-5. ③'s card keeps `engaged`: ~~only the web
    surface's render moves an overlay past it~~ the web surface's render, or a
    named human's recorded attempt on a texted card, moves an overlay past it,
    and the handoff moves only from `contact_attempted`, ~~so under 0003's
    `overlay_blocks_terminals` an SMS tripwire card reaches no terminal by any
    lawful path — the journeys map's "SMS: dead end"
    (`evidence/maps/journeys-2026-09-24.md`), named here, not asserted~~ so an
    SMS tripwire card reaches a terminal only through that attempt and then
    the handoff; the journeys map's "SMS: dead end"
    (`evidence/maps/journeys-2026-09-24.md`) was true when it was written.
    Not a lawful path, and not driven here: the render route is session-less
    and keyed by `report_id` alone, which the open queue serves, ~~so anyone
    could advance an SMS card by it and seal a false `surface: member_web`
    deflection.~~ (Corrected 2026-10-01, words only, by EM-1: the founder's
    ruling 126 chose a named human's own recorded attempt
    (`POST /api/console/cards/{card_id}/contact-attempted`) over an SMS
    deflection seal, so that seal is no longer a missing half; this journey
    does not walk the attempt, and ③'s card keeps `engaged` here; since PR-79
    (2026-09-29) the render route refuses every report that is not from the
    web, so nobody can advance an SMS card by it. Re-bound under ruling 123.)
  * **J-1.interrupted's cure** (G-A13-a): ~~no member session and no status
    door; ④ walks the one path there is~~ its returning half is built — the
    receipt's door (MB-1) opens her status on any device, any day, to
    whoever kept the link, and ④ opens it on another client; its other half
    is not: there is no member session, so a link lost before it was kept
    still leaves only a new report, which ④ walks (MB-2's code door is the
    later cure). (Corrected 2026-09-30, words only, by maker 4766 under
    ruling 144 — the receipt's door, MB-1.)
```

## Step 8: register entries (`98d3f142b`, +128 −0, behind a dated note)
- `## 32a (provisional, MB-1 (i)) · 2026-10-12 — the named replay re-binds journey 1 to MB-1's bytes, and journey 1's ④, ⑥ and ⑥b assertions are replaced, enumerated (rulings 64, 89, 123 and 235; door 4819's A6 and A8; door 4818's A10)`
  - Seven replaced or added assertion sites are quoted before and after. By syntax tree the module has 96 → 97 → 98 assertion calls. All σ results are carried.
  - Ruling 123's five conditions: 1 and 2 are **not met** on these bytes. 4818's signature on `ed6c17f0…` lapsed by its own `:185`, and 4819 answered YES.
- `## 32b (provisional, MB-1 (ii)) · 2026-10-12 — the route census inside journey 1: the session-less pin swaps the member's read for the receipt's door, 23 → 23 …`
  - The entry says plainly that the brief's "human-act census" label does not fit: MB-1 touches no human-act census.
- `## 32c (provisional, MB-1 (iii)) · 2026-10-12 — test_disposition_preflight: the reporter's read becomes her receipt's status, REPLACE …` The method's assertion calls go 4 → 7, all quoted.
- `## 32d (provisional, MB-1 (iv)) · 2026-10-12 — test_deflection_channel: the channel-neutral read-back reads her receipt's page …` 5 → 5, all quoted, and the JSON whole-answer narrowing is disclosed with its measurement.
- `## 32e (provisional, MB-1 (v)) · 2026-10-12 — the Codex lane's strengthening: journey 1's shown asserts raw non-disclosure at all five calls, and test_member_door requires a per-receipt raw-exclusion fixture (_page_absent) …`

**Doors owed on every entry:** a fresh ordinary door and a fresh 123/64(b) door. 32c and 32d were judged by no door: 4819's `:262` says "Not judged".

**Design door 4820's SAFE still covers the web bytes.** `ReportPage.tsx` and `a11y.test.tsx` are byte-equal at `c9d9b1cc` and at the head (`diff --quiet` exit 0), and main's `web/` and `design/` equal r17's. No re-read is owed on byte grounds. One would be owed if FD-1 web composes `ReportPage.tsx` first.

## Step 9: drafted ledger and matrix rows (not applied)
**Validation:** in memory, with `test_capability_ledger`'s own `check()` and `_id_refusals()` at this head:
- main's ledger as is: `["J-1.outsider: route \`GET /api/reports/{report_id}\` is not in the app's served routes"]`;
- with the drafted rows and a regenerated block: `[]`.

**Count lines** (`:112–113`): `state AMBER: 60` → `state AMBER: 61`; `state RED: 63` → `state RED: 62`. Every other count line is unchanged. The drafted file's sha256 starts `cf5b2beb23bc5629` (it is in my scratch).

**J-1** (stays AMBER):
- Capability: replace "The member cannot follow up beyond one read: one member route (`GET /api/reports/{report_id}`, J-1.outsider) reads back one state, the verdict-error return, and nothing else (door 4611 A5)." with "On a fictional campus the web receipt carries a link that opens that one report's status to whoever holds it (`GET /r/{receipt}`, the receipt's door, ruling 144; MB-1); a texter is given no link yet (MB-1s), and there is no member session or record (MB-2)."
- Mechanism: append `; route:GET /r/{receipt}`.
- Witness: append `; tests/test_member_door.py::MemberDoor::test_a_MEMBER_holds_her_RECEIPT_from_REPORT_to_CLOSE`.

**J-1.interrupted** (RED → AMBER):
- Capability: replace "There is no member session and no status door beyond J-1.outsider's one narrow read (the verdict-error return), so an interrupted member can only report again (G-A13-a). M-4's rehearsal witnesses that one path: … finds one member read, `GET /api/reports/{report_id}` (J-1.outsider), which answers her report exactly as it answers an id that names no report, so nothing reads it back, and a second report is a second card with the first unchanged." with "Its returning half is built: returning with the link, on any device or day, reads her status (the receipt's door, `GET /r/{receipt}`; ruling 144, MB-1), on a fictional campus and while the operator-session secret is unrotated (J-1.outsider's D-1). Its other half is not: there is no member session, so a link lost before keeping it still leaves only a new report (MB-2's code door is the later cure; G-A13-a). M-4's rehearsal witnesses both: ④ opens her receipt on another client, and her report id at the door is refused exactly as a link that opens nothing; the route census (the route guard's `_resolved()`; HEAD and OPTIONS counted only where they are all a route has) finds no read on the member surface (`/api/reports`), and a second report is a second card with the first unchanged." The Q-13 sentence that follows is kept.
- Columns: `| — |  | n/a |  | RED |` → `| route:GET /r/{receipt} | tests/test_journey_1_member_reports.py::JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG | n/a | evidence/doors/mb1-receipt-door-2026-10-01/DOOR-4818.md | AMBER |`.
- 4819's A2 asked for door 4818's report in the evidence cell. The ledger law also wants the landing's fresh ordinary door's report there, which the hand adds.

**J-1.outsider** (stays AMBER):
- Capability: replace the sentence "The reporter's read (`GET /api/reports/{report_id}`, no session, keyed by the receipt's id — the open queue's existing posture, door 4611 §4) says the report is back, … and is one flat 404 otherwise." with "The reporter's status page (the receipt's door, `GET /r/{receipt}`, no session, keyed by the capability her web receipt carries and never by the report id; ruling 144, MB-1) says the report is back, in the hand's words under ruling 100 and put to the founder to strike or amend; at every other state it says that state, or says it cannot say, in his seated sentences where their slots fill and in the hand's marked drafts otherwise, on a fictional campus only." Then add D-1 verbatim: "Before any real campus: this receipt is keyed by the operator-session secret `SPINE_SESSION_SECRET`, so rotating that secret voids every receipt a person holds; a dedicated receipt key held as current-plus-previous, or a stored per-report token, is owed first (PR-184)."
- The AMBER clause: replace "AMBER because the reporter-facing words await the founder's word and no screen links to the read and no SMS or email carries it; once the card leaves triage the read says nothing (the seated reporter's-return rows are another unit);" with "AMBER because the reporter-facing words await the founder's word (every page carries "DRAFT, not locked"), no SMS or email carries the link (MB-1s), and a campus that is not fictional gets no receipt and the refusal page for every link, so the telling is fictional-only (door 4818's A6);"
- Mechanism: `route:GET /api/reports/{report_id}` → `route:GET /r/{receipt}`.
- This covers 4819's A3 (the two conditions) and A4 ("or says it cannot say").

**Matrix** (`design/ACCESSIBILITY_MATRIX.md`; no test reads it):
- **Row M (`:29`), third cell:** replace "The narrow GET `/api/reports/{report_id}` exists for a wrong not-campus verdict returned to triage. It is not authenticated own-record/appeal UX, and no SPA own-record/appeal route exists." with "The receipt's door, `GET /r/{receipt}` (`report_read` over `api/receipt_door.py`), replaced the narrow GET `/api/reports/{report_id}`: a server-rendered page in D-3's shape that opens one report's status to whoever holds the web receipt's link, on a fictional campus only (ruling 144), with one flat refusal page and one outage page in the hand's words. It is not authenticated own-record/appeal UX: there is no code door to the record (MB-2), no appeal (MB-4), and no SPA own-record/appeal route." The rest of the cell is kept. 4820's A14 also suggests giving it a surface code of its own beside N and O, which is the hand's choice.
- **Row 3.1.1 (`:89`):**
  - Applicability `I/E/C/K/N/O/F and document-like T` → `I/E/C/K/N/O/F, the receipt page under M, and document-like T`.
  - Evidence `S: SPA shell has lang=en; N/O generators show no explicit html language. No page-level AT run.` → `S: SPA shell has lang=en; the N page (`_notice_html`), the O pages (`_email_stop_html`) and the receipt's door (through `ride_back._html`) each open `<html lang=en>`. No page-level AT run.`
  - Verified: `app.py:1281` (`_notice_html`) and `:1415` (`_email_stop_html`) both emit `<html lang=en>`.

## Step 10: the rule-38 carry (`398223c8d`)
- **Source:** C at `e884b36e9`. Each source equalled its committed blob (`git show HEAD:` and `cmp`), and **`cmp` of each copy against its source exits 0 for all 15**.
- **Doors** (`evidence/doors/mb1-receipt-door-2026-10-01/`):
  - `PLAN-DOOR-4740.md` (REFUSED)
  - `PLAN-DOOR-4740-v2-recheck.md` (SAFE)
  - `DOOR-4818.md` (REFUSED)
  - `BYPASS-4819.md` (REFUSED / YES / NO)
  - `DESIGN-4820.md` (SAFE)
- **Makers** (`evidence/makers/mb1-receipt-door-2026-10-01/`):
  - `PLAN-INV-4732.md`, `PLAN-INV-4732-v2.md`
  - `WITNESS-MAKER-4766.md`, `BUILDER-4795.md`
  - the six `CODEX-MB1-*-2026-10-02.md` files
- **The independent verdict is filed under makers, as the brief directs.** The README says it is a check of a proposal.
- **Person-data guard:** `non_fictional_pii` returned `[]` for all 15 sources, all 15 copies and both READMEs. Nothing was withheld.
- **Walls:** a grep for walled path names in the copies printed nothing.
- Each README says what the files are and who wrote them. It says that makers' reports are claims and doors' reports are checks, all made on the old base, and that `ed1a78abb`'s content was never run before this branch.

## Step 11: the appeals route (a note only)
**What MB-1 deletes from main's `app.py`:**
- `:383–402`: the `#:` note, `REENTERED_TRIAGE` (moved to `receipt_door.py`) and `class ReportReadOut`.
- `:522–564`: `@app.get("/api/reports/{report_id}", response_model=ReportReadOut, responses={404: …})`, `def report_read(report_id: uuid.UUID)`, its SQL, `HTTPException(404, "Nothing to tell on this report.")` and the `ReportReadOut` return.
- It replaces them in place with `@app.get("/r/{receipt}", response_class=HTMLResponse, include_in_schema=False)` / `def report_read(receipt: str)` (head `:505–540`).
- It also adds `ReportOut.receipt` and a minting branch in `create_report` (a new SQL statement, `SELECT c.overlay, t.synthetic … JOIN spine.tenants`).

**What `claude/appeals-4976` builds on them.** Its tip is now `127cf5edf` (5073 read `d099d4a21`), and it is on main. All of it lands on the route and model MB-1 deletes:
- `ReportReadOut.state` gains `"contested"` and `"answered"`, plus a `mark` field.
- The route gains `response_model_exclude_none=True`.
- There is a new `NOTHING_TO_TELL` constant.
- `report_read` tells a contest first: `appeal.receipt(cur, tenant_id=…, any_id=str(report_id))`, keyed by the report id **or the appeal id**.
- `ReportOut` gains `receipt_token` (an opaque token stored as its hash, migration 0129), `appeal_id`, `words` and `mark`, and `disposition` gains `"appealed"`.

**What it must re-home onto `GET /r/{receipt}`:**
1. `contested` and `answered` become rows of `receipt_door.status`/`render`, with their words under the DRAFT mark.
2. The un-anchored appeal's read "by the appeal id" has no capability under MB-1. It needs its own receipt (for example `receipt_door.token` over the appeal's report) or its own door.
3. **A choice that is the hand's:** `receipt_token` and MB-1's `receipt` are two capabilities for one report. Appeals door 5050's A7 already names gating the read on the token as a fork with ruling 252.
4. Journey 1 ⑦'s legs and appeals' own journey-1 re-binding.

## Step 12: web and modules (once each, at head `98d3f142b`)
- `npm --prefix web ci`: `added 167 packages, and audited 168 packages in 3s`, exit 0. npm also printed `6 vulnerabilities (2 moderate, 3 high, 1 critical)`; I made no change.
- `npm --prefix web test`, exit 0: `Test Files  11 passed (11)`, `Tests  375 passed (375)`.

| module | result |
|---|---|
| test_member_door | `Ran 6 tests in 31.969s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 69.518s` / `OK` |
| test_deflection_channel | `Ran 12 tests in 26.615s` / `OK` |
| test_disposition_preflight | `Ran 6 tests in 26.564s` / `OK` |
| test_console | `Ran 54 tests in 35.403s` / `OK` |
| test_api | `Ran 23 tests in 76.837s` / `OK` |
| test_migrations | `Ran 10 tests in 0.519s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 46.669s` / `OK` |
| **test_capability_ledger** | **`Ran 3 tests in 0.791s` / `FAILED (failures=1)`**: "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes". By design: the row moves at landing (ruling 125), and §9's rows give `[]`. **The oracle is red until the hand applies them.** |
| test_tenancy_guard | `Ran 11 tests in 30.545s` / `OK` (required, since MB-1 adds SQL) |
| test_fictional_register | `Ran 13 tests in 14.469s` / `OK` |
| test_stranger | `Ran 34 tests in 6.794s` / `OK` |
| test_pii | `Ran 18 tests in 35.524s` / `OK` |

- `tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Containers named 5080: 0. Porcelain: 0.

## Revert, newest first
`git -C <HOME>/Work/.libration-platform-worktrees/mb1-recut-5080 revert 98d3f142b 398223c8d 284e8cb7a 68e10fd35 474625022 1eb503ebb e176afe09 62e7d7e31 38db00f19 33082948d 9eff425d9 a6cd038ac c7464ab08 5e7839e2e aa3d4f281`

Nothing is pushed, so removing the worktree and running `git -C H branch -D claude/mb1-recut-5080` also undoes everything.

## What I did not do, departures and slips
1. **No door ran on this re-cut, and no campaign door has read the cure's bytes.** Every σ red here is a maker's measurement. A fresh ordinary door and a fresh 123/64(b) door are owed.
2. **Not applied:** the ledger and matrix rows (ruling 125 and the brief), the EM-1 docstring resolution (it is drafted above, not committed), and any appeals or FD-1 web composition.
3. **Not run:** U1–U4's witnesses (4818's A2–A3) and the re-drive of 4766's claimed unique σ for the deflection tooth.
4. **Brief facts corrected:**
   - "the 25 witnesses" is four modules together (6+1+12+6), not `test_member_door` alone.
   - Entry (ii) is the route census, not a human-act census.
   - The appeals tip has moved to `127cf5edf`.
5. **Order:** step 10 ran before step 8, so the entries could cite carried paths.
6. **Slip:** my first `test_member_door` run used `cd $W && …`, a `cd` in a command chain. It ran in my worktree, and its result is superseded by the wrapper run beside it. Every later run used a Python `os.chdir` wrapper, which fails closed. One `echo =====` hit zsh's `=` expansion and failed harmlessly.
7. **Network:** `npm ci` fetched from the npm registry, as the brief ordered. There was no git fetch.
8. **Reads outside my worktree:** C, H's untracked journey reports and the old branches, read only (`git show`, `cat`). I wrote nothing outside my worktree and `<scratchpad>/5080/`.
9. **Walled paths:** none opened. Ruling 123's and ruling 235's selection lines are not reproduced anywhere I wrote.

**Branch tip (not pushed):** `claude/mb1-recut-5080` = `98d3f142b09674b487f5176daaf3cfbb2903492c`, built on `a2eed0dfb42a3416b5ef437168285d245d555c81`.

Scratch files are in `/private/tmp/claude-501/<HOME>-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5080/`: the σ logs (`sig-*.log`), the final run logs (`final-*.log`), `ledger/CAPABILITY_LEDGER.drafted.md`, `mf/resolved.py` and `mf/hunk.txt`, `check_landing.log`, and the probe scripts.
