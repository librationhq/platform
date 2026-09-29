*Saved by the orchestrator, verbatim from the door's hand-back message: the harness's standing instruction to sub-agents refused the door's own report file, and the door did not route around that. The scratch files beside this file are the door's own.*

# DOOR 4675: maker 4673's unit (`43d64638` on `claude/gh-canon-lag-4673`, off `f58b6296`), PR-122 canon lag

**Where this report is.** It is not in `…/scratchpad/4675/REPORT.md`. The harness's standing instruction to sub-agents forbids report `.md` files. Door 4665 and makers 4662 and 4673 each treated that as the refusal the brief anticipates, and I did the same without routing around it, so the whole report is in this message. My scratch dir `…/scratchpad/4675/` holds only tool inputs and outputs: `diff.txt`, `ARCH_base.md`, `ARCH_head.md`, `ARCH_sabotage_paren.md`, `ARCH_sabotage_dot.md`, `parse_4675.py`, `db_literals.txt`, `eval_card_scope.sql`, `eval_card_scope.out`, `eval_artifact.out`, `tokcmp.py`, `tokvar.py`, `tam_base.py`, `tam_head.py`, `green_aw_am.txt`, `green_suite_integrity.txt`, `green_criteria_seal.txt`, `commit_msg.txt`, `manifest.txt`, `numstat.txt`, `marks_base.txt`, `marks_head.txt`, `pre_base.txt`, `pre_head.txt`, `arms_*.txt`, `volumes_before.txt`, `volumes_after.txt`, `volumes_new.txt`, `volumes_gone.txt`.

**Effort.** My definition pins xhigh effort; the founder asked for high. I ran as defined. I wrote nothing in any worktree.

**Pre-flight.**
- `git -C <WT> rev-parse HEAD` → `43d6463866c9e9a20a35b9332f7f55f3b0f9d872`.
- `status --porcelain` → empty (exit 0).
- After all my runs: HEAD unchanged, and `status --porcelain --ignored | wc -l` → `0`.
- I read `exchange/THE_HANDOFF.md` §3.15, §3.17, §3.18, §8 and §8.8 in WT before writing.

## Item 1: Shape
- `git -C <WT> diff --numstat f58b6296 HEAD` → `42	1	ARCHITECTURE.md` and `6	2	packages/spine/tests/test_access_matrix.py`.
- `git log --oneline f58b6296..HEAD` shows the one commit, whose parent is `f58b62969011eef1908d822668b1064a4ded390d`.
- **ARCHITECTURE.md:**
  - `diff … -- ARCHITECTURE.md | grep -c '^-[^-]'` → `1`. The line is `-episode's own card, bound by 0127's eh_event_shape_guard; actor the`.
  - Every other change is an added line; the hunks are identical to the maker's paste.
  - `grep -c '⌁\|⚑'` on the diff → `0` (exit 1).
  - The one marked line is at base :1449 and HEAD :1465. Extracted at both, `cmp` → exit 0, sha256 `cdae1e44e8f234a9…` (the value door 4665 recorded).
- **The test file:**
  - The 8 changed lines are string-literal fragments inside the one `assertEqual` message at :253–267.
  - `tokenize` over both versions, dropping STRING plus layout/comment tokens → `non-string tokens equal: True 976 976`.
  - Dropping STRING only, the sole differences are 4 added `NL` tokens (`["+NL:'\\n'"]`): the message gained 4 physical lines.
  - The maker's `959 959` is reproduced exactly by one filter (see A4).
  - `len(self.surfaces), 84,` is unchanged at :254. `_surfaces`, `_is_owner`, every regex and every query are among the equal non-string tokens.
- **Everything else unchanged:**
  - `git diff --quiet f58b6296 HEAD -- db/ packages/spine/triage packages/spine/store ARCHITECTURE_MAP.md design/ web/` → exit 0.
  - The same check on the 15 sealed paths plus `tools/session.py` → exit 0.
  - Every path is tracked, so neither check is vacuous (db 128 files, triage 6, store 5, design 14, web 38, and each sealed file 1).
  - `tools/session.py` `SEALED` (:108–120) is a subset of those 15.

## Item 2: Every added sentence, to the bytes
**(a) §5.7:945–949, the dated sentence.**
- Live `card_scope` (`pg_get_constraintdef` in my store) = 0127:1835–1851. Its card-free arms are:
  - the whole `degrade`/`restore`/`anchor` namespaces;
  - `access.member_view`, `access.door_answered`, `access.holder_registered`, `appeal.opened`, `appeal.routed`, `appeal.answered`, `page.sent`, `page.acknowledged`, `page.stale_escalated`;
  - a separate arm for the two `emergency_handoff.artifact_*` literals (:1849–1850).
- The store has 6 `access.*` literals, of which 3 are card-free-admissible, 3 `appeal.*` and 3 `page.*` (`db_literals.txt`). So "named members of `access.*`, `appeal.*` and `page.*`" is exact.
- "TENANT-scoped" follows from 0127:1613 (`j->>'scope'='tenant'`). **True.**

**(b) The prose list.**
- At base (`ARCH_base.md` :936–972), the list names 22 namespaces and lacks `page.*` and `emergency_handoff.*`.
- My script over the list span alone (from `**Event taxonomy**` to ``access.*`.``):
  - base → `list-only namespaces: 22 missing: ['emergency_handoff', 'page']`;
  - HEAD → `24 missing: [] extra: []`, set-equal to the table's 24 namespaces.
- Placement is as disclosed: `delivery.* · emergency_handoff.* · redirect.*` and `anchor.* · page.* · access.*`, so "beside" is true.
- 0120's date: its header (:2) says "2026-08-28", and `git log --diff-filter=A` gives `5cd2279d 2026-08-28 20:27:18 +0530 the page lane… (#62)`.
- 0127 was added in `54bc56e4 2026-09-29`. **True.**

**(c) The progress citation, clause by clause.**
- "set at staging by 0127's eh_stage_capture from the episode row": 0127:741–744 inserts into `spine.event_staging` with `card_id` = `(SELECT card_id FROM spine.emergency_handoffs WHERE … episode_id=(projection->>'episode_id')::uuid)`. `git grep handoff_progress` finds no other writer outside tests; the only other hit is the `model.py:679` mirror.
- "checked there by eh_staging_guard against that episode's card": 0127:1649–1656 refuses `NEW.card_id IS NULL OR NEW.card_id IS DISTINCT FROM (SELECT card_id FROM spine.emergency_handoffs WHERE … episode_id::text=NEW.payload->>'episode_id')`. The guard is armed BEFORE INSERT on `event_staging` (:1909).
- "bound at the seal by eh_event_shape_guard to that staging row's card and staged actor": 0127:1762–1764 requires a staging row with `s.card_id=NEW.card_id AND s.literal=NEW.literal AND s.payload-'_actor'=NEW.payload AND s.payload->'_actor'=jsonb_build_object('type',NEW.actor_type,'ref',NEW.actor_ref)`. It is armed BEFORE INSERT on `spine.events` (:1952).
- **All three clauses are true.**
- Parser-safe: the citation span is `citation chars 588 close-paren 0 middot 0 backticked ns. 0 backticks 0`; at base it was 408 characters with the same zeros.

**(d) The §5.9 paragraph (HEAD :1564–1587).**
- "requires the key and fixes no value": every card-free arm is `card_id IS NULL AND payload ? 'scope'`, and `card_scope` holds no value test. True.
- **Arm (1).**
  - 0002:125–128 is `card_id IS NOT NULL OR split_part(literal,'.',1) IN ('degrade','restore','anchor','access')`, so "admitted them without a card" is true.
  - 0003:30 is `(card_id IS NOT NULL AND split_part(literal,'.',1) NOT IN ('degrade','restore','anchor'))`, and the card-free arm (:31–40) requires `card_id IS NULL AND payload ? 'scope'`.
  - So a carded degrade/restore/anchor row satisfies neither arm. **"barred them from carrying one" is exactly right, and it is 0003's act, not 0002's.** 0002 barred nothing.
  - Live evaluation (below): `degrade.x card=t → REFUSES`, `restore.x card=t → REFUSES`, `anchor.x card=t → REFUSES`, `anchor.x card=f scope=f → REFUSES`.
- **Arm (2).** 0003's header (:16–22): F-3 "narrows from the whole `access` namespace to the LITERAL-GRANULAR card-less set"; F-4 "un-anchored appeals … seal card-less with scope". The body (:36–38) lists exactly the six. **True.**
- **Arm (3).**
  - 0120:79–80 adds the three page literals; 0120:63–64 says "a fold-quarantine page has NO card".
  - `paging.py:142–145`, `:281–283` and `:330–332` each set `payload["scope"] = "system"` when `card_id is None`, and `paging.py` is the only in-tree writer of page seals (`git grep` hits: :149, :287, :336).
  - The other page subjects carry a card: 0127:1403 binds the episode's card, which is NOT NULL (0127:144); `paging.py:180–195` pages high-need with the notice's `card_id`, NOT NULL at 0003:115. **True.**
- **Arm (4).**
  - 0127:1849–1850 names exactly the two literals.
  - `eh_artifact_shape` (0127:1612–1613) returns false when `c IS NOT NULL` or scope≠`tenant`; it is wired as `eh_artifact_event_shape` (0127:1852–1853).
  - Live: `with card, scope tenant: false`, `no card, scope system: false`, `other literal passes through: true`.
  - Note: `card_scope` alone ADMITS `emergency_handoff.artifact_ratified card=t`, via its first arm. The paragraph correctly attributes "card-free always" to `eh_artifact_event_shape`, not to `card_scope`.
- **The closing sentences.** Live: `access.member_view card=t → ADMITS`, `appeal.answered card=t → ADMITS`, `page.sent card=t → ADMITS`, `access.other card=f → REFUSES`, `appeal.other card=f → REFUSES`, `restore_reach.x card=f → REFUSES`, `redirect.handoff_progress card=f → REFUSES`. **True.**
- "last restated whole by 0127 with its incumbent arms byte-identical to 0120's": `cmp` of 0120:70–82 against 0127:1836–1848 → exit 0. Also 0003:30–37 against 0120:70–77 → exit 0. `git grep card_scope -- db/` shows ADD CONSTRAINT only in 0002, 0003, 0120 and 0127.
- **Method of the live evaluation.** `eval_card_scope.sql` reads `pg_get_constraintdef` of the applied `card_scope` and evaluates it with `EXECUTE … SELECT <expr> FROM (VALUES …)`. No row was written. `docker exec -i … psql -v ON_ERROR_STOP=1` → exit 0, 18 result lines.
- **Against the sentences left standing** (§5.9 read whole, :1450–1587):
  - "System-scoped events: `degrade.*`, `restore.*`, and anchor/checkpoint events carry `card_id = NULL` with a required `scope`… `card_id` nullable **only** for the system-scoped namespaces, enumerated in schema" agrees with arm (1).
  - Its "only" is literally narrower than the schema. The new paragraph says so in its lead ("the sentence above names only the system-scoped namespaces, while `card_scope` … admits more"), so this is a disclosed qualification, not a silent contradiction (A3).
  - No other §5.9 sentence speaks of `card_id`.

**(e) The test message.**
- 0127:84's CHECK literal carries 14 keys (`grep -o '"[a-z_]*":' | wc -l` → `14`): `first_deadline_seconds`, `next_contact_seconds`, `artifact_validity_seconds`, `lease_seconds`, `permit_entry_seconds`, `callback_budget_ms`, `queue_age_seconds`, `rolling_window_seconds`, `reservation_horizon_seconds`, `max_starts`, `batch_limit`, `lock_timeout_ms`, `statement_timeout_ms`, `fake_busy_timeout_ms`.
- Keys with a `_seconds`/`_ms` suffix → `12`; the rest are `"max_starts":` and `"batch_limit":`.
- The inserted row (:88) equals the CHECK literal (`cmp` → exit 0).
- :89 is `CREATE TRIGGER eh_settings_immutable BEFORE UPDATE OR DELETE OR TRUNCATE … FOR EACH STATEMENT EXECUTE FUNCTION spine.eh_immutable()`, with `ENABLE ALWAYS` at :90. `eh_immutable` (:75–78) raises unconditionally.
- :81 is `version integer PRIMARY KEY CHECK (version = 1)`. No trigger fires on INSERT, so "not by the trigger" holds.
- **Every claim is true.**

## Item 3: The parser, re-derived by me
- `parse_4675.py` slices the test's body at run time by its own anchor lines (`sect = text.index("### 5.7")` … `canon.add(f"{ns}.{toks[0]}")`) → `body = test lines 98-111, 521 chars`, then `exec`s it.
- It compares against `SELECT literal FROM spine.event_literals` from my store: 92 rows, latest `schema_migrations` `0127`, container `spine-intake-test-pg-4675` on `0.0.0.0:10176->5432`.
- HEAD: `namespaces: 24 canon: 92 db: 92`, `only in DB: []`, `only in canon: []`.
- BASE (`git show f58b6296:ARCHITECTURE.md`): `namespaces: 24 canon: 92 db: 92`, `only in DB: []`, `only in canon: []`.
- **Reactivity, on scratch copies only:**
  - `(by eh_staging_guard)` → `[SABOTAGE-PAREN] namespaces: 24 canon: 91 db: 92` / `only in DB: ['redirect.handoff_progress']`.
  - A `·` inserted after `eh_staging_guard` → `[SABOTAGE-DOT] … canon: 91 db: 92` / `only in DB: ['redirect.handoff_progress']`.
  - So the parser bites on this citation, and the real wording is clear of both hazards.
- The additions at §5.7:945–949 and :978–983 sit before `THE CLOSED LITERAL TABLE`, outside the parsed block.

## Item 4: Green, re-run by me
Each run was from WT's root with `env -C … SPINE_TEST_WORKER=4675`:
- `python3 -B -m unittest -v packages.spine.tests.test_assignment_words packages.spine.tests.test_access_matrix` → exit 0, `Ran 11 tests in 33.252s`, `OK`.
- `packages.spine.tests.test_suite_integrity` → exit 0, `Ran 6 tests in 33.034s`, `OK`.
- `packages.spine.tests.test_criteria_seal` → exit 0, `Ran 34 tests in 16.542s`, `OK`.
  - It reads ARCHITECTURE.md anchored at `### 5.6 Notify` (test :322; HEAD :515) and then `full Registry-threshold version set` (HEAD :627).
  - The first changed line is :945, and `cmp` of `head -n 944` at base against HEAD → exit 0. The edits therefore cannot move what it reads.
  - A `git grep` of packages/evals/tools finds only two tests that open the real file: `test_assignment_words.py:96` and `test_criteria_seal.py:316`.
- `python3 -B tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.

## Item 5: §3.15's read-back, done again by me
`grep -n` over HEAD's ARCHITECTURE.md for `degrade.\*`, `card_id = NULL`, `card_id IS NULL`, `system-scoped`, `card-free`, `CARD-FREE`, `nullable` and `report.\* ·`, plus a wildcard sweep for access, appeal, anchor, restore, quarantine, page and emergency_handoff.

**Sites that moved:** :943–949, :953–983 and :1005–1011 (the citation), and :1559–1587.

**I agree that each of the maker's not-moved sites needs no move (base line → HEAD line):**
- **:1002 → :1018–1022.** "CARD-FREE and TENANT-SCOPED, payload `scope` tenant, by the one arm … and by its eh_artifact_event_shape check" is true per item 2(d), and it is not an enumeration.
- **:1035–1036 → :1051–1052.** "never `restore.*` which is retention's and system-scoped" is true: `restore.x card=t → REFUSES`. It names one namespace and does not enumerate.
- **:1050 → :1065–1067.** "system-scoped — payload `scope` — for a fold-quarantine page" is true per `paging.py:145`. It names two of the four page subject kinds, and the other two carry a card (item 2(d)), so its card-free half stays true.
- **:258.** Only "a disposition is appealable (§5.7 `appeal.*`)".
- **:1057 → :1073** and **:1104 → :1120.** These describe the `appeal.*` and `access.*` families' literals, not the card-free set.
- **:598.** "nullable" is about a different column (0003:121).

**Outside the two paths:** the maker's six sites exist at the cited lines: `db/migrations/0002_sealed_store.sql:123`, `0095…:26`, `db/apply_harness.py:1446`, `packages/spine/intake/damper.py:1347`, `test_console_quarantine.py:957` and `test_restore_reach.py:588`.
- None is root canon under LAW 3's list.
- 0002 is an applied migration and so is immutable.
- Each is true of what it asserts under the live CHECK (e.g. `restore_reach.x card=f → REFUSES`).
- I found six further restatement sites the maker did not list (A2).

## Item 6: The commit
- `git log -1 --format=%B | git interpret-trailers --parse`:
  ```
  Landing-Basis: founder 2026-09-29 · PR122 canon lag under live continuation
  Claude-Session: 1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  ```
  exit 0. The trailers form one paragraph with no blank line inside.
- By reading only: `BASIS_FORMS` (`evals/check_landing.py:241`, `^(founder \d{4}-\d{2}-\d{2}|unattended)(\s|$)`) matches, and `SINGULAR_TRAILERS = frozenset({BASIS_TRAILER})` (:190) makes only `landing-basis` singular.
- `Work manifest:` block against `git diff --numstat f58b6296 HEAD`: `cmp` → exit 0, tabs included (`od -c` shows `\t`).
- The body names door 4665's A3 (2 hits), A5 (2) and A6 (3), maker 4673 (Claude Opus 5.5), and each site as old → new, with the migration each rests on.
- `@{u}` → `fatal: no upstream configured`; `branch -r --contains HEAD` → empty.

## Item 7: Bypass question
- **No added sentence loosens a canon rule or describes an arm wider than the CHECK.**
  - Every arm the paragraph describes matches the live CHECK row for row: 18 evaluations, and each ADMITS/REFUSES agrees with the prose.
  - The paragraph describes nothing as admitted that the schema refuses: restore_reach, other access/appeal literals and card-free `handoff_progress` are all refused, as it says.
  - Where one CHECK is not the whole story (arm (4)'s "card-free always"), it names the second CHECK that makes it so.
  - Enforcement is untouched: `db/` diff exit 0.
  - The dated sentences document the schema; they do not declare new rows lawful. The standing narrower "only" sentences are kept and explicitly qualified (A3).
- **The test message does not change what the test asserts.**
  - Only STRING tokens changed, all inside the `msg` argument of `assertEqual(len(self.surfaces), 84, …)`, and that argument is shown only on failure.
  - The non-string token streams are equal (976/976, or 959/959 under the maker's filter).
  - `84`, `_surfaces`, `_is_owner` and every regex and query are byte-identical, and the module is green.

## Item 8: Resource closure
- **Pre-state:** `docker ps -a --filter name=spine-intake-test-pg-4675` printed nothing. There were 6 volumes:
  - `892c55f8…` (pg-1019);
  - `d8b0b02e…` (pg-732);
  - `7e6cf19d…`, `9cd26430…`, `b68ff35d…`, `d79c49f5…` (no container).
- **While running:** my container's volume was `0aa44e3bc2c537c8…`, recorded by `docker inspect` before `test_criteria_seal` ran.
- **After:**
  - The name filter prints nothing (exit 0).
  - `grep -c 0aa44e3bc2c537c8` over `docker volume ls -q` → `0`.
  - `comm` against the pre-state: gone = none. New = `9122a0d0…` and `cf076794…`, mounted by `spine-intake-test-pg-86` and `spine-intake-test-pg-85`, which are other workers.
  - **So no volume of mine remains.**
- `test_criteria_seal`'s own `start_db`/`stop_db` (`db_util.py:52–53`, `:81–82`, both `docker rm -f -v`) re-created and then removed my container. I issued no `docker rm` myself, touched no other container, and did not use `pkill`, `git stash`, `cd` or `&`.

## BLOCKING
**None.**

## Advisory
- **A1. Two different CHECKs are each called "the CHECK" in one §5.9 paragraph.**
  - HEAD :1568–1569 says "the CHECK requires the key and fixes no value", meaning `card_scope`. :1582–1585 says "0127's eh_artifact_event_shape CHECK … the same CHECK pins their payload `scope` to `tenant`".
  - Each is true of its referent, but a reader going top to bottom meets "fixes no value" and then "pins … to `tenant`".
  - If the paragraph is ever touched additively, naming `card_scope` in the first sentence removes the ambiguity. P3.
- **A2. Six restatement sites the maker did not list, beyond its six (all outside this unit's two-path wall, none root canon under LAW 3):**
  - `db/migrations/0102_the_re_admission_gets_its_word.sql:36–37` ("admits a card-free seal for exactly four namespaces", an applied migration and historically true of 0002);
  - `packages/spine/api/console_api.py:2438–2439` and `design/console/DESIGN.md:929` ("widen to a fifth system-scoped namespace");
  - `packages/spine/notify/restore_reach.py:933–935`;
  - `packages/spine/tests/test_migrations.py:637–638`;
  - `verifier/EXPORT_FORMAT.md:203`, which glosses `card_id = null` as "(a system event outside any card)". Since 0127 that is imprecise for the tenant-scoped artifact pair, and this file is the verifier's published format.
  - Each behavioural claim among them holds under the live CHECK. I did not investigate whether artifact events can reach an export, which is outside this brief. These are for the hand to docket.
- **A3. The standing "only" sentences are qualified, not amended.**
  - §5.7:943–944 ("`card_id` is nullable only for the enumerated system-scoped namespaces") and §5.9:1559–1562 ("nullable **only** for the system-scoped namespaces") stay literally narrower than the schema. Each is now followed by a dated annotation that says so, which is the additive, delete-nothing form the maker's brief ordered.
  - Since 0127 the schema's card-free set includes a TENANT-scoped class, the artifact pair. Whether canon's rule itself becomes "system-scoped or the named tenant-scoped pair" is the same question door 4665's A2 left with the founder (0127's words rest on PR-81, a presumed ruling). The paragraph describes; it does not ratify.
- **A4. The maker's token figure `959 959` was reported without its filter, contrary to §3.18's command-beside-figure rule.**
  - I searched all 1,024 subsets of optional token types and exactly one gives 959: dropping STRING, FSTRING_MIDDLE, NL, NEWLINE, COMMENT, INDENT and DEDENT. Under it: `equal True 959 959`.
  - My stricter filter keeps f-string bodies (`FSTRING_MIDDLE`) and gives `976 976` equal. It shows additionally that the f-string parts of the message are unchanged.
  - The conclusion stands either way.

## Could not verify
- Whether the founder's live word covers `Landing-Basis: founder 2026-09-29 · PR122 canon lag under live continuation`: it is not observable to me. The trailer's form is lawful by reading `check_landing.py` only; the checker was not run, as the brief does not name it.
- Not run because the brief forbids them or does not name them: the full oracle, `scripts/land.sh`, `evals/check_landing.py`.
- The settings table's behaviour (the trigger refusing UPDATE, DELETE and TRUNCATE; a second row refused by PK/CHECK) is established by reading 0127:75–90, not by a live probe.
- "whose seal the page lane gives `scope` `system`" is established by reading `paging.py` and a `git grep` for writers of page literals, not by running the page lane.
- The intermediate volume that `test_criteria_seal`'s `start_db` minted was not recorded by id. Closure rests on the set difference against my pre-state: every volume new since then is mounted by another named container.
- That the branch was never pushed: I checked local refs only (no upstream, no remote-tracking ref containing HEAD) and made no network query.
- The one filter reproducing 959 is my reconstruction. The maker's token-comparison script is not in its scratch (only `tam_base.py` is).

SAFE
