*Transformed at landing (door 4708's A4; PR-154 (2)): after copy-report.py made this copy, maker 4715's script copy_all.py prefixed 7 line(s) of the form `<64 hex digits>  <path>` (the digest-claim shape that evals/check_landing.py's check 4 reads as a claim about the landing's own tree) with `[sha256 line, transformed at landing]` followed by one space, and wrote this paragraph; nothing else differs from copy-report.py's output. The original is `exchange/session-prepared-2026-09-25/makers/intake-outage-MAKER-4640.md` on the branch `claude/checkpoint-continuation-20260923` at commit `c7aad0fc922752e78d5b1639df7fa1e2fe44ebb9`, sha256 e42e1ecc8a2ed9850150423ffe4ff72e863ae761aecdadb5f04203d7fbe7b6d4.*

*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4640 — G-A14-f intake outage guidance, independent preparation

## 1. Authority, scope, pins, and clocks

Assigned worktree: `~/.codex/worktrees/percard-sort-door/Libration AI Platform`.
Base: `ac26388c7d8173a6d0942dbbfb351a58ace913b3` (clean at arrival).
Branch: `codex/intake-outage-guidance`.
Final source tip: `6fffab7bac34c1d6e6ca00048e830e6dafb66699`.
T1, off-cliff: member-facing display of an existing safety promise, using only fictional registers. Independent maker preparation, no landing authority; maker is not checker. No push, fetch, gh, PR, merge, deploy, shared source edit, external sends, provider credentials, vault access, or other forbidden lane access. No agents spawned.

The Card was read before editing; the required pin output was:
```
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
[sha256 line, transformed at landing] 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21  1_Vision.md
```
The full grep output also contained the existing references to CARD_SHA256; the lines above are the pin-bearing outputs. Read START_HERE, Card/E2/E3, relevant THE_HANDOFF walls and doctrine, capability ledger grammar/law and G-A14-f, TESTING_DOCTRINE §§1–5/relevant appends, architecture §5.1a(iv), design scoping contract, exact component/test/style/API sources. Did not run tools/session.py status (forbidden remote behavior).

First explicit UTC clock observation after reads: `2026-09-27T22:41:27Z`; source/evidence observation after final checks: `2026-09-27T22:50:22Z`. These are observations, not a fabricated precise start/duration. Vitest reports local start times below (Asia/Kolkata, 2026-09-28). Token/cost telemetry was not exposed to this maker: unavailable, not zero.

## 2. Pre-code plan and engineering reading

Sent to parent before any source/test edit; parent accepted before implementation:
- Failure modes: missing on-load read; pending/error/non-OK/invalid JSON/nonboolean interpreted as safe; true lacks prominent guidance; response blocks form/help or steals focus; late reply changes departed route.
- Start prominent. GET `/api/intake/safety-posture` once per mount with AbortController and an active guard. Only a successful non-array object with `elevate_safety_line === false` reduces guidance.
- Add a labelled member section before the form, heading “If someone may be in danger,” and reuse SafetyLine unchanged. Static conditional copy for all pending/unknown/true states does not assert a proven provider outage or diagnose a report. Permanent root banner, console, emergency page and form remain available.
- Tests first through the production router; red on unchanged product then green on cure. Keep existing assertions. DOM tests do not become a Python API or screen-reader claim.
- Run focused and full frontend suites, build/types, both console guards, architecture map, deterministic landing check and diff check. Parent arranges independent local visual inspection.

Scope expansion approved by parent: documentation-only correction of `_safety_line_elevated` and `test_intake_interstitial.py` module header, as well as the assigned posture route docstring. No executable Python/test assertion change. The architecture map publishes the route's first docstring line, so regeneration was genuinely necessary; exact diff is one row, not another maker's new module map.

## 3. Failure witnesses and ordered red/green record

C(T): `ReportPage` mount/read/render/cleanup and section focus handling; `SafetyLine` default rendering; production router navigation to `EmergencyHelp`. New witnesses are 15 parameter-expanded DOM cases: true/on-load (1), false (1), uncertainty classes (8), report while pending (1), field focus for true/false (2), focused emergency control (1), pending emergency navigation and late reply (1).

Initial baseline command: `npm --prefix <worktree>/web test -- src/a11y.test.tsx`.
Unchanged executable source at base; tests only. Exit **1**. All 14 existing tests passed, all 14 then-new cases failed on absent request/guidance. No fixture error was used as red evidence.
```

 Test Files  1 failed (1)
      Tests  14 failed | 14 passed (28)
   Start at  04:13:57
   Duration  11.55s (transform 132ms, setup 0ms, import 344ms, tests 10.54s, environment 531ms)

```
Raw output: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/intake-outage-4640/red.log`.
Red-first commit: `54c0e529` (full identity below).

Initial cure command: same focused command. Exit **0**.
```

 Test Files  1 passed (1)
      Tests  28 passed (28)
   Start at  04:15:26
   Duration  1.55s (transform 162ms, setup 0ms, import 396ms, tests 483ms, environment 537ms)

```
Raw output: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/intake-outage-4640/green-a11y.log`.
Initial full run (before additional focus interleaving): 10 files / 295 tests green; type/build green; Python guards 37 green. Preserved in `full-vitest.log`, `build.log`, `python-guards.log` beneath this evidence directory. These are superseded by final reruns, not erased.

Self-review found a distinct failure: a person can focus the prominent emergency link before a false response arrives. Removing that focused element drops focus to body. Named this to parent, added a red witness before correction, and parent accepted keeping guidance while focus remains within it, then reducing on blur if false was received. No forced focus and no form gating.

Focus regression command: same focused command. Preliminary cure ReportPage sha256 `7115aad140e5aab4c6de6c826209fe365bfa3e911b1b71a12406a923360ce750`; its diff from baseline is preserved in `focus-red-product.diff`. Exit **1**, failing `expect(document.activeElement).toBe(control)` after false.
```

 Test Files  1 failed (1)
      Tests  1 failed | 28 passed (29)
   Start at  04:17:47
   Duration  1.52s (transform 147ms, setup 0ms, import 386ms, tests 473ms, environment 515ms)

```
Raw output: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/intake-outage-4640/focus-red.log`.
Additional red-test commit: `83e253b9`; implementation was still uncommitted, and neither red witness was rewritten.

Focus cure command: same focused command. Exit **0**.
```

 Test Files  1 passed (1)
      Tests  29 passed (29)
   Start at  04:18:27
   Duration  1.54s (transform 153ms, setup 0ms, import 378ms, tests 471ms, environment 552ms)

```
Raw output: `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/intake-outage-4640/focus-green.log`.
The section now tracks whether focus is within it; successful false is remembered but does not remove the focused control. Blur outside the section lets it collapse. No imperative focus call was added.

No SIGNAL/S2 disposition, whole-E* sabotage comparison, E* admission or floor claim is made. The baseline is a demonstrated regression for the new feature; the focused-link red is a demonstrated concrete failed interleaving, not a formal doctrine SIGNAL claim.

## 4. Final implementation and fixture disclosure

- ReportPage initially elevates guidance, reads once per mount and handles pending/unreadable conservatively. HTTP success plus explicit false is required to reduce it. Both abort and an active guard protect unmount; no polling, wait screen, modal, acknowledgement or disabled form is added.
- Reuses unchanged SafetyLine/default copy and route. Member-only CSS uses existing `--lb-*` tokens. Root banner and console layout sources are untouched.
- Existing two generic report fetch fixtures now choose fresh Response bodies by URL, so the added GET cannot consume the submit response. Existing focus/status assertions remain intact.
- Existing permanent emergency-link assertion is scoped to the root banner because a prominent second copy now exists. Same anchor/href assertions remain.
- Existing axe fixture's unknown `{}` response intentionally exercises conservative member guidance; its stale comment was corrected. No test removed, skipped or weakened.
- Python edits are docstrings only. A comparison of ASTs with docstrings removed printed:
```
packages/spine/api/app.py: executable AST unchanged; docstrings only
packages/spine/tests/test_intake_interstitial.py: executable AST unchanged; docstrings only
```
- Map correction: old `§5.1a(iii): for the intake surface to read ON LOAD; none reads it today` becomes `§5.1a(iv): the intake surface reads this ON LOAD. True when the`. No other generated row changed.

## 5. Final verification, actual outputs

`npm --prefix <worktree>/web test` — exit **0**:
```

 Test Files  10 passed (10)
      Tests  296 passed (296)
   Start at  04:18:51
   Duration  29.59s (transform 1.43s, setup 0ms, import 3.64s, tests 75.00s, environment 8.44s)

```
`npm --prefix <worktree>/web run build` — exit **0**, invokes `tsc -b && vite build`:
```

> libration-member-web@0.1.0 build
> tsc -b && vite build

vite v8.2.0 building client environment for production...
[2K
transforming...✓ 116 modules transformed.
rendering chunks...
computing gzip size...
dist/index.html                   0.42 kB │ gzip:   0.29 kB
dist/assets/index-D7aLU7NP.css   15.55 kB │ gzip:   3.91 kB
dist/assets/index-BpfU-JbE.js   338.60 kB │ gzip: 100.52 kB

✓ built in 104ms

```
`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_console_lexicon packages.spine.tests.test_console_design` — exit **0**:
```
.....................................
----------------------------------------------------------------------
Ran 37 tests in 0.651s

OK

```
`PYTHONDONTWRITEBYTECODE=1 python3 tools/archmap.py --check` — initial run exit 1 for the one stale published docstring row, retained in `archmap.log`; regenerated map, final exit **0**:
```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration

```
`PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD` — exit **0**:
```
check_landing: base ac26388c7d81  head HEAD  3 commit(s)  6 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
  · 6fffab7 declares: unattended · rulings 89 99 100 · maker preparation; independent review
  · 83e253b declares: unattended · rulings 89 99 100 · maker preparation; independent review
  · 54c0e52 declares: unattended · rulings 89 99 100 · maker preparation; independent review
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 240 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean

```
`git -C <worktree> diff --check` — exit **0**, no output.
`git -C <worktree> status --short` — exit **0**, no output.
All raw logs live in `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/intake-outage-4640`.

No full Python oracle/database suite was run; no container was created. The intake API tests were read, not rerun: executable API/test behavior is unchanged, and parent/door can choose relevant server-contract evidence. This is targeted maker preparation, not an oracle-green landing claim.

## 6. Commit order, exact manifest, source hashes

```
54c0e529aca14624fa087eabdb8c544d6af2a158 test: witness intake guidance before the posture read completes
83e253b9639458a3969fd82fbaa14ed4f802ccf3 test: retain focused emergency help during a late safe posture read
6fffab7bac34c1d6e6ca00048e830e6dafb66699 fix: keep emergency guidance prominent until intake posture is known
```
All three commits use `Codex <[an address-shaped token the person-data guard refuses, redacted]>` and the assigned contiguous landing-basis/session/coauthor trailers. No history rewriting.

Numstat (added / removed / path), base to tip:
```
1	1	ARCHITECTURE_MAP.md
15	13	packages/spine/api/app.py
7	0	packages/spine/tests/test_intake_interstitial.py
46	0	web/src/ReportPage.tsx
160	10	web/src/a11y.test.tsx
11	0	web/src/tokens.css
```
Final SHA-256:
```
[sha256 line, transformed at landing] 8e23708216db8e446cd169350e52237703494e55b0edf2d58b6855ae0bfefd31  ARCHITECTURE_MAP.md
[sha256 line, transformed at landing] e2512d0e13e6fd68905316804f665de6f4c9f0c292eec35cd95406df0eef81b4  packages/spine/api/app.py
[sha256 line, transformed at landing] 49ea0cf52eb2ed67310bc7521e7244e42a51288df0105e0a4a386f5309ed1f26  packages/spine/tests/test_intake_interstitial.py
[sha256 line, transformed at landing] 4e7012b1d368474ae382bfda8479bac7535230438bf59b5a4e1a1e7436e78c51  web/src/ReportPage.tsx
[sha256 line, transformed at landing] 14568d2d4d6d0fb9b3bcc8108d8e4a06eb61beb3c208327ca9bd10803fcb25ae  web/src/a11y.test.tsx
[sha256 line, transformed at landing] 4237fd2d04079a9baa447e8efce5d5b346cbd3a00a63276470b9bc072044e0fe  web/src/tokens.css
```

## 7. Proposed capability ledger delta, not applied

Preserve G-A14-f's existing historical gap attribution/evidence. Append current-state correction dated 2026-09-28 only after independent review/landing: report intake now requests the posture route on mount, keeps prominent model-independent emergency help during pending/unknown/true and lowers only on successful explicit false; focused emergency help is retained until focus leaves. Permanent strip remains.

Proposed mechanism grammar: `route:GET /api/intake/safety-posture; packages.spine.api.app::intake_safety_posture`. This names the admitted Python/API mechanism; explain the frontend mechanism separately in capability prose (`web/src/ReportPage.tsx`) because the ledger mechanism grammar is Python/route based.

Existing Python witness candidates, for server contract only:
- `tests/test_intake_interstitial.py::Interstitial::test_a_closed_breaker_does_NOT_elevate`
- `tests/test_intake_interstitial.py::Interstitial::test_an_open_breaker_ELEVATES_the_safety_line`
- `tests/test_intake_interstitial.py::Interstitial::test_an_UNREADABLE_breaker_ELEVATES_fail_toward_open`

Those do not prove browser reading or rendering. The 15 new DOM cases plus independent browser evidence belong in the tracked evidence report and prose, not disguised as Python witnesses. Parent/door must decide the honest **AMBER** representation, with floor **UNMEASURED**, after reviewing which server witnesses it actually ran. No ledger/doctrine/checker changes by maker. Never claim GREEN, formal E* membership or AC-14/AC-7 completion from this unit.

## 8. Visual evidence and remaining limits

Maker did not install or invoke browser tooling. Parent is independently inspecting the final build on a read-only local static server, with missing-posture 404 deliberately exercising conservative guidance. Parent owns the server and screenshot evidence. Images/measurements to be appended with provenance when received; no unobserved browser/AT claims.

The automated harness is jsdom. Existing window.scrollTo not-implemented diagnostics remain visible in raw logs; axe coverage does not establish real layout, zoom/reflow, screen-reader comprehension or real keyboard task completion. The new focus witnesses show DOM focus behavior only. Unknown/pending/true deliberately share conditional emergency wording and do not claim an actual provider outage. Posture is sampled on mount, not continuously or from report response; an outage arising later is outside this specific read-on-load unit. Existing EmergencyHelp is static and usable even while the read hangs.

Dependencies: package.json and lockfile are byte-equal to the existing main worktree's versions (cmp exit 0). No installation/shared dependency mutation. Owned checkout node_modules holds symlinks to existing packages, while Vite cache/temp stay under the owned checkout. Parent asked to retain those symlinks/caches and final dist for the independent door, so they remain ignored; no resource needed by another task was removed. All maker-launched test processes completed. No maker server/container remains.

Work explicitly stops at prepared commits and report. Independent checker, visual completion as scoped, capability record, full required landing oracle and any external landing remain parent-owned.
