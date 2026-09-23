# Independent record-selection CSS review

T0/off-cliff, report-only. **No actionable source finding; suitable for root's native visual recheck.** I made none of this CSS and ran no tests, browser or services.

Subject `tokens.css` SHA-256: `fbc373833ffc1b7400173af3cd82cd9ba6b7bf2ddded01248bf2c961bcd4ce1e`. [BINDINGS.json](BINDINGS.json) records exact packet/body/host hashes. Mechanical comparison confirms the original `ef1be068…` prefix is intact and `tokens.diff` is exact.

The addition scopes styling to the record's labelled group and direct pressed-state buttons. The body's existing `Record type` group and `aria-pressed` values match those selectors. Selected controls receive both accent fill and an underline; unselected controls receive surface fill and a visible border. Both states retain equal border width, avoiding a selection-induced size change. The wrapping flex group and gap address the reported touching controls without fixed widths or DOM changes.

The existing focus-visible outline and offset remain intact. The underline supplies a non-color selection cue; actual focus visibility and forced-color behavior still require observation. Using the accessibility label as a CSS hook creates maintenance coupling, which README explicitly documents; the narrow three-rule addition remains understandable.

This is CSS-source acceptance only. Root must establish appearance, switching, spacing, wrapping and focus at 1280/390. Host ancestor matching was not independently re-read here. Contrast, forced colors, assistive technology, component behavior and complete accessibility acceptance remain unestablished, consistently with the packet's stated limits.

Stop recorded: review complete; root owns the native recheck.
