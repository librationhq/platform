# Bounded database-instrument review — evidence accepted

No remaining objection in the reviewed harness/cancellation scope. The P1 in
`b0af236a…` is closed by source reasoning and the preserved **modeled** regression:
the predecessor passes 3/8 conditions; successor `5b3bdd71…` passes 8/8, including
TERM/KILL, final reap, scratch removal after modeled group exit, labelled disposal
and recorded cancellation/failure. Embedded parent results equal the separately
written results. This is not an actual OS-signal experiment.

Final runner `3ebadb8c9d8fb95c5cbc15fe30824b582bfd002365e90ea3f675f2d3a1817906`
differs only by seating manifest
`831786739a33f5759c260dbd0d965d696392de661fc01b4b4571f93cc1012066`.
I independently verified all 143 named file hashes, unique paths, all 13 bound
imports, and all 125 ordered SQL inputs. The first 123 equal the previously
reviewed historical selection; the last two are the exact proposed checkpoint
schema and disposable grants. These checks executed no candidate or service.

I then read the complete `dbtest01` result, child result and test log. Exact
hashes are recorded in `DB-INSTRUMENT-DB-EVIDENCE.json`. They report **10/10,
zero failures/errors/skips**; all 13 loaded-module hashes match the manifest.
The parent applied precisely the manifest's 125 SQL files and recorded unchanged
inputs, complete final drift checking, child exit 0/reap, worker 4332 removal and
scratch removal in 17.516 seconds. No interruption occurred in this database run.

The named passing methods cover system-only fold/checkpoint/export round-trip,
mixed-chain card-anchor requirements, exact-head refusal after appends, legacy
versus explicit tenant export, tenant-context refusal, nonsuperuser RLS, schema
constraints and insert-only behavior under application privileges and admin
replica mode. The interleaving method concerns a captured prefix while another
connection appends/anchors; it is not simultaneous-load or stress qualification.
This review checks recorded outcomes and bindings; root reviewed the ten test
definitions. I did not repeat execution or broaden the test-adequacy review.

The evidenced scope is actual fictional PostgreSQL, candidate producers/exporter,
public fold and a local test TSA. It does not establish current-migration
integration, a member API proof journey, production TSA/external custody, latest
head witness distribution, or platform completion. Earlier source limitations
and reports remain intact. No harness or candidate source was changed by this
reviewer; no database, container, test or browser was operated by this reviewer.
