# Overflow classification v2 — caller validation cure

2026-09-15; T0/off-cliff; exchange-only. Maker:
`/root/holds_independent_review_two`. This is a frozen maker successor, not an
independent approval, production privilege change, or landing.

The classification candidate added reporter type validation at submission and
drain, but Quarantine preparation still removed that field before calling the
same validator. An unchanged malformed reporter could therefore receive a
confirmation review and then deterministically fail confirmation. This successor
passes the complete effective payload to the existing validator. It preserves
the guard hiding non-string channel/tier claims, original stored payload,
private review binding, final artifact verification, and preparation without
admission or capacity reservation.

## Exact candidate and scope

| Artifact | SHA-256 |
| --- | --- |
| Predecessor source manifest | `e72ed9d49a3f1be1806f9f7df5412f7ec028b76358022cf92595a0b0fcb2562d` |
| Predecessor patch | `176940266940317b10b97424c21800fbe405071a705afe38024efb5a6d747a3d` |
| `source-manifest.json` | `f120e061f59df308751fce696b51697b28d7891c142fc43f671c3c919efeacec` |
| `candidate.patch` — own two-file successor | `b9bad042dfe2a7066ab48a4cca2388b21d7ce7fb8b2da7ef6b13a080fcbf228c` |
| `cumulative.patch` — three files over common61 | `4b0d6b9baa623df462cb4097b7f1571a751bf3a35e850b8d0ffbc6d5d52f9713` |
| Candidate `console/quarantine_review.py` | `09e943ed76908ddd8f88b6948d5315587d7261eadc934f77dffc64e49385e2eb` |
| Candidate `tests/test_overflow_error_classification.py` | `16bfaccdffc0483a4ecd3999534364f69de3333ec7d38733741f72e6a695eae3` |
| Inherited, unchanged classification `intake/damper.py` | `f33ae4339dd5a960e47981c1a0344b21350aa4515025c42828e71ed3827ac039` |

The own runtime delta is exactly one line in `effective_payload`:
`damper._validate(**payload)`. No duplicate validator, normalization shortcut,
new diagnostic sentence, or permission is added. Invalid falsey types remain
invalid; they are not converted to an invented anonymous identity.

The cumulative base is common61 dispatcher/session manifest
`b72e9e4e9f1c799b73aeb2c76fd93095fae0c3f7329efb028563895b0207df11`.
The cumulative three targets are damper, quarantine review, and the ordinary
classification test module. The selected API remains common61's API; no
unreviewed Quarantine tenant-owner change is promoted. The successor selects62
files and compiles59 Python files. Both patches reconstruct byte-for-byte with
zero fuzz or offset. `source-verification.json` records these checks.

The old seven-method regression file remains a byte-identical prefix. The new
three-method `QuarantineReporterValidation` class is appended, imports the
established fixture module by qualification, and explicitly starts its own real
database. Standard module discovery finds10 unique tests, with no imported
foreign TestCase duplication. No full scanner or checker module ran.

## Root cause and actual red/green evidence

I read the specifically assigned reviewer ONE refusal report
`../reviewer-one/REPORT.md`, SHA
`e9579efa5ea541338e4f43ab8421b8082f39f4c1f4fa4e369ea59f774804f2a8`,
and verified its evidence manifest SHA
`a68f2b5aea1cee9bce6d0b350581c2a6cfb623a71db2e24c945b8d4e83e0dd7f`.
Its R1 identifies this deterministic caller mismatch. The parent supplied the
second reproduction. I read neither reviewer's probe bodies and copied neither
reviewer's tests. The three new methods are my authorship; the reusable fixture
helpers and prior seven classification methods retain their existing authorship.

I added the ordinary regression and ran it against the exact refused
classification base before making the runtime change. The frozen failed run is
retained in `baseline01`, including its actual200 review bodies and commitments.
No failed run, prior report, or predecessor code was rewritten.

| Run | Executed result | Input and cleanup checks |
| --- | --- | --- |
| `run.py --output baseline01` | 3 methods; 9 failure records across2 methods; 0 errors/skips; 17.631 s unittest | 285 inputs unchanged; no unbound repository import; owned worker removed |
| `run.py --candidate --output candidate01` | 24 methods pass; 0 failures/errors/skips; 77.069 s unittest | 290 inputs unchanged; no unbound repository import; four owned fixture lifecycles cleaned |

The red method exercised eight malformed reporter values already stored before
preparation: `False`, `0`, `[]`, `{}`, `True`, a finite float, a list containing
a fictional private marker, and a dictionary containing that marker. All eight
wrongly returned200 reviews on the base. The recovery method independently
failed at its malformed initial preparation. The five lawful controls already
passed on the base.

The same three method bodies pass on the successor and establish:

- Malformed reporter preparation returns409 with exactly the existing generic
  validator diagnostic, no review artifact, no private value or added private
  JSON fields, and no state changes. A real backlog remains untouched, and a
  submit-report trap confirms preparation never attempts admission.
- Null, empty, whitespace, invisible-only, and lawful visible reporter strings
  retain their existing behavior. Preparation is read-only; final admission is
  successful; anonymous cases land as null and a visible string is trimmed.
  Original stored source JSON remains unchanged.
- Repairing the same rejected row allows a current review. A subsequent unseen
  lawful reporter change still invalidates the old artifact despite an unchanged
  public target. A newly prepared artifact then admits once; repeating final
  confirmation refuses, leaving exactly one report and one re-admission event.

The candidate run also executes the unchanged seven classification methods and
14 selected existing Quarantine methods: nine review/receipt/binding/preparation
methods plus all five existing privacy methods. They preserve non-string
channel/tier privacy, visible-string diagnostics, private validation secrecy,
expired-session refusal after an actual row wait, exact admitted and overflowed
results, private commitment changes, no preparation drain, and rollback after
receipt/producer faults. `candidate01/results.json` lists every selected ID.
These are24 ordinary methods, not24 independent reviewer challenges. The seven
classification methods use their existing nonowner application-role fixture;
the Quarantine HTTP methods retain their existing legacy connection fixture.

## Diagnostic classification and limits

The exact text is `reporter_ref must be a string or None`. It already appears in
the predecessor validator and final409 detail; v2 allows that same fact to reach
the preparation409 detail before a review is offered. It names the contract
field and permitted types, not a stored value. The response remains only a
`detail` object; no private source field is added to the queue, review, or result
projection. No new sentence is authored by this runtime delta.

Under the user-selected public
`~/Work/libration-campaign/BUILDOUT-WORDING-DECISION-2026-09-14.md`
Boundary lines38–48 and Related line66, I classify this surface as an existing
neutral technical explanation of a measured input limit. It changes no
authority, access, anonymity, retention, or recipient instruction. Internal
diagnostics are not generally entitled to exposure. Both independent reviewers
must assess this specific classification and truthfulness; the initial reserved
wording/guard enactment remains reserved. No founder ratification is attributed
to these maker words.

The list's existing source-based `readmittable` projection remains unchanged.
This cure does not turn that projection or a prepared review into a universal
promise of admission. Capacity and live input checks still happen at final.

Runtime used Python3.12.14 at
`/private/tmp/libration-r6-py312-olh27u7l/bin/python` and cached PostgreSQL18 image
`sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`.
The exclusive worker was `spine-intake-test-pg-4319`, loopback9820, label
`overflow-caller-cure-20260915-4319-c68f34`. Absence, port, and exact image were
checked before use. Starts used no-pull,1GiB,2CPU,256PIDs; removal checked the
label and removed only the owned container plus volumes. Final absence is
recorded. Inputs were bound before execution and not edited during either run.

The inherited fixture-only overflow DELETE grant is explicitly counterfactual
and confined to the classification tests. No production grant, schema amendment,
current-migration, tenant-owner HTTP, real pooler, full Quarantine journey,
retention/shred, or broad intake qualification is claimed. No protected parked
package, vault/hold-close, sealed/founder, custody, provider, account, or spend
surface was accessed. All authoring stays under this v2 directory.

The investigate method was applied through reproduction, code-path analysis,
the smallest verified cure, and ordinary red/green regression. The task's
explicit scope superseded global skill telemetry/history writes and a full
repository suite. The relevant lesson is recorded here: a shared validator's
expanded contract must reach every deterministic preparation caller without
discarding private fields merely to avoid reflecting them.

Maker status: DONE for this bounded successor. Independent reviews and root
composition are the next work; I cannot approve my own cure and stop here.
