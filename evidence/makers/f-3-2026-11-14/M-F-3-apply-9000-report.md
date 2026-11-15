*Saved verbatim from the report of maker 9000 on F-3; nothing below this line is added or removed.*

# F-3 isolated migration application

The pinned candidate apply harness completed on Python 3.12 with exit 0, 2026-11-11T19:28:00.848432Z–19:37:14.935978Z. The command's terminal result is recorded in `runs/apply-isolated-1.json`; raw output is `runs/apply-isolated-1.log`. All ten candidate source paths were checked against v3 before execution; the ordinary independent reviewer rechecked 10/10 after execution.

The log applies all 135 migrations, checks live catalog and row-security behavior, and ends `db-apply: GREEN`. Its new 0135 probe finds eight fictional role grants visible to their own campus as the application role, none to another campus or empty context, a cross-campus write refused by row security, a fifth role refused by its named role check, and a shield seat refused by the fictional enclosure while an approver is admitted. The anti-witness covers 88 relations. These are the existing harness's actual assertions, with the documented limits of its superuser migration posture; no real campus or consumer authorization is established.

Execution used the independently reviewed outside-tree wrapper at SHA-256 `40005cb0a12fbc342acb538a21cd1f52f2eba1f8235aa4bd7af81956d4522bb7`. It selects own container `spine-scratch-pg-9006-f3`, skips the initial name-based deletion, and binds final cleanup to the validated container ID returned by successful creation. All SQL, migrations and product assertions are unchanged. This is a deliberate isolated invocation, not a byte-identical invocation of the original command. Prior wrapper review findings and cures remain in `../bypass-review/`.

After terminal exit, root queried Docker for that exact container name; the command exited 0 with no rows. The owned scratch container is absent. Root also independently parsed all 24 successful targeted raw logs: twelve modules and 140 tests on each of Python 3.12 and 3.14, terminal OK. The two pre-test Docker-permission failures remain preserved.

The product clone still has exactly the ten staged candidate paths. No final reviewer verdict, committed source checkpoint, full landing gate, PR or landing is asserted by this maker integration result. Accounting at 19:37:56 UTC: three units outside main; oldest 6h29m; final review-to-main has not started.
