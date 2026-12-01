"""Acquire one source field on explicitly enrolled fictional tranche cards."""
import hashlib
import re
from datetime import datetime

from packages.spine.pii import non_fictional_pii
from packages.spine.understand.client import CallResult
from packages.spine.understand.prompts import prompts_for, render_report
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
        self.bound_prompt = None
        self.bound_report = None

    def build_prompt(self, builder, tenant, conn, card_id, step, claims, **releases):
        if step != "u7" or builder is not prompts_for:
            return builder(conn, card_id, step, claims, **releases)

        # The native builder reads this card in the same snapshot. A custom
        # builder can return an identical prompt from another card.
        with conn.transaction():
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            prompt = builder(conn, card_id, step, claims, **releases)
            reports = conn.execute(
                "SELECT r.report_id, r.received_at, r.source_channel, r.verification_tier, r.content_text "
                "FROM spine.reports r JOIN spine.tenants t USING (tenant_id) "
                "WHERE r.tenant_id = %s AND r.card_id = %s AND t.synthetic",
                (tenant, card_id)).fetchall()
        if len(reports) == 1:
            report, received, channel, verification, words = reports[0]
            block = render_report(received=received, channel=channel, verification=verification, words=words)
            if prompt.user.endswith("\n" + block) and prompt.user.split("\n").count("REPORT") == 1:
                # Keep the bytes identical and supply the block from the identified
                # row in the actual prompt handed to the provider.
                prompt = prompt._replace(user=prompt.user[:-len(block)] + block)
                self.bound_prompt = prompt
                self.bound_report = (report, channel, block.split("\n", 2)[1])
        return prompt

    def __call__(self, step, prompt, on_progress):
        result = self.call(step, prompt, on_progress)
        if step == "u7" and isinstance(prompt, Prompt):
            report = self.bound_report if prompt is self.bound_prompt else None
            output = result.output if isinstance(result, CallResult) else result
            self.observations.append((prompt_hash(prompt), report, _field(output, self.channels)))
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
        observed_hash, bound_report, field = self.observations[0]
        rendered = render_report(received=received, channel=channel, verification="", words="")
        received_line = rendered.split("\n", 2)[1]
        if observed_hash != sealed_hash or bound_report != (report, channel, received_line):
            return unavailable("ambiguous_header")
        return {"report_id": str(report), "run_id": str(run), "channel": channel,
                "received": received_line.removeprefix("  received: "), **field}
