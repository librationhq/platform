# Independent intake text compatibility perspective

**Recommend a bounded client repair: align length counting, provide editable input feedback, and preserve draft text on an explicit separate-report action. Do not erase uncertain acceptance or declare universal Unicode compatibility.** No implementation or second approval is supplied. T0/off-cliff, report-only.

## Measured boundaries

The independent instrument executed the actual v4 submission owner with in-memory transport stubs and the existing console predicate, plus the unchanged extracted `ReportIn` class and actual Python predicate. It measured **25 named strings at two affirmative settings (50 rows), and two response histories**. These are probes, not 50 endpoint tests. Both object and JSON class validation were checked. The extraction replaced only the class's local predicate import with the exact extracted function; it imported no API and opened no connection.

Actual runtimes: Node 22.23.2 / Unicode 17.0 / ICU 78.2; Python 3.12.14 / Unicode 15.0.0; Pydantic 2.13.5. Historical disagreement counts in the console/reason comments were not used.

| Input | Measured result |
|---|---|
| Space, tab/newline, NBSP, BOM; affirmative | v4 converts to exact empty and the class accepts that body. |
| U+200B or U+200D alone | `trim()` permits sending, but both existing visibility predicates and both class validation paths refuse the unchanged input, including affirmative input. |
| U+105C0 or U+1CC00 alone | Node's existing predicate passes; Python 15 classifies Cn and both model paths refuse. Reusing the JS helper does not close this gap. |
| U+E000 alone | Both predicates refuse Co. That classification does not establish that private-use text carries no meaningful glyph; it is not a license to replace such text with empty. |
| 10,001 or 20,000 supplementary emoji code points | v4 sends neither: UTF-16 length exceeds 20,000. Both model paths accept the original string. A mixed 19,999 ASCII + one supplementary character has the same mismatch. |
| 20,001 ASCII or supplementary code points | Both model paths refuse. The 20,000 ASCII boundary passes both client and class. |
| Visible text + lone high surrogate | v4 sends and both visibility predicates pass, but both model paths reject the malformed string. |
| Visible text + NUL | Client and both model paths accept; persistence was not exercised. Class validity is insufficient evidence for full ingestion. |

Visible text plus a zero-width character remains unchanged and model-valid. A lone combining mark and variation selector also pass the predicates/class; these are category results, not font/rendering measurements.

The actual v4 owner treats a stubbed first 422 and a lost response followed by 422 identically: uncertain, original request retained, edits ignored, one identity and identical retry bodies. Explicit `startAnother()` then clears the draft and marks the earlier submission unconfirmed. That conservatively preserves uncertainty but leaves a user with invalid text only an identical retry or a text-losing separate-report action. No actual HTTP 422 origin or pre-write guarantee was established here.

## Minimal coherent repair

1. **Match the existing 20,000-code-point boundary in the client.** Use the same explicit count for feedback and submission; coordinate the page's native `maxLength` with that rule so the textarea does not retain an additional UTF-16 restriction. Retain the full editing string and report an excess rather than truncating narrative. Check malformed surrogate input separately. This aligns an existing measured bound; it does not raise the numeric limit.

2. **Keep normalization narrow and input feedback honest.** The console helper can identify familiar invisible-only cases, but must not be described as a complete mirror of this Python runtime. Show an editable validation explanation without claiming universal script support. Keep the v4 exact-empty affirmative path; do not extend it to “everything the old Unicode database calls non-visible.” In particular, do not silently blank private-use/newly assigned characters or strip controls from mixed visible text. A new shared Unicode table or backend character-policy change is not needed to fix the measured length/recovery mechanics, and is not assumed here.

3. **Classify an input rejection for feedback without treating it as acceptance evidence.** Recognize only the bounded response fields/status needed for a neutral input message; do not display arbitrary response detail or echoed input. Before any send, local invalidity should leave an editable draft with no request ID minted. After a send, a bare 422 does not justify claiming that an earlier uncertain attempt was never accepted. Keep the old frozen ID/body and any earlier-uncertainty history.

4. **Offer recovery through the existing explicit separate-report action.** After an input-validation response, let that action copy the original editing text into a new editable draft instead of clearing it. The action must remain deliberate and retain the earlier-unconfirmed warning where acceptance was uncertain. Allocate a new ID only on the next deliberate send; do not automatically unlock, change the old body, remint an identity or resubmit. Copying text into a draft is not another submission. The current affirmative choice should remain clearly represented by the draft's own control rather than silently added by error handling.

A first-attempt rejection could support a less conservative “edit this rejected draft” transition only if the actual endpoint contract establishes a matching definitive pre-accept rejection and there was no earlier uncertain attempt. The extracted class and generic 422 stub do not establish that contract. The explicit separate-report/edit-copy route works now without pretending they do.

No necessary new founder decision follows from these ordinary mechanics. Broader accepted-script coverage or changing the grave-act reason predicate's role for narrative warrants deliberate contract review and bounded qualification, not a speculative promise or automatic escalation. No full language, browser, endpoint or persistence claim is made.

## Evidence and stop

`measurement.json` binds all five inspected sources: v4 helper/page, current console reason helper, Python reason helper, and frozen iteration-06 API source. The actual extracted class is lines 134–168. Those five hashes were unchanged after execution. The two authored instruments and finite case descriptors are separately hash-bound by `evidence.json`. Cached TypeScript was used only to transpile the two inspected modules; no dependency-tree immutability claim is made.

No DB/server/HTTP service, selected SQL/staging/quarantine work, provider, network, browser, installation, Git, protected/parked input or product mutation occurred. **Recorded stop:** this bounded independent investigation is complete; no implementation, additional execution or approval is armed.
