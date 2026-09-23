# Independent member-record adapter review

Reviewer: `/root/member_binding_review_one`, nonauthor of the adapter and maker tests. T0/off-cliff exchange-only. The exact candidate is approved for bounded preparation; no unresolved implementation finding arose in this review. One documentation-reference mismatch remains explicitly recorded below.

## Behavior reviewed

The adapter sends only kind and bounded opaque cursor to the same-origin read route. It uses the browser's existing cookie mechanism; expected tenant/member/session scope remains local and must equal the returned scope. It owns no login, identity registry or server authorization. Expected scope is copied and frozen before transport, preventing caller mutation from changing the pending read's comparison.

The response parser constructs new, closed, frozen projections. It preserves recorded/absent/unavailable disposition states, withheld/unavailable text, approved guidance, supported lifecycle and bounded channel/delivery values. It does not accept hidden fields or unsupported comprehension claims. All backend-emitted shape branches reviewed are represented; the 20-item, 20,000-code-point guidance case with JSON control-character expansion is accepted unchanged by the carried regression. The three-million-character bound is checked after downloading text; it is neither streaming memory control nor a server completeness guarantee.

UTC date validation preserves microseconds. Receipt accepted time is checked against the entry cutoff, while later disposition timestamps remain live and may follow the read-start clock. No client freshness threshold or historical-snapshot inference was added. The cured backend and composed app hashes match the adapter's references; this transport review does not requalify their ownership/audit implementation.

Cancellation is checked after fetch, body read, projection and the final awaited race. Supersession rejects an older generation, including the same scope. The pending cancellation owner is cleared only by its own finalizer. Abort/timeout can settle even when transport ignores its signal, with fixed error text and no failure-response body read. Already fulfilled results cannot be retrospectively withdrawn. Caller integration still must cancel and clear displayed records on context pause/change; that UI integration is not present here.

Only generation, closed state and a pending cancellation function remain in the reader. No records, browser storage, credentials or logs are persisted by this source. Type-only session imports do not add a second session runtime.

## Independent verification

I read the source, tests, backend contract and cured endpoint, and mechanically reconstructed `implementation.diff` to confirm it exactly represents the candidate source. Seven maker source/test/config inputs were copied unchanged from `candidate03/inputs` into this review's isolated fixture. Three reviewer probes and two explicit finite review configs were added only here; no maker artifact was edited.

The independent cached Node/Vitest run passed **25/25 tests: 22 unchanged maker cases plus three reviewer cases; zero failures or skipped cases. TypeScript exited 0.** All seven frozen inputs and all ten local inputs remained unchanged. Commands and logs are in `run01/`; explicit `--configLoader runner`, one worker and a 60-second per-command limit were used. No API, database, native browser, server, install or actual-network test ran.

The new probes establish:

- A decoded old-scope page is rejected when a new-scope read supersedes it at the final return boundary. The old finalizer leaves the successor's cancellation handle intact; cancellation rejects that pending successor and a subsequent read remains usable.
- Caller AbortSignal cancellation at the decoded final return rejects without leaking its reason.
- One-microsecond ordering is enforced without rejecting a valid disposition observed after read start.

Maker baseline artifacts were inspected, not rerun: the final-return baseline executed one failing test with 20 unselected/pending; the page-bound baseline executed one failing test with 21 unselected/pending. Those pending entries are not counted as executed tests. Maker candidate03 records 22 passing tests.

## Documentation-reference follow-up

`sources.json` names backend README hash `b9fbd3cbe5411c833adbce2eed3fa3d39460d4543e3dba8f686716e2e00520e0`; the README now hashes `90dd3169028fbdffa4bd38f6e65353998339e1d3b2fc415da5b771ef3d29d7f8` after its appended assembled-successor note. The response contract and code bindings remain consistent. Record/rebind that exact documentation successor before a manifest-enforcing composition consumes this reference. This metadata follow-up is not a reason to rerun unchanged code tests, and this report does not claim every reference matched. The mismatch was reported to root during review.

## Exact targets and limits

| Artifact | SHA-256 |
| --- | --- |
| Adapter | `99d2e5a344278740797142f398fb0793a54e8addf79e0065bab15ff2bf868929` |
| Maker tests | `153dbc295fdb77db7f9e65e9aebeed40503880e78a59ab52c485ac2698a8958e` |
| Implementation diff | `5d6880cdaea61ea7a0ccc4c7c7f698bef756d09c8dd700a05fc25f9c18820c10` |
| Backend endpoint | `0deb56f9185dea033b9324b4c55176e2e94346b6fa6688b630fe94fa39db8535` |
| Composed app | `619dfc007bb6b1739434bf4c7ba84f3070d8c756cc3dd5bf745cdec5a92747eb` |
| Independent run results | `974aec9a6e198db65ec5df7079f23f289dc80ab2d6d0e9dc07b87f97e083eb1c` |

`EVIDENCE.json` includes the reviewer probe hash, every local input, original reference comparison and maker/independent result hashes. This is prototype-transport evidence, not actual client/server integration, current-session authority proof, native cookie behavior, rendered UI, redaction or complete own-record journey acceptance. Inherited backend retention, notice-source, audit/sealing and unfinished journey limits remain. No peer report, protected/parked source or stopped investigation was read or advanced.

APPROVED FOR BOUNDED PREPARATION
