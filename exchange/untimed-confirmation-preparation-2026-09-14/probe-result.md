# Current-control characterization

14 September 2026. Actual `Escalations` React component, jsdom, fake HTTP,
fictional fixture, fake timers after initial render. No server, database,
real browser, screen reader, switch device or new confirmation implementation.
The POST receives a simulated 409; a request observed is not a committed act.

Command, exit 0:

```text
node web/node_modules/vitest/vitest.mjs run --config exchange/untimed-confirmation-preparation-2026-09-14/probe.config.mjs --configLoader runner
```

Captured terminal output (PTY session 37211):

```text
 RUN  v4.1.10 /Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web

 ✓ ../exchange/untimed-confirmation-preparation-2026-09-14/probe.test.tsx > an enabled ordinary click produces no POST, even after the hold duration 91ms
 ✓ ../exchange/untimed-confirmation-preparation-2026-09-14/probe.test.tsx > Enter keydown is cancelled and keydown/up plus click produces no POST 15ms
 ✓ ../exchange/untimed-confirmation-preparation-2026-09-14/probe.test.tsx > a short Space press produces no POST 11ms
 ✓ ../exchange/untimed-confirmation-preparation-2026-09-14/probe.test.tsx > pointer cancellation before the timer ends produces no POST 10ms
 ✓ ../exchange/untimed-confirmation-preparation-2026-09-14/probe.test.tsx > the pointer timer sends one exact request BEFORE any pointer release 11ms
 ✓ ../exchange/untimed-confirmation-preparation-2026-09-14/probe.test.tsx > the Space timer sends one request BEFORE any key release 10ms

 Test Files  1 passed (1)
      Tests  6 passed (6)
   Start at  09:45:45
   Duration  923ms (transform 39ms, setup 0ms, import 117ms, tests 149ms, environment 514ms)
```

These are six characterization cases about the **old behavior**, not six
accessibility passes. Five other console files were source-inventoried, not
runtime-tested here. Fake click/key dispatch does not emulate a particular AT.
The test explicitly dispatches a click after Enter rather than claiming jsdom
provides a browser's default keyboard activation. CSS/layout is not measured.

## Interpretation against primary accessibility guidance

The duration requirement is a concrete conflict with keyboard operation without
specific keystroke timing. W3C's explanation explicitly includes extended key
holds among such timing requirements. It does not claim that blocking Enter
alone violates the criterion if another suitable keyboard path exists.
[WCAG 2.2, Understanding 2.1.1](https://www.w3.org/WAI/WCAG22/Understanding/keyboard.html)

The pointer behavior also warrants replacement: cancellation is available before
the timer expires, but the request does not wait for release. The replacement
should use ordinary device-independent activation, including pointer release,
as described by W3C. This packet does not claim a whole-site conformance audit or
prove a server-side irreversible effect from the simulated POST.
[WCAG 2.2, Understanding 2.5.2](https://www.w3.org/WAI/WCAG22/Understanding/pointer-cancellation.html)

The native button pattern supports Enter and Space and requires an accessible
name and appropriate focus behavior. Use the browser's activation semantics;
do not recreate a timed keyboard protocol.
[WAI-ARIA APG button pattern](https://www.w3.org/WAI/ARIA/apg/patterns/button/)

These primary pages were retrieved 14 September 2026. The explanatory documents
are guidance; the governing product choice is founder answer 23. Accessibility
qualification of the replacement still requires real browsers and representative
assistive-technology use, alongside ordinary regression and server verification.
