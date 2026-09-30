*Saved by the orchestrator from door 4743 (the plan door on the four adapters)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4743 — PLAN DOOR on investigator 4730's plan for the four real-provider adapters built to their seams (rulings 138, 139, 143)

## Basis

**Who I am.** I am DOOR 4743, a plan door, running as Claude Opus 5.5 at the extra-high effort my definition sets. The founder asked for high effort; I ran as defined. I spawned no agents.

**Independence.** I made none of what I judge. I did not write the plan, any witness or any build, and I hold no other role on these units.

**What is judged.** `exchange/session-prepared-2026-09-25/investigations/adapters-to-seams-PLAN-INV-4730/PLAN.md` in C. C was read-only at `822cd0bb`. The file is 694 lines: a one-line save header from the orchestrator, then the plan.

**Tips.**
- `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`. I read it in my own detached worktree `<S>/4743/wt`, made from W2's object store and removed at the end.
- `claude/r17-integration` = `8255e63d`. I read it only through `git -C W2 show`, for three anchors.

**Read whole:**
- both of my briefs;
- the plan;
- the investigator's brief and `STANDING-PLAN-BRIEF-r17.md`;
- `exchange/RULINGS_2026-09-30.md` (rulings 122–149 and the three corrections);
- ruling 97 (`RULINGS_2026-09-24.md:1352-1375`) and ruling 111 (`RULINGS_2026-09-25.md:42-43`);
- THE_HANDOFF §2, §3 and §8 (including §8.8's index);
- `exchange/TESTING_DOCTRINE.md`;
- STANDING_AUTHORITY rules 28 and 34–38;
- `notify/sms.py`, `notify/email.py`, `notify/provider.py`, `store/anchor.py`, `proof/tsa.py`, `understand/router.py` and `tests/__init__.py`.

**Read in the cited ranges only:**
- product code: `send.py`, `worker.py`, `api/app.py`, `client.py`, `proof/verify.py`, the published verifier, `window.py`, `restore_reach.py`;
- migrations 0075, 0089, 0105 and 0116, and `db/apply_harness.py`;
- tests: `test_migrations`, `test_access_matrix`, `test_capability_ledger`, `test_suite_integrity`, `test_journey_1/3/4`, `test_living_loop`, `test_worker_seams`, `test_process_export`, `test_beat_watch`, `test_model_routing`, `test_fictional_register` (header);
- records: `CHECKER_CHANGES.md` (heading list, entries 6–7), `CAPABILITY_LEDGER.md` (rules and the rows moved), `ACTIVATION_SHEET.md`, `REHEARSAL.md` §0, `infra/secrets.tf`;
- C: the program's PF-1/PF-2/adapter entries and Part A items 7–10, and IF-2's `PLAN-V3.md` (§1.5 and `:398`).

**Not read:** THE_HANDOFF §4.7, the records-door checklist. It does not apply to a plan door.

**What I ran.** Everything was offline: no network, no `gh`, no container, no database, no test module. Every probe lives under `<S>/4743/probe/` and was run with `python3 -B`, so no bytecode was written.
- An in-memory FastAPI replica of the plan's AD-2 guard.
- An in-memory route census using journey 1's own helpers.
- The shard runner's own `discover()`/`partition()`, imported by path; `main()` was never run.
- `urlsplit` on host-rule tricks.
- `hmac.compare_digest` and `parse_qsl` edge cases.
- `openssl ts -verify` on the two captured public tokens in `evals/records/tsa/` against candidate public roots, extracted by subject from `/opt/homebrew/etc/openssl@3/cert.pem` (OpenSSL 3.6.3).
- A presence check (never values) of provider-key and proxy variables in my shell.

**Clock** (`date`, machine clock, IST): start `Wed Sep 30 17:49:48 IST 2026`; closure `Wed Sep 30 18:16:28 IST 2026`.

## Findings

### P. The standing plan-door charge: the plan against the bytes

**Citations.** I re-checked roughly seventy of the plan's `path:line` citations and quoted behaviours at `aec4670b`. Every one holds, with one trivial drift: `test_send_worker.py` "Dies:334" is the `raise` line; the class is at `:330`.

**Counts, reproduced exactly:**
- `git grep -n 'def send(self' -- packages/spine/tests` → `defs: 29 files: 18`.
- Declared wires → `23 wire = "fake"` and `1 wire = "governed_handoff_fake"`.

**Predicted first reds.** Every symbol the plan says is absent is absent. `TwilioSms`, `SesEmail`, `production_signer`, `post_bounded`, `twilio_signature`, `sns_verified`, `tsa_requests`, `SPINE_SMS_WIRE`, `SPINE_TSA_SIGNER`, `webhooks/sms/twilio` and the rest each count 0 under `packages db tools evals`. So the ImportError reds of U1, U4 and U5 are true of the tree. The staged units' reds are not named (A11).

**Design completeness.** Two defects block:
- The guard line contradicts the reuse it sits in (B1).
- A bound instrument the new routes meet is missed (B2).

Further gaps are advisories A1–A18.

**Forks.** The forks are correctly the founder's (F-1…F-9). The plan resolves none of them beyond building the lawful default. F-5 and F-6 lack a measured option (A9).

**Is the cut buildable by makers who ask nothing?** No: B1 and B2.

### 1. "Nothing real is contacted; no credential is ever held by the hand" (ruling 138)

**The in-process guard holds.** `tests/__init__.py:64-83` refuses any non-loopback `connect`/`connect_ex` by the resolved address. So a name that resolves to a provider is refused in tests. The one residue, a DNS query, is named at `:29-33`.
- **Redirects.** `http.client` follows none, and `post_bounded` is `http.client`.
- **Proxy variables.** `http.client` ignores them. In my shell all of `HTTP(S)_PROXY`, `ALL_PROXY` and `NO_PROXY` read `unset`.
- **IPv6 literals.** Copying `build_call`'s rule (`router.py:182`) refuses `::1`, so it fails closed.
- **Weaker spots:**
  - `build_call` accepts the NAME `localhost` (A17).
  - The plan never forbids `urllib.request`. The incumbent `tsa.stamp` (`tsa.py:131-135`) uses it, and it honours both proxy variables and redirects (A17).

**The SNS certificate fetch and the SubscribeURL GET.** The plan's rule is "https, host exactly `sns.{region}.amazonaws.com`, path ending `.pem`". Port and userinfo are unspecified, and so is which parser field is compared. My `urlsplit` probe, verbatim:
- `'https://sns.us-east-1.amazonaws.com@evil.example.com/x.pem'` → `hostname='evil.example.com' … user='sns.us-east-1.amazonaws.com'`
- the backslash form `…amazonaws.com\\@evil.example.com` → `hostname='evil.example.com'`
- the trailing dot → `hostname='sns.us-east-1.amazonaws.com.'`
- a Cyrillic `а` → `hostname='sns.us-eаst-1.amazonaws.com'`
- `:8443` → `port=8443`

**What that means for the rule.** An exact comparison on `.hostname` refuses the trailing-dot, IDN and `host@evil` forms. It admits `evil@host`, which is harmless only if the connection is made to `.hostname`. It admits any port unless `.port in (None, 443)` is required.

**Order of the checks.** The certificate fetch happens before the signature is verified, so an unauthenticated POST can cause egress to AWS's host. Every no-egress check should come first, and the certificate cache should be bounded (A1). The witness also has no named way to redirect these route-side fetches to the loopback fake (A2).

**The mind is already live whenever the key and a window are present: verified by reading.**
- With `model=None`, `_ingredients` reads 0105's FOUNDER_RATIFIED wildcard route (`0105:168-176`, fireworks `accounts/fireworks/routers/kimi-k3-us`) and its price (`:178-186`, 3.00/15.00).
- `assemble_understanding` then builds `build_call(… host=host, port=port, tls=host is None, reasoning_effort="medium")` (`worker.py:2115-2125`) against `api.fireworks.ai:443` (`router.py:66-68`).
- `main` calls it unconditionally (`worker.py:2409`).
- Journey 4 pins that on the test campus the only gap is the key: `test_journey_4_maintainer_recovers.py:274`.
- The existing witness is `test_model_routing.py:395`.

**What today prevents a run of the hand's from firing a paid call:**
- (a) No provider key is in this shell's environment, measured by presence only: `FIREWORKS_API_KEY: unset`, `ANTHROPIC_API_KEY: unset`, `MOONSHOT_API_KEY: unset`.
- (b) No product, tool or eval code loads a `.env`. A grep finds only `crucible/check_census.py`, which names `.env` as a scan skip-name and plants test fixtures, and `tools/session.py:130`'s never-open list.
- (c) Every test that starts a worker child passes an allowlisted environment:
  - `test_journey_4…:208-213`;
  - `test_worker_seams.py:579-584, 644-650, 711-716`;
  - `test_process_export.py:49-66, 112, 133`;
  - `test_beat_watch.py:53-56`.
- (d) The in-process `worker.main` runs inherit the runner's environment. The tripwire refuses their connect. These are `test_living_loop.py:1771-1776` (`mock.patch.dict(os.environ, {})` does not clear) and `test_worker_seams.py:285-296` (the spy calls the real `run_forever`).
- (e) On a migration-only REHEARSAL stand-up the tenant has no timezone, so the mind cannot assemble even with the key (A13).

**The live-when-keyed tools the plan does not name.** `evals/tranche/run_tranche.py:485` and `evals/tranche/probe_dag.py:112` fire live whenever the key is present. The oracle runs neither (`grep tranche evals/run_evals.py` → nothing). Their own docstring says "MIND-RUNS ARE HELD".

**Are F-7's three guards enough?**
- Guard 1 (no product code reads `.env`) is true and load-bearing, but nothing enforces it.
- Guard 2 (the `env -u` prefix) is a discipline, and as worded it covers only "commands against a worker".
- Guard 3 (the live boot line) prevents nothing.

**A fourth guard is owed:** a witness that no product, tool or eval module loads a `.env`. The reason is that ruling 97's own text puts "the key in his `.env` read by the application process only" (`RULINGS_2026-09-24.md:1369-1371`), and `ACTIVATION_SHEET.md:74` says "only the app process reads it". Both invite exactly the loader that would put his Fireworks key into every process the hand starts from the repository root (A12).

### 2. Every adapter against its seam

**Contract.** `send.py::_drive_queued` (`:803-1046`) is the only caller of `seam.send` (`send.py:1022, 1025`; no other product call site). It catches `SendRefused`, which becomes `failed`, and `SendAmbiguous`, which becomes `outcome_ambiguous`, and it seals `detail=str(exc)`. `_move:248-251` puts that detail into the chain. So the plan's "status and code token only, never provider text" rule, and W9, are the right guards. The ref-shape check (printable, at most 64 characters) is also right.

**D-3 (5xx → ambiguous).** No retry, and nothing can send twice. The plan's rationale is "ruling 131 reaches the person through a human". That is true only once 131's task exists. Today `restore_reach.py:64-67, 98` says a person with one ambiguous leg "is dropped PERMANENTLY", a gap it calls "NOT ruled".
- So the plan's §3 sentence "A failed or outcome_ambiguous row is handled by the existing last inch" is false for `outcome_ambiguous` at main (A7).
- What makes it hold for a running process is the ordering U7-after-IF-2. Whether IF-2's built scope includes 131's task is not established.

**Idempotency.** Canon confirms there is no key: `ARCHITECTURE.md:812-813` says "no major messaging API accepts idempotency keys".

**Timeouts.** "20 s + 5 s < 60 s" omits two things:
- DNS resolution inside `create_connection`, which no socket timeout bounds;
- the TLS handshake, which is under a per-operation timeout rather than a total one.

The precedent `client.py:522-547` starts the watchdog's clock before the connect; the plan starts it after (A6).

**Logging law.** The logging rules are sound as specified.

### 3. Inbound authenticity (AD-2, AD-4)

**The designed guard line kills the signed route (B1).** Measured with an in-memory replica of the plan's exact shape: the sandbox handler's first line raises 404 when `SPINE_SMS_WIRE == "twilio"`, and the signed route calls that handler "whole with no edit inside it" through `run_in_threadpool`. The probe answered, verbatim:
- `signed route  -> 404`
- `sandbox route -> 404`

AD-4 has the same shape: `email_events` is called directly, and its top line refuses when `SPINE_EMAIL_WIRE == "ses"`.

**Signature and parsing:**
- Signature validation precedes every effectful parse, and the answer is a fixed 403 with nothing sealed. Both are right.
- `hmac.compare_digest` on caller-chosen str input raises `TypeError: comparing strings with non-ASCII characters is not supported` (measured). A Latin-1 byte in `X-Twilio-Signature` therefore turns step 4 into a 500. Compare bytes instead.
- `parse_qsl` drops blank values: `parse_qsl('…&FromCity=&ToCity=')` → `[('From', '+15550151'), ('Body', 'STOP')]`. By general knowledge (not verified; no network), Twilio signs every posted parameter, blank ones included. If so, every genuine text would be refused (A3).

**Replay.** The plan names only "a second report". A replayed signed START reverses the member's later STOP, which is a consent reversal (A4).

**Can the unsigned sandbox route stay reachable with the real wire on?** Yes, even after B1 is cured, whenever the API process's own environment lacks the switch. The switch is per process. The API and the worker are separate processes (REHEARSAL §0; `infra/secrets.tf` hands values to both runtimes). The plan never says the API must carry it, and the API refuses nothing at start; a half-configured API answers 503 per request (A5).

### 4. The signer (PF-1)

**The ceiling cannot lose a count in the unsafe direction.** The plan inserts and commits the ledger row before the POST, and holds the lock only for that short transaction. A death after the commit overcounts. A death before the commit sends nothing.
- `LOCK … SHARE ROW EXCLUSIVE` is self-conflicting and needs UPDATE, which `spine_app`'s default privileges grant (`0116:67-68`: `GRANT SELECT, INSERT, UPDATE ON TABLES`).
- There is no nested lock.
- The order is DigiCert, then Sectigo (`tsa.py:37-44`).

**Pin handling regresses a door lesson (A8).** The plan verifies each reply against `pin_path`, while `sign.pin` is read once. `worker.py:2173-2184, 2209-2217` verifies against the bytes read at boot, never the file again (doors 4465 A2, 4470 A5).

**Pinned trust.** No `.crt/.pem/.cer` file is tracked (`cert files tracked: 0`). Measured with plain `openssl ts -verify -digest d8dcadd7…29a6 -in evals/records/tsa/<tok>.tsr -CAfile <pin>`, the form `verify_token`/`_token_refusal` use, with `SSL_CERT_DIR`/`SSL_CERT_FILE` unset. The captured Sectigo token embeds R46 cross-signed by USERTrust. Verbatim:
- `sectigo   r46self                rc=1  …ESS routines:find:ess cert id not found… Verification: FAILED`
- `sectigo   usertrust              rc=0  Verification: OK`
- `digicert  g4self                 rc=0  Verification: OK`
- `sectigo   pin_g4_usertrust       rc=0  Verification: OK`
- `digicert  pin_g4_usertrust       rc=0  Verification: OK`
- `digicert  usertrust              rc=1  … unable to get l…` (this shows no default store was consulted)

So F-6's named Sectigo root (the self-signed R46) is exactly the pin that trips the wrinkle. Pinning USERTrust RSA Certification Authority verifies both captured tokens with no checker change, on this OpenSSL. That is a wider trust anchor, and the width is his decision (A9).

**Does the ESS cure fall inside the held per-card verifier sequence of ruling 124?**

What main establishes:
- The held unit is the per-card sort unit `4b28f9a3` (`DOCKET-2026-09-26.md:274, 287, 290-294`; `HANDOFF-2026-09-29-clean-stop.md:108`).
- Its change is "the same line in both verifiers" / "dropped in both verifiers".
- Main's own stat of the preceding verifiers commit `d867c4f0` names those two verifiers as `packages/spine/proof/verify.py` and `verifier/verify_libration_export.py`.
- The plan's cure edits `proof/verify._token_refusal` (a file the held unit changes) and `store/anchor.py` (not named in main's records of the held unit).
- So that leg of the cure touches the held unit's file. By ruling 124 ("if one of them ever blocks the path, I bring it to you"), that leg is his.

What is NOT ESTABLISHED: overlap at the level of lines or functions. I did not open `4b28f9a3`.

The measured pin choice may make the question moot for PF-1.

**The ceiling witness's arithmetic is wrong as written.** W4 leg 7 says "99 ledger rows inserted by SQL". By then legs 1–6 have already added about 12 rows to the insert-only table in the same class, so σ2's prediction "second receives 1" fails (A10).

### 5. The instruments

**The boot line.** The design keeps it byte-identical when every switch is off. That is right. The pinned lines are `test_journey_4…:271-272` and `test_living_loop.py:1777-1778`, and `test_worker_seams.py:307` pins the anchoring line.

**Journey 1's pinned session-less route set, missed (B2).** `test_journey_1_member_reports.py:178-190` is `SESSIONLESS`, and `:512` asserts `self.assertEqual(sessionless, SESSIONLESS, …)`. Its own comment says "a new one turns this red by membership alone" (`:489-491`). It is a BOUND file. Measured in memory with its own `_resolved()`/`_is_gated`, verbatim:
- `main: census == SESSIONLESS pin: True 22`
- `with the two planned routes: census == pin: False added: ['POST /webhooks/email/sns', 'POST /webhooks/sms/twilio']`

**PF-1's anchors.** At main: `GLOBAL_TABLES:56`, ALWAYS 104 (`:1716`), RLS 63 (`:1722`), access matrix 84 (`:254`), `apply_harness.GLOBALS:68-103`. At r17, where PF-1 integrates under D-1 A: ALWAYS 106, RLS 64, and access matrix **85** (`git -C W2 show 8255e63d:…` → `len(self.surfaces), 85`). The plan gives main's 84.

**Documentation vectors against the person-data scanner.** `pii.py` allows `example.edu`, `example.com` and `example.org` addresses and `555[ .-]?01\d\d` telephones. A vendor sample number outside that range is refused, both there and by `check_landing` check 5 on every added line. D-7's reading is correct.

**Shards, reproduced verbatim:**
- `discover: 153 check_complete: []`
- each `test_wire_*` alone lands in `S2` and moves `('test_worker_seams', 2, 3), ('test_writer_order', 3, 4)`
- all four: `{'test_wire_mind': 'S2', 'test_wire_ses': 'S3', 'test_wire_tsa': 'S4', 'test_wire_twilio': 'S5'}`, moving `('test_worker_seams', 2, 6), ('test_writer_order', 3, 1)`
- the giants stay at S6 and S1
- the program's names move `147 of 153`

### 6. Activation as one act of his per adapter

**Not every new variable is named.** Named: `SPINE_SMS_WIRE`, `SPINE_EMAIL_WIRE`, `SPINE_TSA_SIGNER`, `SPINE_TWILIO_WEBHOOK_URL`, `SPINE_SES_TOPIC_ARN`, and the existing `SPINE_TSA_CA`. Unnamed: Twilio's SID, token and from-number, and SES's region, key id, secret, from-address and recipient ("named `SPINE_SES_*`" only). The sheet's `‹P-…›` placeholders stay open.

**The sheet lines are not drafted,** apart from the mind's fire.

**A half-configured process refuses to start only for the worker.** The API answers 503 per request instead (A5).

**How values reach each process is unsaid.** No loader exists, while ruling 97 and the sheet speak of the app process reading `.env` (A14).

**The prepared fire would not fire on REHEARSAL's stand-up.** Nothing seats a tenant timezone:
- 0075 adds `timezone text` with no seed (`0075:73`);
- `window.py:40-43` returns "the tenant carries no timezone";
- only test fixtures set one (`test_living_loop.py:481`);
- REHEARSAL.md seats none.

So the dry run would log `missing FIREWORKS_API_KEY, calendar_window`, not the line the plan requires. I established this by reading, not by running (A13).

### 7. The cut and the queue

**Units and lanes.** There are seven maker units, U1–U7, plus R-0, which is not a maker unit.
- Lane M: U1–U4 and U6.
- Lane S (a migration slot in the r17 queue): U5, under the hand's D-1 A.
- U7 needs IF-2, which is in the r17 queue, and U5, which lives on r17 until r17 reaches main. D-8's "after IF-2 has landed on main" therefore also waits on r17's landing, which waits on his ratification of three canon texts. The plan does not say so (A15).
- File ownership is sound, except that B2 adds a bound file to U3's and U6's footprint.

**Rows and words.**
- G-I-1g, G-I-3g and G-I-6g are drafted. G-I-2g and G-I-4g have no words.
- The program's Part A proposes RED; the plan says AMBER on landing. The plan should say which applies when.
- I-1 quotes the `sms.py` sentence AD-1 changes, so a dated line is owed.
- `WAITS_FOUNDER` only shrinks (`test_capability_ledger.py:229-231, 656-658`), so G-I-7g may stay where it is (A15).

## What a person sees

- **Texter (only after his activation):**
  - As designed, the reply is TwiML carrying the existing sentences (`app.py:233-261`); whether they are seated is not established (F-8).
  - Unstated failure paths: as written (B1), every signed text answers 404. A URL or blank-parameter mismatch answers 403. A half-configured API answers 503.
  - In each case the person, including one who texts 911 or STOP, gets no reply and no report is filed. No operator surface shows it; the maintainer has log lines only.
  - A replayed START silently re-opts a person in after their STOP.
- **Recipient.** Nothing before activation. In the SES rehearsal his verified inbox receives a fictional member's signed words, her page link and her stop link. `dispatched` means only that SES accepted the message.
  - A person whose only leg ends `outcome_ambiguous` (D-3's 5xx) is dropped from the last inch at main until ruling 131's task exists.
- **Maintainer.** The drafted boot lines are marked "DRAFT — not seated". Both authorities failing costs 2 requests per 30-second beat, so the provisional 100 are spent in about 25 minutes (100 / 2 × 30 s = 1,500 s). The ceiling sentence then repeats in `errors.chain` every beat until midnight UTC.
- **Verifier.** Sees `wire: twilio` or `wire: ses-sandbox` as raw payload; no verifier reads it (grep of both verifiers and `export.py`: none). A production token verifies only if the pin covers its chain (A9).
- **Founder.** A fire command that, on the stand-up the plan names, does not fire (A13). Sheet lines not yet drafted.

## BLOCKING

**B1. The designed "one guard line" makes both signed routes unable to answer, at the exact point that must close the unsigned door.** The contradiction is internal to the plan:
- §1.3 step 6 has `twilio_sms` call `run_in_threadpool(sms_inbound, model)`, "reusing the handler whole with no edit inside it".
- The same section puts "The first line of `sms_inbound` returns 404 when `SPINE_SMS_WIRE == "twilio"`".
- §1.5 does the same with `email_events`: "called directly", with "One guard line at the top of `email_events`: 404 when `SPINE_EMAIL_WIRE == "ses"`".

Driven with an in-memory FastAPI replica of exactly that shape (`<S>/4743/probe/guard.py`), the signed route answered `signed route  -> 404`. So W2(a) and W2(c) cannot pass beside W2(d), and W3's signed-Notification leg cannot pass beside its JSON-404 leg.

A maker who "fixes" this unguided has two obvious choices: delete the guard, which re-opens the unsigned door on a live campus, or invent a mechanism no door has seen. It is a behaviour finding on charge 3's security guard.

*Cure:* amend §1.3 and §1.5 before any maker is briefed.
- Put the guard where only the sandbox ROUTE runs it: a route-level dependency on the sandbox decorator, or a thin sandbox wrapper over a shared inner function that the signed route also calls. Name which, and drop "no edit inside it".
- Call `email_events` (or its inner function) through `run_in_threadpool` as well.
- Keep W2(d) and W3's JSON-404 leg as the witnesses. Add a σ that moves the guard back into the shared body and reddens (a)/(c).

**B2. The plan says "The fourteen bound files: none changes", which is false. U3 and U6 each turn a bound journey red.** The facts:
- `test_journey_1_member_reports.py` is bound (`tools/stranger_sources.json`) and is a required id of the named replay.
- It pins every session-less route by method and path: `SESSIONLESS` at `:178-190`, with `assertEqual(sessionless, SESSIONLESS, …)` at `:512`.
- Measured with its own census helpers: `main: census == SESSIONLESS pin: True 22`, then after adding the two planned routes `census == pin: False added: ['POST /webhooks/email/sns', 'POST /webhooks/sms/twilio']`.
- The plan's instrument table (§4) omits the pin.
- The send-crash plan the planner read did check it: C `PLAN-V3.md:398` lists "journey 1's `SESSIONLESS` (`:178-190`, `:512`)" as not moved.

Consequences:
- Each landing owes a ruling-123 re-binding: a register entry under ruling 64, an ordinary door, and a bypass door answering "does this bind unreviewed bytes or weaken the instrument?". The one moved digest must equal the file's sha256 at the tip; the refusal is recorded first; a revert path and a digest line are owed.
- A maker following the plan must either edit a bound file outside that ceremony, which breaks the law, or stop.
- The omission also removes the main cost-side input from **D-6**, which the hand has already decided. "Convert the existing routes" leaves the pinned set unchanged. "New routes" costs one or two re-bindings.

*Cure:* amend §4, §8 and the "done" lines to name the pin, its move (+1 per route, plus the comment block at `:167-177`), the unit that owns the bound-file change, and the ceremony owed. Re-put D-6 to the hand with that cost on its face.

## Advisory

- **A1. SNS: order the checks so nothing leaves before the cheap refusals, and make the host rule exact.**
  - Refuse on `Type`, exact `TopicArn`, `SignatureVersion` and certificate-URL shape before any certificate fetch.
  - Compare `urlsplit(u).hostname` exactly to `sns.{region}.amazonaws.com`. Require `scheme == "https"`, `.port in (None, 443)` and `username is None`. Connect to that `.hostname` on 443 with TLS verification.
  - Probe evidence: `…amazonaws.com@evil.example.com` → `hostname='evil.example.com'`; `:8443` → `port=8443`.
  - Bound the per-process certificate cache: an attacker can vary the `.pem` path to force fetches and grow it.
  - Apply the same host, scheme and port rule to `SubscribeURL`, where the path is `/` plus a query.
  - Consider refusing a stale `Timestamp`.
  - Validate the region's shape at assembly.
- **A2. The witness redirect for the route-side fetches has no named injection point.**
  - Adapters take `host`/`port`, but the `ses_sns` route has no assembly function, so W3's "exactly one GET reached the fake" is unbuildable as specified.
  - Name the mechanism: for example, the witness `mock.patch`es one module-level fetch function in `notify/email.py`.
  - Forbid any environment variable that redirects the fetch.
- **A3. Twilio parsing and comparison.**
  - Use `parse_qsl(body, keep_blank_values=True)`. Measured: the default drops `FromCity=`/`ToCity=`. By general knowledge, not verified, Twilio signs blank parameters.
  - Include a blank-valued parameter in W10's R-0 known-answer vector.
  - Compare signatures as bytes: `hmac.compare_digest` raised `TypeError` on a non-ASCII str (measured), which is a 500, not the fixed 403.
  - Enforce the 64 KiB cap while streaming (`request.stream()`), not after `request.body()` has read everything.
- **A4. Replay is worse than "a second report".**
  - A captured signed START, replayed after the member's STOP, re-opts them in.
  - Name it in §2 and §7, and bring `MessageSid` dedupe with ruling 136's question (D-09's migration).
- **A5. The switch is per process, and the API has no boot-time refusal.**
  - State that `SPINE_SMS_WIRE`/`SPINE_EMAIL_WIRE` must be set in the API's environment as well as the worker's.
  - Add an API startup check. An unknown value, or a switch with a missing token or URL, should refuse the start, not answer 503 per request.
  - Put a sheet step on it: `/webhooks/sms/inbound` answers 404 before Twilio's webhook is pointed.
  - §3 should say a signature misconfiguration drops every text silently, and give the maintainer a visible count.
- **A6. The 60-second bound's arithmetic.**
  - DNS resolution in `create_connection` is bounded by no socket timeout.
  - The TLS handshake runs under a per-operation, not total, timeout.
  - Start the watchdog's clock before `connect()`, as `client.py:522-547` does, and name the DNS ceiling.
- **A7. §3's "A failed or outcome_ambiguous row is handled by the existing last inch" is false at main for `outcome_ambiguous`.**
  - `restore_reach.py:64-67, 98`: "dropped PERMANENTLY", "NOT ruled".
  - Correct it, and state that D-3's rationale holds only once ruling 131's task (send-crash recovery's F-2) has landed. U7-after-IF-2 is what makes it hold for a running process.
- **A8. PF-1 specifics.**
  - Verify each reply against the pin bytes read at boot, written per call as `worker.py:2209-2217` does, never against `pin_path`. The plan's "the same check assemble_signer makes" is inexact.
  - Name the exact exceptions `production_signer` catches (the transport pair, a non-2xx, a verify refusal, openssl failures). The tripwire's `RuntimeError` must propagate, never "any failure".
  - The `authorities` rule contradicts W8 ("non-loopback URL raises") against the default `tsa.AUTHORITIES`. Specify: the charter's pair, or every endpoint `http://127.0.0.1:<port>`.
- **A9. F-5 and F-6 must carry the measured pin option before they reach him.**
  - On OpenSSL 3.6.3, plain `ts -verify` passes the captured Sectigo token with USERTrust RSA Certification Authority pinned (`rc=0 Verification: OK`), and fails with the self-signed Sectigo R46 (`ess cert id not found`).
  - The bundle {DigiCert Trusted Root G4, USERTrust RSA CA} verifies both tokens with no checker change.
  - Trade-off to state bare: USERTrust is a general web-PKI root. Any time-stamping signer chaining to it would verify, against the charter's "exactly TWO authorities".
  - F-6's "one-line offline check he runs" must be a path that passes (the composed `tsa.verify`, or that pin), not plain `ts -verify` over R46.
  - A partial ESS cure (anchor-side only) would store Sectigo tokens that `proof/verify._token_refusal` later refuses at the terminal. It is worse than none.
- **A10. The ceiling witnesses and the ceiling itself.**
  - W4 leg 7 and W11 must top the ledger up to exactly 99 for the current UTC day (INSERT 99 − count) and assert the count. Earlier legs in the class have already written rows, and the table cannot be reset.
  - Fix the leg order or use one method.
  - Measure stamps per walked card (checkpoints per card over the living loop's walk), so F-4's 100 is ratified knowing its reach. Name the transient-outage burn (about 25 minutes, above).
- **A11. Red-first for the staged units.**
  - W2 (AD-2), W3's AD-4 half, W11 and U7's process-entry legs live in modules that already exist when their units start. Name each first red.
  - W2(e) is green at main, because an unknown route also answers 404. It needs a σ: drop the switch check at the top of `twilio_sms`.
- **A12. The fourth paid-fire guard.**
  - Add a witness that no module under `packages/`, `tools/`, `evals/` or `scripts/` opens or parses a `.env`, with `crucible/check_census.py`'s skip-name as the named exception.
  - Extend the `env -u …` prefix to `evals/tranche/run_tranche.py` and `probe_dag.py`.
  - Say plainly that the boot line (guard 3) prevents nothing.
  - Optionally, have the session instrument report provider-key presence (never the value).
- **A13. Make the prepared fire actually fire, and bound it.**
  - Add a stand-up step seating a fictional IANA timezone on the rehearsal tenant (`window.py:40-43`; `0075:73`).
  - The dry run's expected line is then `understanding: unconfigured — missing FIREWORKS_API_KEY`.
  - State the fire's card bound (`CARDS_PER_BEAT = 10`, `worker.py:339`) beside the per-card cost.
- **A14. Activation completeness.**
  - Enumerate every new variable: Twilio's SID, token and from-number; SES's region, key id, secret, from-address and recipient.
  - Draft the sheet's steps per adapter: topic `SignatureVersion` 2, the exact webhook URL, both processes' environments, verification checks.
  - Say how HIS shell puts the values into each process. Keep "no product loader" explicit, since ruling 97 and `ACTIVATION_SHEET.md:74` say the app process reads `.env`.
- **A15. Queue and ledger.**
  - U7's dependency on U5 under D-1 A means waiting for r17 to land (his canon ratification) or joining the r17 queue. Say which.
  - Draft G-I-2g's and G-I-4g's words.
  - Reconcile the program's Part A "RED" with the plan's "AMBER", stating which applies when.
  - Owe I-1 a dated line (it quotes the `sms.py` sentence AD-1 changes).
  - Cite r17's access-matrix anchor as 85.
- **A16. U7's gate change meets the governed handoff.**
  - With `sms_adapter or email_adapter`, a GovernedHandoffFake seam plus an email seam now runs the dispatch organ. Contract §5, as `worker.py:1670-1675` states it, says "the ordinary SMS organ gets no adapter and says so".
  - U7 must run the handoff witnesses on that combination and update the `ponytail:` comment at `:1726-1729`.
- **A17. Loopback and egress hygiene.**
  - Accept only literal loopback addresses in the new overrides. `build_call` also admits the name `localhost`.
  - The process-entry legs spy `run_forever` and never beat a real-host adapter.
  - The no-database witness classes avoid any `.connect(` attribute call: `test_suite_integrity.py:329-342` counts it as a database read.
  - Forbid `urllib.request` in the new code. `tsa.stamp`, which the program listed under PF-1's touches, honours proxy variables and redirects.
- **A18. Minor.**
  - SES "one message per run" is per process: a crash-looping worker sends one message per restart, bounded by the due email rows. Name it.
  - Placing `post_bounded` in `notify/provider.py` makes `store/anchor.py` the first store module to import from `notify/` (grep: none today). Accept it, or say why not.
  - `test_send_worker.py` "Dies:334" is the raise line; the class is at `:330`.

## Could not verify

- **Provider wire shapes.** Every shape the plan marks (gk): Twilio's signature treatment of blank parameters, SNS's canonical string order, SigV4 vectors, SES's subject and length limits, and Twilio's own opt-out interplay with a TwiML STOP reply. There was no network, by my brief.
- **The pin measurement's reach.**
  - It covers only plain `ts -verify -digest` on OpenSSL 3.6.3 over the two captured 2026-08-25 tokens.
  - The `-queryfile` form that `verify_reply` uses was not measured.
  - CI's OpenSSL 3.0.13 was not measured.
  - Whether a live Sectigo token today embeds the same cross-signed chain was not measured.
- **The held unit's content.** Commit `4b28f9a3` was not opened. Its file set is inferred from main's docket and the verifiers unit's stat. Overlap at the level of functions or lines is NOT ESTABLISHED.
- **IF-2's built scope.** Whether it includes ruling 131's human task.
- **The prepared fire on a stand-up.** Established by reading only; not driven in a database.
- **Every seconds figure, every σ outcome and every first red beyond the ImportErrors.** No test module was run and no container was started.
- **Deployment.** Whether a real deployment gives the API and the worker one environment. `infra/` is gated and I did not trace its task definitions.

## Closure

- **Container, volume, process.** None started; `docker ps -a … | grep -c 4743` → `0`. No process of mine remains.
- **Scratch worktree.** Removed with `git -C W2 worktree remove --force`, `remove rc=0`. `git worktree list | grep -c 4743` → `0`. It had 0 status lines, ignored files included, before removal.
- **Written, only under `<S>/4743/probe/`:** `guard.py`, `census.py`, `shards.py`, `urls.py`, `split.py`, and `tsa/` (public-token extracts, public roots copied by subject from the local bundle, three pin bundles). No tree was edited.
- **The harness refused nothing.**
- **One slip, disclosed.** I read `exchange/STANDING_AUTHORITY.md` lines 68–78 once by `awk` on W2's working-tree path. The read was read-only and nothing ran from W2. Main's object, read immediately after, shows identical lines.
- **Walls.** No walled path opened, no `.env` opened, no key value printed. Fictional data only.

REFUSED
