# RA1 two-defect cure plan — frozen recommendation

**Ready for independent plan review; no authoring or execution is authorized by this report.** This is T2, person-data and decision adjacent. I investigated the design and authored neither product nor witnesses. Requested model/effort is GPT-6.1 Sol High; served-model telemetry is unavailable.

## 1. F1: put both withdrawal observations in the candidate’s owned snapshot

The accepted defect is concrete: `_observe` reads B through `_signed_audience` before `acquire_candidate` establishes C’s repeatable-read snapshot. A declaration-only revocation between those reads can manufacture a departure.

### Exact correction

Change only the relevant observer/candidate interfaces:

- `living_candidate.acquire_candidate` gains optional keyword `approved_baseline_reader=None`.
- Preserve its exclusive idle-autocommit connection requirement, owned read-only repeatable-read transaction, cleanup, quarantine and restored-default checks. **Do not wrap acquisition in an outer transaction.**
- After `_context` and its anti-locating check, invoke a supplied reader as `reader(cur, context=context)`, before expansion and membership acquisition.
- The observer passes a partial of `_read_approved_baseline`, binding its preflight approval ID, signed-snapshot ID, recorded seeds and expected criteria label.
- That reader uses the same cursor to fetch the **original context-pinned snapshot’s** traces, seeds and criteria. It rejects missing or mismatched bindings, then calls the real module-level `living_audience._signed_audience`.
- Preserve the approved-count belt. Validate `members ⊆ signed` and `withdrawn = signed − members`; return sorted immutable sequences.

With a reader supplied, the opaque candidate gains:

```text
approved_baseline:
  approval_id
  signed_snapshot_id
  signed
  members
  withdrawn
```

Without a reader, the existing candidate result shape stays unchanged. Baseline failures become fixed candidate-unavailable codes; exception text and person references do not enter beat output.

The observer computes its delta from `approved_baseline.members` and the candidate’s people. It removes the earlier separate membership read.

### Compatibility and record boundary

Keep both existing seams:

- `living_audience._signed_audience`: B’s regression wrapper still reaches the real baseline read before committing a separate declaration withdrawal.
- `living_audience.acquire_candidate`: existing W4 still pauses after real acquisition.

Both B and C then see one snapshot. A withdrawal committed after that snapshot is observed on the next beat. Genuine institutional departures remain detectable because the signed baseline retains original institutional reasons while C applies the current mirror.

Before recording, retain the short transaction, 250 ms lock timeout and **card-before-notice** locking. Recheck tenant enclosure, `assert_active_card`, notice/card/slot identity, ordinary lineage, active notice, approval ID and its signed-snapshot binding. A moved context refuses without digest, task or staging writes.

This establishes coherence, **not currentness at return or at commit**. It introduces no send, applied removal, person-bearing log or lasting audience cache.

## 2. F2: persist whether this identity already required a park

Keep the existing digest bytes:

```text
sha256(JSON([approval_id, sorted_added, sorted_dropped]))
```

Add nullable operational column:

```text
notices.living_delta_parked BOOLEAN
```

No new staging-ID column is needed. Write the digest and handled-park bit atomically in the existing locked record transaction, alongside the task and counts-only staging row.

The bit means **this last recorded identity has already required a park**. Human resolution does not clear it.

### Locked transition table

| Stored state versus observed identity | Action |
|---|---|
| No digest; empty delta | Unchanged; no write |
| Different digest | Record current disposition; store new digest and bit |
| Same digest; bit `false`; still within guard | Unchanged |
| Same digest; bit `false`; now exceeds guard | Record exactly one parked upgrade; set bit `true`; call existing `open_task` |
| Same digest; bit `true` | Unchanged, including after human resolution |
| Same non-null digest; bit `NULL` | Explicit legacy unknown; no write, seal or task |
| Bit non-null but digest null | Invalid operational state; refuse visibly |

Preserve each direction’s strict guard against `|B|`, including the zero case, and reuse the existing row-6 numbers.

This permits B20/C21’s within-guard addition to upgrade once when a declaration withdrawal produces B19/C20 with the same delta. Subsequent withdrawals cannot reopen that already handled identity merely by changing the denominator. Under two concurrent workers, the second locked reader sees the first worker’s `true` bit and suppresses duplication.

A different identity remains a new observation. Existing `open_task` prevents a second simultaneously open task of that kind; the observer does not close or resolve tasks.

## 3. Legacy compatibility: executable refusal, without invented history

**Do not default a non-null old digest’s new bit to either value.**

An old digest does not identify its staging row or commit to classification. Equal counts cannot establish identity correspondence. Selecting the newest sealed event is also insufficient:

- `fold_staging` inserts an event and marks the original staging row folded atomically.
- Its quarantine path marks a row folded **without** inserting that event.
- Fold order uses transaction time and sequence; it is not a guaranteed last-digest-write ordering.

Retained original staging rows—including folded rows—can supply a classification. Same-notice producer insertion order benefits from the notice lock. However, the admitted artifacts give the program **no completeness certificate proving that a newer producer row was not pruned**. An older retained or sealed row must not silently become the last decision.

Therefore the recommended implementation is:

- **Changed identity:** proceed normally and establish the new atomic digest/bit pair.
- **Equal old digest with null bit:** return fixed unobservable code `legacy_digest_state_unavailable`; retain the row and history untouched.
- Never fall back to counts, task openness, current classification or an older sealed event.

The blocked equal-identity rows retain a finite ordinary recovery obligation: root assigns a separate maker/checker to establish that row’s actual last handled disposition from retained producer provenance before any metadata correction. If that correspondence remains unprovable, the unknown remains visible. This plan neither completes that recovery nor manufactures a human answer. Ordinary beats retain their retry duty without pretending a retry supplies missing provenance.

## 4. Independent controls and subsequent ceremony

B’s independent behavioral specification should preserve all seven existing witnesses unchanged and add the bounded controls it has identified:

- Real post-B declaration revocation at baselines 4 and 20.
- Genuine institutional departures.
- Within-guard addition followed by the 20→19 denominator crossing.
- Concurrent identical upgrades: one new parked record and at most one open task.
- Further withdrawals while open and after real human resolution: no reopening.
- Legacy changed-identity establishment and equal-identity unknown refusal, without rewritten history or inferred backfill.

These are requirements for separate witness authoring and later red-first execution, **not witnessed results here**.

The eventual composed candidate needs its ordinary migration amendment, assigned migration number and regenerated map on the actual composition. Historical provisional 0129 is not an allocation. Keep the old digest’s privacy limitation explicit; PR210’s key-before-real-campus obligation remains.

Settlement V’s plan door, independent witnesses, separate product maker, sabotage coverage, applicable bypass/design doors, two non-builder landing checkers, landing door and green CI remain owed. RA1 does not complete AU2, AR1’s addition ride, RA2’s removal queue, FB1, AV1/LG1 or retention performers.

R175 remains record-only/no-send. R178 governs magnitude. R204 supersedes R179’s earlier margin direction. PR199 prohibits unobserved narrowing; PR205’s purpose-bound people view grants no identifier export here. **PR292 correctly permits preparation only.**

## 5. Controlling evidence

Cached `origin/main` independently resolved to:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

Historical builder: `767a9d419ae8dfb4b1f623baa3d1c6da863add77`.

| Source | Bytes | SHA256 |
|---|---:|---|
| Builder `notify/living_audience.py`, whole | 12,712 | `fa6d200e4637b7b9dbb2ae4d7e197180e30f1b778f8678bd4442d3a1594ca269` |
| Builder `notify/living_candidate.py`, whole | 24,249 | `c471016bb363f0eb10f81c6aaf4124fc813d181dab554446a86f9bf82a1df808` |
| Builder seven-witness file, whole | 32,359 | `8fc2fbf599cd59aa4afc9157588fd4e3476ed24d7896f72c6eaa6dc8f3088ed1` |
| Builder RA1 migration, whole | 3,331 | `2e48d63ef33dc031d3a3c8eaeb0553d98ff4e47dddf8e3fc237f63ca78272254` |
| Main `store/fold.py`; function 208–518 read | 33,022 | `0635ebc5e4d29334ede0ea9d66d69fb1b615a438459e81c4d7106915fafbe519` |
| Main migration 0096, whole | 6,958 | `071184ae403391a3618c7ecb7b1970b83fa2e213c4d8b38b240fcc1c47fca157` |

Additional controlling reads: `_signed_audience` 413–488; `lock_notice_parent` 17–43; `open_task` 314–342 and `resolve_stale_task` 367–411; builder `assert_active_card`, `union_declared_dependencies` and `seal_assessment`; complete plan erratum/recheck and the three named current dispositions. Full-byte authentication is distinct from sanitized display receipts.

One locator operation displayed migration filenames beyond the requested locator. No additional migration contents were followed; no held content or private source was accessed.

**Stopped for preservation and D’s independent plan review.** No files were written, no product or witness was authored, and no runtime, DB, provider or Git mutation occurred. Q33/Q35/Q36/Q37 and every specific hold remain.
