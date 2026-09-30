*Saved by the orchestrator from investigator 4744 (R-0, the providers' documented shapes)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# R-0: the public interface shapes of the four providers, from the providers' own documentation (INVESTIGATOR 4744)

## Basis

**Result in brief**
- **Twilio's webhook signature: a provider-published known-answer vector exists and I reproduced it offline.**
- **SigV4: a provider-published known-answer vector exists and I reproduced it offline.** The vector is a Glacier PUT, not an SES POST with a JSON body.
- **SNS signature verification: I found no provider-published known-answer vector.** The documented signatures are placeholders, and the signing certificate is not on any documentation page.
- **Two findings the brief did not ask for**, both in the section "Where the plan's (gk) reading differs from the documentation":
  - **G-1:** the repository's phone pattern cannot see numbers in E.164 form, and E.164 is Twilio's documented number format.
  - **G-2:** canon's SMS delivery row and the code's comment on it read the "accept" rung differently.

**Repository read.** Read-only, from my own detached scratch worktree `<S>/4744/wt`.
- The worktree was made at `aec4670ba83f7613a85f83a33628e2034ffa5c3e` with `git -C "/Users/deepankerseth/.codex/worktrees/platform-landing/Libration AI Platform" worktree add --detach …`. Its HEAD was confirmed with `rev-parse`, and it was removed at the end (see Closure).
- Files read:
  - `packages/spine/understand/router.py` (whole)
  - `db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql:150-191`
  - `packages/spine/pii.py` (whole)
  - `packages/spine/tests/test_fictional_register.py:858-932`
  - `packages/spine/notify/send.py:20-59,128-155,1405-1499`
  - `ARCHITECTURE.md:808-847`
  - `db/migrations/0070_one_delivery_truth_with_its_guards.sql:1-30`
  - `packages/spine/proof/tsa.py:25-139`

**The plan.** From records checkout C: `~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/investigations/adapters-to-seams-PLAN-INV-4730/PLAN.md` (called PLAN below). I read it whole: §0.7 is :150-162, §1 is :164-342, and §6 D-7 is :562-564.

**The errors ledger.** `exchange/THE_HANDOFF.md` §8 (:1932-2110), read before any record or command chain.

**Web access, and how I counted it.**
- **80 WebFetch calls.** A "call" is one invocation of the fetch tool. Of the 80:
  - 70 returned page text I used;
  - 2 returned only a redirect notice, which I then fetched at the redirected URL;
  - 1 returned HTTP 404 (a guessed `.md` form of an S3 page);
  - 7 returned an empty or truncated page (listed under "Could not be read").
- **13 WebSearch calls.** I used them only to find URLs. No search summary is used as evidence anywhere in this record.
- **Domains reached:** `twilio.com/docs`, `docs.aws.amazon.com`, `rfc-editor.org` (and its subdomain `errata.rfc-editor.org`), `datatracker.ietf.org`, `knowledge.digicert.com` (DigiCert's own knowledge base; `digicert.com/kb` redirects there), `sectigo.com` (and `support.sectigo.com`), and `docs.fireworks.ai`.
- **What I did not do:** call any API; open a timestamp endpoint; download any file (the DigiCert `.cer`/`.pem` links and Sectigo's PDFs were not opened); submit any form; hold or use any account or credential.

**When the pages were read (W).** Every page was read on 2026-09-30 inside the window W = 12:22:16–12:39:29 UTC. I read the clock with `date -u` before the first fetch and after the last one. I did not take a time per page.

**How faithful each quotation is.** Each quoted row carries one of these marks:
- **[V]**: the page's own markdown, returned whole by the fetch tool. This covers every `docs.aws.amazon.com` page read, and those quotations are verbatim.
- **[Q]**: text the fetch tool's summarising model returned when told to quote verbatim. It is not byte-verified. This covers every Twilio, RFC, DigiCert, Sectigo and Fireworks page.
- **[Q2]**: two independent reads returned the same text.
- **[K]**: the transcription is confirmed by an offline recomputation of the known answer.

**Could not be read** (7 pages):
- `https://docs.aws.amazon.com/AmazonS3/latest/API/sig-v4-header-based-auth.html`: empty, twice.
- `…/AmazonS3/latest/API/sigv4-query-string-auth.html`: empty.
- `https://docs.aws.amazon.com/general/latest/gr/signature-v4-test-suite.html`: unreadable.
- `https://docs.aws.amazon.com/ses/latest/dg/using-ses-api-authentication.html`: empty. The `DeveloperGuide` URL of the same page was read.
- `https://www.rfc-editor.org/rfc/rfc2634.txt` and `https://datatracker.ietf.org/doc/html/rfc2634`: both truncated before §5.4.

**Other notes.**
- **Effort:** run at the effort my agent definition sets (extra-high). The founder asked for high; I did not change it.
- **Page text as data:** no page text addressed to an agent was met, and nothing on any page was obeyed.
- **Example credentials, a decision to review.** Three provider-published example values are quoted in the vectors below because a known-answer vector is useless without them:
  - Twilio's example Auth Token (`12345`);
  - AWS's "demonstration access key" `AKIAIOSFODNN7EXAMPLE`;
  - AWS's example secret, which ends `EXAMPLEKEY`.
  
  None of them is a credential to anything. Each is flagged where it appears. If the "never print a key" wall is read more strictly, the orchestrator may redact them. The pages that carry them are named, so any door can re-fetch.

---

## 1 · Twilio: outbound SMS, the inbound webhook, and status callbacks

| what the adapter needs | the shape, quoted | URL | read on (UTC) |
|---|---|---|---|
| Create-message method and URL | "POST https://api.twilio.com/2010-04-01/Accounts/{AccountSid}/Messages.json" [Q] | https://www.twilio.com/docs/messaging/api/message-resource | 2026-09-30 W |
| Authentication | "To authenticate requests to the Twilio APIs, use HTTP Basic authentication. Use your API key SID as the username and your API key secret as the password." · "When an API reference or guide specifies Account SID and Auth Token authentication, use the Account SID as the HTTP Basic authentication username and the Auth Token as the password." [Q] | https://www.twilio.com/docs/usage/requests-to-twilio | 2026-09-30 W |
| Request content type | "Twilio APIs expect the API request content type to be `application/x-www-form-urlencoded` or `multipart/form-data`." [Q] | https://www.twilio.com/docs/usage/requests-to-twilio | 2026-09-30 W |
| SMS parameters | To (required): "The recipient's phone number in E.164 format (for SMS/MMS) or channel address" · From: "The sender's Twilio phone number (in E.164 format), alphanumeric sender ID, Wireless SIM, short code, or channel address" · MessagingServiceSid: "The SID of the Messaging Service you want to associate with the Message" · Body: "The text content of the outgoing message. Can be up to 1,600 characters in length" · StatusCallback: "The URL of the endpoint to which Twilio sends Message status callback requests" · ValidityPeriod: "The maximum length in seconds that the Message can remain in Twilio's outgoing message queue. Accepted values are integers from 1 to 36000. Default value is 36000" [Q] | https://www.twilio.com/docs/messaging/api/message-resource | 2026-09-30 W |
| Number format | "The `To` phone number in your API request is not a valid phone number or is incorrectly formatted. Twilio requires phone numbers in E.164 format: a `+` followed by the country code and the subscriber number including the area code, with no spaces, dashes, or parentheses." (title "21211: Invalid 'To' Phone Number") [Q] | https://www.twilio.com/docs/api/errors/21211 | 2026-09-30 W |
| Success status | "201 Created": "(For `POST` requests only) Twilio successfully created a new resource. The response body contains the new resource." · responses are JSON, "application/json" [Q] | https://www.twilio.com/docs/usage/twilios-response | 2026-09-30 W |
| The message identifier | sid: "The unique, Twilio-provided string that identifies the Message resource", pattern "^(SM\|MM)[0-9a-fA-F]{32}$", length 34 characters [Q]. The pattern and length are as the fetch model reported them. | https://www.twilio.com/docs/messaging/api/message-resource | 2026-09-30 W |
| Status vocabulary | "The status of the Message. Possible values: `accepted`, `scheduled`, `canceled`, `queued`, `sending`, `sent`, `failed`, `delivered`, `undelivered`, `receiving`, `received`, or `read` (WhatsApp only)." [Q]<br>Per value [Q]:<br>• queued: "The API request to send an outbound message was successful and the message is queued to be sent out by a specific `From` sender."<br>• sending: "Twilio is in the process of dispatching the outbound message to the nearest upstream carrier in the network."<br>• sent: "The nearest upstream carrier accepted the outbound message."<br>• delivered: "Twilio has received confirmation of outbound message delivery from the upstream carrier."<br>• undelivered: "Twilio received a delivery receipt indicating that the outbound message was *not* delivered."<br>• accepted: "*[Messaging Service only]* Twilio has received your API request to immediately send an outbound message." | https://www.twilio.com/docs/messaging/api/message-resource | 2026-09-30 W |
| error_code on the resource | "The [error code] returned if the Message `status` is `failed` or `undelivered`. If no error was encountered, the value is `null`." [Q] | https://www.twilio.com/docs/messaging/api/message-resource | 2026-09-30 W |
| Error shape | "The following example shows a 400 Bad Request error that occurs when the request is missing a required parameter. The response includes the `code` and `more_info` properties to help you resolve the error." · code: "(If present) A Twilio-specific error code to help you identify the problem." · more_info: "(If present) A URL to Twilio documentation for the error code." (example in KV-T3) [Q] | https://www.twilio.com/docs/usage/twilios-response | 2026-09-30 W |
| 429, 500, 503 | "429 Too many requests": "You have reached the Twilio API concurrency limit." · "500 Server error": "Twilio encountered an internal error." · "503 Service unavailable": "The Twilio service is temporarily unavailable. Try again later." [Q] | https://www.twilio.com/docs/usage/twilios-response | 2026-09-30 W |
| Rate limits and retry | "Requests that receive 429 responses aren't processed and are safe to retry after backing off." · "Implement retries with exponential backoff; 429 responses are safe to retry." · "Monitor Twilio response headers like Twilio-Concurrent-Requests to understand current load" [Q]<br>"This means that the request wasn't processed and you can safely retry." · "To ensure deliverability during usage spikes, we recommend implementing retries with exponential backoff." [Q] | https://www.twilio.com/docs/api/errors/20429 · https://www.twilio.com/docs/usage/rest-api-best-practices | 2026-09-30 W |
| Idempotency of the create | NOT ESTABLISHED. It is not mentioned on the message-resource, requests-to-twilio or rest-api-best-practices pages ("NOT ON PAGE" on each). This establishes only that I found no key, not that none exists. | (the three pages above) | 2026-09-30 W |
| Opted-out recipient | "21610: Attempt to send to unsubscribed recipient" · "You have attempted to message a 'To' number that has replied with 'STOP' to one of your previous messages." · "You will not be able to send to the phone number specified in the 'To' parameter until the subscriber identified by the phone number has responded with 'START'." [Q] | https://www.twilio.com/docs/api/errors/21610 | 2026-09-30 W |
| Inbound: content type | "Twilio makes HTTP requests to your application in the `application/x-www-form-urlencoded` format." [Q]. The HTTP method is NOT stated on that page. | https://www.twilio.com/docs/messaging/guides/webhook-request | 2026-09-30 W |
| Inbound: parameters | MessageSid: "A 34-character unique identifier for the message" · SmsSid and SmsMessageSid: "Same value as MessageSid. Deprecated and included for backward compatibility" · AccountSid: "The 34-character SID of the Account associated with this message" · From: "The phone number or channel address that sent the message" · To: "The phone number or Channel address of the recipient" · Body: "The text body of the message. Up to 1600 characters long" · NumMedia, NumSegments, and the geographic parameters From/To City/State/Zip/Country · "Twilio will occasionally add new parameters without advance notice." [Q] | https://www.twilio.com/docs/messaging/guides/webhook-request | 2026-09-30 W |
| Signature validation algorithm, exactly | 1 "Take the full URL of the request URL you specify for your phone number or app, from the protocol (https...) through the end of the query string"<br>2 "If the request is a `POST`, sort all the `POST` parameters alphabetically (using Unix-style case-sensitive sorting order)"<br>3 "Iterate through the sorted list of `POST` parameters, and append the variable name and value (with no delimiters) to the end of the URL string"<br>4 "Sign the resulting string with HMAC-SHA1 using your AuthToken as the key"<br>5 "Base64-encode the resulting hash value"<br>6 "Compare your hash to ours, submitted in the X-Twilio-Signature header"<br>[Q][K]: the worked example reproduces offline (KV-T1). | https://www.twilio.com/docs/usage/security | 2026-09-30 W |
| All parameters, never a list | "In practice, this MUST include all received parameters, not a hardcoded list of parameters that you receive today. New parameters may be added without notice." [Q] | https://www.twilio.com/docs/usage/security | 2026-09-30 W |
| Hash, key, JSON bodies | "Twilio hashes the signature with the HMAC-SHA1 hashing algorithm using your account auth token as the secret key." · "Twilio sorts these parameters alphabetically and appends them to the URL when calculating the signature." · for JSON: "Twilio appends a `bodySHA256` query parameter to your webhook URL. The parameter value is a SHA-256 hash of the raw JSON request body." [Q] | https://www.twilio.com/docs/usage/webhooks/webhooks-security | 2026-09-30 W |
| What Twilio does with the response body | "...and expects to receive TwiML in response." [Q] (webhook-request page)<br>MIME table [Q]: "text/xml, application/xml, text/html" → "Twilio interprets the returned document as a TwiML XML Instruction Set. This is the most commonly used response." · "text/plain" → "Twilio returns the content of the text file to the sender in the form of a message."<br>On `<Response>` [Q]: "all verb elements must be nested within this element. Any other structure is considered invalid." | https://www.twilio.com/docs/messaging/guides/webhook-request · https://www.twilio.com/docs/messaging/twiml | 2026-09-30 W |
| A non-2xx answer or a timeout | "11200: HTTP retrieval failure" · "Twilio was unable to retrieve a successful response from your webhook URL. This error means Twilio sent an HTTP request to the URL you configured (for example, a TwiML endpoint or a status callback) and received either a non-2xx response, a connection failure, or a response it could not parse." · "Set a fallback URL on your Twilio phone number or TwiML app, ideally hosted on separate infrastructure, so Twilio can retry on a different endpoint if your primary URL fails." [Q] | https://www.twilio.com/docs/api/errors/11200 | 2026-09-30 W |
| Webhook timeouts and retries | Connect Timeout "Default: `5000`" ms · Read Timeout "Default: `15000`" · Total Timeout "Default: `15000`" · retry policy "Default: `ct`" and count "Default: `1`" · "To distinguish retry attempts, use the HTTP header `I-Twilio-Idempotency-Token`." · "You can override connections on all product webhooks except for Twilio Conversations and Twilio Frontline." [Q]. This page is about connection overrides; whether these defaults bind Messaging webhooks is not stated. | https://www.twilio.com/docs/usage/webhooks/webhooks-connection-overrides | 2026-09-30 W |
| Status callbacks: transport | "provide your status callback URL in the `StatusCallback` parameter of each message" · "Twilio sends status callback requests as `POST` requests with the `Content-Type` set to `application/x-www-form-urlencoded`" [Q] | https://www.twilio.com/docs/messaging/guides/track-outbound-message-status | 2026-09-30 W |
| Status callbacks: parameters | MessageStatus: "The status of the Message resource at the time the status callback request was sent" · ErrorCode: "If an error occurred (i.e. the `MessageStatus` is `failed` or `undelivered`), this property provides additional information about the failure" · RawDlrDoneDate: "This property is a passthrough of the Done Date included in the DLR (Delivery Receipt) that Twilio received from the carrier" (`YYMMDDhhmm`) · the example body also carries AccountSid, From, MessageSid, SmsSid, SmsStatus (KV-T4) [Q] | https://www.twilio.com/docs/messaging/guides/track-outbound-message-status | 2026-09-30 W |
| Status callbacks: order | "There is no guarantee that the status callback requests always arrive at your endpoint in the order they were sent" [Q] | https://www.twilio.com/docs/messaging/guides/track-outbound-message-status | 2026-09-30 W |
| What "delivered" asserts | "Twilio has received confirmation of outbound message delivery from the upstream carrier." [Q]. This is the carrier's DLR, relayed; compare canon `ARCHITECTURE.md:843`, "carrier DLR `delivered` (carrier-asserted; handset-level only where available)". | https://www.twilio.com/docs/messaging/api/message-resource | 2026-09-30 W |
| Answering a status callback | "respond to status callbacks requests with either a `204 No Content` or a `200 OK` with `Content-Type: text/xml` and an empty `<Response/>` in the body." [Q] | https://www.twilio.com/docs/messaging/twiml | 2026-09-30 W |

### Known-answer vectors (Twilio)

**KV-T1: the X-Twilio-Signature worked example** ([Q][K]; https://www.twilio.com/docs/usage/security)
- Auth Token: `12345` (Twilio's published example token, not a credential).
- URL: `https://example.com/myapp.php?foo=1&bar=2`
- POST parameters (sorted): `CallSid: CA1234567890ABCDE`, `Caller: +14158675310`, `Digits: 1234`, `From: +14158675310`, `To: +18005551212`
- Concatenated string: `https://example.com/myapp.php?foo=1&bar=2CallSidCA1234567890ABCDECaller+14158675310Digits1234From+14158675310To+18005551212`
- Resulting signature: `L/OH5YylLD5NRKLltdqwSvS0BnU=`
- Reproduced offline. The command was `python3 -B -c '… base64.b64encode(hmac.new(b"12345", s.encode(), hashlib.sha1).digest()) …'` with `s` = the concatenated string above, and it printed `L/OH5YylLD5NRKLltdqwSvS0BnU=`.
- Two properties this vector exercises: the query string stays in the URL unsorted, and only the POST parameters are sorted.
- **FLAG: phone-shaped tokens outside `555-01xx`:** `+14158675310` (twice) and `+18005551212`. Per the brief, this would need the landed-copy mark. I have not marked it.
- **Measured:** the repository's scanner does *not* match these E.164 forms (G-1 below). So in a landed file they would pass the scan, not be refused.

**KV-T2: create-message example output** ([Q2] for the fields below; the first read omitted `subresource_uris`; https://www.twilio.com/docs/messaging/api/message-resource). No HTTP status is shown with it on the page.
```json
{
  "account_sid": "ACXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX",
  "api_version": "2010-04-01",
  "body": "Hi there",
  "date_created": "Thu, 24 Aug 2023 05:01:45 +0000",
  "date_sent": "Thu, 24 Aug 2023 05:01:45 +0000",
  "date_updated": "Thu, 24 Aug 2023 05:01:45 +0000",
  "direction": "outbound-api",
  "error_code": null,
  "error_message": null,
  "from": "+15557122661",
  "num_media": "0",
  "num_segments": "1",
  "price": null,
  "price_unit": null,
  "messaging_service_sid": "MGaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "sid": "SMaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
  "status": "queued",
  "subresource_uris": {
    "media": "/2010-04-01/Accounts/ACaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa/Messages/SMaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa/Media.json"
  },
  "to": "+15558675310",
  "uri": "/2010-04-01/Accounts/ACaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa/Messages/SMaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa.json"
}
```
- **FLAG:** `+15557122661` and `+15558675310` are outside `555-01xx`. The scanner does not see them (G-1).
- Two further oddities: the example sid `SMaaaa…` does satisfy `^(SM|MM)[0-9a-fA-F]{32}$`, but `account_sid` reads `ACXXXX…` while `uri` reads `ACaaaa…`. That inconsistency is on the page.

**KV-T3: error example** ([Q]; https://www.twilio.com/docs/usage/twilios-response)
```json
{
  "status": 400,
  "message": "No to number is specified",
  "code": 21201,
  "more_info": "http:\/\/www.twilio.com\/docs\/errors\/21201"
}
```

**KV-T4: status-callback example body** ([Q]; https://www.twilio.com/docs/messaging/guides/track-outbound-message-status)
```
"AccountSid": "ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
"From": "+15017250604"
"MessageSid": "SM1342fe1b2c904d1ab04f0fc7a58abca9"
"MessageStatus": "sent"
"SmsSid": "SM1342fe1b2c904d1ab04f0fc7a58abca9"
"SmsStatus": "sent"
```
- **FLAG:** `+15017250604` is outside `555-01xx`, and the scanner does not see it (G-1).

**KV-T5: TwiML replies** ([Q]; https://www.twilio.com/docs/messaging/twiml)
```xml
<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message><Body>Hello World!</Body></Message>
</Response>
```
```xml
<?xml version="1.0" encoding="UTF-8" ?>
<Response>
    <Message>This is message 1 of 2.</Message>
    <Message>This is message 2 of 2.</Message>
</Response>
```

---

## 2 · Amazon SES (outbound email) and SNS (inbound events)

### SES SendEmail (API v2)

| what the adapter needs | the shape, quoted | URL | read on (UTC) |
|---|---|---|---|
| Action and version | "POST /v2/email/outbound-emails HTTP/1.1" · "Content-type: application/json" · the page's SDK links name the API `sesv2-2019-09-27` [V] | https://docs.aws.amazon.com/ses/latest/APIReference-V2/API_SendEmail.html | 2026-09-30 W |
| Body: the fields a simple text send uses | `"Content": { "Simple": { "Body": { "Html": {"Charset","Data"}, "Text": { "Charset": "string", "Data": "string" } }, "Subject": { "Charset": "string", "Data": "string" } } }`, `"Destination": { "BccAddresses", "CcAddresses", "ToAddresses": [ "string" ] }`, `"FromEmailAddress": "string"`, and the optional `"ConfigurationSetName"` and `"EmailTags"`. Braces condensed from the page's Request Syntax; the full block is on the page. [V] | https://docs.aws.amazon.com/ses/latest/APIReference-V2/API_SendEmail.html | 2026-09-30 W |
| Requiredness | Content: "Required: Yes" · Destination: "Required: No" · FromEmailAddress: "The email address to use as the "From" address for the email. The address that you specify has to be verified." "Required: No" [V] | https://docs.aws.amazon.com/ses/latest/APIReference-V2/API_SendEmail.html | 2026-09-30 W |
| Response | "HTTP/1.1 200" · `{ "MessageId": "string" }` · "A unique identifier for the message that is generated when the message is accepted." · "It's possible for Amazon SES to accept a message without sending it. For example, this can happen when the message that you're trying to send has an attachment that contains a virus, or when you send a templated email that contains invalid personalization content." [V] | https://docs.aws.amazon.com/ses/latest/APIReference-V2/API_SendEmail.html | 2026-09-30 W |
| Action errors | AccountSuspendedException 400 · BadRequestException 400 · LimitExceededException 400 · MailFromDomainNotVerifiedException 400 · MessageRejected 400 ("The message can't be sent because it contains invalid content.") · NotFoundException 404 · SendingPausedException 400 · TooManyRequestsException 429 [V] | https://docs.aws.amazon.com/ses/latest/APIReference-V2/API_SendEmail.html | 2026-09-30 W |
| Common errors | AccessDeniedException 403 · ExpiredTokenException 403 · IncompleteSignature 403 · InternalFailure 500 · MalformedHttpRequestException 400 · NotAuthorized 401 · OptInRequired 403 · RequestAbortedException 400 · RequestEntityTooLargeException 413 · RequestTimeoutException 408 · ServiceUnavailable 503 · ThrottlingException 400 · UnknownOperationException 404 · UnrecognizedClientException 403 · ValidationError 400 [V]. **How the error name reaches the client on the wire (a header or the body) is not on the page: NOT ESTABLISHED.** | https://docs.aws.amazon.com/ses/latest/APIReference-V2/CommonErrors.html | 2026-09-30 W |
| A retry after a 5xx or timeout can duplicate | "On rare occasions, a `SendEmail` or `SendRawEmail` request may time out or return a server error after the email has already been accepted for delivery. If your application retries the request, a second email with a different message ID may be sent." [V] | https://docs.aws.amazon.com/ses/latest/dg/troubleshoot-error-messages.html | 2026-09-30 W |
| The sandbox refusal text (it names addresses) | "**Email address is not verified. The following identities failed the check in region *region*: *identity1*, *identity2*, *identity3***—… If your account is still in the Amazon SES sandbox, you also must verify every recipient email address except for the recipients provided by the Amazon SES mailbox simulator." · "When your call to Amazon SES to send an email fails, you are not billed for that email." [V] | https://docs.aws.amazon.com/ses/latest/dg/troubleshoot-error-messages.html | 2026-09-30 W |
| What the sandbox itself enforces | "The sandbox status for your account is unique per each AWS Region." · "You can only send mail **to** verified email addresses and domains, or to the Amazon SES mailbox simulator." · "You can send a maximum of 200 messages per 24-hour period." · "You can send a maximum of 1 message per second." · "For sending authorization, neither you nor the delegate sender can send email to non-verified email addresses." · after production: "you still have to verify all identities that you use as "From", "Source", "Sender", or "Return-Path" addresses." [V] | https://docs.aws.amazon.com/ses/latest/dg/request-production-access.html | 2026-09-30 W |
| Endpoint | us-east-1 row: "email.us-east-1.amazonaws.com", Protocol "HTTPS" (also `email-fips.…`, `email.us-east-1.api.aws`) · us-west-2: "email.us-west-2.amazonaws.com" · eu-west-1: "email.eu-west-1.amazonaws.com" · quotas: "Sending quota" "Each supported Region: 200 per 24 hours"; "Sending rate" "Each supported Region: 1 per second" [V] | https://docs.aws.amazon.com/general/latest/gr/ses.html | 2026-09-30 W |

### SigV4 (the signing that SES v2 requires)

| what the adapter needs | the shape, quoted | URL | read on (UTC) |
|---|---|---|---|
| Canonical request | "To create a canonical request, concatenate the following strings, separated by newline characters." `<HTTPMethod>\n <CanonicalURI>\n <CanonicalQueryString>\n <CanonicalHeaders>\n <SignedHeaders>\n <HashedPayload>` · "If the URI does not include a `?`, there is no query string in the request, and you set the canonical query string to an empty string (`""`). You will still need to include the newline character (`"\n"`)." [V] | https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_sigv-create-signed-request.html | 2026-09-30 W |
| Which headers are signed | "CanonicalHeaders list must include the following: HTTP `host` header. If the `Content-Type` header is present in the request, you must add it to the CanonicalHeaders list. Any `x-amz-*` headers that you plan to include in your request must also be added." · names "use lowercase characters", "appear in alphabetical order", "be followed by a colon"; values: "trim any leading or trailing spaces", "convert sequential spaces to a single space" · SignedHeaders: "An alphabetically sorted, semicolon-separated list of lowercase request header names." · HashedPayload: "Hex(SHA256Hash(<payload>>))" [V] | same | 2026-09-30 W |
| String to sign | "concatenate the following strings, separated by newline characters. Do not end this string with a newline character." `Algorithm \n RequestDateTime \n CredentialScope \n HashedCanonicalRequest` · "SigV4 – Use `AWS4-HMAC-SHA256`" · scope format "`YYYYMMDD/region/service/aws4_request`" [V] | same | 2026-09-30 W |
| Signing key and signature | `DateKey = HMAC-SHA256("AWS4"+"<SecretAccessKey>", "<YYYYMMDD>")`, `DateRegionKey = HMAC-SHA256(<DateKey>, "<aws-region>")`, `DateRegionServiceKey = HMAC-SHA256(<DateRegionKey>, "<aws-service>")`, `SigningKey = HMAC-SHA256(<DateRegionServiceKey>, "aws4_request")` · "signature = hash(SigningKey, string-to-sign)" · "Convert the signature from binary to hexadecimal representation, in lowercase characters." [V] | same | 2026-09-30 W |
| Authorization header | "There is no comma between the algorithm and `Credential`. However, the other elements must be separated by commas." Example: `Authorization: AWS4-HMAC-SHA256 Credential=AKIAIOSFODNN7EXAMPLE/20220830/us-east-1/ec2/aws4_request, SignedHeaders=host;x-amz-date, Signature=<calculated-signature>` (the page breaks it across lines "for readability") [V] | same | 2026-09-30 W |
| X-Amz-Date format | "The format must be ISO 8601 basic format (YYYYMMDD'T'HHMMSS'Z'). For example, the following date time is a valid X-Amz-Date value: `20120325T120000Z`." [V] | https://docs.aws.amazon.com/ses/latest/APIReference-V2/CommonParameters.html | 2026-09-30 W |
| The service name for SES v2 in the scope | **NOT ESTABLISHED** from any API page. The only AWS page that names it is the SMTP-password derivation, which is a different use of the same HMAC chain: `SERVICE = "ses"` (with `DATE = "11111111"`, `MESSAGE = "SendRawEmail"`, `TERMINAL = "aws4_request"`, `VERSION = 0x04`) [V] | https://docs.aws.amazon.com/ses/latest/dg/smtp-credentials.html | 2026-09-30 W |

### SNS inbound (HTTP/S delivery)

| what the adapter needs | the shape, quoted | URL | read on (UTC) |
|---|---|---|---|
| Content type and headers | "By default, Amazon SNS sends all the notification to HTTP/S endpoints with `Content-Type` set to `text/plain; charset=UTF-8`." · `x-amz-sns-message-type`: "The possible values are `SubscriptionConfirmation`, `Notification`, and `UnsubscribeConfirmation`." · `x-amz-sns-message-id`: "A Universally Unique Identifier (UUID), unique for each message published. For a notification that Amazon SNS resends during a retry, the message ID of the original message is used." · `x-amz-sns-topic-arn` · `x-amz-sns-subscription-arn` [V] | https://docs.aws.amazon.com/sns/latest/dg/http-header.html | 2026-09-30 W |
| Content type can be changed | headerContentType: "When the raw message delivery is disabled for a subscription (default), or when the delivery policy is defined on the topic-level, the supported header content types are `application/json` and `text/plain`." [V] | https://docs.aws.amazon.com/sns/latest/dg/sns-message-delivery-retries.html | 2026-09-30 W |
| Notification fields | Type, MessageId, TopicArn, Subject ("This is an optional parameter. If no `Subject` was specified, then this name-value pair does not appear in this JSON document."), Message, Timestamp ("The time (GMT) when the notification was published."), SignatureVersion, Signature, SigningCertURL ("The URL to the certificate that was used to sign the message."), UnsubscribeURL, MessageAttributes (optional) [V] | https://docs.aws.amazon.com/sns/latest/dg/http-notification-json.html | 2026-09-30 W |
| SubscriptionConfirmation fields | Type, MessageId, Token ("A value you can use with the `ConfirmSubscription` action to confirm the subscription. Alternatively, you can simply visit the `SubscribeURL`."), TopicArn, Message, SubscribeURL ("The URL that you must visit to confirm the subscription."), Timestamp, SignatureVersion, Signature, SigningCertURL · "Amazon SNS doesn't send notifications to this endpoint until the subscription is confirmed" [V] | https://docs.aws.amazon.com/sns/latest/dg/http-subscription-confirmation-json.html | 2026-09-30 W |
| UnsubscribeConfirmation fields | The same fields as SubscriptionConfirmation. Its SubscribeURL is "The URL that you must visit to re-confirm the subscription." [V] | https://docs.aws.amazon.com/sns/latest/dg/http-unsubscribe-confirmation-json.html | 2026-09-30 W |
| Signature verification procedure, exactly | Notification: "Includes `Message`, `MessageId`, `Subject` (if present), `Timestamp`, `TopicArn`, and `Type`." · SubscriptionConfirmation or UnsubscribeConfirmation: "Includes `Message`, `MessageId`, `SubscribeURL`, `Timestamp`, `Token`, `TopicArn`, and `Type`." · "Amazon SNS requires the string to sign to follow a strict, fixed field order for verification. **Only the explicitly required fields must be included**—no extra fields can be added. Optional fields, such as `Subject`, must be included only if present in the message and must appear in the exact position defined by the required field order." · format `KeyNameOne\nValueOne\nKeyNameTwo\nValueTwo\n` · "The complete string to sign ends with a single trailing newline character after the last field's value. Do not add any newline characters beyond that one." · "Arrange the key-value pairs in byte-sort order (alphabetical by key name)." · "The `Signature` field in the message is Base64-encoded." · "For `SignatureVersion` **1**, use **SHA1** … For `SignatureVersion` **2**, use **SHA256**" · "If any field contains escaped characters (for example, `\n`), convert them to their **original form** to make sure an exact match." [V] | https://docs.aws.amazon.com/sns/latest/dg/sns-verify-signature-of-message-verify-message-signature.html | 2026-09-30 W |
| The certificate and its URL | "Make sure the `SigningCertURL` is from a trusted AWS domain (for example, https://sns.us-east-1.amazonaws.com). Reject any URLs **outside AWS domains** for security reasons." · "Extract the **public key** from the downloaded X.509 certificate." [V]<br>Best practices [V]: "Always retrieve the signing certificate using HTTPS to prevent unauthorized interception attacks." · "Check that the certificate is issued by Amazon SNS." · "Confirm that the certificate's chain of trust is valid." · "The certificate should come from an SNS-signed URL." · "Don't trust any certificates provided in the message without validation." · "Reject any message with an unexpected `TopicArn` to prevent spoofing." | same · https://docs.aws.amazon.com/sns/latest/dg/sns-verify-signature-of-message.html | 2026-09-30 W |
| Signature versions | "SignatureVersion1 – Uses an SHA1 hash of the message." · "SignatureVersion2 – Uses an SHA256 hash of the message. This provides stronger security and is the recommended option." · per field: "If the `SignatureVersion` is **2**, `Signature` is a Base64-encoded `SHA256withRSA` signature of …" [V] | https://docs.aws.amazon.com/sns/latest/dg/sns-verify-signature-of-message.html · …/http-notification-json.html | 2026-09-30 W |
| The default version, and how to set it | "Amazon SNS topics default to `SignatureVersion` **1**. You can configure this setting using the `SetTopicAttributes` API action." · `aws sns set-topic-attributes --topic-arn … --attribute-name SignatureVersion --attribute-value 2` [V] | https://docs.aws.amazon.com/sns/latest/dg/sns-verify-signature-of-message-configure-message-signature.html | 2026-09-30 W |
| Confirming a subscription | "you must visit the `SubscribeURL` URL (for example, by sending an HTTP GET request to the URL)" · "The document returns the subscription ARN for the endpoint within the `ConfirmSubscriptionResult` element." [V] (KV-A6) | https://docs.aws.amazon.com/sns/latest/dg/SendMessageToHttp.prepare.html | 2026-09-30 W |
| What the endpoint must answer, and within what time | "The connection times out in about 15 seconds. If your endpoint does not respond in time, Amazon SNS considers the delivery a failed attempt. The same applies if your endpoint returns a status code outside the range of 200–4*xx*." · "By default, if the initial delivery fails, Amazon SNS attempts up to three retries with a delay between failed attempts set at 20 seconds." · "Amazon SNS uses the `x-amz-sns-message-id` header field to identify each message published … you can determine whether the message is a retry attempt." [V] | https://docs.aws.amazon.com/sns/latest/dg/SendMessageToHttp.prepare.html | 2026-09-30 W |
| Retry law | "Amazon SNS considers all 5XX errors and 429 (too many requests sent) errors as retryable. These errors are subject to the delivery policy. All other errors are considered as permanent failures and retries will not be attempted." · "The total policy retry time for an HTTP/S endpoint cannot be greater than 3,600 seconds." · defaults table: numRetries "Default: 3", minDelayTarget "Default: 20", maxDelayTarget "Default: 20", backoffFunction "Default: linear" [V] | https://docs.aws.amazon.com/sns/latest/dg/sns-message-delivery-retries.html | 2026-09-30 W |
| JSON escapes | "Use a JSON parser that handles converting the escaped representation of control characters back to their ASCII character values (for example, converting \\n to a newline character)." · "The signature uses the message and subject in their original forms as part of the string to sign." [V] | https://docs.aws.amazon.com/sns/latest/dg/SendMessageToHttp.prepare.html | 2026-09-30 W |

### The SES event JSON carried in the SNS `Message`

| what the adapter needs | the shape, quoted | URL | read on (UTC) |
|---|---|---|---|
| The event word | `eventType`: "Possible values: `Bounce`, `Complaint`, `Delivery`, `Send`, `Reject`, `Open`, `Click`, `Rendering Failure`, `DeliveryDelay`, or `Subscription`. If you did not set up event publishing this field is named `notificationType`." [V] · notificationType: "Possible values are `Bounce`, `Complaint`, or `Delivery`. If you set up event publishing, this field is named `eventType`." [V] | https://docs.aws.amazon.com/ses/latest/dg/event-publishing-retrieving-sns-contents.html · https://docs.aws.amazon.com/ses/latest/dg/notification-contents.html | 2026-09-30 W |
| The message id | `mail.messageId`: "A unique ID that Amazon SES assigned to the message. Amazon SES returned this value to you when you sent the message." [V] | …/event-publishing-retrieving-sns-contents.html | 2026-09-30 W |
| Bounce | `bounceType` ("The type of bounce, as determined by Amazon SES."), `bounceSubType`, `bouncedRecipients[].emailAddress`, `timestamp`, `feedbackId`, `reportingMTA` · types: `Undetermined`/`Undetermined`; `Permanent`/`General`, `NoEmail`, `Suppressed`, OnAccountSuppressionList, EmailValidationSuppressed, OnTenantSuppressionList; `Transient`/`General`, `MailboxFull`, `MessageTooLarge`, `CustomTimeoutExceeded`, `ContentRejected`, `AttachmentRejected` · "The event publishing system only publishes hard bounces and soft bounces that are no longer retried by Amazon SES." [V]. The notification-contents page adds `Permanent`/`UnsubscribedRecipient` [V]. | same, and …/notification-contents.html | 2026-09-30 W |
| Complaint | `complainedRecipients[].emailAddress`, `timestamp`, `feedbackId`, `complaintSubType` ("can either be null or `OnAccountSuppressionList`"; also "`OnTenantSuppressionList`"), plus optional `userAgent`, `complaintFeedbackType` (abuse, auth-failure, fraud, not-spam, other, virus), `arrivalDate` · "Most ISPs redact the email addresses of recipients who submit complaints." [V] | …/event-publishing-retrieving-sns-contents.html | 2026-09-30 W |
| Delivery | `timestamp` ("when Amazon SES delivered the email to the recipient's mail server"), `processingTimeMillis`, `recipients`, `smtpResponse` ("The SMTP response message of the remote ISP that accepted the email from Amazon SES."), `reportingMTA`, `remoteMtaIp` [V] | same | 2026-09-30 W |
| Parsing obligations | "SES does not make ordering or batching guarantees for notifications sent through Amazon SNS." · "You might receive multiple types of Amazon SNS notifications for one recipient." · "SES reserves the right to add additional fields to the notifications. As such, applications that parse these notifications must be flexible enough to handle unknown fields." [V] | …/notification-contents.html | 2026-09-30 W |

### Known-answer vectors (AWS)

**KV-A1: SigV4, the Glacier "Example Signature Calculation"** ([V][K]; https://docs.aws.amazon.com/amazonglacier/latest/dev/amazon-glacier-signing-requests.html)
- Assumptions on the page: "The time stamp of the request is `Fri, 25 May 2012 00:24:53 GMT`." and "The endpoint is US East (N. Virginia) Region ` us-east-1`."
- Canonical request:
```
PUT
/-/vaults/examplevault

host:glacier.us-east-1.amazonaws.com
x-amz-date:20120525T002453Z
x-amz-glacier-version:2012-06-01

host;x-amz-date;x-amz-glacier-version
e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
```
- String to sign:
```
AWS4-HMAC-SHA256
20120525T002453Z
20120525/us-east-1/glacier/aws4_request
5f1da1a2d0feb614dd03d71e87928b8e449ac87614479332aced3a701f916743
```
- "If the secret access key, `wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY`, is used, then the calculated signature is:" `3ce5b2f2fffac9262b4da9256f8d086b4aaf42eba5f111c21681a65a127b7c2a`.
- Header, "for the demonstration access key `AKIAIOSFODNN7EXAMPLE`": `Authorization: AWS4-HMAC-SHA256 Credential=AKIAIOSFODNN7EXAMPLE/20120525/us-east-1/glacier/aws4_request, SignedHeaders=host;x-amz-date;x-amz-glacier-version, Signature=3ce5b2f2fffac9262b4da9256f8d086b4aaf42eba5f111c21681a65a127b7c2a`.
- Reproduced offline with a `python3 -B -c` HMAC-SHA256 chain. It printed `A hash(CR) 5f1da1a2…916743 True` and `A sig 3ce5b2f2…7b7c2a True`.
- **FLAG: credential class.** Two AWS-published fictitious example credentials appear here: an access key id beginning `AKIA`, and a secret ending `EXAMPLEKEY`. The repository's door secret-pattern scans list `AKIA` (`evals/records/redoor-d125-2026-08-25.md:29`; `evidence/MANIFEST.md:346`).
- **Limits of this vector.** It covers PUT with no body and no Content-Type, for service `glacier`. It does *not* exercise a JSON payload hash or a signed `content-type`, which is what SES v2 needs. **I found no AWS-published known-answer vector for a SigV4 POST with a JSON body.**
- **The same page's second (streaming) example did NOT reproduce.**
  - Documented signature: `b092397439375d59119072764a1e9a144677c43d9906fd98a5742c57a2855de6`.
  - My recomputation from the documented canonical request (payload hash `726e392c…a628`, which did reproduce as SHA-256 of "Welcome to Amazon Glacier.") gives `e8ba379a747bc294584102fd2430f7a563696740882e149c87b15754e7c10a89`.
  - Either the page is inconsistent or an input is unstated. **Do not use it.**

**KV-A2: the SNS string-to-sign construction examples** ([V]; https://docs.aws.amazon.com/sns/latest/dg/sns-verify-signature-of-message-verify-message-signature.html). These construction vectors have no signature attached.
```
Message
My Test Message
MessageId
4d4dc071-ddbf-465d-bba8-08f81c89da64
Subject
My subject
Timestamp
2019-01-31T04:37:04.321Z
TopicArn
arn:aws:sns:us-east-2:123456789012:s4-MySNSTopic-1G1WEFCOXTC0P
Type
Notification
```
```
Message
Please confirm your subscription
MessageId
3d891288-136d-417f-bc05-901c108273ee
SubscribeURL
https://sns.us-east-2.amazonaws.com/...
Timestamp
2024-01-01T00:00:00.000Z
Token
abc123...
TopicArn
arn:aws:sns:us-east-2:123456789012:MyTopic
Type
SubscriptionConfirmation
```
- The second example's `...` values are placeholders on the page.
- The page's verification command: `openssl dgst -sha256 -verify public_key.pem -signature signature.bin <<< "$STRING_TO_SIGN"` → "Verified OK" or "Verification Failure".

**KV-A3: the SNS envelopes** ([V]). Every documented `Signature` is a placeholder (`"EXAMPLEw6JRN..."`, `"EXAMPLEpH+DcEw…"`, `"EXAMPLEHXgJm..."`), every Token is truncated (`"2336412f37..."`), and the certificate behind `SigningCertURL` is not on a documentation page. **So none of these is a runnable signature vector. They are shape vectors only.**

Notification (https://docs.aws.amazon.com/sns/latest/dg/http-notification-json.html):
```
POST / HTTP/1.1
x-amz-sns-message-type: Notification
x-amz-sns-message-id: 22b80b92-fdea-4c2c-8f9d-bdfb0c7bf324
x-amz-sns-topic-arn: arn:aws:sns:us-west-2:123456789012:MyTopic
x-amz-sns-subscription-arn: arn:aws:sns:us-west-2:123456789012:MyTopic:c9135db0-26c4-47ec-8998-413945fb5a96
Content-Length: 773
Content-Type: text/plain; charset=UTF-8
Host: myhost.example.com
Connection: Keep-Alive
User-Agent: Amazon Simple Notification Service Agent

{
  "Type" : "Notification",
  "MessageId" : "22b80b92-fdea-4c2c-8f9d-bdfb0c7bf324",
  "TopicArn" : "arn:aws:sns:us-west-2:123456789012:MyTopic",
  "Subject" : "My First Message",
  "Message" : "Hello world!",
  "Timestamp" : "2012-05-02T00:54:06.655Z",
  "SignatureVersion" : "1",
  "Signature" : "EXAMPLEw6JRN...",
  "SigningCertURL" : "https://sns.us-west-2.amazonaws.com/SimpleNotificationService-f3ecfb7224c7233fe7bb5f59f96de52f.pem",
  "UnsubscribeURL" : "https://sns.us-west-2.amazonaws.com/?Action=Unsubscribe&SubscriptionArn=arn:aws:sns:us-west-2:123456789012:MyTopic:c9135db0-26c4-47ec-8998-413945fb5a96"
  }
```
SubscriptionConfirmation (https://docs.aws.amazon.com/sns/latest/dg/http-subscription-confirmation-json.html):
```
POST / HTTP/1.1
x-amz-sns-message-type: SubscriptionConfirmation
x-amz-sns-message-id: 165545c9-2a5c-472c-8df2-7ff2be2b3b1b
x-amz-sns-topic-arn: arn:aws:sns:us-west-2:123456789012:MyTopic
Content-Length: 1336
Content-Type: text/plain; charset=UTF-8
Host: myhost.example.com
Connection: Keep-Alive
User-Agent: Amazon Simple Notification Service Agent

{
  "Type" : "SubscriptionConfirmation",
  "MessageId" : "165545c9-2a5c-472c-8df2-7ff2be2b3b1b",
  "Token" : "2336412f37...",
  "TopicArn" : "arn:aws:sns:us-west-2:123456789012:MyTopic",
  "Message" : "You have chosen to subscribe to the topic arn:aws:sns:us-west-2:123456789012:MyTopic.\nTo confirm the subscription, visit the SubscribeURL included in this message.",
  "SubscribeURL" : "https://sns.us-west-2.amazonaws.com/?Action=ConfirmSubscription&TopicArn=arn:aws:sns:us-west-2:123456789012:MyTopic&Token=2336412f37...",
  "Timestamp" : "2012-04-26T20:45:04.751Z",
  "SignatureVersion" : "1",
  "Signature" : "EXAMPLEpH+DcEwjAPg8O9mY8dReBSwksfg2S7WKQcikcNKWLQjwu6A4VbeS0QHVCkhRS7fUQvi2egU3N858fiTDN6bkkOxYDVrY0Ad8L10Hs3zH81mtnPk5uvvolIC1CXGu43obcgFxeL3khZl8IKvO61GWB6jI9b5+gLPoBc1Q=",
  "SigningCertURL" : "https://sns.us-west-2.amazonaws.com/SimpleNotificationService-f3ecfb7224c7233fe7bb5f59f96de52f.pem"
}
```
UnsubscribeConfirmation (https://docs.aws.amazon.com/sns/latest/dg/http-unsubscribe-confirmation-json.html): the same envelope as above.
- Header differences: `x-amz-sns-message-type: UnsubscribeConfirmation`, `x-amz-sns-message-id: 47138184-6831-46b8-8f7c-afc488602d7d`, `Content-Length: 1399`, plus a subscription-arn header.
- Body values: `"Type" : "UnsubscribeConfirmation"`; `"Message" : "You have chosen to deactivate subscription arn:aws:sns:us-west-2:123456789012:MyTopic:2bcfbf39-05c3-41de-beaa-fcfcc21c8f55.\nTo cancel this operation and restore the subscription, visit the SubscribeURL included in this message."`; `"Timestamp" : "2012-04-26T20:06:41.581Z"`; `"Signature" : "EXAMPLEHXgJm..."`.

**KV-A4: the SES event records** ([V]; https://docs.aws.amazon.com/ses/latest/dg/event-publishing-retrieving-sns-examples.html). The page's line-number gutter is removed; nothing else is changed.

Bounce:
```json
{
  "eventType":"Bounce",
  "bounce":{
    "bounceType":"Permanent",
    "bounceSubType":"General",
    "bouncedRecipients":[
      {
        "emailAddress":"recipient@example.com",
        "action":"failed",
        "status":"5.1.1",
        "diagnosticCode":"smtp; 550 5.1.1 user unknown"
      }
    ],
    "timestamp":"2017-08-05T00:41:02.669Z",
    "feedbackId":"01000157c44f053b-61b59c11-9236-11e6-8f96-7be8aexample-000000",
    "reportingMTA":"dsn; mta.example.com"
  },
  "mail":{
    "timestamp":"2017-08-05T00:40:02.012Z",
    "source":"Sender Name <sender@example.com>",
    "sourceArn":"arn:aws:ses:us-east-1:123456789012:identity/sender@example.com",
    "sendingAccountId":"123456789012",
    "messageId":"EXAMPLE7c191be45-e9aedb9a-02f9-4d12-a87d-dd0099a07f8a-000000",
    "destination":[
      "recipient@example.com"
    ],
    "headersTruncated":false,
    "headers":[
      {
        "name":"From",
        "value":"Sender Name <sender@example.com>"
      },
      {
        "name":"To",
        "value":"recipient@example.com"
      },
      {
        "name":"Subject",
        "value":"Message sent from Amazon SES"
      },
      {
        "name":"MIME-Version",
        "value":"1.0"
      },
      {
        "name":"Content-Type",
        "value":"multipart/alternative; boundary=\"----=_Part_7307378_1629847660.1516840721503\""
      }
    ],
    "commonHeaders":{
      "from":[
        "Sender Name <sender@example.com>"
      ],
      "to":[
        "recipient@example.com"
      ],
      "messageId":"EXAMPLE7c191be45-e9aedb9a-02f9-4d12-a87d-dd0099a07f8a-000000",
      "subject":"Message sent from Amazon SES"
    },
    "tags":{
      "ses:configuration-set":[
        "ConfigSet"
      ],
      "ses:source-ip":[
        "192.0.2.0"
      ],
      "ses:from-domain":[
        "example.com"
      ],
      "ses:caller-identity":[
        "ses_user"
      ]
    }
  }
}
```
Complaint: the page's record has the same `mail` object shape.
- `"mail"."timestamp":"2017-08-05T00:40:01.123Z"`, and the Content-Type boundary is `"multipart/alternative; boundary=\"----=_Part_7298998_679725522.1516840859643\""`.
- The `complaint` object:
```json
  "complaint": {
    "complainedRecipients":[
      {
        "emailAddress":"recipient@example.com"
      }
    ],
    "timestamp":"2017-08-05T00:41:02.669Z",
    "feedbackId":"01000157c44f053b-61b59c11-9236-11e6-8f96-7be8aexample-000000",
    "userAgent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/60.0.3112.90 Safari/537.36",
    "complaintFeedbackType":"abuse",
    "arrivalDate":"2017-08-05T00:41:02.669Z"
  },
```
Delivery: `"eventType": "Delivery"`.
- The `mail` object: `"timestamp": "2016-10-19T23:20:52.240Z"`, `"source": "sender@example.com"`, the same messageId as above, and tags that add `"ses:outgoing-ip"`, `"myCustomTag1"` and `"myCustomTag2"`.
- The `delivery` object:
```json
  "delivery": {
    "timestamp": "2016-10-19T23:21:04.133Z",
    "processingTimeMillis": 11893,
    "recipients": [
      "recipient@example.com"
    ],
    "smtpResponse": "250 2.6.0 Message received",
    "remoteMtaIp": "123.456.789.012",
    "reportingMTA": "mta.example.com"
  }
```
- The feedback-notification form's `delivery` example (https://docs.aws.amazon.com/ses/latest/dg/notification-contents.html) [V]: `{"timestamp":"2014-05-28T22:41:01.184Z","processingTimeMillis":546,"recipients":["success@simulator.amazonses.com"],"smtpResponse":"250 ok:  Message 64111812 accepted","reportingMTA":"a8-70.smtp-out.amazonses.com","remoteMtaIp":"127.0.2.0"}`
- **FLAG:** `success@simulator.amazonses.com` is an email address outside the register. The repository scanner does flag it: `pii.non_fictional_pii` returned `['email']` for that line (command in Closure). Every other address in KV-A4 is `@example.com`, which is in the register.

**KV-A5: SendEmail request and response syntax**: the Request Syntax and Response Syntax blocks of the API_SendEmail page [V], as quoted in the SES table above.

**KV-A6: the ConfirmSubscription answer** ([V]; https://docs.aws.amazon.com/sns/latest/dg/SendMessageToHttp.prepare.html)
```
<ConfirmSubscriptionResponse xmlns="http://sns.amazonaws.com/doc/2010-03-31/">
   <ConfirmSubscriptionResult>
      <SubscriptionArn>arn:aws:sns:us-west-2:123456789012:MyTopic:2bcfbf39-05c3-41de-beaa-fcfcc21c8f55</SubscriptionArn>
   </ConfirmSubscriptionResult>
   <ResponseMetadata>
      <RequestId>075ecce8-8dac-11e1-bf80-f781d96e9307</RequestId>
   </ResponseMetadata>
</ConfirmSubscriptionResponse>
```

---

## 3 · RFC 3161/5816 timestamping and the two authorities

| what the adapter needs | the shape, quoted | URL | read on (UTC) |
|---|---|---|---|
| Request | `TimeStampReq ::= SEQUENCE { version INTEGER { v1(1) }, messageImprint MessageImprint, reqPolicy TSAPolicyId OPTIONAL, nonce INTEGER OPTIONAL, certReq BOOLEAN DEFAULT FALSE, extensions [0] IMPLICIT Extensions OPTIONAL }` · `MessageImprint ::= SEQUENCE { hashAlgorithm AlgorithmIdentifier, hashedMessage OCTET STRING }` · "The messageImprint field SHOULD contain the hash of the datum to be time-stamped." [Q] | https://www.rfc-editor.org/rfc/rfc3161.txt | 2026-09-30 W |
| Nonce | "The nonce, if included, allows the client to verify the timeliness of the response when no local clock is available. The nonce is a large random number with a high probability that the client generates it only once (e.g., a 64 bit integer). In such a case the same nonce value MUST be included in the response, otherwise the response shall be rejected." [Q] | same | 2026-09-30 W |
| certReq (as RFC 5816 updates it) | "If the certReq field is present and set to true, the TSA's public key certificate that is referenced by the ESSCertID field inside a SigningCertificate attribute or by the ESSCertIDv2 field inside a SigningCertificateV2 attribute in the response MUST be provided by the TSA in the certificates field from the SignedData structure in that response. That field may also contain other certificates." [Q] | https://www.rfc-editor.org/rfc/rfc5816.html | 2026-09-30 W |
| Response and status | `TimeStampResp ::= SEQUENCE { status PKIStatusInfo, timeStampToken TimeStampToken OPTIONAL }` · `PKIStatusInfo ::= SEQUENCE { status PKIStatus, statusString PKIFreeText OPTIONAL, failInfo PKIFailureInfo OPTIONAL }` · PKIStatus: granted (0), grantedWithMods (1), rejection (2), waiting (3), revocationWarning (4), revocationNotification (5) · "When the status contains the value zero or one, a TimeStampToken MUST be present. When status contains a value other than zero or one, a TimeStampToken MUST NOT be present." [Q] | https://www.rfc-editor.org/rfc/rfc3161.txt | 2026-09-30 W |
| Failure bits | PKIFailureInfo: badAlg (0), badRequest (2), badDataFormat (5), timeNotAvailable (14), unacceptedPolicy (15), unacceptedExtension (16), addInfoNotAvailable (17), systemFailure (25) [Q]. Errata 844 (Held) and 2932 (Verified) fix only punctuation and comments in these ASN.1 blocks [Q]. | same · https://errata.rfc-editor.org/rfc3161 | 2026-09-30 W |
| The token | "TimeStampToken ::= ContentInfo -- contentType is id-signedData ([CMS]) -- content is SignedData ([CMS])" · `id-ct-TSTInfo OBJECT IDENTIFIER ::= { iso(1) member-body(2) us(840) rsadsi(113549) pkcs(1) pkcs-9(9) smime(16) ct(1) 4}` · "The eContent SHALL be the DER-encoded value of TSTInfo." [Q] | https://www.rfc-editor.org/rfc/rfc3161.txt | 2026-09-30 W |
| TSTInfo | `TSTInfo ::= SEQUENCE { version INTEGER { v1(1) }, policy TSAPolicyId, messageImprint MessageImprint, -- MUST have the same value as the similar field in TimeStampReq  serialNumber INTEGER, -- Time-Stamping users MUST be ready to accommodate integers up to 160 bits.  genTime GeneralizedTime, accuracy Accuracy OPTIONAL, ordering BOOLEAN DEFAULT FALSE, nonce INTEGER OPTIONAL, -- MUST be present if the similar field was present in TimeStampReq. In that case it MUST have the same value.  tsa [0] GeneralName OPTIONAL, extensions [1] IMPLICIT Extensions OPTIONAL }` · `Accuracy ::= SEQUENCE { seconds INTEGER OPTIONAL, millis [0] INTEGER (1..999) OPTIONAL, micros [1] INTEGER (1..999) OPTIONAL }` [Q] | same | 2026-09-30 W |
| What the client must check | "Upon receiving the response … the requesting entity SHALL verify the status error returned in the response and if no error is present it SHALL verify the various fields contained in the TimeStampToken and the validity of the digital signature of the TimeStampToken. In particular, it SHALL verify that what was time-stamped corresponds to what was requested to be time-stamped. The requester SHALL verify that the TimeStampToken contains the correct certificate identifier of the TSA, the correct data imprint and the correct hash algorithm OID. It SHALL then verify the timeliness of the response by verifying either the time included in the response against a local trusted time reference, if one is available, or the value of the nonce … included in the response against the value included in the request. … If any of the verifications above fails, the TimeStampToken SHALL be rejected." [Q] | same | 2026-09-30 W |
| ESS: the RFC 3161 rule | "The time-stamp token MUST NOT contain any signatures other than the signature of the TSA. The certificate identifier (ESSCertID) of the TSA certificate MUST be included as a signerInfo attribute inside a SigningCertificate attribute." [Q2] | https://www.rfc-editor.org/rfc/rfc3161.html (and .txt) | 2026-09-30 W |
| ESS: RFC 5816's replacement (§2.2.1 NEW) | "The time-stamp token MUST NOT contain any signatures other than the signature of the TSA. The certificate identifier (either ESSCertID or ESSCertIDv2) of the TSA certificate MUST be included as a signerInfo attribute inside a SigningCertificate attribute." · "Note: As mentioned in RFC 5035, the SigningCertificateV2 attribute MUST be used if any algorithm other than SHA-1 is used and SHOULD NOT be used for SHA-1." · "Note: For backwards compatibility, in line with RFC 5035, both ESSCertID and ESSCertIDv2 MAY be present. Systems MAY ignore ESSCertIDv2 if RFC 5035 has not been implemented." [Q2]. RFC 5816 errata: "No matching errata found". | https://www.rfc-editor.org/rfc/rfc5816.html (and .txt) · https://errata.rfc-editor.org/rfc5816 | 2026-09-30 W |
| ESS: RFC 5816's replacement (§2.2.2 NEW) | "… the actual identification of the entity that signed the response will always occur through the use of the certificate identifier (ESSCertID inside a SigningCertificate attribute or ESSCertIDv2 inside a SigningCertificateV2 attribute) that is part of the signerInfo (see Section 5 of [ESS] and Section 3 of [ESSV2])." [Q] | https://www.rfc-editor.org/rfc/rfc5816.html | 2026-09-30 W |
| ESSCertIDv2 (RFC 5035) | `SigningCertificateV2 ::= SEQUENCE { certs SEQUENCE OF ESSCertIDv2, policies SEQUENCE OF PolicyInformation OPTIONAL }` · `ESSCertIDv2 ::= SEQUENCE { hashAlgorithm AlgorithmIdentifier DEFAULT {algorithm id-sha256}, certHash Hash, issuerSerial IssuerSerial OPTIONAL }` · `id-aa-signingCertificateV2 … smime(16) id-aa(2) 47` · "The first certificate identified in the sequence of certificate identifiers MUST be the certificate used to verify the signature." · "certHash is computed over the entire DER-encoded certificate (including the signature)" · "If the hash of the certificate does not match the certificate used to verify the signature, the signature MUST be considered invalid." [Q] | https://www.rfc-editor.org/rfc/rfc5035.txt | 2026-09-30 W |
| ESSCertID (RFC 2634 §5.4) | **NOT ESTABLISHED.** Both reads truncated before §5.4. | https://www.rfc-editor.org/rfc/rfc2634.txt · https://datatracker.ietf.org/doc/html/rfc2634 | 2026-09-30 W |
| CMS signed attributes (RFC 5652) | SignedData, EncapsulatedContentInfo and SignerInfo ASN.1 (as returned) · signedAttrs: "If the field is present, it MUST contain, at a minimum, the following two attributes: A content-type attribute … A message-digest attribute, having as its value the message digest of the content." (the fetch model condensed this with an ellipsis) · "The DER encoding of the EXPLICIT SET OF tag, rather than of the IMPLICIT [0] tag, MUST be included in the message digest calculation along with the length and content octets of the SignedAttributes value." [Q] | https://www.rfc-editor.org/rfc/rfc5652.txt | 2026-09-30 W |
| HTTP binding | "Content-Type: application/timestamp-query" (the request) and "Content-Type: application/timestamp-reply" (the response) [Q2] · the same §3.4 also says "Upon receiving a valid request, the server MUST respond with either a valid response with content type application/timestamp-response or with an HTTP error." [Q2] · Erratum **1879**, Verified, Technical: Original "content type application/timestamp-response", Corrected "content type application/timestamp-reply". The fetch reported its section as "3.6", although the sentence sits in §3.4 per both RFC reads. [Q] | https://www.rfc-editor.org/rfc/rfc3161.html · https://errata.rfc-editor.org/rfc3161 | 2026-09-30 W |
| DigiCert endpoint | "http://timestamp.digicert.com" [Q2] · "The RFC 3161 timestamping URL for DigiCert is: http://timestamp.digicert.com" · "The timestamp URL is case sensitive. Lower-case characters should be used." · "The IP address of the timestamp service is **216.168.244.9** using port **80**." · "The URL http://timestamp.digicert.com is not accessible via a browser." [Q] | https://knowledge.digicert.com/general-information/rfc3161-compliant-time-stamp-authority-server · https://knowledge.digicert.com/solution/troubleshooting-timestamping-problems | 2026-09-30 W |
| DigiCert limits and terms | **NOT ON PAGE** on both pages above. No usage limit, rate limit or terms of use is documented. | (both above) | 2026-09-30 W |
| DigiCert chain | "The chain can be downloaded as follows:" DigiCertSHA512RSA4096TimestampResponder20261.cer · DigiCertSHA256RSA4096TimestampResponder20261.cer · DigiCertSHA384RSA4096TimestampResponder20261.cer · DigiCertTrustedG4TimeStampingRSA4096SHA2562025CA1.pem · DigiCertTrustedRootG4.cer [Q2] · "**Note:** On September 3, 2026, DigiCert replaced three timestamping certificates." · "TSA certificates are updated at least every 15 months, per industry requirements" · "Last Modified: 09/19/2026" [Q] | https://knowledge.digicert.com/general-information/rfc3161-compliant-time-stamp-authority-server | 2026-09-30 W |
| DigiCert root, published fields | "DigiCert Trusted Root G4": Valid until "15/Jan/2038" · Serial # "05:9B:1B:57:9E:8E:21:32:E2:39:07:BD:A7:77:75:5C" · SHA1 Fingerprint "DD:FB:16:CD:49:31:C9:73:A2:03:7D:3F:C8:3A:4D:7D:77:5D:05:E4" · SHA256 Fingerprint "55:2F:7B:DC:F1:A7:AF:9E:6C:E6:72:01:7F:4F:12:AB:F7:72:40:C7:8E:76:1A:C2:03:D1:D9:D2:0A:C8:99:88" [Q2]. Two reads agree; not computed, because no certificate was downloaded. | https://knowledge.digicert.com/general-information/digicert-trusted-root-authority-certificates | 2026-09-30 W |
| Sectigo endpoint | "http://timestamp.sectigo.com" · "http://timestamp.sectigo.com?td=sha256" · "http://timestamp.sectigo.com/qualified" (the eIDAS service) [Q]. An https form is not documented on the pages read. | https://www.sectigo.com/resource-library/time-stamping-server · https://www.sectigo.com/knowledge-base/detail/Time-Stamp-Server-Stamping-Protocols-for-Digital-Signatures-Code-Signing | 2026-09-30 W |
| Sectigo usage guidance | "If you are timestamping several items with a script, please add a delay of 15 seconds or more between each one so that you're not hammering our servers." (resource-library page, dated "October 3, 2018") · "If you are signing several pieces of software with a script, please add a delay of 15 seconds or more between signings so that you're not hammering our servers." (KB page, "Updated on February 9, 2021") [Q] | same two | 2026-09-30 W |
| Sectigo algorithms | "Our timestamping server automatically selects the appropriate signature algorithm (RSA/SHA-256, RSA/SHA-384, or RSA/SHA-512) with which to sign each timestamp, based on the hash algorithm you specify" · "Effective from May 31, 2020 our Timestamp Servers no longer signs with RSA/SHA-1 signature algorithm." [Q] | same two | 2026-09-30 W |
| Sectigo timestamp roots | **NOT ESTABLISHED.** Five Sectigo pages read, none names a time-stamping root or intermediate: the new-hierarchy KB, the root/intermediate files page, the Public Intermediates and Roots FAQ, the Time_Stamping FAQ list, and the support.sectigo Time_Stamping KB list. | (see Not established) | 2026-09-30 W |

### Known-answer vectors (timestamping)
- **None is published on the pages read.** The RFC text I received carries no example DER request, response or token.
- The one provider-published check value is DigiCert's root fingerprint set above ([Q2]). It can check the content of a pin file offline. It is not a protocol vector.

---

## 4 · The mind's provider: Fireworks

`router.py:66-68` names it (`"fireworks": ProviderSpec("api.fireworks.ai", 443, "/inference/v1/chat/completions", "openai_compat", "FIREWORKS_API_KEY")`), and 0105:172-176 names the route (`accounts/fireworks/routers/kimi-k3-us`). I read only as far as MD-1's fake needs.

| what the adapter needs | the shape, quoted | URL | read on (UTC) |
|---|---|---|---|
| Endpoint | "POST https://api.fireworks.ai/inference/v1/chat/completions" [Q] | https://docs.fireworks.ai/api-reference/post-chatcompletions | 2026-09-30 W |
| Authentication | "Bearer authentication using your Fireworks API key. Format: Bearer <API_KEY>" [Q] | same | 2026-09-30 W |
| Parameters MD-1 asserts | max_completion_tokens: "Alias for max_tokens. Cannot be specified together with max_tokens." · stream: "Whether to stream back partial progress. If set, tokens will be sent as data-only server-sent events as they become available, with the stream terminated by a `data: [DONE]` message." · reasoning_effort: "Controls reasoning behavior for supported models. When enabled, the model's reasoning appears in the `reasoning_content` field of the response, separate from the final answer in `content`." with "`'low'`, `'medium'`, `'high'`, `'xhigh'`, or `'max'` to enable reasoning with varying effort levels; `'none'` to disable reasoning." [Q] | same | 2026-09-30 W |
| Response | id "A unique identifier of the response" · object "The object type, which is always "chat.completion"" · choices[].finish_reason `"stop"`, `"length"`, `"function_call"`, `"tool_calls"` · usage.prompt_tokens "The number of tokens in the prompt" · usage.completion_tokens "The number of tokens in the generated completion" · usage.total_tokens [Q] · streamed chunks have object `"chat.completion.chunk"` with `delta` (as the fetch model described it) | same | 2026-09-30 W |
| Usage in a stream | stream_options: "Fireworks includes a final SSE chunk carrying usage totals by default; set ``include_usage=false`` to opt out." [Q] | same | 2026-09-30 W |
| Error vocabulary | 400 Bad Request "Invalid input or malformed request." · 401 Unauthorized "Invalid API key or insufficient permissions." · 402 Payment Required · 403 Forbidden · 404 Not Found · 405 · 408 Request Timeout · 412 Precondition Failed · 413 Payload Too Large · 429 Too Many Requests "Rate limited (serverless) or deployment capacity exceeded (dedicated/on-demand)." · 500 Internal Server Error · 502 Bad Gateway · 503 Service Unavailable · 504 Gateway Timeout · 520 Unknown Error [Q]. The API reference itself lists only 200 and 422 ("Validation Error"). | https://docs.fireworks.ai/guides/inference-error-codes | 2026-09-30 W |
| Error body JSON, mid-stream errors, a streamed chunk example | **NOT ON PAGE** (all three). | (both above) | 2026-09-30 W |

### Known-answer vectors (the mind)
- **None is published.** The repository already carries its own documented-frames fake: PLAN:160 marks the stream shape FOUND at `client.py:387-487` and `test_openai_adapter.py:318-415`. I did not re-read those.

---

## Where the plan's (gk) reading differs from the documentation

PLAN = the plan file named in Basis. The line numbers are that file's.

**Twilio**
1. **PLAN:207-210, request (gk).** Confirmed: POST `/2010-04-01/Accounts/{AccountSid}/Messages.json`, HTTP Basic with Account SID and Auth Token, form-encoded `To`/`From`/`Body`. Twilio's page leads with API-key SID and secret as the Basic pair; the SID and token pair is its alternative.
2. **PLAN:211, the ref is "a non-empty printable string of at most 64 characters".** Twilio documents `sid` as `^(SM|MM)[0-9a-fA-F]{32}$`, 34 characters ([Q]). The plan's check is looser than the documented shape. 201 on create is documented.
3. **PLAN:212, "No idempotency key".** Not contradicted. No key is documented on the three pages checked, but that absence is NOT ESTABLISHED as a fact about the API.
4. **PLAN:180 and :217, a 4xx including 429 is a refusal, and a retry on 429 is not built.** Twilio: "Requests that receive 429 responses aren't processed and are safe to retry after backing off." So `failed` is truthful for a 429, and a retry would be safe by Twilio's own word.
5. **PLAN:181 and D-3 :558, a 5xx is ambiguous.** Twilio's 500/503 texts do not say whether a message was created. SES documents exactly the hazard D-3 guards against: a timeout or server error "after the email has already been accepted for delivery … a second email with a different message ID may be sent". That supports D-3's first option.
6. **PLAN:221, `twilio_signature` (gk).** Confirmed in substance, and reproduced (KV-T1). The documentation adds three things the (gk) line lacks:
   - the sort is "Unix-style case-sensitive";
   - the query string stays in the URL unsorted;
   - "this MUST include all received parameters".
   
   Repeated keys are not addressed (NOT ESTABLISHED), which matters to `parse_qsl` at PLAN:225.
7. **PLAN:229, answer `200 text/xml` TwiML.** Consistent with the documented MIME table and examples. The docs also name `text/plain` (sent back as a message), which the plan does not use.
8. **PLAN:223-229, route timing.** Twilio's webhook defaults are a read timeout of 15000 ms and a total timeout of 15000 ms ([Q], from the connection-overrides page). The plan's route runs `sms_inbound` synchronously and states no bound, so it must answer inside about 15 s or Twilio records 11200 and uses the fallback URL if one is set.
9. **PLAN:473 (W1), the fake answers 400 with code 21211.** The 21211 page states no HTTP status. The documented error example is a 400 with code 21201 and fields `status/message/code/more_info`. The fake is plausible but not documented for 21211.
10. **PLAN:484 (W2), fixture `+15550151`.** Twilio's documented format for `From`/`To` is E.164: "a `+` followed by the country code and the subscriber number including the area code". A realistic fake input is E.164-shaped; see G-1 for why that matters to the scanner.
11. **PLAN §9 :672, "Twilio's 1,600-character body limit".** Now established: "Can be up to 1,600 characters in length".

**SES**

12. **PLAN:239-241, SES (gk).** Confirmed verbatim:
    - path `/v2/email/outbound-emails`;
    - JSON body `FromEmailAddress`, `Destination.ToAddresses`, `Content.Simple.Subject{Data,Charset}`, `Content.Simple.Body.Text{Data,Charset}`;
    - host `email.{region}.amazonaws.com`;
    - `200` with `MessageId`.
    
    **Two points are NOT ESTABLISHED:**
    - The SigV4 service name `ses` for the v2 API. AWS names `ses` only in the SMTP-password derivation.
    - Where the error name arrives on the wire. The plan's AWS token `[A-Za-z]{1,64}` (PLAN:180) therefore has no documented source for where it is read.
13. **PLAN:237-238 and F-2, ruling 97 in code.** The sandbox itself enforces only these:
    - verified recipients or the mailbox simulator;
    - 200 per 24 h and 1 per second;
    - one status per Region.
    
    "One message per run" is the adapter's own rule, not the sandbox's. The sandbox's own refusal text names identities ("The following identities failed the check in region …"). That confirms PLAN:180's rule never to seal the provider's text.

**SNS**

14. **PLAN:248, "SNS posts text/plain (gk)".** Confirmed as the default `text/plain; charset=UTF-8`. A delivery policy's `headerContentType` can make it `application/json`, so the route should not key on Content-Type.
15. **PLAN:252 and D-5 :560, SignatureVersion "2" (gk).** Confirmed as SHA256withRSA. "Amazon SNS topics default to `SignatureVersion` **1**", so the activation step (`set-topic-attributes … SignatureVersion … 2`) is required, as the plan says.
16. **PLAN:253-254, SigningCertURL host exactly `sns.{region}.amazonaws.com` with a `.pem` path.**
    - The documentation asks for less on the URL: "from a trusted AWS domain … Reject any URLs outside AWS domains". The documented example URL fits the plan's stricter rule.
    - It asks for more on the certificate: "Check that the certificate is issued by Amazon SNS." and "Confirm that the certificate's chain of trust is valid." The plan's check (PLAN:255, `openssl dgst -verify` on the fetched certificate's key) does neither; it relies on HTTPS to the allowlisted host.
17. **PLAN:255, "the canonical string built in the documented field order (gk; R-0)".** Now established:
    - byte-sorted `Key\nValue\n` pairs, ending in exactly one trailing newline;
    - `Subject` only when present (Notification);
    - `SubscribeURL` and `Token` included for the two confirmation types;
    - JSON escapes turned back into control characters.
    
    **Two documentation conflicts a maker could copy:**
    - (a) The Signature descriptions on the SubscriptionConfirmation and UnsubscribeConfirmation format pages list "`Message`, `MessageId`, `Type`, `Timestamp`, and `TopicArn`", without SubscribeURL or Token. The verification procedure includes both.
    - (b) The verification page's own script has `FIELDS=("Message" "MessageId" "Subject" "Timestamp" "TopicArn" "Type")` unconditionally. Its prose says Subject is included "only if present", and `jq -r` prints `null` for an absent key.
18. **PLAN:249, "Any refusal → 403", together with PLAN:254 and F-9's 5 s and 20 s bounds.**
    - SNS: "all 5XX errors and 429 … as retryable … All other errors are considered as permanent failures and retries will not be attempted". So a 403 is final: a genuine event refused for a transient reason, such as a stalled certificate fetch, is lost, not retried.
    - SNS also counts a delivery failed after "about 15 seconds". A certificate fetch bounded at `total_seconds` 20 inside the handler can outlast SNS's own timeout.
19. **PLAN:257, the word mapping.** The field names are confirmed: `eventType`/`notificationType`, `mail.messageId`, and `bounce.bounceType` ∈ {Undetermined, Permanent, Transient}. The values are capitalised (`Bounce`, `Complaint`, `Delivery`). If event publishing is set up, other types can arrive (`Send`, `Reject`, `Open`, `Click`, `Rendering Failure`, `DeliveryDelay`, `Subscription`). Under the plan those reach the 422 for unknown words, which SNS treats as permanent (no retry). Which types are published depends on configuration (NOT ESTABLISHED).
20. **PLAN:546 (W10) and D-7 :562-563, three known-answer vectors from R-0.**
    - Twilio: a vector exists and reproduces.
    - SigV4: one exists and reproduces, but it is a Glacier PUT, not an SES POST with JSON.
    - SNS: **none exists on the pages read.** D-7's fallback is the only independent route for SNS: a different author, the provider's own library, a scratch environment.
    - D-7's premise that "a doc vector carrying a phone-shaped token outside `555-01xx` would be refused by the person-data scanner" is **false as measured** for the Twilio vectors (G-1).

**Timestamping**

21. **PLAN:119 and `packages/spine/proof/tsa.py:43`, Sectigo `https://timestamp.sectigo.com`.** Sectigo's pages document `http://timestamp.sectigo.com` only. The DigiCert `http://` at `tsa.py:42` matches DigiCert's page. The comment at `tsa.py:38-41`, "effectively HTTP-only", is not stated by DigiCert; DigiCert says "not accessible via a browser".
22. **PLAN:271-275 and F-4, a ceiling of 100 requests a day.**
    - DigiCert documents no limit.
    - Sectigo asks for "a delay of 15 seconds or more between each one". The ceiling does not encode that spacing, and PF-1 posts back to back on failover and once per checkpoint.
23. **PLAN:290-295, the "ESS-id wrinkle".** What a door can judge it against:
    - RFC 5816: SigningCertificateV2 "MUST be used if any algorithm other than SHA-1 is used"; both may be present; "Systems MAY ignore ESSCertIDv2 if RFC 5035 has not been implemented".
    - RFC 5035: the first ESSCertIDv2 "MUST be the certificate used to verify the signature", and a hash mismatch makes "the signature … invalid".
    - Sectigo: it signs with SHA-256, 384 or 512, never SHA-1 since 2020-05-31.
    
    The door's test is which attribute Sectigo's token carries, and whether its first certHash matches the signer certificate the token embeds. I did not open the tokens; that was not in this brief.
24. **PLAN:605-606 (F-6), the chain names.** DigiCert's page lists `DigiCertTrustedG4TimeStampingRSA4096SHA2562025CA1.pem` and `DigiCertTrustedRootG4.cer` as the chain, consistent with the plan's measured names. DigiCert "replaced three timestamping certificates" (the responders) on 2026-09-03. Sectigo's names are NOT ESTABLISHED from Sectigo's pages.

**The mind**

25. **PLAN:529-531 (W5).** The path `/inference/v1/chat/completions`, the Bearer header, `reasoning_effort: "medium"` (an allowed value) and `max_completion_tokens` are all confirmed. The "429 with an error envelope" has no documented body shape, so the fake's envelope is not grounded in the provider's documentation.

**Found beyond the brief**

- **G-1: the repository's phone pattern cannot see E.164 numbers.**
  - Measured by importing `packages/spine/pii.py` by path from the scratch worktree at aec4670b. `PHONE.findall` returned `[]`, `non_fictional_pii` returned `[]`, and `addresses_a_person` returned `False` for all seven E.164 strings tried: `+14158675310`, `+18005551212`, `+15017250604`, `+15557122661`, `+15558675310`, `To=+14158675310` and `+442079460958`.
  - The same pattern matches `+1-415-867-5310`, `415-867-5310`, `4158675310`, `(415) 867-5310` and `+44 20 7946 0958`.
  - The cause, at `pii.py:55-67`:
    - every separated branch needs `[ .-]` between groups;
    - the bare branch needs `[2-9]\d{9}` with no hex digit before it, and the `1` of `+1` blocks that;
    - the `+CC` branch needs spaces.
  - The same patterns feed both the static scan (`test_fictional_register.py:882-896`) and the runtime prompt guard (`pii.py:9-16,155-179`). The non-vacuity forms at `test_fictional_register.py:907-909` include no unseparated E.164 form.
  - Twilio's documented number format is E.164 (the 21211 page), so every Twilio `From`/`To` value an adapter or fake handles has exactly this shape.
  - `git grep -i -e "E\.164" -e e164`, with the walls excluded, finds it only in door reports that scanned by hand (for example `evidence/doors/records-4-2026-09-24/DOOR-4484.md:102`) and in `exchange/blind-investigation-2026-09-01/FABLE-RECORD.md:736,739`. Nothing in `pii.py` or its test.
  - Severity and cure are the orchestrator's to set. I built nothing.
- **G-2: canon's SMS row and the code comment on it disagree, and Twilio's own words bear on it.**
  - `ARCHITECTURE.md:843` puts "provider API accept" in the SMS *dispatched* column and "carrier DLR `delivered` (carrier-asserted …)" in *gateway-accepted*.
  - `packages/spine/notify/send.py:137-140` says "SMS — "provider API accept" IS the gateway-accepted cell", and `send.py:153` maps an SMS accept to `gateway_accepted`. Migration 0070:16 adds `carrier_delivered` as "the DLR's hand-off fact". PLAN:367 carries the code's reading: "`gateway_accepted` means Twilio took it".
  - Twilio's words: a 201 create returns status `queued`, "The API request to send an outbound message was successful and the message is queued"; `delivered` means "Twilio has received confirmation of outbound message delivery from the upstream carrier".
  - I did not adjudicate this. My only check of the record was `git grep -n -i "carrier_delivered" -- db/migrations DECISIONS.md` (hits only in migrations) and `git grep -n -i "provider API accept"` (two hits: ARCHITECTURE.md:843 and send.py:137). Per THE_HANDOFF §3.6, the adjudication record should be checked before anyone calls this a finding.

## Not established

- **Twilio**
  - The default HTTP method of the inbound-message webhook (not stated on the webhook-request page).
  - Whether `From` is required unless `MessagingServiceSid` is given.
  - Whether the Messages create has any idempotency mechanism (absence not proven; three pages silent).
  - The HTTP status of error 21211.
  - Whether a 500 or 503 from the create means a message may exist.
  - REST request-timeout guidance.
  - How repeated form keys enter the signature.
  - Whether the port is part of the signed URL.
  - Whether the connection-override defaults (15 s; retry `ct` ×1) bind Messaging webhooks.
  - Which carriers or regions return no DLR (so a message stays `sent`).
  - Whether callbacks can repeat.
- **AWS**
  - The SigV4 signing name for the SES v2 API.
  - Any AWS-published SigV4 known-answer vector for a POST with a JSON body and a signed content-type.
  - The Glacier streaming vector (documented `b092397…`; recomputed `e8ba379…`).
  - SES v2's error wire representation.
  - SES Subject length and newline rules (PLAN §9 :671).
  - SNS maximum message size (PLAN:248's 256 KiB).
  - Any provider-published SNS signature known-answer vector.
  - How often the SNS signing certificate rotates.
  - Which SES event types a given configuration set publishes.
- **RFC**
  - RFC 2634 §5.4 (ESSCertID ASN.1): truncated twice.
  - Any example RFC 3161 token in the RFC.
  - The section label of erratum 1879 ("3.6" as returned, against §3.4 where the text sits).
- **DigiCert**
  - Any usage limit or terms for `timestamp.digicert.com`.
  - Whether HTTPS is supported.
  - The intermediate's fingerprint (only file names are listed).
- **Sectigo**
  - The time-stamping root and intermediate names, and where Sectigo publishes them. Pages read without them:
    - `https://www.sectigo.com/knowledge-base/detail/Sectigo-new-Public-Roots-and-Issuing-CAs-Hierarchy`
    - `https://www.sectigo.com/resource-library/sectigo-root-intermediate-certificate-files`
    - `https://www.sectigo.com/faqs/detail/Sectigo-Public-Intermediates-and-Roots`
    - `https://www.sectigo.com/faqs/product/Time_Stamping`
    - `https://support.sectigo.com/Com_KnowledgeProductPageFaq?c=Time_Stamping`
  - An https endpoint.
  - Any limit beyond the 15-second spacing.
  - Sectigo's PDFs were not opened, because they are downloads.
- **Fireworks**
  - The error body JSON.
  - A streamed-chunk example.
  - Mid-stream error behaviour.
  - Documentation of the `accounts/fireworks/routers/…` model-id form.

## Closure

**Worktree**
- `<S>/4744/wt`, detached at `aec4670ba83f7613a85f83a33628e2034ffa5c3e`.
- `git status --porcelain --ignored` printed nothing before removal.
- Removed with `git -C "/Users/deepankerseth/.codex/worktrees/platform-landing/Libration AI Platform" worktree remove <S>/4744/wt` (no `--force`), which completed with no output.
- `git … worktree list --porcelain | grep -c "scratchpad/4744"` → `0`.

**Offline computations.** Standard library only, `python3 -B` (no bytecode written), no network:
- HMAC-SHA1 for KV-T1;
- the SigV4 chain for KV-A1 (and the failed streaming example);
- `pii.PHONE` / `non_fictional_pii` / `addresses_a_person` over the vector strings. The first scan used the scratch worktree's `pii.py`. The second scan, after removal, used the session worktree's `pii.py`, which `git diff --stat aec4670b -- packages/spine/pii.py` showed identical (empty output, rc 0).

**Written, only under `<S>/4744/`:** `vectors/scan.py` and `vectors/aws-blocks.txt`, the scan inputs. No report file.

**Not done:** no container, no database, no test run, no `gh`, no push, no stash, no commit, no `cd`, no provider API call, no timestamp-endpoint contact, no account, no credential, no form, no download. The harness refused nothing.

**Slips, disclosed**
- I read THE_HANDOFF.md §8, and listed its headings, from the session worktree `…/libration-platform-continuation-2d201c`, not from the scratch worktree.
- The second `pii` scan also read that worktree's `pii.py`, which is byte-identical to aec4670b's as shown above.
- One guessed documentation URL (`…/sig-v4-header-based-auth.md`) returned 404.
- None of the three touched any walled path.

**Walls:** no walled path opened; every `git grep` excluded `sheets`, `exchange/founder-lane`, `exchange/sealed-lane`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`; `~/Work/Libration Docs` was not opened.

**Fictional data:** every flagged token above is quoted from a provider page and marked. None is marked with the landed-copy middle dot; that is left to the hand.
