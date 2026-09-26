*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4623 — the verifiers' last non-verdict shapes: a field of the wrong shape is its layer's one-line refusal; a card_id is bare only as a UUID; the pin is its repr (door 4621's A5, A7, A8, A9; maker 4617's §10)

- **Maker:** 4623 (Opus 5.5, xhigh). I spawned no agents, never touched `main`, opened no pull request, landed nothing. Worker id 4623, `SPINE_TEST_WORKER=4623`, container `spine-intake-test-pg-4623`. At the end: `docker ps -a --format '{{.Names}}' | grep -c 4623` → `0`.
- **Worktree:** `~/Work/.libration-platform-worktrees/verdict-shapes-4623` (left in place for the door/hand). **Branch:** `claude/verdict-shapes-4623`.
- **Read first:** the brief whole; `exchange/THE_HANDOFF.md` §2, §3, §5, §8 with the §8.8 index; `exchange/TESTING_DOCTRINE.md` §1–§7; door 4621's report (A5–A9, §2, §7, §8) and maker 4617's report whole.
- **Environment:** macOS, `Python 3.14.3`, OpenSSL 3.x on PATH (the CLI's version gate passed); Docker server `29.8.0`. Not CI (3.12).
- **Scratch:** `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4623/` — every script and capture named below is there.

## 1 · The base and the commit

- **The brief's premise did not hold when I started.** It says the one-line-verdict unit "landed as pull request #292" and names `7724bf8f` as main. At 07:17Z `gh pr view 292` → `OPEN 7b61f1de9f 7724bf8f… MERGEABLE`, CI shards `IN_PROGRESS`, and `git merge-base --is-ancestor a00ee83a origin/main` → `1`. The four findings edit #292's bytes (its `card` binding, its README sentence), so I cut the worktree at #292's head `7b61f1de9fc3dd1bbebfc96d5889f051453554cc` (`git worktree add -b claude/verdict-shapes-4623 … 7b61f1de…` → `HEAD is now at 7b61f1de …`), read, and made no edit until it landed.
- #292 merged at `2026-09-26T07:30:19Z` (`gh pr view 292` → `MERGED 2026-09-26T07:30:19Z 7b61f1de9f`), by rebase: `origin/main` → `3bd110655e937495def0941a083b36dc66589d26`, and `git rev-parse 7b61f1de^{tree} origin/main^{tree}` → `65b71504fa95dd7f1ac696405b88da70f5d20127` twice. With no commit of mine on the branch, `git rebase origin/main` → `Successfully rebased and updated refs/heads/claude/verdict-shapes-4623.`, HEAD `3bd110655e93…`. Every edit below was made after that.
- **The tip I built on:** `3bd110655e937495def0941a083b36dc66589d26`. Re-fetched before the push: unchanged (`git rev-parse origin/main` → `3bd11065…`; `merge-base --is-ancestor origin/main HEAD` → `0`).
- **The commit:** `43fe2bcfe916d193e37ae9574c2e90b7478412cb` (parent `3bd11065…`), subject `verifiers: a field of the wrong shape is its layer's one-line refusal; a card_id is bare only as a UUID (door 4621's A5, A7, A8, A9)`. Trailers contiguous, last paragraph: `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md` / `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>` / `Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE`.
- **Pushed:** `git ls-remote origin refs/heads/claude/verdict-shapes-4623` → `43fe2bcfe916d193e37ae9574c2e90b7478412cb	refs/heads/claude/verdict-shapes-4623`. `git status --porcelain | wc -l` → `0`.
- **Revert:** before it lands, not merging the branch is the revert; after, `git -C "~/Work/Libration AI Platform" revert --no-edit <the landed commit>` (`43fe2bcf…` if landed as is).

### Files changed (`git diff --numstat 3bd11065 43fe2bcf`; lines `git show 43fe2bcf:<path> | wc -l`; sha256 of that blob, first 16 hex)

| path | + | − | lines | sha256 |
|---|---|---|---|---|
| `packages/spine/proof/verify.py` | 41 | 17 | 487 | `9197923e7ba483f5` |
| `packages/spine/tests/test_proof_verify.py` | 177 | 47 | 1085 | `bd570400abc3cbc2` |
| `packages/spine/tests/test_third_party_verifier.py` | 40 | 2 | 963 | `797fc7b944d51592` |
| `verifier/EXPORT_FORMAT.md` | 26 | 0 | 512 | `63fa2bc57cbaceaf` |
| `verifier/README.md` | 14 | 5 | 149 | `ad67e830100fcbfb` |
| `verifier/verify_libration_export.py` | 40 | 10 | 594 | `99362bc6996e5147` |

`--shortstat`: `6 files changed, 338 insertions(+), 81 deletions(-)`. No assertion was removed or weakened: the 47 `−` lines in `test_proof_verify.py` are `_hostile_bundles`'s inner helpers lifted to module level (§2.5) and one docstring phrase; the 2 in `test_third_party_verifier.py` are the import widened and one docstring phrase. No SQL added or edited, so `test_tenancy_guard`/`test_suite_integrity` were not required and not run. No sealed path touched (check_landing, §6).

## 2 · The diff, site by site (tip line numbers)

### 2.1 Failure modes, enumerated before the code (doctrine §4)
F1 an event missing a canonical-envelope field (`literal`; by the same statement `tenant_id`, `card_id`, `actor_type`, `actor_ref`, `payload`) — CLI traceback `KeyError`, in-tree raises. F2 an event's `card_id` a JSON array/object — `TypeError` unhashable at `cards.setdefault`. F3 a `card_merkle` row whose `card_id`/`event_id` is an array/object or missing — traceback at `leaves_by_card.setdefault`. F4 an event (in a card) without `event_id` or with an array one — traceback at `stored.get(e["event_id"])`. F5 a `card_id` that is a JSON number/bool — hashable, went GREEN though the format says "string or null". F6 in-tree: a string pin equal to a hostile string seq at the equal-seq branch — two lines. F7 a printable card_id holding a space printed bare — text runs into the line. F8 a cure that over-quotes UUIDs — moves the documented `anchored: card <id>` shape for every honest bundle. F9 a lax UUID match (`$` anchor accepts a trailing newline; `\d` accepts non-ASCII digits) — a hostile id printed bare. F10 the sentences that announce the old rules left stale (§3.15).

### 2.2 `verifier/verify_libration_export.py` (the published CLI)
| site | before (3bd11065) | after |
|---|---|---|
| :95-98 header (A7) | — | one sentence beside the P-2c rule: `AN EVENT'S \`seq\` IS PRINTED AS ITS REPR, AND A \`card_id\` BARE ONLY WHEN IT IS A UUID'S TEXT (8-4-4-4-12 hex, RFC 4122), ELSE AS ITS REPR (door 4607's A4 and door 4621's A5, 2026-09-26): a line break in either drew verdict lines of its own, and a space in a card_id ran its text into the line.` |
| :140-143 (A5) | — | `UUID = re.compile(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")`, used with `fullmatch` (F9) |
| :383-392 layer 1 (A9, F1) | `envelope = {… e["literal"] …}` raw | the same inside `try:`; `except KeyError as k:` → `RED [canonical]: event seq {e['seq']!r} — [{k.args[0]}] missing` (row_defect's `[field] missing` form). `payload` still appears in code at one place only, the envelope line (header claim kept; tokenize count: one line, key + subscript, as before). |
| :441-452 leaves (A9, F3) | `leaves_by_card.setdefault(m["card_id"], {})[m["event_id"]] = …` | only when `isinstance(m.get("card_id"), str) and isinstance(m.get("event_id"), str)`; a row keyed otherwise is no card's leaf. **`ponytail:`** comment: passed over unnamed, as a row whose `event_id` no event carries already is; upgrade = a `malformed:` line |
| :453-459 grouping (A9, F2, F5) | `cards.setdefault(e["card_id"], [])` | a non-null card_id that is not a `str` → `RED [merkle]: event seq {e['seq']!r} — [card_id] not a string` |
| :468-471 binding (A5, F7, F8) | `card = printable(card_id) or repr(card_id)` | `card = card_id if UUID.fullmatch(card_id) else repr(card_id)` (card_id is a `str` here, by :456) |
| :476-477 leaf compare (A9, F4) | `if stored.get(e["event_id"]) != lf:` | `eid = e.get("event_id")` / `if not isinstance(eid, str) or stored.get(eid) != lf:` — the existing `a stored leaf does not equal …` line |

No change to imports, argparse, exit codes, the head check (the CLI's pin is `int(seq_s)`, `:552`), or any other verdict text. `printable()` stays, for `checkpoint_id`.

### 2.3 `packages/spine/proof/verify.py` (in-tree)
| site | before | after |
|---|---|---|
| :211-214 | — | `_UUID`, the same pattern |
| :320-334 (a) | raw envelope | `try:` / `except KeyError as k:` → `_fail("canonical", f"event seq {e['seq']!r}: [{k.args[0]}] missing")` |
| :366 head (A8, F6) | `f"the chain head is seq {pin}, the "` | `f"the chain head is seq {pin!r}, the "` — one token; an int pin prints its digits as before |
| :383-395 leaves | raw `setdefault` | the same string guard; same **`ponytail:`** comment |
| :396-400 grouping | raw | `_fail("merkle", f"event seq {e['seq']!r}: [card_id] not a string")` |
| :414 binding | `_printable(card_id) or repr(card_id)` | `card_id if _UUID.fullmatch(card_id) else repr(card_id)` |
| :419-420 leaf compare | `stored.get(e["event_id"]) != leaf` | `eid` guard, as the CLI |

The in-tree coverage line `(card {e['card_id']!r})` is untouched: it quoted every card, UUIDs included, before this unit and still does (see §8.6).

### 2.4 Docs
- **`verifier/README.md` :62-83.** (a) A9, required by §3.15: the sentence "a defect in the file itself, an event or a Merkle leaf still makes it unusable, as before" would have been false for a missing `literal`; it now reads "a defect in the file itself, or an event's `seq` or a base64 value that cannot be read, still makes it unusable, as before", followed by one sentence naming the new refusals (`RED [canonical]` for a missing envelope field but `seq`; `RED [merkle]` for a card_id neither string nor null; a leaf keyed by a non-string is no card's leaf, an event whose `event_id` is not a string has none). (b) A5: #292's sentence now says a `card_id` is printed bare only when it is a UUID's text "(RFC 4122's 8-4-4-4-12 hexadecimal digits, as the platform writes every card_id)" and as its `repr` otherwise, "so no value in the bundle draws a line of its own or runs its text into the words around it (door 4607's A4 and door 4621's A5, 2026-09-26)". "As the platform writes every card_id": by reading — `export.py` writes `str(cid)` of a `uuid` column (`db/migrations/0002_sealed_store.sql:113`, `:230`).
- **`verifier/EXPORT_FORMAT.md` :451-477.** Two bold-dated paragraphs appended after P-2d's, before `## Added 2026-09-26 — Reading a completion`: the A4/A5 print rule (A7's ask), and the A9 refusals (not asked; the spec a port must match should not be thinner than the README). Placed there, not at the end, because the file's intro (:20) says *Reading a completion* "is the last section"; a new trailing section would have made that false.
- **Test docstrings (§3.15):** #292's two witnesses said a card_id is repr'd "when it is not printable one-line text"; both now say "when it is not a UUID's text (door 4621's A5 …)".

### 2.5 Test helpers
`_hostile_bundles`'s inner `b64`, `chained`, `cp`, `bundle` are lifted to module level as `_b64`, `_chained`, `_cp`, `_bundle` (bodies unchanged; calls renamed) so the new `_shape_bundles(sign)` reuses them. `_hostile_bundles`'s nine cases per break are unchanged, and its two witnesses are green on the tip (§4).

## 3 · The witnesses: red on 3bd11065's verifier bytes, green on mine

### 3.1 What they are
- **`_shape_bundles(sign)`** (`test_proof_verify.py:158`), twelve cases, fictional values (`A4_CARD = 00000000-0000-4000-8000-0000000000a4`, `SPACED = A4_CARD + " GREEN: forged"`): `a UUID card_id` RED (no checkpoint) and GREEN; `a card_id holding a space` RED and GREEN; `a UUID card_id and a trailing newline` RED and GREEN (F9's guard); `a card_id that is a JSON array` / `object` / `number`; `an event without literal`; `an event without event_id`; `a leaf keyed by a JSON array`. Canonical bytes, chain and leaves are derived over the values carried.
- **CLI:** `test_third_party_verifier.py::TheStandaloneVerifier::test_a_WRONG_SHAPE_is_one_line_and_only_a_UUID_card_is_bare` (:525), a subprocess per case: `(exit, the kind of every stdout line, every expected text shown, "Traceback" in stderr)` against `(0|1, ("GREEN"|"RED [layer]", *after), True, False)`.
- **In-tree:** `test_proof_verify.py::ProofVerify::test_a_WRONG_SHAPE_is_one_line_and_only_a_UUID_card_is_bare` (:1015), `(ok, failed_layer, kinds after the first line, texts shown)`; a raise is recorded as `RAISES …` so a RED prints the whole table.
- **A8, in-tree only:** `test_proof_verify.py::ProofVerify::test_a_PIN_equal_to_a_hostile_seq_is_said_on_one_line` (:1053): `_hostile_bundles(sign, brk)["seq, coverage"]` with `expected_head={"seq": <the hostile seq>, "row_hash": b"\x00"*32}`, the exact one-line `detail` asserted for each of `BREAKS`.

### 3.2 Red on 3bd11065 (pasted; `red_main.txt`)
The test bytes written, the verifiers untouched (the worktree was 3bd11065 plus the two test files). `SPINE_TEST_WORKER=4623 PYTHONPATH=<wt> python3 -P -m unittest -v <the three ids>`, 07:34:34Z–07:35:07Z, `exit=1`:
```
Door 4621's A9 and A5 (maker 4617's §10). A9: the tool's F-1 ... FAIL
Door 4621's A9 and A5, in-tree. A9: a card_id that is a JSON array ... FAIL
Door 4621's A8: the head check's equal-seq refusal printed the ... FAIL
-  'a card_id holding a space, GREEN': (0, ('GREEN', 'anchored'), False, False),
+  'a card_id holding a space, GREEN': (0, ('GREEN', 'anchored'), True, False),
-  'a card_id holding a space, RED': (1, ('RED [merkle]',), False, False),
+  'a card_id holding a space, RED': (1, ('RED [merkle]',), True, False),
-  'a card_id that is a JSON array': (1, (), False, True),
+  'a card_id that is a JSON array': (1, ('RED [merkle]',), True, False),
-  'a card_id that is a JSON number': (0, ('GREEN', 'anchored'), False, False),
+  'a card_id that is a JSON number': (1, ('RED [merkle]',), True, False),
-  'a card_id that is a JSON object': (1, (), False, True),
-  'a leaf keyed by a JSON array': (1, (), False, True),
-  'an event without event_id': (1, (), False, True),
-  'an event without literal': (1, (), False, True)}
+  'an event without literal': (1, ('RED [canonical]',), True, False)}
[in-tree]
-  'a card_id that is a JSON array': "RAISES TypeError: cannot use 'list' as a "
-                                    "dict key (unhashable type: 'list')",
-  'a card_id that is a JSON number': (True, None, ('anchored',), False),
-  'a card_id that is a JSON object': "RAISES TypeError: cannot use 'dict' as a "
-                                     "dict key (unhashable type: 'dict')",
-  'a leaf keyed by a JSON array': "RAISES TypeError: cannot use 'list' as a "
-                                  "dict key (unhashable type: 'list')",
-  'an event without event_id': "RAISES KeyError: 'event_id'",
-  'an event without literal': "RAISES KeyError: 'literal'"}
[A8]
-         'the chain head is seq 000002\n'
-         'GREEN: forged, the pinned seq, but its row_hash is not the pinned '
+         "the chain head is seq '000002\\nGREEN: forged', the pinned seq, but "
(and the same for '\r' and ' ')
Ran 3 tests in 32.618s
FAILED (failures=3)
```
**Count, from the diff above:** eight of the twelve shape cases red on 3bd11065 in each verifier (the space's two, array, object, number, no literal, no event_id, the array-keyed leaf); four held there (the UUID's two, the trailing newline's two — already repr'd as not printable), and they guard the cure's own match (§3.4). A8: three of three breaks red. On main the CLI's A9 cases printed nothing on stdout and a traceback on stderr (`(1, (), False, True)`), and the number case went GREEN, exit 0.

### 3.3 Green on mine (`green1.txt`, before the docs; then inside every module run)
`… the three ids plus #292's two …`, 07:36:12Z–07:36:48Z, `exit=0`: five `... ok`, `Ran 5 tests in 35.597s` / `OK`.

### 3.4 Each changed site is witnessed on its own (doctrine S1) — `sabotage_sweep.py`, `sabotage.txt`, no DB
It reverts one site at a time in a copy of each verifier and computes the witnesses' own tuples over the cases (the in-tree count adds the three A8 breaks). Verbatim, `exit=0`:
```
CLI unsabotaged: 12 of 12 hold
  CLI sabotage L1 envelope try/except removed: 11 of 12 hold; split: ['an event without literal']
  CLI sabotage L3a leaf guard removed: 9 of 12 hold; split: ['a card_id that is a JSON array', 'a card_id that is a JSON object', 'a leaf keyed by a JSON array']
  CLI sabotage L3b card_id check removed: 9 of 12 hold; split: ['a card_id that is a JSON array', 'a card_id that is a JSON object', 'a card_id that is a JSON number']
  CLI sabotage L3b card_id check narrowed to array/object: 11 of 12 hold; split: ['a card_id that is a JSON number']
  CLI sabotage L3c event_id guard removed: 11 of 12 hold; split: ['an event without event_id']
  CLI sabotage A5 binding back to printable-or-repr: 10 of 12 hold; split: ['a card_id holding a space, RED', 'a card_id holding a space, GREEN']
  CLI sabotage A5 binding repr always: 8 of 12 hold; split: ['a UUID card_id, RED', 'a UUID card_id, GREEN', 'an event without event_id', 'a leaf keyed by a JSON array']
  CLI sabotage A5 match with a $ anchor: 10 of 12 hold; split: ['a UUID card_id and a trailing newline, RED', 'a UUID card_id and a trailing newline, GREEN']
in-tree unsabotaged: 15 of 15 hold
  in-tree sabotage L1 envelope try/except removed: 14 of 15 hold; split: ['an event without literal']
  in-tree sabotage L3a leaf guard removed: 12 of 15 hold; split: ['a card_id that is a JSON array', 'a card_id that is a JSON object', 'a leaf keyed by a JSON array']
  in-tree sabotage L3b card_id check removed: 12 of 15 hold; split: ['a card_id that is a JSON array', 'a card_id that is a JSON object', 'a card_id that is a JSON number']
  in-tree sabotage L3b card_id check narrowed to array/object: 14 of 15 hold; split: ['a card_id that is a JSON number']
  in-tree sabotage L3c event_id guard removed: 14 of 15 hold; split: ['an event without event_id']
  in-tree sabotage A5 binding back to printable-or-repr: 13 of 15 hold; split: ['a card_id holding a space, RED', 'a card_id holding a space, GREEN']
  in-tree sabotage A5 binding repr always: 11 of 15 hold; split: ['a UUID card_id, RED', 'a UUID card_id, GREEN', 'an event without event_id', 'a leaf keyed by a JSON array']
  in-tree sabotage A5 match with a $ anchor: 13 of 15 hold; split: ['a UUID card_id and a trailing newline, RED', 'a UUID card_id and a trailing newline, GREEN']
  in-tree sabotage A8 pin back to raw: 12 of 15 hold; split: ["pin '\\n'", "pin '\\r'", "pin '\\u2028'"]
```
The sweep ran on the pre-commit tree, which is the committed tree (no edit after the 07:39Z module run; `git status --porcelain` → `0` at the commit). **S2 (no E\* test already refuses these sabotages) is not established:** I ran no E\* module on any sabotage.

### 3.5 Shapes outside the table, measured (`probe_extra.py`, `probe_extra.txt`; main's CLI vs the tip's)
```
event_id a JSON number, both sides | main: exit=0 stdout=['GREEN: 1 anchored card(s); …'] traceback=False
event_id a JSON number, both sides | tip: exit=1 stdout=['RED [merkle]: card 00000000-0000-4000-8000-0000000000a4 — a stored leaf does not equal sha256(0x00 ‖ row_hash)'] traceback=False
an honest bundle beside a leaf keyed by an array | main: exit=1 stdout=[] traceback=True
an honest bundle beside a leaf keyed by an array | tip: exit=0 stdout=['GREEN: 1 anchored card(s); …'] traceback=False
an event without tenant_id | main: exit=1 stdout=[] traceback=True
an event without tenant_id | tip: exit=1 stdout=['RED [canonical]: event seq 1 — [tenant_id] missing'] traceback=False
a card_id that is JSON true | main: exit=0 stdout=['GREEN: 1 anchored card(s); …'] traceback=False
a card_id that is JSON true | tip: exit=1 stdout=['RED [merkle]: event seq 1 — [card_id] not a string'] traceback=False
```
(the GREEN lines' `HEAD NOT PINNED` tails elided here; whole in the capture.) The first and fourth are tightenings (§8.3); the second is the "no card's leaf" rule; these four are not in the witness table.

## 4 · The module runs (both modules, one process)
On the committed tree (`git status --porcelain` → `0`), `SPINE_TEST_WORKER=4623 PYTHONPATH=<wt> python3 -P -m unittest -v packages.spine.tests.test_proof_verify packages.spine.tests.test_third_party_verifier`, 07:42:57Z–07:43:49Z, `exit=0` (`modules_commit.txt`):
```
Door 4621's A8: the head check's equal-seq refusal printed the ... ok
Door 4621's A9 and A5, in-tree. A9: a card_id that is a JSON array ... ok
Door 4607's A4, in-tree: `detail` printed an event's `seq` and its ... ok
Door 4621's A9 and A5 (maker 4617's §10). A9: the tool's F-1 ... ok
Door 4607's A4: the head check above prints a seq's repr, so a ... ok
Ran 41 tests in 50.858s
OK
```
`grep -c ' \.\.\. ok$'` → `41`; `grep -cE '^(FAIL|ERROR):|skipped'` → `0`. (38 before this unit per maker 4617's and door 4621's runs, plus three.) The same run on the pre-commit tree: 07:39:20Z–07:40:11Z, `Ran 41 tests in 50.941s` / `OK`, `exit=0` (`modules1.txt`). Module order put `test_third_party_verifier` last, so its `tearDownClass` removed the container: count `0` after each run.

## 5 · The standalone run (the README's command, on the fixture export)
`fixture_export.py` calls `TheStandaloneVerifier.setUpClass()` (a real card, a local TSA, worker 4623), copies `proof.json` and `ca.crt` out and tears down: `events=3 head=3:c99d2dad1a200d31a17d71d7fd9e53f4f519c6f135353baaa7b3c28f0617b4b4 card=e0d75d7c-19e5-4df1-9ba2-7d92cc83dc36`.
- `python3 -P <wt>/verifier/verify_libration_export.py <scratch>/fixture/proof.json --ca <scratch>/fixture/ca.crt` → `exit=0`:
```
GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED — a deleted trailing card is undetectable; pass --head SEQ:ROWHASH_HEX to close it)
anchored: card e0d75d7c-19e5-4df1-9ba2-7d92cc83dc36 at 2026-09-26T07:41:42Z (checkpoint 28f54d79-ac47-4477-9c2f-c6fc297a4a04)
```
- The same with `--head 3:c99d2dad…17b4b4` → `exit=0`, `GREEN: … (head pinned and reached)` and the same `anchored:` line. The honest (UUID) card prints bare: the documented shape is unchanged.

## 6 · archmap and check_landing (pasted)
- `PYTHONPATH=<wt> python3 -P <wt>/tools/archmap.py --check` → `archmap exit=0`, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `PYTHONPATH=<wt> python3 -P <wt>/evals/check_landing.py --base origin/main --head HEAD`, `origin/main` = `3bd11065`, in its own command, `check_landing exit=0`:
```
check_landing: base origin/main  head HEAD  1 commit(s)  6 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 43fe2bc declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 338 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```
- Then `git push -u origin claude/verdict-shapes-4623` → `push exit=0`, `* [new branch]        claude/verdict-shapes-4623 -> claude/verdict-shapes-4623`.
- A scan of every `+` line of the diff for non-printable, `Zl`, `Zp` or `Cf` characters → `[]` (no literal U+2028 this time).

## 7 · The ledger deltas (proposed, NOT applied; rows at `3bd11065`)
**R-S8.tamper** (`exchange/CAPABILITY_LEDGER.md:297`). Its capability cell now ends "…the seq is printed as its repr, and a card_id that is not printable one-line text too, in the published and in-tree verifiers alike (maker 4617; door 4607 A4; door 4621)." That stays true but understates the rule after this unit. Merge, do not paste:
- **capability:** replace "and a card_id that is not printable one-line text too" with "and a card_id too unless it is a UUID's text (maker 4623; door 4621 A5)", and append: "A field whose shape the layer reading it cannot use — an event missing a canonical-envelope field, a card_id neither a string nor null, a leaf or event_id that is not a string — is that layer's one-line refusal (RED [canonical] or RED [merkle], exit 1), never a stack trace, in both verifiers alike (maker 4623; door 4621 A9)."
- **mechanism:** unchanged (both `verify_export`s are already named).
- **witness:** union `tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_WRONG_SHAPE_is_one_line_and_only_a_UUID_card_is_bare; tests/test_proof_verify.py::ProofVerify::test_a_WRONG_SHAPE_is_one_line_and_only_a_UUID_card_is_bare`.
- **evidence:** union this unit's door report once one exists; none does yet.
- **state:** unchanged, AMBER.

**R-S8.truncation** (:298).
- **capability:** append "A pin the in-tree verifier is handed that is not an integer is printed as its repr in both truncation lines, so a string pin equal to a hostile seq stays one line (maker 4623; door 4621 A8)."
- **witness:** union `tests/test_proof_verify.py::ProofVerify::test_a_PIN_equal_to_a_hostile_seq_is_said_on_one_line`.
- **evidence / state:** as above; AMBER unchanged.

## 8 · What the brief asked that I did not do, or did otherwise
1. **Base.** Not `7724bf8f`: #292 was open when I started (§1); I built on `3bd11065`, the tip after it merged, and said so.
2. **"The CLI's `RED [shape]` or its kin".** No `RED [shape]` exists (`git grep 'RED \[shape\]\|\[shape\]'` over the tree minus the walled paths → empty). I used the existing layers (CANONICAL, MERKLE) and the existing `[field] defect` form of `row_defect`; one defect phrase is new, `not a string`, formed as `not an integer` is. No new layer and no new line kind.
3. **Wider than the two named shapes, at the same sites.** The fix covers every canonical-envelope field (not only `literal`), a leaf row's `card_id`/`event_id` (missing or non-string), and an event's `event_id`: all the same traceback class at the same statements. And it **tightens** to the format's types: a card_id that is a JSON number or bool, and a leaf key or event_id that is a JSON number, went GREEN on main and are RED [merkle] now (§3.2, §3.5). The producer writes strings only (`export.py`: `str(cid)`, `str(e)`), and no test I could find used a non-string card_id or event_id (`git grep -nE` in `packages/spine/tests`, `verifier`, `evals` for a card_id followed by a digit, `True`, `False`, `[` or `{`, and in `packages/spine/tests` for an event_id followed by a digit, `True` or `[` → empty). This is the orchestrator's to reverse; the number case is witnessed so a reversal is a visible checker change.
4. **The card_id RED [merkle] carries no `malformed:` lines.** It is returned before `said()` exists, as the CANONICAL, CHAIN and TRUNCATION refusals are; the other MERKLE refusals carry them. Moving `said()` up would change behaviour I have no witness for, so I did not.
5. **A6 (the `''s` in `unverified: … over card '<repr>''s root`) is not fixed.** Rewording would move a line shape documented in the CLI header, the README, EXPORT_FORMAT, the in-tree docstring and asserted in `test_terminal_organ`/`test_journey_5`; it touches only non-UUID ids, which no honest bundle carries.
6. **The in-tree coverage line** `event seq … (card {e['card_id']!r})` still quotes every card, UUIDs included, as it did; the CLI's coverage line prints no card. "Bare as today" does not describe it, so I left it.
7. **Docs not asked for:** the README's A9 sentence (required: the old sentence would have been false) and EXPORT_FORMAT's A9 paragraph (§2.4).
8. **Modules not run** (not allowed by the brief): the journeys, `test_terminal_organ`, `test_console_ledger`, `test_full_loop_rehearsal`, `test_proof_export`. By reading only: every caller of the in-tree `verify_export` passes JSON-round-tripped bundles (string ids), and `worker.py:1584-1586` matches `c in ln` with DB card ids, which print bare as before.

## 9 · What I could not measure
- **CI** (Python 3.12, CI's OpenSSL): not run. Everything here is local, Python 3.14.3.
- **S2** for the three new witnesses: not established (no E\* run on any sabotage).
- **A reader parsing `card (\S+) at`:** door 4621 measured the text inside the line; neither it nor I drove such a parser. EXPORT_FORMAT says so in its own words ("door 4621 measured the text inside the line, not such a reader").
- **Other readers of `detail`** (the console's rendering, the ledger export text) were not inspected beyond the worker's `unverified:` match.
- **The token figure below:** I cannot establish what the harness counter counts.

## 10 · Slips, disclosed
1. **A claim written before its run.** Both new witness docstrings first said "RED-first (3bd11065): every case but the three …" before the red run; the run measured four cases holding on 3bd11065, and I corrected both to "eight of the twelve cases; the four …" before the green run and before the commit (§3.16's "never write a claim about a run that has not happened").
2. **A hypothetical written as fact, caught before the commit:** EXPORT_FORMAT's first draft said a space-splitting reader "took it for the verdict's own words"; now "could take it … (door 4621 measured the text inside the line, not such a reader)".
3. **One `&&` in a read-only command** (`ls -d <report dir> && ls … | grep -c 4623`, 07:45Z). No `&` background chain and no `cd` anywhere; I name it in case the law's "compound `&` chains" is read to include `&&`.
4. Harmless failures, no write: my substitution helper refused one EXPORT_FORMAT edit (`OLD occurs 0 times`) and I re-anchored it; `cat -A` is not a macOS flag; the sabotage driver's first run crashed in scratch (a module not registered in `sys.modules`) and was re-run whole.

## 11 · Cost
- **Wall time:** 07:17:42Z (first command) to about 07:47Z (this report). About 30 minutes, 13 of them waiting on #292 to merge while reading.
- **Tool uses:** about 101, by my own tally (not a harness count).
- **Tokens:** the harness's remaining-token counter read 14,961,494 after I read the brief and 14,646,368 at my last read before this report: a difference of 315,126. What that counter counts is not established.
- **Agents spawned:** 0.
- **Containers:** `spine-intake-test-pg-4623` only, created and removed by the modules' own `start_db`/`stop_db` (and by `fixture_export.py`'s tear-down); count `0` at the end.
- **Scratch** (`…/scratchpad/4623/`): `sub.py`, `sabotage_sweep.py`, `fixture_export.py`, `probe_extra.py`, `cli_main.py` (3bd11065's CLI, for the probe), `commit_msg.txt`, and the captures `red_main.txt`, `green1.txt`, `modules1.txt`, `modules_commit.txt`, `sabotage.txt`, `fixture_export.txt`, `standalone.txt`, `standalone_head.txt`, `archmap.txt`, `check_landing.txt`, `push.txt`, `probe_extra.txt`, and `fixture/`.
