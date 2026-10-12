*Saved verbatim by the orchestrating hand from worker 5061's SubagentHandback message (DOOR-TERM1-b, the ruling-64(b) vantage over TERM-1; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 00:51 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5061: the ruling-64(b) bypass vantage over TERM-1 (maker 5056, branch `claude/term1-correction-hold-5056`, `a2eed0dfb..6ce2bdd04`). I only checked. Nothing was written in W or in any repository, and there was no fetch, push or gate.

**Measured opening (times from `date`, IST).**
- First run: started 20:43:21 on 2026-10-11, ended at the session cut.
- Resumed 00:39:58 on 2026-10-12. Closed 00:48:28.

**The cut came later than S1, and your message says S1.** My capture files exist for sabotages S1 to S6. The S6 captures carry mtimes 21:14 and 21:15. When I resumed, the S6 sabotage was still in my export: `cmp` against my pristine copy failed at `notify/correction.py` "char 20846, line 352", which is S6's line. `worker.py` and `holds.py` compared equal. I restored it ("restored: cmp equal x3"). I then re-exported `6ce2bdd04` and ran `diff -rq` against my working export: exit 0.

**State of W.**
- At resume: HEAD `6ce2bdd0421507f0b49d1dc9fab3d98bab3d4d1a`, `git status --porcelain | wc -l` gave 0, and `docker ps -a … | grep -c 5061` gave 0.
- At close: the same three readings. The scratch `/private/tmp/claude-501/5061/` is deleted (`ls` gives "No such file or directory").

**Method.**
- Exports: `git archive` of `a2eed0dfb` and of `6ce2bdd04`, with the walled pathspecs excluded (`sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*`, `.env`). I confirmed `sheets/` and `founder-lane/` were absent.
- My product-file copies match the committed bytes: sha256 `7b443ba3…` (worker.py), `d83cd9ec…` (correction.py), `7d3eb63e…` (holds.py).
- Witness runs used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5061 PYTHONPATH=<export> python3 -P -m unittest …`, one module per call.
- My driver ran as `python3 -P -E -B` from a separate scripts directory, because `-I` drops the user site where psycopg lives. It imports `test_terminal_organ`'s own fixtures.

## Part 1 — `correction_holds`: its callers, the assertions over it, and the reopened card

**Callers.** I ran `grep -rn correction_holds` over packages, web/src, tools, evals, scripts and verifier on both exports. I also grepped every `notify.correction import` form, to catch an aliased import.
- On main, two calls:
  - `worker.py:1371` (`_corrected`);
  - `console/holds.py:310` (`read_holds`, only when `card[1] == "reopened_for_correction"`).
- At the tip, three calls:
  - `worker.py:1371`;
  - `worker.py:1543` (new, in `_terminal`);
  - `console/holds.py:316` (now on any base).
- Only `worker.py:271` and `console/holds.py:96` import the function.
- `read_holds` is called by `api/console_api.py:1427` (GET holds) and `console/disposition_read.py:100`, the same on both sides.
- The web hits are the JSON field name, not the function.

**Pre-existing assertions: none removed or loosened.** I walked every assert*/fail* call and bare `assert` with `ast` in 13 modules: test_confession, test_console_holds, test_correction, journeys 1–5, test_lifecycle, test_living_loop, test_store_terminal_holds, test_terminal_organ and test_verification.
- Every module is sha-equal on main and tip, and every assertion set is identical, with removed=0 and added=0. For example, test_terminal_organ has 204, test_living_loop 303 and test_confession 248.
- "pre-existing test modules whose bytes differ: []". The only modules new at the tip are `test_ac15_worst_night.py` and `test_terminal_correction_hold.py`.
- The maker's claim that no existing assertion changed holds.

**The drive.** I ran eight reopened-card scenarios on both exports. Ids were normalised to roles or tokens in order of first appearance, and I kept every snapshot whose base is `reopened_for_correction`.
- Result: `cmp` exit 0; sha256 `e468f339c0f0bf509dca5d9bf2f073a26631f339afb439c18da497f05f1ec1d7` on both sides.
- The holds on both sides:

| scenario | holds on main and tip |
|---|---|
| P1a | `returns_to_triage` |
| P1b | `reopen_not_sealed` |
| P1c | `awaiting_confession`, no id, 0 |
| P1d | `awaiting_confession`, with id, 1 |
| P1e | `awaiting_confession`, no id |
| P1f | `correction_not_sealed`, no id, 1 |
| P1g | `[]`, and the card is in `_corrected` |
| P1h | `last_inch_open`, 1 |

- The terminal outputs and `_corrected` membership are identical.
- Main and tip differ only after the card has left the reopen base. On P1a (now `triaged`), main's raw read gives `[(awaiting_confession, None, 0)]` and the tip gives `[]`. On P1g (now `resolved`), main's first list is `[corr]` and the tip's is `[]`. Main's `read_holds` showed `[]` for both anyway, and main never asked this read at the gate.

**A never-reopened card.**
- N1, a clean `active` card: the tip gives `([], [])` and the card resolves. Main's raw read gives `([], [reopen_not_sealed])`, but main never consulted it there.
- The shared rules still hold a never-reopened card: see G0, G1, G2, G3, G5, G9 and G10 below.
- One correction to the brief's wording: `returns_to_triage` was already gated on the reopen base on main. Its `BACK_TO_TRIAGE` select (`correction.py:341–346`) is unchanged. The new `reopen` read gates `reopen_not_sealed`, the id-less `awaiting_confession` and `since`.

## Part 2 — the gate (driven on the tip, main for comparison)

| case | tip | main |
|---|---|---|
| G0 sealed, unconfessed | held `awaiting_confession <corr>`, stays `active` | resolved; chain `correction.issued` → `card.proof_finalized` |
| G1 staged correction (no event id) at the read | held `correction_not_sealed None`, stays `active`; control resolved | both cards resolved |
| G2 quarantined (no `_actor`) | held `correction_unreadable None` | resolved |
| G3 confession ended, harmed person `failed` | held `last_inch_open <corr>` with 1 open task; after a named human resolves it, resolves | resolved at once |
| G4 fully confessed, harmed person reached | **resolved** | resolved |
| G5 confession expired, row unsent | held `never_sent <corr>` on 2 beats running | resolved |
| G6b close leg: `(active, work_done, protect_complete)`, real lapsed ask, sealed unconfessed harm correction | **closed `closed_unverified`**; chain `correction.issued` → `verification.unobtainable`; its own read then says `awaiting_confession <corr> 1` | closed, the same |
| G7 non-harm correction (`harmed_recipients` []) | resolved | resolved |
| G8 correction staged after the gate's read (the `verify_export` seam) | **resolved**; chain `correction.issued` → `card.proof_finalized` | resolved, the same |
| G9 pending card, correction staged | held `correction_not_sealed None`, stays pending | sealed |
| G10 untied confession, harmed person `failed` | held `last_inch_open None` | resolved |

- G6 with `ride_back.closable` mocked gave the same result. G6b used no mock: the real `closable` named the card (`True`).
- The lawful pass that main allowed (G4) still passes.
- The close leg (G6b) still closes over an unconfessed harm. That is B1.

## Part 3 — sabotages in the tip export

Witnesses: W1 = `test_terminal_correction_hold` (2 tests), W2 = `test_ac15_worst_night` (3 tests), W3 = `test_terminal_organ` (28 tests).

Baselines on the unmodified tip:
- W1: `Ran 2 tests in 45.043s` / `OK`.
- W2: `Ran 3 tests in 152.961s` / `OK`, with `[AC-15] 48 named assertions: 27 measured, 21 not-applicable by citation (interleavings run: AFTER, AT, BEFORE)`.
- W3: `Ran 28 tests in 63.033s` / `OK`.

After every sabotage I restored the files and ran `cmp`; each printed "restored: cmp equal x3".

| id | form | witness | result |
|---|---|---|---|
| S1 | hold moved to after `commit_action` (just before `pending.append`) | W1 / W2 | RED `'resolved_pending_proof' != 'active'` (failures=1) / RED at BEFORE and AT: `409 != 200 … /confessions: … is 'resolved_pending_proof'` (failures=2) |
| S2 | read keyed on `resolved_pending_proof` only | W1 / W2 | RED active leg (failures=1) / RED `no lost obligation` at BEFORE and AT (failures=4) |
| S3 | gate drops holds with no correction id | W1 / W2 | **GREEN** (2 tests, 28.945s) / RED at AT only (failures=2) |
| S4 | gate check off (`if False and owed`); console read still widened | W1 / W2 | RED (failures=2) / RED (failures=4) |
| S5 | gate drops the reach holds | W1 / W2 | **GREEN** / RED at BEFORE and AT: "at 'the confession ended by a named human' the card was resolved with a harmed resident neither reached nor walked to" (failures=2) |
| S6 | `reopen … and False` (a reopened card loses the reopen-only holds) | W3 / W1 | RED (failures=3): F1b `returned 1 != 0`; B4 `[] != ['f71df8b1-…']`; only-CNC `[] != [(None, 'awaiting_confession', 0)]` / GREEN (W1 drives no reopened card) |
| S7 | `reopen = reopen or reopened is not None` ("ever reopened") | W3 / W1 / W2 | **GREEN / GREEN / GREEN**: survives all three (over-holds; the deadlock direction) |
| S8 | the race the maker names: a correction staged after the read (seam, no code change) | W1, W2 on the tip | both green while G8 seals over the correction: **not covered** |
| S9 | console read put back to reopened-only | W1 / W2 | RED `[] != [(…, 'awaiting_confession', 1)]` (failures=2) / GREEN |
| S10 | gate read for `active` only | W1 / W2 | RED pending leg (failures=1) / GREEN |
| S11 | gate drops `correction_unreadable` | W1 / W2 | **GREEN / GREEN**: survives both |

What this means:
- Each TERM-1 leg has its own signal (S9, S10).
- AC-15 alone carries the staged case (AT) and the reach case.
- Nothing witnesses an unreadable or untied hold at the gate.
- A once-reopened card off the reopen base is not pinned clear.

## Part 4 — the `None` detail

No reader shows it to a human on a console. Where it appears:
- `None` is the worker's own string: `f"{h['reason']} {h['correction_event_id']}"` at `worker.py:1546–1549`. It appears for staged, quarantined and untied-reach holds (G1, G2, G9, G10), not only staged ones.
- Its only reader is `_log_beat` (`worker.py:2308–2319`), which writes a JSON operator log line. A search for `"held"` across packages and web/src found no other reader.

What the console reads instead:
- The console read's `CorrectionHold.correction_event_id` is `str | None` (`holds.py:181`), so the API carries JSON `null`, not the word "None".
- `Holds.tsx` uses `correction_holds` only as an array check (:617) and as a length test for the calm line (:647). It never renders the items.
- `LateDisposition.tsx` validates the array (:51) and renders only the counts of unserved, in-flight and open tasks.
- `disposition_read.py:100` passes `read_holds` through unchanged.

## BLOCKING

**B1. A gate card still closes over an unconfessed harm correction, through `_terminal`'s close-unverified leg.** The new hold sits only inside the `rows` loop (`worker.py:1533–1550`). That loop selects `resolve = 'verified_resolved'` (`:1522–1528`). The cards that `ride_back.closable` names (`:1531`; `ride_back.py:498–505`, whose SQL reads base, resolve, protect and the newest ask's state, and no corrections) never enter that loop. They go straight to `moves` as `close_unverified` (`:1612–1615`), whose statespec guard reads no corrections either (`statespec/model.py:316–317`).
- Driven with no mock (G6b): an `active, work_done, protect_complete` card with a real lapsed ask and a sealed harm correction naming one fictional resident. The tip's beat returned `{"closed": 1, "held": []}`. The card reads `closed_unverified`, its chain carries `correction.issued` and then `verification.unobtainable`, and its own holds read now says `awaiting_confession <corr> 1`.
- This is the failure class AC-15 names: its `TERMINAL_SEALS` include `verification.unobtainable`.
- It contradicts the tip's own docstring at `worker.py:1477–1483`: "A card at the gate, `active` or `resolved_pending_proof`, on which a harm correction stands unconfessed … neither moves nor seals."
- It is not a regression: main closes the same card the same way. But it is the brief's blocking case word for word ("a gate card that still closes over an unconfessed harm"). In bypass terms, the unit's new check has a sibling path in the same function that goes around it.
- The cure is the hand's to dispatch. One way: ask the same `correction_holds` of every card in `closing`, hold it at layer `correction`, and add a witness leg with a lapsed ask. Another: narrow the unit's claim. The second leaves this blocking condition met.

## Advisory

- **A1. The read-before-seal race is open and unwitnessed (G8 / S8).** A harm correction staged during the export/verify window folds ahead of `card.proof_finalized`: the tip's chain reads `correction.issued` then `card.proof_finalized`.
  - The maker named it (P2 candidate, `ponytail:` comment). It is the same after-read ceiling the reopened return already documents in `correction.py`'s A6 paragraph.
  - Neither witness covers it: AC-15's AT is after the fold and before the read.
- **A2. Witness gaps at the gate.**
  - S11 (dropping `correction_unreadable`) survives both witnesses.
  - S3 is caught only by AC-15 AT; S5 only by AC-15.
  - The tip does hold the quarantined and untied shapes (G2, G10), but nothing pins that. Gate legs for those two shapes would close the gap.
- **A3. S7 survives W1, W2 and W3.** No witness pins that a card reopened once and now off the reopen base reads clear at the gate. The tip is right (P1a post-return gives `[]`). The mutant over-holds, so this is a deadlock risk, not a pass.
- **A4. Indefinite holds on cards that were never reopened.** `never_sent` (G5: two beats held), `no_last_inch` and `reach_unreadable` now hold `active` and pending cards indefinitely. This is stricter than main, not a bypass. It is the maker's finding 2, and what those people are owed is ruling 100's question for the founder.
- **A5. Precision on "three reopen-only holds".** `returns_to_triage` was already base-gated on main; the change re-keys two holds plus `since` (Part 1).
- **A6. The `None` in the log line.** The detail "correction_not_sealed None" or "last_inch_open None" reaches only the operator log (Part 4). It is cosmetic. The docstring's phrase "each hold's reason and correction id" is not true for id-less holds.
- **A7. No register entry was written.** No file under `tools/`, `evals/`, `scripts/` or `.github/` changed (numstat: 3 product files, 2 new tests, the map), and no test assertion changed. Whether the product's terminal gate counts as a "gate" under rulings 64 and 89 is for the hand to classify; I did not decide it.

## Could not verify

- The two-process window between `_corrected`'s selection and the new base read inside `correction_holds`. I read it only: a stale `reopen=False` can only empty the holds, and the engine's `expect_base="reopened_for_correction"` would then refuse at `guard`. I did not drive it.
- G6b and the TERM-1 witness stage the correction row directly, in `issue_correction`'s payload shape. I did not post it through the HTTP corrections route for a `work_done` card. That route has no base check, per `issue_correction` (`correction.py:37–105`, read) and `test_terminal_organ`'s B3 docstring.
- G8 uses a seam: `worker.verify_export` patched, the same seam the F4a test uses. It is not a real concurrent writer.
- I did not run the web tests, the full suite, the oracle, or any module outside the brief's list.
- Whether the close-unverified leg is inside the unit's intended scope is the hand's reading. I applied the brief's blocking criterion.
- Token cost was not measured.

REFUSED
