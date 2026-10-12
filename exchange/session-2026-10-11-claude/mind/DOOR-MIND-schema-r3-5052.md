*Saved verbatim by the orchestrating hand from worker 5052's round-3 SubagentHandback message (DOOR-MIND-schema round 3, the schema door over maker 4975's round-5 delta 54ecbde62..52ae908b0; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:09 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5052, ROUND 3: schema door over the mind (maker 4975's round 5 at `52ae908b0`, delta `54ecbde62..52ae908b0`). Report only. I wrote nothing in W, H or any repository. No fetch, no push, no gate.

**Verdict: SAFE, no blocking finding.** Your premise for item 1 does not hold: the catalog text does not show the pinned operators, so it cannot be the witness. A witness is possible, but only at apply time, and I drove one with its bites.

**State at start (01:57:18 IST, `date`)**
- W HEAD `52ae908b0f5fd652e8c975233f50f150e55d0fdd`, porcelain 0.
- 13 commits sit over `54ecbde62`.
- 0 containers named 5052; `/private/tmp/claude-501/5052` absent.

**Export**
- `git archive 52ae908b0 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane'`; a search for walled names printed nothing.
- Export and W agree byte for byte, and match the maker's stated hashes: 0129 `21efbe54801b98a0`, 0130 `0691b1a9f117e1d8`, spend.py `cb7c3d4a5e4bfcbe`.

**State at end (02:06:38 IST)**
- 0 containers; export deleted (`ls` gives "No such file or directory"); W at `52ae908b0`, porcelain 0.
- Scripts and logs: `<session scratchpad>/5052/drive_r3.py`, `r3_*.log`.

I read the maker's round-5 report whole, as a claim. In the migrations, the delta touches only the two headers, 0129's trigger WHEN and 0130's two CHECKs. Both guard function bodies are byte-unchanged since round 2.

## Item 1: the pinned operators

**The catalog text does not show them.**
- Under the default search path:
  - `pg_get_triggerdef` gives `… WHEN ((old.policy_key = 'ai_spend_ceiling'::text)) …`.
  - `pg_get_constraintdef` gives `CHECK (((usd_per_mtok_in <> 'NaN'::numeric) AND (usd_per_mtok_in <> 'Infinity'::numeric) AND … (usd_per_mtok_out <> 'Infinity'::numeric)))` and `CHECK (((tokens_in >= 0) AND (tokens_out >= 0)))`.
- The stored node shows why: `tgqual` is `{OPEXPR :opno 98 …}`, and my script found it **byte-identical to round 2's `tgqual`**, when the source still had a bare `=` (`True`).
- `conbin` opnos are 1753 and 525. `pg_operator` gives `(98, pg_catalog, =, text, text, texteq)`, `(525, pg_catalog, >=, integer, integer, int4ge)` and `(1753, pg_catalog, <>, numeric, numeric, numeric_ne)`.
- The qualification lives only in the migration's source text. `pg_get_*def` prints a qualified operator only when the bare name would resolve elsewhere. In K15, with a shadow schema first on the path, the same stored nodes print `WHEN ((old.policy_key OPERATOR(pg_catalog.=) 'ai_spend_ceiling'::text))`, `OPERATOR(pg_catalog.<>)` ×6 and `OPERATOR(pg_catalog.>=)` ×2.

**The maker's "no runtime red" is true of runtime; a witness is still possible at apply time.**
- My drive took the statement text straight out of the export's 0129/0130 files and applied it in a rolled-back transaction, in a session whose path puts a shadow schema first. The shadow `=`(text,text) returns false; the shadow `<>`(numeric,numeric) and `>=`(int,int) return true.
- Each of W1–W3 has a bite (`b` rows) and a behaviour pair (`c`/`d` rows). The file's text binds `pg_catalog` and refuses; the bare text binds the shadow and the guard opens. See the table.

**The runtime shadow probe at this tip** (the `pg_temp` `=` operator, the `pg_has_role` shadow, the reset path pin) captured nothing (S-series below):
- With the pin reset and shadows first, both guards refuse on every write path.
- Turning the shipped bodies' `OPERATOR(pg_catalog.=)` back into a bare `=` admits (S2b, S3c), so the probe bites.
- spine_app's own `pg_temp` `=` is created but never consulted for a bare `=` (S4c `(True, False)`), and both guards refuse under it (S4, S4b).

## Item 2: Infinity, the non-finite ceiling, the sliver

**Owner, per column, on SEED rows:**
- `-Infinity` is refused by 0105's own `>= 0` check, named `ai_model_prices_usd_per_mtok_{in,cached_in,out}_check`.
- `+Infinity` and `NaN` are refused by name: `ai_model_prices_are_numbers`.
- Nine rows in all: V1m–V3n.
- Controls: 1e30 FR admitted (V4); spine_app's `+Infinity` SEED refused by the same CHECK (V5).
- Bite V6: with the constraint dropped in a transaction, an FR price of in=3, out=Infinity, then a 1000/1000 run and a NULL/NULL run on that pair, gave `spend, reached = nan False`.

**The non-finite ceiling read** (owner sets the jsonb value in a transaction; I called both readers):
- `usd_month=1e400` (stored text length 401): both readers raise `ValueError: the ai_spend_ceiling row's usd_month is not a finite number; the wall refuses to compute rather than fail open — only a migration (the table's owner, 0129) can correct it`.
- `usd_per_mtok_in` and `usd_per_mtok_out` behave the same, each naming its key.
- Control `1e300` reads normally (`False`, `0.0`).
- Where the raise lands:
  - In the pipeline, `run_pipeline`'s `except BaseException` lands the card for a human and re-raises (`pipeline.py:1421-1431`). I read this; I did not drive it.
  - The worker and console callers are not established (see A2).

**The sliver clause** (0130:83-87) is true:
- Its quotation is verbatim. Joined across line wraps, the quote is at `pipeline.py:1814` and at 0130's line 84.
- The branch it describes stands: `pipeline.py:1819-1822`, where only `tin is None` estimates.
- Its added claim also holds: with NaN and ±Infinity refused on prices, and non-finite ceiling rates refused at the read, a NULL count prices at `0 × finite = 0`, never NaN.

## Item 3: the SET TRUE member sentence, true as written

Header 0129:30-35: "…and a member granted `SET TRUE` once it has done `SET ROLE` to the owner, when it simply IS the owner (`current_user`), admitted by design…".

On a real committed login `set5052`, granted the owner `WITH INHERIT FALSE, SET TRUE`:
- `pg_has_role` MEMBER/USAGE/SET = `(True, False, True)`.
- Under its own identity, the ceiling UPDATE is refused by name (M4).
- After `SET ROLE postgres` it is admitted (M5), with `current_user, session_user = ('postgres', 'set5052')` (M6).

The sentence's other half, "a member in name only (INHERIT FALSE, SET FALSE) … is refused", rests on round 2's I1/I2. The guard bodies are byte-unchanged since then.

## Item 4: tests, anchors, archmap

- `test_migrations` (`SPINE_TEST_WORKER=5052`): exit 0, `Ran 10 tests in 0.948s OK`.
- `test_schema_immutability`: exit 0, `Ran 5 tests in 43.292s OK`.
- I launched those two in one batch. test_migrations touches no database, so no container was shared. Each module ran once.
- `test_mind_claude`: exit 0, `Ran 21 tests in 99.876s OK`.
- `test_spend`: exit 0, `Ran 11 tests in 38.575s OK`.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check`: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. archmap roots itself on its own file, so it read the export.
- Anchor, using the test's own expression: `files 130 ALWAYS 109 RLS 64 0129 1 0130 2`. **109 holds.**
- No file has `SECURITY DEFINER` outside comments. The checkers are unchanged over the delta (empty diffstat).
- A comment-stripped scan of both files: the only bare `=` left are `SET search_path =` (setting syntax) and `USING ERRCODE =` (RAISE syntax). Every comparison operator is qualified.

## The drive (PostgreSQL 18.6, fresh database, worker 5052, 130 migrations)

- Every vector ran in a rolled-back transaction.
- Committed setup on this disposable database only: Gate A's `ALTER ROLE spine_app LOGIN PASSWORD '<fixture>'`, and the `set5052` login for item 3.
- G129 / G130 are the two guards' messages, as in earlier rounds.
- 44 vectors: 26 refused and 18 admitted. The 18 admitted are 7 bites, 6 operator readouts, 4 controls and M5/M6.

| id | vector | role | result | sqlstate |
|---|---|---|---|---|
| K15 | deparse of the stored nodes under a hostile path | postgres | ADMITTED -> WHEN `OPERATOR(pg_catalog.=)`; CHECKs `OPERATOR(pg_catalog.<>)` ×6, `OPERATOR(pg_catalog.>=)` ×2 | - |
| W1 | 0129's CREATE TRIGGER (file text), hostile applying path: WHEN operator | postgres | ADMITTED -> `pg_catalog.=(text,text)` | - |
| W1b | BITE: same with bare `=` | postgres | ADMITTED -> `shadow5052.=(text,text)` | - |
| W1c | file's WHEN applied under hostile path, then UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| W1d | BITE: bare WHEN applied under hostile path, then UPDATE ceiling | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| W2 | 0130's `ai_model_prices_are_numbers` (file text), hostile path: operators | postgres | ADMITTED -> `pg_catalog.<>(numeric,numeric)` | - |
| W2b | BITE: bare `<>` | postgres | ADMITTED -> `shadow5052.<>(numeric,numeric)` | - |
| W2c | file's CHECK under hostile path, then NaN SEED price | postgres | REFUSED check "ai_model_prices_are_numbers" | 23514 |
| W2d | BITE: bare CHECK under hostile path, then NaN SEED price | postgres | ADMITTED rowcount=1 | - |
| W3 | 0130's `ai_runs_tokens_are_not_negative` (file text), hostile path | postgres | ADMITTED -> `pg_catalog.>=(integer,integer)` | - |
| W3b | BITE: bare `>=` | postgres | ADMITTED -> `shadow5052.>=(integer,integer)` | - |
| W3c | file's CHECK under hostile path, then tokens_in = -1 | postgres | REFUSED check "ai_runs_tokens_are_not_negative" | 23514 |
| W3d | BITE: bare CHECK under hostile path, then tokens_in = -1 | postgres | ADMITTED rowcount=1 | - |
| S2c | CONTROL: in session, unqualified `pg_has_role`, text `=`, oid `=` hit the shadows; the qualified WHERE matches | spine_app (SET ROLE) | ADMITTED -> [(True, False, False, 1)] | - |
| S2 | shadows first, pin kept; UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| S2s | pin RESET + shadows; UPDATE ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| S2u | pin RESET + shadows; upsert ceiling | spine_app (SET ROLE) | REFUSED G129 | 42501 |
| S3 | shadows first, pin kept; INSERT FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3s | pin RESET + shadows; INSERT FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3t | pin RESET + shadows; INSERT FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3u | pin RESET + shadows, 0105 off; UPDATE FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3v | same, DELETE granted; DELETE FR price | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3w | pin RESET + shadows, 0105 off; UPDATE FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3x | same, DELETE granted; DELETE FR route | spine_app (SET ROLE) | REFUSED G130 | 42501 |
| S3y | CONTROL: pin RESET + shadows; INSERT SEED price | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| S2b | BITE: shipped 0129 body, qualified `=` made bare, no pin, shadows | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| S3c | BITE: shipped 0130 body, qualified `=` made bare, no pin, shadows | spine_app (SET ROLE) | ADMITTED rowcount=1 | - |
| S4c | CONTROL: spine_app's own `pg_temp.=`, bare vs explicit | spine_app login | ADMITTED -> [(True, False)] | - |
| S4 | `pg_temp` first on path with that operator; UPDATE ceiling | spine_app login | REFUSED G129 | 42501 |
| S4b | same; INSERT FR price | spine_app login | REFUSED G130 | 42501 |
| V1m | `-Infinity` usd_per_mtok_in, SEED | postgres (owner) | REFUSED "ai_model_prices_usd_per_mtok_in_check" | 23514 |
| V1p | `Infinity` usd_per_mtok_in | postgres (owner) | REFUSED "ai_model_prices_are_numbers" | 23514 |
| V1n | `NaN` usd_per_mtok_in | postgres (owner) | REFUSED "ai_model_prices_are_numbers" | 23514 |
| V2m | `-Infinity` usd_per_mtok_cached_in | postgres (owner) | REFUSED "ai_model_prices_usd_per_mtok_cached_in_check" | 23514 |
| V2p | `Infinity` usd_per_mtok_cached_in | postgres (owner) | REFUSED "ai_model_prices_are_numbers" | 23514 |
| V2n | `NaN` usd_per_mtok_cached_in | postgres (owner) | REFUSED "ai_model_prices_are_numbers" | 23514 |
| V3m | `-Infinity` usd_per_mtok_out | postgres (owner) | REFUSED "ai_model_prices_usd_per_mtok_out_check" | 23514 |
| V3p | `Infinity` usd_per_mtok_out | postgres (owner) | REFUSED "ai_model_prices_are_numbers" | 23514 |
| V3n | `NaN` usd_per_mtok_out | postgres (owner) | REFUSED "ai_model_prices_are_numbers" | 23514 |
| V4 | control: 1e30 in all three, FR | postgres (owner) | ADMITTED rowcount=1 | - |
| V5 | `Infinity` usd_per_mtok_out, SEED | spine_app login | REFUSED "ai_model_prices_are_numbers" | 23514 |
| M4 | SET TRUE / INHERIT FALSE member, own identity: UPDATE ceiling | set5052 login | REFUSED G129 ("set5052 may not change it") | 42501 |
| M5 | same member after `SET ROLE postgres`: UPDATE ceiling | set5052 → postgres | ADMITTED rowcount=1 | - |
| M6 | same: `current_user, session_user` | set5052 → postgres | ADMITTED -> [('postgres', 'set5052')] | - |

Printed beside the table: V6 bite `nan False`; the six N lines above; `SET-member facts: (True, False, True)`; `K11 … byte-identical to round 2's: True`.

## BLOCKING

**None.**
- No unqualified name or operator in either body, in the WHEN, or in either CHECK can be captured, at run time (S-series) or at apply time (W1, W2, W3).
- No definer exists.
- No new write path is open to the app role.
- NaN and ±Infinity are refused on every price column, for every role. A non-finite ceiling basis is refused at the read.

## Advisory

- **A1. The catalog text is not the witness for the operator pin; an apply-time witness is possible.**
  - The stored nodes are identical with or without the qualification (K11 `True`), and the default-path text prints bare operators (K3/K4). So nothing at run time can red on the item-4 change, as the maker says.
  - The failure mode was written in my round-2 A3: the applying session's path chooses the operator. A witness for it can be built: apply the migration's own statement under a hostile path and read the bound operator (W1/W2/W3, bites W1b/W2b/W3b), or the behaviour (W1d/W2d/W3d admitted).
  - Whether to add it is the hand's call under the testing doctrine. Nothing is at risk under the default path that the harness and `db_util` use.
- **A2. Where a non-finite ceiling's raise lands is established only for the pipeline.**
  - The pipeline lands the card for a human, which I read and did not drive.
  - `worker.py:2236` calls `spend_ceiling_reached` while assembling the understanding, and a raise there propagates. I did not drive what the worker does with it.
  - The console's health read calls both readers inside a `try` that catches only `psycopg.Error` (`console_api.py:611-612`, `:621`). The `ValueError` therefore leaves that function, and I did not drive whether it renders as the "loud" refusal the `spend.py` docstring promises or as an unhandled raise.
  - Only the table's owner can seat such a row (0129).
- **A3. Carried, outside this unit:** 0047's `harden_graph_ri()` (unqualified catalog names, no path pin), and the guards' reliance on there being no DEFINER, with STORE's unlanded 0129 carrying one. The maker lists both as carried.

## Could not verify

- **I did not re-drive round 2's regression table** (C, P, T, R, M, N, CR, I, L, F, X, U). The brief did not ask for it this round, and the guard function bodies are byte-unchanged over the delta. Its results stand at `54ecbde62`, not re-measured here.
- **The SET TRUE sentence was driven only where the owner is the superuser `postgres`,** so `SET ROLE` also confers superuser here. That the same holds for a non-superuser owner follows from `pg_has_role` semantics; I did not drive it.
- **The pipeline landing and the worker and console paths for a non-finite ceiling** were read, not driven (A2).
- **Not run:** the db-apply harness (not named in this round's list), the full oracle, and CI on Python 3.12 (local 3.14.3).
- **Deployment facts are unobserved,** as before: the real connection and the production owner role.

SAFE
