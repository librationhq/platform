The bounded investigator run completed. Requested settings were **GPT-6.1 Sol, High**, authorized by ruling 219. The harness did not expose independent served-model or reasoning-effort metadata, so completion does not prove those served settings.

Start: **2026-10-01 12:36:50 UTC**. End: **2026-10-01 12:38:01 UTC**. T0, off-cliff, report-only.

Local `origin/main`, verified at both start and end:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

This matches the supplied remote verification. Records HEAD:

```text
1d85d9307dace36dbac80a43bf05d4fca76af07b
```

Product declarations were read through `git show origin/main:<path>`.

In `origin/main:packages/spine/tests/test_console_route_guard.py:84–101`, `RATIFIED_PUBLIC` declares four authentication exemptions with these exact reasons, joining adjacent Python string literals:

- **`POST /api/console/session/login`** — “the seam that MINTS the session — gating it makes signing in impossible; it answers 401 on a bad password, which is the refusal that belongs to it”
- **`POST /api/console/session/logout`** — “drops the cookie; requiring a VALID session to drop one would strand a browser holding a bad one”
- **`GET /api/console/session/oidc/start`** — “§6's SSO hand-off begins before any session exists — it mints the state and nonce and redirects”
- **`GET /api/console/session/oidc/callback`** — “the identity provider's return leg carries the assertion that BECOMES the session; there is none yet to require”

The surrounding comment explicitly says: “These four cannot sit behind the guard they exist to mint”.

**`DOCKETED_OPEN` is not empty.** Lines 159–166 contain one entry:

```text
GET /api/console/cards/{card_id}/notices
```

Its reason begins “serves NOTICE CONTENT” and records that it answers “a caller with no session”, with the founder’s ruling still marked owed in that declaration.

[Ruling 213](</Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/RULINGS_2026-09-30.md:498>) records the selected option:

> “Every console route requires a witnessed operator session; the guard test's open list is emptied.”

Its operative reading says:

> “every `/api/console/*` read requires the operator session”

The [settlement’s Part V.1 QG-1 row](</Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/SETTLEMENT-2026-10-01.md:130>) similarly requires:

> “every `/api/console/*` read refuses without an operator session; the guard test's open list is empty and fires both ways”

**Neither specified record explicitly resolves authentication bootstrap.** Both OIDC routes are GET routes under `/api/console`, yet the ratified declarations say they operate before a session exists. `origin/main:packages/spine/api/session.py:726–727` declares `oidc_start(request: Request)` without `Depends(require_operator)`. Lines 776–784 declare `oidc_callback` with the separate flow cookie and describe how “an authorization code becomes a WITNESSED session”. By comparison, lines 697–698 explicitly give `whoami` the `Depends(require_operator)` guard.

The QG-1 planning issue is therefore the unresolved scope of “every console read” relative to the declared OIDC bootstrap exemptions. Emptying `DOCKETED_OPEN` alone does not settle that scope: the bootstrap routes reside in `RATIFIED_PUBLIC`. A literal session requirement on them conflicts with their stated purpose. This identifies the planning issue; it selects no policy and asks no founder question.

Closure: source investigation complete; no runtime behavior established. A filename-location search also surfaced reference snippets from brief sections B/C; no investigation under those sections was performed. No files written or edited; no tests, network/provider connections, `gh`, containers, Claude invocation, or spawned agents. No harness refusals occurred.
