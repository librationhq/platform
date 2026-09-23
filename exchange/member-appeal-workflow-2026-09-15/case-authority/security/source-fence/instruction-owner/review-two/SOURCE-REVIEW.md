# Independent instruction-owner source review

T0/off-cliff report-only. **Bounded source approval for frozen candidate01.** No implementation, imports, SQL, tests, HTTP or services by this reviewer. This does not approve the complete router, existing permission scope, activation or a landing.

Read the exact patch, complete changed endpoint and InstructionIn, selected parent connection boundary, captured api/db and tenancy owner, source-fence helper, and actual operator-action identity dependency. All seven input and three artifact digests match. The patch reproduces the complete text delta; the module AST outside this endpoint and its two declared import changes is unchanged.

The endpoint uses an actual owned READ COMMITTED transaction, then source UPDATE, then actual raw-cookie actor SHARE before notice lookup/update/render. The earlier FastAPI identity dependency performs a separate completed preliminary lookup; it is not reused as acting authority. The supplied dependency object cannot determine typed_by: the final current identity replaces it. Input/body and rendering rules remain unchanged.

The writer savepoint encloses instruction UPDATE and render. On a store RaiseException or renderer ValueError it rolls back before querying identity again; the source/actor locks were acquired outside that savepoint. Missing-notice lookup also rechecks after its potential wait. An expired/disabled identity therefore takes the actual identity refusal rather than a stale 404/409/422. A final failed check on the success path aborts the outer owner and its previously released writer savepoint. No success response is returned before owner commit.

The translation flag remains false during owner/fence/credential prefix operations. It becomes true only after successful reauthentication of a writer store refusal or after the final successful actor check. This keeps prefix/credential backend errors out of the store409/renderer422 translations and maps a store RaiseException from owner commit after rollback. HTTPException is outside the renderer ValueError handler. These are source-path observations; actual exception/rollback behavior still requires runtime evidence.

| Subject | SHA-256 |
|---|---|
| candidate01/console_api.py | `b6dda3018a5078236a9cb9a94f447593de7691a2cd286a9e8afe6fd2f9278c94` |
| candidate01/console_api.patch | `f6852285d6be0cc6b568781cd0965b5f300ce3b92c87c6e3a31c68de4227ce9c` |
| candidate01/README.md | `4788a53b2d401c080f914652fe86df9e10884aee3215566ba2abda37e612a980` |
| candidate01/SOURCE-BINDINGS.json | `38b3f19c848387f286a52444cf269b457fa6ba94f7c01cb40ebe4fabcc1fbea7` |
| selected parent console_api.py | `6cca342a713cf81c55b162f3ead897e03229089c1e39bdca217c49160d58cfb2` |

No concrete source blocker found. Owner cleanup/deferred COMMIT may wait after the final credential check: this remains admission-time validity, not commit-time validity or a whole-unit deadline. Source-fence runtime and lock-order/concurrency evidence, ordinary-role grants, actual cookie expiry after waits, rollback/commit errors and unchanged renderer behavior are unestablished. The selected case-access SQL supplies notice guards; original source-fence SQL alone does not. No case/shield/policy permission, protected acceptance, production authority, provider behavior, confession integration or full-router import closure is established by this endpoint-only preparation.
