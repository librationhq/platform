# Record selection styles — prepared only

T0/off-cliff, exchange-only CSS successor. [`tokens.css`](tokens.css) preserves
the complete original `ef1be068…` prefix and appends three record-scoped rules;
[`tokens.diff`](tokens.diff) shows the exact addition. Source/body/host bindings
are in [`STYLE-INPUTS.json`](STYLE-INPUTS.json).

Reports and Notices receive a wrapping flex group with a 0.5rem gap. Unselected
controls use the existing surface/text/edge tokens. The existing
`aria-pressed="true"` selects the accent fill and an underline, so selection has
a non-color cue. Underlining uses ordinary text decoration rather than a
background or shadow that forced colors may suppress; no forced-color override
is added. Native semantics, focus outlines, labels, state and backend stay intact.

Selectors deliberately target the existing “Record type” group inside
`.member-record`. Renaming that group requires updating this narrow selector.
No other controls are restyled, and no live native packet or input was changed.

Root should independently review the source and measure selected/unselected
appearance, gap, wrapping and native focus at the previously observed widths,
including switching the selection. Forced-color rendering, contrast and
assistive-technology acceptance remain unestablished. No test, browser, API,
database, service, container or installation was run by this maker.
