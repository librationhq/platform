# D10 v2 — frozen candidate for fresh independent review

T0/off-cliff maker preparation only. This replaces the **rejected v1 guard
candidate**, not its history. The frozen v1 patch, product cure, reports and
captures remain unchanged. No live source, canon, Git state, gate, provider or
parked package was changed. Initial authority/safeguard/workflow enactment and
§22 work remain reserved.

**There is no landing approval.** The seven routine entries and four newly
proposed machine-context records have no reviews. No v1 approval is transferred
to changed v2 hashes or classifications.

`candidate.patch` SHA-256:
`8f3a3a1b22ef6a47945914a71d35bd5b7221aa80336b35c844a1e034efa56082`

It is a complete replacement patch against the live pre-enactment files; apply
it instead of v1, alongside the **unchanged** parent `product-cure.patch`
(`961f10d863a8a30dff329e862f7a5f8d8527a43fb57a766f653e927af9b9da5a`).
Both pass `git apply --check`; applicability is not enactment. The adjacent
source files and `package-candidate.py` are the exact patch inputs/generator.

## Changes and reasons

The extractor now performs a **conservative authored-source census**, using
TypeScript syntax without interpreting expressions. Runtime string/template
literals, regex source and fixed JSX text are inventoried wherever declared.
Types, module specifiers and comments are distinguished syntactically. Local
constants, interpolation, object/array binding, indexing, spread, enum values
and a local function named `sentence` cannot conceal their literal text.
One-letter and Unicode words are included. Numeric JSX entities are treated as
potential copy. No function spelling creates an exemption.

This route replaces the fragile local-flow interpreter. Extending that
interpreter began conflating real runtime state/object projections with copy;
closing each syntax form would have added more inference and implicit
exceptions. The conservative route costs a larger explicit classification
catalog, while keeping the extractor small and its invariant inspectable.

Each catalog entry binds **its own exact source instances** (TypeScript UTF-16
positions, line/column, kind and text), its derived count and the entire UTF-8
surface SHA-256. The guard derives those instances again. It rejects misplaced
counts, duplicate ownership and a new authored occurrence without its local
copy marker. W1–W6 each retain their single adopted source occurrence. A new use
of an existing machine value changes the source hash even when the literal
census stays unchanged; prior classification evidence then cannot be reused.

The four machine records classify exact code/data/metadata tokens against the
complete source context. They are **not automatically accepted exceptions**.
The three age() unit templates in each of Escalations and Quarantine are
existing visible machine values, explicitly outside A43's wording candidates
at A43 lines 124–135; they are not described as invisible code or newly
founder-ratified words. Their classification remains independently reviewable.
Other examples are CSS classes, endpoint/schema keys, code states and governed
lexicon lookup keys. Reviewing these records does not ratify the historical
shell/surface debts or grant permission to introduce hidden copy.

The same two feature/cure reviewers must explicitly approve the applicable
classification and its exact source context. Source edits, including comments,
require fresh hash-bound evidence; there is no new reviewer role. This is
additional evidence bookkeeping and a real maintenance cost. It avoids
silently carrying a machine classification into a changed rendering context.

Review identity now requires canonical path spelling, one normalized identity
header per report, normalized distinction from the maker, two distinct
identities, two canonical paths and two physical device/inode identities.
Every path component is opened without following symlinks; protected-name
checks happen before opening; evidence must be a regular file. Directory
file descriptors prevent a checked directory from becoming a followed symlink
between checking and reading. This checks record shape and byte binding; it
**does not prove independent human/agent events from typed names**. The actual
independent-review and door-identity controls remain necessary.

Existing Python presence, per-instance citation, forgery, surface discovery,
exact matching and census teeth remain. Node/TypeScript absence, invalid TSX
and malformed responses still refuse. The original explicit Node 22/npm CI
prerequisite is retained. No product cure, timed gesture, safety policy or
separate R6 amendment was changed.

## Exact evidence

All final guard runs used the root's checksum-verified **Node 22.23.2 on macOS
ARM64** and the existing **TypeScript 5.9.3** installation. This is not Linux or
GitHub CI qualification.

- `guard-output.txt`: **24/24 pass**, comprising the 16 existing checks, four
  syntax checks and four new attack/binding methods with multiple cases.
- `full-candidate-output.txt`: all **25 methods** ran; exactly **11 catalog
  subcases refused**, each for missing two semantic approvals. The other 24
  methods and all six founder entries/markers passed with the proposed A43
  appendix. The wrapper's success means *only the expected refusals occurred*;
  the candidate guard itself remains red.
- `reported-bypasses-output.json`: all six principal reported forms yield no
  words under frozen v1 and expose `Unreviewed words.` under v2.
- The standing tests drive wrong-entry count borrowing, same-literal new use,
  path aliases, symlinked files/directories, hardlink identity, two headers,
  normalized maker/reviewer aliases, source-digest changes, non-regular files
  and protected-path refusal before opening. The positive evidence fixture is
  plainly synthetic, temporary and never inserted into the actual catalog.

The final source census is **498 potential pieces**: CaseRoom 183, ConsoleShell
168, Escalations 69, Quarantine 78. Existing governed/docket pieces account for
175; the six founder plus seven routine entries account for 13; the four
machine records account for 310. These are source units, not 498 user-visible
sentences. `catalog-census.txt` records the measurement. Preparatory captures
are retained, but `guard-output.txt` and `full-candidate-output.txt` are the
final-version test evidence.

## Review and integration boundary

Fresh reviewers must judge the corrected mechanism and every proposed machine
classification, then supply actual source-bound semantic dispositions. The
catalog remains empty of approval references. `entry_digest()` excludes only
`reviews` to avoid circular hashes; source hashes and instances are inside it.
Ordinary review records use exactly one `D10-REVIEWER <identity>` line and:

`D10-COPY-REVIEW <key> <entry_digest> APPROVE classification-and-truthfulness`

For a machine-context entry, the purpose token is instead
`machine-classification-and-source-context`. Each reference supplies its real
reviewer, canonical path under `evidence/doors/`, and actual SHA-256. The tool
must never fill these with a maker's assertion or a synthetic fixture.

The census covers authored literals in its named files. Imported/runtime
behavior, computed output and semantic truth still require ordinary review
and behavior tests; source hashing covers a changed use within the bound file,
not arbitrary changes in imported modules. A machine classification cannot
authorize fixed wording hidden outside the census. This is not a whole-program
proof or language/UI/accessibility qualification. The full oracle, Linux/CI
checks, reserved enactment and §22 mirror/reseal remain outstanding. Root owns
those steps and any resulting integration work.
