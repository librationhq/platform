# RA1 cached-main composition and authority review

## 1. Verdict and scope

**COMPLETE for B’s cached-main composition and authority partition. PR291’s bounded premise is supported.**

The comparison identifies:

- Five existing code paths whose complete base blobs equal cached main, so their authored deltas have no intervening cached-main textual conflict.
- Three genuinely absent new paths.
- One generated-map composition conflict.
- An old dependency described as unavailable that is already present in cached main.
- Assigned follow-on obligations that the counts-only observer does not complete.

This is **source-only review**. It does not accept RA1’s product, ordinary door, current runtime results, generated map, migration allocation, landing or activation. D owns the separate detailed source/witness review.

Requested model: **GPT-6.1 Sol High**. No served-model telemetry was available; the request is not evidence of the served model.

Review clocks:

| Boundary | UTC |
|---|---|
| Opening clock | 2026-10-02 18:39:13 |
| Closing clock | 2026-10-02 18:51:28 |

The review was read-only, T2 because the unit concerns person-derived audience data. Root’s preservation of this report is an ordinary T0 record action.

## 2. Fixed basis and proof method

Aliases retain the exact locations supplied in the controlling brief:

- **C:** controlling continuation checkout.
- **P:** `C/exchange/session-prepared-2026-09-25`.
- **E:** parked product checkout.

Authenticated controlling brief:

`P/briefs/CODEX-RA1-SOURCE-AND-COMPOSITION-REVIEW-2026-10-03.md`

- 9,636 bytes
- SHA256 `8af15862ac9f7d3dc0a082dd81e486c97a4f124e24e7e745ade0a0c26608a247`

Fixed Git identities:

| Role | Commit |
|---|---|
| Cached `origin/main` | `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b` |
| r17 base | `d3c31be4c45adb9e415cb00cef0437f7988480dd` |
| Independent RA1 witness | `c4d5334049d494272eccb7bae709cf3d25056b1f` |
| RA1 builder | `767a9d419ae8dfb4b1f623baa3d1c6da863add77` |
| Supplied record checkpoint | `00949ceda2fe124d3bc9e83edd25defcea6bbbb0` |

`rev-parse origin/main` independently matched the fixed cached-main identity. This is a local identity check, not remote freshness.

Read-only Git operations used explicit containment settings:

```text
PATH=/usr/bin:/bin
LC_ALL=C
GIT_CONFIG_NOSYSTEM=1
GIT_CONFIG_GLOBAL=/dev/null
GIT_NO_LAZY_FETCH=1
GIT_ALLOW_PROTOCOL=''
GIT_NO_REPLACE_OBJECTS=1
GIT_OPTIONAL_LOCKS=0
GIT_TERMINAL_PROMPT=0
/usr/bin/git -c protocol.allow=never -C C ...
```

Proof types were:

1. `diff --name-only BASE TIP`: exact nine-path delta membership.
2. `show BASE:path`, `show TIP:path`, `show origin/main:path`: raw-byte lengths and SHA256 identities.
3. Complete localized textual diffs for the six existing delta files.
4. Complete base-to-main localized map diff.
5. Successful `ls-tree` reads of the applicable parent trees: actual new-path absence.
6. Witness-to-builder path comparison: unchanged witness bytes.
7. Inert text/AST inspection of admitted declarations: dependency existence and signatures.

No product module was imported or executed. No patch was applied; no index, worktree or Git state was changed.

## 3. Exact nine-path composition

All SHA256 values below describe full raw file bytes.

| Path | RA1 builder bytes / SHA256 | Cached-main bytes / SHA256 | Composition finding |
|---|---|---|---|
| `ARCHITECTURE_MAP.md` | 91,325 / `152bd9d8120b4eb7d08018a8c7828729c363722ab8f82f1bf76a527165c4e7f1` | 90,966 / `b5fa513a56a5664f23b483c8fcafa6300130ff7536cae8682656feca0e3a92b0` | Both branches changed generated inventory. Requires composition and regeneration on the eventual qualified tree. |
| `db/migrations/0129_the_living_audience_is_compared.sql` | 3,331 / `2e48d63ef33dc031d3a3c8eaeb0553d98ff4e47dddf8e3fc237f63ca78272254` | Absent | New file; cached absence does not allocate its final migration number. |
| `packages/spine/criteria/people.py` | 69,579 / `f026b4424a87c7eb7ed4e4bebc135ce84646dcb91d2b12572835ef6e09b72322` | 68,081 / `2e243784c103a2cf73da08e6c7a6bdd15a6a7ac320c4cf8adaee13938a461808` | Cached main equals complete r17 base. Authored delta is textually reusable, coupled to the schema and producer changes. |
| `packages/spine/notify/audience_delta.py` | 34,216 / `466b7b6359dca9aa03ac8e3dd42850aa32aa980ef30a559efaffa90c5d98531d` | 33,828 / `1e1b96d009bede2e51541c91f0ff1f5d39ec3018487113e0d300fd348de06172` | Cached main equals complete base. Dated source qualification; existing evaluator math is unchanged. |
| `packages/spine/notify/draft.py` | 17,717 / `f4c08f430ae8c5e67eecc0cbf8e850f756bf9328e7b4eb9bb9d1e1f2173f478f` | 17,207 / `1414913a3e0b7c754ca476a5be6f4fc038cd8358fee0d4567b6cbd2a04ea4ff1` | Cached main equals complete base. Shared assessment window and persisted seeds must compose together. |
| `packages/spine/notify/living_audience.py` | 12,712 / `fa6d200e4637b7b9dbb2ae4d7e197180e30f1b778f8678bd4442d3a1594ca269` | Absent | New observer source; correctness and acceptance remain D/door duties. |
| `packages/spine/notify/living_candidate.py` | 24,249 / `c471016bb363f0eb10f81c6aaf4124fc813d181dab554446a86f9bf82a1df808` | 23,664 / `9395fdc8c099a2c2b6cf30c1c26c6f6f0a6e5efd77c32f04caac32b52bd38659` | Cached main equals complete base. Delta is explanatory documentation; candidate logic is unchanged. |
| `packages/spine/tests/test_living_audience.py` | 32,359 / `8fc2fbf599cd59aa4afc9157588fd4e3476ed24d7896f72c6eaa6dc8f3088ed1` | Absent | New independent witness file; unchanged between witness and builder tips. No new execution occurred here. |
| `packages/spine/worker.py` | 143,939 / `ec29eafb052ceb15253cb1c706d7547fdbce0e73d6042b68cd3008278b4a2dad` | 142,549 / `8402f79f3c37fbe1f4123717f9700fdabded45e60ce74220da62321376190d3d` | Cached main equals complete base. Observer integration is textually reusable; future shared-worker composition remains explicit. |

The map’s r17 base was:

- 90,919 bytes
- SHA256 `3518dd80f7cd4f2ba424fbcf8dc043f4fc499af262ff2b187c8feb17268746ee`

For the other five existing code paths, the cached-main hashes in the table are also their exact r17-base hashes.

### 3.1 Genuine new-path absence

Successful cached-main parent-tree reads showed:

- `db/migrations/` contains no `0129_the_living_audience_is_compared.sql`.
- `packages/spine/notify/` contains no `living_audience.py`.
- `packages/spine/tests/` contains no `test_living_audience.py`.

These findings are authenticated local tree absence. They do not rely on treating an unavailable object or generic `git show` failure as absence.

### 3.2 Generated-map conflict

The RA1 map adds its module, test and migration entry. Its test inventory changes from **162 files / 153 glob matches** to **163 / 154**.

Cached main independently adds `test_your_number_never_reaches_the_mind.py` and already reports **163 / 154**. The RA1 map does not contain that main-only test.

Consequences:

- Replacing cached main with the RA1 map would lose a main entry.
- A textual merge retaining both test names can still retain the identical `163 / 154` count lines and therefore remain semantically stale.
- For this exact cached union alone, adding both distinct test files would imply `164 / 155`; that is arithmetic over the compared inputs, **not a generated or verified final inventory**.
- The eventual map must be generated and checked against the actual qualified composed tree. No generator, held proof source or map runtime was accessed in this review.

### 3.3 Migration allocation

The RA1 migration adds:

- `spine.impact_snapshots.seeds text[]`
- `spine.notices.living_delta_digest bytea`

Its comments preserve the person-derived digest’s limitations, including the unkeyed/enumerable ceiling and the absence of a shred clock. It creates no new table, trigger, grant, RLS policy or literal fixture population.

The historical builder brief explicitly says OV1 also holds `0129` on its branch. Cached main currently ending at `0128` therefore does **not** establish a free integration allocation.

The integration maker must qualify the actual queue/base and make one coherent migration-number adjustment if required: filename, recorded SQL version and references/map. This review selects no replacement number.

## 4. Concrete dependency and composition corrections

### 4.1 `open_task` is already available

The old plan’s claim that RA1 must wait for r17 to land before `escalation.open_task` exists is stale against this cache.

`origin/main:packages/spine/escalation.py`:

- 23,512 bytes
- SHA256 `deffe6a2c62df9ef27954cd5e8eb9bb84cb129929ed48093bac65c4001404962`
- `open_task`, lines 314–342
- Signature: `cur, *, tenant_id: str, card_id: str, kind: str`

Its complete base and cached-main blobs are identical. This dependency exists locally; that does not establish that its use is correct or runtime-qualified.

Other admitted declaration checks:

| Cached-main dependency | Bytes / SHA256 | Declaration |
|---|---|---|
| `packages/spine/notify/locking.py` | 1,901 / `47a1788d72d95f03f6d11b0c8384c834009e17f76dfe0aaf3c9dd1698aa42133` | `lock_notice_parent`, lines 17–43 |
| `packages/spine/notify/send.py` | 100,466 / `02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec` | `_signed_audience`, lines 413–488 |
| `packages/spine/notify/living_candidate.py` | Identity in §3 | `CandidateUnavailable`, lines 27–32; `acquire_candidate`, lines 433–518 |

These are existence/interface findings, not transitive correctness or execution evidence.

### 4.2 The source delta is a coupled unit

The meaningful integration boundaries are:

- `people.py` adds optional assessment seeds, validates them and persists them.
- `draft.py` supplies those seeds and shares `IMPACT_WINDOW` with the later comparison.
- The migration seats the new columns.
- `living_audience.py` consumes the signed/current audience comparison.
- `worker.py` supplies the standing observer call and its result handling.

These pieces must not be carried as mismatched API/schema fragments.

Useful exact builder locations include:

- `people.py`: seed validation 1025–1035; snapshot insert 1239–1251.
- `draft.py`: seed-bearing assessment call 281–290.
- `worker.py`: new import 273; `last_inch` call 1789; `_sweep` 1862; observer call 1885.

The observer is attempted before the existing sweep work under its own exception handling. That source arrangement alone does not prove error isolation, race behavior or truthful runtime accounting; those remain D’s concrete review and the later ordinary witnesses.

### 4.3 AU2/current-audience semantics remain a real dependency

R204 and PR199 govern current audience computation:

- Certain audience is sent at signing.
- Doubt margin parks a clock and pages a human.
- High-need margin joins the certain audience.
- Decline requires the selected human judgment route and notice-bound reason.
- Stale or unobserved departures cannot silently narrow protection.

RA1’s first signed assessment and later comparison must use compatible selected semantics. A changed AU2 first look cannot be combined with a stale later look merely because the source files apply cleanly.

## 5. Authority and exact register reconciliation

### 5.1 Current sources

Authenticated current records:

| Source | Bytes | SHA256 |
|---|---:|---|
| `C/exchange/RULINGS_2026-09-30.md` | 189,381 | `d166ef12aead954e13e977318f7f67b63bf74a920291e91ad8a64ca9aa0d1986` |
| `C/exchange/SETTLEMENT-2026-10-01.md` | 35,207 | `ad682ef82e4c0f3d21e317887605ef679f86b9aacb404f6627593b854507eecc` |
| `C/exchange/PRESUMED_RULINGS.md` | 780,241 | `39c9d9ba75cc959189a4f34eb184ddd8c698d129c596b2c2bc5d834cb9f8abad` |
| `C/exchange/SETTLEMENT-REGISTER-2026-10-01.md` | 102,982 | `20b7dc20dfbcb22e072cd970d82f4b6ad8c673bfd53cae3eab98d3ebaf1e7a61` |

The register is a generated historical snapshot. Settlement VIII, lines 214–231, supplies the disposition mechanism. Old `NO OWNER` or fork cells preserve provenance; current assignments and selections resolve them without rewriting history.

The RA1 register range is **585–608: 24 rows**. There are 16 D rows and eight F rows because F2 is split into F2a and F2b. This review covers all 24.

### 5.2 Complete finite row disposition

| Original rows / keys | Current disposition, owner and trigger |
|---|---|
| 585–591: D1–D7; 593: D9; 595: D11; 598: D14; 600: D16 | RA1’s core source, comparison, seed, witness and bounded-lock obligations remain ordinary RA1 engineering. Builder existence does not close its ordinary door. D16’s historical lock setting remains provisional; no new limit is selected here. |
| 592: D8 | Per-beat work and scale/backlog behavior remain RA1 engineering duties. A prototype workload does not become a production floor or maximum. |
| 594: D10 | RA1 U-S operator explanation remains owed. R201 governs the unseated person-facing surface: fictional DRAFT use, truthful cause, words/design gates and refusal before real seating. The nine-path observer does not supply that surface. |
| 596: D12 | Logging and purpose-bound people access are assigned through LG1/AV1. PR205 permits the selected answering-human view with sealed access evidence; it does not permit an unlogged permanent list or arbitrary export. Activation/enclosure duties remain. |
| 597: D13 | AU2/current-audience coupling is governed by R204 and PR199. R179’s old “wait for all AU2 design witnesses” formulation yields to the later selected route. This does not remove actual audience-computation and witness dependencies. |
| 599: D15 | PR210 assigns RET1/RX2 retention/erasure work and requires the RA1 digest key before any real campus. The unkeyed fictional implementation’s limitation remains explicit. No real retention schedule is inferred. |
| 601: F1 | People-added/dropped visibility is selected under PR205: answering human, purpose-bound access, each view sealed through AV1, no permanent person-identifier export without the required authority. The earlier “No preference” hand interpretation is not a contrary founder selection. |
| 602: F2a | R175 settles record-only handling in this bounded observer cut. AR1 remains the assigned P1 addition-ride capability after RA1/AU2c. Recording an addition does not complete its ride or declared rider. |
| 603: F2b | RA2 is the assigned P1 removal/operator queue. Current canon and PR199 prohibit automatic or unobserved narrowing. The old ownership hole is resolved; the removal capability still needs implementation and witnesses. |
| 604: F3 | The ledger’s caller wording requires an ordinary dated correction by its owner. The observer is not a `reassess_notice` caller. Correcting words does not admit E* membership or establish a measured floor. |
| 605: F4 | U-S wording is governed by R201/WS1 and the actual operator/design door. A machine reason or historical prose is not evidence of seated person-facing words. |
| 606: F5 | The inherited night-page treatment was a reversible technical hand choice after “No preference.” It is not blanket founder adoption. Actual paging behavior and appropriate controls remain ordinary engineering review. |
| 607: F6 | FB1 owns the P1 pre-flight fence/reassessment obligation. A notice-active observer does not cover an approved notice that has not yet entered flight. No reopened founder fork is needed for this missing implementation. |
| 608: F7 | R178 settles the strict guard: per direction, `d * 100 > 5 * n` or `d > 25`; `n` is approved membership, and an addition when `n = 0` parks. The old undecided cell is historical. |

Supporting authority anchors:

- R164: `RULINGS`, 315–324 — fresh own-unit plan/door/red witness/build against today’s main; prior design is prior art, refused files are not replayed.
- R175 and “No preference” responses: 384–390.
- R178/R179: 400–402; R179 subsequently qualified by R204.
- R201: 468.
- R204: 476.
- R225/R226: 654–711 — prospective case/addition continuity, role-end and current-owner conditions; no existing grant implementation or held/activation release.
- Settlement III: 61–62, 67, 73, 75–78 — PR193/194/199/205/207/208/210.
- Settlement V: 122–124, 145–146, 158, 167, 172 — ceremony, migration lane, assigned follow-ons and blocked-slot handling.

Related historical rows 146–147, 930 and 1161 remain consistent with RA1 ownership, activation distinctions and ordinary-door debt. They add no new question or denominator.

### 5.3 The full promise remains broader than the observer

Cached canon was checked at:

`origin/main:ARCHITECTURE.md`

- 159,670 bytes
- SHA256 `d98e75456dc76f826bd062edeae056b62b0e46d9d655c27d09479fd72073b2de`

Applicable clauses:

| Lines | Protection retained |
|---|---|
| 418–435 | Doubt/current-data handling; day-old departures do not silently narrow; operator action carries a reason. |
| 437–449 | Active-notice recomputation and standing cadence; additions ride; removals queue for operator ratification; magnitude guard; degraded/freshness anomalies freeze removals; calendar-aware obligation. |
| 642–660 | Provenance, case and addition-policy token distinction, addition dispatch evidence, outside-policy parking and the bounded v1 envelope. |
| 729–737 | Purpose-bound full views in the selected context, each full-view access recorded, and no export of the full list. |

The nine-path counts observer does not complete AR1, RA2, FB1, U-S, AV1/LG1, keyed digest/erasure or the complete calendar/freshness protection. These are assigned capabilities and later triggers, not reasons to erase the observer’s useful bounded cut.

The current ledger is:

`origin/main:exchange/CAPABILITY_LEDGER.md`

- 125,260 bytes
- SHA256 `e8deb960ce026f768eba6a7a57675486cac864728947890a5c9f77dfe07bac9a`

Line 194 still describes G-A14-a as a caller for `reassess_notice`, with **UNMEASURED / RED**. The proposed observer is a different mechanism. Its eventual dated ledger correction must distinguish implemented mechanism, ordinary witness evidence, admitted E* and measured floor. This review promotes none of those states.

## 6. PR291 challenge

PR291, `PRESUMED_RULINGS.md:2895–2901`, is supported **within its stated scope**:

- The nine-path local delta exists.
- B’s cached-main composition review is disjoint from D’s detailed source/witness review.
- This work is useful while Q36/Q37 remain unanswered: it finds a map collision, establishes genuine local path absence and removes a stale dependency claim.
- It authorizes no execution, actual composition, migration allocation, fresh-main assertion or status promotion.
- Counts-only RA1 remains distinct from PR194/199/205/210 follow-on obligations.
- Silence on Q36/Q37 remains no permission.

No new founder decision is exposed by this partition. The missing work is ordinary engineering, integration qualification, witness/door evidence or an already named activation/seating duty.

## 7. Exact next-step order

1. **Preserve B’s report and obtain D’s complete source/witness verdict.** Resolve its concrete findings with the responsible maker and independent controls. B does not supply or replace that verdict.
2. **Qualify the integration base and permissions.** Q36/Q37 and specific runtime/held boundaries remain separate. This report establishes cached compatibility only.
3. **Compose the coupled RA1 delta through the actual integration lane.** Allocate the migration number from that qualified queue, preserve the independent witness bytes, compose shared worker/API/schema changes, and regenerate/check the map when the exact applicable step is authorized.
4. **Freeze the resulting candidate and perform the ordinary ceremony.** Bind seven witness cases, the actual sabotage accounting and E* list to that candidate. Complete the applicable normal gates, instrument/bound checks, real-clock and stranger-clone duties, and two independent checker requirements. Historical builder results do not substitute for this evidence.
5. **Record the truthful mechanism and state.** Correct stale caller words through the ledger owner; retain unmeasured floors and incomplete E* admission until supported.
6. **Keep follow-on and pre-real-use work visible.** AR1, RA2, FB1, U-S, AV1/LG1, RET1/RX2 and current AU2 semantics retain their assigned scopes. Real-campus keying, lawful activation and seating are not granted by RA1 source completion.

The migration-bearing unit receives no exemption from Settlement V’s lane-S rule merely because an older ordered list also names it in lane M. The actual slot/order must be qualified at integration; no slot is allocated here.

## 8. Historical evidence and limits

The following complete admitted records were authenticated and read, with prohibited incidental output withheld or redacted:

| P-relative record | Bytes | SHA256 |
|---|---:|---|
| `briefs/r17-RA1-living-audience-BUILDER-4804.md` | 6,228 | `29d0f23e20b07d65e5680defbec889ddb39504713f7d7d2c09f87ae5822b1dca` |
| `briefs/r17-RA1-living-audience-WITNESS-MAKER-4796.md` | 3,914 | `6597754d955113916890cde6ae820d92eb26a7e4f6303b04aa5c46e7be67d632` |
| `investigations/ra1-living-audience-PLAN-INV-4763/PLAN-ERRATA-1.md` | 53,843 | `7e83938cbc3ed4aea709104d22730e9d42db7792a19737e0feea234502857da9` |
| `doors/ra1-living-audience-PLAN-DOOR-4774/ERRATA-1-RECHECK-REPORT.md` | 12,214 | `f3fc5dabfd00e0eee3799f166f12c7ee89bcd1b128464de23b0eb50adbf56a60` |
| `makers/ra1-living-audience-WITNESS-MAKER-4796/REPORT.md` | 18,259 | `dec15f2a33366e83434e53bda06b2363fcb862a558dde0f028ea878f343e8b9d` |
| `makers/ra1-living-audience-BUILDER-4804/REPORT.md` | 28,585 | `6ace55808ff79abdfc3dd469dd1fd71b59930a8a25dfe8069c7c722ffe08513a` |

The historical builder reports seven passing witnesses, 16 sabotages, broader module runs and a final map check. Those are source-bound historical claims. Its full oracle and web suite were not run. Its separate apply-harness/container arrangement is not permission to substitute a runner now.

Reported whole-test overlaps do not establish complete E* membership or S2 independence. Historical race repetition and an unprinted wait-age observation do not establish current floor compliance. No private logs or prototypes were opened to strengthen those claims.

One truncated builder display span was recovered within its admitted bounds. Delivered displays were sanitized and therefore are not complete raw display receipts; raw identities above bind the complete files.

A procedural output deviation occurred when an admitted public ruling excerpt displayed reply-correlation metadata because the whole-line filter was omitted. The identifier is omitted here. No private/held source or secret value was accessed, and no guard refusal occurred. Root has recorded the deviation. It is not provenance evidence or a product finding.

## 9. Closure

**B’s nine-path cached composition and all 24 named RA1 register-row reconciliation are complete.**

No source was changed, no runtime was performed, no migration number was allocated, no map was generated and no acceptance state was promoted. D’s separate review and the later qualified integration/ordinary ceremony remain explicit.

**STOP — returned for root preservation and separate review.**