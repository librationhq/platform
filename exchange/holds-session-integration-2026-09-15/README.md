# Holds and session integration

T0/off-cliff, exchange-only. The reviewed Holds v2 source map already includes
the accepted dispatcher/session composition. Root verified that its four
explicit targets are the only differences from that common61 parent: only
`_holds_review_or_act` changes at runtime, three ordinary test files change,
and58 inherited selections remain equal. The final selection contains62 files.
This packet adds verification; it makes no new runtime edit or duplicate source
map. The earlier frozen status text is historical, not a current refusal.

Both nonauthor Holds reviewers approved the cumulative four-target patch
`520c43cbdde1494f6bc9c42b8923fc6d560a387071af1e1bf54ffcce5f071e5c`
under source manifest
`0a9708b80be1fcf9f667dc9e24d3c17dbe4dcb99d9cc2fa3279a56a0e50dc054`.
Root read both full reports and verified their12 and14 evidence bindings.
Reviewer ONE independently ran seven PG methods; reviewer TWO ran five.
Those reports qualify this delta, not its entire ancestry or a landing.

Root's integration run passes **5/5 selected methods**. Each begins with the
real password login, then uses the real server signer to issue the same
operator's UUID as a URN. These are existing Holds transaction methods selected
through an explicit probe subclass, not five new ordinary gate methods. They
exercise the three acts, actual lock waits with current-session refusal,
corrupt-result rollback, real deferred `card_hold_i5` failure, an unmapped
deferred `XX000`, and successful recovery. Each pooled method returns one
physical application-role connection idle, with empty tenant/owner context
and its original statement timeout. No malformed-token or wider claim-schema
qualification is inferred.

`run01/tests.txt` and `results.json` record17.784 seconds in unittest and18.071
seconds including cleanup. All286 bound inputs remained unchanged. Python
3.12.14 and the existing pinned PostgreSQL image ran against the historical127
fictional schema. Exclusive worker4320/loopback9821 used no pull,1GiB,2CPU and
256PIDs, with absence/port/image preflight and ownership-label-checked removal
including volumes. The fixture was absent afterward.

No current migration/P0 composition, real server transaction pooler, complete
role/zone/purpose authority, full oracle, landing or deployment is qualified.
Freeze and quarantine changes are excluded. Product/canon, Git/index/ref/remote,
protected sources, parked packages and reserved founder actions were untouched.
