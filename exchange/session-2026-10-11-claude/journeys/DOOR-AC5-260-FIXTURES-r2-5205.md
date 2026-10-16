Saved by the accountable hand, 2026-10-16. Verbatim returned agent report follows.

Independent reviewer 5205, round two — T2, off-cliff, read-only.

**Verdict: the round-three candidate improves the overlap cures, but it is not ready to freeze as 260 source-bound fixtures.** A current-source contradiction affects nine changed rows and three retained rows: U5 never reaches provider admission or dispatch. The missing-usage refusal profiles also need an explicit distinction between observed provider metadata and flagged accounting estimates.

No new founder decision is needed to repair these fixture definitions.

**Scope and integrity**

The round-two brief matched its registered SHA256:

```text
b889472a2c2658d4df383f4b202b4d279f46149ef00b1112cf9234a19cd91003
```

All six supplied round-three artifacts matched their registered digests. The original candidate, design and validation still matched their round-two digests.

Standard-library comparison confirmed:

- Exactly 43 changed rows, matching DELTA’s changed-ID set.
- Exactly 217 unchanged rows.
- Unchanged allocation, repetition, authority, shared assertions and measurement contract.
- Unchanged group, intake-priority lane, shared-assertion references and coarse cause for every changed row.

I read the whole DESIGN and DELTA, all 43 changed definitions, their ordered events and discriminators, and compared the corrected families against relevant retained rows. I reused the prior population review for the 217 unchanged definitions. Source checking remained targeted to the expressly permitted paths. Root separately authorized the exact `MAIN/packages/spine/api/console_api.py` file for S086; I read its existing not-campus route.

I did not repeat a whole-tree audit, read protected material or treat COLLISIONS’ lexical comparisons as semantic verification.

**P1 — Four actual round-two provider calls contradict the current structural U5 skip**

Affected changed definitions:

```text
O021–O028, O081
```

Affected retained definitions exposed by the same source check:

```text
O029, F012, E017
```

MAIN `packages/spine/understand/pipeline.py:168–211` declares the rounds but also explicitly sets:

```python
STEPS_WITHOUT_AN_INPUT = frozenset({"u5"})
```

The dispatch loop around :1687–1712 checks this membership **before** `health.admit()` and `_spawn()`. U5 receives the ruled structural abstention pair, with no provider request, no admission and no paid call. Around :1841–1868, that structural result is excluded from degraded-step and cause calculations.

Consequently:

- O021–O024 cannot accept four actual round-two requests or obtain three healthy provider siblings around one held call. The actual pending provider set contains U2/U3/U4.
- O025–O028 cannot obtain four healthy round-two provider results, including a late healthy U5 result.
- O081 cannot produce its required four actual round-two wire failures. Its corrected floor projection is sound, but that prerequisite is unreachable.
- Retained O029 still requires four outstanding round-two sockets.
- Retained F012 and E017 require actual U5 native refusal and HTTP504 respectively. Neither can occur on this source path.

This restriction was missed in my first review. The revised scripts made their reliance on four real calls particularly explicit, and this recheck must carry the correction forward.

Falsifiable consequence: running the exact current source faithfully leaves these conditions unrealized. Removing the structural skip or injecting a U5 result merely to satisfy the fixtures would test a different system.

A faithful repair preserves the ruled floor: use the three genuinely callable round-two steps; assert U5’s honest structural skip separately; replace additional counted conditions with different reachable conditions. O081 can observe genuine degradation from actual nonstructural outcomes across the appropriate rounds, without inventing a fourth round-two failure. F012/E017 need other genuine admitted refusal/HTTP conditions to preserve their supporting-family counts.

A future committed recall implementation could legitimately make U5 callable. No such implementation is part of the reviewed source basis; it cannot be assumed or replaced by an invented input seam.

**P1 — F001/F007/F008 need separate observed-metadata and accounting expectations**

The changed profiles are meaningfully different wire inputs. However, their event scripts say to compare the exact decoded profile with `ai_run`, while their assertions say absent fields remain unknown.

MAIN `pipeline.py:1787–1833` deliberately distinguishes provider observation from accounting. When a dispatched slot has no observed input-token count, it seals:

```python
tin = max(1, slot.prompt_chars // 4)
tout = slot.out_chars // 4
testim = True
```

Its comment expressly includes completed real calls whose streams omitted usage. `runs.py:672–680` persists the values and `tokens_estimated` flag.

Thus missing observed usage does not imply NULL accounting columns:

- F001 and F008 have missing input usage and enter the flagged-estimate path.
- F007 has actual output usage 3 but missing input usage. The current branch also overwrites its output accounting value. That is a useful preservation case to test; it does not justify discarding flagged input estimates.
- F002 and F006 do not enter this particular missing-input branch.

The fixture oracle must distinguish the exact provider-observed profile from derived accounting values and their flags. A direct equality between “provider omitted usage” and NULL `ai_runs` token columns would reject the existing accounting mechanism or encourage its removal.

This finding does **not** reject the no-usage protocol inputs or the planned native-refusal implementation. Clarify the expected evidence layers, preserve honest flagged accounting, and let F007 test preservation of its genuinely observed output count. The same distinction should inform retained O094’s omitted-usage expectation.

**The original material overlaps are substantially improved**

S030 now supplies an actual different detector input. Its materialized body is ASCII-only, has 14 words and zero members of the literal source `_COMMON_EN` set. Under `damper.py:386–423`, it reaches the stopword-ratio branch instead of accent/script detection. This cures the prior S024/S030 identical-body finding.

S024 and S087 now state real ingress conditions: ASCII JSON unescaping versus a literal multibyte UTF8 code point split across declared HTTP entity chunks. S087 also supplies a different materialized body. These are concrete decoding boundaries, rather than another raw-copy assertion. Separate case credit still requires the declared framing to occur on the actual accepted ingress path; application write segmentation alone is insufficient. The ingress distinction precedes D and must not be reported as extra time inside the measured D→Q interval.

O095 now uses the exact omitted-thinking sequence registered in public `test_client.py:382–391`: message start, empty thinking block start and block stop, with no text delta. It is distinct from O001’s zero-response-byte state and O018’s text-bearing block. Actual protocol progress without assembled answer text is the relevant boundary.

O047 and O050 now distinguish positive remaining Content-Length from close-delimited EOF handling. MAIN `client.py:620–650` explicitly separates watchdog-induced termination from normal completion and provider truncation. These are real parser-state distinctions, conditional on actual framing evidence.

The five native metadata profiles now differ in actual field presence and cumulative override behavior. Their distinction is stronger; the accounting-oracle correction above remains necessary.

**The revised HTTP health boundaries are source-grounded**

E005/E006/E007/E008/E012 replace ignored-body variety with actual sample-floor, threshold and FIFO conditions.

The stated post-counted outcomes agree with MAIN `health_store.py:record` and the current window/minimum/rate values:

| Row | Retained samples | Bad samples | OPEN |
|---|---:|---:|---|
| E005 | 3 | 1 | false |
| E006 | 4 | 2 | true |
| E007 | 4 | 1 | false |
| E008 | 10 | 5 | true |
| E012 | 10 | 4 | false |

The proposed G setup is source-plausible: allowed U1 `low_confidence` is recorded as healthy, then gates downstream calls. These histories still require actual ordered calls and proof that no extra sample entered the window.

E009’s HTTP529 is an actual status distinction. E013’s `Q < status_received < original_watchdog_deadline` is a meaningful timing condition. If that margin or actual status is absent, the row remains unrealized. None of these earns evidence from a local injected exception.

**The floor-flag correction is confirmed**

`0018_one_triage_order.sql:167` and `0038_the_queue_owes_the_implicated_chain_its_silence.sql:111` define:

```sql
(g.degraded OR g.refused) AS floored
```

They do not define `floored` as numeric rank movement. Ordinary rank 3 can therefore have `floored=true`. My first review failed to catch the candidate’s contrary expectation.

S082’s revised distinction—ordinary provider degradation versus a healthy model-declined peer at equal numeric rank—is source-grounded. The four assist states in 0038 also support S081’s lifecycle-vector distinction.

S086’s filtered-set transition is plausible. `queue.py` derives the banner from matching raw-degraded rows; the existing not-campus route at `console_api.py:1264–1316` requires a witnessed operator and preserves the existing hold refusals. This establishes an existing action mechanism, not a new authentication floor. Actual authorized disposition, reporter/proof obligations, setup-row exclusion and observation while the required OPEN interval remains valid still need realization.

**Limits and disposition**

The shared contract still preserves every individual’s conservative five-second bound, separate mandatory/support statistics, the same frozen set over three complete runs, zero loss/inversion, actual cadence and the original resource/network/clock obligations.

The existing native-refusal propagation and complete operator refresh/action/pagination gaps remain honest implementation obligations. Their existence alone is not a reason to reject future specifications. Q must still be authentic full-raw/actionable operator observation under the declared phase posture.

Repair the U5-dependent definitions and metadata/accounting oracle before freezing the candidate. The other focused corrections can inform implementation, but this report does not establish a count of 260 semantically independent or satisfying fixtures.

No product runtime, project helpers/imports/tests, network, Docker, installation, edits, protected reads, broad searches, full-tree byte audits or subagents were used. No floor acceptance or GREEN verdict is claimed.

Recorded stop: focused independent recheck complete. Next action is the maker’s source-faithful correction of the named definitions, followed by independent review of that exact cut.
