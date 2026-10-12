*Saved verbatim by the orchestrating hand from worker 5068's SubagentHandback message (DOOR-CHAIN1-a, the ordinary door over CHAIN-1 at f0298b8bc; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:58 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5068: CHAIN-1, "the campus is anchored" (maker 5038), branch `claude/chain1-campus-anchor-5038`, `a2eed0dfb..f0298b8bc`

The harness refuses report files, so this report is a message. All times are IST, read from `date`. I chained nothing with `&`, used no `cd`, and wrote nothing in W or in H. The export of `f0298b8bc` was at `/private/tmp/claude-501/5068/x`, as the brief named it. I checked it for walled paths: `tar -tf` piped through a grep for sheets/, founder-lane, sealed-lane, DOSSIER, ANSWERS and .env counted **0**. I deleted the export at the end. My logs, probes and sabotage files are in `<session scratchpad>/5068/` (`logs/`, `probe/`, `sab/`).

## Measured opening and close
- **Opening, 00:52:53.**
  - W HEAD: `f0298b8bc91be2d8ab06f55308d52772be4f6d0d`, branch `claude/chain1-campus-anchor-5038`.
  - `git status --porcelain`: 0 lines.
  - `docker ps -a --format '{{.Names}}' | grep -c 5068` returned `0`. Other containers were present: pg-5059, -5001, -5023, -5063, -4956, -5025 (up) and -1019, -732 (exited).
- **Close, 01:55:02.**
  - W HEAD unchanged; porcelain 0 lines.
  - `find W -newermt '2026-10-12 00:52:00'` (outside .git) printed nothing. W's ignored `__pycache__` files are dated no later than 10-11 20:36, so they are not mine.
  - H's porcelain equals the session-start snapshot: M `session/HANDOFF_LOG.md` plus the four untracked paths.
  - The 5068 container count was `0` at the close.
- **Disclosures.**
  - I ran 25 of the 26 modules with `PYTHONPATH=<export>`, not `PYTHONPATH=W`. The export is byte-identical to the tip outside the walled paths, and this way nothing executed against W.
    - `test_fictional_register` needs `git ls-files` and ran with `PYTHONPATH=W`, read-only. W's porcelain was still 0 afterwards.
    - Within its own process that test scans tracked files, sheets/ included, as every gate run does. I printed only its summary lines.
  - Five modules that start no database ran beside the long `test_governed_handoff` run: migrations, suite_integrity, landing_control, fictional_register and stranger.
  - The forge, phantom and cost probes are my own. They are scoped to items 2, 3 and 6.

## Items

**1. Commits, numstat, walls, the re-binding.**
- `git rev-list --count a2eed0dfb..f0298b8bc` returned **14**, with no merge commits.
- `git diff --numstat` matches the report's table row for row:
  - ARCHITECTURE_MAP.md 2/1
  - CHECKER_CHANGES.md 23/0
  - export.py 7/2
  - verify.py 28/3
  - anchor.py 28/5
  - test_chain_campus_anchor.py 264/0
  - worker.py 17/6
  - stranger_sources.json 1/1
  - EXPORT_FORMAT.md 37/4
  - README.md 4/1
  - verify_libration_export.py 24/2
  - Total: "11 files changed, 435 insertions(+), 25 deletions(-)".
- All 11 sha256/16 values match the table, for example worker `f030d77b7a9d45b9`, CLI `5d1d3bc0c9acd928` and verify `caef40573ce4b6b0`.
- **The migration.** `638008a3e` adds `db/migrations/0130_the_campus_is_anchored.sql` (+38) and `fb7da8b05` deletes it (−38). No `db/` path is in the diff.
- **No walled path and no sealed path** is in the diff. I checked against `tools/session.py` `SEALED` (:108–121).
- **One digest moved.** `verifier/verify_libration_export.py` went from `8efda8b7…5d5f049`, which is `shasum` of main's CLI, to `5d1d3bc0…261746`, which is `shasum` of the tip's CLI.
  - The in-branch intermediate `d5a0a110…` equals the CLI's hash at `d140fa9e8` and `4ff30ff86`.
- **The refusal was recorded first, both times**, in the maker's logs:
  - `cs-refused.log` (mtime 19:43:13: `Refused: source differs from reviewed contract: verifier/verify_libration_export.py`), then `cs-pass.log` (19:43:30), then commit `4ff30ff86` (19:43:41).
  - `cs-refused-2.log` (19:56:29), then `cs-pass-2.log` (19:56:42), then `cb7e55774` (19:56:54).
- **I re-derived it on the export.**
  - `stranger.check_source()` printed `check_source: PASS` (exit 0).
  - With main's `stranger_sources.json` swapped in, the same call raised `Refused: source differs from reviewed contract: verifier/verify_libration_export.py`. I restored the file and `cmp` exited 0.
- **Ruling 123's second door is separate.** Its question, "does this bind unreviewed bytes or weaken the instrument?", is not answered here, and neither is the 64(b) bypass question.

**2. The chain organ, and the ceiling driven.**
- **The organ's code.**
  - `worker.py::_unanchored_cards` drops `e.card_id IS NOT NULL` and returns `None` for a card-less group.
  - `anchor.py::checkpoint_card(card_id=None)` selects `card_id IS NULL ORDER BY seq`. It writes leaves `(tenant_id, tenant_id, event_id, leaf)`.
  - 0002:228–234 defines `card_merkle.card_id uuid NOT NULL`, PK `(tenant_id, card_id, event_id)`, with no foreign key to cards.
  - A card's SQL is byte-identical to main's. No index changed, because there is no migration; see A9 on "its index".
  - The `ponytail:` naming the nullable-key road is in `checkpoint_card`'s docstring.
- **The ceiling, as the owner in one rolled-back transaction** (`probe_ceiling.py`, `logs/ceiling.log`; session `('postgres', True)`).
  - I inserted card C with `card_id = tenant_id` at the gate, staged one event for it, and folded it together with the card-less revocation.
  - `_unanchored_cards` returned `['00000000-0000-4000-8000-000000000001', 'None']`. The organ groups by the events' own card_id.
  - I anchored C alone. Leaves keyed (T1, T1), counted as campus-event leaves and C-event leaves, were `(1, 1)`, and `_unanchored_cards` returned `[None]`.
    - Both verifiers then refused the unanchored revocation even though C was anchored. In-tree: `ok=False layer=coverage … event seq 3 (card None)`. CLI: `RED [coverage]: event seq 3 rides under no verified checkpoint`.
    - Both printed `anchored: card None` and `anchored: card 00000000-…0001` as separate groups.
  - `_seal`, the chain organ, reported `anchored: 1`, and the leaf counts became `(2, 1)`.
    - Both verifiers were GREEN: `3 anchored card(s); all 4 events covered`.
    - `_terminal` returned `{'resolved': 1, 'returned': 0, 'held': []}`, and card C read `('resolved', 'verified_resolved')`.
  - I then folded a new C event without anchoring it. Both refused it at merkle: `card 00000000-…0001: a card_merkle leaf does not match`.
  - After the rollback, card C had 0 rows.
- **The phantom variant** (`logs/phantom.log`): no `spine.cards` row, only staged events carrying `card_id = tenant_id`. Staging accepted them, and every result above repeated identically.
- **The maker's fail-safe reading holds on every path I drove.** The groups are kept apart by the events' card_id, and each needs its own signed root. The shared key's only visible effect is that the (T1, T1) leaf set mixes both groups. No product reader keys on it: the worker joins by event_id, and the export selects the whole tenant.

**3. Both verifiers: one rule.**
- **The added code lines are identical** in both files except for the set's name (`verified_cards` in-tree, `verified` in the CLI). I diffed the added non-comment lines (`rule-intree.txt` against `rule-cli.txt`); only the docstring prose differs. The shared lines:
  - `under_campus(e)`: `card_id is None` and `event_id` is a string in `leaves_by_card.get(e["tenant_id"], {})`.
  - The `elif under_campus(e)` grouping under `None`, with leaves re-keyed to `None`.
  - The COVERAGE clause `or (e["card_id"] is None and not under_campus(e))`.
- **The rule's words are kept.** In-tree, `# (e) COVERAGE — nothing rides unanchored, and something WAS anchored.` is unchanged (verify.py:560; main :538). The CLI's `Nothing rides unanchored.` is unchanged at :46.
- **The export is not scoped down.** `export.py`'s diff is docstring-only. `export_card` still selects the whole tenant's events, card_merkle and checkpoints.
- **The GREEN count includes the campus.** It is documented at EXPORT_FORMAT.md:610–611 and verify.py:52–53. Driven: `GREEN: 2 anchored card(s)` for one card plus the campus.
- **My forgery probe** (`logs/forge.log`) took an honest export carrying one unanchored card-less event and forged it four ways. Nothing came back GREEN in either verifier:
  - Honest: RED coverage, in-tree and CLI.
  - F-a, a campus leaf forged for that event: RED merkle, `card None: no checkpoint whose root_hash is this card's Merkle root`.
  - F-b, plus a checkpoint row over the forged root carrying a real token: RED timestamp.
  - F-c, its leaf filed under a card's key: RED coverage.
  - F-d, the event relabelled into the card: RED canonical.

**4. The witnesses and the sabotages** (run by a driver that swaps files, runs, restores and `cmp`s; every restore printed `restored+cmp OK`).
- **Witness 1 on main's product code** (worker, anchor, verify and the CLI from `a2eed0dfb`):
  - `FAILED (failures=1)`, `Ran 1 test in 26.377s`.
  - `'detail': 'event seq 1 (card None) is covered by no verified checkpoint — it cannot ride inside a green proof\n…'`, `'layer': 'coverage'`.
- **Witness 1 on the tip** (`probe_w1.py` runs it unchanged and tees the CLI): `Ran 1 test in 34.812s OK`. The card resolved.
  - CLI rc 0: `GREEN: 2 anchored card(s); all 35 events covered and verified against your CA bundle(s) (head pinned and reached)`.
  - It printed `anchored: card None at …` and `anchored: card 0a5b6338-…`.
  - The judged export's only card-less event is `emergency_handoff.artifact_ratified` at seq 1, `card_id None`.
- **Witness 2 at the tip passed in the module run.** It asserts three things:
  - The revoked-after-checkpoint event is refused at `coverage` by both verifiers while `anchored: card None` shows.
  - The next signed beat heals it (`anchored == 1`).
  - A card's unanchored event is refused at `merkle` by both.
- **S5, the organ back to cards only:** `FAILED (failures=2)`, `1 != 2 : the chain organ did not anchor the card AND the campus`. Witness 1 held at coverage.
- **S6, campus leaves read under `None` in-tree:** `FAILED (failures=2)`, `the control: card and campus anchored: event seq 1 (card None) is covered by no verified checkpoint`. Witness 1 held.
- **S7, mine: the CLI's clause dropped alone:** `FAILED (failures=1)`, `0 != 1 : GREEN: 2 anchored card(s); all 3 events covered…`. Witness 1 stayed green. This is the same σ as the maker's S2; the brief named it.

**5. Modules, each run once** (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5068 … python3 -P -m unittest`, one per call). All 26 are OK; `awk` over the logs gives 520 tests and 0 FAILED lines.

| module | result |
|---|---|
| test_chain_campus_anchor | Ran 2 tests in 68.036s OK |
| test_proof_verify | Ran 19 tests in 46.149s OK |
| test_proof_export | Ran 2 tests in 26.223s OK |
| test_proof_merkle | Ran 1 test in 30.048s OK |
| test_proof_chain | Ran 1 test in 31.810s OK |
| test_third_party_verifier | Ran 26 tests in 58.807s OK |
| test_terminal_organ | Ran 28 tests in 40.805s OK |
| test_living_loop | Ran 20 tests in 59.528s OK |
| journeys 1/2/3/4/5 | Ran 1 test each in 33.681s / 33.286s / 37.576s / 41.721s / 27.573s, each OK |
| test_governed_handoff | Ran 91 tests in 806.668s OK |
| test_governed_handoff_races | Ran 57 tests in 541.758s OK |
| test_worker_seams | Ran 19 tests in 140.466s OK |
| test_process_export | Ran 1 test in 41.133s OK |
| test_landing_control | Ran 46 tests in 56.729s OK |
| test_verification | Ran 47 tests in 244.356s OK |
| test_workorder | Ran 76 tests in 31.426s OK |
| test_stranger | Ran 34 tests in 7.026s OK |
| test_migrations | Ran 10 tests in 0.465s OK |
| test_schema_immutability | Ran 5 tests in 28.110s OK |
| test_tenancy_guard | Ran 11 tests in 26.214s OK |
| test_suite_integrity | Ran 6 tests in 42.637s OK |
| test_fictional_register (W) | Ran 13 tests in 15.311s OK |

Other checks:
- `archmap.py --check` printed `ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0, on the export with `-I -B` and on W with `-P -B`.
- `check_source` printed PASS (item 1).
- `non_fictional_pii` over the added lines: `added lines scanned: 435; hits: 0`. The only phone shape is `555-0142`.
- The 5068 container count is 0.

**6. The maker's open findings.**
- **The GREEN wording** is A5.
- **The cost, measured with `probe_cost.py`.** It runs test_living_loop's 20 tests unchanged, counting `checkpoint_card` calls per `worker.beat`.
  - Tip: `beats=54 beats_with_signer=12`, `checkpoints sealed=22 of which campus=0`, per signed beat `{0: 2, 1: 6, 2: 3, 10: 1}`.
  - Main's code: identical.
  - The living-loop campus has no card-less event at a signed beat, so CHAIN-1 adds **zero** checkpoints there.
  - Where card-less events exist, the witness itself asserts the added cost: 2 on the first signed beat (test_chain_campus_anchor.py:199), then 1 on the re-anchor (:239). See A6.
- **The register collision.** Gate A's branch has `## 32 ·` at `CHECKER_CHANGES.md:727` (`claude/gate-a-fake-4957` at `1868dfc07`), and CHAIN-1 has `## 32 (provisional)` at the same line. See A7.

## BLOCKING
**None.**

## Advisory
- **A1. CHAIN-1 builds a second design for a capability that is already ruled, plan-doored and built (TH-1, under ruling 158), and none of CHAIN-1's records says so.**
  - **Ruling 158** is `exchange/RULINGS_2026-09-30.md` "## 158" (Q37). It lifted the PR-63 hold "for a fresh plan": "plan, plan door, witnesses red first, build, ordinary and bypass doors, and the verifier's re-binding under your ruling 123".
  - **TH-1's record.** `exchange/HANDOFF-2026-10-01-usage-limit-stop.md:33` reads "TH-1 whole-campus proof (door 4760 SAFE…)". Its line 170 reads "TH-1 — BUILT; ordinary + bypass doors owed; lands after the held fix" (maker 4823, tip `8db17903`).
  - **TH-1's branch.** `claude/th1-whole-chain-build-4823` sits at `8db17903f`, locally and on origin, and is not an ancestor of `a2eed0dfb`. Its diffstat against merge-base `e1273607a` covers 17 files.
    - Those include every product and verifier file CHAIN-1 touches: export.py, verify.py, anchor.py, worker.py, EXPORT_FORMAT.md, README.md and the CLI.
    - They also include `db/migrations/0129_the_chain_has_a_head.sql`.
    - Its format section "Added 2026-10-01 — a stamp over the chain's head: `chain_checkpoints[]`" names the same gap: the handoff's card-less records failing COVERAGE.
    - Its `_unanchored_cards` keeps `e.card_id IS NOT NULL` (around worker.py:1228 at `8db17903`). CHAIN-1 removes it.
  - **CHAIN-1's records are silent on it.** A grep for `158`, `PR-63` and `TH-1` over the maker's report, STATE-2026-10-11's 19:30 and 20:56 sections, the branch diff and register entry 32 printed nothing. This session's `INV-E-op2-plan.md:84` does list TH-1 as an unlanded branch claiming 0129.
  - **The process gap.** I found no plan door for CHAIN-1, and witness 2 was written after the cure.
  - **This does not block.** It is not a behaviour or security defect of these bytes (ruling 89). Which unit carries the capability, or how two coverage paths would compose, is the hand's to decide. Departing from 158's ruled path is a fork for the founder.
- **A2. The held per-card verifier fix touches the same files and the same contract line.**
  - That fix is `0b93ebd67` (rulings 176, 193 and 194). It is not an ancestor of main, and it changes both verifiers and the CLI's line in `tools/stranger_sources.json`.
  - Ruling 194's list (RULINGS_2026-09-30.md) also names TH-1's CLI re-binding.
  - Whichever of these lands after another must re-bind the CLI digest again under ruling 123.
  - The held fix drops the second sort (`card_events.sort`). CHAIN-1's campus group is filled while walking the already-sorted `events`, so that premise also holds for the campus group. This is read, not driven.
- **A3. The published format states an invariant that nothing enforces.**
  - `verifier/EXPORT_FORMAT.md:603–604` says "(The store's key admits no null card, and no card carries its campus's id.)".
  - The maker corrected the same claim in `anchor.py` at `c69517817`, but not here.
  - I inserted such a card (item 2). The behaviour stays fail-safe, but the stranger's spec is wrong on this point.
- **A4. The planned CHECK on cards does not close the shared key.**
  - The hand's round-2 cure (STATE 20:56) is a CHECK on `spine.cards` (`card_id <> tenant_id`). It would not close the key, because `spine.events.card_id` and `spine.event_staging.card_id` carry no foreign key to cards (0002:113, :159; my grep found no later constraint referencing cards on either).
  - The phantom probe staged, folded and anchored an event with `card_id = tenant_id` and no card row.
  - To make A3's sentence true, the CHECK would also have to sit on events and staging, or the verifier would have to refuse a card_id equal to its tenant_id.
- **A5. "N anchored card(s)" counts the campus.**
  - This is documented in EXPORT_FORMAT.md:610–611 and verify.py:52–53, but not in the CLI's own docstring (:43–52) or in README.md's layer list.
  - No in-repo code parses the count (grep).
  - A stranger handed a one-card export reads "2 anchored card(s)".
- **A6. The cost lands only on campuses with card-less events, and it grows with their history.**
  - On the living-loop campus the cost is zero (item 6).
  - Where card-less events exist, there is +1 TSA signature per signed beat that folded a new one. Each terminal attempt also does one more openssl verify, because the campus is one more group.
  - Each campus checkpoint re-reads all of the tenant's card-less events and runs one `INSERT … ON CONFLICT DO NOTHING` per leaf (the `checkpoint_card` loop). That is linear in the campus's whole card-less history, at every campus checkpoint. It was not measured at scale.
  - No `ponytail:` names this ceiling.
- **A7. Register entry 32 collides by construction.**
  - Both branches append an entry 32 after the DL1 note (:705), at line 727.
  - No instrument reads the register (grep), so the collision is textual: the second to land conflicts at the file's tail and renumbers (§3.20's shape).
- **A8. A stale sentence survives in verify.py's header.**
  - At verify.py:42–44 the parenthetical "(or a system-scoped `card_id=NULL` event) is reported UNCOVERED, never blessed" is not struck.
  - It now reads against the campus paragraph beside it.
- **A9. Two small accuracy points.**
  - "a card keeps its `= %s` (and its index)" (anchor.py comment, and the maker's report) names an index that does not exist. db/migrations has no index on `spine.events (tenant_id, card_id)`; only `events_by_notice`, `UNIQUE (tenant_id, seq)` and the PK exist. The query text is unchanged, so nothing regressed.
  - Register entry 32's "At the tip: `Ran 2 tests in 44.051s` OK" is the maker's `green3.log` (19:56). The run at `c69517817` printed 55.025s. Both later commits are words-only.
- **A10. Forward compatibility is untested, and the export carries no format version.**
  - Reading main's CLI code, a stranger holding the pre-CHAIN-1 CLI gets RED [coverage] on a campus-bearing export. That fails closed, but nothing in the bundle tells them which verifier to use.
  - EXPORT_FORMAT's Compatibility bullet covers only the reverse direction (old bundles under the new verifier).
- **A11. Witness 2 was written after the cure,** on the brief's order and disclosed. Its signal is shown by the maker's S1/S2 and my S7: witness 2 goes red while witness 1, the end-to-end test, stays green.

## Could not verify
- CI's Python 3.12; every run here was the local 3.14.3. `db-apply` and the full oracle were not run, by the walls.
- `test_overlay_release` ratifies artifacts and beats with a signer (`gh.cutc_beat(…, sign=self.sign)` at :369 and :461). It is not on my list and I did not run it. The maker reports 11 OK at `c69517817`.
- Whether a plan or plan door for CHAIN-1 exists outside what I searched. I searched `exchange/session-2026-10-11-claude/`, the maker's report, the diff and the register entry.
- TH-1's correctness, and how the two designs would compose. I read only its diffstat, its format heading and its `_unanchored_cards` filter.
- The 64(b) bypass question, ruling 123's second-door question, and the proof floor's reading of the coverage rule. Each is a separate door.
- The pre-CHAIN-1 CLI on a campus-bearing export (read, not driven). Cost at scale (not measured). Two beats anchoring one campus concurrently (read only: leaves use `ON CONFLICT DO NOTHING`, one checkpoint per transaction, and the verifier accepts any checkpoint over the root).

SAFE
