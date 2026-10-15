*Saved verbatim by the orchestrating hand from door 5063's round-8 SubagentHandback message (DOOR-APPEALS-a round 8 under §4.8b, the ordinary door over the appeals' round 9, `f96b80351..3ccfd87c5`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:49 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063, round 8 under §4.8b: ordinary door over the appeals' round 9 (`f96b80351..3ccfd87c5`, branch `claude/appeals-recut-4976`)

Worker 5063, report-only. I built none of this. I edited, committed, pushed and fetched nothing, ran no `gh` and no gate, and touched neither H nor another worker's container. All writes went under `<scratchpad>/5063/r8/`. Times are IST from `date`: I started at 17:39:59 and closed at 17:48:04 on Tue Oct 13 2026.

**Verdict: SAFE.**
- My round-7 A1 is cured: a database fault on the seal's connection now still gets her the deflection page.
- 5064's A1 is witnessed.
- My round-7 A2 is written down, though not beside the seal call itself (A1 below).
- Journey 1 and its contract did not move, so my signature stands.

## Measured opening and close

- **W:** HEAD `3ccfd87c57c1a5c38475c85ae5f15911a440f864` at 17:39:59 and at 17:48:04. `status --porcelain --ignored` printed 0 lines at both times.
- **The delta:**
  - `f96b80351` is an ancestor, and `rev-list --count` gives 4.
  - `4 files changed, 126 insertions(+), 3 deletions(-)`. Each commit's numstat equals the maker's table.
  - Walled paths: 0.
  - Journey 1 and `tools/stranger_sources.json` are unchanged (`git diff --quiet` rc=0). Journey 1's sha256 is still `754072608c3c…`, and `check_source` on the indexed tip gives PASS.
- **Containers named 5063:** 0 at the start and 0 at the close. I removed my own after the runs.
- **The export:**
  - `git archive 3ccfd87c5` excluding `sheets`, both lanes, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`: 0 walled names, 1,781 files, plus an indexed copy.
  - The manifest at the close shows 0 non-OK files and 0 `__pycache__` directories.
  - Every sabotage was restored from `git show 3ccfd87c5:<path>`, and `cmp` gave rc=0 each time.
  - Both copies and the tar are deleted. The logs stay in `s/`.
- **No receipt printed:** 0 receipt-shaped strings across my 12 logs. No walled path was opened.

## Mandate, item by item

**1. My A1 (`8c54027eb`).**
- **The diff, read whole.** Around `deflection_rendered` the catch is now `except (HTTPException, psycopg.Error)`, followed by `pass`, and the route still returns the deflection page. Three docstring sentences are added. Nothing else in the route moved.
- **The witness, red against HEAD's catch** (`except HTTPException:` restored): RED `AssertionError: Tuples differ: (500, 'Internal Server Error') != (200, "<!doctype html>…[673 chars]ml>")`. Restored, it passes inside the module run.
- **My round-7 fault, re-driven on the tip** (the route's second connection raises `psycopg.OperationalError`; `drive.py`):
  - 2 connections asked; status 200;
  - the page leads with "If this is an emergency, call 911 or campus safety now.", then the heading "If someone may be in danger, call 911 now", and its last line is "We received what you said, and the campus will see it too. DRAFT — not seated";
  - no receipt in the page;
  - MB-1's header set;
  - (appeals, seals, card) is `(1, 0, 'received/engaged')`;
  - the page is byte-identical to the no-fault control's. That control sealed 1 and moved the card to `contact_attempted`.
- **The docstring's claims are true:**
  - **"The next sweep on main does not take it."** A sweep on this tip after the fault gives episodes `[]` and pages 0. By my round-2 reading, J6's unlanded pass 1c predicate (`engaged`, a `member_web` report, no `contact_attempted` or member-web seal) is what takes it. That is ruling 246's lane.
  - **"A fault during `status` answers the outage page."** With `receipt_door.status` raising after the contest committed: 503, byte-equal to `receipt_door.unavailable_page()`, safety line first, and the card left `(1, 0, 'received/engaged')`.

**2. My A2 (`805692e93`).**
- **The words.** The sentence is exact in `receipt_door.py`'s module docstring: "The server seals as it composes the page: the seal records that the deflection was SENT, not that she saw it, and no record may read it as "she saw the guidance"". The round-9 note says the same in lower case ("sent").
- **The placement.** It sits in the paragraph that describes the route's seal, in `receipt_door.py`. The seal call itself is in `app.py` (`_contest_from_page`), whose comment and route docstring do not carry it (A1).

**3. 5064's A1 (`933187945`).**
- **The closed-card case:** the emergency witness now drives a `closed_not_campus` card. It gets the deflection page byte for byte, `[(0, 'closed_not_campus/none')]`. My drive agrees: `(1, 0, 'closed_not_campus/none')`.
- **D5 re-driven** (a `redirect.deflection_sealed` inserted on the callback's 409): RED `AssertionError: Lists differ: [(1, 'closed_not_campus/none')] != [(0, 'closed_not_campus/none')]`.

**4. The multisets and the note.**
- **test_appeals by my AST walk:** 193 → 200, with 0 removed and 7 added.
- **The register is append-only:** +42/−0, and the tip's first 1,533 lines `cmp` equal.
- **Quotes:** the note quotes "**Verdict: SAFE. My round-6 B1 is cured.**" (`DOOR-APPEALS-a-r7-5063.md`) and "**Verdict: SAFE, and RULING 123: NO.**" (`DOOR-APPEALS-b-r7-5064.md`). Each is exact (`grep -F` gives 1).
- **The revert line** (this round's four, then round 8's three) matches `rev-list` newest first.

**5. Modules,** one per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5063 PYTHONPATH=<export or indexed copy> python3 -P -m unittest …`:

| module | result | wall (IST) |
|---|---|---|
| test_appeals | Ran 42, OK | 17:42:49–17:43:33 |
| test_member_door | Ran 6, OK | 17:43:33–17:43:57 |
| test_journey_1_member_reports | Ran 1, OK | 17:43:57–17:44:21 |
| test_journey_5_verifier_establishes | Ran 1, OK | 17:44:21–17:44:45 |
| test_deflection_channel | Ran 12, OK | 17:44:46–17:45:09 |
| test_human_act_actor | Ran 10, OK | 17:45:09–17:45:38 |
| test_api | Ran 23, OK | 17:45:38–17:46:36 |
| test_suite_integrity | Ran 6, OK | 17:46:36–17:47:20 |
| test_fictional_register (indexed) | Ran 13, OK | 17:47:20–17:47:35 |

- **Totals:** 9 modules, 114 tests, all OK.
- **The map:** `archmap --check` printed "byte-equal to regeneration".
- **Person-data:** one `git diff --no-renames --text -U0` per path gives 4 paths and **126 added lines** (42 / 13 / 3 / 68), with 0 line hits and `joined []`.

**Ruling 123:** journey 1's bytes did not move, so my signature at `754072608c3c362de18dc1012e740428e37100d13335e8f91b8d408a78526a5d` stands on this tip. Journey 5 also did not move, and my signature over it stands too.

## BLOCKING

**None.**

## Advisory

- **A1. The "sent, not seen" sentence is not beside the seal call.**
  - It lives in `receipt_door.py`'s module docstring.
  - The seal is made in `app.py`'s `_contest_from_page`, whose comment reads only "the member page's own seal, at this render (§5.8)", and the route's docstring says it "seals that render exactly as the member page's callback does".
  - One line at the call would put it where a reader of the seal looks. Words only, and no new DRAFT words.

## Could not verify

- **CI's oracle:** I ran Python 3.14 only, never CI's 3.12, and neither the full oracle nor the shards.
- **The faults:** both were simulated in-process (the second connection, and `status`). A real database fault at those instants was not reproduced.
- **J6's pass 1c taking the unsealed card:** by reading only; it is unlanded.
- **A real browser:** not used. No web file moved.
- **Door 5064's read:** not observed. W's bytes did not change.

SAFE
