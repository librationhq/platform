The frozen REPORT.md's first finding cites adjacent lines incorrectly. The
coercing allowed-state check is at candidate reportSubmission.ts **line 36**
(not 37), and retention of the unvalidated original admission_state is at
**line 47** (not 49). The code quoted, reproduced behavior, P2 finding and
REFUSED verdict are unchanged. This correction preserves the report and its
original evidence bindings.
