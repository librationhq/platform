*Saved verbatim by the orchestrating hand from worker 5029's round-2 SubagentHandback message (DOOR-AC16-b round 2, the ruling-64(b) door over maker 5007's AC-16 round-2 delta 883d18324..c1e878570; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:57 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5029 · round 2 · the ruling-64(b) bypass vantage over AC-16 (`883d18324..c1e878570`, maker 5007) · report

**Verdict: SAFE.** No existing check is weakened, skipped or given a bypass in round 2. Each of the 13 assertions round 2 removes from the shield module has a successor, and none of the swaps lets through something round 1 refused. The one existing checker the unit changes, `test_migrations`, did not move this round. The remaining gaps are ceilings of new instruments, listed under Advisory; the one I would fix before landing is A3.

## State, measured first
- **Clock (`date`):** started Mon Oct 12 01:36:16 IST, finished 01:55:22 IST.
- **W:**
  - HEAD is `c1e8785701cd91bb24c792127451667e735280a6`. `status --porcelain` printed 0 lines at the start; at the end, `--porcelain --ignored` also printed 0.
  - `git log --oneline 883d18324..c1e878570` lists ten commits, matching the brief.
  - `rev-list --count a2eed0dfb..c1e878570` gives 19, with 0 merges.
  - Round-2 numstat: 0129 `+20`, `CHECKER_CHANGES.md` `+2`, `apply.py` `+15`, `test_reporter_shield.py` `+617 −151`.
- **Containers:** `docker ps -a --format '{{.Names}}' | grep -c 5029` printed `0` at the start and at the end. My old scratch directory was absent.
- **Export:**
  - Made with `git -C W archive c1e878570 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!*.env' ':!.env'`.
  - Grepping its listing for walled paths printed `0`.
  - After all runs, `diff -rq` against a fresh extraction printed nothing (diff=0), so no file was left changed.
  - The export was deleted at the end.
- **H:** porcelain is unchanged from the session start. Nothing was written in W or H.

## 1. Assertion multisets, `883d18324` → `c1e878570`

**Method.** My script `ms.py` (run under `python3 -I`) enumerates every `assert` statement and every call whose callee begins `assert`, `fail` or `skip`. It attributes each to its class and method, and compares them by `ast.unparse`.
- Nodes: before **85**, after **115**; removed **13**, added **43** (85 − 13 + 43 = 115).
- Tests: 26 → 34. Four were removed by renaming or splitting, and twelve were added (26 − 4 + 12 = 34).

**The 13 removed nodes and what replaced each:**
1. **F1 `assertNotIn(card, chain_view, …)`:** only the message changed. The helper `_queue_as` was renamed `_queue_claiming`, and its body changed only in the docstring.
2. **F2 `assertEqual(self._queue_as(…).get(card), (False, text), …)`:** the same rename, same predicate.
3. **F6 `assertIsInstance(walked['outcome'], RoutingException)`:** moved into the helper `ShieldFixture._no_owner_card` as a plain `assert isinstance(...)` (A7).
4. **F8 `assertEqual(missing, [], …)`:** became `assertEqual(wrong, [], …)`. The census now checks the value and follows aliases, so it is stronger.
5. **NON_DISCLOSURE `assertEqual(len(withheld), 8, …)` → `7`:** the eighth cell, queue × implicating × chain reader, moved into `KNOWN_FINDINGS`. The test that pins the findings by exact set now pins five. This is the honest count, not a loosening (it was my round-1 A1).
6. **The log canary's `assertIn`:** only the message changed. A second canary, written straight to file descriptor 2, was added.
7. **`assertTrue(self.db_log_lines, …)`:** replaced by `assertGreater(len(queries), 100, …)`, which is stronger.
8. **`assertEqual(self._hits(self.db_log_lines), [])`:** replaced by the query scan. That scan admits nothing outside `HOMES` except the one marked control, requires an identifier to be seen at least once at home, and requires the control to be found exactly once. See section 6 for why this admits nothing round 1 refused.
9. **`assertGreaterEqual(len(packet), 9, packet)`:** replaced by `{'packet','locations','elevated'} <= port_names(WorkOrderPort)`. The non-vacuity check now requires the recursion to reach `RedactedPacketView`.
10. **`identifying(packet) == []`:** subsumed by `identifying(port_names(port)) == []`, run for every derived port.
11. **`identifying(self._fields(CreateRequest)) == []`:** subsumed in the same way.
12. **The literal `identifying({'work_order','correlation_key','packet'})`:** replaced by `identifying(keys_of(manual_entry_packet(...)))` on a real `push_failed` order, plus `assertNotIn(<reporter>, json.dumps(form))`. This is stronger.
13. **`identifying(self._fields(DeliveryRung))`:** replaced by `identifying(walk_names(DeliveryRung))` plus the non-vacuity check `assertIn('claims_read', rung)`. This is stronger.

**What entry 32 quotes.**
- **None of the 13 is quoted in entry 32 or in its correction. In my judgement none needs to be.** `test_reporter_shield.py` is new against `main` (`A` in `git diff --name-status a2eed0dfb..c1e878570 -- packages/spine/tests evals tools scripts .github`). No byte of its round-1 form ever landed, so these are revisions to an unlanded draft. The register's preamble covers changes "that land by the hand".
- **The only landed checker the unit touches is `test_migrations.py`.** Its blob is `ddaf7c6d405c1094dadac504c243bdf2e954d19a` at both `883d18324` and `c1e878570`, so it is unchanged this round. Its one replaced literal (106 → 107) is quoted verbatim in entry 32, as round 1 verified.

## 2. Entry 32's appended correction (+2)
- **The revert list:** it equals `git log --format=%h a2eed0dfb..c1e878570` minus `c1e878570` itself, newest first. My shell comparison printed `correction list == derived list (18)`, and `grep -cF "git revert <list>\`"` on the register printed `1`. The correction names its own commit as first, by role, since it cannot carry its own sha.
- **My independent reverse-apply** (`revcheck.sh`): I reverse-applied all 19 unit diffs newest first, with `git apply -R`, onto scratch copies of the nine files outside any repository.
  - All 19 reversed (`reversed c1e878570` … `reversed 37fe59825`), exit 0.
  - Seven files came out `equal to base`, and both new files came out `absent as at base`.
  - No `git revert` was run.
- **Against the register preamble.** The preamble says "Nothing is ever deleted; a wrong entry is corrected by a later dated entry pointing back."
  - The correction is appended (+2/−0), dated, points back, and leaves the old line standing.
  - Its form is a paragraph inside entry 32 rather than a separately headed later entry. That is form only (A6).

## 3. 0129's added header lines (+20)
- **Comments only.** After the test's own `strip_comments`, the 883d18324 and c1e878570 copies differ only in whitespace (`comment-stripped equal: False`, `whitespace-normalised equal: True`). No executable change.
- **The enclosure's ceilings are named correctly** (no trigger fires on a `tenant_id` move or a `synthetic` flip; the app role holds UPDATE on both columns, 0116:50). The collisions are widened to cover the ALWAYS anchor, the map's totals and the register number.
- **"TWELVE distinct 0129 files" is stale now.** The same command prints 13 names today; `uniq -c` shows `0129_an_inbound_message_is_taken_once.sql` new, and `0129_notification_activation_store.sql` added twice. `main` carries none (`ls-tree … | grep -c '0129_'` printed `0`).
- **My judgement: a wording defect, not a behaviour or bypass defect.** No instrument reads the sentence, and it admits nothing. But it is a count over a population that keeps moving, and "across local refs" depends on the machine, so no fresh clone can reproduce any value of it. The file becomes immutable once it lands. Replace the number with the command before landing (A2).

## 4. `shield_judged`: two of its four seals are unwitnessed
- **The seals:** `apply.py:640` (elevated branch), `:690` (success branch), `:704` (no-owner `routing_exception`), `:766` (`override`).
- **Re-driven:** I deleted the field from `:704` and `:766` only (`sab2.py SJ`; `grep -c shield_judged apply.py` then printed 3: the two remaining seals and one docstring mention). Then I ran the whole module: `Ran 34 tests in 284.739s` · `OK`. I restored the file and `cmp` against the tip blob gave 0.
- **No other reader exists.** `grep -ln shield_judged` across the tests and `web/src` finds only `test_reporter_shield.py`.
- **My judgement: advisory, not a weakened witness.**
  - The field and its witness F11 are both born in this unit. No landed instrument ever read the field, so no old refusal is lost.
  - But F11's name ("every_ROUTE_seal…") and the maker's "every routing seal now carries" overclaim: F11 drives only the success and elevated branches.
  - The unwitnessed `:766` is exactly where fork F-1's `not_judged` is recorded for a manual placement (A1).

## 5. My round-1 A8: it stands
- **Inside the unit, not cured.** The outer `with conn.transaction()` around `commit_action` is still at `apply.py:602` (`route_card`) and is replicated at `:769` (`override`). Round 2 did not touch it, and the maker says so.
- **It still contradicts `commit_action`'s documented promise for any caller already inside a transaction.** The promise is that the caller keeps the card lock when the engine refuses; the docstring at `:186` reads "a savepoint rolled back would release it".
- **No production caller reaches it, by reading.**
  - Production connections are autocommit (`worker.py:394`, `api/app.py:151`, `api/console_api.py:352`).
  - The beat's `organ` wrapper states "there is no transaction open here — the organs own theirs" (`worker.py:1731-1732`).
  - The worker calls the walk (`worker.py:611`) and `_route_ratified` (`:1810`) from inside that wrapper.
- It remains latent and advisory (A5).

## 6. Door 5028's A3, A4 and A6 from the 64(b) vantage

**A3 (the `HOMES` ceiling): no bypass of an old refusal.**
- In round 1 the server log never carried a successful statement, because the container had no `log_statement`. So the round-1 instrument could never refuse a second reporter copy inside the filing's own payload.
- The assertion it replaced (`_hits(db_log_lines) == []`) could not hold under `log_statement = 'all'`, because home statements carry identifiers.
- By reading `_queries`: every server line with a level header (LOG, ERROR, WARNING, STATEMENT, CONTEXT, HINT and so on) becomes its own record. Only a `DETAIL` attaches to the last record of the same backend. An error's `DETAIL` therefore attaches to the `ERROR` record, which is never home. Error and warning text carrying an identifier is still refused, as round 1 refused it.
- `HOMES` trusting a home statement whole, and matching `dek_registry` for any statement that names it, are ceilings of the new query half.

**A4 (`shield_judged` through X-1's channel): no bypass.**
- No instrument pinned route-seal keys or values before this unit. Door 5028 grepped for such pins and found none. The export's route payloads already reach every witnessed seat on `main` (X-1).
- On a no-owner card the shield is still `default`. By the view's own semantics, which F2 witnesses (`assertFalse(any(self._evidence_withheld(card)))`), that card's U-step claims, including `person_implicating`, are already shown on `console.card_evidence`. So `shield_judged = "implicating"` there tells an operator nothing the evidence surface does not already show. This is by reading; I drove no probe.

**A6 (`/api/console/queue` answers 200 with no session): pre-existing, and not a bypass this unit adds.**
- `api/app.py` is not among the unit's nine files, and `console_queue()` takes no auth dependency.
- But round 2's `test_the_QUEUE_ROUTE_serves_exactly_what_read_queue_reads` asserts `status == 200` from a `TestClient(app)` with no session. It **pins** the open door.
- That refuses nothing today. It will turn red on QUEUE-AUTH-1's cure, and that cure will then have to edit this assertion, which is a checker change (A3 below).

## 7. Module runs on the export, `SPINE_TEST_WORKER=5029`, one per call
Each run was `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5029 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`.

| module | result |
|---|---|
| `test_reporter_shield` | `Ran 34 tests in 265.225s` · `OK` |
| `test_route` | `Ran 29 tests in 76.569s` · `OK` |
| `test_access_matrix` | `Ran 6 tests in 29.206s` · `OK` |
| `test_migrations` | `Ran 10 tests in 0.458s` · `OK` |
| `test_schema_immutability` | `Ran 5 tests in 24.657s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 40.039s` · `OK` |

**What `test_reporter_shield` printed:**
- **Trace rows:** 19 PASS, 5 FINDING, 8 N/A, 0 FAIL.
- **Log and query scan:** `AC-16 LOG + QUERY SCAN · 5 captured lines · 721 logged statements · 4 identifiers · log hits 0 · identifiers at home in 60 statements · leaks 0 (+1 control)`.
- **Seeded harness:** `retro-elevation 100/100 · non-elevation 100/100`.
- **Abstaining journey:** `walk route=triage_review · ratified organ {'routed': 1, 'drafted': 0, 'unclaimed': 0, 'failures': []} · card active · shield default`.

**Other checks:**
- **`archmap --check`:** `python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` and exited 0. Its root comes from `Path(__file__)` (`archmap.py:43`), so it read the export, not my cwd.
- **Person-data guard** (`packages/spine/pii.py::non_fictional_pii` over every added line of `git diff -U0`, walled pathspecs excluded):
  - `883d18324..c1e878570`: 654 lines scanned (numstat sum 654) · 0 lines hit · kinds `[]`.
  - `a2eed0dfb..c1e878570`: 2062 lines scanned (numstat sum 2062) · 0 lines hit · kinds `[]`.
- **Containers:** 0 at close. **Export:** deleted.

## BLOCKING
**None.**
- The one landed checker the unit changes, `test_migrations`, has the same blob as in round 1 and stays green.
- No product hunk in round 2 changes a state, a refusal or a raise: `apply.py` `+15` is `_judged` plus four payload keys.
- Each of the 13 assertions round 2 removes from the new module has a successor that is equal or stronger, or (#5) an honest correction with the finding pinned.
- None of door 5028's A3, A4 or A6 admits anything an earlier instrument refused.

## Advisory
- **A1. `shield_judged` is unwitnessed on the no-owner `routing_exception` (`apply.py:704`) and on `override` (`:766`).**
  - Re-driven: deleting both leaves the whole module green (`Ran 34 tests in 284.739s` · `OK`), and no other test reads the field.
  - The field and its witness are both new, so this is not a weakened check. But F11's name and the report's "every routing seal" overclaim.
  - Two cheap assertions would close it: `shield_judged` on `_no_owner_card`'s staged `route.exception`, and on F6's or F7's staged `route.resolved`. The `:766` seal is where F-1's `not_judged` lives for a manual placement.
- **A2. 0129's "names TWELVE distinct 0129 files" is false now (13), and it depends on the machine ("local refs").**
  - It is wording, not behaviour; nothing reads it.
  - But the file is frozen once it lands. Write the command instead of the number while it is still editable (§3.14).
- **A3. Round 2's queue-route test pins an unauthenticated `200`.**
  - `test_the_QUEUE_ROUTE_serves_exactly_what_read_queue_reads` calls `TestClient(app).get("/api/console/queue")` with no session and asserts `status == 200`.
  - The behaviour is pre-existing, and the assertion refuses nothing today. But it will turn red on QUEUE-AUTH-1's cure, which must then edit it as a register-visible checker change.
  - Signing in first, as `test_F8_the_CONSOLE_lane_raises_on_a_sealed_answer` does with `dean-rivera`, keeps the test's real claim (the route equals the function) without pinning the open door.
- **A4. The query half's `HOMES` trusts a home statement whole, and matches `spine.dek_registry` for any statement that names it** (door 5028's A3, measured there). It is a ceiling of the new instrument; section 6 explains why it admits nothing round 1 refused.
- **A5. My round-1 A8 stands, inside the unit, uncured.**
  - The outer transaction now wraps `commit_action` in both `route_card` (`:602`) and `override` (`:769`). For a caller already inside a transaction, it narrows the lock guarantee `commit_action` documents (`:186`).
  - Every production caller is autocommit, and the organs open no transaction (`worker.py:1731-1732`), so no production path reaches it, by reading. It stays latent.
  - Name it in `commit_action`'s docstring, or open the transaction only when the caller is idle.
- **A6. Entry 32's correction is an appended, dated paragraph inside entry 32, not a separately headed "later dated entry"** as the register preamble words it. It is correct in substance: its list equals the derived newest-first list, and my reverse-apply came back clean. Consider giving it its own heading when the landing renumbers entry 32.
- **A7. F6's former `assertIsInstance` is now a plain `assert` inside `ShieldFixture._no_owner_card`.** Python strips it under `-O`. The oracle does not run `-O`, so this is trivial.

## Could not verify
- **Entry 32's revert under git's three-way merge.** Whether `git revert` of the whole unit merges cleanly was not run, because it writes a repository. Only my sequential `git apply -R` in scratch was run; it came back clean.
- **My round-1 sabotages, cured by reading only.** I did not re-drive SB5, SB6, SB7, SB9, SB10, SB2 or SB3 against round 2. Their reds rest on door 5028's drives and the maker's (claims) plus my reading. One example by reading: `_drive_every_surface` now calls `read_queue`, so SB7 would error the class in `setUpClass`.
- **Modules outside my seven:** the journeys, `test_api`, `test_console`, `test_workorder`, `test_verification`, `test_worker*`, `test_tenant_coherence`, the web tests and the full oracle. Door 5028 and the maker report runs for several of these; those are claims.
- **CI's Python 3.12.** I ran Python 3.14 only.
- **A4's claim that `card_evidence` shows a default card's `person_implicating` to operators.** This rests on the view's semantics and F2's assertion. I drove no probe of it.
- **The sealed 8×2×2.** It is walled, and I did not open it.

SAFE
