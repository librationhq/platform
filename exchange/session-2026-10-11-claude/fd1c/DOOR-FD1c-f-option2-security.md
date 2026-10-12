*Saved verbatim by the orchestrating hand from worker 4942's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:53 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4942: security review of the FD1c rescue at `e31361ace`

I found no way to abuse the rescue path. The pinned tip is `e31361ace3ad5c98b1fcc892747d4d236453735f`. `git status --porcelain --ignored` printed 0 lines before and after my runs.

**How I tested:** I ran probes against the real app and PostgreSQL. I used `python3 -P` with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4942`, one probe file per run, from scratch under `/private/tmp/claude-501/…/4942`. For the before/after comparison I also ran them on `410cb41a0`, from a `git archive` copy in scratch. Scratch is deleted. Container count for 4942 at the end: `0`.

**1. Reflection.** The escaping function is `escaped` (`member_front_door.py:85-86`, `html.escape(..., quote=True)`). It is used at :296 and :298 (the form) and :269 (`readonly_words`). The posted csrf token is never echoed; the form gets the server's new challenge. Fresh form, status 200:
```
<textarea id='content_text' …>&lt;/textarea&gt;&lt;script&gt;alert(1)&lt;/script&gt;&lt;textarea&gt;  ‮</textarea>
<input … id='reporter_ref' … value='&#x27; onmouseover=&#x27;alert(1)&#x27; x=&#x27;&quot;&gt;'>
<input … id='occurred_at' … value='javascript:alert(1)//&quot; onmouseover=&quot;alert(2)'>
```
Read-only 503 (cap closed): `<textarea readonly>&lt;/textarea&gt;&lt;script&gt;…` and `<textarea readonly>&#x27; onmouseover=&#x27;alert(1)…`.

Other payloads:
- double-%-encoding comes back as the text `'%3Cscript%3E'`;
- NUL, and a 20,001-character field, come back as `''`;
- overlong UTF-8, a lone surrogate, field names `values` or `attempt`, and a duplicated field all get `400` with no echo;
- a JSON body with `"\ud800"` or `"\u0000"` comes back as `''`.

No field ever becomes an href. Every page carries the CSP header (`page()` :251-253).

**2. Origin.** Both checks compare strings exactly against `ctx.origin`: `transport` (:110) and the rescue (:464). Results:
- `exact (200, set-cookie, form, echo)`;
- 403 with no cookie, form or echo for: `null`, a trailing `/`, `:443`, `http`, a subdomain, upper case, a foreign origin (`https://evil.example.com`), no Origin, Referer only, and two Origin headers with the foreign one first;
- two Origin headers with the exact one first: `200`. A browser cannot send that; see A2.

A foreign site cannot cause a pre-filled form.
- **Unbound deployment:** an oversize body gets `503` (not 413), so the body is never read. The maker's claim holds.
- **`stop_and_wait`:** cookie-less oversize `413`, cookie-less normal `503` with the words read-only, own cookie `503`, rows delta `0`.

**3. Cookie binding.** The verifier is HMAC-SHA256 keyed by the 32-byte cookie secret (`secrets.token_bytes`, `web_attempts.py:526`). It covers tenant, attempt, protocol, binding, key_id, generation, nonce and issued_at (:124-130). Only the verifier is stored. Results:
- forged cookie on a COMMITTED attempt: `(200, True, True, True)`, the committed id is not in the body, report counts are unchanged, the row stays `COMMITTED`;
- a committed attempt's cookie on a live attempt: rescued, and the live row stays `ISSUED`;
- an attempt's own cookie with changed words: `409`, no form;
- own cookie on a COMMITTED attempt after its clock expired: `503`, no form.

Making a dead row look committed would require that row's secret.

**4. Enumeration.** For JSON and for no-Origin requests, all six cases give `403 4b816c632fe49e97 948`. The six cases: row gone, wrong cookie on a live, a committed and a nonexistent attempt, and no cookie on a live and a nonexistent attempt. On the rescue path, with the fresh id and csrf normalised, all six give `200 7b1c18a31448d5dc 1902`. Median times over 15 runs: JSON 8.24–8.60 ms, rescue 21.73–22.20 ms. A closed cap shows as a 503, which `GET /report` also shows (`503`).

**5. Issuance.** `rescued()` calls the same `attempts.issue(conn, ctx.tenant_id, ctx.authority)` as `report_entry` (:392 against :355). So the cleanup, worker_ready, both clocks, the advisory lock, the cap (:523) and the generation all apply. No middleware or rate limiter exists for either path (`git grep add_middleware|limiter` finds nothing in the API). With the limit set to issued+1: first rescue `200`, rows +1; second rescue `503`, rows +0, words read-only; then `GET /report` `503`, rows +0.

**6. Body before cookie.** Cookie-less requests: oversize `413`, `text/plain` `415`, `charset=latin1` `415`, no csrf `403`, rows delta `0`. The same requests on `410cb41a0`: all `403`, rows `0`. So cookie-less requests now cost a body read of up to 262,144 bytes, and with the exact Origin, one issuance. Both costs were already reachable before: the old code read the body for any well-formed fabricated cookie (:93-103 checks format only), and `GET /report` issues an attempt with nothing at all.

**7. Storage and logs.** Requests: a rescued POST, a cookie-less POST, a POST with the cap closed, and a JSON POST, statuses `200 200 503 403`. Producer calls `0`, report counts unchanged. The words are `False` in the captured log; the server logged nothing, only the client's request line. The words are `False` in a `pg_dump`. As a positive control, a committed report's words are `True` in the same dump.

**8. Set-Cookie.** Both paths use one function, `attempt_cookie` (:274-277, called at :356 and :396):
```
GET /report: __Secure-member_attempt=<secret>; HttpOnly; Path=/report/attempts/<id>/; SameSite=lax; Secure
rescue     : __Secure-member_attempt=<secret>; HttpOnly; Path=/report/attempts/<id>/; SameSite=lax; Secure
```
Neither sets Max-Age.

**9. Fixation.** The rescue always mints a fresh uuid4 and secret (:526-531).
- An attacker's cookie tossed beside the victim's: the fresh attempt is neither A nor V, its secret differs from A's, V stays `ISSUED`, and the attacker gets `503` on the fresh form.
- A's cookie on V's path: the fresh attempt is not A.
- A cookie-less POST to A: the fresh attempt is not A.

## BLOCKING
**None.**

## Advisory
- **A1. A CLOSED attempt that the person's own cookie proves is offered as "unsent".** I drove it: own cookie after `state='CLOSED'` gives `(200, True, True, True)` with the RESCUE sentence. 0129:72 makes every CLOSED row carry a commit, so this contradicts `AttemptDead`'s own docstring ("Never raised for a commit the request's own cookie proves"). The brief's design does list CLOSED among the rescued cases, which is why this is a behaviour question for 4941 and the hand rather than a blocking finding.
  - Cure: at `web_attempts.py:591`, test `row["state"] in ("COMMITTED", "CLOSED")`.
- **A2. With two Origin headers, `transport` and the rescue read only the first.**
  - Cure: in `transport`, refuse with `AuthorityLost` when `len(request.headers.getlist("origin")) != 1` and Origin is present.
- **A3. The maker's `stop_and_wait` line is incomplete.** It holds for requests with a cookie. A cookie-less request now reads the body, opens a DB connection (:391), and gets 503 with the words echoed, where it used to get 403. Requests with a cookie already opened a connection before the lease (:417), so this is not a new kind of access.
  - Cure: correct the record.
- **A4. A failed rescue issuance is not logged, unlike `report_entry` (:365-367).**
  - Cure: log the same warning with the tenant and the refusal class only.

## Could not verify
- Timing over a real network: I measured in-process only.
- Real-browser Origin behaviour (redirect taint, sandboxed iframes): I reasoned about it but did not drive it.
- Python 3.14 here, not CI's 3.12.
- Cross-subdomain cookie tossing: I simulated it with explicit headers only.

SAFE
