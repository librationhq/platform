# DOOR 4551 — M-4, journey rehearsal 3 of 5: Recipient, receiving protective guidance (maker 4546)

Door: worker 4551 (Opus 5.5, xhigh). I made none of this unit. I spawned no agents. My only container was `spine-intake-test-pg-4551`. My throwaway worktree was `<scratchpad>/4551/wt`, detached at the tip. Inside it I planted sabotages, restored each one with `git checkout --`, and removed the worktree at the end (`git worktree remove`, exit 0). Everything else I wrote went under `<scratchpad>/4551/` only. I opened nothing behind the walls.

Throughout, `<scratchpad>` means `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad`, and `<wt>` means `<scratchpad>/4551/wt` (now removed).

## The tip and the bytes

- **Tip.** `24b20f026469b98225f8892661f9bd457729d4c4`. `git rev-parse origin/claude/m4-j3-recipient-guided-4546` returned exactly that sha at my start (2026-09-25T11:37:36Z, read from `date -u`). `git merge-base --is-ancestor d96e4277 24b20f02` exited 0.
- **Commits on the base.** `git log --oneline d96e4277..24b20f02` lists **two** commits: `e6ddd721` (the module and the map) and `24b20f02` (⑥ reordered, the red-first record, the gap rows). My brief says "one commit on origin/main d96e4277". The branch carries two (A10).
- **Files.** `git diff --stat d96e4277 24b20f02`, verbatim:
  ```
   ARCHITECTURE_MAP.md                                |   3 +-
   .../spine/tests/test_journey_3_recipient_guided.py | 526 +++++++++++++++++++++
   2 files changed, 528 insertions(+), 1 deletion(-)
  ```
  Only the module and the map. There is no product file, no migration, nothing under `exchange/`, and no sealed path.
- **The map.** `python3 tools/archmap.py --check` in the worktree (the tool resolves its root from `__file__`, line 43) printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` and exited 0. The map's diff is the count line `131 files … 125 match` → `132 files … 126 match`, plus the added line `- test_journey_3_recipient_guided.py`.
- **Fingerprints** (`git show 24b20f02:<f> | shasum -a 256`; `| wc -l`):
  - The module: `9809a50f0dc30c143bd91a33b7f99c0350cc32de4df0a1ea87290678494983c2`, 526 lines.
  - The map: `f1375955dc6c50ea8f3e4ccce3f3fc2cdcd9bf0cfb48853ab1d4769a6ced157e`, 1417 lines.
- **`origin/main` has moved.** It read `94a280e3` at my start, which is journey 5's landing. Main's map already reads `132 files … 126 match`, with journey 5 in its list (`git show origin/main:ARCHITECTURE_MAP.md`, line 838). So this branch's map line conflicts with main by construction (A7).

## The legs

I read the module whole, along with every helper it borrows from `test_living_loop.py`: `setUpClass` (from line 384), `_beat` (527), `_notice_of` (608), `_rows` (648), `_sign_in` (665), `_report` (671), `_authority` (2392) and `_skeptic` (2498).

After the fixture, every act by a member, a recipient or a named human is an HTTP route through the TestClient, and every machine act is `worker.beat`. The module's own direct SQL is:
- three reads: `delivery_projections` (lines 281–286), `send_policy` (427–435) and `chain_state` (501–504);
- one write, ⑤'s `UPDATE`, which the schema refuses (349–354). The docstring declares it.

The seams are the ones the docstring declares: the stubbed model, `Phones(loop.FakeWire)` and `loop.FakeMail` (no provider is wired in a running process, ruling 71), and the local test-TSA.

No leg is faked:
- `Phones` stands in for a provider the tree does not have. `SendAmbiguous` is `sms.py`'s own Protocol contract.
- Every property is an exact equality or an exact set, so an empty system fails. For example, an empty chain gets `RED [chain]` from the CLI, and an empty queue fails ④'s exact list.

| leg (module lines at the tip) | property asserted | refusal asserted | organ or seam | verdict |
|---|---|---|---|---|
| ① authorized (240–266) | the drafting beat leaves the notice `draft` (247); words shown before signing (`source: notice_columns`) are byte-equal to the words the signature binds (`source: signed_artifact`) (249, 263–266) | cookieless approve 401 (255–256); body naming `approver_ref` 422 (258–260) | organ: `POST /api/reports`, `worker.beat` (stubbed model seam), `POST /api/console/notices/{id}/approve`, `GET /api/console/cards/{id}/notices` | holds as claimed; the drafting beat carries no wire, so "stops at a draft" is witnessed as a state, not as "no bytes left" (no claim beyond that) |
| ② the wire (268–293) | one beat, four fates, the exact row dict (274–280); Okafor's phone body = signed words + `\n` + her own `/n/{page_token}` (287–293) | `phones.sent == [Okafor]`, so Nadia's STOPped number never reached the wire (271–273) | organ: `worker.beat` → dispatch/`run_send`; seam: `Phones(loop.FakeWire)` (ruling 71: no provider wired in a running process) | holds as claimed |
| ③ the page (295–319) | the link off her phone, no session, 200; triad + 911 + "not published here yet" + first tap "was not added" (306–312) | unknown uuid 404 (313–314); no other resident's ref/number/token, not her own ref/number (299–305); the card's open notices read names no resident (315–319) | organ: `GET /n/{token}`, `GET /api/console/cards/{id}/notices` (cookieless, the declared-open read) | holds as claimed; the "first tap uncounted" leg assumes the tap lands inside 10 s of the accept (maker's concern 7: fails red, never false green) |
| ④ the last inch (321–344) | the dispatching beat opened 2 (323); the queue for this notice is exactly `[(Wren, channel_failed, True), (Nadia, endpoint_suppressed, False)]` (329–333); after the resolve, Nadia alone (344) | cookieless queue read 401 (324–327); body naming `resolver_ref` 422 (340–342) | organ: the beat's last-inch sweep; `GET /api/console/escalations`; `POST /api/console/escalations/{task}/resolve` | holds as claimed (see my D5 on "first") |
| ⑤ the unknown (346–356) | Tam's row `outcome_ambiguous` (asserted in ②) | a direct `UPDATE … SET state='queued'` raises "may not move outcome_ambiguous → queued" | the schema trigger (0089's edge list), driven by the module's one direct write — a probe write, declared in the docstring | holds as claimed |
| ⑥ one channel (358–401) | Okafor's STOP (200, `consent`); correction 200; the apology beat puts nothing on SMS and exactly Okafor's address on email (387–391); the apology queue is exactly Nadia and Okafor, both `endpoint_suppressed` (392–395); the apology's SMS and email rows exact (396–401) | `actor_ref` in body 422 (370–372); harmed set as a string 422 (373–376) | organ: `POST /webhooks/sms/inbound`, `POST /api/console/cards/{id}/corrections`, `worker.beat` (fold), `POST /api/console/cards/{id}/confessions`, `worker.beat` with the two fake wires | holds as claimed |
| ⑦ the clock (403–423) | the second confession (3 s expiry) meets a wireless beat (`dispatch` `unconfigured`, 415), then after 4 s a wired beat sends nothing (419–420) and the notice stays `approved` (423) | exactly one refused item, naming `EXPIRED` (421–422) | organ: routes as ⑥, `worker.beat` → `dispatch.current_epoch`'s expiry leg against the database clock | holds as claimed |
| ⑧ the second tap (425–443) | after the policy window (measured on the database clock) the tap is counted and says a fetch is no claim of reading (438–440); her row stays `('gateway_accepted', None)` (441–443) | — (none claimed) | organ: `GET /n/{token}`; a read of `spine.send_policy` | holds as claimed |
| ⑨ the stranger (445–522) | the beat folds and anchors; `_skeptic`: route export → file → published CLI in its own process, `--ca` and `--head` pinned, exit 0, `GREEN:`, "head pinned and reached"; from the verified file: 12-literal story in order, the exact human-act Counter, 4 `(channel, to, wire)` moves out of `sending`, 4 withheld seals, the page-fetch payload's exact keys and count | cookieless export 401 (450–453); the route's bundle with Wren's `failed` rewritten `gateway_accepted`, same pins, another process: exit 1, `RED [canonical]` (501–522) | organ: `worker.beat`, `GET /api/console/cards/{id}/export`, the published CLI (`verifier/verify_libration_export.py`) by `subprocess.run([sys.executable, VERIFIER, …])` | holds as claimed; "each wire answer" and "each withheld leg" are asserted as SETS (duplicates collapse; the per-person counts are pinned earlier in ② and ⑥) |

**The docstring's "not walked" list against the ledger's rows** (`exchange/CAPABILITY_LEDGER.md` at the tip, lines 219 and 227–230):
- **J-3.** The ledger says fake wires only, no provider and no reply path. The module names "a reply path and a real wire" as not walked. This matches.
- **J-3.delivery.**
  - The module walks the refusal to `failed` plus its task (②④). It walks the ambiguous row as terminal, with the reconcile move refused by the schema (⑤), and names the missing reconcile.
  - "No reaper and no dead-letter" is named. `worker.py` says so itself at lines 197–199.
  - The three U11i holds are named as unproducible, and I checked each reason:
    - `git grep` finds no production `INSERT` or `UPDATE` on `spine.declared_dependencies`.
    - `issue_correction` has exactly one production caller, `console_api.py:2536`.
    - `cascade.py:140–146` says a harm correction is "never held … never staggered".
    - Their fixture witnesses exist at `test_terminal_organ.py` lines 967/997, 1138/1140 and 1229.
- **J-3.stale-approval.** The module walks the expiry leg (⑦) and names the freeze as walkable but not walked. It does **not** name the row's other two gaps: G-1 ("not on `main`"), and the fence's revocation, cap and release legs, which it does not walk. The revocation leg is not walkable: my `git grep` for `SET revoked_at` in production code outside the tests printed nothing. Whether the cap and release legs can be walked through routes I did not establish (Could not verify). This is an omission from the honest account, not an overclaim (A5).
- **J-2.unavailable.** The module walks this row's last-inch half (④'s queue read and resolve). It names the high-need page to the on-call as walkable but not walked: this campus configures no window or on-call contact. The page is walkable with fixture rows, so this is a declared choice (A5).
- **J-all.privacy.** ③'s page and the card's open read, ⑨'s cookieless export, and the fetch band. There is no overclaim.

Nothing unwalkable is claimed as walked. ⑤ claims the schema's refusal, never a reconcile.

## The sabotages

**The module, green at the tip.** `SPINE_TEST_WORKER=4551 python3 -m unittest packages.spine.tests.test_journey_3_recipient_guided` exited 0. The last lines:
```
Ran 1 test in 36.987s

OK
```

**The maker's forty, re-driven at the tip (not at `e6ddd721`, where the maker measured all but S30).** My harness is `<scratchpad>/4551/redrive.py`. For each sabotage it:
- applied the maker's own kept diff, `scratchpad/4546/sabotage/S<nn>.diff`, with `git apply`;
- ran the module under worker 4551;
- restored with `git checkout -- <file>`;
- asserted `git status --porcelain` empty before moving on.

Before the runs, `git apply --check` accepted all 40 diffs, and each diff has exactly one `@@` hunk. The results are in `<scratchpad>/4551/maker-redrive.jsonl`: **40 of 40 RED, and 40 of 40 restored clean.** Each red is at the leg the maker claims. The "module line" is the deepest frame inside the test method, taken from each log in `<scratchpad>/4551/sab/M<nn>.log`.

| maker id | maker's claim | file | at the tip: verdict · module line (leg) · first failing line |
|---|---|---|---|
| S01 | ① the beat stops at a draft | `worker.py` | RED · 247 (①) · `AssertionError: 'approved' != 'draft'` |
| S02 | ① a cookieless approve is 401 | `console_api.py` | RED · 255 (①) · `AssertionError: 200 != 401 : an unwitnessed caller authorized a notice` |
| S03 | ① a body naming an approver is 422 | `console_api.py` | RED · 258 (①) · `AssertionError: 200 != 422 : a body named the human a notice flies under` |
| S04 | ① the words shown are the words the signature binds | `compose.py` | RED · 264 (①) · `AssertionError: Tuples differ: ('sig[154 chars]is known. — Meridian Ridge University (synthetic…` |
| S05 | ② Nadia's STOPped number never reaches the wire | `send.py` | RED · 271 (②) · `AssertionError: Lists differ: ['+15550153', '+15550152'] != ['+15550152']` |
| S06 | ② Wren's refusal is recorded failed | `send.py` | RED · 274 (②) · `AssertionError: {'loop-nadia': ('endpoint_suppressed', 'opted_ou[190 chars]er')} != {'loop-okaf…` |
| S07 | ② Tam's lost send is recorded outcome_ambiguous | `send.py` | RED · 274 (②) · `AssertionError: {'loop-nadia': ('endpoint_suppressed', 'opted_ou[169 chars]er')} != {'loop-okaf…` |
| S08 | ② her phone carries exactly the signed words | `send.py` | RED · 288 (②) · `AssertionError: "Camp[142 chars]. — Meridian Ridge University (synthetic) Reply HELP for help."…` |
| S09 | ② her phone carries her own link | `send.py` | RED · 292 (②) · `AssertionError: '/n/94c4c78f-4a67-4fce-8e25-726fd7b2dff0' != '/n/2df99791-8a92-4322-bbb2-944273…` |
| S10 | ③ the page names no other resident | `app.py` | RED · 301 (③) · `AssertionError: '+15550151' unexpectedly found in "<!doctype html><meta charset=utf-8><meta nam…` |
| S11 | ③ the page prints not her own ref or number | `app.py` | RED · 304 (③) · `AssertionError: 'loop-okafor' unexpectedly found in "<!doctype html><meta charset=utf-8><meta n…` |
| S12 | ③ the triad: owner | `app.py` | RED · 312 (③) · `AssertionError: 'Owner: seat-loop-desk.' not found in "<!doctype html><meta charset=utf-8><meta…` |
| S13 | ③ the triad: approver | `app.py` | RED · 312 (③) · `AssertionError: 'Approved by dean-rivera on ' not found in "<!doctype html><meta charset=utf-8>…` |
| S14 | ③ the triad: validity | `app.py` | RED · 312 (③) · `AssertionError: 'This notice is valid until ' not found in "<!doctype html><meta charset=utf-8>…` |
| S15 | ③ the page says its content is not published there | `app.py` | RED · 312 (③) · `AssertionError: "The notice's own content is not published here yet." not found in "<!doctype h…` |
| S16 | ③ the 911 line | `app.py` | RED · 312 (③) · `AssertionError: 'If this is an emergency, call 911.' not found in "<!doctype html><meta charset…` |
| S17 | ③ a tap inside the ruled window is not counted | `app.py` | RED · 312 (③) · `AssertionError: "Opening this page was not added to this notice's delivery record." not found i…` |
| S18 | ③ an unknown token is a flat 404 | `app.py` | RED · 313 (③) · `AssertionError: 410 != 404 : an unknown token is not the flat miss` |
| S19 | ③ the card's open read names no resident | `notice_read.py` | RED · 318 (③) · `AssertionError: 'loop-wren' unexpectedly found in '{"card_id":"c14aceac-a216-4b86-86f5-f2c6b11a…` |
| S20 | ④ a cookieless queue read is 401 (R3) | `console_api.py` | RED · 324 (④) · `AssertionError: 200 != 401 : the queue that names people answered a cookieless caller (R3)` |
| S21 | ④ Wren high-need, first | `restore_reach.py` | RED · 329 (④) · `AssertionError: Lists differ: [('loop-nadia', 'endpoint_suppressed', False), ('[32 chars]lse)] …` |
| S22 | ④ the pin: Tam is on no queue | `restore_reach.py` | RED · 323 (④) · `AssertionError: 3 != 2` |
| S23 | ④ a body naming the resolver is 422 | `console_api.py` | RED · 340 (④) · `AssertionError: 200 != 422 : a body named the human who walked the last inch` |
| S24 | ④ a named human closes Wren's | `restore_reach.py` | RED · 343 (④) · `AttributeError: 'NoneType' object has no attribute 'isoformat'` |
| S25 | ⑤ the reconcile move is refused by the schema | `0089_the_accept_moment_stops_moving.sql` | RED · 350 (⑤) · `AssertionError: RaiseException not raised` |
| S26 | ⑥ a body naming the correction's human is 422 | `console_api.py` | RED · 370 (⑥) · `AssertionError: 200 != 422 : a body named the human who answers for the harm` |
| S27 | ⑥ a harmed set that is not a list is 422 | `console_api.py` | RED · 373 (⑥) · `AssertionError: 200 != 422 : a harmed set that is not a list was taken` |
| S28 | ⑥ R1: the apology goes through no STOP | `send.py` | RED · 387 (⑥) · `AssertionError: Lists differ: ['+15550153', '+15550152'] != []` |
| S29 | ⑥ 116: an SMS STOP stops only SMS | `send.py` | RED · 389 (⑥) · `AssertionError: Lists differ: [] != ['loop-okafor@example.edu']` |
| S30 | ⑥ the stopped channels open a last inch | `send.py` | RED · 392 (⑥) · `AssertionError: Lists differ: [] != [('loop-nadia', 'endpoint_suppressed', Fal[46 chars]lse)]` |
| S31 | ⑦ an expired apology never flies | `dispatch.py` | RED · 419 (⑦) · `AssertionError: Lists differ: ['+15550154'] != []` |
| S32 | ⑧ a counted fetch moves no row | `app.py` | RED · 441 (⑧) · `AssertionError: Tuples differ: ('carrier_delivered', None) != ('gateway_accepted', None)` |
| S33 | ⑨ a cookieless export is 401 (C2-3) | `console_api.py` | RED · 450 (⑨) · `AssertionError: 200 != 401 : the export, which names residents, answered a cookieless caller (C…` |
| S34 | ⑨ GREEN in its own process, head pinned | `console_api.py` | RED · 454 (⑨) · `AssertionError: 1 != 0 : RED [truncation]: the chain head is seq 46, not the pinned head seq 47…` |
| S35 | ⑨ this card's story in order | `restore_reach.py` | RED · 463 (⑨) · `AssertionError: 'restore_reach.resolved' not found in ['restore_reach.opened', 'restore_reach.o…` |
| S36 | ⑨ every human act is the reporter's or the seat's, counted | `compose.py` | RED · 466 (⑨) · `AssertionError: Counter({('correction.issued', 'dean-rive[94 chars]: 1}) != {('report.received'…` |
| S37 | ⑨ each wire answer names its wire | `send.py` | RED · 477 (⑨) · `KeyError: 'wire'` |
| S38 | ⑨ each withheld leg by person, channel and why | `send.py` | RED · 482 (⑨) · `AssertionError: Items in the first set but not the second:` |
| S39 | ⑨ the page fetch sealed with its band only | `app.py` | RED · 492 (⑨) · `AssertionError: Lists differ: ['delivery_id', 'fetch_count', 'fetched_by', 'first_fetched_at'] …` |
| S40 | ⑨ a failure dressed as delivered is RED [canonical] | `verify_libration_export.py` | RED · 519 (⑨) · `AssertionError: 0 != 1 : GREEN: 1 anchored card(s); all 47 events covered and verified against …` |

Notes:
- S22 (the Tam pin) goes red at the opened count (323), before the queue assertion; either one would catch it.
- S24 goes red through a product exception raised inside ④'s resolve POST (343), not through an assertion.
- S30 goes red at 392, the queue, as the maker's re-measure says.

**My own five.** Each is one hunk of product bytes, generated from HEAD's blob by `<scratchpad>/4551/mk_diffs.py` (the anchor had to occur; for D3 I took the first of its two occurrences, which is `current_epoch`'s). Each was run and restored the same way (`<scratchpad>/4551/mine-redrive.jsonl`, 5 of 5 restored clean).

| id | sabotage (one hunk) | module | leg |
|---|---|---|---|
| D1 · forged approval | `console_approve_notice` seals `approver_ref="dean-rivera"` instead of `operator.handle` (`console_api.py:1761`) | **GREEN** (`Ran 1 test in 31.954s`, OK) | ① — not caught (A1) |
| D2 · forged approval | `console_authorize_confession` without `Depends(require_operator)`, a fixed seat in its place (the S02 shape, on the route that authorizes the apology) | **GREEN** (`Ran 1 test in 31.939s`, OK) | ⑥/⑦ — not caught; not a claimed refusal (A2) |
| D3 · expired notice | `current_epoch`'s expiry leg `n.expiry <= now()` → `n.expiry <= now() - interval '1 hour'` (`dispatch.py:258`) | **RED** at 419 (⑦): `Lists differ: ['+15550154'] != []` | ⑦ caught |
| D4 · export altered before the stranger | the export route adds a key to the last dict payload of the bundle it serves (`console_api.py:1501`) | **RED** at 454 (⑨, `_skeptic`): `1 != 0 : RED [canonical]: event seq 47 — the canonical bytes do not reflect the event's own columns` | ⑨ caught, by the CLI in its own process |
| D5 · high-need first | the queue's `ORDER BY t.high_need DESC, t.opened_at ASC, t.member_ref` loses `t.high_need DESC` (`escalation_read.py:166`) | **RED** at 329 (④): Nadia listed before Wren | ④ caught, so "first on the seat's queue" is witnessed by the order and not by luck |

## The stranger's process

**The calls.** Both verifier runs in the module are `subprocess.run([sys.executable, VERIFIER, path, "--ca", ca_path, "--head", f"{head_seq}:{bytes(head_hash).hex()}"], capture_output=True, text=True, timeout=600)`:
- the route's export, through the borrowed `_skeptic` (`test_living_loop.py`, from line 2522);
- the dressed bundle (module lines 515–518).

`VERIFIER` is the path to `verifier/verify_libration_export.py` (`test_third_party_verifier.py:55–56`). That file imports only stdlib (its lines 107–118). The module imports only that path string. `grep -n "verify\|VERIFIER\|subprocess"` on the module finds no in-process verification anywhere. The head is read from `spine.chain_state` out of band, and the CA is the local authority's `ca.crt`.

**Captured.** I ran the committed module unchanged under `<scratchpad>/4551/capture_stranger.py`. That wrapper, in its own process only, copies each file handed to the verifier before calling the real `subprocess.run`. The run ended `Ran 1 test in 34.193s` / `OK`.
- The first call exited 0 and printed `GREEN: 1 anchored card(s); all 47 events covered and verified against your CA bundle(s) (head pinned and reached)`.
- The second (the dressed bundle) exited 1 and printed `RED [canonical]: event seq 26 — the canonical bytes do not reflect the event's own columns`.

**By hand, once, on the export the module produced.** I ran `python3 <wt>/verifier/verify_libration_export.py <scratchpad>/4551/stranger/call1/bundle.json --ca <scratchpad>/4551/stranger/call1/ca.crt --head 47:94cd9f6e647bdae576755ed75ffd6e00c70c79eacd633f2e0f4c269f517e8115`:
```
GREEN: 1 anchored card(s); all 47 events covered and verified against your CA bundle(s) (head pinned and reached)
anchored: card 7e55cb3d-75fb-43c6-bfb9-c6aa68a2feca at 2026-09-25T12:01:53Z (checkpoint 8a722adb-0de4-42ed-bafa-9694baa34f3c)
exit 0
```
Two more hand runs:
- The same command on the dressed bundle printed `RED [canonical]: event seq 26 — …` and exited 1.
- The good bundle with a wrong head hash at the same seq printed `RED [truncation]: the chain head is seq 47, not the pinned head seq 47 — …` and exited 1 (see A12 on that sentence).

**Local tools.** `openssl version` is `OpenSSL 3.6.3`; `python3 -V` is `Python 3.14.3`.

**What the module reads is what the stranger verified.** The verifier binds `tenant_id`, `seq`, `card_id`, `literal`, `actor.type`, `actor.ref` and `payload` in the canonical bytes (`verify_libration_export.py:366–369`). ⑨ reads only those fields, from the same file the CLI judged (`_skeptic` returns that file's events).

## The base modules

Each ran once on the tip under worker 4551, output to `<scratchpad>/4551/base-<module>.log`:
- `test_full_loop_rehearsal`: `Ran 1 test in 23.394s` / `OK`
- `test_living_loop`: `Ran 20 tests in 47.953s` / `OK`
- `test_walk_join`: `Ran 1 test in 21.429s` / `OK`

`test_walk_join` stops no database in its `tearDownClass` (lines 167–169 at the tip: `conn.close()` and `rmtree` only). Its run left `spine-intake-test-pg-4551` up. That container is mine, and I removed it (`docker rm -f -v spine-intake-test-pg-4551`, exit 0). `docker ps -a --filter name=spine-intake-test-pg-4551` then printed nothing (A13).

## The walls

- **Fictional data.** The only address-shaped string on the module's added lines is `wren@example.edu` (a regex scan of `git diff d96e4277 24b20f02 -- <module>`'s `+` lines for addresses and phone shapes). The residents' numbers come from the living loop's `EP`, `+15550151` to `+15550154`, which is the 555-01xx range. The campus, the seats (`dean-rivera`, `ops-lead`) and the references are the living loop's own fixtures. I found no real person-data and nothing from the vault.
- **My slip.** While reading the commit trailers, one of my commands printed the commits' git **author identity** to my session (the class is a real person's email address, from `git log --format=%ae`). It is not in the unit's bytes, and I have not reproduced it in this report.
- **The sealed set.** It is untouched: the diff names only the two files above.
- **Nothing else added.** There is no product change, and no new dependency (the imports are stdlib, `psycopg` and in-tree modules). There is no migration, config or mechanism. `Phones` is a 15-line test double: `loop.FakeWire` plus a body dictionary, raising the Protocol's `SendAmbiguous` for one number (A11).
- **The ledger.** It is not edited: `exchange/CAPABILITY_LEDGER.md` is outside the diff.
- **The maker's proposed rows.** All four stay AMBER, so no unbuilt leg is called GREEN, and the witness string names the real test. Checked against what the module witnesses, two phrases are not true as written (A3, A4). The rest is true to the module:
  - the J-3.delivery text on the ambiguity pin and the fixture-only holds;
  - the J-3.stale-approval parenthesis;
  - J-all.privacy's added witness.
- **E\*.** Admission to E\* and the `HEDGED` entry are left to the hand, correctly (A8).

## The report's claims, driven

| the maker's figure | driven | result |
|---|---|---|
| module 526 lines, sha256 `9809a50f0dc30c14…` | `git show 24b20f02:<f> \| wc -l`, `\| shasum -a 256` | equal |
| map 1417 lines, sha256 `f1375955dc6c50ea…` | the same | equal |
| `+526/−0` and `+2/−1`; "528 added line(s) in 2 file(s)" | `git diff --numstat d96e4277 24b20f02` | equal (526 + 2 = 528) |
| 126 modules; n=6 shard sizes `[21×6]`, journey 3 in shard 6; n=2 `[63, 63]`, shard 2; `check_complete` problems `[]` | `statespec_shards.discover()` / `partition()` / `check_complete()` (read-only functions, no runner) | equal; `os.cpu_count()` = 10 here |
| archmap byte-equal after regeneration | `tools/archmap.py --check` | equal (exit 0) |
| two commits, each with trailers `Landing-Basis`, `Co-Authored-By`, `Claude-Session` | `git log -1 --format=%B <c> \| git interpret-trailers --parse` | equal |
| 40 sabotages, all red | re-driven at the tip (above) | 40 of 40 red at the claimed legs |
| the stranger: GREEN, 1 card, 47 events; dressed bundle RED [canonical] at seq 26 | my capture and hand run | equal (the head hash differs per run, as it must) |
| door 4525's A7 in the export: seq 29 `restore_reach.resolved`, then seq 31 a fresh `restore_reach.opened` for Wren | read from my captured, CLI-verified bundle | equal: 28 opened (Wren, `channel_failed`), 29 resolved (human), 31 opened (Wren, `channel_failed`, `system_job`), all on notice `2fc5cb39…` |
| base modules green; living loop 20 tests | run once each | equal |

## The open concerns, measured

- **(a) The last inch a named human closed is reopened on the next beat (door 4525's A7).** I drove it on the real routes with `<scratchpad>/4551/probe_concerns.py`, `ProbeA_A7`, on the living loop's campus:
  - After the dispatching beat (Wren refused, Tam lost), the queue for the notice is Wren (task `1a9d74b0…`, `channel_failed`) and Nadia.
  - `POST /api/console/escalations/1a9d74b0…/resolve` returns 200, and the queue is then Nadia alone.
  - The next `worker.beat` returns `last_inch: {"opened": 1, …}`, and `GET /api/console/escalations` again shows Wren, under a **new** task `8d77ecda…` (`channel_failed`).
  - A second beat opens nothing more.
  - The module's own verified bundle carries the same shape (seq 29 → 31, above).

  So yes, it happens on the real routes. The cause is `restore_reach.py`'s `ON CONFLICT … WHERE resolved_at IS NULL` (lines 734–735), which guards only open tasks. The product says so itself in `correction.py`'s `correction_holds` docstring ("the last-inch sweep re-opens a task for the same person on the next beat after a human resolves one"). The module names this and does not assert it, which is honest (A9).
- **(b) The SMS says "Open the link in this message for what is known"; the page says the content "is not published here yet".** Confirmed:
  - The SMS sentence is in the seated template rows of `db/migrations/0104_the_words_a_frightened_person_reads_are_his.sql` (lines 60–80, `FOUNDER_RATIFIED`, `A45-RAT 2026-08-20`).
  - The page sentence is `packages/spine/api/app.py:1188–1189`.

  This is a product wording finding for the founder (the page owes "what is known"), not a ground against the unit. The module asserts the page's sentence, and names the gap in "not walked" (A9).
- **(c) An ambiguous apology leg on a reopened card.** I drove it with `ProbeC_ambiguous_apology`:
  1. `_to_the_gate`, then the terminal beat → `resolved`.
  2. A harm correction naming Tam, then `POST /cards/{id}/reopen`.
  3. The confession, then a beat with `Phones(lose={Tam})` and no email seam. Tam's only confession row is `('outcome_ambiguous', 'the transport died after the bytes left')`, with no email rows, and the notice is `notice_active`.
  4. `POST /notices/{id}/resolve` returns 200 (`notice_resolved`).
  5. Three further beats. Each returns `holds: [[<correction>, <notice>, "unreached", 1]]`, `base: reopened_for_correction`, `last_inch.opened: 0`, and **no task for Tam** (`tam_tasks: []`).

  So the maker's belief holds as measured. The hold is labelled `unreached`, whose own definition (`correction.py`'s `RETURN_HOLDS` comment) is "a channel still live and no task yet — the clock or the machine IS still running, and the last-inch sweep opens their task when it runs out". For this person nothing will ever run: `restore_reach.py:98` says an ordinary person with one ambiguous leg "is dropped PERMANENTLY". The card holds forever under a word that says the machine is working. This is a product finding, a sibling of door 4525's A10 on `no_last_inch`. The module neither walks nor claims it (A9).
- **The Tam pin's label.** It is honest:
  - ④ asserts Tam absent from the queue and calls it current, unruled behaviour.
  - The quotation "that gap is the wire-refusal gap one state over, it is NOT ruled" is verbatim at `restore_reach.py:66–67`, and line 98 adds "dropped PERMANENTLY".
  - 0089's edge list gives `outcome_ambiguous` no exit: `git grep "('outcome_ambiguous',"` across `db/migrations` prints nothing, and ⑤ is refused live.
  - S22 shows the pin moves when a cure counts the ambiguous row as closed, as the docstring says it must.

## BLOCKING

**None.**

## Advisory

- **A1. A forged approval under the seat's own name is invisible to this module (D1 stayed GREEN).**
  - The story signs every act in as one seat, `dean-rivera`. So an approve route that sealed a constant name instead of the session's handle passes: ①'s refusals still hold, and ⑨'s Counter still reads `("notice.approved", SEAT): 3`.
  - The docstring does not claim the approver's name is bound to the session. Its forged-approval refusals are the cookieless 401 and the body-named 422, and both bite (S02, S03). So I do not block on it.
  - It is still the brief's own named sabotage class, and it is uncaught here. The living loop already carries the device that closes it: `OTHER_SEAT`, "load-bearing rather than colour" (`test_living_loop.py:108–114`). Signing ①'s approval in as `ops-lead` and counting it by that name in ⑨ would, by my reading, turn D1 red. I did not drive that change. (The confessions bind the correction's human, C1b, so D1 does not touch them.)
  - I did not establish whether any other test refuses D1 (Could not verify).
- **A2. No cookieless refusal on the corrections, confessions or escalation-resolve routes (D2 stayed GREEN).**
  - The docstring claims none, so this is honest.
  - These are the three acting routes the journey uses beyond approve. A leg-⑥ refusal `401` on `POST /cards/{id}/confessions` would make the apology's authorization refusal-first like ①'s. That is a choice for the next revision, not a defect.
- **A3. The proposed J-3 row says "(the signed words and each recipient's own link, byte-equal to what the seat was shown)".**
  - The module asserts one phone, Okafor's, the only accepted send (lines 287–293).
  - Wren's is refused, Tam's is lost before the fake keeps a body, and Nadia's never reaches the wire.
  - It should say "the reached recipient's own link" (or "a recipient's").
- **A4. The proposed J-3.stale-approval row drops the sentence "The fence is witnessed in isolation." without saying so.**
  - The maker's §4 says it appends a witness. This row's proposed text instead replaces that sentence with the expiry parenthesis.
  - The module walks only `current_epoch`'s expiry leg. It does not walk the fence's compare-and-proceed at the wire (a change between claim and wire), so the dropped sentence is still true.
  - Keep the sentence and add the parenthesis. That is §3.17's rule: never drop a hedge.
- **A5. The "not walked" list is honest but incomplete for two rows it cites.**
  - J-3.stale-approval: G-1 is not on `main`, and the revocation, cap and release legs are not walked. Revocation has no production writer.
  - J-2.unavailable: the on-call page is walkable with fixture rows and was left out by choice. It is named as such.
  - Neither is an overclaim. A line naming G-1 and the unwalked revocation leg would complete the account.
- **A6. ⑨ asserts "each wire answer" and "each withheld leg" as sets.**
  - Duplicates collapse, so ⑨ alone would not see an extra identical move.
  - The per-person counts are pinned earlier (② `phones.sent`, the row dicts; ⑥ `phones.sent`, `mail.sent`, both row dicts). The journey as a whole does see one, so the word "each" is carried by the whole module and not by ⑨ alone.
- **A7. Landing mechanics (the maker's concern 1, confirmed).**
  - `origin/main` is `94a280e3`, and main's map already reads `132 files … 126 match` with journey 5.
  - A landing must be re-cut from current main, with `e6ddd721` and `24b20f02` cherry-picked and the map regenerated (expect 133/127).
  - The shard placement I drove (126 modules; shard 6 of 6, shard 2 of 2) is the branch's and will change on the re-cut.
- **A8. The OpenSSL hedge.**
  - The module drives the published verifier's OpenSSL path, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x.
  - It is not in `test_capability_ledger.py`'s `HEDGED` (lines 274–281 at the tip), so nothing mechanical stops a future row going GREEN on it alone.
  - The proposal keeps every row AMBER, which is right today. Adding the module to `HEDGED` is the hand's checker change, as the maker says.
- **A9. Three product findings, for the hand's docket, none against the unit.**
  - (a) Door 4525's A7 re-opens a task a named human resolved on the next beat. Measured on the routes above.
  - (b) The ratified SMS words promise "what is known" behind the link, and the page says the content is not published there.
  - (c) A reopened card whose harmed person's only confession row is `outcome_ambiguous` holds forever as `unreached`, a word that says the machine is still running. Measured above; the sibling of door 4525's A10.
- **A10. Records.** My brief says the unit is "one commit on origin/main `d96e4277`". The branch carries two, `e6ddd721` and `24b20f02`; the maker's report says two, correctly.
- **A11. Near-duplicate fake.**
  - `test_send_worker.py::FakeAdapter` (lines 68–84) already scripts refusal and ambiguity and keeps each body.
  - `Phones` re-derives the same behaviour on `loop.FakeWire`. Its refusal text differs, and ② asserts that text.
  - The maker's "No product fake raises `SendAmbiguous`" is literally true. Reuse by extension is defensible; I note the neighbour only.
- **A12. The published CLI's truncation sentence on a same-seq, wrong-hash head reads "the chain head is seq 47, not the pinned head seq 47".**
  - The refusal is right and the sentence is confusing.
  - This is outside the unit: a wording note for the verifier's owner.
- **A13. `test_walk_join` leaves its container running.** Its `tearDownClass` has no `db_util.stop_db()`, so any run leaves `spine-intake-test-pg-<worker>` up. This is outside the unit and pre-existing. I removed mine.

## Could not verify

- **CI's runtime.** CI runs OpenSSL 3.0.x and Python 3.12. I ran on OpenSSL 3.6.3 and Python 3.14.3 only, so every green here is local. Doors 4506 and 4510's could-not-verify on CI's OpenSSL applies to this module unchanged.
- **Other refusers of D1 and D2.** I did not establish whether any other test in the suite refuses D1 or D2. E\* was not run; my brief names only this module and the three base modules.
- **The maker's other runs.** I did not run `evals/check_landing.py`, `test_tenancy_guard`, `test_suite_integrity` or `test_archmap`. The maker's results for them are its own.
- **The maker's exploration claims.** I did not reproduce the maker's exploration runs. That includes its beat output `"page": {"unconfigured": "calendar_window (the page fires after hours)"}`.
- **The maker's container.** I did not check the maker's claim that its container was gone after every run. The container is not mine.
- **The maker's cost figures.** Its token count, tool uses and wall time have no oracle I can drive.
- **The cap and release legs.** I did not establish whether the fence's cap and release legs (J-3.stale-approval) can be walked through routes or a beat today.
- **Timing on slower hardware.** ③'s first tap must land inside the 10-second window, and ⑧ sleeps on the database clock. Here both held; on slower hardware ③ would go red, never falsely green, but I did not measure that.

## Cost

- **Tokens.** The session counter read 15,000,000 at my first turn and 14,696,542 at the last reading before this report was written. That is **about 303,000 tokens** by the harness's own counter, covering reading, runs and writing.
- **Tool uses.** About 185, counted by hand from my transcript. This is not machine-measured.
- **Wall time.** 2026-09-25T11:37:36Z (the first `date -u`) to about 12:08Z at this writing, so **about 30 minutes**. The runs took most of it, all serial on one container:
  - the forty re-drives, 11:38Z to 11:58:51Z, 21–38 s each by their `Ran … in` lines;
  - my five sabotages, the capture, the probes and the three base modules, 11:58:51Z to 12:04:17Z.
- **Delegation.** Nothing was delegated. I spawned no agents.
- **Evidence kept** (scratch only, under `<scratchpad>/4551/`):
  - `redrive.py`, `maker-redrive.jsonl` and `sab/M01–M40.log`;
  - `mk_diffs.py`, `mine/D1–D5.diff`, `mine-redrive.jsonl` and `sab/D1–D5.log`;
  - `capture_stranger.py` and `stranger/call{1,2}/`;
  - `probe_concerns.py` and `probe.log`;
  - `base-*.log` and `j3-green.log`.

SAFE
