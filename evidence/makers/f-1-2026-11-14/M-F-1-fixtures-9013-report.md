*Saved verbatim from the report of maker 9013 on F-1; nothing below this line is added or removed.*

# F-1 render-token fixture changes

The seven assigned existing Python test modules are edited in the platform checkout. This patch is a copy of their current diff for review. No tests or commits were run by this maker.

Web callback posts use `render_token` from the original admitted intake reply. The deflection-channel helper keeps that token per web report. Direct database and SMS fixtures mint synthetic render capabilities using `receipt_door.token` with the app's `_RENDER_DOMAIN`; the foreign-tenant fixture uses its foreign tenant so the existing 404 exercises tenant rejection. The unknown-report probe uses a valid current-tenant render capability to reach report lookup. Malformed path ids remain 422. Direct Python route calls pass `DeflectionSealIn(render_token=...)` from the intake reply. Existing status, body, race, channel, and staging assertions remain.

Checks: `git diff --check` passed for all seven modules; all seven edited source texts parsed as Python. Integrated tests await the independent checker and active gate clearance.
