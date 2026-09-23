# Independent dispatch v4 parser recheck TWO

**Approve the bounded parser cure. My actual v3 URN recovery refusal is resolved on these exact bytes.** No new material finding in this delta. This is T0/off-cliff exchange-only review; I authored none of the candidate and did not inspect the other current v4 review. Full dispatch remains refused on the separate strict wire/event P0. This is not a door or landing approval.

## Cause and measured cure

The former Python parser accepted a stored `urn:uuid:` spelling which the following PostgreSQL epoch query rejected. V4 parses the original signed string with PostgreSQL itself in a separate, pure read transaction. `InvalidTextRepresentation` from that block becomes `ApprovalRecordRefused` only after rollback. The subsequent epoch checker remains outside that catch. The signed artifact and hash are unchanged; unsupported syntax is refused rather than normalized into sending authority.

The exact uncontaminated v3 `probes02.py` file was copied byte-for-byte as `previous_probes.py` (`5bc3089e3771acec95f1564542dda1b3eb4dacf576d05c0a43a01f87572ea9a7`), and its original URN method was invoked without alteration. Across two real worker beats it now observes:

- No worker exceptions; the independently folded healthy receipt is `acknowledged` on both beats.
- One fake-adapter call for the later healthy delivery, which stays `gateway_accepted`; recovery-debt inspection occurs twice.
- No extra manual recovery is needed. The refused URN record remains unchanged, with zero new staging records.

The same prior missing-`link_rule` method passes unchanged: two acknowledgments, two debt inspections, zero new calls, and the incomplete record preserved.

## Independent execution

One finite final-source run: **6 methods pass,0 failures/errors/skips**,16.297 seconds reported by unittest (16.371 seconds including outer capture/cleanup). This is not the maker's27-method run or a full suite.

| Method | Evidence |
|---|---|
| Original missing-link counterexample | Passing behavior above. |
| Original final URN counterexample | Passing behavior above, retaining exact signed artifact/hash in the capture. |
| Current epoch through resume and release | Revoked case token still raises `EpochStale` on resume and returns `epoch_refused` on release; exactly one release-refusal staging event, zero calls, delivery still queued. |
| Revocation during an actual row-lock wait | Maintained independent timing control remains green; the current revocation refuses delivery entry. This method is explicitly reused from the maintained suite. |
| New parser/exception-scope probes | Actual `SELECT 1 / 0` substituted only for the isolated parse statement raises `DivisionByZero`, rolls back, and is not converted to record refusal. A separate actual integer-parse error invoked in the subsequent epoch-check seam raises `InvalidTextRepresentation` unchanged. Both leave the connection IDLE and all record/staging state unchanged. The parse is observed INTRANS; the following epoch seam starts IDLE. These are deliberate SQL fault injections, not claims of spontaneous infrastructure failures. |
| New combined-spelling probes | PostgreSQL accepts uppercase/braced/four-digit groups in combination, uppercase compact text, and canonical text; URN, a `UUID:` prefix, and an unclosed brace receive the exact new refusal. All six subcases leave the connection IDLE, existing artifact/hash/recovery state untouched and zero new staging records. These are read/no-adapter checks, not initial-producer or delivery qualification. |

Five methods are reviewer-authored (three prior and two new); one is explicitly reused maintained coverage. Fixture helpers are borrowed, not claimed as independent authorship. The preserved v3 fixture-contaminated/error captures are not rewritten or transferred into a claim of success.

[Actual results](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/dispatch-recovery-implementation-2026-09-15/v4/reviewer-two/pg01/results.json>) and [probe source](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/dispatch-recovery-implementation-2026-09-15/v4/reviewer-two/probes.py>) bind the observations. Python3.12.14 and the existing pinned PG18 image ran only fictional data/local fake adapters on exclusive worker4317/loopback9818,1GiB/2CPU/256PIDs, no pull. All292 inputs were checked unchanged, including final runtime selection; candidate sources take precedence over historical aliases. The owned container and volumes were removed after label verification.

## Source and copy assessment

I independently reconstructed both patches forward and backward in owned copies, with zero fuzz/offset: two-target delta and cumulative62. All62 source bindings match;60 targets are unchanged. Both owned Python files compile. Only `_drive_queued` changes among runtime functions. Hashing/compose, worker, activation, initial preparation, and the current epoch checker remain unchanged. The narrow catch includes only the owned pure parse transaction; `_assert_connection_contract` still requires the caller's IDLE/autocommit READ COMMITTED contract. No delivery mutation or policy read occurs in that transaction. Existing policy refusal remains after it and current checks remain inside actual delivery entry.

I checked all29 explicitly named maker evidence bindings, including the preserved diagnostic predecessor; this establishes file custody, not independent execution of their totals. The manifest correction changes only the parent-version description and adds its correction record. No selected source or patch binding changes.

The exact new diagnostic is **“The approved snapshot identity has an unsupported database UUID spelling.”** It truthfully describes the rejected database input representation, including a syntactically valid UUID written as a PostgreSQL-unsupported URN. It discloses no supplied values, promises no delivery/attention/safety, changes no authority, and describes an existing implementation limit. It fits the selected D10 routine validation boundary and should be attributed to the maker and review. It is not founder-authored or already enacted authority. The correction from “not a UUID” resolves the precision concern recorded in my v3 refusal.

The cost is one extra parser query in a short owned transaction per drive. I have not qualified that cost under production load or a transaction pooler. This explicit dependency on the actual database parser avoids maintaining a divergent handwritten grammar and preserves database-supported historical spellings.

## Exact bindings and limits

| Subject | SHA-256 |
|---|---|
| Manifest | `5a5d2e1365e1b2bcec88c78819bc1bacdbde43c0f92d7b4e1d08b92283138f34` |
| Own delta | `88bbf8a293bb76234c8e52d0732c8ea1010beb00e96ad7020a4fb260493ac31c` |
| Cumulative62 | `dcb1e9ea85e97c9cf9066c6a16e4baae3de22e57e42caac28df0c20277080ead` |
| send.py | `2260bb08875daa8e54531d55a812f5ff1e34f3260894677e94ee0b1cc21cc69d` |
| Isolation-test source | `bb59541611aba5d15a7d76f5dfafcf40c6b2668e9862e964d5084322e9480dd3` |
| Independent results | `cb248e90d264adac84642d4b0df1b51bbfe13919f3c015c8aa236fa7fc4eebc2` |
| Independent new probes | `1fb69579f0f4e20eee39ead8adf4558bf9c4298b398581e6f3e2a731a0e6f911` |

My v3 report (`5c8db9a4eb60566fb431256dd8b1666e87b48c0f8da10676468c2d66b82c776c`) remains frozen; this successor resolves its specific parser finding prospectively. The separate actual three-case post-entry wire/event P0 remains open. `run_send`, `_begin_delivery`, and `_move` retain the exact ASTs of that failed subject. No new execution of those unchanged failures is claimed.

This approves only the reviewed parser cure. It does not qualify all62 parents, every malformed record or earlier initial-send consumer, poison remediation/paging, provider ambiguity, current migration numbering/deployment roles, transaction-pooler tenancy, real providers, complete AC-2/AC-10, the full oracle, or the platform. No product/canon/Git/protected/parked resource was modified.

FULL DISPATCH: NOT SAFE TO LAND
