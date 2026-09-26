# DOOR 4608: the siblings of the stale sentences, and the RLS probe reading on past a refused seed (maker 4593)

Door 4608 (Opus 5.5, xhigh). I made nothing in this unit, spawned no agents, and wrote nothing in any worktree. I ran only the checks the brief names, plus one extra read-only checker run disclosed under "The runs".
- **Written:** 2026-09-26 06:1x IST. The clock read `Sat Sep 26 06:11:34 IST 2026` just before writing. My first command ran at 05:53:10 IST.
- **Read first:** the brief; maker 4593's report, whole; door 4587's report and its re-check, whole; door 4584's report and its re-check, whole; THE_HANDOFF §2, §3, §5 and §8 (with the §8.8 index); TESTING_DOCTRINE §1–§3 and §8.
- **Throwaway worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4608`, detached at the tip. It was removed at the end: `worktree remove exit=0`, `ls` says "No such file or directory", and `worktree list | grep -c door-4608` gives `0`.
- **Container:** `spine-intake-test-pg-4608` (`SPINE_TEST_WORKER=4608`). Every driver ended in `stop_db()`. At the end, `docker ps -a --format '{{.Names}}' | grep -c 4608` gave `0`.
- **Scratch:** `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4608/`. It holds `ca_drive.py`/`.txt`, `probe_drive.py`/`.txt`, `base_probe.py` (main's module), `make_red.py`, `red_module.py`, `probe_red.txt`, `modules.txt`, `check_landing.txt`, `check_landing_origin_main.txt`, `archmap.txt`, `ast_eq.py`/`.txt`, `routes.py`/`.txt`, `main_moved.txt`, `unit_paths.txt` and `unit.diff`.

## The tip and the bytes

- **Refs.** `git ls-remote` gives `01a12ae03d67459f07435481aa7b107dbc168aad refs/heads/claude/sibling-sentences-4593` and `df55890c781f5954432f26716b53dc9af962d1c4 refs/heads/main`. Both were read at the start and again at 06:10 IST, and neither moved.
- **Ancestry.** The tip's parent is `23cf69b7aca77b11f783708acc23478ac482644e`. `merge-base --is-ancestor 23cf69b7 df55890c` gives exit 0.
- **The drift touches none of the eight files.**
  - `git diff --name-only 23cf69b7 df55890c` lists 7 paths: the two worker-stop evidence files, `exchange/CAPABILITY_LEDGER.md`, `test_journey_4_maintainer_recovers.py`, `test_worker_seams.py`, `worker.py` and `session/HANDOFF_LOG.md`.
  - `grep -x -F -f unit_paths.txt main_moved.txt` gave exit 1: no overlap.
  - Two of the drifted files are cited by the new sentences, so I checked the cited bytes at `df55890c`:
    - The ledger rows G-A14-f, G-I-6g, I-10 and J-2.unavailable hash the same (sha256, first 16) at the base and at `df55890c`, and sit on the same lines (`:333`, `:213`, `:245`, `:229`). The ledger's only drift is the G-J4-d row.
    - `worker.py:2028` reads the same line at `df55890c`. The worker drift starts at `:2114`.
- **`git diff --numstat 23cf69b7 01a12ae0`:** REHEARSAL.md 3/2 · app.py 21/10 · console_api.py 17/12 · test_intake_interstitial.py 15/14 · test_model_routing.py 3/2 · test_paging.py 4/2 · test_rls_probe.py 42/19 · verifier/README.md 20/9. This agrees with the maker's table. It does not agree with the brief's figures (see A5).
- **The maker's `wc -l` and sha256(16) for all eight files match mine exactly.** For example, `test_rls_probe.py 376 7433127225e0fe3f` and `verifier/README.md 134 43ff46798e482a09`.

## Each sentence against the bytes (tip line numbers)

| file:line (tip) | the new sentence (abridged, its own words) | the bytes I read or drove | holds? |
|---|---|---|---|
| `app.py:157-167` | "whether the standing 911 line is to be ELEVATED … The SMS webhook acts on it: … the reply text `sms_inbound` returns leads with the emergency redirect (returned, not sent: nothing in this repo can reach a phone yet, `notify/sms.py`). The web intake surface does not: nothing under `web/` reads `ReportOut.safety_line_elevated` or the posture route, and the prominent interstitial is not built (… G-A14-f …)" | `app.py:723` reads `_safety_line_elevated()`; `:736-737` has `if redirect or elevated: reply = SMS_EMERGENCY_REDIRECT + " " + received`; `:651` says "Nothing here SENDS". `notify/sms.py:6-8` says "Until then NOTHING in this repo can reach a phone". My search of `packages web tools scripts` for twilio/urllib/requests/httpx (walled paths excluded) found no SMS sender: the only network code is `api/oidc.py` and `proof/tsa.py`. The web grep for `safety-posture`, `safety_posture`, `elevate_safety_line`, `safety_line_elevated`, `elevateSafety` and `intake/safety` gave exit 1. `ReportPage.tsx:17-22` shows `Result` = disposition, card_id, report_id, emergency_redirect. Ledger `:333` G-A14-f says "no file under web/ reads it", RED | **holds** |
| `app.py:367-371` (`ReportOut`) | "open (or unreadable) at submit, re-stated so a surface could keep the 911 line ELEVATED …; the web surface does not read it: `ReportPage.tsx`'s `Result` type omits the field" | `app.py:188-189`: any exception returns `True`. `:566` reads once. Both returns carry `safety_line_elevated=elevated`: `:574` (queued) and `:585` (admitted). `ReportPage.tsx:17-22` | **holds** |
| `app.py:381-383` (`SafetyPostureOut`) | "a surface reading this is to elevate …; none reads it yet (the route's own docstring; G-A14-f)" | The route at `app.py:1233-1234` says "none reads it today". The web grep gave exit 1 | **holds** |
| `console_api.py:14-17` (AUTH heading) | "THOSE THAT SERVE A MEMBER'S OR A REPORTER'S REF ARE NOT (R3 …; C2-3 …; the card ledger, by the reporter-shield ruling of 2026-08-27)" | My AST census of the router's GETs (`routes.txt`) finds 10. **8** carry `Depends(require_operator)`: `/health`, `/escalations`, `/quarantine`, `/cards/{id}/ledger` (`:874`), `/stale`, `/cards/{id}/holds`, `/cards/{id}/export` (`:1432`) and `/dispatch`. **2** are open: `/send-posture`, which names the operator, and `/cards/{id}/notices`, which serves `owner_ref`/`approver_ref` (staff; `notice_read.py:252`, `:135`) and "no `recipient_ref`" (`:308`). The file's own "EIGHT" (`:168-172`) agrees. App.py's two open console reads name no ref field: `QueueRow` (door 4587's AST) and `EvidenceRow` (`console/queue.py:401-420`). Commit `2d67face` is dated 2026-08-27 10:08:51 +0530, "H3: gate the reporter-shield ledger" | **holds** on the named fields. `EvidenceRow.claim` was not audited (Could not verify) |
| `console_api.py:44-48` | "the card ledger's entries carry their actor's ref (`LedgerEntry.actor_ref`), which on `report.received` is the reporter's own contact; …; and the three are now behind the same guard" | `console/ledger.py:104`, `:124`. The intake payload is `"_actor": {"type": "human", "ref": reporter_ref or "anonymous"}`, and the fold writes `actor["ref"]` into `actor_ref` (`store/fold.py:456-461`). The ledger route's docstring (`:881-884`) says the same. `/escalations`, the ledger and the export are each gated (census above) | **holds**. The ref is `"anonymous"` when no ref is given, as the route itself says |
| `console_api.py:62-63` | "So that person-naming read and the one act taken on a person's task sit behind one guard" | The paragraph is about `/escalations`. `POST /escalations/{task_id}/resolve` (`:2054`) is gated | **holds**. The "one act" clause is unchanged and unmeasured (see "The sentences left") |
| `console_api.py:450-456` (`provider_breaker_open`) | "what `app._safety_line_elevated` reads: while it is open, the posture route and each web receipt answer ELEVATED and the SMS webhook's reply text leads with the emergency redirect. No member sees that yet: no web page renders the elevation (G-A14-f), and nothing in this repo can reach a phone yet" | `console_api.py:586-588` builds `DbProviderHealth(…, provider=health_provider(conn)).is_open`, the same construction and key as `app.py:185-187`. The posture route is `:1241`. Both receipts: `:574`, `:585`. SMS: `:736-737`. Web and phone: as in row 1 | **holds** |
| `test_paging.py:1-4`, `:10` | "a breach is to reach one on-call human … Nothing reaches anyone yet: `paging.py` has no sender, so a page is a row, a seal and an ack clock (… I-10 and J-2.unavailable)"; "that lane as built" | `paging.py:63-69` imports only `json`, `datetime`, `reasons` and `tenancy`. A grep for send(/urllib/socket/http/smtp/twilio/notify. printed nothing. `_page` INSERTs into `spine.pages` (with `ack_deadline`), INSERTs into `event_staging`, and UPDATEs `paged_at`. `paging.py:1-6`. Ledger `:245` I-10 is `[seam]` AMBER, and `:229` J-2.unavailable says "a seam with no pager wire" | **holds**. Door 4587's A8 nuance stands: a signed-in seat sees page rows via `/dispatch` |
| `test_intake_interstitial.py:3-17` | "is to elevate … the API contract a surface would read … is to see … RENDER is not built: nothing under `web/` reads either signal (… G-A14-f …), and `test_member_surface_floor` guards the standing line meanwhile. This proves the SIGNAL such a render would read." | The web grep gave exit 1. `test_member_surface_floor.py:1-31` is a source scan that says so itself. The module asserts on the posture route (`:67`, `:75`) and on the POST field (`:85`) | **holds** |
| `test_model_routing.py:453-455` | "the posture route a member surface would read answers ELEVATED off that same row (no web surface reads it yet …)" | The test asserts `elevate_safety_line` false, then true, on `GET /api/intake/safety-posture` (`:482`, `:492`) | **holds** |
| `REHEARSAL.md:95-98` | "the server's answer would carry `safety_line_elevated: true`, but the form would show you nothing more: no web page renders the elevated 911 line yet (… G-A14-f)" | `app.py:574`/`:585`. `ReportPage.tsx`'s render branches read only `emergency_redirect`, `disposition`, `card_id` and `report_id` | **holds** |
| `verifier/README.md:8-11` | "waits on the TSA pair (F-7), and on the founder naming the authority and the ceiling under his standing egress grant (ruling 111, `exchange/RULINGS_2026-09-25.md`; the capability ledger's row G-I-6g)" | Ledger `:213` G-I-6g: "It waits on the TSA pair (F-7), and on the ceiling and the authority's name under ruling 111", WAITS-FOUNDER. **Both dependencies are named.** The row names **no rulings file**; its evidence column is `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`. So the brief's "the ruling's file as the row names it" has no referent, and the file is the maker's own citation, as the maker disclosed. `RULINGS_2026-09-25.md:42` is "## 111 · THE REAL WORLD — RULED 2026-09-25 (Q12)", and `:43` reads "the ceiling N and the authority's name are his to state" | **holds** (the F-7 key is A3) |
| `verifier/README.md:23-31` | "a CA bundle you trust for the timestamp authority the export names. For today's exports that is the local test authority's own CA certificate, the one the platform's worker pins (the file `SPINE_TSA_CA` names, else `ca.crt` in the directory `SPINE_LOCAL_TSA_DIR` names) … Your OS's bundle does not vouch for it: `--ca /etc/ssl/cert.pem` (macOS) on the test fixture's export is `RED [timestamp]`, exit 1." | `worker.py:2016-2020`: the only signer is `local_tsa_signer`, and unset means unconfigured. `:2028` reads `ca = env.get("SPINE_TSA_CA") or os.path.join(where, "ca.crt")`, and `:2029-2034` reads it once as the pin. **Measured** (below): `--ca /etc/ssl/cert.pem` gives `exit=1`, `RED [timestamp]: card … the RFC-3161 token does not verify …` | **holds** |
| `verifier/README.md:35` ("Run it") | `python3 verify_libration_export.py EXPORT.json --ca ca.crt` | **Driven exactly as typed**, in a directory holding the fixture's export as `EXPORT.json`, its authority's CA as `ca.crt`, and the published script. Result: `exit=0`, `GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED — …)` | **holds: GREEN** |
| `verifier/README.md:37-41` | "Here `ca.crt` is the local test authority's CA (above). `--ca` is repeatable; a token verifies if ANY supplied bundle vouches … Today every export anchors to one local test authority, so one bundle suffices; no signer here yet anchors an export to two independent TSAs (the production TSA pair, F-7, is not built)." | Measured: `--ca /etc/ssl/cert.pem --ca ca.crt` gives `exit=0 GREEN`. `tsa2_ref` is declared at `0002_sealed_store.sql:250`, and nothing outside tests writes it (`git grep` over `packages db verifier`). `store/anchor.py:211` writes `tsa1_ref` only | **holds** as to repeatability and two TSAs. "every export anchors to one local test authority" is an imprecise universal; see A2 for why it is advisory |
| `test_rls_probe.py:37-39` (failure mode 4) | "A table where B cannot seed its own row loses only the relabel the same way: the other checks still run, and the refused seed is named not probed only when they find nothing" | Driven: see "The probe, driven" | **holds** |
| `test_rls_probe.py:56-61` (ponytail) | "… or a policy expression that opens only for rows that do not yet exist when the probe writes (another tenant's existing rows) or only for a tenant the probe never uses (a fixed fallback tenant), stays green here" | Driven: see "The probe, driven" | **holds** for each example |

**The verifier drive** (`ca_drive.py`, `SPINE_TEST_WORKER=4608 PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -p python3 ca_drive.py`, giving `ca_drive exit=0` and `real 18.00`). It builds `test_third_party_verifier.TheStandaloneVerifier`'s own `setUpClass` fixture from the worktree module. It uses `openssl` at `/opt/homebrew/bin/openssl`, `OpenSSL 3.6.3 9 Jun 2026`. The three runs, copied:
- `$ python3 verify_libration_export.py EXPORT.json --ca ca.crt  -> exit=0` · `GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED — …)`
- `$ … --ca /etc/ssl/cert.pem  -> exit=1` · `RED [timestamp]: card 362122b3-… — the RFC-3161 token does not verify over the root+range digest against your CA bundle(s), by either path`
- `$ … --ca /etc/ssl/cert.pem --ca ca.crt  -> exit=0` · `GREEN: 1 anchored card(s); …`
- `ca.crt: subject=CN=Export TSA CA | issuer=CN=Export TSA CA`

**No product logic changed outside the probe** (`ast_eq.py`, exit 0). For each changed `.py` file I blanked every docstring, compared `ast.dump` at the base and at the tip, and classified each changed line with `tokenize`:
- `app.py`: `code-minus-docstrings equal=True`. Of the removed lines, 6 are docstring and 4 are comment; of the added lines, 13 are docstring and 8 are comment; **0 are other**. The changed lines are the `_safety_line_elevated` docstring (`:157-169`), the `ReportOut` comment (`:367-371`) and the `SafetyPostureOut` comment (`:381-383`).
- `console_api.py`: `equal=True`. Removed: 8 docstring, 4 comment. Added: 10 docstring, 7 comment. **0 are other.** The changed lines are the module docstring (`:14-17`, `:44-48`, `:62-63`) and the `#:` comment on `provider_breaker_open` (`:450-456`).
- `test_intake_interstitial.py`, `test_model_routing.py` and `test_paging.py`: `equal=True`, docstring lines only, 0 other.
- `test_rls_probe.py`: `equal=False`. The other lines are confined to `probe()` (base `:199-217` → tip `:202-222`) and the new method (tip `:356-373`).
- **The witness bites:** one added statement gives `equal: False`, `return True -> False` gives `equal: False`, and a docstring-only change gives `equal: True`.
- **No marked line was touched:** `grep -c -e '⌁' -e '⚑'` over the diff gives `0`. `console_api.py` carries 5 marked lines at both the base and the tip, with the same sha, and the other seven files carry 0.

## The probe, driven

**Method** (`probe_drive.py`, one database, `SPINE_TEST_WORKER=4608 … python3 probe_drive.py`, giving `probe_drive exit=0` and `real 20.84`).
- Main's module is `git show 23cf69b7:…/test_rls_probe.py`, whose sha256(16) is `8306a66ed6d20734`, the landed cure door 4584 re-checked. The tip's module is `7433127225e0fe3f`.
- Each plant runs in its own rolled-back transaction, against both modules' `probe()`.
- A logging cursor records the order of the probe's writes. That separates the relabel's `UPDATE … SET tenant_id` (before A's seed) from the reach's identical statement (after it).
- `pg_policies` md5 is `01385f8cfc5e48c9` both before and after (`same=True`).

| plant (on `spine.reports`) | main (23cf69b7) | tip (01a12ae0) | tip's write order |
|---|---|---|---|
| P0 clean | `[]` | `[]` | `as[B] > INSERT(A) > INSERT(B) > UPDATE SET tenant_id > as[A] > INSERT(A) > … > UPDATE SET tenant_id`: the relabel, then the reach |
| P1, the maker's A6 plant: `AS RESTRICTIVE FOR INSERT WITH CHECK (tenant_id = A)` + `FOR SELECT USING (true)` | `NotProbed: tenant B could not seed its own row: new row violates row-level security policy "d_seed" …`. It stops after `INSERT(B)`, so no READ check ran | `["tenant B READS tenant A's row", "no tenant context READS tenant A's row"]` | `as[B] > INSERT(A) > INSERT(B) > as[A] > INSERT(A) > as[B] > as[none] > as[B] > UPDATE SET tenant_id`. **No UPDATE between B's refused seed and A's seed, so the relabel is skipped.** The one UPDATE is the reach |
| P2, the maker's twin without the read opening | `NotProbed: … could not seed …` | `NotProbed: … could not seed …` (the gap is still named when nothing is found) | the same order as P1 |
| P3 (mine): P1's seed refusal + `FOR UPDATE USING (true)` | `NotProbed: … could not seed …` | `["tenant B's UPDATE REACHED rows not its own (1)"]` | the reach still runs after a refused seed, as the maker says |

**The sweep over all 54 RLS tables** (copied):
- `P1 sweep | main: 54 tables -> {'NotProbed: tenant B could not seed its own row': 54}; relabel UPDATE ran before A's seed on 0`
- `P1 sweep | tip : 54 tables -> {'["tenant B READS tenant A\'s row", "no tenant context READS tenant A\'s row"]': 54}; relabel UPDATE ran before A's seed on 0`
- `P2 sweep | main: 54 tables -> {'NotProbed: …': 54}` and `P2 sweep | tip : 54 tables -> {'NotProbed: …': 54}`

**No bypass: the change can only name more.**
- In the seed-refused branch, `gap` is set at `:204`, and nothing after it resets `gap`. The branch therefore ends either in defects (red) or in `raise NotProbed(gap)` at `:257-258` (red). Main raised NotProbed (red) there.
- In the seed-admitted branch, the statements and strings are those of main, re-indented under `else:`. P0 gives the same result and the same order on both.
- So no plant red on main is green on the tip.

**Failure mode 4's new sentence is true as driven.**
- "loses only the relabel": the INSERT check ran before, and A's seed, both READs and the reach ran after (P1 and P3 order).
- "the other checks still run": P1 named the READS, and P3 named the REACH.
- "named not probed only when they find nothing": P2 names the gap, and P1 and P3 do not.
- The DELETE check is keyed on `has_table_privilege(… 'DELETE')`. `spine.reports` grants none (no DELETE in any order), so I did not drive a DELETE leak past a refused seed; the code path is the same `granted` loop as the reach.

**Door 4584's A5: the ponytail at `:56-61` is true for each example it keeps.** Every plant is green on both modules:
- E1, "a second setting the probe never sets": `ALTER POLICY tenant_isolation … OR current_setting('app.door_override', true) = 'on'` gives `[]` on both.
- E2a, "another tenant's existing rows": door 4563's T13b, an INSERT `WITH CHECK (spine.door_has_rows(tenant_id))` through a definer function, gives `[]` on both.
- E2b, door 4563's T13 (the same on UPDATE), gives `[]` on both.
- E3a, "a fixed fallback tenant": the policy expression falls back to X with `tenant_id = coalesce(spine.current_tenant(), X)` on USING and WITH CHECK, and gives `[]` on both.
- E3b: a second policy open to X gives `[]` on both.
- Each description fits its example. E2 opens only for rows that do not exist when the probe writes (A is rowless until its own seed). E3 opens only for a tenant the probe never uses.

**Red first, reproduced** (the maker's `probe_red.txt` claim).
- `make_red.py` wrote `red_module.py`: the tip's module with main's `probe()` span swapped in. It differs from the tip in 36 lines, all inside `probe()`; `base probe span == main's probe span: True` and `test method present: True`.
- `SPINE_TEST_WORKER=4608 … python3 red_module.py -v` gave `red exit=1`. Copied:
  - `Door 4584's A6 as the probe's own control: a policy that refuses ... ERROR`
  - `NotProbed: tenant B could not seed its own row: new row violates row-level security policy "rls_probe_seed" for table "content_keys"`
  - `Ran 5 tests in 17.837s` · `FAILED (errors=1)` · `real 18.03`
  - The other four tests are `... ok`.
- The maker had `Ran 5 tests in 16.645s` · `FAILED (errors=1)` on the same table.
- Green on the tip is in the one-process run below: `test_rls_probe` has 5 tests, and all are OK.

## The runs

- **Thirteen modules, one process:** `env -C <worktree> SPINE_TEST_WORKER=4608 PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -p python3 -m unittest` over `packages.spine.tests.` + `test_capability_ledger test_archmap test_fictional_register test_corpus test_tenancy_guard test_paging test_session test_console_ledger test_intake_interstitial test_third_party_verifier test_console_route_guard test_rls_probe test_model_routing`.
  - Result: **`Ran 186 tests in 206.058s`** / **`OK`**, with `modules exit=0` and `real 207.64`. `grep -c -i skipped` gives `0`.
  - `date -u`: 2026-09-26T00:31:55Z before, 00:35:23Z after.
  - Environment: Python 3.14.3, OpenSSL 3.6.3, Docker 29.8.0, this Mac.
  - The loader's per-module counts sum to the same 186: 3 + 13 + 13 + 53 + 11 + 12 + 18 + 9 + 4 + 21 + 7 + 5 + 17.
- **`python3 evals/check_landing.py --base 23cf69b7 --head HEAD`**, run as its own command (`env -C <worktree>`), gave `check_landing exit=0`. Verbatim:
  - `check_landing: base 23cf69b7  head HEAD  1 commit(s)  8 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer` (`fix_plan.md untouched`, `session/HANDOFF_LOG.md untouched`)
  - `• trailers: ✓ 1 commit(s), parsed by git interpret-trailers --parse` · `01a12ae declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 23c`
  - `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`
  - `• person-data: ✓ clean over 125 added line(s) in 8 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`
  - `check_landing: ✓ all five checks clean`
- **Extra, read-only, disclosed:** the same checker with `--base origin/main` (= `df55890c`) gave `exit=1`: `✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD`. See A1.
- **`python3 <worktree>/tools/archmap.py --check`:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **`git status --porcelain --ignored --untracked-files=all | wc -l`:** `0` after every run. That includes no `__pycache__`, because every run carried `PYTHONDONTWRITEBYTECODE=1`.

## The walls

- **Sealed paths:** none was touched (the checker's check 1).
- **Marked lines:** none was touched (above).
- **Person-data:** clean over the 125 added lines (the checker's check 5). The plants use only the module's fictional `…a1`/`…b2` tenants and my `…c3`. The verifier fixture uses the test's own fictional tenant. I print no key and no person-data.
- **My walls:** I opened nothing under `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`, and no `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or the vault. I wrote nothing in any worktree and touched no other worker's container.
- **Disclosed:**
  1. `git ls-files | grep -i DEPLOY_RUNBOOK` printed the **name** `sheets/DEPLOY_RUNBOOK.md` and nothing of its contents.
  2. Several searches were scoped by pathspec to non-walled directories (`web`, named product files, `proof`) and so carried no exclusion list. The repository-wide searches carried all six exclusions. None printed a line from a walled path.
  3. **One slip against §8:** the verifier drive ran as `cd <my scratch dir> && … python3 ca_drive.py`, which is a `cd` in a command chain. It ran in my own scratch directory and was not a record command. Every later command used absolute paths or `env -C`.

## The sentences left (the maker's section)

- **`infra/README.md:77-79`: the reason is true.**
  - `infra/README.md:57-59` introduces the block as "The §IV-A order, from `DEPLOY_RUNBOOK.md` §IV-A, verbatim". `git ls-files` places that runbook only at `sheets/DEPLOY_RUNBOOK.md` (name only, not opened).
  - The sentence describes the route's answer, which is `app.py:1241`'s `elevate_safety_line=_safety_line_elevated()`, not a surface.
  - Door 4587 itself listed it as "borderline … describes the route's return value". Whether the sheet still carries these words is not established by me either.
- **`app.py:564-565` ("does the surface elevate the 911 line? Read once …"): the reason is true.** It is a question labelling the computed flag, not a claim.
- **`app.py:173` ("a spurious interstitial costs a moment …"): the reason is true.** It is the reasoning for failing toward open.
- **`test_paging.py:7` ("at 2 AM nothing carried either to a human"): the reason is true.** It is past tense, still true, and the new `:3-4` says nothing reaches anyone yet.
- **`console_api.py:63` ("the one act taken on a person's task"): the reason ("I did not measure it") is a true account of the maker's own act.**
  - I did not measure it either. `POST /stale/{task_id}/resolve` (`:1280`) is another act on a task, and whether a stale task counts as "a person's task" is not established.
  - Door 4587 did not list it.
- **Is any left sentence one door 4587 measured false?** **No.**
  - Door 4587's list was the maker's five plus seven more. Every one of the twelve changed at this tip except `infra/README.md`, which 4587 called borderline.
  - I found one further sibling that neither door 4587 nor the maker listed (A4).

## BLOCKING

**None.**
- Every changed sentence holds against the bytes I read or drove, and the README's "Run it" is GREEN as typed.
- The probe's change names strictly more: 54 of 54 tables flip from NotProbed to the READ leaks under the A6 plant, and the refused seed alone is still NotProbed on 54 of 54. No red on main is green on the tip.
- Its new control is red on main's probe body and green on the tip.
- No product logic changed: the AST witness is equal for `app.py` and `console_api.py`, and every changed line there is a docstring or comment line.
- The one imprecise new universal (A2) is not a false claim of what the platform does. Its operative claims were measured true, and its counter-cases either verify under no bundle (unanchored) or were not driven by me (a mid-life authority change). I weighed it and put it under Advisory.

## Advisory

- **A1. The landing must be a fresh cut from current main.**
  - `check_landing --base origin/main --head HEAD` refuses at `df55890c` (exit 1, "not … an ancestor").
  - The drift's 7 paths are disjoint from the unit's 8 (`grep -x -F` exit 1). The bytes the new sentences cite in the drifted files (the four ledger rows and `worker.py:2028`) are unchanged at `df55890c`.
  - Cut from current main, cherry-pick `01a12ae0`, and run `check_landing --base origin/main --head HEAD` and `tools/archmap.py --check` on the cut, both exit 0 before the push.
- **A2. `verifier/README.md:39-40`, "Today every export anchors to one local test authority, so one bundle suffices", is wider than the bytes.**
  - On a campus whose worker has no `SPINE_LOCAL_TSA_DIR`, nothing anchors (`worker.py:2016-2020`, and `:2186-2189` prints "an unanchored export cannot verify"). Its export anchors to no authority, and the verifier answers `RED [coverage]: no checkpoint verified` (`verify_libration_export.py:468`) under any bundle.
  - The pin is read once per boot (`:2028-2034`). A campus whose worker was restarted on a different local authority could hold tokens from two local authorities. I did not drive such an export, so whether one bundle then suffices is not established.
  - The sentence's purpose holds: one bundle for an export anchored under one configuration, repeatable `--ca`, and no signer anchoring to two independent TSAs. The measured GREEN stands.
  - Suggested wording: "Today each anchored export's tokens come from the one local test authority its worker pinned, so one bundle suffices; …".
- **A3. "F-7" has no key in a stranger's document.**
  - `PROMPTS_RATIFICATION.md:272` uses F-7 for "the graph slice has no builder". The TSA pair's F-7 resolves only through `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md:85` (row 28, "Production TSA pair … DECISION") and `:241`.
  - The README's first mention (`:9`) is keyed through G-I-6g. The second, "(the production TSA pair, F-7, is not built)" at `:41`, is not.
  - Optional: drop the id there or point it at G-I-6g.
- **A4. A further sibling still says what the bytes do not do.** It predates this unit and is in neither door 4587's list nor the maker's.
  - `packages/spine/tests/test_walk_front.py:220-221`: "the piece-2 endpoint a member's browser reads then says ELEVATE". This is present tense, and no browser reads it (web grep exit 1).
  - Borderline, and probably fine:
    - `understand/pipeline.py:672` and `tests/test_pipeline.py:344`: "would elevate the 911 interstitial on the intake surface" (conditional).
    - `tests/test_walk_join.py:43` and `ARCHITECTURE_MAP.md:1400`: "The web/ render of the elevated interstitial is piece 4's other half" (owed).
  - This is for the next docstring unit.
- **A5. The brief's per-file figures do not match the bytes; the maker's do.**
  - The brief gives test_intake_interstitial +14/−15, test_rls_probe +43/−18 and README +19/−10.
  - `git diff --numstat` (Myers) gives 15/14, 42/19 and 20/9. `--patience` and `--histogram` give 14/13 for the interstitial file (a blank line aligns differently), and 42/19 and 20/9 for the others.
  - None of these gives the brief's numbers. The landing message should take its figures from the cut's own numstat (§3.18).
- **A6. The commit message's GREEN is unscoped.**
  - "the --ca example is the local test authority's CA, which verifies today's export (GREEN, exit 0)": the GREEN was measured on the test fixture's export only. The maker's own could-not-verify reads "I drove no worker-produced export".
  - The same message scopes the RED ("measured on the fixture's export"), and the README scopes its RED too.
  - The re-cut's message should scope the GREEN the same way (§3.17).
- **A7. Two small figure slips in the maker's report.**
  - The maker cites `test_intake_interstitial.py:84` as asserting the field on submit. `:84` asserts the status code; the field is at `:85`.
  - Every other line cite I checked holds: G-I-6g `:213`, G-A14-f `:333`, I-10 `:245`, J-2.unavailable `:229`, RULINGS `:42`, `worker.py:2028`, `app.py:188-189`/`:574`/`:585`/`:651`/`:736-737`, `test_model_routing.py:482`/`:492`, `notice_read.py:308`, `verify_libration_export.py:143`, `0002:250`.
- **A8. The new control and failure mode 4's sentence go beyond the brief's letter, as the maker disclosed.**
  - Under PR-17 (TESTING_DOCTRINE §8.6), a guard's can-it-fail control lives with the guard, and this one was written red first. I reproduced its red on main's probe body.
  - Its S2 is not established (no E\* run).
  - Keeping or dropping it is the orchestrator's call. I see no ground in the bytes to drop it.

## Could not verify

- **`test_suite_integrity`.** The brief does not name it, so I did not run it. Its loader count is 6, which reconciles the maker's `Ran 192` over 14 modules with my 186 over 13. The loader counts 5 tests in `test_rls_probe`, and the module defines 5 `test_` methods.
- **`EvidenceRow.claim`** (model output typed `Any`), for embedded member or reporter refs. The console heading is verified on named fields only, the same hedge as the maker's.
- **A worker-produced export, and an export anchored under two local authorities.** Only the test fixture's export was driven (A2). The OS bundle was measured only as `/etc/ssl/cert.pem` on this Mac.
- **Signal S2 for the new control.** I ran no E\* test on main's probe body.
- **Whether anything outside this repository reads `/api/intake/safety-posture` or `safety_line_elevated`.** My web claims are scoped to `web/`.
- **`console_api.py:63`'s "the one act taken on a person's task".** Not measured.
- **The contents of `sheets/DEPLOY_RUNBOOK.md`.** It is walled, so whether it still carries the words `infra/README.md` quotes is not established.
- **The cut onto `df55890c`.** I did not attempt it, because it would write. A clean apply is inferred from the disjoint paths, not measured.
- **CI.** Every run here is local: macOS, Python 3.14.3, OpenSSL 3.6.3, Docker 29.8.0. CI's Python 3.12 was not run.
- **A DELETE leak past a refused seed.** `spine.reports` grants no DELETE, and I did not plant one on a table that does.

## Cost

- **Agents spawned:** 0.
- **Tokens:** about 255k of context, by the harness's remaining-token counter: 14,987,331 after reading the brief and about 14,732,000 at this report. That counts everything the session consumed and is not a billed figure.
- **Tool uses:** about 55.
- **Wall time:** 05:53 IST (the first `date`) to about 06:15 IST.
- **Docker:** only `spine-intake-test-pg-4608`. It was built by the verifier drive, the probe drive, the red module run, and the one-process run (whose modules build their own database), and was removed at the end.
- **Deliberately not done:**
  - running `test_suite_integrity` (not named in the brief);
  - any E\* run;
  - any worker-produced or two-authority export;
  - any cherry-pick onto current main.

SAFE

## Confirmation at 7a73fb93

Written 2026-09-26 06:2x IST. The clock read `Sat Sep 26 06:23:14 IST 2026` at the cleanup. This is the same door, 4608, confirming maker 4593's second commit at the coordinator's request. I made nothing and spawned no agents.
- **Worktree:** a detached throwaway, `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4608-recheck`. It was removed at the end: `worktree remove exit=0`, `ls` says "No such file or directory", and `worktree list | grep -c door-4608` gives `0`.
- **Container:** `spine-intake-test-pg-4608`. At the end, `docker ps -a --format '{{.Names}}' | grep -c 4608` gave `0`.
- **Refs:** `git ls-remote` gives `7a73fb93dd3c12668af3f79057182143ab3cf7c9 refs/heads/claude/sibling-sentences-4593`, whose parent is `01a12ae0`, whose parent is `23cf69b7`. `main` is still `df55890c`.

### The diff is those two files and those points

- **Files:** `git diff --numstat 01a12ae0 7a73fb93` gives `4 3 packages/spine/tests/test_walk_front.py` and `4 3 verifier/README.md`. Nothing else changed.
- **My A2 is taken, in my suggested form, with a scope clause added.** `verifier/README.md:38-42` now reads: "Today each anchored export's tokens come from the local test authority its worker pinned, so one bundle suffices while the worker keeps that one authority; no signer here yet anchors an export to two independent TSAs (the production TSA pair is not built; G-I-6g, above)."
- **My A3 is taken by dropping the id.** `grep -n 'F-7' verifier/README.md` finds one line, `:9`, the mention keyed through "the capability ledger's row G-I-6g" at `:11`. The second mention now cites "G-I-6g, above".
- **My A4 is taken.** `test_walk_front.py:220-223` now reads "the piece-2 endpoint a member's browser would read then says ELEVATE (no browser reads it yet: nothing under `web/` names it; the capability ledger's G-A14-f)". The borderline conditionals are left, as my A4 allowed.
- **The test file changed only in a docstring.** `test_walk_front.py` gives `code-minus-docstrings equal=True; full-ast equal=False` (the same docstring-blanking AST compare as before, 01a12ae0 against 7a73fb93).
- **No marked line changed.** `grep -c -e '⌁' -e '⚑'` over the diff gives `0`.
- **Neither new path is in main's drift.** `grep -x -F` against `git diff --name-only 23cf69b7 df55890c` gave exit 1.

### Each new sentence against the bytes

- **The README against `worker.py:2016-2034`.** `git diff --quiet 01a12ae0 HEAD -- packages/spine/worker.py verifier/verify_libration_export.py web` gave exit 0, so these bytes are the ones I read in the first pass.
  - With no `SPINE_LOCAL_TSA_DIR`, the worker returns `None` (unconfigured) and anchors nothing. So scoping the sentence to "anchored" exports removes the case my A2 named.
  - Otherwise it reads the pin once (`ca = env.get("SPINE_TSA_CA") or os.path.join(where, "ca.crt")`, then `pin = f.read()`) and signs with `local_tsa_signer(tsa_dir)`.
  - Every token is checked by `verify_reply(query_der, token, pinned)`, and a refusal raises `ValueError("the pinned authority refused the token")` before anything stores it (`:2036-2046`). So each stored token is one the pinned authority vouches for.
  - "while the worker keeps that one authority" carves out the mid-life authority change, which I did not drive.
  - **Holds.**
- **The README against `verify_libration_export.py:468`.** An export with no verified checkpoint is `RED [coverage]: no checkpoint verified — this proves nothing` (`:454`, `:468`) under any bundle. The new sentence makes no claim about such an export. **Holds.**
- **The test against the web grep.** `git grep -n -i -e 'safety-posture' -e 'safety_posture' -e 'elevate_safety_line' -e 'safety_line_elevated' -e 'elevateSafety' -e 'intake/safety' -- web` gave `web-grep exit=1`.
  - "nothing under `web/` names it" is true of the endpoint's path.
  - The test's own assertions are on that endpoint: `GET /api/intake/safety-posture` with `elevate_safety_line` false, then true (`test_walk_front.py`, the lines after the docstring).
  - **Holds.**

### The runs

- **Four modules, one process:** `env -C <worktree> SPINE_TEST_WORKER=4608 PYTHONDONTWRITEBYTECODE=1 /usr/bin/time -p python3 -m unittest packages.spine.tests.test_third_party_verifier packages.spine.tests.test_walk_front packages.spine.tests.test_fictional_register packages.spine.tests.test_corpus`
  - Result: **`Ran 92 tests in 82.924s`** / **`OK`**, with `modules exit=0` and `real 83.33`. `grep -c -i skipped` gives `0`.
  - `date -u`: 00:51:22Z before, 00:52:45Z after.
- **`python3 evals/check_landing.py --base 23cf69b7 --head HEAD`**, run as its own command, gave `check_landing exit=0`. Verbatim:
  - `check_landing: base 23cf69b7  head HEAD  2 commit(s)  9 path(s)`
  - `• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
  - `• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer`
  - `• trailers: ✓ 2 commit(s), parsed by git interpret-trailers --parse` · `7a73fb9 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 23c` · `01a12ae declares: …` (the same)
  - `• digests: ✓ 0 claim(s) added, 0 checkable against the tree`
  - `• person-data: ✓ clean over 130 added line(s) in 9 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`
  - `check_landing: ✓ all five checks clean`
- **`python3 <worktree>/tools/archmap.py --check`:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap exit=0`.
- **`git status --porcelain --ignored --untracked-files=all | wc -l`:** `0`.
- **The walls:** I opened no walled path, wrote nothing in any worktree, and used no `cd`. Every command used absolute paths or `env -C`.

### Each finding's new state

- A2, A3 and A4 are taken, as above.
- A1 stands. The landing must be a fresh cut from current main (`df55890c`), with `check_landing --base origin/main --head HEAD` and `archmap --check` run on that cut. There are now two commits to cherry-pick, `01a12ae0` and `7a73fb93`, or their squash.
- A5, A6, A7 and A8 were not asked of the maker and stand as written. A6 applies to the re-cut's message.

### BLOCKING

**None.**

### Advisory

**None new.**

### Could not verify

- Everything in the first pass's list still stands.
- **The mid-life authority change.** An export whose tokens come from two local authorities is now outside the sentence's claim, by its "while the worker keeps that one authority". I still did not drive one.
- **Modules I did not run here.** At this commit I ran only the four modules the coordinator named. The first pass's thirteen modules ran at `01a12ae0`. This commit changes only a README and one docstring, and the AST witness shows that docstring change is the only change to `test_walk_front.py`.

### Cost

- **Agents spawned:** 0.
- **Tokens:** about 8k of context by the harness's counter, from about 14,715,500 when the message arrived to about 14,707,000 at this append. That is not a billed figure.
- **Wall time:** 06:20:55 IST to about 06:24 IST. That covers one module run of 82.924 s (its own `Ran` line), one checker run and one archmap check.

SAFE
