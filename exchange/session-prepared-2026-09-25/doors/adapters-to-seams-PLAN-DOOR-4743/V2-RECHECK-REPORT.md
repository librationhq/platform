*Saved by the orchestrator from door 4743 (re-check of the adapters plan v2)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4743 — PLAN DOOR RE-CHECK on investigator 4730's PLAN-V2 (the four real-provider adapters to their seams; rulings 138, 139, 143)

## Basis

**Who I am.** I am DOOR 4743, the plan door whose earlier report refused v1 on B1 and B2. I ran as Claude Opus 5.5 at the extra-high effort my definition sets (the founder asked for high) and spawned no agents.

**What I made.** Nothing that I judge. v2, R-0 (investigator 4744), INV-4749, INV-4748 and the planner's probes are all other agents' work. I did not run the planner's probes; every result below comes from my own drives.

**Tips.**
- `origin/main` `aec4670ba83f7613a85f83a33628e2034ffa5c3e`, in my own detached scratch worktree made from W2's object store. I moved it once with `checkout --detach` to r17 `d3c31be4c45adb9e415cb00cef0437f7988480dd` for one shard measurement, returned it to main, and removed it at the end.
- r17's anchors were also read with `git -C W2 show`.
- C at `83721028` (read-only).

**Read whole:** PLAN-V2.md (747 lines); R0-RECORD.md (724 lines); INV-4749 REPORT.md §5 ("What is safe to build meanwhile"), its fork statement and its could-not-establish list.

**Read in part:**
- INV-4748 PLAN.md, its allowed-pattern and branch sections;
- C `RULINGS_2026-09-30.md` headings 150–156;
- IF-2 `PLAN-V4.md` at `:55`, `:642-662`, `:711`, `:776`;
- product code and tests at the lines cited below.

**What I ran.** Offline only: no network, no `gh`, no key value printed. Probes live under `<S>/4743/probe/`.
- `v2_apply.py` and `v2_drive.py`: v2's guard shape applied, uncommitted, to the real `api/app.py` in my worktree. Driven in memory, with the database-touching helpers recorded rather than run. Then my own sabotage. The file was restored after each drive: `git status --porcelain --ignored` gave 0 lines.
- `v2_urls.py`: v2's URL rule, implemented independently from v2's own words.
- `v2_twilio.py`: v2's signature formula.
- The pin table and ESS-id reading, re-driven.
- `tsa.verify` over both captured tokens.
- `wrap_detach.py`: a loopback-only TLS socket probe.
- `waitfor.py`: `asyncio.wait_for` over `run_in_threadpool`.
- `w0_rule.py`: v2's no-`.env` rule over in-memory snippets.
- `shards5.py`: the runner's own `partition()`, at main and at r17.
- `fire_dryrun.py`: the prepared fire's dry run in my own container `spine-intake-test-pg-4743` (worker 4743). Wall time 17 s; the container and its volume were removed.

**My own error, disclosed.** My v1 report's charge-1 item (b) said "No product, tool or eval code loads a `.env`". That was false.
- The grep that produced it was piped into `head -30`, and 30 `crucible/check_census.py` lines filled the window.
- The same grep, re-run whole into a file (207 lines), shows `evals/tranche/run62.sh:60 set -a; . "$REPO/.env"; set +a`.
- v2 is right to call it out (v2 lines 46-47). This is the truncated-read class of §3.18 and E-1, and it is mine.
- v2 is also right that the exception I named in A12 (`crucible/check_census.py`) lies outside the scanned directories.

**Clock** (`date`, IST): start `Wed Sep 30 21:24:55 IST 2026`; closure `Wed Sep 30 21:38:50 IST 2026`.

## Findings

### (1) B1 and B2: both cured

**B1: cured, by my own drive of v2's shape on the real handlers.** In my worktree, `/webhooks/sms/inbound` and `/webhooks/email/events` carried `dependencies=[Depends(_sandbox_…_open)]`, with their bodies unedited. The two signed routes called the plain handlers through `run_in_threadpool`. Verbatim:
- `OFF sandbox sms STOP -> 200`
- `OFF sandbox sms extra field -> 400` (the `validation_refused` identity check at `app.py:76` still holds)
- `OFF signed sms -> 404`
- `ON  signed sms STOP -> 200`
- `ON  sandbox sms STOP -> 404`
- `ON  sandbox sms extra field -> 404`
- `ON  sandbox sms not json -> 404`
- `ON  signed sns bounce -> 200`
- `ON  sandbox email delivery -> 404`
- The handler bodies ran: `recorded effects: [('consent', {'opted_out': True}), ('dlr', 'delivered'), ('consent', {'opted_out': True}), ('dlr', 'failed')]`

**My sabotage** (the guard also written as the first line of `sms_inbound`'s body):
- `ON  signed sms STOP -> 404`
- the signed STOP's consent effect disappears: `[('consent', {'opted_out': True}), ('dlr', 'delivered'), ('dlr', 'failed')]`

v2's σ at W2 names this sabotage.

**B2: cured.**
- **Census.** With the same patch, journey 1's own `_resolved()` and `_is_gated` give `census vs main pin: added ['POST /webhooks/email/sns', 'POST /webhooks/sms/twilio'] removed []`. So the guard dependency keeps both sandbox routes session-less, and the pin moves by exactly two.
- **r17.** At r17 `d3c31be4` the pin holds 23 entries, and `tools/stranger_sources.json` differs from main by exactly journey 1's digest (`ee9e7606…` → `65c7ab56…`).
- **Where v2 names the move, the owner and the ceremony:**
  - §4 U5: the pin +2 with inline comments, the block at `:167-177`, the docstring count at `:71-73`, exactly one digest moved.
  - §4 again: the refusal recorded first, a register entry, an ordinary door, a bypass door asking ruling 123's question, a revert path and a digest line.
  - §8: U5 owns the pin, with one landing for both routes (D-6).
  - The done lists: the bound fourteen are unchanged except U5, where exactly journey 1 differs and `stranger_sources.json` by one line, plus the sha256 command.
- An ambiguity about U5's base remains (A9 below).

### (2) My v1 A1–A18, one by one

- **A1 (the SNS check order and an exact host rule): cured.**
  - v2 §1.5 puts every no-egress refusal (steps 1–5) before the certificate fetch (step 6).
  - I implemented v2's rule independently from its words. It accepts the documented certificate URL and SubscribeURL, and refuses all 20 tricks: `mismatches: 0 of 22`. The tricks were userinfo on either side, backslash-`@`, a trailing dot, a Cyrillic letter, a punycode lookalike, an uppercase host, ports 8443, `:443` and 99999, `http`, an IPv6 literal, a tab, a smuggled query, `/../`, another region, another TopicArn, two TopicArns, an Unsubscribe action, and `host@evil`.
  - The cache is bounded at 8 entries and holds successes only. The region's shape is checked.
  - One residue: "two TopicArns" is refused only if "TopicArn equal" means exactly one value (A10).
- **A2 (a named injection point for the witness): cured.** It is `email._aws_get`, patched by `mock.patch.object`, and no environment variable redirects anything.
- **A3 (blank-valued parameters, byte comparison, streamed cap): cured. Re-driven through v2's exact formula:**
  - `KV-T1 through v2's formula: L/OH5YylLD5NRKLltdqwSvS0BnU=`, Twilio's published answer.
  - A blank `FromCity` changes the signature: `i+NrQc…` against the default parse's `L/OH5Y…`.
  - `bytes compare on a Latin-1 header: False`, where the str form raises `TypeError`.
  - W2 (a), (b) and (f) witness the three.
- **A4 (START replayed after STOP): cured.** Named in §2 and taken to him in F-3.
- **A5 (the per-process switch): cured in the API.**
  - The configuration is frozen at import, so a half-configured API fails to import and uvicorn refuses to start.
  - The guard is driven above.
  - The sandbox route stays closed only in a process whose own environment carries the switch. v2's sheet step, proving 404 before any webhook is pointed, is the mechanism, but the sheet is not drafted (A5 below).
- **A6 (the timeout bound): not cured, and measured.**
  - v2 §1.1 arms the timer to hold "this raw socket", then wraps it for TLS.
  - Loopback probe: `raw fileno before wrap: 4 | after wrap: raw -1 tls 4` and `raw.shutdown after wrap: OSError [Errno 9] Bad file descriptor`.
  - So on every real (TLS) call the timer cannot cut the connection. The read is bounded only by the per-operation `settimeout(connect_seconds)`, so a peer trickling bytes is not bounded at all.
  - W6 runs plain HTTP on loopback and cannot see this (A1 below).
- **A7 (the false last-inch sentence): cured.** v2 corrects it at `main` (`restore_reach.py:98`). The IF-2 v4 citations hold: C `PLAN-V4.md:652-658` (`_CLOSED` counts `outcome_ambiguous`, the reason `outcome_unknown`), `:711` (60 s) and `:776`.
- **A8 (pin bytes, caught exceptions, authorities rule): cured.** The pin bytes are read at boot and written per call. The caught exceptions are named, and `RuntimeError` and `psycopg.Error` propagate. One authorities rule matches W8.
- **A9 (the measured pin option before him): cured. Re-driven:**
  - The cross-signed R46 has SHA-1 `85:3D:63:2D:…` and the self-signed R46 `52:42:1A:EA:…`. Searched for in the token's DER: `r46cross … True`, `r46self … False`.
  - Cross-signed R46 alone fails plain (`rc=1 … certificate verify error`) and passes with `-partial_chain` (`rc=0 Verification: OK`).
  - {G4, R46 self}: DigiCert `rc=0`, Sectigo `rc=1 Verification: FAILED`. {G4, USERTrust}: both `rc=0`.
  - `tsa.verify` with {G4, R46 self}: DigiCert `path: ts-verify`, Sectigo `path: cms-verify + imprint-bytes`. With {G4, USERTrust}: both `path: ts-verify`.
  - Every row of v2 §0.3 reproduces. Fairness points go to A7 below.
- **A10 (the ceiling witness and the burn): partly cured.**
  - The fresh class, the top-up to exactly 99 with an assertion, the measured stamps per card and the named burn are all there.
  - But W11 puts its ceiling leg and its race leg in one fresh class. After either leg the day's count is 100, and the insert-only table cannot come back to 99, so the second leg cannot be set up (A3 below).
- **A11 (red-first for staged units): cured.** The staged first reds are named: new-route 404, the W18 spy, the W19 gate. W2(e) has its σ.
- **A12 (the fourth paid-fire guard): partly cured.** U0 exists, the `env -u` prefix now covers `evals/tranche/`, and the boot line is said to prevent nothing. But W0's rule, as v2 words it, misses ordinary loader shapes, the plan's own fire text included (measured; A2 below).
- **A13 (the fire must fire): cured, driven in my container.**
  - Without v2's timezone step: `understanding: unconfigured — missing FIREWORKS_API_KEY, calendar_window`.
  - With v2's exact `UPDATE spine.tenants SET timezone = 'America/Los_Angeles' …`: `understanding: unconfigured — missing FIREWORKS_API_KEY`, and `pending after both dry runs: 1`.
- **A14 (variables and the sheet): partly cured.**
  - Every variable is named, per unit.
  - No activation sheet line is drafted. The only statement of how his shell supplies values is the fire.
  - v2's change table row 14 ("every activation drafted, and how HIS shell puts values in is said") is not borne out by v2's body (A5 below).
- **A15 (queue and ledger): cured.**
  - U6 lands after the stack (ruling 150, C `RULINGS_2026-09-30.md:220`).
  - D-16 states RED, AMBER and GREEN.
  - G-I-2g and G-I-4g words are drafted, with dated lines for I-1, I-3, I-6 and I-7.
  - r17's anchors check out: `len(self.surfaces), 85`; ALWAYS `106`; RLS `64`.
- **A16 (the dispatch gate and the handoff fake): cured.** W19 covers it, and the dispatch report keeps "sms (no provider)".
- **A17 (loopback and egress hygiene): cured.** Literal `127.0.0.1`, `localhost` refused in W8, the process-entry spy never calls `run_forever`, no `.connect(` in database-free classes, and `urllib.request` forbidden.
- **A18 (minor items): cured.** The per-restart bound is named, the `store`→`notify` import is accepted, the `Dies` citation is corrected, and `email_events` runs through the threadpool.

### (3) v2 against the R-0 record

**Where v2's reading is the record's:**
- **The SNS string to sign:** byte-sorted `Key\nValue\n`, Subject only if present, SubscribeURL and Token for confirmations, one trailing newline, escapes decoded. This is R-0 row `:219` ([V]). Both documentation conflicts are named as "no maker may copy" (R-0 item 17), and W16's σ is conflict (b).
- **403 is final; about 15 s:** R-0 item 18 ([V]). v2 answers transient causes with 503 (a transport failure or AWS 5xx on the certificate fetch) and forged envelopes with 403. The route is bounded at 10 s, and the certificate fetch at connect 2 s and total 5 s.
- **Other SES event types:** R-0 item 19 ([V]). v2 answers them 200 and counts them, rather than 422, which SNS would drop as permanent.
- **Twilio's webhook bound:** R-0 item 8 is [Q], with its binding to Messaging NOT ESTABLISHED. v2 uses 10 s, "under Twilio's documented 15 s", and keeps the not-established hedge in §0.7 and §9.
- **Sectigo:** the http-only endpoint (R-0 item 21 [Q]) goes to him in F-5; the charter's https endpoint stays in code. The 15 s spacing (R-0 item 22 [Q]) is provisional (F-9).

**Where R-0 marks a fact NOT ESTABLISHED, v2 refrains from resting on it:**
- the SigV4 service name `ses`, used but named in §9, where a wrong name fails safe to `failed`;
- the location of SES's error word, read from whichever place exists and said to be undocumented;
- SNS's maximum message size, with a generous cap;
- repeated keys and ports in Twilio's signature, excluded by the sheet's URL rule;
- the SNS certificate-issuer check: not built, and named;
- Sectigo's roots: v2 names them from the token's own chain, not from Sectigo's pages.

**One place v2 rests a guarantee on a [Q] quotation without carrying the hedge.** D-12's one Twilio 429 retry rests on "Requests that receive 429 responses aren't processed and are safe to retry". R-0 marks that [Q], not byte-verified. So does §2's "It never retries a send that may have left" (A6 below). The Twilio `sid` pattern is also [Q]; a wrong pattern fails safe to ambiguous.

**SNS, which has no provider vector: v2's claim is honest.**
- D-7 and G-I-4g's drafted words say "witnessed on locally signed envelopes … no provider-published vector exists".
- The independent check is conditioned on a registry-only grant and "never an AWS endpoint".
- It states that whether either third-party validator accepts an injected fetcher is not established. If neither does, that route is closed and the hedge stays (A10 below).

### (4) Ruling 138's line over everything v2 adds

**Nothing the hand runs opens a socket to a provider:**
- The new code uses `http.client` only, with overrides limited to literal loopback.
- The one route-side fetch is patched by name in witnesses. An unpatched fetch in-process meets the tripwire (`tests/__init__.py:64-83`).
- New witnesses start no worker child.
- The frozen API configuration is test-patched by attribute.
- No credential is held by the hand: every value comes from his process environment, and the prepared fire reads `.env` only in his own terminal.

**The fourth guard's witness can be defeated as worded.** I implemented W0 from v2's words and ran it over in-memory snippets.
- Flagged: `open('.env')`, `Path(REPO, '.env').read_text()`, `open(REPO + '/.env')`, `from dotenv import …`, a `subprocess.run` shell string, `. "$REPO/.env"`, `source .env`, `env $(cat .env …)`.
- **Missed:**
  - `(Path(REPO) / '.env').read_text()`, because the path is in the receiver, not the arguments;
  - `p = os.path.join(REPO, '.env')\nopen(p)`;
  - `ENV = REPO / '.env'\nENV.read_text()`;
  - `export $(grep -v '^#' .env | xargs)`;
  - `while … read … done < .env`;
  - **`KEY="$(sed -n 's/^FIREWORKS_API_KEY=//p' .env)"`, the plan's own fire text**, should it ever be committed as a script;
  - and, as any static rule will, `'.e' + 'nv'`.
- My implementation is my reading of v2's words; a maker's could differ.

**Is its one named exception right?** Under D-14's first option (replace `run62.sh:60` with a presence check), the narrow rule needs no exception, and my census agrees:
- the only tracked code loader is `run62.sh:60`;
- `probe_dag.py:32` is a docstring;
- `tools/session.py:130` and `tools/archmap.py:48` do not load;
- the test fixtures do not load;
- `evidence/verify/artifacts/*` lie outside the scanned directories.

A stronger rule (A2 below) would need exactly those non-loading mentions as named exceptions.

**The prepared fire fires on the stand-up it names, and it is bounded.**
- My driven dry run is above.
- The pending-card filter is `c.base IN ('received', 'understanding')` (`worker.py:473-474`), and `CARDS_PER_BEAT = 10`.
- A dry run leaves pending at 1, so the fire understands at most one card, at the stated measured mean of $0.047179 and an output-side ceiling of $0.2150.
- `ReportIn` requires only `content_text`, and the POST answered `200`.
- My stand-up used the test helper's migration apply and a TestClient post, not REHEARSAL's psql loop and curl; I judge them equivalent but did not run REHEARSAL's commands.

### (5) PF-1

**The migration's guards.** `CHECK (authority IN ('digicert','sectigo'))`, an insert-only `ENABLE ALWAYS` trigger, global.
- The anchor moves are named with their tips: ALWAYS 104 at main, 106 at r17, 107 after IF-2, which C `PLAN-V4.md:55` confirms ("ALWAYS 106 → 107"); the access matrix 84 at main and 85 at r17; `GLOBAL_TABLES`; `apply_harness.GLOBALS`. RLS is unmoved.
- Each move is named as a ruling-64 instrument change.

**The ceiling cannot lose a count in the unsafe direction.** The count and the INSERT commit under `pg_advisory_xact_lock` before the POST. A death after the commit overcounts.
- Residue: `now()` is the transaction's start time, taken before the wait for the lock. A request that waits across 00:00 UTC is stamped and counted in the previous day: one request, at midnight only (A3 below).

**Sectigo's spacing** is read from the ledger under the same lock, so it survives a restart.

**What a restart does.** The count and the spacing survive; the 300 s per-authority backoff is in-process and is lost. A crash-looping worker re-asks DigiCert at every restart, bounded only by the ceiling. v2 does not name this (A11 below).

**The pin is read once at boot**, written per call (the `worker.py:2209-2217` pattern). There is no trial stamp.

**The measured trust-anchor option** goes to him as F-5 (a)–(d) and F-6, fairly apart from A7 below.

**The held verifier unit.** No leg of v2's cut touches `packages/spine/proof/verify.py` or `verifier/verify_libration_export.py`, the two files main's records name as "both verifiers":
- main's `DOCKET-2026-09-26.md:287` ("the redundant per-card sort dropped in both verifiers");
- `d867c4f0`'s stat.

PF-1 touches `store/anchor.py`, the migration, three instruments and `test_wire_tsa.py`. Only F-5's options (b) and (c) would touch `proof/verify.py`, and v2 gives those to him under ruling 124.

NOT ESTABLISHED: the held commit `4b28f9a3`'s own six-file list. It was not opened.

### (6) What goes to the founder

**F-1, F-2, F-4, F-7, F-8 and F-9 are his, plainly worded, and resolve nothing of his.**
- F-4's arithmetic reproduces: 100 ÷ 2 × 30 s ≈ 25 min; 100 ÷ 2 × 300 s ≈ 4 h 10 m.
- F-7 names the `run62.sh` change to his fire.

**F-3 is incomplete.** It is his, and it now carries the START replay. But it must also carry INV-4749's gate. That report's §5 lists as not safe "activating a real Twilio account (his act) before this fork is answered" and "any unit that promises a person 'reached' on SMS".
- v2 promises "reached" nowhere.
- v2 §3:362's "gateway_accepted means Twilio took it" cites `send.py:153` and G-2; it should say in words that this is the as-built reading, pending his answer (A8 below).

**F-5 is fair except in two places (A7 below):**
- Its first recommendation, (d) "DigiCert only for now", sets aside the second authority he ruled in 139, and the item does not say so.
- Its https question does not say that R-0's http-only reading is [Q]. Nor does it say that the charter's https endpoint is the one the chartered act posts to: `tsa.py:43`, used at `:246-249`, whose recorded token exists. That is an inference; no log shows it.

**F-6 is fair except for two command details:**
- The check should name an OpenSSL 3 binary. On macOS `/usr/bin/openssl` is LibreSSL; my measurement used `/opt/homebrew/bin/openssl` 3.6.3.
- Option (b)'s command is elided (`…tsa.verify(…)…`).

### (7) The cut

The order and the lanes are buildable: U0 first; U1 beside U2; after U1, U3 on lane M and U4 on lane S under D-1 A; U5 after U1 and U3, landed after the stack; U6 after the stack.

**Shards, reproduced exactly at main and at r17 `d3c31be4` (153 modules each):**
- all five together → `{'test_wire_mind': 'S2', 'test_wire_ses': 'S3', 'test_wire_tsa': 'S4', 'test_wire_twilio': 'S5', 'test_wire_zero_dotenv': 'S6'}`, moving `('test_worker_seams', 2, 1), ('test_writer_order', 3, 2)`;
- each alone → S2.
- So U0, landing first and alone, sits in S2, not S6, until the others land. v2's "re-run at each tip" covers this.

**Ambiguities a maker would have to ask about:**
- U5's base: built at main (pin 22) but landed after the stack (pin 23), where the comment block and the docstring's "four"→"five" already moved.
- Ownership of `wire_fakes.py`: U3's SES fake, U4's authorities ("served by `wire_fakes`") and U5's certificate server are not on their path lists.
- W11's two legs in one class.
- The blocking calls inside `async def ses_sns`.
- The TLS timer.

These are A1, A3, A4 and A9 below. None reopens a decision of the hand's.

## What a person sees

- **Texter (only after his activation).** The TwiML reply carries the existing sentences, whose seating is not established (F-8). On the 10 s bound, only the standing safety line.
  - A signature misconfiguration returns 403 on every genuine text: nothing is filed and nothing is sent back, but the maintainer sees a running refusal count.
  - A replayed signed START silently re-opts a person in after a STOP. It is named and goes to him.
- **Recipient.** Nothing before activation. SES reaches only his verified inbox, once per run.
  - `gateway_accepted` on SMS is the as-built reading only. Canon reads the cell otherwise (INV-4749, his fork).
  - A person whose only leg ends ambiguous is dropped at main until IF-2's `outcome_unknown` task lands, which is why WIRE-SEL comes after the stack.
- **Maintainer.** Boot lines marked "DRAFT — not seated". Log counts of signature refusals, the answer bound, unknown SNS types and transient 503s, and the ceiling sentence.
  - A Sectigo spacing skip reads "no authority answered…", which misstates the cause (A11 below).
  - Until A1 below is applied, a provider that trickles bytes over TLS can hold the worker's beat, and with it the emergency-handoff organ, beyond any stated bound.
- **Verifier.** `wire: twilio` / `ses-sandbox` appears as raw payload. A production token verifies only under a pin that covers its chain (F-5/F-6, measured).
- **Founder.** F-1 to F-9, plus the G-2 line owed in F-3.

## BLOCKING

**None.**

## Advisory

- **A1. My v1 A6 is still owed: the timer cannot cut a TLS connection.** Apply this before U1's maker is briefed.
  - v2 §1.1 arms the timer to hold the raw socket, then wraps it for TLS. My probe: `after wrap: raw -1 tls 4`, and `raw.shutdown after wrap: OSError [Errno 9] Bad file descriptor`.
  - So on every real provider call (Twilio, SES, the SNS certificate, Sectigo's https) the "total" is not enforced. A byte trickle evades the per-operation timeout. v2's "the total holds … under IF-2's 60 s" is false on that path, and W6 (plain HTTP) cannot see it.
  - *Cure:*
    - the timer shuts down whichever socket is live: re-point it to the `SSLSocket` after the wrap (the `client.py:546` precedent holds `conn.sock` after the connect);
    - set the read-phase timeout explicitly;
    - the ordinary door on U1 drives a loopback TLS trickle, for example through a test-only TLS context accepted only with `host="127.0.0.1"`.
  - *Why it is not blocking:* v1 classed this gap as an advisory. The cure is one determinate sentence plus a witness, and it reopens no decision of the hand's or the founder's.
- **A2. Strengthen W0, or name its ceiling.**
  - As worded it flags only `.env` constants among the arguments of a listed call. It misses a path built on one line and opened on the next, a `Path(REPO) / ".env"` receiver, and `grep`/`sed`/`read`-loop shell loaders, including the plan's own fire text (measured in `w0_rule.py`).
  - *Cure:* flag any string constant, or any non-comment shell token, naming a `.env` path anywhere in a scanned file. Then name the non-loading exceptions: `tools/session.py:130`, `tools/archmap.py:48`, `test_archmap.py:191`, `test_session_tool.py:372`, `test_fictional_register.py`'s docstring mentions. State the obfuscation ceiling (`'.e' + 'nv'`).
- **A3. W11 and the ceiling transaction.**
  - Give the ceiling leg and the race leg separate fresh classes, each with its own `start_db()`, about +18 s. After either leg the day's count is 100, and the insert-only table cannot return to 99.
  - In `_take_a_stamp`, count and stamp with `clock_timestamp()` read after the lock, so a request that waits across 00:00 UTC is counted in the day it leaves.
- **A4. The SNS route's blocking steps belong in the threadpool.** v2 wraps the route in `asyncio.wait_for(…, 10.0)`, but steps 6–8 (`_aws_get`, then `openssl` through `subprocess`) are synchronous.
  - Called directly inside `async def`, they block the event loop, and `wait_for` cannot interrupt them.
  - Run them through `run_in_threadpool`, as step 9 does.
  - Measured locally, `wait_for` does bound `run_in_threadpool`: `TimeoutError after 0.5 s (bound 0.5 s, thread sleeps 3.0 s)` on anyio 4.14.2 and starlette 1.3.1. CI's transitive versions are not established; W2(g) is the witness.
- **A5. The activation sheet (my v1 A14's remainder).**
  - Draft each adapter's steps, including which process carries which variables:
    - the API process reads `SPINE_SMS_WIRE`, `SPINE_TWILIO_AUTH_TOKEN`, `SPINE_TWILIO_WEBHOOK_URL`, `SPINE_EMAIL_WIRE`, `SPINE_SES_REGION` and `SPINE_SES_TOPIC_ARN` at import;
    - the worker process reads the remainder.
  - Say how his shell exports values from `.env`, since no product code loads it and ruling 97 says "read by the application process".
  - Include the topic's `SignatureVersion` 2, the identity's feedback notifications to the topic, the 404 proof on the unsigned route, and one test text.
  - Correct the change table's row 14, which claims this is done.
- **A6. Carry R-0's [Q] hedge wherever v2 rests on Twilio's 429 words.** That means D-12, §2's "It never retries a send that may have left (Twilio's 429 is documented as unprocessed)", G-I-1g and F-9. Either byte-verify the quotation before the retry is built, or build it with the hedge stated. The `sid` pattern is also [Q].
- **A7. F-5 and F-6 wording.**
  - Say that option (d) sets aside the Sectigo-second authority of ruling 139.
  - Give the https question its basis: R-0's http-only reading is [Q], and the charter's https endpoint is the one the chartered act posts to (`tsa.py:43`, `:246-249`). That is an inference; no log shows it.
  - Name an OpenSSL 3 binary in F-6's check, and write out option (b)'s elided `tsa.verify` command.
- **A8. INV-4749 (G-2).**
  - Add to F-3 that no Twilio account is activated before the accept-rung fork is answered, and that no unit promises "reached" on SMS.
  - Reword §3:362 as "as built (`send.py:153`), pending his answer to the accept-rung fork".
  - W1's expected `gateway_accepted` stays as the as-built assertion.
- **A9. The cut's ownership and bases.**
  - Put `packages/spine/tests/wire_fakes.py` on U3's, U4's and U5's path lists, in sequence, or say that each fake lives in its own module.
  - Say that U5 is rebased onto main after the stack lands, before its doors. Its `SESSIONLESS` edit (23→25), the docstring count ("five"→"seven") and the digest are all made at that tip.
- **A10. KV-A1 and the SNS validator route.**
  - Committing KV-A1 puts `AKIA…EXAMPLE` and `…EXAMPLEKEY` into the tree. The door secret-pattern scans list `AKIA` (R-0 cites `evals/records/redoor-d125-2026-08-25.md:29` and `evidence/MANIFEST.md:346`), and push protection may too (not established). Name this in D-7 as the orchestrator's call.
  - Say that if no third-party SNS validator accepts an injected fetcher, the independent route is closed rather than allowed to reach AWS.
  - Make "TopicArn equal" mean exactly one value.
- **A11. Minor.**
  - A Sectigo spacing skip ends in the "no authority answered…" sentence; give it its own words.
  - Name that the 300 s backoff is lost on restart.
  - A signed Notification whose `Message` is not JSON (a hand-published test) answers 500 and is retried; treat it as an unknown type (200, counted).
  - Map a 4xx on the SubscribeURL GET.
  - Make the import-time URL rule ("no fragment") agree with the sheet's ("no port and no query").

## Could not verify

- **Every [Q] Twilio quotation**, byte for byte: 429's "aren't processed", the `sid` pattern, the 15 s webhook bound and its binding to Messaging, "MUST include all received parameters". The last is supported by the offline reproduction of KV-T1 only as far as KV-T1 goes; KV-T1 carries no blank parameter.
- **The SigV4 service name `ses` for SES v2, and SES's error location**: NOT ESTABLISHED in R-0; not tested by me.
- **The pin results** under `verify_reply`'s `-queryfile` form, under CI's OpenSSL 3.0.13, and for a live Sectigo token today.
- **The held commit `4b28f9a3`'s file list.** Not opened; only main's records were read.
- **The measured `asyncio.wait_for` bound under CI's transitive anyio and starlette versions.**
- **Every seconds figure, every σ outcome and every first red**, beyond my drives of B1's σ and the dry run. No `test_wire_*` module exists to run.
- **The fire's stand-up by REHEARSAL's literal commands** (the psql loop, uvicorn, curl). I drove the equivalent test-helper path only.
- **Whether a real SNS SubscriptionConfirmation follows the topic's `SignatureVersion`** (v2 §9).

## Closure

- **Container.** `spine-intake-test-pg-4743` was created by `db_util.start_db()` for the dry run and removed by `db_util.stop_db()` (`container removed`). Afterwards `docker ps -a … | grep -c 4743` → `0` and `docker volume ls … | grep -c 4743` → `0`. No process of mine remains.
- **Scratch worktree.** Back at `aec4670ba83f…`, with 0 status lines (ignored files included), then removed with `git -C W2 worktree remove --force`, `remove rc=0`; `worktree list | grep -c 4743` → `0`. The in-memory patch to `app.py` was reverted with `git checkout` after each drive, with 0 status lines each time.
- **Written, only under `<S>/4743/probe/`:** `v2_apply.py`, `v2_drive.py`, `v2_urls.py`, `v2_twilio.py`, `wrap_detach.py`, `waitfor.py`, `w0_rule.py`, `shards5.py`, `fire_dryrun.py`, `j1_r17.py` (r17's journey 1, extracted), `dotenv_all.txt`, `dotenv_code.txt` and `tsa/r46cross.pem` (a public certificate from the captured token).
- **Twilio's example vector.** `v2_twilio.py` holds Twilio's published example token and numbers, from R-0. They stay in my scratch; nothing was committed.
- **The harness refused nothing.**
- **Walls.** No walled path and no `.env` opened, no key value printed, fictional data only.
- **The slip.** My v1 truncated-read error is disclosed in Basis.

SAFE
