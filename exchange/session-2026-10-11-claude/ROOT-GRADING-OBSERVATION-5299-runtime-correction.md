Correction to OBSERVATION-RUNTIME.md timing sentence: the hand-entered 9.97 and30.41 values are withdrawn; they did not specify or correctly calculate the boundary. No test/source/evidence bytes change. These values are derived from actual LAUNCH UTC and preceding TERMINAL ended_epoch values:
{
  "work_launch_utc": "2026-10-16T23:59:36.433085+00:00",
  "quiet_ended_epoch": 1792195146.339154,
  "load_ended_epoch": 1792195166.450824,
  "launch_minus_quiet_end_seconds": 30.093930959701538,
  "launch_minus_load_end_seconds": 9.982260942459106
}
Both remain within reviewed freshness limits. Original report is preserved.
