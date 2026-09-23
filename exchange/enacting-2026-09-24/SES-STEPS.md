# The SES test-mail domain — the founder's steps (ruling 85 of 2026-09-24)

*Written by the hand for the founder. It names no account, no key, no domain and no
region; every value is yours and stays outside this repository. Nothing here is run by the
hand. The email adapter's seam (`packages/spine/notify/email.py`) states its own limits:
an accepted message is `dispatched`, never stronger; bounces arrive later; confirmed-read
is never claimed for email.*

## What Phase 1 needs from you
One domain you own, used only for fictional test mail, verified in Amazon SES, with SES
still in its sandbox (sandbox is correct for Phase 1: it can only send to addresses you
verify, which is the wall we want). No production access request. No spend beyond the
domain.

## Steps (about twenty minutes, all on your accounts)
1. **Choose or register a domain used for nothing else** (a subdomain of one you own is
   fine). It will appear in test mail headers only.
2. **In the AWS console, SES → Identities → Create identity → Domain.** Enter the domain;
   keep Easy DKIM on. SES shows three CNAME records (DKIM) and, if you enable a custom
   MAIL FROM, one MX and one TXT.
3. **Add those records at your DNS host.** Wait for SES to show the identity as *Verified*
   (minutes to an hour).
4. **Verify one recipient address** (SES → Identities → Email address) that you control,
   for the sandbox's recipient wall. A mailbox on the same domain is simplest.
5. **Create an IAM user or role for the adapter with the single permission `ses:SendEmail`
   (and `ses:SendRawEmail`) scoped to that identity's ARN.** Generate its access key.
6. **Put the values in your `.env` in your checkout** (a never-open file to the hand), as
   the adapter landing will name them — the hand will send you the exact variable names
   with that landing's pull request, all of the shape `SPINE_EMAIL_*`; do not put them
   anywhere tracked.
7. **Tell the hand "the SES domain is verified"** — nothing else: not the domain, not the
   key, not the region. The hand then lands the SES adapter behind the seam, witnessed
   against a local fake that stalls, refuses and dies mid-call, and a fictional send to
   your verified recipient becomes the first real-wire evidence for AC-1's email channel,
   with its `dispatched` state in the export.

## What does not happen
No mail to any address you did not verify (the sandbox forbids it). No real person's
address anywhere in the tree. No production-access request until your word under ruling
20. Twilio waits for the pilot shape (ruling 85).
