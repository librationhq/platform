# REHEARSAL.md — the full loop, by hand, in one sitting

## Start the fictional campus

From the repository root, with the development dependencies installed
(`.venv/bin/pip install -r road/requirements.txt` and `npm --prefix web ci`),
run this command. It needs Node, OpenSSL 3.x on `PATH` for the verifier,
and a local Docker engine. The launcher uses the Unix socket selected by
your Docker context or
`DOCKER_HOST`, including the default `/var/run/docker.sock`.

```bash
.venv/bin/python -m tools.fictional_journey
```

The command builds the web app and starts the member door, console and workers
on a fresh copy of the migration-seeded Meridian Ridge campus. The browser
and database ports bind to loopback. The model uses a scripted answer for the
report below. The SMS adapter records the one fictional recipient's message
in the terminal. The proof signer uses a temporary local test authority.
Wait for the terminal to print the member and console links before opening them.
Ctrl+C stops the server and workers and discards the temporary authority. The
launcher checks that its database container is gone. If cleanup cannot be
confirmed, it exits with an error and prints a recovery command for the selected
Docker engine. It also saves the command in a private file when possible.

Run the recovery command when Docker is available. A `stop` command retries a
refused stop. An `rm -v` command removes the stopped object and its anonymous
volumes. A `ps` command reads only the run's label or exact container ID. If
creation was interrupted, repeat the label lookup after Docker settles. If a
single full ID remains, use the same engine and ID with `stop`, then `rm -v`
if the object still exists. Multiple matching IDs require identifying the
rehearsal container before acting.

1. Open [the member form](http://127.0.0.1:8000/) and submit
   `Aspen elevator 3 is out of service. The doors stay closed.` Open the
   receipt link to see the report go to the Vertical transport duty desk.
2. Open [the console](http://127.0.0.1:8000/console) and sign in as
   `dean-rivera` with the seeded sandbox password `meridian-sandbox`. In that
   signed-in browser session, copy the report's `card_id` from
   [the console queue API](http://127.0.0.1:8000/api/console/queue), open
   [the console](http://127.0.0.1:8000/console) with `?card=<card_id>`
   appended to its URL, and approve the draft notice with a reason.
3. Read the fictional SMS in the terminal and open its notice link. In the
   console, the case's delivery ladder shows the dispatched delivery and the
   ledger supplies the proof export.
4. With the harness still running, verify the export using the CA path
   printed at startup. Replace both paths with your export and CA paths.

   ```bash
   .venv/bin/python verifier/verify_libration_export.py proof.json --ca /path/to/ca.crt
   ```

The automated journey drives the same member and console API routes via
the app's in-process HTTP client. It pins the test CA and chain head when
checking the console's export with the standalone verifier.

```bash
.venv/bin/python -m unittest -v packages.spine.tests.test_fictional_journey
```

## Original R4(c) walkthrough

**R4(c), frontier council 2026-08-12: *"a human-runnable console
walkthrough."*** This is the same story `packages/spine/tests/test_full_loop_rehearsal.py`
walks every time the oracle runs, done with your own hands: one fictional
incident from a member's report to a sealed proof you can hand a skeptic.

**Every step below is MEASURED against what is built at `0f46c56`** — every
command was run, every quoted sentence was read off the screen. Where a hop
has no surface it says so and hands you the API or the python; it never
sends you clicking at something that does not exist. **Four organs have no
surface at all** — understand + assess/draft (step 3), dispatch (step 5),
the confession wiring (step 6) — and that is the honest shape of the system
today, not a shortcut this document took.

Nothing here can reach a phone. There is no provider, no credential and no
network on the send path; every person, building and number is fictional.

---

## 0 · Stand it up (once, ~2 minutes)

Three processes: a Postgres, the API, the web. Run each from the repo root.

```bash
# ① the database — its own container so a test run cannot eat it
docker run -d --name libration-rehearsal-pg \
  -e POSTGRES_PASSWORD=test -p 5599:5432 "$(python3 road/suite.py image --tree .)"
sleep 8
for f in db/migrations/[0-9]*.sql; do
  docker exec -i libration-rehearsal-pg \
    psql -U postgres -v ON_ERROR_STOP=1 -q < "$f" || break
done
```

```bash
# ② the API (leave it running)
export SPINE_DATABASE_URL="postgresql://postgres:test@127.0.0.1:5599/postgres"
export SPINE_TENANT_ID="00000000-0000-4000-8000-000000000001"
export SPINE_SESSION_SECRET="rehearsal-secret"
python3 -m uvicorn packages.spine.api.app:app --port 8000
```

```bash
# ③ the web (leave it running; vite proxies /api to 127.0.0.1:8000)
npm --prefix web install     # first time only
npm --prefix web run dev
```

```bash
# ④ a fourth shell for the python steps — same three exports as ②,
#    run from the repo root so `packages.spine.*` imports resolve
export SPINE_DATABASE_URL="postgresql://postgres:test@127.0.0.1:5599/postgres"
export SPINE_TENANT_ID="00000000-0000-4000-8000-000000000001"
export SPINE_SESSION_SECRET="rehearsal-secret"
```

Open **http://localhost:5173/**. You should see the member report form with
the **standing safety line above it** — that line is rendered by the root
route, so it stands on every page including the console, by construction.

**Your seat.** The directory (migration `0092`) seeds three fictional
operators on Meridian Ridge — `dean-rivera`, `ops-lead`, `r-okafor` — all
with the sandbox password **`meridian-sandbox`**, written in the open
because this is a sandbox and a shipped default secret would be a forgeable
key. Sign in as **`dean-rivera`**.

> **THE SIGN-IN HAS TWO POSTURES SINCE ARC-η (the T1 IdP crossing, founder
> ruling C3-1c), and this walkthrough runs the first one.** The shell you
> exported above sets no `SPINE_OIDC_*` variables, so **no identity provider
> is configured**: the sandbox password is the sign-in, exactly as written
> above, and `GET /api/console/session/oidc/start` answers `503 — no identity
> provider is configured for this deployment`. The moment all three of
> `SPINE_OIDC_ISSUER`, `SPINE_OIDC_CLIENT_ID` and `SPINE_OIDC_CLIENT_SECRET`
> are in the environment, the posture flips: **the password door refuses
> `410`** with a sentence naming the crossing, the console's sign-in card
> renders that sentence with a link to `/api/console/session/oidc/start`
> instead of the form, and a seat is reached only by an ID token whose `sub`
> matches a row's `oidc_subject` (migration `0099` — seeded with nothing, so
> every seat must be granted its subject deliberately). Neither posture is
> ever pretended: the crossing says it is unwired rather than half-working,
> and the retirement says it is retired rather than "try again". The curl
> recipes below are the unconfigured posture's; under a live IdP the cookie
> jar is filled by a browser walking the crossing, not by a password POST.

---

## 1 · A member reports · **the form at `/`**

Type a report into the member form and submit. Something like:

> *The whole hall lost power tonight and the outlets in every room are dead.*

**What you should see:** the form accepts it and tells you it was received.
The safety line never moves. If the understanding provider's breaker were
open, the server's answer would carry `safety_line_elevated: true`, but the
form would show you nothing more: no web page renders the elevated 911 line
yet (the capability ledger's G-A14-f).

**What just happened, honestly:** the server recorded the channel and the
tier *it could witness* — `member_web` and `unverified`. It did not take
your word for either; a body that asserts a tier is refused outright. A
card exists now, at `received`.

---

## 2 · Find the card · **API, no screen**

There is no queue list on the console yet. `GET /api/console/queue` is
built and unwired (`ConsoleShell.tsx` says so in its own comment), so read
it with curl:

```bash
curl -s localhost:8000/api/console/queue \
  | python3 -c "import json,sys; r=json.load(sys.stdin)['rows'][0]; \
print('export CARD='+r['card_id']); print('export REPORT='+r['report_id'])"
```

Run the two `export` lines it prints — the rest of the sitting uses `$CARD`
and `$REPORT`, and the python blocks below read them from the environment,
so they must be **exported**, not just set.

---

## 3 · The machine understands, routes, assesses and drafts · **no surface**

**This is the honest gap.** Four organs run here and none of them has a
route or a screen: the understanding pipeline, the router, the impact
assessment and the notice draft. There is nothing to click. Run this
block — it is the same seam the standing witness drives, with a stubbed
confident model call so you need no API key:

```bash
python3 - <<'PY'
import os, psycopg
from datetime import datetime, timedelta, timezone
from packages.spine.walk import understand_and_route
from packages.spine.notify.draft import assess_and_draft
from packages.spine.understand.contracts import STEPS
from packages.spine.understand.health_store import DbProviderHealth

T = os.environ["SPINE_TENANT_ID"]; DSN = os.environ["SPINE_DATABASE_URL"]
CARD = os.environ["CARD"]
NOW = datetime.now(timezone.utc) - timedelta(hours=1)
HALL, ANNEX, DESK = "space-reh-hall", "space-reh-annex", "seat-reh-desk"
conn = psycopg.connect(DSN, autocommit=True)
with conn.cursor() as cur:
    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
    cur.execute("SELECT release_id FROM spine.ontology_types "
                "WHERE kind='edge' LIMIT 1")
    onto = cur.fetchone()[0]
    cur.execute("INSERT INTO spine.releases (release_id,kind,ratified_by,"
                "ratified_at,note) VALUES ('reh/v1','graph','founder',"
                "'2026-08-12','the rehearsal campus') ON CONFLICT DO NOTHING")
    cur.execute("INSERT INTO spine.graph_releases (tenant_id,release_id,"
                "ontology_release,compiled_from) VALUES (%s,'reh/v1',%s,"
                "'{\"source\":\"rehearsal\",\"ingestion_run\":\"r4c\"}') "
                "ON CONFLICT DO NOTHING", (T, onto))
    for n, k, l in ((HALL,'space','Rehearsal Hall'), (ANNEX,'space','Annex'),
                    (DESK,'duty_seat','Facilities Desk')):
        cur.execute("INSERT INTO spine.graph_nodes (tenant_id,release_id,"
                    "ontology_release,node_id,node_type,label,epistemic_class,"
                    "provenance) VALUES (%s,'reh/v1',%s,%s,%s,%s,"
                    "'asserted_fact','{\"source_document\":\"plan.pdf\"}') "
                    "ON CONFLICT DO NOTHING", (T, onto, n, k, l))
    cur.execute("INSERT INTO spine.graph_edges (tenant_id,release_id,"
                "ontology_release,edge_type,src_node,dst_node,epistemic_class,"
                "provenance,attrs) VALUES (%s,'reh/v1',%s,'route_to',%s,%s,"
                "'asserted_fact','{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}') "
                "ON CONFLICT DO NOTHING", (T, onto, HALL, DESK))
    for i, ref in enumerate(["reh-wren", "reh-okafor", "reh-nadia"]):
        cur.execute("INSERT INTO spine.memberships (tenant_id,member_ref,"
                    "entity_ref,relation,valid_from,source,as_of,mirrored_at)"
                    " VALUES (%s,%s,%s,'residence',%s,'sis.housing',%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (T, ref, HALL, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        cur.execute("INSERT INTO spine.member_contacts (tenant_id,member_ref,"
                    "channel,endpoint,source,as_of,mirrored_at) VALUES "
                    "(%s,%s,'sms',%s,'sis.contacts',%s,%s) "
                    "ON CONFLICT DO NOTHING",
                    (T, ref, f"+155501{50+i}", NOW - timedelta(hours=1), NOW))
    # the resident who DECLARED this building blocks her — §5.5's most-at-risk
    cur.execute("INSERT INTO spine.declared_dependencies (tenant_id,"
                "member_ref,target_ref,target_kind,relation,placed_at) VALUES "
                "(%s,'reh-wren',%s,'space','depends on it',%s)",
                (T, HALL, NOW - timedelta(days=5)))
    # …and the resident who texted STOP, months ago
    cur.execute("INSERT INTO spine.channel_suppressions (tenant_id,channel,"
                "endpoint,suppressed,source,as_of) VALUES "
                "(%s,'sms','+15550152',true,'sms_stop',%s)",
                (T, NOW - timedelta(days=60)))

def confident(step):
    b = {"rationale": "because", "confidence": 0.9}
    return {"u1": {**b, "campus_relevant": True, "emergency_like": False,
                   "person_implicating": False},
            "u2": {**b, "leaf": "utility.electric_power"},
            "u3": {**b, "graph_release_ref": "reh/v1", "candidates": [
                {"entity_ref": HALL, "rank": 1, "score": 0.95},
                {"entity_ref": ANNEX, "rank": 2, "score": 0.20}]},
            "u4": {**b, "urgency": "elevated", "safety_adjacent": False,
                   "person_implicating": False},
            "u5": {**b}, "u6": {**b},
            "u7": {**b, "issue_description": "the hall lost power"},
            "u8": {**b}}[step]

w = understand_and_route(
    conn, tenant_id=T, card_id=CARD, call=lambda s, p, o: confident(s),
    prompts={s: f"prompt for {s}" for s in STEPS},
    input_refs=[f"report:{os.environ['REPORT']}"],
    model_for=lambda s: ("stub-model", "v0"),
    taxonomy_release="issue-taxonomy/v0", calendar_window="business_hours",
    now=NOW, health=DbProviderHealth(lambda: psycopg.connect(DSN, autocommit=True)))
d = assess_and_draft(conn, tenant_id=T, card_id=CARD, entities=w["entities"],
                     owner_ref=w["outcome"].owner_ref, now=NOW)
print("ROUTED TO:", w["outcome"].owner_ref)
print("NOTICE:", d["notice_id"], "· RECIPIENTS:", d["recipient_count"])
PY
```

**What you should see printed:** `ROUTED TO: seat-reh-desk` and a notice
with **3 recipients**. Export the notice id: `export NOTICE=<the uuid>`.

**The covenant to notice:** the notice is a **`draft` with no approver**.
The machine computed who is affected and stopped. It never approves its own
draft — there is no code path by which it can.

---

## 4 · The case room and the hold-to-sign · **the console**

Open **http://localhost:5173/console?card=$CARD** (paste the real id).

**What you should see, top to bottom** (verbatim from a real run):

- the standing safety line, above everything: *"Emergency? Call 911 now, or
  Campus Safety at 555-0199 (demo). This page never waits on AI for an
  emergency."* It is rendered by the root route, so it is on this screen by
  construction, not by anyone remembering to put it there;
- an amber **`SANDBOX`** strip — *non-production · every person and place is
  fictional · nothing here can reach a phone*;
- the masthead reading **`no operator signed in`**;
- the **last-inch panel**, showing an amber admission rather than a calm
  empty page: *"the last inch could not be read from this seat — no operator
  is signed in — the last inch names an unreached person, so it answers only
  to a witnessed seat."* It refuses to say "nobody is unreached" when what it
  means is "I was not allowed to look";
- the **sign-in form**;
- the **case room**: `draft` · Owner `seat-reh-desk` · Approved by *"not yet
  — no human has signed this notice"* · Expiry *"none recorded"*
  (`assess_and_draft` sets none, and the surface says so rather than
  inventing a date) · Delivery *"Nothing has been dispatched for this notice
  yet."* · and *"Recipient identities are withheld from this seat — you act
  on the audience, not the person"*;
- the **Approve this notice** panel, reading *"Asking is free; acting signs
  your name. Sign in to approve this notice."* — signed out, there is no
  button at all, not a disabled one;
- **the ledger**, refusing for now: *"no sealed record is readable for that
  card from this seat — it may not exist, may belong to another campus, or
  may have nothing sealed yet. This refusal does not say which,
  deliberately."*;
- and the rail: **`Sends: open`**, with *"Asking is free; acting signs your
  name. Sign in to move this switch."*

**Sign in** as `dean-rivera` / `meridian-sandbox`. The masthead becomes
*Meridian Ridge University (synthetic) · Dean Rivera*, and the sign panel
grows a button.

> **Reload the page after signing in.** The last-inch panel fetches once, on
> mount, so until you reload it still shows the signed-out admission. After
> the reload it reads §7.1's calm: *"No one is unreached — every notice's
> audience has been reached, or its last inch is already worked."*

**Now hold the button.** Type a reason (*the outage affects every Rehearsal
Hall resident*), then press and **hold**. The ring fills over **900ms**.
Release early and nothing is committed — that is the point of the hold; it
is deliberation time, not decoration.

**Read what is written around that button before you press it:**

> **Hold to sign** · signs Dean Rivera · reason required · sealed
> **3 phones will ring. The hold is the weight.**
> *a to-be-reached count — the audience this signature binds, never a
> delivery*

That is the whole covenant in three lines. The number is the **real**
`recipient_count` of the snapshot your signature is about to bind — the
console and the approval read it through one query, so they cannot drift
apart — and the caption refuses to let you read it as a delivery.

**After the hold:** the triad fills in with **your** name, your reason and
the time, and the state moves to `notice_active`. That name did not come
from the page. The body sent carries a reason and nothing else — there is
no field on that screen that could name an approver — and the server took
the name off your signed cookie.

---

## 5 · The wire · **no surface**

No send worker runs and no route drives one. Drive it by hand:

> *Dated note, 2026-09-24 (N2b, ruling 71): every seam now declares `wire`. Add `wire = "fake"` inside the `class Wire:` below before running this block, or `run_send` refuses the seam by name; a refused notice is left `dispatching` with its rows `queued`, and `resume_send` drives them. The block itself is kept as measured.*

> *Correction, later on 2026-09-24 (N2c; door 4464 A4): with N2c the seam refusal comes BEFORE the fence, so a refused block leaves the notice `approved` and its item `pending` — nothing is left `dispatching` and the `resume_send` sentence above no longer applies. With `wire = "fake"` added, the frozen leg prints exactly the documented refusal and the lifted leg sends.*

```bash
python3 - <<'PY'
import json, os, psycopg
from packages.spine.notify.send import run_send
from packages.spine.notify.sms import SendRefused
T = os.environ["SPINE_TENANT_ID"]; NOTICE = os.environ["NOTICE"]
class Wire:                       # the only wire in this repo
    def __init__(self): self.sent = []
    def send(self, *, endpoint, body, client_ref):
        if endpoint == "+15550150":          # the carrier refuses this number
            raise SendRefused("the carrier refused this number")
        self.sent.append(endpoint); return f"SM-{client_ref[:8]}"
conn = psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)
with conn.cursor() as cur:
    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
    cur.execute("INSERT INTO spine.outbox (tenant_id,side_effect_type,"
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id", (T, json.dumps({"notice_id": NOTICE})))
    outbox = str(cur.fetchone()[0])
w = Wire()
print(run_send(conn, tenant_id=T, outbox_id=outbox,
               claimant="rehearsal", adapter=w))
print("BYTES WENT TO:", w.sent)
PY
```

**What you should see:** `'accepted': 1, 'failed': 1, 'suppressed': 1`, and
the bytes going to **exactly one number** — `+15550151`.

Now **reload the console**. The case room's **Delivery** ladder reads, in
its own words:

> `1 on sms` — **presumed · the wire proves gateway_accepted, no more —
> never a read · no human has confirmed it**
> `◦ 1 sms` — **the endpoint said STOP — honored ahead of the roster**
> `✕ 1 sms` — **failed · did not reach the channel**

Three people, three different truths, and not one of them says "delivered".
The accept is the ceiling sms can prove; the STOP is honored *ahead of the
roster* and recorded rather than dropped; the refusal is `failed` and never
dressed up.

---

## 6 · The confession · **no surface**

The guidance was wrong and it harmed people. A named human says so, and the
correction is sealed into the chain; the apology is then bound to exactly
the people that human named — and it is the one class of message that will
**not** ride past a member's STOP.

> *Dated note, 2026-09-24 (N2b, ruling 71): every seam now declares `wire`. Add `wire = "fake"` inside the `class Wire:` below before running this block, or `run_send` refuses the seam by name; a refused notice is left `dispatching` with its rows `queued`, and `resume_send` drives them. The block itself is kept as measured.*

> *Correction, later on 2026-09-24 (N2c; door 4464 A4): with N2c the seam refusal comes BEFORE the fence, so a refused block leaves the notice `approved` and its item `pending` — nothing is left `dispatching` and the `resume_send` sentence above no longer applies. With `wire = "fake"` added, the frozen leg prints exactly the documented refusal and the lifted leg sends.*

```bash
python3 - <<'PY'
import json, os, psycopg
from datetime import datetime, timedelta, timezone
from packages.spine.notify.correction import issue_correction
from packages.spine.notify.confession import (authorize_confession_send,
                                              confession_reach)
from packages.spine.notify.send import run_send
from packages.spine.store.fold import fold_staging
T = os.environ["SPINE_TENANT_ID"]; CARD = os.environ["CARD"]
NOTICE = os.environ["NOTICE"]
conn = psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)
with conn.cursor() as cur:
    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
fold_staging(conn, tenant_id=T)
with conn.cursor() as cur:
    cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s AND "
                "card_id=%s AND literal='notice.approved' ORDER BY seq "
                "LIMIT 1", (T, CARD))
    approved = str(cur.fetchone()[0])
issue_correction(conn, tenant_id=T, card_id=CARD, corrects_event_id=approved,
                 corrects_notice_id=NOTICE, actor_ref="dean-rivera",
                 reason="the notice named the wrong wing; residents were "
                        "sent toward the closed stair",
                 harmed_recipients=["reh-nadia", "reh-okafor"])
fold_staging(conn, tenant_id=T)
with conn.cursor() as cur:
    cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s AND "
                "card_id=%s AND literal='correction.issued' ORDER BY seq "
                "DESC LIMIT 1", (T, CARD))
    correction = str(cur.fetchone()[0])
c = authorize_confession_send(
    conn, tenant_id=T, card_id=CARD, correction_event_id=correction,
    expiry=datetime.now(timezone.utc) + timedelta(days=2))
class Wire:
    def __init__(self): self.sent = []
    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint); return f"SM-{client_ref[:8]}"
with conn.cursor() as cur:
    cur.execute("SELECT outbox_id FROM spine.outbox WHERE tenant_id=%s AND "
                "payload_ref->>'notice_id'=%s", (T, str(c)))
    outbox = str(cur.fetchone()[0])
w = Wire()
run_send(conn, tenant_id=T, outbox_id=outbox, claimant="confessor", adapter=w)
print("THE APOLOGY WENT TO:", w.sent)
print("PER HARMED PERSON:", {m: v["outcome"] for m, v in
      confession_reach(conn, tenant_id=T, notice_id=c)["harmed"].items()})
PY
```

**What you should see:** the apology goes to **`['+15550151']`** — and the
tally reads `reh-okafor: reached`, **`reh-nadia: suppressed`**.

**This is fork #3, ruled 2026-08-12.** The confession is classed
`safety_adjacent` at the `urgent` floor, which puts it *inside* the band
that overrides a member's opt-out — and it refuses anyway. A harm
correction never transmits through a STOP. The obligation does not vanish
with the message: it opens a task, and a named human carries the apology by
hand. The machine binds its own power exactly where it feels most
righteous.

Reload the console: the case room now shows the confession linked to the
notice it corrects, and the harmed person still named.

---

## 7 · The last inch, and closing it · **the console**

Open the sweep that turns unreached people into work a human can see:

```bash
python3 -c "
import os, psycopg
from packages.spine.notify.restore_reach import open_restore_reach_tasks
c = psycopg.connect(os.environ['SPINE_DATABASE_URL'], autocommit=True)
c.cursor().execute(\"SELECT set_config('app.tenant_id',%s,false)\",
                   (os.environ['SPINE_TENANT_ID'],))
for t in open_restore_reach_tasks(c, tenant_id=os.environ['SPINE_TENANT_ID']):
    print(t['member_ref'], t['reason'], 'high_need' if t['high_need'] else '')
"
```

**Reload the console.** The **last-inch panel stands first**, above
everything, headed **`2 unreached · a named human is owed`**:

- **`reh-wren` is at the top, flagged `high need · unreached`.** She is the
  resident who declared that this building blocks her; her carrier refused
  her number. The most-at-risk person the machine failed to reach is the
  first weight your seat meets. The amber is *attention, never alarm* —
  nothing here is red;
- her reason reads **`channel_failed`**, not a clock running out. A human
  walking the last inch is owed the difference;
- `reh-nadia`'s row explains itself: *"their endpoint is suppressed, and
  they are still owed this notice on another handle — the obligation
  survives the suppression."* If you ran step 6 she is there twice — once
  for the notice, once for the apology she never got.

**Open a private window** (do NOT sign out — steps 7–9 need your seat) and reload there: the panel shows the
amber admission and no names at all. This read is gated because it names a
person, and that and the export (C2-3) are the two console reads that are.

**Now close one.** On `reh-wren`'s row, type a reason —

> *knocked on the door; spoke with her in person and gave her the guidance*

— and **hold, 900ms**, the same ceremony as the approval. Read the button's
own words first:

> **Hold to close the last inch** · closed by Dean Rivera · reason required
> · sealed
> **One person comes off the last inch. The hold is the weight.**
> *your claim to have reached them — never a delivery the wire proved*

The row drops off the queue.

**Read what got recorded, and what did not.** The sealed word is
`restore_reach.resolved` — **the task is closed**. It does not say she was
confirmed reached, and neither does the button's note. No wire proves a
knock on a door; a human asserts it, which is exactly why your name is on
it. Close it a second time and the answer is a refusal, verbatim:

> *restore-reach task '…' was already closed at 2026-08-12T23:20:36Z by
> 'dean-rivera' — the last inch is walked once, and a second closing would
> record a walk that did not happen*

---

## 8 · The gravest switch · **the console rail**

Draft and sign a follow-up notice (the repair window) so there is a real
send waiting:

```bash
python3 - <<'PY'
import json, os, psycopg
from datetime import datetime, timedelta, timezone
from packages.spine.notify.draft import assess_and_draft
T = os.environ["SPINE_TENANT_ID"]
c = psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)
with c.cursor() as cur:
    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
d = assess_and_draft(c, tenant_id=T, card_id=os.environ["CARD"],
                     entities=["space-reh-hall"], owner_ref="seat-reh-desk",
                     now=datetime.now(timezone.utc) - timedelta(hours=1))
with c.cursor() as cur:
    cur.execute("INSERT INTO spine.outbox (tenant_id,side_effect_type,"
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T, json.dumps({"notice_id": d["notice_id"]})))
    print("export NOTICE=" + d["notice_id"])
    print("export OUTBOX=" + str(cur.fetchone()[0]))
PY
```

Run the two `export` lines it prints.

Reload the console, sign the follow-up in the case room (900ms hold), then
look at the **rail on the right**: the `Sends` row.

**Throw the switch.** Uncover it, type a reason —

> *a burst main in the west quad — stop every send until the crews report*

— and hold. **The ring fills over 3000ms**, not 900. This is the gravest
control in the product and it costs you three full seconds of holding.

**What you should see:** the strip flips to **FROZEN**, naming **you**,
your reason and the time.

**Now prove the switch is real:**

> *Dated note, 2026-09-24 (N2b, ruling 71): every seam now declares `wire`. Add `wire = "fake"` inside the `class Wire:` below before running this block, or `run_send` refuses the seam by name; a refused notice is left `dispatching` with its rows `queued`, and `resume_send` drives them. The block itself is kept as measured.*

> *Correction, later on 2026-09-24 (N2c; door 4464 A4): with N2c the seam refusal comes BEFORE the fence, so a refused block leaves the notice `approved` and its item `pending` — nothing is left `dispatching` and the `resume_send` sentence above no longer applies. With `wire = "fake"` added, the frozen leg prints exactly the documented refusal and the lifted leg sends.*

```bash
python3 - <<'PY'
import os, psycopg
from packages.spine.notify.send import run_send
from packages.spine.notify.dispatch import EpochStale
T = os.environ["SPINE_TENANT_ID"]
class Wire:
    def __init__(self): self.sent = []
    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint); return "SM-x"
c = psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)
with c.cursor() as cur:
    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
w = Wire()
try:
    run_send(c, tenant_id=T, outbox_id=os.environ["OUTBOX"],
             claimant="frozen", adapter=w)
    print("!! THE SEND WENT THROUGH A LIVE FREEZE")
except EpochStale as e:
    print("REFUSED:", e)
print("BYTES WENT TO:", w.sent)
PY
```

It raises `EpochStale` and the refusal names the switch:
**`the tenant send FREEZE is live (§5.6.3's kill switch): no wire proceeds
while it holds`**. `BYTES WENT TO: []`. Nothing left the campus.

**Lift it** — the same ceremony reversed, another 3000ms hold and another
typed reason (*the main is capped and the crews are clear*). The lift is a
**new episode, never an erasure**: both stand in the log, in order, each
with its own human and reason. Re-run the block above: it prints
`BYTES WENT TO:` with two numbers — everyone but the member who said STOP.

---

## 9 · The proof · **the console, then the API**

**Look at the ledger panel on the console first** — it is a screen, not a
curl. After a fold it reads:

> **The ledger** — *chain verified 04:55 · 22 entries · 0 breaks*
> *this walk checked canonical + chain, genesis-rooted, over the campus's
> whole chain — it did not check merkle, timestamp, coverage, which need the
> export and a CA you pin out of band.*

(`04:55` is the clock from the run this was read off; yours will be your
own, and the entry count is whatever your sitting has folded.)

Then every entry in plain language: *`report.received` — act of
wren@example.edu*, *`understand.step_completed` — by … · a model run*,
*`notice.approved` — act of dean-rivera*, *`restore_reach.opened` — by
notify.restore\_reach · a system job*. **A surface that tells you exactly
which layers it did and did not check is the whole posture of this product
in one caption.**

At the bottom of that panel is **`Export sealed proof`** — a plain link the
browser downloads, *"a file a skeptic verifies offline — no database, no
trust in us."* **It 404s until the card is anchored**, with the same flat
refusal the ledger showed before anything was sealed. So anchor it first.

A sandbox has no production TSA, so mint a local one — this is
`test_full_loop_rehearsal.py::_generate_local_tsa`, verbatim, and the CA it
writes is what you pin as the skeptic:

> *Dated note, 2026-09-24 (door 4460 A2): this recipe issues one-day certificates. A sitting, an export verification or a standing worker that crosses 24 hours then fails every anchor under this authority (`verify_export`'s timestamp layer). For anything longer than a day, mint the authority with `-days 30`; the recipe below is kept as measured.*

```bash
mkdir -p /tmp/rehearsal-tsa && cd /tmp/rehearsal-tsa
openssl req -x509 -newkey rsa:2048 -keyout ca.key -out ca.crt -days 1 \
  -nodes -subj "/CN=Rehearsal TSA CA"
openssl req -newkey rsa:2048 -keyout tsa.key -out tsa.csr -nodes \
  -subj "/CN=Rehearsal TSA"
printf '[ext]\nextendedKeyUsage=critical,timeStamping\n' > ext.cnf
openssl x509 -req -in tsa.csr -CA ca.crt -CAkey ca.key -CAcreateserial \
  -out tsa.crt -days 1 -extfile ext.cnf -extensions ext
printf '[tsa]\nserial=./serial\ncrypto_device=builtin\nsigner_cert=./tsa.crt\ncerts=./ca.crt\nsigner_key=./tsa.key\nsigner_digest=sha256\ndefault_policy=1.2.3.4.1\ndigests=sha256\naccuracy=secs:1\nclock_precision_digits=0\nordering=yes\ntsa_name=yes\ness_cert_id_chain=no\n' > tsa.cnf
printf '01\n' > serial
cd -
```

```bash
python3 - <<'PY'
import os, psycopg
from packages.spine.store.fold import fold_staging
from packages.spine.store.anchor import checkpoint_card, checkpoint_tenant, local_tsa_signer
T = os.environ["SPINE_TENANT_ID"]
c = psycopg.connect(os.environ["SPINE_DATABASE_URL"], autocommit=True)
with c.cursor() as cur:
    cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T,))
fold_staging(c, tenant_id=T)
sign = local_tsa_signer("/tmp/rehearsal-tsa")
print("CARD CHECKPOINT:", checkpoint_card(c, tenant_id=T, card_id=os.environ["CARD"], sign=sign))
# The console reads also sealed events without a card. Cover those in the export.
print("TENANT CHECKPOINT:", checkpoint_tenant(c, tenant_id=T, sign=sign))
PY
```

Reload the console and **click `Export sealed proof`** — the file lands in
your downloads as `libration-proof-<card>.json`. **You must be signed in for
that button to be there at all** (you signed in at step 4 and the seat has not
moved): since the founder's ruling C2-3 (2026-08-13) the export route carries
`Depends(require_operator)`, because the bundle's payloads name people —
`member_ref` rides in every `delivery.endpoint_suppressed`, and the harmed
roster rides in `correction.issued`. Signed out, the ledger withholds the link
and says why — a link is a navigation, so the page would never see the refusal
and could tell you nothing, leaving your browser to show a bare error or to
save the refusal under the proof's own filename.

Or ask the API for the same bytes (it is the identical route; the button is an
`<a download>` over it) — the shell needs its own seat, so sign in once into a
cookie jar and ask with it:

```bash
curl -s -c /tmp/rehearsal-cookies -X POST \
  localhost:8000/api/console/session/login \
  -H 'content-type: application/json' \
  -d '{"handle":"dean-rivera","password":"meridian-sandbox"}' > /dev/null
curl -s -b /tmp/rehearsal-cookies \
  "localhost:8000/api/console/cards/$CARD/export" > /tmp/proof.json
python3 - <<'PY'
import json
d = json.load(open("/tmp/proof.json"))
print(len(d["events"]), "events ·", len(d["checkpoints"]), "checkpoint(s)")
for e in d["events"]:
    print(f'  {e["seq"]:>3} {e["literal"]:<32} {e["actor_type"]:<11} '
          f'{e["actor_ref"]}')
PY
```

**What you should see** — `41 events · 1 checkpoint(s)`, and the whole
sitting in one chain, in order (this is a real run of this document):

```
  1 report.received                human      wren@example.edu
  2 understand.step_completed      ai_run     <run id>        ← ×8, U1-U8
 10 understand.pipeline_completed  system_job understand.pipeline
 11 route.resolved                 system_job route.resolve
 12 impact.assessed                system_job criteria.assess
 13 notice.drafted                 system_job notify.compose
 14 notice.approved                human      dean-rivera     ← your hold
 15 notice.dispatched              system_job notify.send
 16 delivery.endpoint_suppressed   system_job notify.send     ← the STOP
 17 delivery.state_changed         system_job notify.send     ← ×4
 21 correction.issued              human      dean-rivera     ← the harm
 22 impact.assessed                system_job criteria.assess
 23 notice.drafted                 system_job notify.compose
 24 notice.approved                human      dean-rivera     ← the apology
 25 notice.dispatched              system_job notify.send
 26 delivery.endpoint_suppressed   system_job notify.send     ← R1, refused
 27 delivery.state_changed         system_job notify.send     ← ×2
 29 restore_reach.opened           system_job notify.restore_reach ← ×3
 32 restore_reach.resolved         human      dean-rivera     ← the knock
 33 impact.assessed                system_job criteria.assess ← the follow-up
 34 notice.drafted   … 41 delivery.state_changed
```

**FOUR OF THOSE ROWS MOVED ON 2026-08-13, AND WHY THEY MOVED IS WORTH THE
PARAGRAPH.** Until migration 0096 the fold broke a tie AT RANDOM: events
staged inside ONE transaction all carry `now()`, which is transaction start,
so they tied to the microsecond and the old tiebreak was a random uuid. The
order it picked assigned `seq`, and `seq` is inside the bytes the chain
hashes — so the same sitting could seal a different chain each time it ran.
An earlier copy of this table, printed from a real run, showed `15
delivery.endpoint_suppressed` before `16 notice.dispatched` and — the one
that gives the defect away — **`23 notice.approved` before `24
notice.drafted`, a notice approved before it was written.** That never
happened; the toss said it. The order above is now the order the producers
staged in, every run, on every machine.

*(The counts are the recorded sitting's own — a live run whose hand-driven
steps differ slightly from the automated witness in
`packages/spine/tests/test_full_loop_rehearsal.py`. What 0096 pins is the
ORDER, which is derivable from the code; the number of `delivery.state_changed`
rows depends on how many legs you drive.)*

**Read the actor column — it is the whole covenant in one column.** Every
act a person took carries that person's name: the report carries the
member's own contact, the approvals and the correction and the knock carry
yours. Every act the machine took says `system_job`, and each model call
says `ai_run` with the id of the sealed run behind it. Nothing in that
record claims a human decided what a machine decided, or the reverse.

**Then verify it as a skeptic would** — no database, no trust in any of our
producers, the CA pinned out of band:

```bash
python3 -c "
from packages.spine.proof.export import read_export
from packages.spine.proof.verify import verify_export
r = verify_export(read_export('/tmp/proof.json'),
                  trusted_ca_pem=open('/tmp/rehearsal-tsa/ca.crt','rb').read())
print(r.ok, r.failed_layer, r.detail)
"
```

> `True None 1 anchored card(s); all 41 events covered and verified`

Then change **one character** of any `row_hash` in `/tmp/proof.json` and run
it again: `False chain`. The record cannot be quietly rewritten — not by us
either.

**One thing to know about that file:** it carries the tenant's *whole*
genesis-rooted chain, not just this card's, because a proof that starts
mid-stream cannot prove its own prefix. That means one card id serves the
campus's whole sealed record — which is why C2-3 put the route behind the
seat. **Half of that flag is now decided and half is not:** who may ask is
decided (a witnessed operator, nobody else); how much one card id reaches
is not, and the cure for it is a Merkle consistency proof that lets one
card travel alone, which `proof/export.py` names as its own residual.

---

## Tear down

```bash
docker rm -f libration-rehearsal-pg
rm -rf /tmp/rehearsal-tsa /tmp/proof.json
```

**Every command, output and quoted sentence above was run against
`0f46c56` on 2026-08-12 and is reproduced from that run.** Where this
document says "you should see", it is what it saw.

---

## What you just proved, and what you did not

**Proved, with your own hands:** a machine that assesses and drafts and then
**stops**; a human whose name is on every grave act and comes from a signed
session rather than a field on a page; a count on the screen that is the
count under the signature; a person not messaged recorded as withheld with
her reason; an apology that refuses to ride past a STOP and opens a task
instead; a most-at-risk person surfacing first; a last inch closed by a
name and sealed as a **claim, not a receipt**; a campus-wide stop that a
real send actually obeys; and a chain a stranger can verify without us.

**Not proved, and named so it is owed:**

- **four organs have no surface** — understand, assess/draft, dispatch and
  the confession wiring — and you drove all four from python. That is the
  largest gap between this walkthrough and a product;
- **no queue list**: `GET /api/console/queue` is built and unwired, so
  finding a card is a curl;
- **no send worker and no cron**: every dispatch and every sweep in this
  sitting was a hand call;
- **no anchoring surface**: the export button exists and is real, but
  nothing in the console folds or checkpoints, so the button 404s until you
  run the python for it;
- **the freeze you threw was refused at the epoch fence.** The inner
  delivery-row fence in `send.py::_move` is a second layer this path never
  reaches; it has its own witnesses (`test_console_freeze.py`,
  `test_send_worker.py`) and you did not exercise it here;
- **the understanding step ran against a stubbed model**, not a real
  provider — the eight `ai_run` entries in your chain are sealed records of
  a stub.
