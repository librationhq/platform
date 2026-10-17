# 5417 — Static npm audit preparation

**Prepared, not run.** T2 off-cliff. The exact manifest copies, isolated empty configuration files, native/source identities, one fixed configuration-observation vector and one fixed npm-audit vector are now reviewable under this directory. No npm/Node execution, target imports, test/build/install, network, Git, process/resource/host change, dependency repair or publication occurred. No capture adapter, qualification, adoption receipt or audit result was fabricated.

Read the complete [COMMAND-PLAN.md](COMMAND-PLAN.md) with [INVOCATION.json](INVOCATION.json). Those two files define the candidate; the JSON gives exact absolute argv, cwd, environment and deadlines. The next finite step is review of a narrow configuration-observation consumer using the existing unchanged capture core. Network audit remains UNRUN with the specific prerequisites below.

## Exact inputs and prepared files

The two original manifests in `records-landing-pr341-correction-2026-10-17-r1/web` were read and hash-checked, then copied exclusively into `5417/audit-project` without transformation:

- package.json — 699 bytes; SHA256 `76a5b902b93edc8d79981a0d63c3bdd1825615fcf81a8c99b9605206dc5394ca`.
- package-lock.json — 97,995 bytes; SHA256 `b30a76703eeea7bfed2cfbe86d07b469f69c5982fbf2c4df32f0d558372310ad`.

Total copied manifest bytes: 98,694 = 699 + 97,995. New user/global npmrc files are empty. Separate private HOME, temp, inspection cache/log and audit cache/log directories were created empty. They are preparation artifacts, not runtime observations. Original sources and PR342's frozen tree are unchanged by this task.

The captured 5377 inspection actually observed Node v26.0.0 and npm 11.12.1. Current file inspection matches its Node/npm entrypoint pins and the installed npm package's 11.12.1 version field. Fresh execution under the new isolated environment is **not** qualified by those historical observations. The npm CLI shim is only 54 bytes: its hash alone is not the complete npm implementation. INPUT-IDENTITIES binds the inspected implementation files and explicitly limits that claim.

## Concrete implementation facts affecting the plan

1. **No Quick Audit fallback was found in this installed audit implementation.** `@npmcli/arborist/lib/audit-report.js:#getReport` makes the bulk advisory request, catches failure into `this.error`, and returns null. `lib/commands/audit.js` invokes the error handler; the error helper reports the failure. This differs from the general npm documentation cited in 5411, which describes an older/general Quick Audit fallback carrying the full lock/runtime metadata. The plan preserves that distinction and forbids adding a fallback or a second command.

2. **One invocation may make several registry requests.** Bulk submission sends dependency names and distinct versions; the installed preparation excludes root/link nodes. Meta-vulnerability calculation can request package metadata and writes its isolated cache. No application source is included by that bulk-object construction. Lock URL inventory: 190 resolved entries / 188 distinct URLs, all HTTPS registry.npmjs.org; 191 package entries includes the root. These are defined lock counts, not a reconstruction of the historical 168 audited packages.

3. **The exclusive destination boundary is unresolved.** `npm-registry-fetch` does not forward a redirect policy; `make-fetch-happen` follows allowed redirects, with minipass-fetch's default 20-hop limit. A registry URL flag therefore does not enforce that every request remains HTTPS registry.npmjs.org. The redirect logic can retain the POST body for 307/308. No host change, proxy, generic interceptor or npm patch was built to conceal this gap. The candidate cannot presently claim that strict boundary.

4. **Remediation completeness is not guaranteed by exit/JSON alone.** The installed meta-vulnerability calculator catches packument-fetch errors and substitutes an empty metadata result. The plan therefore requires raw stderr/log/request accounting and a separate UNKNOWN or incomplete disposition where metadata requests fail or cannot be established. It never labels an error response clean.

5. **Effective config is still a runtime prerequisite.** Explicit user/global config paths, CLI prefix, empty project area, isolated HOME and a fixed environment prevent ordinary inherited configuration by construction only if those exact inputs remain true. npm still loads its builtin config, currently the public `prefix = /opt/homebrew` line; it is pinned. `npm config list --json` hides some sensitive fields, so omission of a token from its output cannot prove absence of authentication. Actual config plus source isolation must be read together.

## What is reused and what still needs a new review

The complete relevant 5377 root wrapper (279 lines), observation source (109 lines) and command plan were read. The unchanged 5249 round3 core (197 lines), 5172 quiet instrument and 5263 native qualification were read. The plan keeps their direct-group scope, exact Python environment/flags/original handlers, retained signals, bounded cleanup/reaping, source/native pre/post checks, complete raw capture, provisional-terminal distinction, error debt and one-shot artifact rules. It does not rerun or expand ancestor qualification.

5377 itself cannot execute this candidate: its command selector is fixed to its records ceremony and its result predicate requires child exit 0. No selector, receipt or old directory was repurposed. A narrow audit consumer is still owed; it needs independent ordinary/bypass review under R64b/89/123 and real root adoption. A vulnerability exit 1 must be represented as **findings present with complete capture**, never silently admitted as a passing dependency gate. The before/after guard accounting is in CHECK-BEFORE-AFTER.md. No executable source diff exists because no executable source was changed.

## Recommendations and precise remaining dependencies

**First:** review the concrete isolated configuration-observation vector and its narrow capture binding; obtain and independently read the actual config result. Resolve the exclusive destination restriction using already authorized, demonstrated capabilities before one network audit. Confirm whether native/npm source population and request-error accounting are sufficient for the stated claim. Then perform exactly one captured audit with fresh quiet/load, original/copy hashes before and after, and explicit semantic result classification.

**Second:** retain this entire audit candidate unrun and proceed with independent product work while preparing the separately reviewed dependency patch identified in 5411. The security debt and missing exact audit enumeration stay open; source-level patch preparation cannot claim successful audit or real-use qualification. No relaxation of a founder boundary is proposed by implication.

Native/config observation, destination containment, complete request-error accounting, the new fixed consumer's ordinary/bypass review and actual root adoption are pending. No new framework is needed to disguise any of them. This bounded handback is intentionally honest about not being executable yet.

## Read extent, integrity and stop

5411 FINAL-TEXT and its input/supplement/output/web-source metadata were read whole; its already derived lock observations were used through the pinned source lock and own current JSON projection, not a runtime import. Local rules read for this task: R64, R89 and R123 excerpts; door/Card/Vision pins and laws retained from the immediately preceding 5411 investigation. No new claim of whole-campaign reorientation is made. The first combined 5377 manifest output clipped; no conclusion relies on its unread tail. Relevant native/input rows were extracted from the whole JSON and decisive source files/records were then read separately. The guessed `@npmcli/arborist/lib/arborist/audit.js` file does not exist; it was not treated as evidence, and no outcome depends on it. Some npm internals were read as focused source intervals/searches; INPUT identities hash complete files without implying every byte was semantically read.

No protected file, real credential, hidden test, user npmrc or private person-data was accessed. No audit JSON was invented. Outputs and both original/copy manifests are rehashed in OUTPUT-IDENTITIES; the manifest omits its own recursive hash. All runtime stages remain UNRUN. **STOP.**
