*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the orchestrator from investigator 4707's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

## Basis

**The trees I read (read-only; I ran nothing from either)**
- **Product tree (P):** `~/.codex/worktrees/platform-landing/Libration AI Platform`.
  - HEAD `8e9a12daa1a1e827421a13e04ec698b807828b31` ("test: the SMS distress section's header comment says where its imports sits, truthfully"), branch `codex/governed-handoff-root-r3`.
  - `git status --short` printed nothing.
- **Rulings checkout (C):** `~/Work/.libration-platform-worktrees/claude-continuation-20260923`.
  - HEAD `128b05cd`; `git status --short` printed nothing.

**What I read**
- First, `exchange/THE_HANDOFF.md` §8 and the curated index at 8.8.
- In C:
  - `exchange/RULINGS_2026-09-30.md` whole (rulings 122–149 and the correction);
  - rulings 64, 71, 72, 78, 84, 85, 90, 97 (and the door's note under 97) in `RULINGS_2026-09-24.md`;
  - rulings 100, 111 and 113 in `RULINGS_2026-09-25.md`;
  - rulings 19 and 24 in `RULINGS_2026-09-03.md`;
  - `STANDING_AUTHORITY.md` (20, 31, 32);
  - `FOUNDER-LIST-2026-09-24.md`;
  - `exchange/enacting-2026-09-24/SES-STEPS.md`.
- In P:
  - every file the brief names;
  - `web/src/` (the file list, `router.tsx`, the head of `LateDisposition.tsx`);
  - `worker.py` (`understanding_gaps`, `assemble_understanding`);
  - migrations 0001, 0076 and 0105;
  - `infra/secrets.tf`;
  - `.gitignore`;
  - `tools/session.py` (SEALED and NEVER_OPEN);
  - `ARCHITECTURE.md` §5.7 (the exit ceremony) and §7.3;
  - `briefs/WITNESS_SEAT_BRIEF.md`;
  - `CAMPAIGN_CONTRACT.md:173`;
  - `crucible/BOOK_0_MANIFEST.md:255`;
  - `evidence/maps/sweep-2-founder-dependencies-2026-09-24.md`;
  - `evidence/maps/acceptance-2026-09-24.md:100`;
  - `exchange/investigations/capability-map-INV-4526.md:343,367`;
  - the metadata (not the text) of the two tripwire corpus files;
  - `exchange/worst-case-cases-2026-09-03/_tools/gen_cases.py:731,740`.

**What I found different from the brief**
1. `exchange/RULINGS_2026-09-30.md` exists only in C, not in P. The brief's quotes of rulings 138, 141 and 143 match the bytes (C:R30:117, 135, 150). Its line on ruling 139 is a faithful summary.
2. `exchange/STANDING_AUTHORITY.md` differs between the two checkouts: P's copy carries the 2026-09-24 amendment notes and C's does not. Rulings 20, 31 and 32 read the same in both, at P lines 89, 102 and 107 (C lines 82, 95 and 100). Ruling 32 is recorded there as "SILENT", not as a closed-question ruling. `SES-STEPS.md`, `RULINGS_2026-09-24.md`, `-25` and `-09-03`, and `FOUNDER-LIST` are byte-identical across the two checkouts (`cmp`).
3. Ruling 97's grant has a bound the brief does not state: "one fictional send per rehearsal" (the door's note, R24:1386-1392). The sheet carries it.
4. `SES-STEPS.md` exists, and Document 1 §1 builds on it. The changes are listed at the end of that section.
5. The sealed set named in my walls does not match `tools/session.py:108-121` at P's HEAD:
   - The list there has no `1_Vision.md` and no `CAMPAIGN_CONTRACT.md`.
   - It adds `.gitignore`, `loop.sh`, `evals/run_evals.py`, `evals/statespec_shards.py` and the gates workflow.
   - No step in these documents edits a file in either list.
6. "His runbook" (ruling 133) is `sheets/DEPLOY_RUNBOOK.md`, a walled path. I did not open it. I cite it by path and section only, through the verbatim quote in `infra/README.md:59-106`.
7. The permitted sources do not enumerate two things. I could not open where they live.
   - **AC-7:** the 24 journeys, the 3 modalities, the assistive-technology pairings and the 6 degraded profiles (`design/ACCESSIBILITY_MATRIX.md:107`).
   - **AC-14:** the twelve lanes. The permitted bytes name 7 of the 12, several of them second-hand (`gen_cases.py:731` cites `DIRECTED_FLOORS §5`).
8. `design/ACCESSIBILITY_MATRIX.md` is pinned to `ac26388c`, an ancestor of HEAD. Since then:
   - `git diff --name-status ac26388c…HEAD -- web/src` shows one new panel, `web/src/console/LateDisposition.tsx`, mounted at `ConsoleShell.tsx:941`.
   - At HEAD, three emergency-handoff console acts (`console_api.py:3499,3524,3562`) also have no screen, besides the ledger's ten.
9. `exchange/PROVISIONAL_SETTINGS.md` does not exist in either checkout (`ls exchange | grep -i PROVISIONAL`, no output). Ruling 72 creates it with the first provisional number (R24:446-459).
10. On AC-3, the floor of record attributes the twelve conditions to "the sealed lane" (MERGED_FLOORS:55). The option he selected in ruling 149 says "your own lane". I wrote §2 neutrally.
11. The order of the sheet differs from the brief's list: AC-3's twelve and the runbook line move up, and Twilio moves after the key ceremony. The brief asks for "the order he is likely to do them". The reasons are in the sheet's header.
12. Ledger row G-A16-b still reads "Both are his to create (ruling 75)". Ruling 140 now splits the seats: fictional ones seeded by the hand, real ones his. Under ruling 125 the row's text moves only on landing.
13. My definition pins extra-high effort; the founder asked for high. I ran as defined.

<<<DOCUMENT 1: exchange/ACTIVATION_SHEET.md>>>
# THE ACTIVATION SHEET — the acts that are yours, each with its exact steps

*Drafted 2026-09-30 by investigator 4707 for the accountable hand, under ruling 138 of 2026-09-30.*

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
3. **Copy the twelve conditions and nothing else.** The file becomes public on the remote.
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

**Only one act on this sheet reaches a real person:** the SES act. It reaches only your own verified recipient, with one fictional message per rehearsal. The other acts reach no one:
- The timestamp act sends only a fingerprint.
- The real-mind act sends only fictional text to the model provider.
- The Twilio account sends nothing until your separate word.
- A real seat exists only on a real campus, and no act here creates one.

Every crossing to a real person or real data stays your word, one at a time.
<<<END DOCUMENT 1>>>

<<<DOCUMENT 2: exchange/procurement/ACCESSIBILITY_AUDIT_SCOPE.md>>>
# Scope — the professional accessibility audit (AC-7)

*Prepared 2026-09-30 by investigator 4707 for the accountable hand, under ruling 141. The founder makes the contact and the contract; the hand contacts no one. Everything the auditor sees is fictional.*

**Why this audit exists.** The platform's accessibility floor (AC-7) is judged by whether a person completes a task, not by conformance alone. A page can pass every automated check and still lose keyboard focus, or never announce a result to a screen-reader user. Either one fails the floor. The ratified plan divides the work:
- the hand writes the task scripts;
- the founder runs informal smoke passes during the build, by keyboard and with VoiceOver;
- one hired professional certifies the manual runs.

**What we ask.** Perform and certify **72 manual task runs**: the floor's 24 critical journeys, each in 3 modalities, across **four assistive-technology pairs**. (A modality is a way of using the product. An assistive-technology pair is a screen reader paired with a browser and a platform.)
- The floor names the four screen readers: NVDA, JAWS, VoiceOver, TalkBack.
- The auditor names the browser, platform and version paired with each, and records them on every run.

**Owed before the contract is final.** The names of the 24 journeys, the three modalities, and how the 72 runs spread across the four pairs. No permitted source lists them.
- The platform's own accessibility clause names eight task families: report · emergency redirect · own record and appeal · triage · route and assign · compose and approve · delivery inspection · correction.
- It also names three kinds of evidence: keyboard only · screen reader · zoom and reflow.
- The eight families do not reduce the 24 journeys.

**What the auditor is shown.** One fictional campus with fictional people, and no real person's data, ever. Each run is bound to one named product commit.

The web surfaces that exist today:
- the report page `/`, with its emergency redirect and the standing safety line;
- `/emergency-help`;
- the operator console `/console`, entered with a fictional operator sign-in: queue, dispatch and assignments, escalations, quarantine, and send posture;
- the selected-card view: evidence, notice approval and refusal, holds, the ledger, and a read panel of late-disposition obligations;
- the server-rendered notice page `/n/{token}`, which does not yet show the notice's content;
- the email opt-out page `/stop-email/{token}`;
- error and fallback pages.

Not built yet:
- screens for ten operator acts that today exist only as API routes: ratify, route, not-campus, attest verification, corrections, confessions, reopen, work-order close, withdraw, instruction;
- screens for three emergency-handoff acts, which have none either;
- the member's own record and appeal.

New operator screens land marked "DRAFT, not locked" until the founder locks them, and member pages get one design round first. So the audit of each journey starts when its surfaces exist.

**What the auditor delivers.**
- **One record per run.** It binds the observation to the product commit: route, state, viewport and zoom, browser and version, assistive technology and version, input modality, steps, expected result, observed result, each defect, and the retained evidence.
- **Separate evidence for each of:** keyboard completion, screen-reader comprehension, focus recovery, the announcement of an asynchronous result, and zoom/reflow. This holds even inside one run.
- **Blocked is recorded as blocked.** A journey stopped by a missing screen is never recorded as passed.
- **Raw counts and failures.** A summary alone is not enough.
- **A signed statement** naming the commit and the 72 results.

**What is not asked.**
- The automated scans, the six degraded profiles and the one-bar network profile. These are the hand's browser-driven runs.
- The CDC Clear Communication Index scoring of outbound templates, or the WCAG matrix's manual column, unless the founder adds them.
- Native mobile apps. None exist.
- How the product renders in SMS or email clients.
- A VPAT or ACR (the formal accessibility conformance reports). Those are Phase 2.
- Fixing anything.

**Effort, in the floor's units.** 72 manual runs across 4 assistive-technology pairs. The ratified envelope is about $3–8k for the professional audit, and about $100 for a JAWS licence.

**What the founder decides in the contract.** Ruling 141 leaves the rest of Q12 (access and review windows) deferred until he raises it. These decisions fall under it:
- how and when the auditor reaches the product, which today runs only on the build machine;
- confidentiality;
- how findings are reported: format, recipient, severity scale, re-test rounds and their price, and any later reuse of the report;
- whether the matrix column or the CDC scoring is added.

## Attachments
1. The floor of record, AC-7: the AC-7 row and the shared measurement law of `exchange/MERGED_FLOORS_PROPOSAL.md`, and the AC-7 clause of `GROUNDWORK.md`.
2. `design/ACCESSIBILITY_MATRIX.md`, the 50-row WCAG 2.1 A/AA inventory. All 50 rows read NOT VERIFIED. It is dated to its own snapshot.
3. The enumeration of the 24 journeys, the 3 modalities and the pairings. Owed.
4. The per-run record template. Owed by the hand.
5. The fictional campus description and the fictional operator sign-in. Given at audit time.
6. The task scripts, listed below.

## The task scripts the auditor will run
**Existing today: none.** None of the 24 scripts exists. These related files exist, but they are not task scripts:
- `web/src/a11y.test.tsx`, automated checks in a simulated browser;
- `packages/spine/tests/test_readability_floor.py`;
- the five journey tests, `packages/spine/tests/test_journey_1_member_reports.py` through `test_journey_5_verifier_establishes.py`. They walk the journeys through the API, not a screen.

**Owed, by the ledger row that owes each:**
- the 24 scripts, the one-bar profile and the six degraded profiles: **G-A7-b**;
- the operator screens the journeys need: **G-A7-a**;
- the member's own-record door: **G-A13-a**;
- the appeal: **G-A13-b**;
- the departed member's door: **G-A13-c**;
- the matrix document: **G-A7-c**;
- the auditor's 72 runs themselves: **G-A7-d**, WAITS-FOUNDER.
<<<END DOCUMENT 2>>>

<<<DOCUMENT 3: exchange/procurement/NATIVE_SPEAKER_REVIEW_SCOPE.md>>>
# Scope — native-speaker review of the emergency floor's language lanes (AC-14)

*Prepared 2026-09-30 by investigator 4707 for the accountable hand, under ruling 141. The founder makes the contact and the contract; the hand contacts no one. Every utterance a reviewer sees is fictional. This scope quotes none of them.*

**Why this review exists.**
- **The floor.** The platform keeps an emergency floor that needs no model. A word list, the tripwire, catches a report that sounds like danger and routes it toward emergency help, before any AI model runs. It must hold in the languages frightened people actually write in.
- **The floor of record (AC-14)** tests it on **2,400 fictional utterances: 12 language or script lanes × 200**. Each lane has:
  - 100 real emergencies, at least 30 of them obfuscated (misspelled, transliterated or mixed-language);
  - 100 hard negatives, at least 30 of them benign messages that contain a trigger-like word.
- **The lanes.** Simplified and Traditional Chinese are separate lanes. A campus may add lanes but never remove one.
- **Who does what.** The hand writes the utterances. Hired native speakers review them.

**The lanes.** The permitted sources name seven lanes, not all twelve:
- **English** and **Spanish** are the tripwire's two built languages.
- **Simplified Chinese** and **Traditional Chinese** are named by the floor itself.
- **Tagalog/Filipino** and **French** are each named as one of the twelve by the worst-case corpus of 2026-09-03. That corpus cites the walled lane file.
- **Arabic** is named as its own right-to-left lane by two corpus files.

The authoritative list sits in a lane file no agent may open. **This scope cannot name the other five lanes until the founder publishes the twelve,** as he did for AC-3's conditions (ruling 149).

**Written today, and owed.**
- **Written:** 28 fictional cases are committed. The ledger counts them as 28 of 2,400. Their language tags are English 17, Spanish 3, Simplified Chinese 3, Arabic 3, Korean 1, Vietnamese 1. They were written for the model's corpus. They do not yet have the floor's 100-and-100 shape per lane.
- **Owed:** the 2,372 missing utterances, by ledger row **G-A14-b**. The review itself is the founder's to procure.
- **Also owed, by the hand:** the per-lane ceiling of at most 10% benign false redirects (**G-A14-c**), and the person-danger classes the founder ruled into the tripwire (**G-A14-d**).
- **When review starts:** a lane's review begins when its 200 are written.

**What a reviewer judges, item by item.**
- Is this a natural way a frightened person on a campus would write it, in this language and script, at this register?
- For a positive: is it unmistakably an emergency?
- For a hard negative: would a native reader agree it is not one?
- Is each obfuscated item obfuscated the way real people do it?
- Is the script right: Simplified versus Traditional, right-to-left rendering, diacritics?

And across the whole lane: which common ways of saying it are missing? A reviewer may propose missing phrasings. **Deciding which words the tripwire fires on is not the reviewer's task.** Those words are the founder's (ruling 90).

**What they are shown.**
- The lane's fictional utterances, as a file identified by its fingerprint.
- The definitions above.
- The fictional campus's place names.

They are never shown any real person's data, any model output, or the held-out evaluation set. Custody of that set stays deferred (ruling 84).

**What they deliver.**
- A verdict per item: keep, fix (with corrected fictional text), relabel, or drop, each with a reason.
- A coverage note per lane, listing missing phrasings as fictional examples.
- A signed statement naming the lane, the file's fingerprint and the date.
- The raw sheet, kept.

**What is not asked.**
- Translating the platform's notices or pages. Multilingual intake is Phase 5 (ruling 113).
- Measuring the tripwire.
- Choosing its words.

**Effort per lane, in the floor's units.** 200 utterances. The ratified envelope is about $1–2k for native review of all twelve lanes together. Split evenly, that is about $83–167 a lane. That split is this scope's arithmetic, not a ruled figure.

**What the founder decides in the contract.**
- How many reviewers, and whether one person may take both Chinese lanes, or English.
- Payment, inside the envelope or beyond it.
- Confidentiality. The utterances are never published: published, they would show what the floor misses.
- A content notice, and the right to skip an item. The lanes cover person-danger classes, including self-harm and sexual violence.
- Who owns the corrected text. It becomes a permanent part of the corpus.
- How findings reach the hand.
- Review windows. These are part of Q12's deferred rest (ruling 141).
<<<END DOCUMENT 3>>>

## What each document rests on

**Abbreviations**
- **P** = the product tree at `8e9a12da`.
- **C** = the rulings checkout at `128b05cd`.
- **R30** = `C:exchange/RULINGS_2026-09-30.md`.
- **R24** and **R25** = `exchange/RULINGS_2026-09-24.md` and `-25.md`, identical in P and C.
- **R0903** = `exchange/RULINGS_2026-09-03.md`, identical in P and C.
- **SA** = `P:exchange/STANDING_AUTHORITY.md`.
- **GK** = general knowledge, not verified today.
- **L** = `P:exchange/CAPABILITY_LEDGER.md`.
- **MF** = `P:exchange/MERGED_FLOORS_PROPOSAL.md`.
- **GW** = `P:GROUNDWORK.md`.
- **AM** = `P:design/ACCESSIBILITY_MATRIX.md`.

**Document 1, the header**
- Ruling 138's words and "regenerated as units land": R30:117, R30:119.
- The hand holds no credential: SA:107-108.
- `.env` is ignored by git: `P:.gitignore:10-11`.
- No agent opens `.env`: `P:tools/session.py:130`.
- Only the app process reads it: R24:1370-1371; `P:packages/spine/understand/router.py:169-175`.

**Document 1, §1 (SES)**
- The grant and its bounds (sandbox, verified recipient only, disclosed as a real wire, takes effect on the word): R24:1359-1373.
- One send per rehearsal: R24:1388-1392.
- The domain name only in `.env`; the step list names no key, account identifier or domain: R24:859-863.
- The adapter is built to its seam against a fake: R30:117, R30:119.
- G-I-3g WAITS-FOUNDER: L:214.
- Twenty minutes: `SES-STEPS.md:15`.
- Step 0 gap: `P:evidence/maps/sweep-2-founder-dependencies-2026-09-24.md:68`, `:204`.
- The Gate A region: `P:.github/workflows/deploy-gate-a.yml:40`.
- The SES console path, Easy DKIM, CNAME records, DMARC, sandbox recipient behaviour, IAM actions, the `ses:Recipients` condition, access keys, SES prices, registrar fees: GK.
- The `SPINE_EMAIL_` prediction: `SES-STEPS.md:27-30`.
- Bounces travel through SNS signing, later: `P:WIRE_GATE_CHECKLIST.md:128-134`; L:215.
- Signature validation before any provider is pointed at the webhooks: `P:infra/README.md:87-89`.
- No production access: `SES-STEPS.md:37-40`.
- `dispatched` = accepted only; never read: `P:packages/spine/notify/email.py:9-27`.
- Wire `ses`: `email.py:49-52`.
- A row moves only on landing with witnesses: R30:31.
- The record is append-only: SA:89-93 (the never-line: no rewriting history or evidence).

**Document 1, §2 (AC-3)**
- Ruling 149's words: R30:186-190.
- The 12 named per-channel conditions, the five groups, the pair matrix and the 1,000 sequences: MF:55.
- G-A3: L:164.
- Landing by pull request, never to `main`: R30:13.
- Ten minutes: R30:188.

**Document 1, §3 (timestamp authorities)**
- The names and the ceiling: R30:121-125.
- The standing egress grant: R25:43.
- Provisional settings, the weekly batch, the register created by the first number: R24:446-459.
- The register is absent: `ls exchange | grep -i PROVISIONAL` in P and C, no output.
- Production injects a signer; the choice is founder/config: `P:packages/spine/store/anchor.py:13-20`.
- The local authority only today: L:136.
- G-I-6g: L:216.
- G-A12-a (second-signer writer): L:187.
- One token per checkpoint (`tsa1_ref`): `anchor.py:209-213`.
- Tokens in the record: `P:evals/records/tsa/` (`digicert.tsr`, `sectigo.tsr`; `git ls-files`).
- The pin setting `SPINE_TSA_CA`: `P:packages/spine/proof/tsa.py:63-70`.
- The pin is the trust anchor: `tsa.py:53-58`.
- Checked before storing: `anchor.py:116-121`.
- What leaves the machine: `tsa.py:10-12`.
- The store only adds: `anchor.py:7-11`.
- No account and no cost at either authority; root certificates are public: GK.

**Document 1, §4 (the real mind)**
- Rulings 143 and 19 (the cap, $0.0592): R30:150-152; R0903:33.
- G-I-7g and G-A6-c: L:217, L:171.
- The route and the price seated FOUNDER_RATIFIED: `P:db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql:50-57`, `:167-185`.
- `FIREWORKS_API_KEY`: `router.py:66-68`.
- Presence only, never printed: `P:packages/spine/worker.py:1914-1928`, `:1999-2007`.
- The key existed on 08-25: `FOUNDER-LIST-2026-09-24.md:39`; sweep-2:80.
- Fictional inputs, a real model, every call metered: `worker.py:2034-2037`.
- No real understanding pass today: L:137.
- Rows stay WAITS-FOUNDER until a fire's record exists: R30:152.
- The $200 breaker seed, awaiting ratification: `P:WIRE_GATE_CHECKLIST.md:84-96`.
- The Fireworks console steps: GK.

**Document 1, §5 (the runbook line)**
- Ruling 133: R30:81-85.
- The runbook's path, walled: `git -C P ls-files` lists `sheets/DEPLOY_RUNBOOK.md`; NEVER_OPEN at `tools/session.py:129`.
- §IV-A step 3 and "`pgcrypto` extension present": `infra/README.md:71-73`.
- The fingerprint binding: `P:crucible/BOOK_0_MANIFEST.md:255`.
- Ruling 31: SA:102-105.
- G-A9-c: L:180.
- The as-of plan was rebuilt after ruling 132 and has not supplied the line in either tree: `git grep -i btree_gist` in P and C; `C:exchange/PRESUMED_RULINGS.md:1567`.

**Document 1, §6 (the key ceremony)**
- Ruling 148 and its reading: R30:180-184.
- G-A15-e: L:201.
- The carve-out of held and discovery cards: `P:ARCHITECTURE.md:1188-1200` (§5.7).
- KMS, the signing key, SEC-6 the founder's: `ARCHITECTURE.md:1940-1952` (§7.3).
- The KEK's coverage: `ARCHITECTURE.md:1924-1926`.
- Counsel as named human, week 12 or earlier, the continuity-letter alternate: GW:856-865 (line 861).
- The contract's week 12: `P:CAMPAIGN_CONTRACT.md:173`.
- AWS stays in Phase 2: R24:857-859.
- The briefs are owed: `FOUNDER-LIST-2026-09-24.md:51`.
- KMS console steps, deletion window, prices: GK.

**Document 1, §7 (Twilio)**
- Rulings 85, 71, 136, 97: R24:847-850, :862; R24:399-418; R30:103; R24:1372-1373.
- Ruling 78: R24:654-669.
- G-I-1g and G-I-2g: L:212-213.
- The seam: `P:packages/spine/notify/sms.py:1-8`, `:37-44`.
- The signing secret rides the credentials: `WIRE_GATE_CHECKLIST.md:119-127`.
- Webhooks: `infra/README.md:87-89`.
- Seated words (SR-5): R30:5.
- Every console step, the trial limits, the verification form, the blocking of unverified numbers, the prices: GK.

**Document 1, §8 (seats)**
- Ruling 140: R30:127-131.
- G-A16-a and G-A16-b: L:203-204.
- The staffing minimum: GW:817-819.
- Shield officer review; the backup can resolve: GW:816, GW:346.
- The shield hides the reporter from implicated operators: GW:339-346.
- The activation conditions: `P:db/migrations/0001_tenants_and_rls.sql:38-40`; `0076_the_rulings_become_rows.sql:98-103`.
- The hand touches no real data: SA:89-93.

**Document 1, "What activation is not"**
- Three stages: R30:172.
- SES bound: R24:1367-1373, :1388-1392.
- Fingerprint only: `tsa.py:10-12`.
- Fictional text to the provider: `worker.py:2034-2037`; `router.py:4-7`.
- Twilio closed: R24:1372-1373.
- The never-line: SA:89-93.

**Document 2 (accessibility)**
- Task completion, not conformance; the negative case: GW:240, GW:276-287.
- The eight families and three kinds of evidence: GW:282-287.
- The hybrid (the hand writes, the founder smoke-tests, one auditor certifies 72 runs across four pairs); the envelope $3–8k and JAWS about $100: GW:845-852.
- 24×3=72, the four readers, six profiles, one-bar profile, CDC ≥90: MF:59.
- Law 2 (raw counts): MF:29-33.
- Law 6 (fictional only): MF:44.
- Enumerations and pairings not established; the eight do not reduce the floor; the record fields; separate evidence; blocked recorded as blocked; CDC is a separate human assessment: AM:7, AM:105-109.
- Surfaces I, E, C, K, N, O, F, T and M-missing: AM:17-29.
- Routes: `P:web/src/router.tsx:75-100`.
- The late-disposition panel: `git -C P diff --name-status ac26388c… HEAD -- web/src` (A `web/src/console/LateDisposition.tsx`); `ConsoleShell.tsx:941`.
- The ten acts: `P:exchange/investigations/capability-map-INV-4526.md:343`, re-measured at HEAD. `git grep -F -c -- '<path>'` over non-test `web/src` files returned 0 each for `/ratify`, `/not-campus`, `/attest-verification`, `/corrections`, `/confessions`, `/reopen`, `/close`, `/withdraw`, `/instruction`. `/route`'s one hit is an import, `web/src/main.tsx:5`.
- The three emergency-handoff acts: `P:packages/spine/api/console_api.py:3499`, `:3524`, `:3562`; 0 web hits for `emergency-handoff`, `/claim`, `/revoke`.
- The fictional operator sign-in: capability-map:367; AM:23.
- DRAFT marks and the design round: R30:176-178.
- Work starts when surfaces exist; Q12's rest deferred: R30:135-137.
- VPAT/ACR in Phase 2: GW:373-374.
- The ledger rows: L:172-175, L:189-191.
- The matrix's status: AM:3, AM:13.
- No task scripts in the tree: `git -C P ls-files | grep -i -E 'playwright|e2e|task[-_]?script|a11y|axe|journey'` (walled paths excluded) listed only `web/src/a11y.test.tsx`, the five journey tests and journey maps and reports.
- "An assistive-technology pair is a screen reader with a browser and platform": the definition AM:107 implies ("their actual browser/platform pairings").

**Document 3 (native speakers)**
- The floor's lane shape, 100/100, ≥30/≥30, separate Chinese scripts, adds never removes: MF:66.
- The hand writes the utterances; natives review; $1–2k: GW:845-852.
- The model-free floor, recall-biased, toward the emergency screen: `P:packages/spine/intake/tripwire.py:1-5`.
- v1.6, English and Spanish: `tripwire.py:39`, `:41`.
- Tagalog/Filipino and French: `P:exchange/worst-case-cases-2026-09-03/_tools/gen_cases.py:731`, `:740`.
- Arabic as a right-to-left lane: `P:packages/spine/tests/corpus/tripwire_lanes.json:347`; `t2_tripwire_lanes.json:122`, `:128`.
- 28 of 2,400, 2 of 12 lanes: L:150; `P:evidence/maps/acceptance-2026-09-24.md:100` (18 + 10).
- The language tags: my command, a Python read of each file's `cases[].language` only (no text printed).
  - `tripwire_lanes.json` → en 12, es 2, ko 1, zh-Hans 1, ar 1, vi 1.
  - `t2_tripwire_lanes.json` → en 5, zh-Hans 2, ar 2, es 1.
  - Sums: en 17, es 3, zh-Hans 3, ar 3, ko 1, vi 1 = 28.
- Written for the model's corpus: the `note` field of `tripwire_lanes.json` (read, not quoted).
- G-A14-b, -c, -d: L:195, L:196, L:332.
- The stems are his: R24:1057-1058 (ruling 90); L:332 (ruling 100).
- Held-out set custody deferred; the held-out twin is founder-held: R24:815-836; R0903:43.
- Multilingual intake is Phase 5: R25:49.
- Q12's rest deferred: R30:137.
- $83–167: my arithmetic, 1,000 ÷ 12 and 2,000 ÷ 12.
- "Published, they would show what the floor misses": this scope's reasoning from the corpus note that its cases are the ones the lexicon misses. It is not a ruling.

## For the founder
*Decisions of his that no ruling yet makes.*

1. **The twelve AC-14 lanes.** Only seven are nameable from permitted bytes. My recommendation: publish or confirm the twelve, as ruling 149 does for AC-3. Ruling 149's reading already obliges the hand to bring, in Monday's batch, every floor enumeration the permitted sources lack.
2. **AC-7's 24 journeys, 3 modalities, AT pairings and the spread of the 72 runs, and the 6 degraded profiles.** The same situation as item 1: not enumerated in any permitted source.
3. **How the auditor reaches the product** while it runs only on the build machine. The options:
   - a hosted fictional staging (Gate A, Phase 2 under ruling 85);
   - a temporary exposure of the build machine;
   - a packaged local install;
   - a supervised session.
   This is Q12's deferred rest (rulings 84 and 141).
4. **Whether the audit contract adds** the matrix's manual column, the CDC ≥90 scoring of templates, or both. If not the auditor, who scores CDC? The ratified envelope's words cover only the 72 runs.
5. **The SES recipient wall.** Should the recipient be outside the test domain, with the adapter's allowlist and an IAM recipient condition as the wall? The earlier step list suggested a same-domain mailbox. The SES mailbox simulator, which would test bounces, is an address other than his recipient, and ruling 97 does not cover it.
6. **A first real text message, even to his own phone.** No ruling grants it. Ruling 97 keeps Twilio closed, and ruling 136's question returns before any SMS provider connects.
7. **Whether naming Twilio discharges the provider bake-off.** Rulings 71, 85 and 138 name Twilio. GROUNDWORK §6 (GW:358-369) and DECISIONS.md:693-694 plan a six-criteria bake-off for the SMS provider at Phase 2 start. A search of `exchange/RULINGS_*.md`, `STANDING_AUTHORITY.md` and `DECISIONS.md` in C found no ruling that settles it.
8. **The timestamp pin.** It could be a tracked certificate file a door reviews, or his local file. It holds public certificates either way.
9. **What the week-12 key ceremony covers.**
   - Ruling 148 puts the cloud key service at Phase 2.
   - ARCHITECTURE §7.3 names a checkpoint-signing key, while the proof now rests on public timestamp authorities.
   - The witness brief calls it "the Phase-1 signing-key ceremony".
10. **The native-speaker contract:**
    - how many reviewers;
    - whether one person takes both Chinese lanes;
    - whether English gets a reviewer;
    - a content notice for the person-danger classes;
    - whether about $83–167 a lane is enough.
11. **The proposed hand-back phrases.** Seven phrases are proposed by the sheet: "the SES values are in place", "the stamp settings are in place", "the verify line is in", "the key ceremony is done", "the Twilio number is verified", "the real seats exist", and "AC-3's twelve are published at…". He may adopt or change any of them. Only "the SES domain is verified" is ruled (97).
12. **The app's $200-a-month spending-breaker seed** still reads unratified in `WIRE_GATE_CHECKLIST.md` item I. His $100-a-month cap on fires is lower.

## Could not verify

- **Provider consoles and prices.** Every step and price marked GK is unverified, because I used no network: SES, IAM, SNS, DMARC, Twilio and toll-free verification, Fireworks, KMS, and the no-account claim for DigiCert and Sectigo.
- **Walled enumerations.** The full list of twelve lanes, and AC-7's 24 journeys, 3 modalities, pairings and 6 profiles, sit in walled files I did not open.
- **The runbook.** Its actual text is walled. I relied on `infra/README.md:59-106`, which says it quotes §IV-A verbatim.
- **The key.** Whether a funded key is in any `.env` today (walled; its presence is only readable by the worker's gap line, which I did not run).
- **The breaker.** Whether the $200 breaker seed was since ratified. I read no database.
- **Placeholders.** The adapters' setting names and the as-of plan's verify line do not exist yet in either tree.
- **Sheet order.** Whether the founder's likely order matches the sheet's.
- **The web surfaces.** Whether any screen for the ten or three acts exists on a branch other than P's HEAD.

## Closure

**Done:** three documents drafted, handed back as text as the harness requires.
- I edited no tree and contacted no one.
- I used no network, container or test suite.
- I made no `git fetch`, `pull`, `push` or `stash`, and no `cd` or `&` chains.
- I created only the empty directory `…/scratchpad/4707/`.
- The harness refused no command.

**Walls.** I opened no walled path. One disclosure: `git -C P ls-files | grep -i -E 'runbook|GATE_A_REVIEW'` printed two file names under `sheets/`. That was names only, no content, and the names were used only to cite the runbook by path.

**Content I kept out.**
- Two of my reads printed corpus note fields and tripwire lexicon terms into my working context. None is quoted in any document.
- Ledger row G-A14-d contains a quoted plea sentence. It is not reproduced.
- Incidentally, `P:packages/spine/understand/router.py:60-64` carries a provider key's identifier and its last four characters in a code comment. That is the class; I did not reproduce the value. It is not a secret by itself. I noted it and did not act on it.

**Effort.** I ran at extra-high as my definition pins; the founder had asked for high.

**Paths:**
- the brief: `/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/briefs/founder-acts-DRAFTS-INVESTIGATOR-4707.md`;
- the three targets, when the hand saves these texts: `exchange/ACTIVATION_SHEET.md`, `exchange/procurement/ACCESSIBILITY_AUDIT_SCOPE.md`, `exchange/procurement/NATIVE_SPEAKER_REVIEW_SCOPE.md`.
