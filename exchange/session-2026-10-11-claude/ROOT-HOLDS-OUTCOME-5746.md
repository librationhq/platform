Saved verbatim from private 5746/REPORT.md at 2026-10-21T02:42:43.948697+00:00; original report begins below.

# 5746 — Holds action-outcome source investigation

Two supported source-level gaps remain outside the completed 5738 correction: unbounded observation of an action, and unresolved commitment after a lost response. These are **root investigation findings requiring independent challenge**, not executed failures or an independent rejection of root's own source. No implementation changed. T2, off-cliff, STATIC; registered 2026-10-21 02:28:49.224210 UTC, early cutoff 02:53:49.224210 UTC.

The prior 5740/5741 judgments explicitly excluded a new legacy POST/body deadline guarantee. They remain valid within their stated scopes; they do not establish complete action recovery. This investigation supplies an additional open obligation, not a retroactive claim that those reviewers ran or approved it.

## F1 — an unresolved current request can indefinitely withhold the operator's controls

P2. In current Holds.tsx:296–324, both fetch and an error response's JSON body are awaited without a deadline. ReleaseAct:349–374 keeps `sending` true until that promise settles. The reason and ceremony remain disabled; the current component exposes no bounded transition to an honest unknown state. Its abort controller is aborted on unmount, not by an application observation deadline.

The separate ReportContext reader has a finite identity-read deadline, but healthy identity polling can retain the same proof while this action request remains unresolved. It is not an action deadline or an acknowledgement. The Holds read itself at 841–891 also awaits fetch/body without a finite observation deadline and initially renders nothing; this additional read-side case must be considered in a coherent correction.

Falsifiable witness: establish a lawful current operator/card, submit one held action, keep identity reads healthy, then leave POST headers or the error body unresolved. Advance past a deliberately selected finite observation budget. Current source has no transition that releases a truthful unresolved-outcome view. This is a source deduction, not a browser timing observation; no existing AC-5 latency limit is borrowed for these human actions.

## F2 — a lost acknowledgement does not become a known refusal or a safe repeated intent

P2. The same helper labels an unrecognized non-OK response with `the act was refused (status)`. A bodyless upstream 500/502 does not prove the application transaction was rolled back. A fetch rejection instead shows the raw error message; it does not always literally claim refusal, and this report does not say that it does.

In either case, ReleaseAct catches the result, preserves the typed reason, clears `sending`, and offers a fresh ceremony. It calls `onActed` only after the success path, so no Holds read is triggered by the uncertain result. There is no command identity or replay binding in these request bodies: the closed input carries only `reason`.

The consequential distinguishing case is contact recording. Current console_api.py:1218–1230 calls record_contact_attempt inside the server connection context and returns its acknowledgement afterward. release.py:210–307 commits the act in its own transaction. It accepts both `engaged` and `contact_attempted`; every accepted invocation inserts another human-recorded contact event, while only the first changes the overlay. A lost response can therefore occur after a committed record, and a second submission of the same intended record can add another event. This is not an automatic retry—the operator must perform another ceremony—but the UI has not helped them establish whether the first record exists.

The current Holds projection cannot solve that ambiguity. It returns the overlay, open lists and eligibility booleans, not an own-command result. An overlay already at `contact_attempted` cannot distinguish this invocation from an earlier attempt; repeated attempts are deliberately lawful. Other releases have CAS-like state changes, but disappearance of a hold still does not establish which operator's pending invocation committed. No broad claim that every endpoint duplicates its effect is made.

Falsifiable witness: commit one fictional contact record, lose its response, retain the live component and typed reason, and repeat the ceremony. Inspect actual event identities and demonstrate whether there are two records for one intended submission. A cure must also preserve two genuinely new deliberate attempts, even if their actor, card and reason are identical. Deduplication by body/state/time would erase legitimate acts.

## Correction direction and authority boundary

Ordinary engineering can distinguish observation failure from server refusal, bound both headers and body, and preserve an explicit unresolved state without an automatic repeat, stale callback or abort-means-unapplied claim. Those improvements are necessary but do not by themselves establish durable recovery after browser state loss.

The preferred complete design direction is to reuse the existing prepared-command/atomic-acknowledgement mechanism for these actual performers, with exact intent identity, current actor/tenant/entitlement checks, transactional outcome binding, and bounded retention. Its currently implemented operation set is only ratify/not-campus. Adding Holds operations requires a concrete reviewed performer, transaction, vocabulary, retention and recovery design; it is not an enum-only edit.

The authority assessment must remain narrow. R259, R265 and R276 permit ordinary engineering and protective narrowing; they reserve new disclosure. The relevant first sections of review5228 distinguish known-card/known-command same-owner delayed acknowledgement from discovering historical cards after losing all client state. Its field table expressly concerns ratify/not-campus. Neither that report nor the founder's subsequent bounded historical-discovery answer is silently generalized here to every Holds operation.

A smaller interim correction could provide finite, honest unknown states and withhold another submission pending lawful resolution. It would improve present truth, but it cannot be described as complete self-service recovery or used to close the full obligation. A generic “refresh and retry” instruction is inadequate for repeatable contact records. Existing known-card ledger metadata is not evidence of this exact command merely because an event looks similar.

No new founder question is warranted from this investigation alone. First independently challenge the findings, inspect the existing performer/storage and original grants, then prepare the minimum concrete design. Ask only if that design establishes a specific new disclosure, retention, vocabulary or reserved decision that existing authority does not cover. New consequential wording remains DRAFT under the existing review/weekly-lock process; no wording is seated here.

## Evidence limits and next act

INPUT-IDENTITIES binds the examined frozen source and the fixed-public ruling file. Coverage was the complete shared helper/ReleaseAct, Holds read state/effect, actual contact and handoff transaction paths, relevant current Holds response fields, current command operation/bounded transport definitions and the cited authority passages. This was not a full semantic review of every input file, all five endpoint implementations or all prior recovery reports. The large 5228 display was clipped; only its recovered authority/field passages were used. A few guessed design/ruling filenames were absent and supplied no evidence.

No tests, targets, imports, compiler, browser, network, provider, native process, database, resource or publication were run. No protected/opaque content or active agent candidate was read. Source findings do not quantify actual incidence. Existing 5676 STOP, unanswered 5677 and all runtime/acceptance obligations remain unchanged.

Next: nonbuilder challenge of F1/F2 and a bounded design for complete honest acknowledgement/recovery. Preserve this open obligation through current fixture integration; no source-only milestone may conceal it as resolved.
