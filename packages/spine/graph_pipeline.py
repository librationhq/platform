"""Typed fictional documents → immutable candidates → scoped review → release.

Authority is provisioned outside this API. PostgreSQL extracts and validates
claims and publishes atomically; Python never supplies a compiled graph or a
trusted identity string. Credentials remain an unconfigured, operator-specific
seam. Two fixture principals prove software seats, not independent humans.
"""
from __future__ import annotations

import json
import os
from contextlib import contextmanager

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

from packages.spine.pii import non_fictional_pii
from packages.spine.tenancy import assert_session_tenant


class Refused(ValueError):
    """A fixed, non-input-echoing graph refusal."""


@contextmanager
def connection(operator, *, purpose="section_review"):
    """Select an explicitly provisioned purpose-specific principal; never general DSN."""
    try:
        prefix = 'graph_task' if purpose == 'owned_task' else 'graph_signer'
        variable = 'SPINE_GRAPH_TASK_DSNS' if purpose == 'owned_task' else 'SPINE_GRAPH_SIGNER_DSNS'
        entries = json.loads(os.environ.get(variable, '{}'))
        dsn = entries.get(operator.operator_id)
        if not isinstance(dsn, str) or not dsn:
            raise Refused(prefix + '_unconfigured')
        conn = psycopg.connect(dsn, autocommit=True)
    except Refused:
        raise
    except (ValueError, TypeError, AttributeError, psycopg.Error) as exc:
        raise Refused(prefix + '_unavailable') from exc
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (operator.tenant_id,))
        yield conn
    finally:
        conn.close()


def _call(conn, name, tenant_id, operator_id, *args):
    try:
        with conn.transaction(), conn.cursor() as cur:
            try:
                assert_session_tenant(cur, tenant_id)
            except ValueError as exc:
                raise Refused('graph_operation_refused') from exc
            values = (tenant_id, operator_id, *args)
            cur.execute(sql.SQL('SELECT graph_build.{}({})').format(
                sql.Identifier(name), sql.SQL(',').join(sql.Placeholder() for _ in values)), values)
            return cur.fetchone()[0]
    except psycopg.Error as exc:
        safe_codes = {
            'publication_authority_required', 'two_scoped_section_reviews_required',
            'candidate_baseline_stale', 'candidate_digest_mismatch',
            'section_ratification_not_authorized', 'coverage_owner_chain_required',
            'coverage_escalation_clock_required', 'unresolved_graph_registration',
            'unresolved_legacy_ratification_order', 'unsupported_document_format',
            'unsupported_document_fields', 'unsupported_document_section',
            'invalid_bounded_response_clock', 'invalid_document_identity_or_expiry',
            'release_validation_failed', 'graph_seat_not_authorized',
            'restricted_graph_principal_required', 'task_owner_required',
            'graph_task_seat_not_authorized', 'coverage_owner_chain_unavailable',
            'coverage_policy_changed', 'stale_task_preflight', 'publication_permit_mismatch',
            'graph_task_capability_unavailable',
        }
        if exc.diag.message_primary in safe_codes:
            raise Refused(exc.diag.message_primary) from exc
        # Database diagnostics can include documents, identifiers or DSNs.
        # The client gets a fixed code and retains its own draft for repair.
        raise Refused('graph_operation_refused') from exc


def prepare(conn, *, tenant_id, operator_id, documents, ontology_release, predecessor=None):
    try:
        encoded = json.dumps(documents, allow_nan=False)
        if (not isinstance(documents, list) or not 1 <= len(documents) <= 20
                or len(encoded.encode()) > 1_000_000):
            raise Refused('document_bundle_out_of_bounds')
    except (TypeError, ValueError, RecursionError, UnicodeError) as exc:
        raise Refused('document_bundle_out_of_bounds') from exc
    if non_fictional_pii(encoded):
        raise Refused('fictional_documents_required')
    candidate_id = _call(conn, 'prepare', tenant_id, operator_id,
                         Jsonb(documents), ontology_release, predecessor)
    return read_candidate(conn, tenant_id=tenant_id, operator_id=operator_id,
                          candidate_id=str(candidate_id))


def read_candidate(conn, *, tenant_id, operator_id, candidate_id):
    return _call(conn, 'read_candidate', tenant_id, operator_id, candidate_id)


def candidates(conn, *, tenant_id, operator_id):
    return _call(conn, 'candidates', tenant_id, operator_id)


def ratify(conn, *, tenant_id, operator_id, candidate_id, section,
           candidate_digest, section_digest, reason):
    _call(conn, 'ratify', tenant_id, operator_id, candidate_id, section,
          candidate_digest, section_digest, reason)
    return read_candidate(conn, tenant_id=tenant_id, operator_id=operator_id,
                          candidate_id=candidate_id)


def publish(conn, *, tenant_id, operator_id, candidate_id, candidate_digest, permit_id,
            coverage_policy_id, owner_receipt, next_receipt):
    return _call(conn, 'publish', tenant_id, operator_id, candidate_id,
                 candidate_digest, permit_id, coverage_policy_id, owner_receipt, next_receipt)


def coverage_readiness(conn, *, tenant_id, operator_id, candidate_id, candidate_digest, permit_id):
    return _call(conn, 'coverage_readiness', tenant_id, operator_id, candidate_id, candidate_digest, permit_id)


def task_preflight(conn, *, tenant_id, operator_id, coverage_policy_id, candidate_id, candidate_digest, permit_id):
    return str(_call(conn, 'task_preflight', tenant_id, operator_id, coverage_policy_id, candidate_id, candidate_digest, permit_id))


def coverage_deferrals(conn, *, tenant_id, operator_id):
    return _call(conn, 'coverage_deferrals', tenant_id, operator_id)


def coverage_oversight(conn, *, tenant_id, operator_id):
    return _call(conn, 'coverage_oversight', tenant_id, operator_id)


def coverage_tasks(conn, *, tenant_id, operator_id):
    return _call(conn, 'coverage_tasks', tenant_id, operator_id)


def task_context(conn, *, tenant_id, operator_id, task_id):
    return _call(conn, 'task_context', tenant_id, operator_id, task_id)


def disposition(conn, *, tenant_id, operator_id, task_id, reason):
    _call(conn, 'disposition', tenant_id, operator_id, task_id, reason)
    return coverage_tasks(conn, tenant_id=tenant_id, operator_id=operator_id)


def sweep_coverage(conn, *, tenant_id):
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute('SELECT graph_build.sweep_coverage(%s)', (tenant_id,))
        return cur.fetchone()[0]


def pinned_release(cur, *, tenant_id, card_id, require_pin=False):
    """Normal assessments retain one graph; correction lineage is separate.

    Caller holds the card lock through assessment sealing. Missing or mixed
    pins fail closed for reassessment. Correction-only history cannot turn
    into a new normal assessment against whatever graph happens to be current.
    """
    assert_session_tenant(cur, tenant_id)
    cur.execute('SELECT graph_release_ref, harm_correction FROM spine.impact_snapshots '
                'WHERE tenant_id=%s AND card_id=%s', (tenant_id, card_id))
    snapshots = cur.fetchall()
    normal = {row[0] for row in snapshots if not row[1]}
    if len(normal) > 1:
        raise ValueError('normal assessment graph pin is ambiguous')
    if not normal:
        if require_pin or snapshots:
            raise ValueError('normal assessment graph pin is unavailable')
        from packages.spine.route.resolve import _release_in_force
        return _release_in_force(cur, tenant_id)
    release_id = next(iter(normal))
    cur.execute('SELECT ontology_release FROM graph.releases '
                'WHERE tenant_id=%s AND release_id=%s', (tenant_id, release_id))
    release = cur.fetchone()
    if release is None:
        raise ValueError('normal assessment graph pin is outside this tenant')
    return release_id, release[0]
