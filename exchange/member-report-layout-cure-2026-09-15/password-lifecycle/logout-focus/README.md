# Deliberate sign-out focus recovery

T0/off-cliff, exchange-only fictional preparation. Current maker source is `web/src/MemberReport.tsx`, frozen under `candidate01/inputs/web/src/MemberReport.tsx`. Its SHA-256 is `bf12fc0c92e81de9349d5d87c99d3ecdb735359d4039382917c963d1bcc7eea7`. The approved credential-lifetime predecessor remains unchanged at `1e8c2c5906cd9405faa350bf526d65cd1c86a06e8b0252a377238fa04e90c3ef`. `implementation.diff` is the full implementation delta. Root and two independent reviews remain pending.

Root reported a native rehearsal in which successful sign-out removed the focused control, left focus on `BODY`, and left the two status regions empty. This maker did not execute that native session. The preserved fictional jsdom baseline independently reproduces the focused-control removal and the empty final session status.

The cure makes the existing persistent session status programmatically focusable, names it with the existing `Member session` heading, and marks its content atomic. Deliberate Sign out activation moves focus there synchronously before invoking the unchanged session owner. This also handles activation in browsers that do not assign pointer-click focus to a button. No asynchronous completion handler moves focus; a later deliberate choice stays with the person.

The existing exact `Reporting with your member session.` / `Reporting without a verified member session.` paragraph moves inside that status. The content therefore reports the actual final observed context. A confirmed logout response alone does not imply an unverified context: a later member context is still presented as member reporting, and a failed context read keeps its existing unavailable message. There is no new success, revocation, privacy or policy claim. Existing pending/failure/signed-in wording, cautions, sign-in disclosure, safety guidance and receipt text are unchanged.

## Evidence

The 81 original tests are byte-identical in both runs. Eight new tests cover pending focused-button removal; completed unverified context; unconfirmed logout; a post-logout member context; failed context verification; later focus choices on success and failure; and activation without button focus. These are fictional fetch/jsdom tests, not native or actual authentication qualification.

- `baseline01`: **82 passed, seven failed**, zero skipped; TypeScript 0. All 81 inherited tests and the failure-path no-later-focus-theft test passed. Seven new assertions failed on the missing focus recovery or missing reporter description in the live status. There was no fixture/harness correction between baseline and candidate.
- `candidate01`: **89/89 passed**, zero skipped; TypeScript 0. Both owned children completed and were reaped. No bound input or dependency changed, and no run error was reported.

`run.py` verifies the predecessor's 28 review bindings and nine named cached dependency files, makes finite local captures, and refuses to overwrite a run. It adds only the new test to the existing finite Vitest list and disables environment-file discovery in the copied test configuration. Each TypeScript/Vitest child has a 55-second bound, followed by owned termination/reaping if necessary; Vitest uses explicit `--configLoader runner` and one worker. Captured commands, results and hashes are in each run and `EVIDENCE.json`.

No session owner, transport, credential-lifetime effect, report editing-position logic, native sign-in disclosure or report component changed. There is no new stylesheet or dependency. Native focus visibility, browser/assistive-technology announcements and the end-to-end cure still require independent review and root rehearsal. This work neither reruns nor clears broader refused backend work.

All authored files remain inside this `logout-focus/` packet. No API, database, server, browser, installation, provider, product/canon/Git/index/ref/remote or parked-package action occurred. Founder reservations and existing wording authority remain unchanged. The own-record presentation packet is untouched.

Stop: this delegated maker unit ends with the frozen candidate for root and two independent reviewers; no further action is armed here.
