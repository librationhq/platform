# Prospective report-first layout correction

T0/off-cliff, fictional exchange-only preparation. Final target: **candidate05**. The report heading now belongs to one host `<main>` and remains present during session checking. A compact session region offers native optional Sign in disclosure; credentials no longer lead the initial page. Session controls remain siblings outside the report-body-only `reportRegion`.

The existing owner/session/phase focus logic is byte-identical. Errors, checking/recovery messages and identity-changing-action warnings remain visible in their applicable states. Opening or closing sign-in does not change the report owner or scope. Closing clears the existing password state; closing activation also clears it before a queued native toggle event can be coalesced with a quick reopen. Native disclosure activation itself is not overridden. No new neutral product copy was needed: existing action, optional-sign-in, warning and report wording were reused.

`ReportPage` now renders the report body; its heading and identity description moved to `MemberReport`. The checkbox stays native, with its unchanged text in a grouped clickable label; checkbox/radio controls are excluded from text-field geometry. Secondary identity/separate-report actions retain focus outlines. The header uses the same content width as the report. No CSS order changes, placeholder own-record links, VisibilityWitness, controller changes or safety/help/privacy/receipt wording changes are included.

The separate `--lb-control-edge: #657184` token supplies text-field and outlined-button boundaries. Decorative `--lb-hair` remains unchanged. `CONTROL-CONTRAST.json` records **3.82300:1** against the page and **3.52243:1** against the field fill. These are selected nominal color checks, not comprehensive AA or rendered/native acceptance.

Use `REVIEW-INPUTS.json` for the frozen target: 24 captured source/harness inputs plus one original-location runner binding. SHA-256: `700234caff76bce2e3d83bb408099e7e9eb4e302e0f4c4bdabf79be85699bc3d`. `implementation.diff` contains the four implementation-file changes; `test-setup.diff` contains exactly three disclosure-opening setup insertions and no changed existing assertions. `new-tests.diff` contains seven substantive tests. The three controllers and both safety components retain their original bytes; every original packet is unchanged.

Final cached checks: **68/68 tests passed; TypeScript exit 0; no pending tests; all 24 source/harness inputs and nine finite dependency witnesses unchanged; both check processes reaped.** This is the original 61-method suite plus seven layout/disclosure cases. `candidate05/results.json`, `tests.log`, `vitest.json` and `EVIDENCE.json` bind the actual results.

Failure evidence is preserved. `baseline01` passed the original 61 and failed the six then-new cases on the original layout. `candidate01` exposed one bad new assertion: jsdom's role query includes descendants of closed native details. `test-instrument-correction.diff` records its replacement with explicit native DOM/open-state assertions; browser tab/AT exclusion remains unqualified. Later `baseline02` reproduced the real quick-close password defect (67/68); `password-close-cure.diff` and the unchanged new regression show its narrow correction before candidate05's 68/68 pass. Intermediate captures remain intact.

The harness uses only cached Node/TypeScript/Vitest with explicit `--configLoader runner`, named test files, one worker, owned cache/output paths and bounded process-group cleanup. No install, build, native browser, API/DB/server, network, Git or product/canon operation ran. To repeat finite frontend checks from the original harness location with a new output name:

```sh
python3 exchange/member-report-layout-cure-2026-09-15/run.py review01
```

The relocated `candidate05/inputs/run.py` is evidence only: its relative root calculation is not an execution entry. Dependency hashes are finite witnesses, not a transitive dependency census.

Independent source reviews and root's native recheck remain necessary. These tests establish neither the desired 1200×561/390×844 visual result nor native keyboard, selected-text return, disclosure/AT behavior, cookie acceptance, hosted HTTPS, current product-router integration or design acceptance. The rehearsal entry remains clean so root can compose its separately reviewed visibility witness later. No runtime allocator or subsequent firing is armed by this packet.
