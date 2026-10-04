*Saved by the orchestrator from door 4746 (DL-1 delivery matrix, delta re-check of c3e62e5c)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4746, delta re-check: DL-1's follow-up commit `c3e62e5c` (ledger row G-A3)

## Basis
- **Who.** Door 4746, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high; I ran as defined. I made none of this: maker 4733 wrote `c3e62e5c`, and I judge it.
- **What is judged.**
  - `c3e62e5c6114fd282169a719fa122164b8bddecb` (tree `c0e9c79f5dcc0c1e28f31833c4fd20a412ca33bb`), on `bd16bd18`, branch `claude/dl1-delivery-matrix-4733`, which is local in W2.
  - The base is `origin/main` `aec4670b`.
  - C was at `7fb00e4b`.
- **Where I ran.** A fresh detached scratch worktree of my own, from W2's object store at `<S>/4746/wt`. It was moved only with `checkout --detach` (to `aec4670b` for one paired sample, then back), and removed at the end.
- **What I read.**
  - The coordinator's delta message.
  - The maker's REPORT-FOLLOWUP.md whole.
  - The commit message whole, and both files' `bd16bd18 → c3e62e5c` diffs whole.
  - The model's header at the tip.
  - PR-188 (3) in C's `exchange/PRESUMED_RULINGS.md`.
  - Ruling 161 and the BATCH 11 header in C's `exchange/RULINGS_2026-09-30.md`.
  - Investigator 4749's report: its lines on this unit (15–26, 71, 127–130, 183, 328–340).
  - `db/apply_harness.py:1061–1162` (the delivery probes).
- **Clock** (`date`): 22:40:59 IST at the start, 22:53:12 IST at closure, on 2026-09-30. load1 at my run starts ranged 2.7–19.8, because other agents were running.
- **Runner:** every run went through `<S>/4746/run.py`, which records the interpreter's own exit status, HEAD, the dirty count, the wall time and load1. Worker 4746, one container, sequential runs.

## Findings, by the delta's charges

### (1) A2: each guard's whole predicate
- **My D2, re-applied** (`git apply` of my own file, then `git diff` compared with `cmp` against it: 0):
  - `label=r2-door-D2-module head=c3e62e5c dirty=1 exit=1 wall=40.9s load1=5.39 | Ran 16 tests in 40.555s | FAILED (failures=3)`
  - Line 740, on sms and on email, for `write="endpoint = COALESCE(endpoint, '') || '-x'"`: `None != "delivery %: who was messaged, on what ch[263 chars]ange"`.
  - Line 753, the census: `… != frozenset({'endpoint', …}) : 0089's first guard keeps other columns than the model's HISTORY`.
  - Restored; porcelain 0.
- **My D3, re-applied** (`cmp` 0):
  - `label=r2-door-D3-pairs head=c3e62e5c dirty=1 exit=1 wall=17.3s load1=5.79 | Ran 1 test in 16.956s | FAILED (failures=4)`
  - Four reds at line 740: on sms and email, for `first_fetched_at - interval '1 second'` and for `first_fetched_at = NULL`.
  - Restored; porcelain 0.
- **The maker is right that my A2 cure, as worded, could not catch D2.** I proposed deriving the history set from "live keys minus the mutable array parsed from 0089". D2 edits exactly that array, so the derived set would lose `endpoint`, no `endpoint` probe would exist, and D2 would stay green.
  - As worded, my cure only reaches a later migration that redefines the function, and the `prosrc` pin already catches that.
  - The build is sound: probes come from the model's independent `HISTORY` (model:37–41), and the text-derived set is held to it by a census (`set(types) - mutable == HISTORY`, line 753). Here `types` is the live `information_schema.columns`, and `mutable` is 0089's array, parsed at 653–654.
  - The census catches three things:
    - a narrowed array (D2, measured);
    - a widened array;
    - a column a later migration adds, until the model classifies it.
  - Each history write is picked by the column's live type (`REWRITE`, lines 93–95). An unlisted type would raise `KeyError`, loudly.
  - The three `IS DISTINCT FROM` guards (receipt, accept moment, first fetch) are probed forward, backward and to NULL: 18 probes per channel. The observation line says `probes 18`.
- **My new sabotage D4:** 0089's history guard skips queued rows. The change is `IF OLD.state <> 'queued' AND (to_jsonb(NEW) - mutable) IS DISTINCT FROM …` (`door-sigmaD4…diff`, sha256 `eee3eb0e…`).
  - `label=r2-door-D4-module head=c3e62e5c dirty=1 exit=0 wall=53.0s load1=8.04 | Ran 16 tests in 52.640s | OK`
  - The **whole module stays green**. Restored; porcelain 0.
  - Every probe runs on one row at `gateway_accepted`, so a guard narrowed by origin state is not reached. Yet a queued row is the one whose recipient or address can still be redirected before anything is sent.
  - By reading only, the db-apply gate's history probes run on an in_app `confirmed_read` row and an sms `dispatched` row (`apply_harness.py:1066–1069`, `:1091–1094`, `:1115–1121`), not on a queued row. So D4 may be unwitnessed anywhere in the tree; that is not established. See A11.
- **My second new sabotage D5:** the fetch count may be reset to zero. The change is `IF NEW.fetch_count < OLD.fetch_count AND NEW.fetch_count <> 0` (`5c5fe009…`).
  - `label=r2-door-D5-pairs head=c3e62e5c dirty=1 exit=0 wall=17.6s load1=19.81 | Ran 1 test in 17.326s | OK`
  - Green. Restored; porcelain 0.
  - The probe steps 2 → 1. By reading, the gate's probe (`apply_harness.py:1158–1162`, 5 → 1) would not catch it either. See A11.

### (2) A3, A4, A8, A9 and A10, as built
- **A3.** Lines 716–723: per channel, an INSERT at `confirmed_read`, inside a transaction, must be refused naming `delivery_honesty_ceiling` ("a read row was placed"). It is green on both channels.
  - The docstring now reads "8 origins × 9 destinations … the ninth origin, read, is asserted unplaceable".
  - The model's comment now reads "No sms or email row may hold read: 0006's ceiling CHECK is …".
  - As built.
- **A4.**
  - `store_move` now refuses read when `channel not in READ_CHANNELS = ("in_app","push","voice")`: 0006's own predicate. `store_move('in_app','gateway_accepted',READ)` → `None`.
  - `RUNG` now starts at `dispatched`. `upward('failed','queued')` → `False`; `upward('sending','dispatched')` → `True`.
  - The model's verdicts over the 144 pairs are unchanged (`Counter({'edge': 100, None: 38, 'ceiling': 6})`), and so is the store's observation (`admitted 19, refused 53` per channel).
  - As built.
- **A8.** `grep -c -i 'DL-1\|dl1'` over both files → 0 and 0. The comments cite "G-A3 (ruling 149)", and the claimant is `g-a3-sequences`. As built.
- **A9.** The probe loop reads through `self._state(card, delivery)[0]` (lines 730 and 741), whose query carries `d.tenant_id = %s`. As built.
- **A10.**
  - `where()` prints `seed …, block {index - index % CROWD}, … the first failing sequence's shortest failing prefix …`.
  - `run_send` is wrapped so that its failure names `seed …, block {start}` (838–842), and the `(CROWD, CROWD)` assertion carries that same message (843).
  - `_walk`'s docstring says "not a shrunk counterexample".
  - I read the print under σ2: `seed 20260930, block 0, email sequence 11, the first failing sequence's shortest failing prefix ['send:accept', 'delivered', 'failed']`. As built.

### (3) The SMS-rung wording
- **True of the code as built:**
  - `ACCEPT = {"sms": "gateway_accepted", …}` equals `send.py`'s `_ACCEPT_STATE`, and the ACCEPT comment now credits "the send path … as built (`send.py`)", neither canon's table nor ruling 71.
  - "Upward" and "coercion" are defined as the store's own ladder and edge list: model header, lines 18–20; test header, lines 23–24.
  - Both coercion messages (749, 775–776) and the sequence docstring (818) say "on the store's own ladder".
  - "These witnesses cannot see it" is true: investigator 4749's report, line 130.
  - The `ponytail:` at line 60 ("ruling 71's sms and email") credits ruling 71 with the channel pair only, which is what it chose.
  - Investigator 4749's condition 2 is met in these bytes: nothing claims AC-3's "zero upward coercions" of canon's table.
- **Not true of the founder's answer, which is now given.** Three phrases say it is still pending (B1):
  - model:20–21, "whether an SMS provider accept may sit at `gateway_accepted` is the founder's open question";
  - model:60–61, "pending the founder's answer on the SMS rung";
  - test:24, "the SMS accept rung is the founder's open question".
  - Ruling 161 answered it. BATCH 11 was "answered 2026-09-30 through the question tool, after 21:24:41 IST … and before this recording; recorded Wed Sep 30 22:34:39 IST 2026". The ruling says "A provider's accept becomes "dispatched"; only the carrier's delivery report earns "gateway-accepted"".
  - The commit is dated 21:29 IST, so the maker may have written these words while the question was still open. They are false of the bytes as they would land.
- **The pre-existing credit.** The model header's old sentence (line 5–6, "Ruling71 (2026-09-24) selects SMS/email fake wires and their accept states") is kept, with "Correcting the sentence above: …" (line 16) beside it. The correction's content names ruling 71, so it can be followed, but the sentence immediately above it is the edge-census sentence: see A13.

### (4) Green, the sabotages still red, the instruments, the seconds, and no product byte
- **The module at `c3e62e5c`:**
  - `label=r2-tip-matrix head=c3e62e5c dirty=0 exit=0 wall=37.6s load1=2.71 | Ran 16 tests in 37.262s | OK`
  - `label=r2-tip-matrix-2 head=c3e62e5c dirty=0 exit=0 wall=38.0s load1=7.30 | Ran 16 tests in 37.674s | OK`
  - The observation lines match the first run: sms `send:accept 784, … moved 723, same fact 564, refused 1362, cells 12`; email `… moved 1031, same fact 1254, refused 575, cells 12`; the pair matrix `admitted 19, refused 53, probes 18, refusal_names_seen 8, guards_in_0089 7, pairs 72`.
- **The maker's five sabotages, re-applied** (each is the same file whose `cmp` was 0 in my first pass; sha256 prefixes as printed). Script `<S>/4746/r2_sigmas.sh`; porcelain 0 after each.
  - **σ1** (`914ce66c…`): `label=r2-sigma1 … exit=1 … | Ran 1 test in 17.097s | FAILED (failures=3)`. Reds at line 704 ×2 and line 749.
  - **σ1b** (`682feb8e…`): `label=r2-sigma1b … exit=1 … | Ran 1 test in 23.937s | FAILED (failures=4)`. Reds at line 740 ×4.
  - **σ2** (`cf3ef9a0…`): `label=r2-sigma2 … exit=1 … | Ran 1 test in 17.819s | FAILED (failures=1)`. Red at line 800 in `_walk`.
  - **σ3** (`3c9b01e4…`): `label=r2-sigma3 … exit=1 … | Ran 2 tests in 17.401s | FAILED (failures=23)`. 22 pair reds at line 714, and the sequences at line 777 in `held`.
  - **Seam control** (`6a06f351…`): `label=r2-control-seam … exit=1 … | Ran 1 test in 16.340s | FAILED (failures=1)`. Red at line 874.
- **Instruments:**
  - `label=r2-suite-integrity head=c3e62e5c dirty=0 exit=0 wall=37.3s load1=7.03 | Ran 6 tests in 37.099s | OK`
  - `label=r2-fictional-register head=c3e62e5c dirty=0 exit=0 wall=12.1s load1=7.31 | Ran 13 tests in 11.967s | OK`
  - `python3 -B tools/archmap.py --check`: exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Seconds added.** My paired sample: base `label=r2-base-matrix head=aec4670b … load1=7.59 | Ran 13 tests in 17.662s | OK`, then tip `r2-tip-matrix-2 | Ran 16 tests in 37.674s`. That is +20.012 s at load1 7.3–7.6.
  - The maker measured +18.717 s and +18.664 s at load1 4.84–5.85.
  - My first pass measured +19.968 s and +15.325 s at `bd16bd18`.
  - The new probes cost nothing I can separate from load.
- **No product byte.**
  - `git diff --stat bd16bd18 c3e62e5c`: `delivery_receipt_model.py | 44`, `test_delivery_receipt_matrix.py | 146`, `2 files changed, 120 insertions(+), 70 deletions(-)`.
  - `--name-only` gives the same two test files. Neither is bound, and neither is sealed.
- **The maker's file facts hold.** Line counts 876 and 121; sha256 prefixes `8dfc392399c1dc2a` and `5d0d3022ee5dd8a8`; tip tree `c0e9c79f`. The commit's trailer paragraph carries one `Claude-Session:` line, in the URL shape.

### (5) The A5 figures, re-derived
- My `simulate2.py` runs the tree's own `_sequences` and model at `c3e62e5c`, with no database:
  - `sms: wholly lawful 376 of 1000; of those, no word 216`
  - `email: wholly lawful 610 of 1000; of those, no word 184`
- These are equal to my first pass and to the maker's figures. The module holds the store equal to the model at every step, so these are the store's figures too.

## What a person sees
Nothing. The unit renders no member or operator sentence and touches no surface.

## BLOCKING
**B1. Three landed comments say the SMS accept rung is still the founder's open question; he has ruled on it (ruling 161).** The phrases are: `delivery_receipt_model.py:20–21`, "whether an SMS provider accept may sit at `gateway_accepted` is the founder's open question"; `delivery_receipt_model.py:60–61`, "pending the founder's answer on the SMS rung"; and `test_delivery_receipt_matrix.py:24`, "the SMS accept rung is the founder's open question". Ruling 161 (C `exchange/RULINGS_2026-09-30.md`, BATCH 11: answered "after 21:24:41 IST", recorded "Wed Sep 30 22:34:39 IST 2026") selected "Code follows your table": "A provider's accept becomes "dispatched"; only the carrier's delivery report earns "gateway-accepted"". The founder has answered; what is pending is a later unit (SMS-1). So each phrase is false of the bytes as they would land, and fails charge (3), "true … of the founder's pending change". It may have been true when written: the commit is 21:29 IST. **Cure:** replace the three phrases with wording true both before and after ruling 161 reaches `main`, for example:
- ACCEPT: "The accept rung the send path records as built (`send.py`). It is neither canon's evidence table nor ruling 71, which chose the channel pair. When the send path's SMS rung changes, this constant and the SMS branch of `expected()` change with it."
- The two headers: "… not canon's evidence table; whether the SMS accept rung matches canon's table is not what these witnesses can see."
Rule 36 bars citing ruling 161 until a rulings file carrying it is at or before the landing's base; after that, citing it is the plainer cure. Comments only; no witness changes. Everything else in the delta holds by my runs above.

## Advisory
*(A1 to A10 are my first report's. A1, A5, A6 and A7 are the landing's under PR-188 (3), and I did not re-judge them here. The new items continue from A11.)*
- **A11. The probes cover every column and every direction at one origin state, not across states or values.**
  - My D4 (the history guard skips queued rows) leaves the whole module green, and so does D5 (a fetch count reset to zero) for the pair witness.
  - The commit subject, "reach each 0089 predicate whole", holds for 0089's written columns and directions at one origin (`gateway_accepted`), not across origin states.
  - Cure:
    - run the 18 probes on a row at each of the eight origins per channel (288 writes, one more loop, no new database), or at least at `queued`, where a history rewrite redirects a send not yet made;
    - add a `fetch_count = 0` probe;
    - or name the state and value ceiling with a `ponytail:` comment, and say "every column and direction" rather than "whole" in the landing's text.
- **A12. SMS-1 will red this module by design.** It changes `_ACCEPT_STATE["sms"]` to follow ruling 161. The affected parts:
  - the sequences' landing check;
  - `ACCEPT["sms"]`;
  - the SMS branch of `expected()`;
  - the SMS cells of the 64-cell test;
  - `test_fake_send_outcomes_keep_each_channels_evidence`.
  - Cure: brief SMS-1 to re-derive the model in its own landing, as with A7's G-A10-b.
- **A13. "Correcting the sentence above" (model:16) points at the wrong sentence.** The sentence immediately above it is the edge-census one; the target is line 5–6's ruling-71 sentence. Cure: name it, for example "Correcting 'Ruling71 … selects SMS/email fake wires and their accept states' above: …".

## Could not verify
- **Whether anything in the tree refuses D4 or D5.** I read only the db-apply gate's probes, `apply_harness.py:1061–1162`, which by reading run on in_app `confirmed_read`, sms `dispatched`, and a 5 → 1 fetch step. I ran neither the gate nor the suite.
- **Doctrine S2.** No E\* test was run under any sabotage, so KEEP versus REDUNDANT is not established.
- **CI.** Python 3.12 on Linux was not run.
- **Idle seconds.** Every sample ran under other agents' load, load1 2.7–19.8.
- **Whether ruling 161 will be on `main` before this unit lands.** Rule 36 governs which cure form of B1 is lawful.

## Closure
- **Container and port.** `spine-intake-test-pg-4746` was removed by `db_util.stop_db` (`docker rm -f -v`) at each class cleanup. `docker ps -a --filter name=spine-intake-test-pg-4746` → 0 lines; port 10247 has no listener.
- **Volumes.** The dangling volumes are one from 2026-09-12 and three from 2026-09-15. None is from today, so none is mine.
- **Processes.** No process of mine is running.
- **Scratch worktree.** At `c3e62e5c`, porcelain 0; `git worktree remove` exited 0; `worktree list` shows no 4746 path.
- **New scratch, only under `<S>/4746/`:** `r2_sigmas.sh`, `simulate2.py`, `runs/r2-*`, and in `sigma/`: `r2-applied-D2.diff`, `r2-applied-D3.diff`, `door-sigmaD4-0089-history-guard-skips-queued-rows.diff` (`eee3eb0e…`) and `door-sigmaD5-0089-fetch-count-reset-to-zero-allowed.diff` (`5c5fe009…`).
- **Walls.** No other agent's container was touched. No network, no `gh`, no walled path.
- **Harness refusals:** none.

REFUSED
