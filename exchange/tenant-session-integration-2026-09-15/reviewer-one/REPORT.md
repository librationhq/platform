# Independent review ONE — tenant-owned session and notice units

2026-09-15. **Bounded technical approval of the frozen six-target delta.** No material defect was found in this review's source inspection and nine final PostgreSQL controls. This is exchange preparation, not a landing, whole-platform, full §7.2, or formal door approval.

I authored none of the admitted six-target delta. My earlier server ancestry is context, not a fresh approval of the inherited 54-target base. Six final test methods are my probes; two reuse admitted maker methods, and one replays the natural deferred-hold regression incorporated by the maker with reviewer TWO attribution. I did not read the current peer's report or probe file. No served-model or door identity is asserted.

## Exact subject and reconstruction

- Integration manifest: `ae37792828ab28aa42b54a495dce8296140bf4fdc74ad945341ac74eddda833d`.
- Combined six-target patch: `0aba628ae5becf02b2c7c37918eda66a7ad5cf8a84177427718a5e12123eaccc`.
- Root five-target patch: `7a91df034e57ac0d4706c3d249ec880439d83d060876b06378189b79a6ef3d13`.
- Foundation manifest: `d919d80eac08d8a3be8fb983b180b18cd35abac4079f9a1ffb4675b67976a2ec`; tenancy source: `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784`.
- Integration README: `aaa1e1907f256e710aa64e9eb23417d2f2ac6344ad0831625ec5f36ccfa698b6`; root evidence index: `c615f03576a16d313159b50886bc0f0f8ef7192bf09b4197fcb64df9b3e66a90`.

`source-verification.json` records independent verification of all 58 selected source digests, 55 Python compilations, and exact reconstruction of both incremental patches from the named originals, without fuzz or offset. Unmodified parent targets remain exact. All top-level session/API model classes are AST-identical; only the named directory/notice functions change. The entire old tenancy file is a byte-identical prefix, including its three original functions. Its separate one-target patch also reconstructed exactly (`foundation-verification.json`). I verified 44 root evidence entries; the three current peer entries were deliberately excluded from consumption.

## Behavior assessed

The foundation's connection registry, owning thread, canonical tenant, active transaction and LOCAL nonce jointly establish a cooperating caller's transaction ownership (`tenancy.py:183–273`). A matching GUC alone grants no ownership. Ordinary domain savepoints retain the owned unit. Normal exit validates context again, clears underlying SESSION values, and reapplies LOCAL context through deferred COMMIT checks; exception paths remove Python ownership and roll back. This is not protection against arbitrary trusted SQL deliberately committing or forging its own settings.

`api/db.py:15–19` holds the checkout through the complete transaction. Session lookups preserve the exact configured public/cookie tenant spelling and unchanged WhoAmI models; only database tenant context is canonicalized. The private `session.py:477–493` helper re-verifies the current cookie and reads the directory through the owned acting connection. It does not confer person-record, shield, role or zone authority.

`console_api.py:1565–1607` now maps the existing named card-hold exceptions around the **complete** owned transaction, including actual outer COMMIT. The current notice/actor/campus/freeze locking and exact artifact/reason/full-actor comparison remain in the unchanged notice-action helper. Reauthentication after those waits no longer needs a second physical checkout. Unknown database failures remain exceptions; they are not relabeled as known refusals or successes.

Only the three directory lookup paths and the existing notice approval/refusal review/final family migrate here. Other console and worker/intake families retain their old transaction contracts. GET artifact review remains nonfinal. There is no general conversion of all tenant reads, connection-pool deployment, or new action authority.

## Actual independent execution

`final01/`: **9/9 pass**, no failures/errors/skips, 32.176 seconds including lifecycle accounting. Ordinary discovery found exactly eight methods in my probe module and five in the admitted root module. No imported TestCase duplication was introduced by these modules.

| Control | Observed result |
| --- | --- |
| Bare BEGIN and matching LOCAL tenant without ownership | Private authentication refuses; a subsequent owned transaction and nested savepoint succeed. |
| Lost LOCAL ownership marker after an actual card insert | Exit refuses, card insert rolls back, same backend accepts a later owned unit with clean context. |
| Manual rollback followed by a replacement BEGIN | Matching tenant alone cannot preserve old ownership; exit refuses and later reuse is clean. No irreversible-write rollback claim is made. |
| Deferred foreign-key failure after actual approval work | Actual SQLSTATE23503 propagates; approval and staging roll back; temporary child remains empty; same backend later approves once. This is explicit fault injection, not a natural terminal transition. |
| Injected named deferred card-hold failure | Performer and staged insert return before COMMIT; final response is409, with no approval/event and clean context. |
| Actual operator-row wait, for approval and rejection | An uncommitted disable blocks the action; after release, same-pool reauthentication returns401, with no action recorded. |
| Replayed one-connection public approval/rejection | Both200, exactly one respective event, current role spine_app with NOSUPERUSER/NOBYPASSRLS flags, cleared context. |
| Replayed directory A→B→A | Cookie, password and validated-subject lookups respect tenant context on one measured backend; idle unscoped operator read returns zero under RLS. |
| Replayed admitted natural terminal-card regression | Actual deferred `card_hold_i5` produces409; no approval/event, terminal base unchanged, clean context; subsequent independent rejection200 with one event. |

The run captured 276 inputs, all unchanged afterward. It used two sequential fixture lifetimes on assigned worker4319/127.0.0.1:9820, each with the existing pinned PostgreSQL18 image, no pull, 1GiB/2CPU/256PIDs, and label-checked removal including volumes. The worker was absent at completion. Python was3.12.14. This was a real max-size-one **client** pool, not a server transaction proxy. The full historical127 component fixture used only the named finite dependencies and aliases, with candidate paths taking precedence.

Preserved `precure01/` and `precure02/` are each one passing control against the already-cured API bytes, despite their intended timing names. `INPUT-PRECISION.md` records the distinction. I did not execute the actual candidate01 pre-cure API, and neither passing capture is represented as a red baseline. Root's separately preserved baseline and later40/40 plus5/5 captures remain maker evidence; overlapping runs are not45 unique cases.

## Seven exact diagnostic classifications

Each is classified independently as a routine factual internal diagnostic within the selected D10 scope, subject to the still-reserved enactment. No string establishes permission, person identity, absent data, completed work, or an event/approval outcome.

| Exact candidate string | Basis |
| --- | --- |
| `Tenant transaction requires a valid tenant UUID.` | Names input-type/UUID parsing precondition. |
| `This caller does not own an active transaction for the requested tenant.` | Names failure of the registry/thread/tenant/active-state ownership predicate. |
| `The active tenant transaction context no longer matches its owner.` | Names disagreement in actual tenant, nonce or isolation. |
| `Tenant transaction requires an idle autocommit connection.` | Names connection entry requirements; autocommit mode does not authorize unwrapped tenant queries. |
| `This connection already has a tenant transaction owner.` | Names the existing Python ownership registration. |
| `Tenant transaction requires READ COMMITTED isolation.` | Names the explicitly supported isolation boundary. |
| `Tenant transaction refuses inherited tenant context.` | Names refusal of nonempty inherited tenant/ownership settings. |

The API delta adds no user-facing text. Existing notice-refusal wording is preserved, not newly ratified by this review.

## Remaining acceptance limits

The foundation's29-case packet harness is not in the production patch or ordinary gate; its durable ordinary regression integration is still required. The five root integration tests are ordinary discoverable, but do not replace that broader foundation coverage. Actual server transaction-pooler multiplexing/reset, every other tenant-query unit, complete current migration sequencing/install privileges, full role/shield ancestry authorization, and full source composition remain unqualified.

This historical fixture is not P0 landing/order qualification. Later dispatch/origin/storage successors are not silently included. The strict dispatch wire/event P0, database-loss ordering, complete correction and protected-access journeys, full oracle and reserved gates remain open. No provider, real data, current peer verdict, deployment or whole-platform claim was used as evidence.

Review stops at these frozen sources and the evidence index in this directory. Further runtime changes require a new bounded recheck.
