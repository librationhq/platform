# THE ACTIVATION SHEET — the acts that are yours, each with its exact steps

*Drafted 2026-09-30 by investigator 4707 for the accountable hand, under ruling 138 of 2026-09-30.*

*One sentence changed by the accountable hand before filing, and only one: in §2 step 3 the draft said the file "becomes public on the remote"; the remote repository is private (measured 2026-09-30: `gh repo view` reports visibility PRIVATE), so the sentence now says who can read it. The drafter had no network and could not know.*

*The adapters this sheet serves are not built yet. Every name an adapter will choose is written as a placeholder, ‹P-…›. All of them are collected in the table at the end. The hand fills each one when its unit lands, and regenerates this sheet.*

*Steps in a provider's own console are written from general knowledge. They were not checked today, because no network was used. Each such step is marked (general knowledge, not verified today).*

**Three things hold on every line of this sheet.**
- **The hand never sees, prints or stores a credential.** Every secret lives in the `.env` file of the checkout the platform runs from. Git ignores that file, and no agent opens it. Only the running app process reads it.
- **What you hand back is a word, never a secret.**
- **Nothing here authorizes real use.** See the last section.

**The order.** By when you are likely to do them:
1. SES
2. AC-3's twelve (ten minutes, and the hand waits on it)
3. the timestamp authorities
4. the real mind's key and its first paid fire
5. the runbook line
6. the key ceremony (week 12 or earlier)
7. Twilio (when a pilot needs it)
8. real campus seats (only with a real campus)

---

## 1 · The SES test-mail domain and your verified recipient

**What it is.** A domain of yours, verified in Amazon SES (Amazon's email-sending service). It lets the platform send one fictional test email per rehearsal to one address you own.

**Why only you.**
- Ruling 85: the domain is your act, on your accounts.
- Ruling 97: fictional mail only, to your verified recipient only, with SES kept in its sandbox, one send per rehearsal.
- Ruling 32: the hand holds no credential.

**What must already be true.**
- For steps 0–5, nothing.
- For step 6, the SES adapter must have landed behind the email seam, tested against a local fake that stalls, refuses and dies (ruling 138).
- Ledger row: G-I-3g, today WAITS-FOUNDER.

**Your steps.** About twenty minutes.
0. **An AWS account with billing.** If you have none, create one. (general knowledge, not verified today)
1. **Choose a domain used for nothing else.** A subdomain of a domain you own is fine. Its name never enters the repository.
2. **Create the domain identity.**
   - Go to AWS console → Amazon SES → Identities → Create identity → Domain.
   - Use the region you chose for the Gate A runway (recorded in `.github/workflows/deploy-gate-a.yml`, line 40), unless you have a reason not to.
   - Keep "Easy DKIM" on. DKIM is the email signature that tells mailboxes the mail really came from your domain.
   - SES shows three CNAME records. (general knowledge, not verified today)
3. **Add those records at your DNS host.**
   - Wait until SES shows the identity as Verified. This takes minutes to an hour.
   - Optional: add a DMARC record, a TXT record at `_dmarc.<your test domain>` reading `v=DMARC1; p=none`. It makes spam filing less likely. (general knowledge, not verified today)
4. **Verify your one recipient as an email-address identity.**
   - Go to SES → Identities → Create identity → Email address.
   - Use a mailbox you read, and click the link SES sends you.
   - **Choose an address outside the test domain.** In the sandbox, SES also accepts mail to any address at a verified domain, so SES alone does not hold "one recipient". (general knowledge, not verified today)
   - The one-recipient wall is held by the adapter's own allowed-recipient setting (‹P-SES-RECIPIENT›) and by step 5.
5. **Create one narrow permission.**
   - In IAM (AWS's permissions service), create a user for this adapter only.
   - Give it a policy that allows only `ses:SendEmail` and `ses:SendRawEmail`, only on your domain identity.
   - If the editor accepts it, add the condition that the only allowed recipient is your verified address (the `ses:Recipients` condition key).
   - Create an access key for that user. This key is the secret. (general knowledge, not verified today)
6. **Put the values in `.env`,** under the names the adapter's landing gives you: ‹P-SES-REGION›, ‹P-SES-ACCESS-KEY-ID›, ‹P-SES-SECRET›, ‹P-SES-FROM›, ‹P-SES-RECIPIENT›.
   - An earlier step list predicted names starting `SPINE_EMAIL_`. That is a prediction until the adapter lands.
   - Put these values nowhere else.
7. **Do not connect SES's bounce notifications yet.**
   - They travel through Amazon SNS, AWS's notification service.
   - They need a public address and a signature check. Both come later (ledger row G-I-4g; `infra/README.md`, §IV-A step 7).
8. **Do not request SES production access.** The sandbox is the wall Phase 1 wants.

**What you hand back.**
- **"The SES domain is verified."** Ruling 97's grant takes effect on these words.
- If you did step 6 after the adapter landed, add **"the SES values are in place."** This second phrase is proposed by this sheet, not ruled.
- Never the domain, the key or the address. The secret lives in `.env`, and only the app process reads it.

**What happens the moment it is done.**
- The hand runs one rehearsal. One fictional notice goes to your verified address.
- The export shows the first email row on a real wire: wire `ses`, state `dispatched`. `dispatched` means only that SES accepted the message. It is never "delivered" and never "read".
- The row is disclosed as a real wire.
- The ledger row moves only after the unit has landed with its witnesses.

**How to undo it.**
- In IAM, deactivate and then delete the access key.
- Remove the lines from `.env`.
- Optionally, delete both identities and the DNS records.
- Rows already sealed in the record stay. The record is append-only.

**What it costs.** Yours:
- a new domain costs a registrar's yearly fee; a subdomain of yours costs nothing;
- SES charges per message, negligible at one message per rehearsal. (general knowledge, not verified today)

**Built on `exchange/enacting-2026-09-24/SES-STEPS.md`. What changed, and why:**
- **Step 0 added.** That list assumed an AWS account; the founder-dependency sweep found the gap (row 18).
- **The recipient moved outside the test domain, and a recipient condition was added.** The mailbox on the same domain that the list suggested would leave the one-recipient wall to the adapter alone.
- **The variable names became placeholders.** They do not exist until the adapter lands.
- **Steps 7 and 8 are now explicit.**
- **The one-send-per-rehearsal bound is restated** (the door's note under ruling 97).

---

## 2 · AC-3's twelve named conditions, published by you

**What it is.** One short file under `exchange/`. It names, in your words, the twelve per-channel delivery-state conditions that AC-3's test generator must cover.

**Why only you.** Ruling 149. The list lives in a lane no agent may open. The hand "opens neither lane, invents no list and drafts no twelve".

**What must already be true.**
- Nothing.
- Meanwhile the hand builds the rest of AC-3's generator: every ordered pair of states, and 1,000 seeded sequences per channel.
- Ledger row: G-A3.

**Your steps.** About ten minutes.
1. **Open the lane file that holds the twelve.**
   - The floor of record attributes them to the sealed lane's proposal (`exchange/MERGED_FLOORS_PROPOSAL.md`, the AC-3 row). The option you selected calls it your own lane.
   - The floor groups them as replay, out-of-order, forged higher state, demotion and the honesty ceiling.
2. **Create one new file under `exchange/`** (‹P-AC3-FILE›; any name).
   - Write the twelve conditions, one line each, in your words.
   - Mark each one SMS, email, or both.
3. **Copy the twelve conditions and nothing else.** Once pushed, the file can be read by everyone who can read the repository.
4. **Commit on a branch of your own and push it.** Never push to `main`; landing goes by pull request (ruling 122).

**What you hand back.** **"AC-3's twelve are published at ‹path› on ‹branch›."**

**What happens the moment it is done.** The hand builds the generator against exactly those twelve and nothing else. It carries your file to `main` unchanged.

**How to undo it.** Append a dated correction line; never rewrite the file. The generator follows the corrected list.

**What it costs.** Ten minutes of yours.

---

## 3 · The timestamp authorities: DigiCert first, Sectigo second, at most 100 stamps a day

**What it is.** Moving the running platform's proof from the local test authority to the two public timestamp authorities you named.
- A timestamp authority signs a fingerprint of the record with its own clock.
- Anyone can later check when the record existed, without access to our systems.

**Why only you.**
- Ruling 139: the two names, and the provisional ceiling.
- Ruling 111: the standing grant to reach them.
- Ruling 72: you ratify the ceiling weekly.
- The settings live in `.env`, which only you touch.

**What must already be true.**
- The production signer has landed behind the anchoring seam, tested against a local fake (ruling 138). Ledger row: G-I-6g, today WAITS-FOUNDER.
- Writing a second authority's token into each checkpoint is a separate row, G-A12-a. Today a checkpoint stores one token.

**Your steps.**
1. **There is nothing to sign up for.**
   - Both public services take no account and no key. (general knowledge, not verified today)
   - Tokens from both are already in the record (`evals/records/tsa/`).
2. **Ratify or replace the ceiling.** 100 stamps a day comes to you as a provisional setting in the weekly batch. Answer "ratified", or give a number.
3. **When the signer lands, put two settings in `.env`:**
   - ‹P-TSA-CA›, the path of the pinned certificate file. Today's pin setting is `SPINE_TSA_CA`; the signer's landing says whether it reads the same name. The file holds the two authorities' root certificates. They are public, not secret.
   - ‹P-TSA-SIGNER›, the switch that selects the production signer.

**What you hand back.** **"The stamp settings are in place."** This phrase is proposed by this sheet, not ruled. No secret is involved.

**What happens the moment it is done.**
- The platform's checkpoints are stamped by DigiCert, with Sectigo second, within the ceiling.
- Each token is checked against the pin before it is stored.
- Only a fingerprint and a random number leave the machine. Never content, never names.

**How to undo it.**
- Remove the switch from `.env`. The signer's landing states what the platform does next.
- Tokens already stored stay. The store only adds and never edits.

**What it costs.** Nothing, as far as is known. (general knowledge, not verified today)

---

## 4 · The funded key for the real mind, and the first paid fire: one rehearsal

**What it is.**
- The real understanding model, called for the first time from a running platform, on fictional input.
- The first paid fire is the smallest one: one rehearsal.

**Why only you.**
- Ruling 143: paid runs are prepared by the hand and fired by you.
- Ruling 32: the key is a credential.
- Ruling 19 of 2026-09-03: the $100-a-month cap on paid fires, which ruling 143 keeps.

**What must already be true.**
- The real-mind process wiring has landed, tested against a local fake (ruling 138). Ledger rows G-I-7g and G-A6-c, both WAITS-FOUNDER.
- The route and the price are already ratified: Fireworks, seated by migration 0105.
- The hand has sent you three things: the command (‹P-MIND-CMD›), its measured expected cost (‹P-MIND-COST›), and what it will prove (‹P-MIND-PROVES›).

**Your steps.**
1. **Check the key.** A Fireworks key existed on 2026-08-25, when fire 2 ran on it. If it is still live and funded, go to step 3.
2. **Otherwise create one.** In the Fireworks console, go to API Keys → create key. Check that billing and a spending limit are set. (general knowledge, not verified today)
3. **Put it in `.env` as `FIREWORKS_API_KEY`.**
   - The code fixes this name today.
   - The worker only checks whether it is present, and never prints it.
4. **Tell the hand "present"** (or "absent").
5. **When the command arrives, fire it.** Run it yourself, or say "yes" in the session in which it is fired. Nothing fires on a standing word.

**What you hand back.** **"present"**, then either the fire itself or your **"yes"**. The key lives in `.env`, and only the app process reads it.

**What happens the moment it is done.**
- One fictional report goes through the real model in a running process. Every call is metered.
- The hand reads the fire's record and tells you what it proved. This is the platform's first real understanding pass.
- Ledger rows move only once the record exists and the unit has landed.
- The next fires come one per corpus tranche, each as its own command.

**How to undo it.**
- Revoke the key in the Fireworks console, and remove it from `.env`. The worker then names the missing key again.
- Money already spent stays spent, and the record stays.

**What it costs.** Your money, inside your $100-a-month cap on paid fires.
- The rehearsal's own measured cost comes with its command.
- For scale only: ruling 19 recorded $0.0592 per corpus case.
- The app's own spending breaker is a different number: it is seeded at $200 a month. `WIRE_GATE_CHECKLIST.md` item I last showed it awaiting your ratification.

---

## 5 · The runbook's verify line for the second database extension

**What it is.** One line in your deploy runbook, next to the existing check for the `pgcrypto` extension. It checks that the database also has `btree_gist`, the second extension ruling 133 takes. A database extension is an add-on the database must have installed.

**Why only you.**
- Ruling 133: "a verify line beside pgcrypto's in your runbook, which only you edit".
- The runbook is in `sheets/`, which no agent opens.

**What must already be true.**
- The as-of plan supplies the exact line (‹P-BTREE-LINE›).
- Ledger row: G-A9-c (the constraint the extension serves).
- Before Gate A, the hand checks that the managed database service supports the extension.

**Your steps.**
1. Open `sheets/DEPLOY_RUNBOOK.md`, §IV-A, step 3 (applying the migrations). Its checks include "`pgcrypto` extension present".
2. Add ‹P-BTREE-LINE› next to it.
3. Commit and land it the way you land your own sheets.
4. Know the side effect. `crucible/BOOK_0_MANIFEST.md` binds this file by its fingerprint, so the crucible's stamp will report one more file adrift. Re-freezing is yours alone. A stale stamp is reported; it never blocks (standing authority, ruling 31).

**What you hand back.** **"The verify line is in."** This phrase is proposed by this sheet.

**What happens the moment it is done.** The hand records it in the digest and edits nothing of yours.

**How to undo it.** Remove the line. The same stamp note applies.

**What it costs.** Nothing.

---

## 6 · The real key service, and the key ceremony with counsel

**What it is.** The first real key ceremony.
- A real campus key is created in a cloud key service, with counsel present as the named human. At a campus's exit, that key is destroyed.
- A campus key wraps (encrypts) the keys that protect that campus's records.
- Destroying it makes those records unreadable, except the cards carved out: those under a legal hold or with a harm correction in flight.

**Why only you.**
- Ruling 148: "The real ceremony, with counsel, is yours".
- Ruling 32: the hand holds no credential.
- ARCHITECTURE §7.3: the solo-phase custody of the signing key is yours.

**What must already be true.**
- The hand has built and tested the whole ceremony on the fictional campus, on a local software keyring named a simulator. Ledger row: G-A15-e.
- The cloud key service is a second implementation, at Phase 2 (ruling 148). AWS accounts for compute stay in Phase 2 (ruling 85).
- The hand owes you the ceremony's script, ‹P-KEY-SCRIPT›. It does not exist yet.

**When.** GROUNDWORK §7e names the key ceremony with counsel for week 12 or earlier (`GROUNDWORK.md`, line 861; `CAMPAIGN_CONTRACT.md`, line 173).

**Your steps.** These become exact only when the script exists. What is fixed today:
1. Ask counsel to be the named human. The alternate is the person your continuity letter names.
2. Read the script when the hand brings it, and set the date with counsel.
3. At the ceremony, on your own account and never through the hand:
   - create the key the script names;
   - set who may administer it and who may use it;
   - keep it non-exportable.
   In AWS KMS this is Customer managed keys → Create key → Symmetric. (general knowledge, not verified today)
4. Keep the key's identifiers and counsel's attestation in your own records. Neither goes into the repository.

**What you hand back.** **"The key ceremony is done."** This phrase is proposed by this sheet.

**What happens the moment it is done.** The hand builds the cloud implementation behind the same key-wrap seam, as ruling 148 plans. It is pointed at your key by settings you place (‹P-KEY-SETTINGS›). Nothing on a real campus is touched without your separate word.

**How to undo it.**
- A new key can be disabled.
- Deleting it is scheduled with a waiting period (7 to 30 days in AWS KMS), and it is final after that. (general knowledge, not verified today)
- A campus-exit destruction cannot be undone, by design.

**What it costs.** Yours:
- a key service charges about a dollar a month per key, plus a small fee per use (general knowledge, not verified today);
- counsel's fee.

---

## 7 · Twilio, and toll-free verification

**What it is.** A Twilio account with a toll-free number that the carriers have verified, so that the platform could one day send texts. Toll-free verification is the carriers' approval of who you are and what you will send.

**Why only you.**
- Ruling 85: the account waits until the pilot shape needs it.
- Rulings 71 and 138.
- Ruling 136: connecting any real SMS provider brings a question back to you first.
- Ruling 32.

**What must already be true.**
- The Twilio adapter has landed behind the SMS seam, tested against a local fake (ruling 138). Ledger row: G-I-1g, WAITS-FOUNDER.
- A pilot shape exists.
- The hand has brought you ruling 136's question.
- No incoming-message address is pointed at the platform until Twilio's signature check exists (ledger row G-I-2g).

**Your steps.** All of these are from general knowledge, not verified today.
1. Create a Twilio account, and verify your own mobile number. A trial account texts only verified numbers.
2. Upgrade the account by adding funds.
3. Buy a toll-free number that can send SMS.
4. Submit toll-free verification. The form asks for:
   - the business's name, address, website and contact;
   - the use case;
   - the expected monthly volume;
   - how people opt in, with evidence;
   - sample messages.
   The samples and the opt-in story must be true of the pilot. The hand drafts the samples from your seated words, and invents no campus.
5. Wait for approval, which can take days to weeks. Carriers block unverified toll-free numbers.
6. Put the credentials in `.env`, under the names the adapter's landing gives: ‹P-TWILIO-ACCOUNT›, ‹P-TWILIO-SECRET›, ‹P-TWILIO-FROM›. The secret also checks the signatures on Twilio's incoming webhooks.
7. Point no incoming webhook at anything yet.

**What you hand back.** **"The Twilio number is verified."** This phrase is proposed by this sheet.

**What happens the moment it is done.**
- The hand confirms that the adapter finds its settings, checking presence only.
- **Nothing is sent.** Ruling 97 keeps "Twilio and every other wire" closed.
- A first real text, even to your own phone, needs its own word from you.

**How to undo it.** Release the number. Rotate or delete the credentials, and remove them from `.env`. Close the account if you wish.

**What it costs.** Yours: a small monthly fee for the number, plus a per-message fee and carrier fees. Both are small at test volume. (general knowledge, not verified today)

---

## 8 · The shield-officer and named-backup seats on a real campus

**What it is.** Creating the two real seats that review and resolve reports raised to the shield. The shield keeps a reporter hidden from the people their report implicates.

**Why only you.** Ruling 140: "On any real campus both seats are created by you and by no one else". The build refuses to seed them outside the fictional campus.

**What must already be true.**
- The fictional seats are seeded and tested, and so is the build's refusal to seed them anywhere else. Ledger rows: G-A16-b and G-A16-a.
- A real campus exists under your authorization for real use. No act on this sheet creates one.

**Your steps.**
1. The campus names two people. A shield officer and a named backup are a campus staffing minimum.
2. Confirm that each has agreed, and understands the duty.
3. Create each seat from your own session, never through the hand, using the platform's seat act (‹P-SEAT-ACT›).
4. The campus is still not active until every activation condition holds:
   - the handoff channel;
   - the after-hours approvers;
   - the shield officer and backup;
   - the campus timezone.

**What you hand back.** **"The real seats exist."** This phrase is proposed by this sheet. Never a name. The hand touches no real campus's data.

**What happens the moment it is done.** The hand does nothing. The platform's own activation check reads the seats.

**How to undo it.** End the seat through the same act. The record of who held it stays.

**What it costs.** Nothing on the platform's side.

---

## DRAFT · Fictional database connection

*(DRAFT — proposed for founder strike; not seated until accepted. This section is listed for the founder's strike.)*

On your dedicated fictional PostgreSQL cluster (where no other connectable user or custom template database exists besides the named fictional database, stock `postgres`, stock `template0`/`template1`, and RDS's `rdsadmin`), first run `REVOKE CONNECT ON DATABASE postgres, template1 FROM PUBLIC` to close `PUBLIC` `CONNECT` on those two stock databases (`postgres` and `template1`), then run `python3 infra/fictional_role.py --database <database-name>` with the non-superuser `CREATEROLE NOBYPASSRLS` schema-owner connection (matching Gate A AWS RDS PostgreSQL 18 `spine_master`) in `SPINE_MIGRATE_DATABASE_URL`. Known limits: `spine_app` still retains `CONNECT` on `template0` (`datallowconn = false`) and on any database whose `datallowconn` is closed at run time (open finding tracked in issue `#1452`), so this helper assumes a dedicated fictional cluster with no other connectable databases. Set the `spine_app` password privately on your device. Seat the fictional app and worker connection as `SPINE_DATABASE_URL` for `spine_app`. Keep the schema-owner connection with the migration step. The runtime can assume the reduced console reader for its read transaction while `spine.tenants` retains `FORCE ROW LEVEL SECURITY`.

## The placeholders — filled when each unit lands

| Placeholder | What it names | Filled by, when |
|---|---|---|
| ‹P-SES-REGION›, ‹P-SES-ACCESS-KEY-ID›, ‹P-SES-SECRET›, ‹P-SES-FROM›, ‹P-SES-RECIPIENT› | the `.env` names the SES adapter reads, and its one allowed recipient | the hand, when G-I-3g lands |
| ‹P-AC3-FILE› | the path of your twelve | you |
| ‹P-TSA-CA› | the pin setting the production signer reads (today's pin setting is `SPINE_TSA_CA`) | the hand, when G-I-6g lands |
| ‹P-TSA-SIGNER› | the switch from the local authority to the production pair | the hand, when G-I-6g lands |
| ‹P-MIND-CMD›, ‹P-MIND-COST›, ‹P-MIND-PROVES› | the rehearsal's command, its measured expected cost, and what it proves | the hand, before the fire |
| ‹P-BTREE-LINE› | the exact runbook verify line | the as-of plan |
| ‹P-KEY-SCRIPT›, ‹P-KEY-SETTINGS› | the ceremony script, and the key service settings | the hand, before the ceremony |
| ‹P-TWILIO-ACCOUNT›, ‹P-TWILIO-SECRET›, ‹P-TWILIO-FROM› | the `.env` names the Twilio adapter reads | the hand, when G-I-1g lands |
| ‹P-SEAT-ACT› | the act that creates or ends a real seat | the hand, when G-A16-b's seeding lands |

`FIREWORKS_API_KEY` is not a placeholder. It is the name in the code today.

## What activation is not

**Activation is not authorization for real use.** That stays yours and the campus's. A completion claim is not readiness for examination, and neither one is authorization for real use.
Before real use, every item of `WIRE_GATE_CHECKLIST.md` §4, its done bar, must hold.

**Only one act on this sheet reaches a real person:** the SES act. It reaches only your own verified recipient, with one fictional message per rehearsal. The other acts reach no one:
- The timestamp act sends only a fingerprint.
- The real-mind act sends only fictional text to the model provider.
- The Twilio account sends nothing until your separate word.
- A real seat exists only on a real campus, and no act here creates one.

Every crossing to a real person or real data stays your word, one at a time.
