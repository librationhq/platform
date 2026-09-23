# Prospective confession owner integration

T0/off-cliff, exchange-only source preparation. No candidate import, database, test, provider, outbox or HTTP execution occurred. This packet is neither activation nor a correctness/landing approval.

The console capture derives from the frozen instruction-owner candidate, preserving its owner/source/cookie behavior and adding the separately authorized renderer exception classification below. The confession capture derives from the named canonical public source. Exact patches and source bindings accompany both.

## Interface and caller scope

`authorize_confession_send(conn, *, tenant_id, card_id, correction_event_id, expiry, urgency="urgent", recheck_caller)` now requires a trusted `recheck_caller(conn) -> None` callback and returns frozen `ConfessionAuthorization(notice_id, approved_by)`, rather than a string. The callback is the actual HTTP adapter closing over the raw cookie and calling the selected `operator_for_action` on this same connection. It returns no permission flag. Notify imports no API authentication module; there is no new owner registry or generic callback framework.

The narrow public, non-test filename inventory found the actual call only in `api/console_api.py`; `worker.py` and `store/fold.py` matches were comments/docstrings. The canonical and selected prepared caller had identical complete function ASTs. This does not cover tests, external consumers, dynamic calls or other exchange captures. Direct callers must adapt explicitly; an absent/noncallable callback never defaults to a bypass.

The HTTP endpoint uses the existing clean `api.db._connection()` factory. It does not use the legacy session-GUC `_conn`, clear inherited context to make it appear clean, or wrap the entire orchestration in `tenant_connection`. The original preliminary cookie dependency remains; the actual same-connection guard supplies each phase's current identity and the returned `authorized_by`. The sealed correction's actor still supplies `approved_by`. The existing §11-A39 expiry-seat authority question is not decided here.

## Transaction and failure behavior

The existing process mutex, inside-mutex autocommit/IDLE refusal, session correction lease, checked unlock and retry distinctions remain. UUID key inputs are normalized before acquisition. Mixed predecessor/successor deployment with noncanonical old lease keys remains unqualified.

Under the lease, preflight, C1a audience seal, C1b compose/approval and C1c expiry/outbox each have their own actual `tenant_transaction`. Each acquires source X before current operator, source, lineage, parent/FK or notice locks. Structural/freeze/duplicate-arming inputs are read freshly in each phase. Body savepoints preserve existing nested writer behavior. Successful savepoint release keeps locks until that phase's owner exits; a body refusal rolls back before the cookie and expiry are checked again.

The existing aware/future expiry predicate is checked before queueing and after phase waits. The cheap HTTP check also rejects a naive datetime with the existing 422 wording. Final cookie and expiry checks follow all successful body work, including response-field lookup. `approved_by` is captured before C1c commits; there is no post-arming response lookup. Existing response keys are preserved.

`CorrectionNotFound` maps exact absent/wrong-card/wrong-literal correction sources to the existing flat 404 after current caller checks. Only producer-domain `ConfessionRefusal` receives the existing 409 mapping. The selected separately captured `TenantContextError(ValueError)` and three source-fence error classes bypass that translation. The confirmed `assert_active_card` wrapper also bypasses it when its **direct** cause is a psycopg error, preserving the wrapper/cause; ordinary absent/terminal-card refusals still map to 409. There is no message matching, cause-chain walk or claim that every inherited backend wrapper is universally typed. Prefix owner/source/caller checks and final caller checks remain outside body-domain translation. Phase-specific freeze refusals explicitly retain earlier committed snapshots and, in C1c, the approved unarmed notice.

Failure rolls back the current phase only. Earlier committed snapshots or approved unarmed notices survive, as required by the existing retry behavior; already armed work is never described as rolled back. Owner cleanup/deferred COMMIT and checked lease unlock may wait or fail after final admission checks or arming. This supplies no commit-time clock guarantee, whole-operation deadline, delivery claim or fair/bounded mutex/lease wait.

The combined console also excludes the same typed tenant-context error and direct psycopg-error cause from the instruction renderer's 422 branch. All earlier instruction logic normalizes exactly after removing those two exclusions; ordinary renderer refusals still reauthenticate before 422. The frozen instruction predecessor is unchanged. No other endpoint changes.

## Remaining boundaries

This is the actual HTTP orchestration's owner/fence integration. It does not migrate standalone C1a/C1b callers, draft/worker entry paths, arbitrary prelocked callers, model/provider/send loops or every notification writer. The required entry is a dedicated clean checkout with no caller-held participating locks; the inside-mutex idle refusal cannot break a cross-connection lock cycle created before entry.

Existing content, membership, freeze and rendering semantics are retained. Re-reading them does not establish complete source-writer fencing or protected-content/issuer qualification. No new grants, SQL, storage validation, approver policy or protected fixture was added. Parent-owned runtime remains unavailable/unqualified; concurrency, privileges, real app import closure, refusal schedules and partial-commit behavior still need independent execution evidence.
