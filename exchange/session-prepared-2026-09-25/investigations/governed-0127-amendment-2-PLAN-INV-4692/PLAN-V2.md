*Saved by the orchestrator from investigator 4692's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# PLAN v2 — the second reviewed amendment of 0127's store guards (E-19, E-17; E-16 and E-21 stay out)

## Basis

**Author and scope.** Investigator 4692, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high; I ran as defined. This work was report-only: I edited nothing in any tree, started no container, ran no database test, and spawned no agent. My only files are under `…/scratchpad/4692/`:
- `shards.py` (from v1);
- `git show` copies of three committed files: `handoff.249bbac2.py`, `gh.249bbac2.py`, `races.0425c9f9.py`.

This v2 answers door 4699's refusal (`S/4699/REPORT.md`, read whole) under PR-138's decisions (`C/exchange/PRESUMED_RULINGS.md:1509–1515`, read whole). I also read PR-133 through PR-137 (:1469–1507), because PR-133 (2) assigns one comment correction to this unit.

**The tips**
- **W2** read `1be34465` at the brief's start. During this work it moved to **`0425c9f981a8cb5e9e357b9ec8c92dd5ebb8d3a5`**: the witness-words unit was integrated. That unit touches only `test_governed_handoff_races.py` (`git diff --stat 1be34465 0425c9f9`: one path, +32/−1).
- **The SMS unit** is committed at `249bbac2` (branch `claude/gh-sms-distress-4691`, four commits over `276fde73`) and is NOT yet in W2. Its three paths are `triage/handoff.py`, `tests/test_governed_handoff.py` and `tests/test_overlay_release.py`. `git diff --stat 276fde73 249bbac2 -- db/ packages/spine/paging.py packages/spine/worker.py packages/spine/triage/handoff_fake.py` prints nothing: the migration, the pager, the worker and the fake are untouched by it.
- **C** is at `619d0404`.

**Anchor notation.** Every anchor is given as **`1be:a / BASE:b`**, or with `=` when the two are the same.
- `1be` is W2 at `1be34465`. Its `handoff.py` is byte-equal to W2's current `0425c9f9`.
- `BASE` is the tree this unit is built on, once both units are in: `handoff.py` and `test_governed_handoff.py` as at `249bbac2`, the races module as at `0425c9f9`.
- **M** (`db/migrations/0127_governed_emergency_handoff.sql`, 1,995 lines), `paging.py`, `worker.py` and `handoff_fake.py` are the same in both columns.
- `handoff.py` shifts by +24 from `_UNDISCOVERED` onward (`@@ -832,13 +832,37 @@`; A1). `sweep`'s own loop lines shift by +34, because the SMS unit also grows its docstring.
- All anchors come from `grep -n` on the three committed files. **The maker re-greps on BASE.**

**What I read for v2**
- door 4678's D10, from its own code: `S/4678/recheck/drive2_4678.py:66–92`, with its log `drive2.log:3–5` pretty-printed;
- `handoff_fake.py:40–44`, `:288–304` and `:305–344`;
- the P-W2/P-W3 accept wrappers (races `1be:2172–2226 / BASE:2186–2251`);
- the register's shape, `C/exchange/CHECKER_CHANGES.md` (read whole).

Everything v1 read stands.

---

## §0 What exists

**The store's states** (M, unchanged)
- Episode `phase` values are at :150; `manual_reason` at :178; outbox `state` at :211; attempt `status` at :198.
- `UNIQUE(tenant_id,episode_id,contact_index)` (:203): one attempt per contact index.
- An attempt is inserted only at the current index (:1051–1055).
- The index moves only by +1, and only past an observed attempt (:894–896).
- The door confirmed all of this (its claims 1–3). The consequence: "latest" and "current" differ only when the current index has no attempt and a lower index does. That lower attempt is necessarily refused, because an accepted one already refuses restoration at :924–925.

**S2 restoration**, `M::eh_episode_guard` :921–938
- The read is `attempt:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id ORDER BY contact_index DESC LIMIT 1);` (:926–927).
- Three arms:
  - none → `queued`/`no_intent` only (:929–930);
  - observed refused → `awaiting_human`/`refused` only (:931–932);
  - otherwise → `queued`, and only with a pending box and a `not_seen` observed in this transaction (:934–935).
- Then `eh_current_epoch(…,true)` (:937).
- TC S2 (`TRANSITION-CORRECTION.md:53`): "queued for no/current unentered intent, or awaiting_human for a known refused **current** intent still on its pinned cadence".
- The progress data shape is :1582 and :1603–1605. A null `attempt_id` is admitted (:1556–1557).

**Binding**, `eh_episode_guard` :875–888
- The branch permits `artifact_id` and `artifact_sha256` (:876).
- It reads the tenant's head (:878–879), refuses at :880–884, and re-pins from the head (:886).
- M:813 compares only the caller's NEW, so the escape is the `authority_bound` transition of an episode whose OLD artifact is non-null and whose head changed (door claim 8).
- Discovery pins a head whose proof is still pending and parks the episode `waiting_proof` (:791–796).
- A replacement always revokes the old head (:655–662), and `eh_invalid_reason` then answers `artifact_revoked` (:1200–1201).
- **The lawful path B1 names:** a pinned `waiting_proof` episode binding to its OWN head once that head seals. Contract 4650:67: "Waiting_proof may become queued once its exact retained predecessor successfully seals". It has **no witness** today: `git grep -c authority_bound -- 'packages/spine/tests/*.py'` finds one file, `test_governed_handoff.py`, whose only site, C-W4 (`1be:3522 / BASE:3524`), has a null artifact.

**The refusal primitive and the U4 path**
- `eh_refuse(n)` raises SQLSTATE 23514 with `CONSTRAINT=n` (:253–254).
- The attempt guard's accept-result branch records `unavailable` as reconcile, with P set and `backend_unavailable` (:1107–1136).
- The receipt path records a known outcome, and moves the phase only from `queued`/`waiting_proof` (:1138–1151, :1146).

**The organ**, `packages/spine/triage/handoff.py`

| Symbol | 1be / BASE | What it does |
|---|---|---|
| `_BINDABLE` | `808–816 =` | "eh_episode_guard's own waiting_proof→queued admission, over the row `h`" (:808). Checks the tenant's head only. |
| `_INVALID` | `822–825 =` | |
| `_RECONCILE` | `863–871 / 887–895` | |
| `_CURRENT`, with its comment | `872–879 / 896–903` | "ponytail: fail-closed; lifted with E-19's reviewed 0127 amendment". |
| arm-3 comment + `_RESTORABLE` | `880–891 / 904–915` | Its LATERAL is `882–885 / 906–909`; the `_CURRENT` use is `886 / 910`; the store filter `(a.expected_store_uuid IS NULL OR a.expected_store_uuid=%s)` is `890 / 914`. |
| `_pre` | `922 / 946` | |
| `_rows` | `929–941 / 953–965` | |
| `_uncertain` | `977–982 / 1001–1006` | Takes PRE only. |
| `_state` | `997 / 1021` | Binds first (UPDATE `1008–1011 / 1032–1035`), else manualizes. |
| `_recover` | `1067 / 1091` | Its regression check is `1084–1085 / 1108–1109`; the comment `# S5a: …` is `1104 / 1128` (PR-133 (2): it is TC's **S3** pair). |
| `_restore` | `1111–1149 / 1135–1173` | Its read is `1118–1127 / 1142–1151`, with `_CURRENT` at `1124 / 1148`. |
| `_intent` | `1152 / 1176` | Its current-index join is `1167–1168 / 1191–1192`; U0 is `1192–1194 / 1216–1218`. |
| `_enter` | | Passes `unavailable` through unchanged (`1283–1286 / 1307–1310`). |
| `_isolated` | | Files a failure (`1399–1400 / 1423–1424`). |
| `sweep` | | Entry check `1487 / 1519`; report keys `1489–1492 / 1521–…`; arms 2 and 3 `1502–1505 / 1536–1539`. |

**The worker.** Organ order: `emergency_handoff` first (`worker.py:1714`), `chain` later (`:1736`). `_seal` folds even with no signer (`:1235–1236`).

**The fake** (`handoff_fake.py`)
- `accept` (:305) commits the receipt in one SQLite transaction: `BEGIN IMMEDIATE` (:316); `outcome = "refused" if body["contact_ref"] in refused else "accepted"` (:329); the receipts row (:337–339); the calls row (:341–342); `COMMIT` (:343). It then returns `Lookup(receipt["outcome"], …)` (:344).
- `lookup` (:288–304) writes no calls row, and returns the committed receipt (:284).
- `cutc_fake` gives every call a fresh `store_uuid` (`test_governed_handoff.py:3287 =`).

**How an accept commits a refusal and returns unavailable** (door 4678's D10, `drive2_4678.py:67–77`)
- The test patches the class: `real_accept = GovernedHandoffFake.accept`, and `refused_but_unavailable` calls `real_accept(…)`, which commits a **refused** receipt because the store was initialized with the desk's `contact_ref` refused.
- The wrapper then returns `Lookup('unavailable')`, installed via `patch.object(GovernedHandoffFake, 'accept', …)`. That is TC U4.
- The committed suite already wraps the real accept the same way: P-W3's `accept_then_raise` (races `1be:2221–2226 / BASE:2246–2251`).
- D10's measured result at `276fde73`, whose bytes on these paths equal 1be's:
  - **beat 1:** attempt `prepared`, `accept_result`/`unavailable`, outbox `reconcile`, episode `manual_required`/`backend_unavailable`, P true, store `{'refused': 1}`;
  - **beat 2, after the lease:** `recovered 1`, `restored 1`, attempt observed refused, `awaiting_human` at index 0, P false, `seam_restored` `{"from_reason":"backend_unavailable","resolution":"refused","restored_phase":"awaiting_human"}`.

**What is witnessed today** (races rows are `=` unless given)
- **E-W6**, races `1885–1925`: witnesses the restriction.
- **E-W6b**, `1927–1950`: no-attempt restoration; its σ names `_CURRENT` at :1938.
- **C-W19**, `1176–1209`, and `test_governed_handoff.py::GovernedHandoffCutBProofShapes.test_settled_pending_backend_loss_does_not_reopen_uncertainty`, `1324–1351 =`: pending-current restoration.
- **Absorbing-reason refusals:** `test_governed_handoff.py` `1353–1368` and `1934–1995`, `=`.
- **The refused-current arm:** no committed witness. **The pinned same-artifact binding:** no witness (B1). **E-17's re-pin, E-16, E-21:** no witness.

---

## §1 The design

**Scope.** Build E-19 and E-17, each with the witnesses of §5. Leave E-16 and E-21 out (§6). The only other change is one words-only comment correction that PR-133 (2) assigns to this unit.

### E-19 — the store reads the current attempt; the organ's restriction is lifted (one fix commit)

- **Store hunk**, M:926–927. It becomes:
  ```sql
     attempt:=(SELECT x FROM spine.emergency_handoff_attempts x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id
         AND x.contact_index=OLD.contact_index);
  ```
  - The arms at :929–936 are unchanged.
  - The door enumerated every state a seam-manual episode can be in under this read and found each arm right (its "E-19" table).
  - Newly admitted: `queued`/`no_intent` where an older refused attempt exists and the current index has none. The payload `attempt_id` is then null (:967; allowed at :1556–1557).
  - Newly refused: `awaiting_human` for that same state.
- **Organ hunks**
  - Delete `_CURRENT` and its comment (`872–879 / 896–903`). Put one true line in its place: S2 reads the attempt at the episode's current index — the one `_intent` joins and 0127's `seam_restored` branch reads (E-19; PR-125 (3)) — or none.
  - In `_RESTORABLE` (`881–891 / 905–915`) and in `_restore`'s read (`1118–1127 / 1142–1151`), replace the latest-attempt LATERAL with `_intent`'s own join: `LEFT JOIN spine.emergency_handoff_attempts a ON (a.tenant_id,a.episode_id,a.contact_index)=(h.tenant_id,h.episode_id,h.contact_index)`. Drop `" AND " + _CURRENT +`.
  - `_RESTORABLE`'s ORDER BY reads `a.lookup_observations->-1->>'kind'`.
  - The arm-3 comment (`880 / 904`) says "store-matched when the current index has an attempt".
- **Both halves ship in one commit.**
  - Organ lifted, store not amended: a failure every beat.
  - Store amended, organ not lifted: no failure, but the episode stays parked, exactly as today. That half-state is what the witnesses catch.

### E-17 — a pinned artifact identity never changes (same fix commit)

- **Store:** add one line to the refusal at M:880–884:
  ```sql
      OR (OLD.artifact_id IS NOT NULL AND a.artifact_id IS DISTINCT FROM OLD.artifact_id)
  ```
- **Organ:** inside `_BINDABLE`'s `EXISTS` (`811–816 =`), add `" AND (h.artifact_id IS NULL OR x.artifact_id=h.artifact_id)"`.
- The two clauses are the same predicate on the two sides.
  - Null-artifact episodes are unaffected.
  - A pinned episode binds only to its own head.
  - A pinned episode whose head was replaced is not bindable. It is `_INVALID` (`artifact_revoked`, M:1200–1201), so `_state` manualizes it and pass 5 pages it. That is contract 4650:67: "existing episodes remain bound to the old artifact and become manual if it loses validity".
- **Reach, by reading:**
  - In one worker's own order, a replacement ratified between beats is manualized in the next beat's pass 2a, before that beat's `chain` folds it.
  - The re-pin needs one of these: the replacement to land between organ 1 and organ 6 of one beat; a beat whose handoff organ stops before pass 2a while `chain` still folds; an out-of-band fold; or, **with two workers on one campus, one worker's `chain` folding between the other worker's organ-1 passes** (A9).
  - None of these windows is measured.

### PR-133 (2), words only (same fix commit)

- `_recover`'s comment (`1104 / 1128`), `# S5a: the known outcome and the close of its recovery, one commit.`, becomes `# TC S3: the first known outcome and the close of its recovery, one commit (PR-133 (2); door 4690 A4).`
- Its second site, P-W3's docstring sentence "`_recover`'s comment names the close S5a" (races `1be:2200 / BASE:2214`), gets a dated sentence appended rather than rewritten: "(PR-133 (2): the second 0127 amendment corrected that comment to name S3.)"

### Transactions, locks, timeouts: unchanged

- Restoration and binding are each one top-level transaction under PRE(t) (`922–926 / 946–950`) and ROWS(ep) (`929–941 / 953–965`).
- The guard re-takes only locks it already holds (M:877; M:937 → :433–438).
- `lock_timeout` is 250 ms and `statement_timeout` 2000 ms (`212–213 =`).

### Idempotence

- A second worker re-reads under ROWS, finds the phase is no longer `manual_required`, and returns None.
- A refused bind leaves the row unchanged; `_INVALID` then manualizes it.

### Failures

| Event | Outcome |
|---|---|
| Worker dies after the restoration commits | Queued; pass 4 dispatches next beat. |
| The store refuses | The episode stays manual. `eh_entry_authority` goes to `_drift`/`_state`; anything else is filed as a failure. |
| No seam | Arm 3 does not run (`1501 / 1535`). |
| Clock regressed | `"regressed"` → `_clock` → `clock_uncertain`. |
| Two workers race | Serialized on the row locks. |
| A human confirms at the same moment | Serialized on the card lock (M:1474–1484). |
| The artifact is revoked while parked | The epoch refuses (:463) → `artifact_revoked`. |
| **The seam returns on a different store identity (A4)** | The new current-index read nominates and restores it; `_intent`'s U0 check passes because there is no attempt at the current index (`1192–1194 / 1216–1218`). Contact k is then entered on the new store. |

### Written failure modes

- **FM-1.** After a refused contact, an advance and a no-seam manualization, the returning seam leaves the ladder parked.
- **FM-2.** The store admits `awaiting_human` for an index with no attempt.
- **FM-3.** A pinned episode binds to a replacement head.
- **FM-4.** The organ asks to bind what the store refuses, and fails every beat.
- **FM-5.** Restoration of an episode that has no attempt at all stops working.
- **FM-6 (B1).** "A pinned episode whose own head seals is refused, or never nominated, and strands."
- **FM-7 (A3).** A known-refused current attempt is not restored to `awaiting_human`, because a rewritten read misses an observed attempt.
- **FM-8 (A4).** The seam returns on a new store identity, and the nomination's attempt read, matching an older attempt's store, excludes the episode.

---

## §2 What the machine may not do

It never restores:
- an absorbing reason, a `recovery_pending` episode, or an episode with any accepted attempt (M:923–925);
- to `awaiting_human` at an index with no attempt (amended :929–930);
- a pending current attempt without a fresh `not_seen` in this transaction (:934–935);
- under a changed or invalid authority (:937).

It never binds a pinned episode to any artifact but its own (the new E-17 clause).

It never:
- sends in the restoration transaction;
- confirms a handoff, releases a hold, manualizes a drift, re-authorizes, or pages a subject twice (`page_one_per_subject`, `paging.py:264`);
- reads a worker clock.

It never claims that `seam_restored` is a contact, that `no_intent` is more than "no attempt at this contact index", or that a fake's acceptance is human confirmation (contract §4).

---

## §3 What a person sees

**The member.** Unchanged: the sealed 911/campus-safety deflection. Nothing about the ladder.

**The fictional desks** (`CUTC_DESK` 555-0142, `CUTC_SECOND` 555-0143; `test_governed_handoff.py:3227–3228 =`)
- After E-19, **the fake accepted contact 1's referral** (the fixed template, M:1059–1061) once a seam returned. Before, it never reached the fake.
- After E-17, a pinned episode whose authority was replaced before it bound runs no one's ladder automatically.

**The operator and the on-call human**
- There is no console screen for this (FF-6). The reads are `GET /api/console/emergency-handoffs` and `GET /api/console/cards/{card_id}/emergency-handoff` (`_episode`, `541–556 =`), and the ledger renders `redirect.handoff_progress` raw (`web/src/console/lexicon.ts:272`, `null`).
- **What happened:**
  - E-19: `seam_restored {adapter_missing, queued, no_intent}`, then a new attempt at index 1.
  - E-17: `manual_required`/`artifact_revoked`, and a page.
- **What is uncertain:** whether any human was reached. A provider acceptance is never a human confirmation.
- **Who is responsible:** the named task owner and the paged on-call human.
- **What they can do next:** acknowledge the page, claim the task, or confirm through the incumbent `POST /api/console/cards/{card_id}/handoff-confirmed` (contract :29).
- **Pages:**
  - The page sent when the seam went absent is the episode's one lifetime page (contract §4 :81).
  - It is not withdrawn when the ladder resumes, and it seals stale after 30 minutes if nobody acknowledges it.
  - **A human paged "manual required" may be acting by hand while the machine resumes.** That is true today already, at index 0 (E-W6b's case).
  - If the episode goes manual again later, no new page tells anyone (§7 F-1).

**The verifier.** Unchanged. Integrity is verified, not v1 semantics (contract §3 :59).

**The maintainer.** Unchanged.

**Words.** None new. Every code involved is an existing raw term. `SEATED_SENTENCES_2026-09-24.md` seats no handoff sentence (its only "emergency" text is the ride-back SMS prefix at :12 and :40).

---

## §4 The paths

**The three paths a maker may change** (the exact hunks are in "The cut" at the end)
1. `db/migrations/0127_governed_emergency_handoff.sql`: :880–884 and :926–927 (`=`). **Amended in place** (D-1).
2. `packages/spine/triage/handoff.py`:
   - `_BINDABLE` `811–816 =`;
   - `_CURRENT` and its comment `872–879 / 896–903`;
   - the arm-3 comment and `_RESTORABLE` `880–891 / 904–915`;
   - the `_recover` comment `1104 / 1128`;
   - `_restore`'s read `1118–1127 / 1142–1151`.
3. `packages/spine/tests/test_governed_handoff_races.py`:
   - a dated sentence appended to the section comment (`1579–1590 =`, before the closing rule at :1590);
   - a dated sentence appended to the class docstring (`1614–1620 =`);
   - the `_probe` helper, inserted after `_session_gone` (`1700–1704 =`);
   - AM2-W1 in place of E-W6 (`1885–1925 =`);
   - a dated σ sentence appended to E-W6b's docstring (`1928–1939 =`);
   - AM2-W2, AM2-W3 and AM2-W4 inserted after E-W6b (after `1950 =`, before E-W7's comment line at `1952 =`);
   - P-W3's dated note (`1be:2200–2202 / BASE:2214–2216`).
   - **Disjoint from the witness-words unit's hunks.** Measured by `git diff -U0 1be34465 0425c9f9`: they start at `-1969`, `-2006`, `-2145`, `-2213` and `-2258`. The only shared region is P-W3's docstring, which that unit already changed; this unit appends one sentence to it.

**The SMS unit.** Every organ hunk above is disjoint from the SMS unit's hunks: `@@ -832,13 +832,37 @@`, the `sweep` docstring, and the pass-1b loop.

**No sealed path.** Nothing in the list is sealed.

**The fourteen stranger-bound files.** None changes: `packages/spine/tests/__init__.py`, `db_util.py`, `local_tsa.py`, `stranger_capture.py`, `test_capability_ledger.py`, `test_journey_1_member_reports.py` through `test_journey_5_verifier_establishes.py`, `test_living_loop.py`, `test_third_party_verifier.py`, `tools/stranger.py`, `verifier/verify_libration_export.py`.

**Incumbent instruments** — none moves; the maker proves each.

| Instrument | Why it does not move |
|---|---|
| `test_migrations` | Anchors 104 and 63 (`test_migrations.py:1714–1724`) are unchanged. L6 (`_WEAKENING`, :1321–1326) meets no new spelling; 0127's entry stays two `DROP CONSTRAINT` (:142). |
| `test_archmap` / `ARCHITECTURE_MAP.md` | Only private symbols and a test module's inside change. 0127's row `7 \| 30 \| 37 \| 7 \| 0` (:1263) is unchanged. `python3 tools/archmap.py` compared with the file must be empty; **any difference is a scope return.** |
| `test_tenant_coherence`, `test_rls_probe`, `test_access_matrix`, `test_assignment_words`, `test_console_lexicon` / `DESIGN.md` §11, `test_human_act_actor`, `test_notice_templates`, `test_living_loop` | No FK, table, route, literal, word, human act, template reader or organ. |
| **`db/apply_harness.py::probe_0127_governed_handoff` (:204–294, the db-apply row)** (A8) | It inserts a manual episode and pages it; it touches neither branch. |
| `test_suite_integrity` | New method names are unique; no skip; no new class. |
| Refusal census (`grep -o "eh_refuse('[a-z_]*')" M`) | No new call. |
| `test_stranger` | Stays RED on PR-132's own cause. |

---

## §5 The witnesses

**Common ground for all of them**
- **Entry points:** real routes (`POST /api/reports` and the deflection render inside `gh.cutc_card`; ratification through `gh.cutc_ratify`) and the worker's own beat (`gh.cutc_beat`, `test_governed_handoff.py:3384 =`).
- **Artifact:** doctrine §2's "stored record read back through its own reader". That is `GET /api/console/cards/{card_id}/emergency-handoff` after `gh.handoff_login` (`149 =`), plus the fake's independent SQLite receipts (`gh.cutc_store`, `3293 =`). The published verifier is not used; the per-card verifier lane is held.
- **Finiteness:** no skip, no clock override, no trigger disablement. Every real wait polls the database clock under a bound whose breach is a failure that says so.

**The probe helper** (A6). It takes `handoff_named`'s exact shape (`test_governed_handoff.py:232–239 =`: the sqlstate and constraint name, read after `SET CONSTRAINTS ALL IMMEDIATE`), but always rolls back and returns its result, so a witness can assert it last:

```python
def _probe(self, sql, params):
    try:
        with self.conn.transaction(force_rollback=True):
            self.conn.execute('SET LOCAL ROLE spine_app')
            self.conn.execute(sql, params)
            self.conn.execute('SET CONSTRAINTS ALL IMMEDIATE')
    except psycopg.Error as exc:
        return exc.sqlstate, exc.diag.constraint_name
    return None
```

- `force_rollback` has precedent at `test_rls_probe.py:183` and `test_lifecycle.py:1130`; `SET LOCAL ROLE spine_app` at races `1635 =`.
- A probe is asserted last, so no red run ever shows its outcome at the base. **Each probe's σ log is therefore mandatory evidence** (A6).

**Runtime** (derived, not measured)
- AM2-W1 ≈ E-W6's own, so a net change of about 0 s (E-W6's wait measured 59.8–60.1 s, door 4678 recheck :231).
- AM2-W2 and AM2-W3: about 2–4 s each (no waits).
- AM2-W4: about 12 s (one lease wait; similar waits measured 9.9–10.0 s, :232).
- Total: about +16 to +20 s, all in shard 1 (`test_governed_handoff_races`, measured by `partition(discover(), 6)`). Nothing is added to shard 6.
- Shard 1 measured 904.1 s at `276fde73`. Its wall at 1be is not measured; the races module ran 47 tests in 444.8 s on door 4690's machine (PR-133).

### 1. AM2-W1 — E-19, end to end (replaces E-W6)

**Failure modes:** FM-1 and FM-8, with FM-2 via the probe.

**Name:** `test_AM2_W1_a_refused_contact_then_a_seamless_advance_resumes_at_the_current_contact_on_a_new_store`.

**Construction**
1. `gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))` (`3252 =`).
2. `_, card = gh.cutc_card(self)` (`3275 =`).
3. `self._oncall()` (races `1639 =`).
4. `path1, fake1 = gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'],))` (`3283 =`).
5. Beat with `fake1`. Assert attempts `[(0,'observed','refused')]` (`gh.cutc_attempts`, `3315 =`).
6. `gh.cutc_after_entry(self, <id>)` (`3359 =`; a real wait of about 60 s, bound 90 s).
7. Beat with `None`. Assert `('manual_required','adapter_missing',1,1)` for phase, reason, index and attempt count, and `gh.cutc_pages` equal to `[episode]`.
   **This is the half that holds before the unit: the ladder is stopped and a human is paged.**
8. `probe = self._probe("UPDATE spine.emergency_handoffs SET phase='awaiting_human',manual_reason=NULL WHERE tenant_id=%s AND episode_id=%s", …)`. Recorded, not asserted yet.
9. **`path2, fake2 = gh.cutc_fake(self)`: a second store with a fresh identity (A4).**
10. `back = gh.cutc_beat(self, fake2, …)`.

**Assertions, in order**
- **(a) FIRST:** `gh.cutc_organ(back).get('restored') == 1`. Its failure message carries the organ value, the episode and the pages.
- **(b)** The `seam_restored` facts, read as `(data, attempt_id)`, equal `[({'from_reason':'adapter_missing','restored_phase':'queued','resolution':'no_intent'}, None)]`.
- **(c)** The route read: phase `awaiting_human`, `contact_index` 1, attempts `[(0,'observed','refused','observed'), (1,'observed','accepted','observed')]`.
- **(d)** The attempts' `expected_store_uuid` values equal `[fake1.store_uuid, fake2.store_uuid]`.
- **(e)** `cutc_store(path1)` calls equal `{'refused': 1}`; `cutc_store(path2)` calls equal `{'accepted': 1}`.
- **(f)** Pages still equal `[episode]`.
- **(g) LAST:** `probe == ('23514','eh_episode_transition')`.

**Predicted reds** — every line is predicted, not run.

| Tree or σ | Hunk | First red |
|---|---|---|
| BASE | — | **(a)**: restored 0. `_CURRENT` (`886 / 910`) excludes the episode. |
| σ1 | M:926–927 reverted to `… ORDER BY contact_index DESC LIMIT 1` | (a). The organ asks `queued`; the store requires `awaiting_human`. |
| σ2 | `_restore`'s join reverted to the latest-attempt LATERAL | (a). The organ asks `awaiting_human`; the store requires `queued`. |
| **σ3** | **`_RESTORABLE`'s join alone reverted to the latest-attempt LATERAL** | **(a).** Index 0's `expected_store_uuid` is `fake1`'s, so the filter (`890 / 914`) against `fake2`'s uuid excludes the episode. *v1's sentence calling this sabotage benign is struck.* |
| σ4 (mandatory log) | M:930's `IF NEW.phase<>'queued' THEN … END IF;` removed | Only at (g). |

**Why (a) is the first red:** every step up to (a) runs the same incumbent code at base and tip, so (a) is the first observable the unit changes.

### 2. AM2-W2 — E-17, end to end

**Failure modes:** FM-3 and FM-4.

**Name:** `test_AM2_W2_an_episode_pinned_before_its_head_is_replaced_stays_bound_and_goes_manual`.

**Construction**
1. `_, card = gh.cutc_card(self)` **first**. `cutc_card` folds the whole tenant (`handoff_fold`, `175–178 =`), so a head ratified before it would seal before discovery.
2. `a = gh.cutc_ratify(self, fold=False)`: A's proof stays pending.
3. `self._oncall()`; `path, fake = gh.cutc_fake(self)`.
4. Beat with `None`. Discovery pins A as `waiting_proof` (M:791–796), and `chain` seals A in that beat. Assert `waiting_proof` and `artifact_id == a['artifact_id']`.
5. `gh.cutc_ratify(self, contacts=(gh.CUTC_SECOND,))`. This replaces A (`handoff_body`, `158–164 =`, names the head) and folds.
6. `probe = self._probe("UPDATE … SET phase='queued' WHERE tenant_id=%s AND episode_id=%s", …)`.
7. Beat with `fake`.

**Assertions, in order**
- **(a) FIRST:** the route read's `artifact_id == a['artifact_id']`.
- **(b)** `('manual_required','artifact_revoked')`.
- **(c)** Attempts `[]`.
- **(d)** `cutc_store(path) == ([], {})`.
- **(e)** No `authority_bound` among the operations.
- **(f)** Pages equal `[episode]`.
- **(g) LAST:** `probe == ('23514','eh_episode_transition')`.

**Predicted reds** — every line is predicted, not run.

| Tree or σ | First red |
|---|---|
| BASE | **(a)**: it reads B, re-pinned at M:886 and then dispatched. |
| Store clause removed (mandatory log) | Only at (g). |
| `_BINDABLE` clause removed | (b): the bind is refused, a failure is filed, and the episode stays `waiting_proof`. |
| Both removed | (a). |

### 3. AM2-W3 — FM-6, the lawful pinned binding (B1; green at birth)

**Failure mode:** FM-6.

**Name:** `test_AM2_W3_an_episode_pinned_to_a_pending_head_binds_to_that_same_head_once_it_seals`.

**Construction**
- Steps 1–4 of AM2-W2, with `self._oncall()` omitted: nothing this witness asserts reads a page.
- Then one beat with `fake`.
- **The door's step order is corrected:** `cutc_card` must come before `cutc_ratify(fold=False)`. `cutc_card` folds everything staged, and a head folded before discovery gives `queued`, not `waiting_proof` (M:795–796).

**Assertions, in order** (surface: the staged progress facts, the organ value, the route read, the fake's calls)
- **(a) FIRST — the binding's own fact:** `gh.cutc_operations(self, card).count('authority_bound') == 1`.
- **(b)** Organ `bound == 1` and `failures == []`.
- **(c)** The route read: `artifact_id == a['artifact_id']`, phase `awaiting_human`, attempts `[(0,'observed','accepted','observed')]`.
- **(d)** Store calls equal `{'accepted': 1}`.

**Green at BASE and after the build, by construction** (predicted, not run):
- the binding branch admits a pinned episode's own head (M:880–888);
- the new store clause is false when the head equals the pinned artifact;
- the new organ clause is true.

**Two mandatory σs, each on the unit's own clause, each red at (a):**
- **σ-S:** the store clause without its second conjunct, `OR (OLD.artifact_id IS NOT NULL)`. Pass 2a asks, the store refuses `eh_episode_transition`, `_isolated` files a failure (`1399–1400 / 1423–1424`), and no `authority_bound` is staged.
- **σ-O:** `_BINDABLE`'s clause without its second disjunct, `" AND (h.artifact_id IS NULL)"`. The episode is never nominated to bind; `_INVALID` is null for it, so it sits `waiting_proof`.

Both predicted, not run. By reading, no other witness reddens under either, which is the doctrine's signal test.

### 4. AM2-W4 — the refused-current arm (A3; green at birth)

**Failure mode:** FM-7.

**Name:** `test_AM2_W4_a_known_refused_current_attempt_is_restored_to_awaiting_human_on_its_pinned_cadence`.

**Construction** — D10's own, from incumbent fixtures, with no clock override and no trigger disablement:
1. `gh.cutc_ratify(self, contacts=(gh.CUTC_DESK, gh.CUTC_SECOND))`; `_, card = gh.cutc_card(self)`; `path, fake = gh.cutc_fake(self, refused=(gh.CUTC_DESK['contact_ref'],))`.
2. Method-local `from packages.spine.triage.handoff_fake import GovernedHandoffFake, Lookup`. The module convention is at races :4–5.
3. Wrap the real accept, as P-W3 does:
   ```python
   real = GovernedHandoffFake.accept
   def refused_but_unavailable(fake_self, request, *, entry):
       real(fake_self, request, entry=entry)
       return Lookup('unavailable')
   ```
   Run one beat with `fake` inside `with patch.object(GovernedHandoffFake, 'accept', refused_but_unavailable):`.
4. Assert:
   - attempt 0 is `prepared`, `actual_result_kind 'unavailable'`, provenance `accept_result`, outbox `reconcile`;
   - the episode is `('manual_required','backend_unavailable', recovery_pending True)`;
   - store calls equal `{'refused': 1}`.
5. `gh.cutc_leases_expired(self)` (`3366 =`; bound 25 s).
6. One beat with `fake`.

**Assertions, in order**
- **(a) FIRST — the arm's own fact:** the `seam_restored` facts, read as `(data, attempt_id)`, equal `[({'from_reason':'backend_unavailable','restored_phase':'awaiting_human','resolution':'refused'}, <attempt 0's id>)]`.
- **(b)** Organ `recovered 1`, `restored 1`, `failures []`.
- **(c)** The route read: `('awaiting_human', 0, recovery_pending False)`, attempts `[(0,'observed','refused','observed')]`.
- **(d)** The pinned cadence, by SQL: the episode's `next_due_at` equals attempt 0's `entry_at + interval '60 seconds'`. M:1148 sets it; restoration never resets it.
- **(e)** Store calls still equal `{'refused': 1}`: no replayed accept.

**Green at BASE and after the build** (predicted, not run). Door 4678 measured exactly this path at `276fde73`; its product bytes on these paths equal 1be's and BASE's.

**Mandatory σ** — the amended store read narrowed to unobserved attempts: `… AND x.contact_index=OLD.contact_index AND x.status<>'observed');` → RED at (a). The organ asks `awaiting_human`; the store reads none and requires `queued` (:930); the refusal is filed; no `seam_restored` is staged. Predicted, not run. The organ's read narrowed the same way reddens the same assertion; one σ per assertion is the doctrine's measure (PR-137's precedent).

**The door's alternative, not needed:** had this construction not been buildable, a probe leg on a refused current attempt (`awaiting_human` admitted, `queued` refused). It is buildable.

### 5. E-W6b — retained

- Its assertions are unchanged.
- Append a dated sentence to its docstring: "PR-138: `_CURRENT` no longer exists; the σ is `_restore` returning None directly after `_rows(cur, t, ep)` → RED at 'restored 1'." Its failure mode is FM-5.
- The σ is re-measured after commit 2.

---

## §6 Decisions for the orchestrator

Door 4699 agreed with every first recommendation below except where noted.

- **D-1. Migration: FIRST, amend 0127 in place.**
  - Precedent: 12 commits touch it, 1 `feat` and 11 `fix`.
  - It is absent from origin/main (0 commits there), and W2 is ahead with 0 behind.
  - No anchor, L6 entry or map row moves.
  - SECOND: a new migration restating the function, which L6 flags as `CREATE OR REPLACE FUNCTION`.
  - The door could not verify the precondition that no non-test database has applied 0127.
- **D-2. E-16 stays out** (FIRST).
  - It fails closed. Its only organ writer, `_recover`, takes ROWS — including the attempt row, through the join's `FOR UPDATE` (`929–941 / 953–965`) — before it checks the regression (`1084–1085 / 1108–1109`). **So contention does not reach E-16's refusal** (door A2; this corrects v1). It has no lawful witness under the brief's rules.
  - If built later: option 1 FIRST (M:1518 `ELSIF box.state='claimed' AND NEW.recovery_pending`); option 2 SECOND (it also needs a widening at :1240–1241).
  - **E-27, measured separately, not planned here.** The contention reading reaches a different writer and a different outcome. `_uncertain` (`977–982 / 1001–1006`) takes PRE only. If a human's `claim_handoff` commits an `owner_claimed` transition while `_uncertain` waits on the card lock (the guard's `moment` is taken at M:1032, before its locks at :1045–1046), the write commits a false, absorbing `clock_uncertain` with P set, and nothing is wrong with any clock. PR-138 (3) opened it as residual E-27, to be measured on the door's two-connection construction by an agent that builds nothing. This unit neither builds it nor depends on it.
- **D-3. E-W6's replacement is a checker change** (FIRST; PR-138 A7 adopted).
  - It needs a bypass door, a register entry (drafted for him in §8), a revert path and a digest line.
  - It is integrated **locally only** until FF-9.
- **D-4. E-17's cure: FIRST, the two clauses of §1** with AM2-W3's two mandatory σs. SECOND: the store binds the pinned artifact explicitly.
- **D-5. E-21 stays out** (FIRST), for its own unit.
  - It needs `sweep_pages`' stale arm to skip emergency subjects (a `paging.py` change, which re-owes the 30-minute acceptance) and an `acceptance_` method.
  - A synthetic check in `eh_context` would stop the page lane's high-need arm on a non-synthetic campus, and would refuse a human's confirmation (F-2).
- **D-6. Placement: FIRST, in the cure class,** with dated sentences appended to the section comment and class docstring (A8). SECOND: a new class at the file's end, which adds one container build (not measured).
- **D-7. The probe legs stay inside the end-to-end witnesses, asserted last,** with their σ logs mandatory (A6).
- **D-8 (new).** AM2-W2–W4 are inserted after E-W6b (`1950 =`), beside the restoration witnesses (FIRST). SECOND: at the class end (`1be:2025 / BASE:2037`).
- **D-9 (new).** PR-133 (2)'s words-only correction of `_recover`'s comment rides in commit 2, with P-W3's dated note appended in the same commit, because the note announces the change (FIRST). SECOND: leave both for a later unit. But PR-133 (2) names this unit.

---

## §7 Forks for the founder, and what he is told

**F-1. The one lifetime page.**
- **The rule:** contract §4 :81, "Dedup remains one page per subject", enforced by `page_one_per_subject` (`paging.py:264`). PR-127 recorded door 4678's A2 for him.
- **Evidence:**
  - After E-19 no episode stays parked by R5.
  - The page sent at the outage is not withdrawn when the ladder resumes, and seals stale 30 minutes later.
  - An episode made manual again later is not re-paged.
  - **A human paged "manual required" may be acting by hand while the machine resumes.** That is already true today, at index 0 (E-W6b).
- **Options:**
  - (A) keep one page;
  - (B) re-page when an episode is made manual again after a seam restoration;
  - (C) at restoration, resolve or withdraw the outage page, or keep its stale seal from firing once the ladder is live;
  - (D) re-page on any later absorbing manualization of an already-paged episode. (B) is the post-restoration slice of (D).
- **Recommendations:** FIRST (A), for now: no page behaviour moves, and the episode's read shows its state. SECOND (C): it is the only option that tells a human already acting by hand that the machine has resumed, and it needs a page fact whose word only he can seat. (B) and (D) change `page_one_per_subject` and what the on-call human is told.
- **Buildable without him:** the whole of this unit.

**F-2 (flagged ahead, for E-21's unit).** An enclosure at `eh_context` would refuse a named human's confirmation on a non-synthetic campus holding an episode (M:1474–1478 → :767).

**Told to him with E-17, not a fork (A9).** E-17's window is wider with two workers on one campus: one worker's `chain` can fold a replacement between the other worker's organ-1 passes. Not measured. It changes nothing in the cure.

**The wording he reads.** "The fake accepted contact 1's referral", never "contact 1 was reached".

---

## §8 The cut

**The unit:** one maker; an ordinary door, and a bypass door charged with three things — the bypass question, AM2-W3's and AM2-W4's green-at-birth σs, and the landing bar.
- **Built after** the SMS unit and the witness-words unit are integrated (PR-138 (4)); the witness-words unit already is, the SMS unit is not.
- **Built beside** the ride-back (PR-138 (4)).
- The plan itself goes to door 4699 before any maker is briefed.

**Done means this evidence**
- AM2-W1 and AM2-W2 red at commit 1, at (a);
- AM2-W3 and AM2-W4 green at commit 1;
- everything green at commit 2;
- σ logs for AM2-W1 σ1–σ4 (σ4 mandatory), AM2-W2's three (the store-clause one mandatory), AM2-W3 σ-S and σ-O (both mandatory), AM2-W4's σ (mandatory), and E-W6b's re-measured σ. Each σ is applied uncommitted on commit 2's tree in a scratch worktree, then reverted;
- the whole races module, the whole `test_governed_handoff` module, `test_migrations`, `test_archmap`, `test_tenant_coherence`, `test_suite_integrity`, `test_paging`, journey 1 and the living loop;
- the refusal-census diff empty and the archmap comparison empty;
- `git diff --quiet BASE HEAD --` over the fourteen bound files and the sealed set exits 0;
- numstat equal to §4's three paths;
- container and volume closure.

**After the doors.** The root runs the full oracle on the integrated tip. It stays RED on PR-132's cause until FF-9, and is reported so.

**Integrated LOCALLY ONLY.** The unit lands nowhere until the founder rules FF-9 (PR-132 (7)): TESTING_DOCTRINE §6, "No batch lands on a red oracle". No acceptance is owed: `paging.py` does not change.

**The register entry, drafted for the founder.** The hand writes nothing into `exchange/CHECKER_CHANGES.md`.

> **## N · <date> — the witness of the restoration's fail-closed restriction is replaced by the witness of its lift (PR-125 (3), PR-138; TESTING_DOCTRINE §6)**
> - **What changed:** `packages/spine/tests/test_governed_handoff_races.py`.
>   - `GovernedHandoffCutCPerformerCure.test_E_W6_a_refused_contact_then_a_seamless_advance_stays_manual` is deleted. It asserted that after a refused contact 0, an advance and a no-seam manualization at index 1, the returning seam restores nothing: `restored [0, 0, 0]`, no `seam_restored`, store `{'refused': 1}`, one page.
>   - It is replaced, on the same construction with the seam returning on a second store, by `test_AM2_W1_…`. That witness asserts `restored 1`; `seam_restored {adapter_missing, queued, no_intent}` with no attempt; contact 1 entered on the second store; stores `{'refused': 1}` and `{'accepted': 1}`; still one page. A probe adds that the store refuses `awaiting_human` at an index with no attempt.
>   - E-W6's teeth are kept where they still hold: a parking at `awaiting_human` is refused end to end (restored stays 0) and by the probe.
>   - Three further witnesses are added, and no other check is touched.
> - **Why:** E-19. The store's `seam_restored` branch reads the attempt at the episode's own index (TC S2, "current intent"), and R5's restriction, which E-W6 witnessed, is lifted in the same reviewed unit (PR-125 (3)).
> - **Commits:** <the maker branch's two shas>.
> - **The doors:** ordinary door <id>: <verdict>. Bypass door <id>, charged with "enumerate every check before and after; does any weaken, skip or acquire a bypass?", with AM2-W3's and AM2-W4's σs, and with the landing bar: <verdict>.
> - **Revert:** `git revert` of the fix commit, then the test commit, newest first. This restores `_CURRENT`, the latest-attempt read and E-W6 together; a lone revert of either commit leaves a red witness.
> - **Landing:** integrated locally only; lands after the founder rules FF-9 (PR-132).
> - **Digest:** <date>.

---

## §9 What I could not establish

- **Nothing ran.** Every first red, every green at birth and every σ outcome in §5 is predicted, not run. That includes the two-store derivation of σ3.
- **AM2-W4's construction** rests on D10's run at `276fde73` and on reading that the paths are unchanged at 1be and BASE.
- **Runtimes:** derived. Shard 1's wall at 1be is not measured.
- **E-17's windows:** neither the single-worker window nor the two-worker window is measured.
- **The executor fact** that a BEFORE ROW trigger runs after its row is locked: the door's knowledge, not measured.
- **Whether any non-test database has applied 0127:** unknown.
- **The SMS unit's final integration sha:** unknown. Its bytes may still move at its door; the maker re-greps on BASE.

---

## What changed since v1

- **B1** → §1 adds FM-6; §5 adds AM2-W3, green at birth, with σ-S and σ-O each red at `authority_bound`; §8 lists both σ logs as mandatory. The door's step order is corrected: `cutc_card` comes before `cutc_ratify(fold=False)`.
- **A1** → §0 and §4 give every anchor in two columns. The SMS unit's growth is +24, not +22; `_CURRENT`, `_RESTORABLE` and `_restore` land at :903, :905 and :1135 on BASE.
- **A2** → §6 D-2 corrected: contention does not reach E-16's refusal. E-27 is named in one paragraph as measured separately, not planned.
- **A3** → §5 AM2-W4, on D10's construction, green at birth, its σ the store read narrowed to unobserved attempts. §0 explains the accept that commits a refusal and returns unavailable.
- **A4** → §5 AM2-W1: the seam returns on a second fake store with a fresh identity. Every σ's red is re-derived; σ3 now reds at (a); v1's "benign" sentence is struck.
- **A5** → §7 F-1 gains options (C) and (D) and the sentence about a human acting by hand while the machine resumes. §3 now says "the fake accepted contact 1's referral".
- **A6** → §5's `_probe` cites `handoff_named` (`test_governed_handoff.py:232–239`) as its exact-shape precedent, and each probe's σ log is mandatory.
- **A7** → §6 D-3 and §8: a checker change, integrated locally only until FF-9; the register entry drafted for him.
- **A8** → §4 names `db/apply_harness.py::probe_0127_governed_handoff` (not moved). The section comment, class docstring and E-W6b get appended dated sentences; history is not rewritten.
- **A9** → §1 and §7: E-17's window is wider with two workers on one campus.
- **Not a door finding:** PR-133 (2)'s words-only correction of `_recover`'s S5a comment is added to commit 2, with P-W3's dated note beside it (D-9).

---

## The cut: what the maker commits, and the only paths it may change

**Commit 1 — tests.** Path 3 only. At BASE: AM2-W1 and AM2-W2 red first; AM2-W3 and AM2-W4 green at birth (all predicted, not run).
- In `packages/spine/tests/test_governed_handoff_races.py`:
  - the dated sentence appended to the section comment (`1579–1590 =`);
  - the dated sentence appended to the class docstring (`1614–1620 =`);
  - `_probe` inserted after `1704 =`;
  - E-W6 (`1885–1925 =`) replaced by AM2-W1;
  - the dated σ sentence appended to E-W6b's docstring (`1928–1939 =`);
  - AM2-W2, AM2-W3 and AM2-W4 inserted after `1950 =`.
- Red logs for AM2-W1 and AM2-W2 at (a); green logs for AM2-W3 and AM2-W4.

**Commit 2 — the fix.**
- `db/migrations/0127_governed_emergency_handoff.sql`:
  - one line added to the refusal at :880–884: `OR (OLD.artifact_id IS NOT NULL AND a.artifact_id IS DISTINCT FROM OLD.artifact_id)`;
  - :926–927 becomes `… AND x.episode_id=NEW.episode_id AND x.contact_index=OLD.contact_index);`.
- `packages/spine/triage/handoff.py`:
  - `_BINDABLE` gains `" AND (h.artifact_id IS NULL OR x.artifact_id=h.artifact_id)"` (`811–816 =`);
  - `_CURRENT` and its comment are replaced by one true comment line (`872–879 / 896–903`);
  - `_RESTORABLE`'s LATERAL becomes `_intent`'s current-index join, without `_CURRENT` (`880–891 / 904–915`);
  - the `_recover` comment names TC S3 (`1104 / 1128`);
  - `_restore`'s LATERAL becomes the same join, without `_CURRENT` (`1118–1127 / 1142–1151`).
- `packages/spine/tests/test_governed_handoff_races.py`: P-W3's dated note (`1be:2200–2202 / BASE:2214–2216`).
- Everything green. The σ logs of §8 are taken on this tree.

**No other path may change.** If `ARCHITECTURE_MAP.md` differs after `python3 tools/archmap.py`, that is a scope return, not a fourth path.

---

## THE INTERFACE THE WITNESSES FIX

The witnesses depend only on names that already exist. The build must meet them unchanged:
- `sweep`'s report keys `restored`, `recovered`, `bound` and `failures` (`handoff.py 1489–1492 / 1521–…`).
- The progress operations `seam_restored` and `authority_bound`; `seam_restored`'s data keys and values (M:938, :1582, :1603–1605); and **a null payload `attempt_id` for a `no_intent` restoration where an older attempt exists** — the one behaviour the witnesses newly fix (AM2-W1 (b)).
- Every refusal the probes and σs read is `('23514','eh_episode_transition')` (`eh_refuse`, M:253–254). The build adds no new refusal name.
- The route `GET /api/console/cards/{card_id}/emergency-handoff` and its episode fields `phase`, `manual_reason`, `contact_index`, `artifact_id`, `recovery_pending`, and `attempts[].{contact_index,status,outcome,outbox_state}` (`541–556 =`).
- `GovernedHandoffFake.accept` and `Lookup` (`handoff_fake.py:40–44`, `:305`), and the `gh.cutc_*` and `gh.handoff_*` helpers (`test_governed_handoff.py:149–239`, `3232–3386 =`).
- **No witness imports an organ-private name** (`_CURRENT`, `_RESTORABLE`, `_BINDABLE`, `_restore`). The σ descriptions name code locations only, and the build may shape those freely.
