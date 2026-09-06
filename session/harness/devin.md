# Devin Desktop — read `session/harness/windsurf.md`

**This file is a pointer, not an adapter.** The adapter for your tool is
`session/harness/windsurf.md`. Read that, then come back only if you want to know why
the name differs.

Devin Desktop is the current name of the editor released as Windsurf. The evidence for
the rebrand, established 2026-09-05: `docs.windsurf.com/windsurf/cascade/memories`
**307-redirects** to `docs.devin.ai/desktop/cascade/memories`, and the docs there speak
of *"pre-rebrand `windsurf` naming"*. **The rebrand date is UNVERIFIED** — secondary
sources say 2 June 2026; no first-party page I fetched states it.

The adapter keeps the legacy filename so that exactly one copy of its substance exists.
A second copy under this name would be a file that drifts, and this package has already
paid for one duplicated file: both workspace rules once held the adapter's text instead
of the rule's, and nobody noticed because the copy looked deliberate.

The workspace rule this package installs — in **both** `.devin/rules/` and
`.windsurf/rules/`, because which directory a build prefers is version-dependent —
points at `session/harness/windsurf.md` for the same reason.
