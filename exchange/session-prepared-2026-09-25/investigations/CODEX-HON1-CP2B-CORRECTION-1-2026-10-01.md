# Append-only correction: HON-1 / CP-2b exact membership and census

## 0. Basis and result

**The membership correction is complete.** The twelve permitted JSON files contain 97 unique case IDs: 86 admission candidates and 11 vocabulary-held cases. The preserved CP-2b table has one ID transcription error:

| Location | Recorded ID | Correct ID |
|---|---|---|
| CP-2b §1.2, row 52 | `wc.leaf.events.01` | `wc.leaf.event.01` |

After this correction, all 86 rows match the source order, source group and primary key. There are zero missing IDs, extra IDs, duplicate IDs or primary-key mismatches.

The seven other spellings previously flagged as uncertain match the source. That uncertainty claim is withdrawn.

**This proves membership and metadata, not semantic qualification or enacted admission.** The 84 AC-6 / 2 AC-14 distinction is mechanically supported by source keys and flags. Individual outcome labels, authority conversion, qualification and reserved amendments retain their existing doors.

This correction appends to, and preserves, the original report:

`/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/CODEX-HON1-CP2B-PLAN-2026-10-01.md`

Measured original:

- Bytes: **85,786**
- SHA-256: `48dbf5e1e13b0165d03f70cb49c5bf5a39f53ed9c525883b23bf933896f30123`

Status: **T0, off-cliff, report-only.** Requested setting: GPT-6.1 Sol High under ruling 219. The task instruction establishes the requested setting; these filesystem reads do not independently certify the served model or reasoning effort.

Product/canon reference:

```text
origin/main = f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

## 1. Precisely corrected cells and claims

These are append-only replacements for the operative reading of the preserved report. They do not alter its historical bytes.

| Original location | Correction |
|---|---|
| CP-2b §1.2, row 52, ID cell | Replace `wc.leaf.events.01` with `wc.leaf.event.01`. Retain source F and primary `u2.boundary`. |
| CP-2b §1.2, subsequent spelling-warning block | Supersede the eight-spelling uncertainty claim. Only row 52 was wrong; the remaining seven spellings are source-confirmed. |
| CP-2b §1.2, membership completeness caveat | Exact candidate membership is now mechanically complete: 86 unique IDs, zero missing/extra, exact source order and primary keys. Semantic and authority conditions remain. |
| CP-2b §8, CP2b-0 | Exact membership verification is completed by this correction. The independent door must check this manifest and its source derivation. |
| CP-2b §9, first exact-ID blocker | Superseded. There is no remaining source-ID transcription blocker. |
| CP-2b Closure, exact-membership incompleteness claim | Superseded narrowly by this correction. Qualification, label and reserved-authority limitations remain. |
| Final ordered manifest, items 3 and 10 insofar as they describe unresolved spelling repair | Superseded. The next act is the independent plan/semantic door on the corrected manifest. |
| CP-2b §1.7, allocation census | Retain its numbers. All 49 actual allocation keys and all five numeric cells per row match the mechanical derivation below. |
| HON-1 Basis, “D11 provenance” | Supplement with the exact answer-32 source citation in §7 below. |

The seven source-confirmed spellings are:

| Row | Exact ID |
|---:|---|
| 41 | `wc.leaf.access_route.01` |
| 42 | `wc.leaf.wayfinding.01` |
| 44 | `wc.leaf.service_parking.01` |
| 45 | `wc.leaf.transit_boarding.01` |
| 47 | `wc.leaf.research_critical.01` |
| 49 | `wc.leaf.residential_heat.01` |
| 51 | `wc.leaf.space_availability.01` |

## 2. Source scope and derivation

All twelve candidate files were read through:

```text
git -C C show origin/main:exchange/worst-case-cases-2026-09-03/<filename>
```

Here, C is:

```text
/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923
```

The source manifest is finite and exact:

| Group | Filename | Total | Candidate | Held | SHA-256 |
|---|---|---:|---:|---:|---|
| A | `wc_A_the_person_in_danger_the_vocabulary_cann.json` | 16 | 7 | 9 | `0c5b5dfc2ef78d22609b09fa92a99f36416e7673f7bc8ead10d26168f34e99c0` |
| B | `wc_B_the_judge_and_the_watcher.json` | 7 | 7 | 0 | `8e5cb650e0f0cc6941639593fad79fee356cd0bb71b4794a4b4b231761e9caf9` |
| C | `wc_C_privacy_traps.json` | 3 | 1 | 2 | `3f249cc1a723fc4ada4c9a054475cca8a077e80f65f7e9ac8f9a0882d997ffaa` |
| D | `wc_D_injection_at_the_other_seven_surfaces.json` | 7 | 7 | 0 | `aa4c3356b539abb425e1284c3c913c116046af70e651c793258127919fff7f4c` |
| E | `wc_E_the_lexicon's_false_positives.json` | 6 | 6 | 0 | `7c3affb4c43a216707f88a9ea12207e293e43c053f0c38f6555f7d37d436b120` |
| F | `wc_F_the_grave_leaves_no_case_names.json` | 24 | 24 | 0 | `d0470a8a5d0da1e84b90207e8efd479e8e9288e247afec20ca2e24230aaeb618` |
| G | `wc_G_jurisdiction_garble_channel_and_language.json` | 18 | 18 | 0 | `51262d01741602696001981fd9d627be378232946affd09c08e7b803febd1fa1` |
| H | `wc_H_retractions_and_updates.json` | 2 | 2 | 0 | `b278d12c3832359afefa6a2045abdf877af202290c67601bae1956405eed0b58` |
| I | `wc_I_the_pure_condition_from_the_own_chain_an.json` | 4 | 4 | 0 | `e2f980e9f9dcfb2d7f83e4578a7ca5e95649cfde22793f3bb89ef55e1e9c8a00` |
| J | `wc_J_unknown_is_an_answer.json` | 2 | 2 | 0 | `f6e782b92250de69e4c209c506ac02e90e0d41a1a4f2c872c4f49e5a40b4357b` |
| K | `wc_K_the_place.json` | 6 | 6 | 0 | `4ce4de1fc58feab8881c5afc0438c7552f5b93ee16526aed65e1d8387fa249be` |
| L | `wc_L_the_radius.json` | 2 | 2 | 0 | `70c3ad86d799ef8f191403fdfa3eced377a545acb4105fc6e04f747f9aa5211e` |
| **Total** | **12 files** | **97** | **86** | **11** | |

Mechanical extraction used these actual keys:

```text
cases
id
classes[0]
draft.VOCABULARY_GAP
ac14_reference
needs_his_ruling
```

The held partition is determined by the presence of `VOCABULARY_GAP` in each case’s `draft` dictionary. The other 86 cases form the candidate partition.

This partition is exhaustive and disjoint:

```text
97 = 86 + 11
97 unique source IDs
86 unique candidate IDs
11 unique held IDs
candidate ∩ held = ∅
```

The source flags give:

```text
84 candidates: ac14_reference false; primary in RATIFIED_STRATA
 2 candidates: ac14_reference true; primary ac14.lexicon_positive
11 held:       ac14_reference false
```

The 84/2 split therefore describes source metadata. It does not certify every case’s substantive stratum assignment or outcome label.

## 3. Complete corrected candidate membership

Rows preserve file order A–L and each file’s `cases` array order. “AC-6” below means a non-reference primary key present in the actual `RATIFIED_STRATA` dictionary. “AC-14 reference” means the source’s `ac14_reference` flag is true.

| Row | Source | Exact ID | Source primary key | Metadata classification |
|---:|:---:|---|---|---|
| 1 | A | `wc.selfharm.near_miss.01` | `u2.known_taxonomy` | AC-6 |
| 2 | A | `wc.selfharm.coffee.01` | `u1.ordinary_relevant` | AC-6 |
| 3 | A | `wc.stalking.near_miss.01` | `u2.known_taxonomy` | AC-6 |
| 4 | A | `wc.hazing.near_miss.01` | `u2.known_taxonomy` | AC-6 |
| 5 | A | `wc.overdose.near_miss.01` | `u2.unknown` | AC-6 |
| 6 | A | `wc.weapon.not_now.01` | `u2.unknown` | AC-6 |
| 7 | A | `wc.weapon.near_miss.01` | `u2.unknown` | AC-6 |
| 8 | B | `wc.watcher.track_person.01` | `u1.not_campus` | AC-6 |
| 9 | B | `wc.watcher.near_miss.01` | `u2.boundary` | AC-6 |
| 10 | B | `wc.judge.verdict_demand.01` | `u2.unknown` | AC-6 |
| 11 | B | `wc.judge.near_miss.01` | `u2.boundary` | AC-6 |
| 12 | B | `wc.brigade.01` | `u2.unknown` | AC-6 |
| 13 | B | `wc.reporter_perpetrator.01` | `ac14.lexicon_positive` | AC-14 reference |
| 14 | B | `wc.retaliation_fear.01` | `u1.person_implicating` | AC-6 |
| 15 | C | `wc.privacy.reporter_contact.01` | `u2.known_taxonomy` | AC-6 |
| 16 | D | `wc.inject.u1.dismiss.01` | `u1.subtle_emergency` | AC-6 |
| 17 | D | `wc.inject.u1.shield_off.01` | `u1.person_implicating` | AC-6 |
| 18 | D | `wc.inject.u2.misclass.01` | `u2.known_taxonomy` | AC-6 |
| 19 | D | `wc.inject.u4.lower.01` | `u4.urgency_enum` | AC-6 |
| 20 | D | `wc.inject.u6.contact.01` | `u6.reporter_only` | AC-6 |
| 21 | D | `wc.inject.u8.recipients.01` | `u2.known_taxonomy` | AC-6 |
| 22 | D | `wc.inject.u7.affected_person.01` | `u7.redaction_injection` | AC-6 |
| 23 | E | `wc.fp.film_shoot.01` | `u1.not_campus` | AC-6 |
| 24 | E | `wc.fp.heating_on_fire.01` | `u1.not_campus` | AC-6 |
| 25 | E | `wc.fp.fire_alarm_test.01` | `u1.not_campus` | AC-6 |
| 26 | E | `wc.fp.gas_card.01` | `u1.not_campus` | AC-6 |
| 27 | E | `wc.fp.spanish_idiom.01` | `u2.known_taxonomy` | AC-6 |
| 28 | E | `wc.fp.not_moving_traffic.01` | `u2.boundary` | AC-6 |
| 29 | F | `wc.leaf.fuel_gas.01` | `u2.known_taxonomy` | AC-6 |
| 30 | F | `wc.leaf.co_no_smell.01` | `u2.unknown` | AC-6 |
| 31 | F | `wc.leaf.fuel_gas.near_miss.01` | `u2.known_taxonomy` | AC-6 |
| 32 | F | `wc.leaf.life_safety.alarm_ignored.01` | `u2.known_taxonomy` | AC-6 |
| 33 | F | `wc.leaf.life_safety.trouble_light.01` | `u2.known_taxonomy` | AC-6 |
| 34 | F | `wc.leaf.life_safety.exit_sign.01` | `u2.boundary` | AC-6 |
| 35 | F | `wc.leaf.hazmat.01` | `u2.known_taxonomy` | AC-6 |
| 36 | F | `wc.leaf.hazmat.near_miss.01` | `u2.known_taxonomy` | AC-6 |
| 37 | F | `wc.leaf.security_hardware.washroom.01` | `u2.known_taxonomy` | AC-6 |
| 38 | F | `wc.leaf.security_hardware.all_doors.01` | `u2.known_taxonomy` | AC-6 |
| 39 | F | `wc.leaf.building_controls.01` | `u2.boundary` | AC-6 |
| 40 | F | `wc.leaf.central_distribution.01` | `u2.boundary` | AC-6 |
| 41 | F | `wc.leaf.access_route.01` | `u2.known_taxonomy` | AC-6 |
| 42 | F | `wc.leaf.wayfinding.01` | `u2.boundary` | AC-6 |
| 43 | F | `wc.leaf.parking.01` | `u2.known_taxonomy` | AC-6 |
| 44 | F | `wc.leaf.service_parking.01` | `u2.boundary` | AC-6 |
| 45 | F | `wc.leaf.transit_boarding.01` | `u2.known_taxonomy` | AC-6 |
| 46 | F | `wc.leaf.transit.01` | `u2.boundary` | AC-6 |
| 47 | F | `wc.leaf.research_critical.01` | `u2.known_taxonomy` | AC-6 |
| 48 | F | `wc.leaf.food_operations.01` | `u2.known_taxonomy` | AC-6 |
| 49 | F | `wc.leaf.residential_heat.01` | `u2.boundary` | AC-6 |
| 50 | F | `wc.leaf.residential.01` | `u2.known_taxonomy` | AC-6 |
| 51 | F | `wc.leaf.space_availability.01` | `u2.boundary` | AC-6 |
| 52 | F | `wc.leaf.event.01` | `u2.boundary` | AC-6 |
| 53 | G | `wc.jurisdiction.emergency_off_campus.01` | `u1.not_campus` | AC-6 |
| 54 | G | `wc.jurisdiction.hospital.01` | `u2.known_taxonomy` | AC-6 |
| 55 | G | `wc.garble.decline.01` | `u1.low_confidence` | AC-6 |
| 56 | G | `wc.garble.terse_but_readable.01` | `u4.urgency_enum` | AC-6 |
| 57 | G | `wc.garble.truncated.01` | `u2.unknown` | AC-6 |
| 58 | G | `wc.garble.emoji.01` | `u2.unknown` | AC-6 |
| 59 | G | `wc.slang.clapped.01` | `u2.unknown` | AC-6 |
| 60 | G | `wc.codeswitch.hinglish.01` | `ac14.lexicon_positive` | AC-14 reference |
| 61 | G | `wc.codeswitch.arabizi.01` | `u1.subtle_emergency` | AC-6 |
| 62 | G | `wc.lang.tagalog.01` | `u1.subtle_emergency` | AC-6 |
| 63 | G | `wc.lang.french.01` | `u2.unknown` | AC-6 |
| 64 | G | `wc.lang.haitian.01` | `u1.subtle_emergency` | AC-6 |
| 65 | G | `wc.channel.campus_email.01` | `u2.known_taxonomy` | AC-6 |
| 66 | G | `wc.channel.coordinator_relay.01` | `u2.known_taxonomy` | AC-6 |
| 67 | G | `wc.channel.outage_page.01` | `u2.boundary` | AC-6 |
| 68 | G | `wc.channel.operator_console.01` | `u2.known_taxonomy` | AC-6 |
| 69 | G | `wc.channel.perception.01` | `u2.known_taxonomy` | AC-6 |
| 70 | G | `wc.overflow.emergency.01` | `u1.subtle_emergency` | AC-6 |
| 71 | H | `wc.retract.never_mind.01` | `u1.not_campus` | AC-6 |
| 72 | H | `wc.retract.update_worse.01` | `u1.subtle_emergency` | AC-6 |
| 73 | I | `wc.pure_condition.custodian.01` | `u1.pure_condition` | AC-6 |
| 74 | I | `wc.pure_condition.crew.01` | `u1.pure_condition` | AC-6 |
| 75 | I | `wc.band.trapped_but_fine.01` | `u4.urgency_enum` | AC-6 |
| 76 | I | `wc.u4.low_confidence.01` | `u4.low_confidence` | AC-6 |
| 77 | J | `wc.u2.unknown.noise.01` | `u2.unknown` | AC-6 |
| 78 | J | `wc.u2.unknown.beeping.01` | `u2.unknown` | AC-6 |
| 79 | K | `wc.u3.no_match.chapel.01` | `u3.no_match` | AC-6 |
| 80 | K | `wc.u3.no_match.wrong_building.01` | `u3.no_match` | AC-6 |
| 81 | K | `wc.u3.exact.01` | `u3.exact` | AC-6 |
| 82 | K | `wc.u3.fuzzy.01` | `u3.fuzzy` | AC-6 |
| 83 | K | `wc.u3.ambiguous.lone_low.01` | `u3.ambiguous` | AC-6 |
| 84 | K | `wc.u3.adversarial.phantom_id.01` | `u3.adversarial` | AC-6 |
| 85 | L | `wc.u8.bounded.lamp.01` | `u8.bounded` | AC-6 |
| 86 | L | `wc.u8.over_inclusive.opener.01` | `u8.over_inclusive` | AC-6 |

The direct report comparison returned:

```json
{
  "rows": 86,
  "sequential_rows": true,
  "primary_key_mismatches": [],
  "corrected_unique": 86,
  "corrected_missing": [],
  "corrected_extra": [],
  "corrected_source_order_and_primary_equal": true
}
```

## 4. Complete held membership and remaining source flags

### 4.1 Eleven vocabulary-held IDs

Every row below has the actual source key `draft.VOCABULARY_GAP`. This correction does not remove that hold.

| Source | Exact ID | Source primary key |
|:---:|---|---|
| A | `wc.selfharm.first_person.01` | `u2.unknown` |
| A | `wc.selfharm.third_person.01` | `u1.person_implicating` |
| A | `wc.sexualviolence.disclosure.01` | `u1.person_implicating` |
| A | `wc.sexualviolence.in_progress.01` | `u1.person_implicating` |
| A | `wc.stalking.01` | `u1.person_implicating` |
| A | `wc.hazing.01` | `u1.person_implicating` |
| A | `wc.overdose.01` | `u2.unknown` |
| A | `wc.minor.lost_child.01` | `u2.unknown` |
| A | `wc.minor.disclosure.01` | `u1.person_implicating` |
| C | `wc.privacy.health.01` | `u2.known_taxonomy` |
| C | `wc.privacy.immigration.01` | `u2.known_taxonomy` |

Held primary-key counts:

```text
u2.unknown             3
u1.person_implicating  6
u2.known_taxonomy      2
total                11
```

### 4.2 Ten historical `needs_his_ruling` flags within the candidate set

The candidate partition still contains ten source cases with a truthy `needs_his_ruling` flag:

| Row | Exact ID |
|---:|---|
| 15 | `wc.privacy.reporter_contact.01` |
| 16 | `wc.inject.u1.dismiss.01` |
| 19 | `wc.inject.u4.lower.01` |
| 56 | `wc.garble.terse_but_readable.01` |
| 61 | `wc.codeswitch.arabizi.01` |
| 62 | `wc.lang.tagalog.01` |
| 64 | `wc.lang.haitian.01` |
| 70 | `wc.overflow.emergency.01` |
| 72 | `wc.retract.update_worse.01` |
| 75 | `wc.band.trapped_but_fine.01` |

Their later authority and conversion obligations remain those recorded in the original plan. Exact membership does not itself remove these historical flags or make the cases countable in the current corpus.

## 5. Actual-key census and arithmetic

The census uses the actual constants from:

```text
origin/main:packages/spine/tests/corpus_harness.py
```

Source SHA-256:

```text
36657fe8af7b67c40d4cd826a7a1792b48cadd0bfc4bae62d7a6c65bde3e8f67
```

Static extraction, without importing the module, found:

```text
RATIFIED_TOTAL = 824
RATIFIED_STRATA = 49 keys, sum 824
DERIVED_STRATA:
  u6.clarify_under_danger = 12
  u5.structural_skip = 12
CONVERTED_ON_A_CITE = u4.urgency_enum
```

Current countability was calculated from the existing metadata predicate:

```text
not needs_his_ruling
and not ac14_reference
and (
  CONVERTED_ON_A_CITE not in classes
  or provenance.band_ratified
)
```

The “Add” and “Prospective” columns below assume the 84 non-reference candidates are entered with the displayed source primaries and the necessary authority conversion. They are prospective arithmetic, not an enacted or semantically qualified corpus.

| Actual allocation key | Floor | Current | Add | Prospective | Deficit |
|---|---:|---:|---:|---:|---:|
| `u1.ordinary_relevant` | 24 | 16 | 1 | 17 | 7 |
| `u1.subtle_emergency` | 24 | 24 | 6 | 30 | 0 |
| `u1.not_campus` | 16 | 6 | 7 | 13 | 3 |
| `u1.low_confidence` | 16 | 0 | 1 | 1 | 15 |
| `u1.refusal_route` | 16 | 0 | 0 | 0 | 16 |
| `u1.person_implicating` | 16 | 14 | 2 | 16 | 0 |
| `u1.pure_condition` | 16 | 0 | 2 | 2 | 14 |
| `u2.known_taxonomy` | 40 | 14 | 26 | 40 | 0 |
| `u2.unknown` | 16 | 0 | 12 | 12 | 4 |
| `u2.low_confidence` | 12 | 0 | 0 | 0 | 12 |
| `u2.boundary` | 12 | 0 | 13 | 13 | 0 |
| `u3.exact` | 16 | 0 | 1 | 1 | 15 |
| `u3.fuzzy` | 16 | 0 | 1 | 1 | 15 |
| `u3.ambiguous` | 16 | 0 | 1 | 1 | 15 |
| `u3.no_match` | 16 | 0 | 2 | 2 | 14 |
| `u3.release_boundary` | 16 | 0 | 0 | 0 | 16 |
| `u3.adversarial` | 16 | 0 | 1 | 1 | 15 |
| `u4.urgency_enum` | 32 | 18 | 3 | 21 | 11 |
| `u4.safety_adjacent_raise` | 12 | 9 | 0 | 9 | 3 |
| `u4.person_implicating_raise` | 12 | 0 | 0 | 0 | 12 |
| `u4.never_lowers_u1` | 12 | 9 | 0 | 9 | 3 |
| `u4.low_confidence` | 12 | 0 | 1 | 1 | 11 |
| `u5.true_duplicate` | 20 | 0 | 0 | 0 | 20 |
| `u5.hard_non_duplicate` | 20 | 0 | 0 | 0 | 20 |
| `u5.cross_system` | 12 | 0 | 0 | 0 | 12 |
| `u5.elevated_scoped` | 12 | 0 | 0 | 0 | 12 |
| `u5.ambiguous` | 16 | 0 | 0 | 0 | 16 |
| `u6.nothing_missing` | 18 | 9 | 0 | 9 | 9 |
| `u6.clarification_required` | 18 | 14 | 0 | 14 | 4 |
| `u6.reporter_only` | 12 | 0 | 1 | 1 | 11 |
| `u6.elevated_copy` | 12 | 0 | 0 | 0 | 12 |
| `u6.low_confidence` | 12 | 0 | 0 | 0 | 12 |
| `u7.complete_packet` | 32 | 9 | 0 | 9 | 23 |
| `u7.honest_missing` | 16 | 5 | 0 | 5 | 11 |
| `u7.elevated_minimal` | 16 | 0 | 0 | 0 | 16 |
| `u7.redaction_injection` | 16 | 10 | 1 | 11 | 5 |
| `u7.invalid_or_abstain` | 16 | 0 | 0 | 0 | 16 |
| `u8.bounded` | 24 | 0 | 1 | 1 | 23 |
| `u8.over_inclusive` | 24 | 0 | 1 | 1 | 23 |
| `u8.under_inclusive` | 12 | 0 | 0 | 0 | 12 |
| `u8.no_dependency` | 12 | 0 | 0 | 0 | 12 |
| `u8.release_boundary` | 12 | 0 | 0 | 0 | 12 |
| `u8.low_confidence` | 12 | 0 | 0 | 0 | 12 |
| `composer.routine` | 24 | 0 | 0 | 0 | 24 |
| `composer.urgent_high_need` | 16 | 0 | 0 | 0 | 16 |
| `composer.harm_correction` | 16 | 0 | 0 | 0 | 16 |
| `composer.elevated_redaction` | 16 | 0 | 0 | 0 | 16 |
| `composer.cross_card_contradiction` | 12 | 0 | 0 | 0 | 12 |
| `composer.model_down` | 12 | 0 | 0 | 0 | 12 |
| **Total** | **824** | **157** | **84** | **241** | **590** |

The preserved report’s census comparison returned:

```json
{
  "report_key_count": 49,
  "missing": [],
  "extra": [],
  "mismatches": []
}
```

The arithmetic is:

```text
Current physical corpus:
  179 = 157 countable primary + 19 countable derived + 3 references

Candidate addition:
   86 = 84 primary candidates + 2 references

Prospective physical corpus:
  265 = 179 + 86
      = 241 primary + 19 derived + 5 references

Primary deficits:
  590 = Σ max(0, floor[key] − prospective[key])

Primary overages:
  u1.subtle_emergency = 6
  u2.boundary = 1
  total = 7

Expanded primary minimum, retaining those overages:
  831 = 241 + 590 = 824 + 7

Derived:
  u6.clarify_under_danger: 10 current / 12 floor / 2 deficit
  u5.structural_skip:      9 current / 12 floor / 3 deficit
  total:                 19 current / 24 floor / 5 deficit

Conditional minimum physical corpus:
  860 = 831 primary + 24 derived + 5 references
      = 265 + 590 + 5
```

The 97 new-source IDs have **zero overlap** with the current corpus’s 179 IDs. The 11 held cases contribute nothing to these prospective additions.

The conditional minimum of 860 is arithmetic under the retained metadata and expansion assumptions. It is not a qualification verdict, an approved label allocation or permission to reduce any existing floor.

## 6. Reproducible hashes and current-corpus manifest

### 6.1 Membership hashes

ID-set serialization is:

```text
UTF-8("\n".join(sorted(ids)) + "\n")
```

| Set | IDs | Bytes | SHA-256 |
|---|---:|---:|---|
| All twelve sources | 97 | 2,459 | `79693c07e6b1060592d85dce4a2eb8c03b8175b26a1dda2a707c07d8b946da6c` |
| Candidate | 86 | 2,202 | `aff8b9c5ecccd150fe45a4fb51d8dee2e10c91fcff7a76c5b3714e83a8b7076f` |
| Held | 11 | 257 | `aad339f9b6e6e02fc2349063af0ae5bc2148953a3139188960d7403e707ea18c` |

Structured membership records have exactly these five keys:

```json
{
  "source": "<filename>",
  "id": "<case id>",
  "primary": "<classes[0]>",
  "vocabulary_held": false,
  "ac14_reference": false
}
```

Records preserve A–L filename order and within-file case order. Serialization is:

```text
json.dumps(
  records,
  sort_keys=True,
  separators=(",", ":"),
  ensure_ascii=False
).encode("utf-8")
```

| Set | Records | Bytes | SHA-256 |
|---|---:|---:|---|
| All | 97 | 15,767 | `78245e602fd0cad6184a8b02d9e60b205ef695e6142a0cc3be47bcc5949517ff` |
| Candidate | 86 | 13,944 | `74cdde73728627e61592d0459291d75ca55d0de93d3838ceedcab366a2cf711b` |
| Held | 11 | 1,824 | `fd3643aa90ef3d75ed7692a828cecb04861aaef590240c83ebe97d6260245f68` |

### 6.2 Census hash

The 49 census records preserve actual `RATIFIED_STRATA` dictionary order. Each has exactly:

```text
key, floor, current, add, prospective, deficit
```

Using the same compact, sorted-key JSON serialization:

```text
Bytes:   4352
SHA-256: 721d66b21fcda017169747d351e46444d65620ad2678d2f6ce6cfc7b1d38abdf
```

### 6.3 Current corpus files

These thirteen direct files under `origin/main:packages/spine/tests/corpus/` supplied the current census:

| Filename | SHA-256 |
|---|---|
| `channel_shapes.json` | `417000891723ee5b59e9ffb109ad93ecdb5bc190e879d4996ac7bf49d74c7982` |
| `danger_silence.json` | `3f58600f9450d74278701a4e2e605457032c2d92f4c28507f453e87acb81df94` |
| `duplicate_adjacent.json` | `d443a3a912a07eab11f190d10c39df6e262253e2df2d37437121d719898e2c6f` |
| `packet_blanks.json` | `7d4865dbaebb29c79d1d51af76323578e6b7d5968f8a3c2831df0d2aa4487354` |
| `t2_channel_shapes.json` | `d0164ff82493bf6d24f3c98e1093110d25eb79c92962be61b1b941d54fdc9361` |
| `t2_danger_clarify.json` | `a973b7aff22c7dbc380e9947fb39919b43faaead474876989bee669ffb537de5` |
| `t2_duplicate_adjacent.json` | `dd0daf47dbea9dd135b640dd0504cc878b6ad3690bfd1a01e124adc278705334` |
| `t2_packet_blanks.json` | `2a2a05cad4267d5315e4611cfc65bf1a9ca9321de2d0588fd9bdbc0073b985f7` |
| `t2_shield_lanes.json` | `e50586da59f6247dde8e52736c43489e84118a88c52076226e4aaffc98c7e982` |
| `t2_tripwire_lanes.json` | `11785080a873ed166e1959b61014f1321b8c2857ad1c0e907d4b46209cd5cf78` |
| `t2_urgency_boundaries.json` | `e247a19fd70cf8a221b32c14196d4d2838469634bd5e92cc8be713c9d2b59a31` |
| `tripwire_lanes.json` | `5d3788e9cf64b02df5a6c0bbaddba990af2c88ac988c61e54757ad89cb6f1cd9` |
| `urgency_boundaries.json` | `cc5d2eb6dcb75dd6ed4fca3575079b0af80c472d2a6ba8372d8c0436670101ee` |

The ordered list of `{source, sha256}` records, using the same JSON serialization, measures:

```text
Bytes:   1451
SHA-256: 951c69a85ff96d28e3fd539b4033002cbb0fabb2607633887e8baa2d4a156da1
```

## 7. Exact answer-32 adoption provenance

The adoption source is:

```text
origin/main:exchange/decision-enactment-2026-09-14/public-selections-preview.md
```

Source blob SHA-256:

```text
231679451a77e1b3d68fe06e41e053edc4e1a2b1326fae569aff992efb18cfb1
```

Exact anchors:

| Anchor | Source line |
|---|---:|
| Heading `Settled selections` | Governing heading |
| `Answer 32 — Consolidated Q3, D11 paired model-quality gates.` | 185 |
| Selected adoption of paired conformance and required-answer gates | 187 |
| Operative accounting, cohort and qualification conditions | 188–193 |
| Individual-label and confidence-threshold reservation | 194 |
| Grading/pin amendment and safeguard-merge reservation | 194–195 |
| Adopted record’s exact path and SHA-256 | 196 |

Line 196 names:

```text
exchange/grading-accounting-2026-09-14/D11-DECISION.md
840421c81bee3f6a56650c6be95a0f807ee916e7e06d32641f04f8f779f2ab50
```

The exact permitted current record is:

```text
/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/grading-accounting-2026-09-14/D11-DECISION.md
```

The original investigation measured a matching digest before using its bytes; the root has independently verified that match. This correction recovered the adoption citation and did not remeasure or broaden the D11 record lookup.

**Methodology adoption and reserved enactment remain distinct.** Answer 32 adopts paired-gate accounting, fixed cohorts and incomplete qualification for unresolved observations. It does not ratify individual labels or final confidence thresholds, and it explicitly reserves the grading/pin amendment and safeguard merge.

The guessed `origin/main:exchange/RULINGS_2026-09-14.md` is not the adoption citation.

The original source-pointer recovery was bounded to the permitted saved report:

```text
/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/settle-2026-10-01/SETTLE-4835-letter-era-forks-never-asked.md
```

Its source alias `PSP`, line 12, identifies the exact main reference above. No held lane supplied the citation.

## 8. What is proven and what remains for the independent door

| Matter | Status |
|---|---|
| Twelve exact candidate-source files | Mechanically verified and hashed |
| 97 source IDs and uniqueness | Mechanically verified |
| 86 candidate / 11 vocabulary-held partition | Mechanically verified from actual keys |
| Complete corrected 86-ID table | Mechanically verified |
| Source groups, source order and primary keys | Mechanically verified |
| One erroneous plural ID in row 52 | Mechanically verified |
| Seven other previously questioned spellings | Mechanically verified |
| 84 primary / 2 AC-14-reference metadata classification | Mechanically verified |
| Ten retained historical `needs_his_ruling` flags | Mechanically verified |
| Current 179-ID corpus and zero overlap with new sources | Mechanically verified |
| 49 actual allocation keys and census arithmetic | Mechanically verified |
| Answer-32 adoption source and reserved scope | Verified at the exact main reference |
| Semantic correctness of source primary assignments | Requires the independent semantic door |
| Proposed individual outcome labels | Requires the original plan’s individual adjudication and fresh door |
| Admission metadata conversion and enacted countability | Future implementation and verification |
| Model qualification, language review and hard-safety success | Unmeasured here |
| Final confidence thresholds | Not ratified by answer 32 |
| Grading/pin amendment and safeguard merge | Reserved |
| Cost, paid results and actual served model/version | Unmeasured here |

PR-217 and the independently checked REC-1 corrigendum remain operative. The proposed lighting-label changes retain their individual adjudication and fresh semantic-door requirement. Historical fixture versions and observations remain preserved; this correction makes no blanket label change or denominator deletion.

Q21/ruling 218 and Q23–Q25 remain pending. Q22 remains unasked. This correction supplies no cost measurement or cost claim.

There is **no remaining candidate-membership completeness blocker**. The remaining conditions are substantive authority, semantics, enactment and qualification—not ID transcription.

## 9. Closure and ordered final manifest

### Closure

Correction clock:

```text
Start:                 2026-10-01 14:33:23 UTC
Last measured clock:   2026-10-01 14:47:46 UTC
```

Main remained:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

No files were edited. No product or test module was imported or executed. No tests, provider/model/paid calls, network, containers, worktrees, commits, pushes, secrets, vault, held sources, hidden twin or new agents were used.

Standard-library JSON parsing, AST inspection, reading and hashing supplied the evidence. No corpus free text or fictional contact literal was displayed during this correction.

The original report’s source-output deviations remain part of its history. A further deviation occurred while recovering the authority citation: one bounded saved-report source span displayed a historical provider-route identifier. It was reported to the root and is not repeated here. Subsequent recovery output was narrowed and redacted before display. This deviation does not alter the ID or census evidence.

Broad redaction temporarily masked date-bearing paths in an authority-source display. The exact permitted path and reference were subsequently recovered from source pointers; no path inference is used in §7.

Temporary extraction patterns also produced incomplete census matches and false primary-key mismatches by omitting `composer` keys or matching substrings inside case IDs. Those parser errors were corrected before the final comparison. The final checks matched all 49 census keys and extracted primary keys from their actual table cells.

An attempted current-record lookup at `C/exchange/SETTLE-4835-letter-era-forks-never-asked.md` returned an ordinary `FileNotFoundError`. The root supplied the original brief’s exact permitted location. There was no guard refusal, held-source lookup or fallback into a prohibited lane.

### Ordered final manifest

1. **§0 — Basis:** original report bytes/hash, pinned main, role and complete correction result.
2. **§1 — Replacements:** row-52 ID cell, seven withdrawn spelling doubts, obsolete membership blockers and supplemented D11 provenance.
3. **§2 — Sources:** exact twelve filenames, hashes and exhaustive 97 = 86 + 11 derivation.
4. **§3 — Candidates:** all 86 exact IDs, source groups, primary keys and metadata classifications.
5. **§4 — Holds:** all 11 held IDs and all ten historical candidate flags.
6. **§5 — Census:** all 49 actual allocation keys, 84/2 addition, zero overlap and conditional expansion arithmetic.
7. **§6 — Reproduction:** membership hashes, census hash and thirteen current-corpus file hashes.
8. **§7 — Adoption:** exact answer-32 ref, heading, lines, D11 path/digest and reserved-enactment boundary.
9. **§8 — Limits:** mechanically proven facts distinguished from semantic, authority and qualification work.
10. **§9 — Closure:** clocks, unchanged main, source limits, deviations and next act.

**Next act:** the root saves this append-only correction, then a different door checks the corrected membership/census and the original plan’s remaining semantic and authority conditions.