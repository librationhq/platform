# Founder decisions — 2026-10-16 intake 5

Source: direct founder answers in this session. Both questions and answers below are preserved verbatim. This private intake is not a ruling already on MAIN.

Question item: `["request_user_input_async","call_78f21301a7784cf4b264779a67a7abda",0]`

May a signed-in operator recover only their own unacknowledged triage actions on cards they are still entitled to see, including completed cards no longer listed in the active queue, after losing all browser state?

First recommendation: authorize this narrow recovery list. It would show only an opaque command identifier, the permitted card link, the operation if needed, and an honest status such as prepared, committed or refused. This lets the operator establish whether an action happened without repeating it accidentally or needing you to resolve it. It excludes other operators, report text, claims, reasons, hidden-card counts and associations whose disclosure is no longer lawful. Retention must be bounded and registered; expired or revoked access remains unavailable.

Second recommendation: restrict discovery to active-queue cards and recovery of an already-known card. This preserves the existing visibility boundary, but a completed card lost after a restart would require an authorized human record review; the platform could not promise complete self-service recovery for that case.

Independent review identified this exact boundary in [review 5228](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5228/FINAL-TEXT.md), SHA256 2bfe2b631adfdb89a4aa13801b453e52922dd28eac57b9f6384fcb39df9a3450. Ruling 259 says “widening what a person sees still waits on you.” This question grants neither general history access nor real keys, deployment or real use.

Answer: Authorize narrow own-action recovery (Recommended)

Question item: `["request_user_input_async","call_c2a28a249f9d48b693c83f138af65031",0]`

May the public copies of the eight reports in the prepared [checksum-format proposal](/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/5196/round5-artifacts/CHECKSUM-ROW-PROPOSAL.md), SHA256 03b02ddae279ea368dfbee5e3b761fc63ed21c99f34a05bfaac6f0b72d823eb0, reformat exactly the listed 36 checksum lines?

First recommendation: permit this one-time formatting exception. Each line changes from `digest  path` to a labeled `SHA256` entry, preserving the checksum and path. I verified all 36 conversions against the eight pinned originals. Originals stay unchanged; each public copy and its README disclose the conversion, and the replacement package receives fresh independent review. Future reports will be authored in the accepted format so this does not become a recurring decision.

Second recommendation: keep these lines in their original format and prepare a narrowly pinned exception in the checker for these exact reports and rows. That preserves the copied checksum formatting, but changes the checking code and requires additional ordinary and bypass tests/review.

I need your decision because Ruling 287 expressly says carried-record bytes change “only by that one substitution,” referring to the home-path redaction. Neither option permits changed evidence, new private disclosures, other redactions or publication outside the ceremony.

Answer: Permit exact 36 formatting changes (Recommended)
