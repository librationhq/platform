*Landed copy: 1 build-account prefix(s) replaced; 0 co-founder span(s) replaced; 0 unregistered email token(s) redacted; 0 verified machine-number run(s) marked; 0 digest/path line(s) prefixed with `[sha256 line, transformed at landing] `; approved transformations and disclosures only.*

*Saved by the orchestrator from maker 4733 (DL-1 follow-up commit)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# MAKER 4733: the G-A3 follow-up on door 4746's advisories

## Summary
One new commit on `claude/dl1-delivery-matrix-4733`, on top of `bd16bd18`. It is **committed locally only; I did not push it.** It touches only the two test files and no product byte.

- **The commit:** `c3e62e5c6114fd282169a719fa122164b8bddecb`, "test: G-A3's guard probes reach each 0089 predicate whole, read is asserted unplaceable, and the model says what its ladder and SMS accept are (door 4746)". Tip tree `c0e9c79f5dcc0c1e28f31833c4fd20a412ca33bb`.
- **Its trailer paragraph** is one contiguous block:
  - `Landing-Basis: founder 2026-09-30 · ruling 149 …`
  - exactly one `Claude-Session: https://claude.ai/code/session_013AbZj4T1ENzVnQQK4eUre6` (`grep -c '^Claude-Session:'` → `1`)
  - then the two `Co-Authored-By` lines.
- **`git diff --stat bd16bd18`:**
  - `delivery_receipt_model.py | 44 ++++---`
  - `test_delivery_receipt_matrix.py | 146 +++++++++++++--------`
  - `2 files changed, 120 insertions(+), 70 deletions(-)`
  - This equals the commit's `Work manifest` (29/15 and 91/55).
- **The files at the tip:**
  - `test_delivery_receipt_matrix.py`: 876 lines, sha256 `8dfc392399c1dc2a`.
  - `delivery_receipt_model.py`: 121 lines, sha256 `5d0d3022ee5dd8a8`.
  - From base `aec4670ba`: +392/−14 and +69/−1.

**The result:** door 4746's D2 and D3 now redden the pair witness, as does each of my five earlier sabotages. The module is green at `c3e62e5c`.

## What was done, by the hand's adjudication
- **A2: each guard's whole predicate.**
  - The first guard gets one write per history column. The columns are in a new model constant, `HISTORY`: `recipient_ref, channel, endpoint, notice_id, page_token, delivery_id, tenant_id, created_at`.
  - Each write is chosen by the column's live type: text, uuid or timestamptz.
  - The receipt, accept-moment and first-fetch guards are each probed forward, backward and to NULL. That makes 18 probes per channel, where there were 6.
  - A census at the end asserts that the live table's columns, less the mutable array parsed from 0089's text by the same `_law()` body, equal `HISTORY`.
  - About 20 lines, and no second database build.
- **A3: the ninth origin.** Per channel, an INSERT at `confirmed_read` must be refused naming `delivery_honesty_ceiling`. The docstring now says "8 origins × 9 destinations", and the model's comment says "No sms or email row may hold read".
- **A4: the model's two loose predicates.**
  - `store_move` now refuses read with 0006's own predicate: `READ_CHANNELS = ("in_app","push","voice")`, quoted from the CHECK.
  - `RUNG` now starts at `dispatched`: `upward('failed','queued')` → `False`, measured.
- **A8:** no `DL-1` or `dl1` remains in either file (grep: none). The comments cite "G-A3 (ruling 149)". The sequence claimant is now `g-a3-sequences`.
- **A9:** the probe loop reads through `self._state(card, delivery)[0]`, which carries the tenant.
- **A10: the failure print.**
  - It now reads `seed 20260930, block <n>, <channel> sequence <i>, the first failing sequence's shortest failing prefix [...]`.
  - The `run_send` call and the `(CROWD, CROWD)` assertion carry `seed …, block <start>`.
  - The `_walk` docstring says the prefix is "not a shrunk counterexample".
- **NEW (investigator 4749): the SMS accept rung.**
  - `ACCEPT`'s comment now reads: "The accept rung the send path records as built (`send.py`), pending the founder's answer on the SMS rung. It is neither canon's evidence table nor ruling 71, which chose the channel pair."
  - Both headers, the sequence docstring and both coercion messages now say that "upward" and "coercion" mean the store's own ladder and edge list, not canon's evidence table. The test header adds that the SMS rung "is the founder's open question, and these witnesses cannot see it".
  - I checked ruling 71's recorded text (`RULINGS_2026-09-24.md` §71). The question was which channel pair. The SMS rung appears only inside option A's description. So the model's pre-existing header sentence, "Ruling71 … selects SMS/email fake wires and their accept states", overstates it. I left that sentence in place and added a correcting line beside it (append-only).

## Where I found a report wrong or short, by the bytes
- **Door A2's cure, as worded, cannot catch D2.** It proposed deriving the immutable set only as "the live to_jsonb keys minus the mutable array parsed from the same 0089 text". D2 edits exactly that array, so under D2 the derived set loses `endpoint` and no `endpoint` probe would exist.
  - I established this by reading the set's construction, not by running that variant.
  - So the probes come from the model's independent `HISTORY`, and the text-derived set is held to it as a census. Under D2 both of them red (below).
- **"About a dozen lines"** (door A2): the honest count was about twenty.
- **Investigator 4749's claims about this unit are borne out by the bytes:**
  - the model credited "§5.6a's table, ruling 71's wires";
  - the witnesses cannot see the SMS rung question;
  - ruling 71's text chose the channel pair.

## The sabotages at `c3e62e5c`
All seven ran through `<S>/4733/sigmas.py`. Each applied the diff with `git apply`, ran the witness through `run.py` (the interpreter's own exit status), restored with `git restore`, and then showed `porcelain=0`.

- **σ1: an upward edge admitted in 0089.**
  - `label=r2-sigma1 head=c3e62e5c… dirty=1 exit=1 wall=17.3s | Ran 1 test in 16.943s | FAILED (failures=3)`
  - `(channel='sms'|'email', pair=('outcome_ambiguous', 'carrier_delivered'))` at line 704: `AssertionError: None != 'delivery % may not move % → %: the hones[92 chars]ther'`.
  - Line 749: `Lists differ: [('sms', 'outcome_ambiguous', 'carrier_del[57 chars]ed')] != []`.
- **σ1b: the accept guard narrowed to backward-only.**
  - `label=r2-sigma1b … exit=1 wall=16.8s | Ran 1 test in 16.452s | FAILED (failures=4)`
  - Line 740, on both channels, for `write="accepted_at = accepted_at + interval '1 second'"` and for `write='accepted_at = NULL'`: `AssertionError: None != 'delivery %: the accept moment was % — it[118 chars]cept'`.
- **σ2: the bounce demotion removed from `_DLR_MOVE`.**
  - `label=r2-sigma2 … exit=1 wall=17.5s | Ran 1 test in 17.206s | FAILED (failures=1)`
  - Line 851: `('refused', 'gateway_accepted') != (None, 'failed') : seed 20260930, block 0, email sequence 11, the first failing sequence's shortest failing prefix ['send:accept', 'delivered', 'failed']`.
- **σ3: `_move` stages no event.**
  - `label=r2-sigma3 … exit=1 wall=17.5s | Ran 2 tests in 17.166s | FAILED (failures=23)`
  - 22 pair subTests at line 714, for example `Counter() != Counter({('queued', 'sending'): 1})`.
  - The sequences at line 851: `Counter() != Counter({('queued', 'sending'): 1, ('sending', 'gateway_accepted'): 1}) : one staged event per state change, none on a refusal or replay: seed 20260930, block 0, sms sequence 0, the first failing sequence's shortest failing prefix ['send:accept']`.
- **The seam control: the tuple filled.**
  - `label=r2-control-seam … exit=1 wall=16.3s | Ran 1 test in 16.000s | FAILED (failures=1)`
  - Line 874: `Tuples differ: ('control: not a condition',) != ()`.
- **Door D2: `endpoint` made mutable in 0089.**
  - `label=r2-door-D2 … exit=1 wall=17.2s | Ran 1 test in 16.911s | FAILED (failures=3)`
  - Line 740 on sms and email, `write="endpoint = COALESCE(endpoint, '') || '-x'"`: `AssertionError: None != "delivery %: who was messaged, on what ch[263 chars]ange"`.
  - Line 753: `{'tenant_id', 'notice_id', 'channel', 're[51 chars]_id'} != frozenset({'tenant_id', 'endpoint', 'noti[74 chars]id'}) : 0089's first guard keeps other columns than the model's HISTORY`.
- **Door D3: the first fetch allowed to be backdated.**
  - `label=r2-door-D3 … exit=1 wall=19.3s | Ran 1 test in 19.028s | FAILED (failures=4)`
  - Line 740 on both channels, for `write="first_fetched_at = first_fetched_at - interval '1 second'"` and for `write='first_fetched_at = NULL'`: `AssertionError: None != 'delivery %: the first fetch already happ[46 chars]ated'`.

## Runs at `c3e62e5c` (dirty=0, all exit 0)
- `label=r2-tip-test_delivery_receipt_matrix … wall=38.5s | Ran 16 tests in 38.142s | OK`.
  - Observation lines: pair-matrix per channel `admitted 19, refused 53, probes 18, refusal_names_seen 8, guards_in_0089 7, pairs 72`.
  - The sequence tallies are unchanged from `bd16bd18`: sms `send:accept 784 … refused 1362`, email `send:accept 816 … refused 575`, `cells 12`.
- `label=r2-tip-test_suite_integrity … wall=37.0s | Ran 6 tests in 36.821s | OK`
- `label=r2-tip-test_fictional_register … wall=11.6s | Ran 13 tests in 11.491s | OK`
- `python3 -B tools/archmap.py --check` → exit 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Seconds added**, paired with `<S>/4733/pair_wall.py` (the base bytes of the module against the tip, load1 4.84–5.85):
  - base `Ran 13 tests in 16.928s`, then tip `Ran 16 tests in 35.645s`: +18.717 s;
  - base `16.916s`, then tip `35.580s`: +18.664 s.
  - **About 18.7 s added under that load.** The new probes cost nothing measurable against `bd16bd18`'s 20–24 s, which was measured under heavier load.

## The two figures A5 needs
Measured at `c3e62e5c` from the tip's own `_sequences` and model, with no database; the module asserts the store equals the model at every step.
- **sms:** 376 of 1,000 sequences are wholly lawful (no refused word). Of those, 216 have no word: their send was refused or ambiguous.
- **email:** 610 of 1,000 are wholly lawful. Of those, 184 have no word.
- These match door 4746's own simulation.

## Departures and slips
- **`HISTORY` is a transcription of canon** (0089's first-guard sentence, plus the row's id, tenant and birth), held to the live table by census. It is not read from the table. I explain why under the report wrong, above.
- **I added two probe directions the adjudication did not name:** NULL for the receipt, accept-moment and first-fetch guards. Their predicate is `IS DISTINCT FROM`, so NULL is part of "the whole predicate".
- **Slip: my commit message wrote a result before its run.** It states that D2 and D3 now redden the pair witness, and I wrote it before running them. The runs above confirm it. The message stands as written (append-only); this is its disclosure.
- **Not done (the landing's and the hand's):** A1, A5 (beyond the figures above), A6 and A7.

## Could not verify
- Doctrine S2: no E\* test was run under any sabotage.
- CI's interpreter (Python 3.12) on Linux.
- Idle-machine seconds: other hands' containers were up throughout (`-4747`, then `-4741`).
- Store-side tenancy: RLS as `spine_app` is not exercised, because the tests run as the superuser `postgres`.

## Closure
- **Worktree:** `git status --porcelain | wc -l` → `0` at `c3e62e5c`.
- **Container and port:** `docker ps -a --filter name=spine-intake-test-pg-4733` → 0 lines; port 10234 has no listener.
- **Volumes:** the four dangling volumes are dated 2026-09-12 and 2026-09-15. None is today's, so none is mine.
- **New scratch, only under `<S>/4733/`:** `sigmas.py`, `commit4.txt`, and `runs/r2-*`.
- **Not pushed.** The harness refused nothing. Clock (`date`): Wed Sep 30 21:36:03 IST 2026.
- **Revert** on the branch: `git -C "~/Work/.libration-platform-worktrees/dl1-delivery-matrix-4733" revert --no-edit c3e62e5c`. This returns both files to `bd16bd18`.
