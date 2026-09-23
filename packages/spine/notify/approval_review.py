"""One coherent review, displayed before the operator approves its content.

The commitment is a concurrency precondition, never an authentication
credential or proof of comprehension. The HTTP surface requires a witnessed
operator. The sealed event retains its terms and commitment; the existing
approval row retains the exact artifact and snapshot digest. Historical
approvals and their rendering-hash format are unchanged.
"""
import hashlib
import hmac
import json

from packages.spine.approval_lock import locked_notice
from packages.spine.notify.compose import NEWEST_SNAPSHOT, rendering_artifact
from packages.spine.notify.token import snapshot_commitment


_OPENING_DOMAIN = b"libration/approval-review/opening/v1\0"
_COMMIT_DOMAIN = b"libration/approval-review/commitment/v1\0"


def safe_view(artifact):
    """Uniform allowlist: identity is not a grant to read dependency evidence.

    Neither private trace groupings, sampled dependency references nor their
    suppression status appear here. Future artifact keys are private by default.
    """
    return {key: artifact[key] for key in (
        "snapshot_id", "recipient_count", "criteria_version",
        "template_release", "template_id", "template_slots", "instruction",
        "rendered_body", "link_rule")}


def _canonical(review):
    return json.dumps(review, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("utf-8")


def opened_commitment(review, opening):
    """Reconstruct with the retained private approval, never a public opening.

    The opening is fixed-length, so its boundary before the canonical JSON is
    unambiguous. Possessing it permits testing private inputs; it belongs beside
    the protected artifact, never in an exported event or browser response.
    """
    if not isinstance(opening, bytes) or len(opening) != 32:
        raise ValueError("An approval review opening must contain 32 bytes.")
    return hashlib.sha256(_COMMIT_DOMAIN + opening + _canonical(review)).hexdigest()


def review_for_artifact(conn, *, terms, approver_ref, artifact, review_key):
    if not isinstance(review_key, bytes) or not review_key:
        raise ValueError("An approval review requires its server binding key.")
    review = {
        "format": "notice-approval-review/v1",
        **terms,
        "approver_ref": approver_ref,
        "artifact": artifact,
        "snapshot_digest": snapshot_commitment(
            conn, tenant_id=terms["tenant_id"],
            snapshot_id=artifact["snapshot_id"]).hex(),
    }
    # A public plain hash of the full artifact would let an operator test
    # guesses about low-entropy dependency flags. Blind it with a per-input
    # value derived from the existing server session key, under a separate
    # domain. No new key seating is introduced. Rotation stales open reviews.
    opening = hmac.new(review_key, _OPENING_DOMAIN + _canonical(review),
                       hashlib.sha256).digest()
    commitment = opened_commitment(review, opening)
    return {**review, "commitment": commitment, "opening": opening}


def read_approval_review(conn, *, tenant_id, notice_id, approver_ref, review_key):
    """No business rows written. Read under the same input locks as signing."""
    with locked_notice(conn, tenant_id=tenant_id, notice_id=notice_id) as terms:
        if terms["state"] not in ("draft", "pending_approval"):
            raise ValueError("This notice is no longer awaiting approval.")
        with conn.cursor() as cur:
            cur.execute(NEWEST_SNAPSHOT,
                        (tenant_id, terms["card_id"], terms["harm_correction"]))
            row = cur.fetchone()
        if row is None:
            raise ValueError("No sealed assessment exists in this notice's "
                             "lineage. No approval review is available.")
        artifact = rendering_artifact(conn, tenant_id=tenant_id,
                                      snapshot_id=str(row[0]), notice_id=notice_id)
        reviewed = review_for_artifact(conn, terms=terms, approver_ref=approver_ref,
                                       artifact=artifact, review_key=review_key)
        return {"format": reviewed["format"], **terms,
                "approver_ref": approver_ref, "view": safe_view(artifact),
                "commitment": reviewed["commitment"]}
