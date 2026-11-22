"""Acquire one source field on explicitly enrolled fictional tranche cards."""
import hashlib
import re
from datetime import datetime

from packages.spine.pii import non_fictional_pii
from packages.spine.understand.client import CallResult
from packages.spine.understand.prompts import render_report
from packages.spine.understand.runs import Prompt, prompt_hash


DECLARATION = "tranche_u7_received_at"
FIELD = "source_and_timestamp"


def fixture_time(value):
    """Only an explicit, zoned fixture instant can pin the seated report."""
    if isinstance(value, str):
        try:
            received = datetime.fromisoformat(value)
        except ValueError:
            return None
        if received.tzinfo is not None:
            return received
    return None


def unavailable(reason):
    return {"status": "unavailable", "reason": reason}


def _field(output, channels):
    if not isinstance(output, dict) or FIELD not in output:
        return unavailable("missing_field")
    value = output[FIELD]
    if value is None:
        return {"status": "observed", FIELD: None}
    if not isinstance(value, str):
        return unavailable("non_string_field")

    # Limit verbatim retention to short receipt vocabulary. The original
    # spelling, including any competing offsets, is evidence for a later grader.
    # Other strings are distinguishable by digest without retaining extra prose.
    labels = {"received", "channel", "source_channel", "source", "at", "via", "utc", "t", "z"}
    if (len(value) <= 256 and re.fullmatch(r"""[A-Za-z0-9_ ,.'":=+−(){}\[\]/-]*""", value)
            and set(re.findall(r"[a-z_]+", value.lower())) <= channels | labels
            and not non_fictional_pii(value)):
        return {"status": "observed", FIELD: value}
    return {"status": "observed", "string_sha256": hashlib.sha256(value.encode("utf-8", "surrogatepass")).hexdigest()}


class SourceCapture:
    def __init__(self, call, channels):
        self.call = call
        self.channels = channels
        self.observations = []

    def __call__(self, step, prompt, on_progress):
        result = self.call(step, prompt, on_progress)
        if step == "u7" and isinstance(prompt, Prompt):
            # The ratified renderer indents every line of the report body.
            # Only its unindented REPORT block introduces the source header.
            lines = prompt.user.split("\n")
            header = None
            if lines.count("REPORT") == 1:
                start = lines.index("REPORT") + 1
                header = lines[start:start + 2]
            output = result.output if isinstance(result, CallResult) else result
            self.observations.append((prompt_hash(prompt), header, _field(output, self.channels)))
        return result

    def attributed(self, conn, tenant, card_id):
        rows = conn.execute(
            "SELECT r.report_id, r.source_channel, r.received_at, a.run_id, a.prompt_hash, "
            "a.output->>'abstained' FROM spine.reports r "
            "JOIN spine.ai_runs a USING (tenant_id, card_id) "
            "JOIN spine.tenants t ON t.tenant_id = r.tenant_id AND t.synthetic "
            "WHERE r.tenant_id = %s AND r.card_id = %s AND a.step = 'u7'",
            (tenant, card_id)).fetchall()
        if not rows:
            return unavailable("no_accepted_u7")
        if len(rows) != 1 or len(self.observations) > 1:
            return unavailable("ambiguous_report_or_run")
        report, channel, received, run, sealed_hash, abstained = rows[0]
        if abstained == "true" or not self.observations:
            return unavailable("no_accepted_u7")
        observed_hash, header, field = self.observations[0]
        rendered = render_report(received=received, channel=channel, verification="", words="")
        if observed_hash != sealed_hash or header != rendered.split("\n")[1:3]:
            return unavailable("ambiguous_header")
        return {"report_id": str(report), "run_id": str(run), "channel": channel,
                "received": header[0].removeprefix("  received: "), **field}
