*Saved verbatim from the report of maker 9000 on F-1; nothing below this line is added or removed.*

# Separate C-W21a observation

The unchanged single C-W21a test passed on Python 3.12 / own worker9003 at 20:17:28 UTC, exit0, one test in169.236s including setup. Evidence: `attempt-20261111T201435Z-95613/{manifest.json,run.log,result.json,beat-before-cleanup.json}`. The four files passed the person-terms scan (`NEW 0`). Source remained clean at9389efe; the observer's eight source pins matched.

The observed beat took17.002s. It discovered all11 episodes, nominated them in input order, started the first10, left the eleventh queued and counted exactly one cap hold. There were ten accepted fake calls and ten permits, no contention, no per-row failures and no organ errors. This is evidence of this run's normal behavior. It does not explain the original full-module selection discrepancy or erase its failure.

The current host load read shortly afterward was104.37/136.51/138.54. It was not measured at the original failure and is not causal evidence. A requested read of only our test-container stats found worker9003 already absent after cleanup; it yielded no usable load sample. The observed test added pre/post read-only snapshots and nomination capture, as disclosed by HARNESS.md.

Independent bypass requirements are in `../bypass-review/DIAGNOSTIC-REQUIREMENTS.md`: complete the separate C-W7 observation, then one controlled full-module run per originally failed interpreter if both isolated cases pass. Preserve all original failures and classify any recurrence from measured evidence. An unexplained original result must remain described as unexplained.
