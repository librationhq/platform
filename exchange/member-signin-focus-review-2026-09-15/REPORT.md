# Independent sign-in focus reproduction

2026-09-15. Delegated reviewer `/root/member_record_client_review_two`; T0/off-cliff, fictional exchange-only testing. **P2 confirmed; no cure authored.** Root's preserved native observation is separate evidence; this unit uses jsdom and fictional fetch only.

Subject: MemberReport `536b1a9087adad728b65be6bf56ab8b13af85872bcf443971305f4c4d53da2ef`, with the unchanged real memberReporting owner/controller and report dependencies.

The source points are MemberReport lines 124–128: the form submit handler clears the password and starts login without recovering focus. Line 113 removes the form when the subsequently observed context contains a member. The persistent status already exists and reports that context truthfully, but receives no focus on this deliberate path.

The two failing probes start with an unverified context, open the disclosure, fill fictional credentials and submit with either (a) the submit button focused and clicked or (b) the password focused and an explicit form-submit event. Each completes three stub fetch calls: initial context, successful login and member context. Both observe `BODY`, empty focus ID, detached form and connected truthful session status. The failing assertion rejects BODY without prescribing a particular repair target. Case (b) covers the Enter-equivalent submit-handler path, not native Enter behavior.

Final instrument: **six tests, four pass/two fail, zero skipped; TypeScript exit 0**. Passing counterprobes cover unconfirmed credentials, unavailable post-login context and preservation of a later chosen control on success/failure. No bound bytes changed; both children completed within 55 seconds and were reaped.

Use the frozen **SigninFocusFinal.test.tsx**, SHA `33dcc8d932b533d9be4c87e587e628061e5d9da9c982eaac5fe6d3219e7e9a69`. `run02/RESULTS.json`, SHA `9f7ab70163cef710610f7268403b1fc1fe6e6d9c36ecea895c6473c04635dc94`, records exact commands, bindings and observations. Cached Vitest uses explicit `--configLoader runner` and one worker.

Run01 remains preserved: the same two behavioral failures, plus TypeScript exit 2 because the probe's button was inferred as HTMLElement before accessing `.disabled`. The final probe changes only that declaration's HTMLButtonElement annotation; no assertion or fixture changed.

A narrow successor should recover focus on deliberate submission before the existing login action, preserving password clearing, observed-context truth and later choices. Native/AT/focus-ring/authentication qualification remains separate. No API/DB/server/browser/network/install/Git/product/canon/protected/parked action occurred.

Stop: exact failing probes and history frozen; no child or further action remains armed.

CONFIRMED P2 — SIGN-IN FOCUS CONTINUITY
