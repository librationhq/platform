# THE FICTIONAL CAMPUS REGISTRY — Meridian Ridge's seats and roles

*The founder's ruling 259 of 2026-10-13, class 5 (`exchange/RULINGS_2026-10-13.md:7`, recorded by the hand at 02:07 IST) grants a standing authority over one tracked file naming who holds each seat and each role of the fictional campus (its shield officer and that officer's backup, an approver for each zone, the on-call seats, and the members the fixtures use); the hand settles each later fork on a campus fact by reading that file. This file is that registry. It is authored by the hand (drafted by maker 5103, Claude Opus 5.5); none of its rows is the founder's words. Every name, handle, address and number in it is fictional (D-019): the register is `@example.edu` and `555-01xx`, and nothing else.*

**A real campus provides the same shape through its own registry.** The rows below are fixtures because the campus is fiction: on a real campus every grant in section 1 is that campus's own act, made by its named humans and recorded with who granted it and when, and the shield officer and the named backup are the founder's alone (ruling 140 of 2026-09-30 (`exchange/RULINGS_2026-09-30.md:127`)). Migration 0137's trigger refuses a shield grant while the campus reads non-synthetic. As the migration header discloses, the application role can flip that flag and bypass this guard; FOLD-ROLE-1 must close the route before a real campus or AC-16's consumer.

## How to read it

- **The campus** is Meridian Ridge University (synthetic), tenant `00000000-0000-4000-8000-000000000001`, the one tenant 0001 seeds.
- **A zone is a node id of the campus graph** (0032's `meridian-ridge-graph/v0`). ARCHITECTURE §7.1 scopes a role "by zone/building where the graph says so", and the schema names four such scopes: the one `site_zone` `zone-north`, the two `building`s it contains, `bldg-aspen` and `bldg-cedar`, and the one `floor_zone` `floor-aspen-2`. Each has an approver seat in section 1; one seat approves all four.
- **`*` means campus-wide**: the grant satisfies every zone. In the database it is a NULL zone.
- **A zoned grant satisfies its own zone only.** Containment is not walked: `bldg-aspen` lies inside `zone-north`, and a grant for `zone-north` alone does not answer for `bldg-aspen`. That is why section 1 names every scope.
- **Section 1's four seeded fields are checked.** Migration 0137 seeds its first table into `spine.operator_roles`. `packages/spine/tests/test_operator_roles.py` parses that table and compares each handle, display name (from `spine.operators`), role and zone with the seeded rows. The assertion does not compare the table's `relied on by` column, other registry prose or every database column. If one of the four compared fields diverges, the test fails.
- **Section 2 is not seeded.** Each fixture creates its own members, contacts and seats in its own database; those rows record which journey relies on which fictional person, so a later fork reads the campus from one place.
- **Reader:** `packages/spine/roles.py` (`holds`, `holders`) answers from section 1's table and from nothing else.

## 1 · The seated roles (seeded by migration 0137 into `spine.operator_roles`)

| handle | display name | role | zone | relied on by |
|---|---|---|---|---|
| dean-rivera | Dean Rivera | approver | * | the seat the founder signs in as (`test_living_loop.SEAT`); 0092 seeds it as "the approver in a dozen tests"; AC-2's cure 5, the campus-wide approver |
| ops-lead | Operations Lead | approver | zone-north | the second seat (0092; `test_living_loop.OTHER_SEAT`, journey 2's `ABSENT`); AC-2's cure 5, the zoned approver |
| ops-lead | Operations Lead | approver | bldg-aspen | as above: Aspen Hall, inside `zone-north` |
| ops-lead | Operations Lead | approver | bldg-cedar | as above: Cedar Library, inside `zone-north` |
| ops-lead | Operations Lead | approver | floor-aspen-2 | as above: Aspen Hall, level 2 |
| r-okafor | R. Okafor | on_call | * | journey 2's `ASSIGNEE` ("the night desk hands the corridor to R. Okafor"); holds no approver role, so AC-2's cure 5 has a seat with no approval right |
| shield-officer | Shield Officer (fictional seat) | shield_officer | * | AC-16's fork F-2, "only the tenant's designated shield officer resolves them" (ARCHITECTURE §7.1); seated by 0137 under ruling 140 |
| shield-backup | Shield Officer Backup (fictional seat) | shield_backup | * | AC-16's fork F-2, the named backup ARCHITECTURE §5.0 names "(an elevated report never deadlocks when the officer is out)"; seated by 0137 under ruling 140 |

The two shield seats are seats of their own, outside the dispatch and approval chain, so an elevated report that implicates the people who run the campus's ordinary work will never be resolved by one of them, once AC-16's consumer reads this table. Until then nothing enforces it: both are ordinary console sign-in seats with 0092's sandbox password. Their handles and display names are the ones AC-16's branch `claude/ac16-shield-5007` chose for the same seats, so the two units name one campus.

## 2 · The fixture seats and members the journeys use (not seeded)

| handle | display name | kind | zone | channels | relied on by |
|---|---|---|---|---|---|
| loop-wren | Wren | member, high-need; she declared that Loop Hall blocks her | space-loop-hall | sms +15550151 (the carrier refuses it); email loop-wren@example.edu | `test_living_loop.WREN` |
| loop-okafor | Okafor | member, reached | space-loop-hall | sms +15550152; email loop-okafor@example.edu | `test_living_loop.OKAFOR` |
| loop-nadia | Nadia | member; texted STOP and opted out of email, so suppressed | space-loop-hall | sms +15550153; email loop-nadia@example.edu (opted out) | `test_living_loop.NADIA` |
| loop-tam | Tam | member, reached | space-loop-hall | sms +15550154; email loop-tam@example.edu | `test_living_loop.TAM` |
| wren@example.edu | Wren | reporter on the web | * | web report | the living loop's `_report`; journey 1's `WREN`, journey 2's `REPORTER`; journeys 3 and 4 |
| okafor@example.edu | Okafor | reporter on the web | * | web report | journey 1's `OKAFOR` |
| +15550159 | a visitor | reporter by text, on no roster | * | sms +15550159 | journey 1's `VISITOR` |
| loop-oncall | the campus on-call contact | on-call contact (`spine.oncall_contacts`, 0120) | * | page | journey 2's `ONCALL` |
| seat-loop-desk | Loop Facilities | duty seat (a graph node of `living-loop/v1`) | space-loop-hall | route | `test_living_loop.DESK`; journeys 1 to 3 |
| loop-night | Loop Night Desk | operator seat journey 2 adds, then marks as left | * | console sign-in | journey 2's `LEFT` |
| loop-nobody | (none) | a seat the directory has never had | * | none | journey 2's `GHOST` |

The four members are the living loop's, and the journeys read them through it: journey 1 reads Nadia's and Tam's numbers, journey 2 every member's number (`loop.EP`) and Okafor's ref, journeys 3 and 4 all four by name. In this table `*` means the row is tied to no zone. `space-loop-hall` and `space-loop-annex` are spaces of the living loop's own graph release (`living-loop/v1`), which carries no zone or building; a card there has no zone, so only a campus-wide grant answers for it.
