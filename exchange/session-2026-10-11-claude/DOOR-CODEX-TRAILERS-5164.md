*Saved verbatim by the Codex hand from door5164’s final report at 2026-10-16 03:39:22 IST; one save header added, report text unchanged.*

STATE: report-only independent static review; built none. T2 instrument cliff. Card and Vision pins matched. Frozen primary `9c329185bee65406…` and option `8c03dd058608da64…` matched. `M` names the maker’s preparation directory; `O` means `M/option-exact-source`.

I independently checked all 122 preparation-manifest entries, compared all 23 `before` files with engine object `4ef7625d493d…`, and regenerated both diffs exactly from their before/after bytes. The primary changes three files; the complete option changes six. Inherited manifests remain byte-equal.

**BLOCKING — B1: the proposed rollback deletes its append-only record.** `M/proposed-register.md:70–72` instructs removal of “this entry with its landing note.” Ruling 64(c) requires an append-only checker-change register; the repository’s append-only law also preserves history. Following this instruction would erase the record explaining the allowance. Revert the executable changes together, retain the historical entry and landing note, and append a reversal record. This is a concrete defect in the required rollback proposal.

Affected checks, before and after:

| Check | Before → complete option | Assessment |
|---|---|---|
| Session validation | Claude URL → closed Claude or lowercase UUID-shaped Codex thread URL | New supported form; full matching rejects suffixes, queries, fragments and newlines. |
| Author validation | Versioned-name regex → inherited versioned names or exact `Codex`, with explicit Codex pairing | Tightens malformed/type handling and rejects versioned Codex attribution. Other legacy versioned names remain accepted with Claude URLs. |
| Trailer rendering | Claude key and inherited address → validated matching hand key and corresponding fixed attribution | Revalidates at emission; both message lanes use it. |
| Generic commit trailer checker | Generic hand-session key presence → unchanged | Already accepts Codex; it does not establish session authenticity. |
| Tracked-tree email scan | Existing exemptions → **one additional exact path/full-email-digest pair** | Deliberate widening requiring founder approval. |
| Added-line email scan | Existing evidence prefix pin → same new exact source pair | Same byte/path boundary as the tracked-tree guard. |
| Carried-report scan | Existing inherited attribution exception → unchanged | Codex identity in evidence remains refused. |
| Exemption contents witness | Three pinned tables → additional separately pinned source table | Existing assertions preserved; no test removed or weakened. |
| Sealed paths, append-only checks, digest checks and gate selection | Existing behavior → unchanged | No new bypass found in these surfaces. |

Relevant code: `O/tools/landing/manifest.py:18–43,107–114`; `O/tools/landing/texts.py:223–231,378,506`; `O/evals/check_landing.py:243–246,685–705,783–793,901–915`; `O/packages/spine/tests/test_fictional_register.py:223–259,1574–1578`.

**No unmentioned executable bypass found within this static review.** The new digest equals the complete visible source literal, which occurs once in the option snapshot. Neither scanner normalizes case, domain, prefix, substring or path aliases. Git-derived paths cannot be redirected by diff content. Duplicate valid exemption rows are idempotent; malformed table unpacking or an unreadable register drops exemptions, making scanning stricter. Unknown internal tags grant no exemption. These conclusions follow from inspection, not executed mutation controls.

The separate source table is justified by scope: using the existing prefix table with a filename would also admit filename suffixes. Existing sealed-record and telephone-record tables do not supply this supported source-email mechanism. The proposal correctly discloses its departure from the older literal-pin rationale (`M/proposed-register.md:36–43`).

Advisories and verification limits:

- Eight test definitions are added: four engine, three checker and one register test. The existing contents witness gains its source-table assertion. Runtime remains unrun.
- Do not describe every test’s failure on `M/red` as meaningful red-first evidence. The carried-report test reads the absent new constant before reaching its intended guard (`O/packages/spine/tests/test_landing_engine.py:807–813`); malformed non-text cases can encounter the base validator’s `TypeError`. `guard-before` retains the new constant and is the appropriate source-exemption red stage.
- Missing-register coverage already exists; explicit malformed/duplicate source-table and invalid-tag mutation controls are not supplied. Add or capture them before claiming those boundaries dynamically verified.
- The new push targets the fixture’s temporary bare repository (`test_landing_engine.py:777`), with file-only Git transport enforced at lines 40–43 and 330–333. No production remote act was added.
- The installed native binary matched the recorded digest and contained the recorded attribution instruction. That establishes the local binary evidence, not a served model/version; the implementation makes no such claim.

Still owed: correction and independent recheck of B1; runtime clearance and genuine targeted evidence; founder approval of the exact source allowance and its digest-versus-literal tradeoff; subsequent landing authorization and normal gate/CI on the actual base. Neither this review nor the preparation grants an allowance, runtime approval or landing approval.

REFUSED
