*Saved verbatim from the report of maker 9000 on F-1; nothing below this line is added or removed.*

# First controlled full-module result

Pinned source9389efe / Python3.12 / worker9003 completed at20:53:15.884908UTC, exit1: 57 tests in1469.079s, one failure, zero errors and zero skips. The five evidence files in `attempt-full-312-20261111T202845Z-16837/` passed the person-terms scan (`NEW 0`); source stayed unchanged.

The failure named C-W17 occurred at its **first line**, test851, inside `gh.cutc_ratify` at helper3262. The artifact POST returned a status other than201. Its exact status and body were omitted by the observer's redacted failure formatter. Login and whoami assertions were reached and passed before this POST. No handoff card had been created, no deliberate table lock taken, and none of C-W17's contention or post-release assertions ran. Earlier source hypotheses about its contention count do not explain this occurrence.

The actual ratification route (`api/console_api.py:3750`) can refuse for several reasons. Its connection context maps known SQL concurrency/operational errors to503, and governed constraints to409; domain and session refusals have their own paths. None is established for this failure. A focused unchanged C-W17 observation is being prepared to capture actual HTTP status, allowed error code, performer entry and safe exception SQLSTATE without raw response content. No bound or assertion will change, and the original red result remains intact. The Python3.14 full-module control has not started and remains held pending this diagnosis.

C-W21a/b/c passed. The C21 snapshot records nominations1–11 in input order, starts1–10, last queued, and the expected23514 `eh_budget` refusal at `_dispatch`; no contention, other failures or organ errors, beat14.903s. C-W7 also passed in this full run; its first child exited32 with one claimed generation1 attempt/permit and zero fake calls, followed by the unchanged recovery assertions. These establish those executions, not a cause for the original C21/3.12 or C7/3.14 failures.

All ten other targeted modules remain green,253tests per interpreter. F-1 has no final acceptance or READY claim. Accounting at20:55UTC: three units outside main, oldest about7h47m; one reviewed unit waiting about1h15m; nothing merged.
