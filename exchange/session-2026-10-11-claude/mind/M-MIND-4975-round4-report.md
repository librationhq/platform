*Saved verbatim by the orchestrating hand from worker 4975's round-4 SubagentHandback message (M-MIND round 4 on doors 5023 r3, 5001 r3 and 5052; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 20:58 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4975, round 4 on `claude/mind-claude-4975`

All eleven items are built in seven new commits on top of `265fae09a`; the tip is now `54ecbde622f78db7c2c24e7bae1578daba0e77c1`, local only (no push, no fetch). Every new or changed witness went red first. All twelve modules are green. One of my reds was an artifact; it is disclosed and re-run below.

**State at start** (20:18:14 IST): HEAD `265fae09a`, porcelain 0, containers 0.
**State at end** (20:58:05 IST): HEAD as above, porcelain 0, containers 0 (I removed test_access_matrix's leftover). I used no `cd` in a chain and no variable named `path`.

**Commits** (numstat, oldest first):
- `8e6bf955a` (items 1, 2): test_mind_claude 99/2
- `5e8f5019a` (items 3, 4, 5, 6): test_mind_claude 94/14
- `d6735c054` (item 7): provider.py 38/11, test_mind_claude 37/0
- `65460d949` (item 8): 0129 14/9, 0130 16/14, test_mind_claude 92/0
- `5d2e325ea` (item 9): 0130 12/0, test_mind_claude 23/0, ARCHITECTURE_MAP 2/2
- `0852c8005` (item 10): 0130 15/0, test_mind_claude 7/1
- `54ecbde62` (item 11): CHECKER_CHANGES 28/0
- Total `265fae09a..HEAD`: 477 added, 53 removed.

**1. Failing provider.** New test: one tripwire card meets a dropped connection; a second is taken under the durable breaker, opened by `min_samples` failures. Each reaches triage_review with the overlay and tier intact, and U1 is sealed `transport_error` and `breaker_open` respectively.
- n2 red on both: `Tuples differ: ('tripwire_lexicon', 'none', 1) != ('tripwire_lexicon', 'engaged', 1)`.

**2. The key beyond the file descriptors.** Both key legs now run with the cwd, `TMPDIR` and `tempfile.tempdir` pointed at a fresh directory. Afterwards the test scans every file there, and every row of every table in every non-system schema (plain and as hex). The residual sinks are named in the helper's docstring.
- A relative-path file write and a `gettempdir()` write each fail both legs: `b'<KEY>' unexpectedly found … : mind-leak.txt`.
- A `provider_health` row holding the key: `Lists differ: ['spine.provider_health'] != []`.

**3. Foreign wildcard.** Eight anthropic step rows under a fireworks wildcard.
- d3: `ValueError not raised`.

**4. Negative `tokens_out`** (t6b).
- v1: `t6b negative output tokens: admitted`.

**5. One priced case** (0105's own kimi pair). No sabotage I ran separates it from the unpriced cases under the current order of checks; the note says so plainly.

**6. Gate A login.** A session that logs in as a `spine_app` member: the ceiling UPDATE, a FOUNDER_RATIFIED price and `SET ROLE postgres` are each refused by name. The superuser-session legs stay.
- Both guards keyed on the role name instead: the ceiling and price legs each `… admitted`.

**7. The usage reader.** I made the docstring's promise true rather than narrowing it. A `usage` block that is not an object, or a bad count in the start or any later delta, sets both counts to `None`, and the pipeline then seals a flagged estimate. The reason: the start's placeholder count must not be sealed as if the provider had reported it. The `message` and `delta` reads also gain the dict check.
- Red before: two `AttributeError: 'list' object has no attribute 'get'`, plus `Tuples differ: (100, 1) != (None, None)`.
- Poisoning removed: two `(100, 1) != (None, None)`.
- Old `delta` read restored: the AttributeError returns.

**8. The guards' predicates.** 0129 and 0130 now check `'USAGE'` instead of `'MEMBER'`, and every comparison in both function bodies uses `OPERATOR(pg_catalog.=)`. 0129's trigger `WHEN` clause keeps a bare `=`; PostgreSQL stores it parsed with the operator already bound.
- Red against `'MEMBER'`: a role that is the owner's member in name only (granted `WITH INHERIT FALSE, SET FALSE`) is admitted for both guards.
- Door 5052's S2s/S3s, re-driven: the path pin reset and a shadowing schema placed ahead of `pg_catalog`. Both guards now refuse. A control proves the shadows are live and that the ceiling row is really hit.
- Bare `oid =` restored in 0129: the ceiling leg is admitted. Bare text `=` restored in 0130: the price leg is admitted.
- **Disclosed:** my first ceiling-leg red was an artifact. The witness's own `WHERE policy_key = …` was captured by the shadow and matched no row; this is door 5052's run-1 defect. The WHERE is now qualified, and I re-ran that red honestly against the bare operator.

**9. NaN.** New constraint `ai_model_prices_are_numbers` on the three price columns, applying to every role, the owner included.
- Red before: all three columns admitted. CHECK missing `usd_per_mtok_cached_in`: that column's leg admitted.

**10. NULL token counts: a stated ceiling, not a CHECK.** The bytes refuse the CHECK. `record_step` defaults both counts to NULL (runs.py:556), and `test_understand`'s `test_a_run_and_its_proof_event_commit_together` (outside my run set) seals a claim through that default. 0130's header and the SPEND-3 witness's docstring now state the ceiling.

**11. Round-4 note under entry 32.** Heading: `*Note, 2026-10-11 (the mind unit's round 4, maker 4975, written in its branch under ruling 235), pointing back to entry 32 and its round-3 note, both standing as written.*` It carries:
- the three round-3 doors' verdicts with their paths;
- that no existing checker changed (the ALWAYS anchor stays 109);
- every assertion verbatim and every red;
- the collision classes as door 5001 counted them (0129: 12 names across 25 refs; 0130: 2, CHAIN-1's `0130_the_campus_is_anchored.sql` the other), with door 5052's 11/3 noted;
- the doors owed on `265fae09a..` through the note's commit.

**Runs** (one module per call, `SPINE_TEST_WORKER=4975`, all exit 0):

| module | tests | time |
|---|---|---|
| test_mind_claude | 18 | 68.217 s |
| test_spend | 11 | 38.612 s |
| test_migrations | 10 | 0.509 s |
| test_model_routing | 17 | 87.267 s |
| test_provider | 12 | 38.569 s |
| test_access_matrix | 6 | 35.884 s |
| test_schema_immutability | 5 | 51.778 s |
| test_living_loop | 20 | 121.915 s |
| test_console | 54 | 41.065 s |
| test_health_seam | 31 | 40.711 s |
| test_suite_integrity | 6 | 45.721 s |
| test_fictional_register | 13 | 14.859 s |

- `archmap --check`: byte-equal.
- Person-data scan over 477 added lines: 0 hits.

**Not done:**
- Not in this round's brief: door 5001's A8 (`FIRST_PASS_STEPS` and the published rates still unpinned), and door 5052's A1 (0047's unqualified catalog hardener, which predates this unit) and A4 (both guards rely on there being no SECURITY DEFINER function; STORE's 0129 adds one).
- SPEND-2 (the global wall) and paid reviews stay as decided.
- Not run: the db-apply harness, the full oracle, and CI on Python 3.12 (local is 3.14.3).

**Revert, newest first:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/mind-claude-4975 revert 54ecbde62 0852c8005 5d2e325ea 65460d949 d6735c054 5e8f5019a 8e6bf955a`, then round 3's `265fae09a 7702d583e 9c4fd71b3 dd75c6976 5084fe70e e97a13de5`, round 2's `6a9549d27 415115983 2b79c9e2f 0842db408 6ddd36c46 4bd25e830`, and round 1's `0deb5b21d`.

54ecbde622f78db7c2c24e7bae1578daba0e77c1
