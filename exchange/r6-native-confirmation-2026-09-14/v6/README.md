# R6 v6 — timestamp integrity and result focus

2026-09-14. **T0, off-cliff, exchange-only maker cure.** The current full patch
is `73f81f6cd9a3779e45c2c07ee4177723a4c6444a926474a0187188f8afdf89de`.
The five candidate files and source manifest are frozen alongside this report.
The [cure-only diff](cure-only.patch) isolates the changes from the earlier
[c0f690 candidate](../v5/README.md), whose complete files, manifest, maker
report and captures were copied byte-for-byte into `v5/` before any cure edit.
The earlier sixty-six green component cases did not establish these properties.

Reviewer two measured two impossible calendar dates being accepted as completed
closures: 2026-02-30 and the non-leap date 2026-02-29. Its unchanged probe and
refusal remain in `../reviewer-two-probe/` and `../independent-review-two.md`.
The root independently observed focus falling to the document body when the
native final button became disabled during a lost-response request. Pending
review preparation had the same disabled-control mechanism. These specific
findings prompted this cure; no unrelated feature or policy change was made.

The timestamp validator now checks explicit Gregorian calendar dates: year
1–9999, month length and the divisible-by-4/100/400 leap-year rule. Hours,
minutes and seconds are bounded; 24:00 and leap-second normalization are
refused. It accepts the platform's existing aware timestamp forms with zero
or one-to-six fractional-second digits, `Z` or numeric `±HH:MM` offsets below
24 hours. It rejects malformed or trailing content. It does not use
`Date.parse` to decide validity, normalize dates, transform the original
strings, or introduce a date dependency. This is the actual platform wire
subset, not a general parser for every ISO-8601 or Python timezone form.

Both the prepared review's `opened_at` and the final reply's `resolved_at`
use this check. An invalid review never offers confirmation; an invalid close
reply remains unknown, does not call the completed callback and does not
reread the queue as if a close had been established. Positive fixtures retain
leap days, positive and negative offsets and Python's six-digit fractions.
The check establishes representation validity, not clock synchronization or
chronological correctness across systems.

The shared primitive now gives pending preparation its own programmatically
focusable status immediately before Cancel review. Pending submission and its
refused/uncertain result share a focusable status immediately before Back to
edit and Cancel review. A layout effect establishes focus before paint when
the activated native button is disabled. Subsequent status text stays in the
same place. Recovery controls remain in logical document order; completed
closure still uses the parent's existing persistent status/focus.
Dismissing uncertainty still leaves the action locked and the unknown result
visible. Neither elapsed time nor an absent queue row authorizes retry.

The only added product words are adapter-supplied truthful status candidates:
“The contact-task review is being prepared.” and “The close request is in
progress.” They claim preparation/submission activity, not successful contact,
closure, delivery, authority or safety. Their proposed D10 classification is
routine factual status, subject to the same two independent classification
checks; no new founder permission question is inferred. The selected labels,
existing consequence and contact-claim limitation are unchanged.

The active reproduction script remains `../prepare.py` from this directory;
the versioned script copy is an archival capture, not a relocated runner.

## Named verification

[tests-06.txt](tests-06.txt): **109/109 cases passed in two files**, exit 0,
2.30 seconds on Node 22.23.2 and Vitest 4.1.10. The 43 added cases comprise
sixteen invalid inputs against each timestamp field, four valid inputs against
each field, and three pending-read/refusal/uncertainty focus/order cases.
The invalid inputs cover impossible/leap-century/month/day/year dates, time
and offset bounds, unsupported fraction precision, missing timezone and
trailing content. Previous tests and uncertainty/retry safeguards remain.

[v6-before-cure.txt](v6-before-cure.txt) ran the same final regression sources
against preserved v5 component bytes: 35 selected cases, **15 failed and
20 passed**, exit 1; 74 were not selected. Twelve failures expose calendar/time
normalization across the two timestamp fields, and three expose pending/result
focus. Tests were added and this run started before the component cures. This
is finite regression evidence, not a narrowed full-oracle claim.

[types-06.txt](types-06.txt): strict finite TypeScript check exited 0 with no
output. `git apply --check --whitespace=error` exited 0 without applying the
patch. Actual target baselines, including both absent new files, and three
finite support files still match the preserved manifest.

The maker ran no real server/database, full oracle, assistive technology or
browser session. The root owns the actual browser recheck; both independent
reviewers own their reviews and probes. The full oracle, fourteen other R6
paths, server integration, real landing door, and reserved design/authority/
safeguard enactments remain separate. No actual product, canon, index, ref,
remote, protected source or parked campaign package was modified.

**Ready for independent review of these frozen bytes; no maker landing verdict.**
