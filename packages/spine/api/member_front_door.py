"""Native member form and protected receipt routes, registered before the SPA.

The trusted mount selects campus and origin; headers/JSON never select tenancy.
Only the explicitly bound attempt authority can issue or admit.
"""
from __future__ import annotations

import html
import json
import logging
import re
from dataclasses import dataclass
from datetime import datetime
from urllib.parse import unquote_to_bytes, urlsplit

from fastapi import Request
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pydantic import ValidationError

from packages.spine.intake import web_attempts as attempts
from packages.spine.reasons import has_visible_character

MAX_BODY = 262144
FIELDS = frozenset(("csrf_token", "content_text", "reporter_ref", "occurred_at"))
LIMITS = {"csrf_token": 1024, "content_text": 20000,
          "reporter_ref": 320, "occurred_at": 64}
REASONS = {
    "content_text": "Enter a report of no more than 20,000 characters using supported text.",
    "reporter_ref": "Use a contact reference of no more than 320 supported characters.",
    "occurred_at": "Use an ISO date and time, or leave this field empty.",
}
LABELS = {"content_text": "What happened?",
          "reporter_ref": "Contact reference (optional)",
          "occurred_at": "When it happened (optional)"}
# FD-1 web's help, with its numbers as tel: links (fictional demo register).
# Ruling 201: no sentence here is seated, so each renders beside the mark,
# and only a synthetic campus can be bound (api/app.py).
# ponytail: one fixed fictional help for every page; a seated, per-campus
# help is the founder's words-to-seat file, read by real activation.
HELP = ("<p><strong>Emergency? Call <a href='tel:911'>911</a> now.</strong> "
        "Then, if you can, call Campus Safety at "
        "<a href='tel:555-0199'>555-0199 (demo)</a>. A person answers those "
        "numbers.</p><p>This page never waits on AI for an emergency. A "
        "receipt does not confirm help or human response. To report "
        "something that is not an emergency by phone, call Campus "
        "Facilities at <a href='tel:555-0100'>555-0100 (demo)</a>.</p>")
MARK = "<p><small>DRAFT — not seated</small></p>"
# Door 4897's B2, option 2: the lead above the words a dead attempt's POST
# gives back in a fresh form, and the 503 page's lead when no form can open
# (the hand's wording; each true whether or not an earlier send landed).
RESCUE = ("<p>Your draft could not be sent from that page. If you already have a "
          "receipt for it, it was received. Otherwise your words are below, "
          "unsent: check them and send again.</p>")
RESCUE_CLOSED = ("<p>Your draft could not be sent from that page, and a new form "
                 "cannot open right now. If you already have a receipt for it, it "
                 "was received. Otherwise your words are below, unsent: copy them "
                 "somewhere safe and send them later from the report page.</p>")
HEADERS = {
    "Cache-Control": "private, no-store",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Content-Security-Policy": "default-src 'none'; base-uri 'none'; object-src 'none'; "
        "frame-ancestors 'none'; form-action 'self'; script-src 'self'; "
        "script-src-attr 'none'; style-src 'self'; style-src-attr 'none'; "
        "img-src 'self'; connect-src 'self'",
}


@dataclass(frozen=True)
class TrustedCampusContext:
    tenant_id: str
    origin: str
    campus_label: str
    authority: attempts.Authority = attempts.AUTHORITY

    def validate(self):
        attempts.canonical_uuid(self.tenant_id)
        parsed = urlsplit(self.origin)
        if (parsed.scheme not in ("https", "http") or not parsed.netloc
                or parsed.path or parsed.query or parsed.fragment or parsed.username
                or parsed.password):
            raise attempts.Unavailable()
        if not self.campus_label:
            raise attempts.Unavailable()


class Malformed(Exception):
    def __init__(self, status):
        self.status = status


def escaped(value):
    return html.escape(str(value), quote=True)


def path(attempt, suffix):
    return f"/report/attempts/{attempt}/{suffix}"


def cookie_secret(request):
    # Same-name path collisions are ambiguous; never take an arbitrary first.
    values = []
    for pair in request.headers.get("cookie", "").split(";"):
        key, sep, value = pair.strip().partition("=")
        if sep and key == attempts.COOKIE:
            values.append(value)
    if len(values) != 1:
        raise attempts.AuthorityLost()
    attempts.unb64(values[0], 32)
    return values[0]


def transport(request, context):
    context.validate()
    # Forwarded/Host are never tenant or origin authority.
    origin = request.headers.get("origin")
    if origin is not None and (origin != context.origin
                               or len(request.headers.getlist("origin")) != 1):
        raise attempts.AuthorityLost()


def representable(field, value):
    if not isinstance(value, str) or len(value) > LIMITS[field] or "\x00" in value:
        return False
    if field in ("csrf_token", "occurred_at") and not value.isascii():
        return False
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


async def fields_from(request):
    body = bytearray()
    async for part in request.stream():
        if len(body) + len(part) > MAX_BODY:
            raise Malformed(413)
        body.extend(part)
    media = request.headers.get("content-type", "").split(";")
    kind = media[0].strip().lower()
    parameters = {}
    for item in media[1:]:
        key, sep, value = item.strip().partition("=")
        if not sep or key.lower() in parameters:
            raise Malformed(415)
        parameters[key.lower()] = value.strip('"').lower()
    if set(parameters) - {"charset"} or parameters.get("charset", "utf-8") != "utf-8":
        raise Malformed(415)
    try:
        text = bytes(body).decode("utf-8", "strict")
        if kind == "application/x-www-form-urlencoded":
            result = {}
            for part in text.split("&"):
                name, sep, value = part.partition("=")
                if not sep or re.search(r"%(?![0-9A-Fa-f]{2})", name + value):
                    raise Malformed(400)
                name = unquote_to_bytes(name.replace("+", " ")).decode("utf-8", "strict")
                value = unquote_to_bytes(value.replace("+", " ")).decode("utf-8", "strict")
                if name not in FIELDS or name in result:
                    raise Malformed(400)
                result[name] = value
        elif kind == "application/json":
            def closed(pairs):
                result = {}
                for name, value in pairs:
                    if name not in FIELDS or name in result:
                        raise Malformed(400)
                    result[name] = value
                return result
            result = json.loads(text, object_pairs_hook=closed,
                                parse_constant=lambda _: (_ for _ in ()).throw(Malformed(400)))
            if not isinstance(result, dict):
                raise Malformed(400)
            for name in ("reporter_ref", "occurred_at"):
                if name in result and result[name] is None:
                    result[name] = ""
            if any(not isinstance(x, str) for x in result.values()):
                raise Malformed(400)
        else:
            raise Malformed(415)
    except (UnicodeError, ValueError, TypeError):
        raise Malformed(400) from None
    if "csrf_token" not in result or not representable("csrf_token", result["csrf_token"]):
        raise Malformed(403)
    return result


def representation(request):
    # The JSON representation is deliberately explicit. Native navigation
    # may list HTML or */* alongside other browser formats. A refused Accept
    # is checked before issuance/admission and never triggers a fallback POST.
    header = request.headers.get("accept", "*/*")
    if header.strip().lower() == "application/json":
        return "json"
    for item in header.lower().split(","):
        media, *parameters = item.strip().split(";")
        quality = 1.0
        for parameter in parameters:
            key, sep, value = parameter.strip().partition("=")
            if key == "q":
                try:
                    quality = float(value) if sep else 0.0
                except ValueError:
                    quality = 0.0
        if media in ("text/html", "*/*") and 0 < quality <= 1:
            return "html"
    raise Malformed(406)


def validate_fields(fields, report_model, admission_validator):
    problem = []
    for field in ("content_text", "reporter_ref", "occurred_at"):
        value = fields.get(field, "")
        if not representable(field, value):
            problem.append(field)
    if problem:
        raise attempts.InvalidFields(problem)
    raw = {"content_text": fields.get("content_text", ""),
           "reporter_ref": fields.get("reporter_ref") or None,
           "occurred_at": fields.get("occurred_at") or None}
    try:
        model = report_model.model_validate(raw)
    except ValidationError as error:
        fields = tuple(dict.fromkeys(x["loc"][0] for x in error.errors()
                                     if x["loc"] and x["loc"][0] in REASONS))
        raise attempts.InvalidFields(fields or ("content_text",)) from None
    contact = (model.reporter_ref or "").strip()
    if not has_visible_character(contact):
        contact = None
    provenance = {"source": "member_web", "chain": ["member_web"]}
    try:
        admission_validator(source_channel=attempts.CHANNEL,
                            verification_tier=attempts.TIER,
                            content_text=model.content_text, occurred_at=model.occurred_at,
                            provenance=provenance)
    except ValueError:
        raise attempts.InvalidFields(("content_text",)) from None
    return model.content_text, contact, model.occurred_at


def help_fragment(attempt=None):
    return ("<section aria-labelledby='safety-heading'><h2 id='safety-heading'>Emergency help</h2>"
            + HELP + MARK
            + (f"<p><a href='{path(attempt, 'form')}'>Return to your report</a></p>"
               if attempt else "") + "</section>")


def document(title, main, attempt=None):
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
            "<meta name='viewport' content='width=device-width,initial-scale=1'>"
            f"<title>{escaped(title)}</title></head><body>"
            f"<header>{help_fragment(attempt)}"
            "<a href='/report/emergency-help'>Emergency help page</a></header>"
            f"<main id='member-main'><h1>{escaped(title)}</h1>{main}{MARK}"
            "</main></body></html>")


def page(title, main, *, attempt=None, status=200):
    return HTMLResponse(document(title, main, attempt),
                        status_code=status, headers=HEADERS)


def unavailable(lead=""):
    return page("Receipt cannot be confirmed",
                lead + "<p>Reporting or receipt access is unavailable. This does not establish "
                "whether an earlier submission was received. Do not resend automatically.</p>"
                "<p>You may use Back to keep any text still available in your browser. "
                "The service cannot recover a local draft or cleared credentials.</p>"
                "<p><a href='/report'>Start a separate report</a> only if you intend a "
                "separate submission; an earlier submission may already exist.</p>",
                status=503)


def readonly_words(values):
    return "".join(
        f"<p><label>{LABELS[name]}<textarea readonly>{escaped(value)}</textarea></label></p>"
        for name, value in (values or {}).items()
        if name in REASONS and representable(name, value))


def attempt_cookie(response, attempt, secret):
    response.set_cookie(attempts.COOKIE, secret, secure=True, httponly=True,
                        samesite="lax", path=f"/report/attempts/{attempt}/")
    return response


def correction_form(attempt, csrf, values=None, errors=()):
    values = values or {}
    summary = ""
    if errors:
        summary = ("<section aria-labelledby='error-heading'><h2 id='error-heading' "
                   "tabindex='-1' autofocus>Correct these fields</h2><ul>"
                   + "".join(f"<li><a href='#{x}'>{REASONS[x]}</a></li>" for x in errors)
                   + "</ul><p>Unsupported or oversized values cannot be echoed. "
                   "Other supported fields below are preserved.</p></section>")
    controls = []
    for name, label in LABELS.items():
        value = values.get(name, "")
        if not representable(name, value):
            value = ""
        invalid = f" aria-invalid='true' aria-describedby='{name}-error'" if name in errors else ""
        control = (f"<textarea id='{name}' name='{name}' maxlength='20000' required{invalid}>"
                   f"{escaped(value)}</textarea>" if name == "content_text" else
                   f"<input type='text' id='{name}' name='{name}' maxlength='{LIMITS[name]}' "
                   f"value='{escaped(value)}'{invalid}>")
        controls.append(f"<p><label for='{name}'>{label}</label>{control}</p>"
                        + (f"<p id='{name}-error'>{REASONS[name]}</p>" if name in errors else ""))
    return (summary + f"<form method='post' action='{path(attempt, 'submissions')}' "
            "accept-charset='UTF-8' data-member-attempt-form>"
            f"<input type='hidden' name='csrf_token' value='{escaped(csrf)}'>"
            + "".join(controls) + "<button type='submit'>Send report</button></form>"
            f"<p><a href='/report/emergency-help?return={attempt}'>Emergency help and return</a></p>"
            "<p><a href='/report'>Start a separate report</a> only for a separate submission.</p>")


def outcome_page(model):
    initial = model["initial_outcome"]
    current = model["current_resolution"]
    original = ("The report was initially admitted." if initial["initial_disposition"] == "admitted"
                else "The report was initially queued.")
    current_sentence = {
        "admitted": "A current admitted report is confirmed within the permitted receipt scope.",
        "queued": "The report is currently queued.",
        "unconfirmed": "The current resolution cannot be confirmed.",
    }[current]
    return page("Report receipt",
                f"<p>{original}</p><p>{current_sentence}</p>"
                "<p>This is a receipt, not confirmation of processing, delivery, or human response.</p>"
                f"<p><a href='{escaped(initial['receipt_path'])}'>Refresh this receipt</a></p>",
                attempt=initial["attempt_id"])


def install(target, *, connection, report_model, admission_validator, producer,
            context_provider):
    """The mount supplies a trusted context; no request can configure an owner."""
    def context():
        value = context_provider()
        if not isinstance(value, TrustedCampusContext):
            raise attempts.Unavailable()
        value.validate()
        return value

    # Under the native prefix: `/emergency-help` belongs to the member SPA
    # (web/src/router.tsx), and a native route there would shadow it.
    @target.get("/report/emergency-help", include_in_schema=False)
    def emergency_help(request: Request):
        return_locator = request.query_params.get("return")
        try:
            return_locator = attempts.canonical_uuid(return_locator)
        except attempts.Unavailable:
            return_locator = None
        return page("Emergency help", "<p>This page does not send a report.</p>",
                    attempt=return_locator)

    @target.get("/report", include_in_schema=False)
    def report_entry(request: Request):
        ctx = None
        try:
            representation(request)
            ctx = context()
            with connection() as conn:
                attempt, secret = attempts.issue(conn, ctx.tenant_id, ctx.authority)
            return attempt_cookie(RedirectResponse(path(attempt, "form"), status_code=303,
                                                   headers=HEADERS), attempt, secret)
        except Malformed as error:
            return page("Request unavailable", "<p>The request could not be accepted.</p>",
                        status=error.status)
        except Exception as error:
            # The operator's only sign that issuance is closed (a full cap
            # among them): the campus id and the refusal's class, never a
            # request value.
            logging.getLogger(__name__).warning(
                "native issuance refused: tenant=%s refusal=%s",
                ctx.tenant_id if ctx else None, type(error).__name__)
            return unavailable()

    @target.get("/report/attempts/{attempt}/form", include_in_schema=False)
    def report_form(attempt: str, request: Request):
        try:
            ctx = context()
            transport(request, ctx)
            secret = cookie_secret(request)
            with connection() as conn:
                state = attempts.form_state(conn, ctx.tenant_id, attempt, secret, ctx.authority)
            if state["state"] == "COMMITTED":
                return RedirectResponse(path(attempt, "receipt"), status_code=303, headers=HEADERS)
            return page("Send a report", correction_form(attempt, state["challenge"]),
                        attempt=attempt)
        except Exception:
            return unavailable()

    def rescued(ctx, values):
        """Door 4897's B2, option 2: the person's words, from their own
        request, in a fresh attempt's form; if none can be issued (the
        same rules as GET /report), read-only on the 503 page. Nothing
        from the dead attempt is sent or stored."""
        try:
            with connection() as conn:
                fresh, secret = attempts.issue(conn, ctx.tenant_id, ctx.authority)
                state = attempts.form_state(conn, ctx.tenant_id, fresh, secret, ctx.authority)
        except Exception as error:
            # As report_entry logs it: the campus id and the class, no words.
            logging.getLogger(__name__).warning(
                "native issuance refused: tenant=%s refusal=%s",
                ctx.tenant_id, type(error).__name__)
            return unavailable(RESCUE_CLOSED + readonly_words(values))
        return attempt_cookie(page("Send a report",
                                   RESCUE + correction_form(fresh, state["challenge"], values),
                                   attempt=fresh), fresh, secret)

    @target.post("/report/attempts/{attempt}/submissions", include_in_schema=False)
    async def report_submit(attempt: str, request: Request):
        ctx, earned = None, None
        values, echo = None, False
        try:
            response_kind = representation(request)
            ctx = context()
            transport(request, ctx)
            lost = None
            try:
                secret = cookie_secret(request)
            except attempts.AuthorityLost as error:
                lost = error  # a browser that lost the cookie still holds the words
            values = await fields_from(request)
            # Only a well-formed page request from the campus's own Origin
            # is given its words back (no pre-filled page for another site).
            echo = response_kind == "html" and request.headers.get("origin") == ctx.origin
            if lost is not None:
                raise attempts.AttemptDead() from lost
            try:
                with connection() as conn:
                    earned = attempts.submit(
                        conn, tenant_id=ctx.tenant_id, attempt=attempt, secret=secret,
                        csrf=values["csrf_token"], fields=values,
                        validate=lambda x: validate_fields(x, report_model, admission_validator),
                        producer=producer, authority=ctx.authority)
            except Exception:
                if earned is None:
                    raise
                # The earned commit remains a receipt even if connection.close fails.
            if response_kind == "json":
                return JSONResponse(earned, status_code=201 if earned["initial_disposition"] == "admitted" else 202,
                                    headers=HEADERS)
            return RedirectResponse(earned["receipt_path"], status_code=303, headers=HEADERS)
        except attempts.InvalidFields as error:
            # Authentication/eligibility happened before validation; recheck before refill.
            try:
                with connection() as conn:
                    state = attempts.form_state(conn, ctx.tenant_id, attempt, secret, ctx.authority)
                if state["state"] != "ISSUED":
                    return unavailable()
                return page("Correct your report",
                            correction_form(attempt, state["challenge"], values, error.fields),
                            attempt=attempt, status=422)
            except Exception:
                return unavailable()
        except attempts.RequestConflict:
            return page("This attempt already has a receipt",
                        "<p>This changed request was not sent again.</p>" + readonly_words(values)
                        + f"<p><a href='{path(attempt, 'receipt')}'>Open the existing receipt</a></p>"
                        "<p><a href='/report'>Start a separate report</a> only if you intend "
                        "another submission; the existing submission remains.</p>",
                        status=409)
        except attempts.CommitUnconfirmed:
            # A fresh protected read is the only recovery; never repeat admission.
            try:
                with connection() as conn:
                    model = attempts.receipt(conn, ctx.tenant_id, attempt, secret, ctx.authority)
                if response_kind == "json":
                    # Door 4942 r3 A1: the ordinary send's status.
                    admitted = model["initial_outcome"]["initial_disposition"] == "admitted"
                    return JSONResponse(model, status_code=201 if admitted else 202,
                                        headers=HEADERS)
                return outcome_page(model)
            except attempts.AttemptUnsent:
                # Door 4941 r3 A1: proven unsent, so the words come back.
                return unavailable(RESCUE_CLOSED + readonly_words(values)) if echo else unavailable()
            except Exception:
                return unavailable()
        except attempts.AttemptDead as error:
            # Anything not echoed answers exactly as before.
            if echo:
                return rescued(ctx, values)
            if isinstance(error.__cause__, attempts.AuthorityLost):
                return page("Request unavailable", "<p>The request could not be accepted.</p>",
                            status=403)
            return unavailable()
        except attempts.AttemptSent:
            return unavailable()
        except Malformed as error:
            return page("Request unavailable", "<p>The request could not be accepted.</p>",
                        status=error.status)
        except attempts.AuthorityLost:
            return page("Request unavailable", "<p>The request could not be accepted.</p>",
                        status=403)
        except Exception:
            # Door 4941's A4: a stopped authority or a database fault sends
            # nothing, so the words come back read-only.
            if echo:
                return unavailable(RESCUE_CLOSED + readonly_words(values))
            return unavailable()

    @target.get("/report/attempts/{attempt}/receipt", include_in_schema=False)
    def report_receipt(attempt: str, request: Request):
        try:
            response_kind = representation(request)
            ctx = context()
            transport(request, ctx)
            secret = cookie_secret(request)
            with connection() as conn:
                model = attempts.receipt(conn, ctx.tenant_id, attempt, secret, ctx.authority)
            if response_kind == "json":
                return JSONResponse(model, headers=HEADERS)
            return outcome_page(model)
        except Malformed as error:
            return page("Request unavailable", "<p>The request could not be accepted.</p>",
                        status=error.status)
        except Exception:
            return unavailable()
