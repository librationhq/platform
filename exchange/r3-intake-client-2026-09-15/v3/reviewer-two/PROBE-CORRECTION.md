# Reviewer fixture correction

The first actual candidate01 execution passed 24 of 25 methods. The sole red was the final aggregate `vi.getTimerCount() === 0` in the affirmative-only UI timeout/retry case. All preceding request identity, receipt, abort, focus and no-automatic-call assertions passed.

The separately preserved `TimerDiagnostic.test.tsx` and `timer-diagnostic.log` instrumented actual setTimeout/clearTimeout calls. They showed two 30,000 ms confirmation timers, two clears, and extra zero-delay framework jobs; advancing zero milliseconds reduced the aggregate count from one to zero. This is not evidence of an uncleared 30-second product timer. The corrected independent method checks both actual 30,000 ms handles occur in clearTimeout calls, then drains the zero-delay turn before the aggregate assertion. Candidate01's original probe bytes and red capture stay unchanged.

A diagnostic-config setup command initially assumed whitespace in the include literal and raised AssertionError before running a test. The actual config was read and matched exactly; no subject source changed. Diagnostic execution ran one method, with eight skipped. The normal finite config now explicitly selects the two intended modules, excluding the diagnostic copy.

No subject/runtime/candidate-source edit occurred. This is a measurement correction in reviewer-authored fixtures, not a cure of the product.
