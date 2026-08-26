# SEND-RAIL REGISTRATIONS — your hand, recorded acts, NO KEYS

*Prepared 2026-08-20 under the founder's ruling of the same date: **"Open now,
your hand, no keys."** FOUNDER-HELD. This sheet starts the two vendor clocks
that no ceremony, code, or urgency can compress — and it does so WITHOUT
minting any credential, because the mint ceremonies belong after the
crucible's homecoming (D-087, "THEN the keys go in"). Registration is not
minting: an account that exists and a sender that is verified can send
nothing without a key, and no key is created here.*

*The discipline this sheet carries is MX-01's and MX-04's: **every act is
recorded AT the act, in the past tense, with evidence — never an aspirational
sentence in the imperative present.** On 2026-08-09 the record claimed twice
that a key had been minted when none had; on 2026-08-19 you corrected it
append-only. This sheet makes that defect unrepeatable by shape: each row
below is a blank until you fill it with what you actually did.*

---

## What opens, what does NOT, and why the line sits there

| act | class | this sheet? | why |
|---|---|---|---|
| SMS provider account opened (Twilio — the runbook's named vendor) | registration | **YES** | an account sends nothing |
| SMS sender registration submitted — A2P 10DLC brand + campaign, or toll-free verification (your choice; see §2) | registration — **the weeks-scale clock** | **YES** | carrier review is the slowest vendor queue; it can run entirely while the crucible runs |
| Email provider account / sending domain verified (AWS SES — the runbook's named vendor, the account the runbook says already exists) | registration | **YES** | domain verification + DKIM/SPF/DMARC is DNS, not capability |
| SES production-access request (out of sandbox) | registration — **days-to-weeks clock** | **YES** | the request is a form; approval grants the RIGHT to send, not the MEANS |
| **Any API key, auth token, or signing secret** | **MINT** | **NO — post-homecoming, full E9.3 ceremony** | these reach real people; D-087 + MX-04's boundary sentence bind |
| Any DNS change on a domain the pilot will use | infra | **YES if the domain is already yours**; otherwise wait for the deploy hands-list | DKIM/SPF records are inert without a sender |

**The MX-04 boundary sentence governs the keys and you confirmed it verbatim:**
*"any key, token, account, or grant whose use can cause a message to be
delivered to a person … binds every credential by which a real person can be
reached."* SMS and email credentials are the definition of that class. **They
take the full ceremony, after homecoming, with the continuity person or
counsel present at the act.** This sheet stops exactly one step short of
them.

---

## §1 · SMS — the slowest clock

**1a. Open the provider account.** Root MFA on. Billing on your card with a
hard monthly cap set at the vendor (the tree's breaker is belt; the vendor
cap is braces). **Do not create an API key.** Record the act:

```
<date> <time> <TZ> — Twilio account OPENED, my hand. Account SID last four:
<XXXX>. MFA on. Vendor monthly cap $<amount>. NO API KEY CREATED. Under
SEND_RAIL_REGISTRATIONS.md (2026-08-20).
```

**1b. Choose the sender class and submit registration.** Two lawful shapes;
the runbook does not choose between them and neither do I:

- **A2P 10DLC** (a standard long code, registered as a brand + a campaign):
  the campaign description must honestly state what is sent — *campus
  continuity notices to opted-in members; no marketing; opt-out honored*.
  Carrier review: **days to weeks**. Higher throughput; the usual choice for
  institutional notices.
- **Toll-free verification**: one verified toll-free number; review measured
  in **days to weeks** as well; simpler brand paperwork; lower throughput
  ceilings.

**Submit with fictional-free, honest facts only** — the legal entity, the
use case, the opt-in mechanism (the member's consent path, which the
architecture records). Record the act:

```
<date> <time> <TZ> — SMS sender registration SUBMITTED, my hand: <10DLC
brand+campaign | toll-free verification>. Reference/ID last four: <XXXX>.
Status at submission: <pending review>. Under SEND_RAIL_REGISTRATIONS.md.
```

**1c. When the vendor rules**, record that too — approval or rejection, with
date — append-only beneath 1b. A rejection is a fact, not a failure to hide.

## §2 · EMAIL — the second clock

**2a. The SES account.** The runbook records the account exists. Confirm:
root MFA · billing alarm · **no IAM access key created for sending**. Record:

```
<date> <time> <TZ> — SES account CONFIRMED, my hand. Region <us-east-2 per
the locked deploy shape>. MFA on. Billing alarm at $<amount>. NO SENDING
CREDENTIAL CREATED. Under SEND_RAIL_REGISTRATIONS.md.
```

**2b. Verify the sending domain.** Add the DKIM CNAMEs + SPF + DMARC records
the console issues, on a domain you already control. This is the step that
fixes the public name (`SPINE_PAGE_BASE_URL` in the runbook) — choose it as
you would for the pilot. Record:

```
<date> <time> <TZ> — SES sending domain <domain> VERIFIED, my hand. DKIM ✓
SPF ✓ DMARC <policy>. Under SEND_RAIL_REGISTRATIONS.md.
```

**2c. Request production access** (sandbox → production). The form asks for
the use case, expected volume, bounce/complaint handling; **the architecture
already has the honest answers** (bounce webhook → `gateway_accepted` vs
`dispatched`; suppressions table; opt-out at mint). State them as facts.
Record the submission, then the ruling when it comes.

## §3 · THE E14.1 VENDOR RECORDS — mine to file, on your lines

For each vendor engaged (Twilio · AWS SES), an E14.1 vendor record is owed:
what was engaged, under what terms, what data will cross it (**none yet**),
and what was NOT granted (**no credential**). **I file them FROM your
recorded lines above** — the record says what you did because you wrote what
you did. Return this sheet with the blanks filled and the records land the
same day.

## §4 · WHAT THIS DOES NOT CHANGE

- The crucible tip's definition (keys and testing remain what stands between
  here and the tip).
- The homecoming order of D-087.
- The full E9.3 ceremony for every sending credential, witness at the act.
- The E16.7(3) witness note for real-data day — unruled, unchanged.

*Nothing on this sheet can cause a message to reach a person. That is the
whole of the line, and it is drawn on purpose.*
