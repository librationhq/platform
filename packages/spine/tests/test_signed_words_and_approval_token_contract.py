"""Zero-DB contract witness for §5.6 Lock 1 (`ApprovalToken` & `AdditionPolicyToken`)
and D-086 piece 2 / #833 / #873 (`verified_signed_words` forgery refusal).

Named failure modes witnessed (F1-F7):
  F1 - Legacy / null-body fallback refusal (`LegacySeal`, D-086 piece 2 / #833 / #873)
  F2 - Post-approval tamper across all 13 hashed artifact fields or hash byte (`BrokenSeal`)
  F3 - Re-pointed / foreign approval belt across all 4 frozen content fields (`ForeignSeal`)
  F4 - Malformed artifact or non-bytes hash crash refusal (`MalformedSeal`, #873)
  F5 - JSONB key-order invariance, NULL-vs-empty instruction separation, & confession floor
  F6 - `ApprovalToken` sentinel forgery, guard order, `dataclasses.replace` re-keying,
       repr secrecy, and deep immutability of signed policy terms (§5.6 Lock 1)
  F7 - `AdditionPolicyToken` tagged-union bounds, non-empty digest guard, and
       `commit_fields` / `commit_policy` canonical framing & non-collision (§5.6 Lock 1)

Declared scope limit: zero-DB in-memory contract witness only (no `db_util`, no `psycopg`
imported by this module). Database-backed persistence, RLS, concurrency locking, token
issuance/loading against Postgres, and downstream approval/addition lifecycles stay with
DB-backed suites.

Fictional data only (Meridian Ridge campus, synthetic identifiers; no real people or
dialable numbers).
"""
from __future__ import annotations

import copy
import dataclasses
import hashlib
import json
import pathlib
import sys
import unittest
from types import MappingProxyType

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify.compose import (  # noqa: E402
    LINK_RULE,
    URGENCY_CLASSES,
    URGENCY_FLOOR,
    artifact_hash,
    compose_notice,
)
from packages.spine.notify.send import (  # noqa: E402
    NO_SIGNED_WORDS,
    BrokenSeal,
    ForeignSeal,
    LegacySeal,
    MalformedSeal,
    NoReasonRefs,
    NoSignedArtifact,
    NoSignedSnapshot,
    SignedWordsRefused,
    Unsendable,
    signed_words,
    verified_signed_words,
)
from packages.spine.notify.token import (  # noqa: E402
    ADDITION_POLICY_FIELDS,
    KINDS,
    ApprovalToken,
    _ISSUED,
    _assert_digest,
    _assert_union,
    _deep_freeze,
    commit_fields,
    commit_policy,
)

#: Exact 13 artifact fields bound by `compose.artifact_hash`.
_HASHED_ARTIFACT_FIELDS = (
    "recipient_count",
    "criteria_version",
    "snapshot_id",
    "criteria_trace",
    "sample",
    "sample_suppressed",
    "k_threshold",
    "template_release",
    "template_id",
    "template_slots",
    "instruction",
    "rendered_body",
    "link_rule",
)

#: Exact 4 notice content columns enforced by the `ForeignSeal` belt in positional order.
_OWN_CONTENT_FIELDS = (
    "template_release",
    "template_id",
    "template_slots",
    "instruction",
)

_TENANT = "tenant-meridian-001"
_APPROVAL = "approval-meridian-001"
_TOKEN = "token-meridian-001"
_NOTICE_A = "notice-meridian-a"
_NOTICE_B = "notice-meridian-b"
_APPROVER = "dean-rivera"


def _base_artifact(**overrides) -> dict:
    artifact = {
        "snapshot_id": "snap-meridian-a",
        "recipient_count": 12,
        "criteria_version": "criteria/v1",
        "criteria_trace": [
            {
                "declared": False,
                "high_need": False,
                "under_doubt": False,
                "stale": False,
                "edge_types": ["resides_in"],
                "people": 12,
            }
        ],
        "sample": [
            "ref-meridian-001",
            "ref-meridian-002",
            "ref-meridian-003",
            "ref-meridian-004",
            "ref-meridian-005",
        ],
        "sample_suppressed": None,
        "k_threshold": 5,
        "template_release": "templates/v1",
        "template_id": "urgent-building-evac",
        "template_slots": {
            "campus": "Meridian Ridge",
            "place": "North Hall",
        },
        "instruction": "Move to the South Lawn assembly point.",
        "rendered_body": (
            "Meridian Ridge alert for North Hall: "
            "Move to the South Lawn assembly point."
        ),
        "link_rule": LINK_RULE,
    }
    artifact.update(overrides)
    return artifact


def _own_content(artifact: dict) -> list:
    return [copy.deepcopy(artifact[k]) for k in _OWN_CONTENT_FIELDS]


def _valid_policy(**overrides) -> dict:
    policy = {
        "criteria_version": "criteria/v1",
        "tolerance_bands": {
            "members": 25,
            "percent": 5,
            "edges": ["resides_in"],
        },
        "template": "urgent-building-evac",
        "expiry": "2026-10-15T18:00:00+00:00",
        "revocation": "immediate-operator-revoke",
        "approver_ref": _APPROVER,
    }
    policy.update(overrides)
    return policy


class _NeverTouchConn:
    """Sentinel DB connection proving pure pre-transaction guards never open a cursor."""

    def cursor(self):
        raise AssertionError("pure pre-DB guard should refuse before touching cursor()")

    def transaction(self):
        raise AssertionError(
            "pure pre-DB guard should refuse before touching transaction()"
        )


class _ReachedTransaction(Exception):
    """Sentinel raised once compose_notice clears all pure pre-DB guards."""


class _StopAtTransactionConn:
    """Sentinel DB connection proving valid compose_notice calls reach transaction()."""

    def transaction(self):
        raise _ReachedTransaction()

    def cursor(self):
        raise AssertionError("expected transaction() to be entered before cursor()")


class SignedWordsContractTest(unittest.TestCase):
    """F1-F5: signed-words seal, tamper detection, foreign belt, crash refusal,
    JSONB round-trip stability, and confession urgency floor."""

    def test_valid_sealed_artifact_returns_exact_signed_body(self):
        artifact = _base_artifact()
        sealed = artifact_hash(artifact)
        own = _own_content(artifact)

        self.assertIsInstance(sealed, bytes)
        self.assertEqual(len(sealed), 32)
        self.assertEqual(signed_words(artifact), artifact["rendered_body"])

        for hash_form in (sealed, bytearray(sealed), memoryview(sealed)):
            for own_form in (own, tuple(own)):
                with self.subTest(
                    hash_type=type(hash_form).__name__,
                    own_type=type(own_form).__name__,
                ):
                    got = verified_signed_words(_NOTICE_A, artifact, hash_form, own_form)
                    self.assertEqual(got, artifact["rendered_body"])

    def test_unsendable_exception_hierarchy_and_kinds(self):
        self.assertTrue(issubclass(Unsendable, ValueError))
        self.assertEqual(Unsendable.kind, "unsendable")
        self.assertTrue(issubclass(SignedWordsRefused, Unsendable))

        expected_signed_subclasses = (
            (LegacySeal, "legacy"),
            (BrokenSeal, "seal"),
            (ForeignSeal, "belt"),
            (MalformedSeal, "malformed"),
        )
        for cls, kind in expected_signed_subclasses:
            with self.subTest(cls=cls.__name__):
                self.assertTrue(issubclass(cls, SignedWordsRefused))
                self.assertTrue(issubclass(cls, Unsendable))
                self.assertEqual(cls.kind, kind)

        expected_other_subclasses = (
            (NoSignedArtifact, "no_artifact"),
            (NoSignedSnapshot, "no_snapshot"),
            (NoReasonRefs, "no_reason_refs"),
        )
        for cls, kind in expected_other_subclasses:
            with self.subTest(cls=cls.__name__):
                self.assertTrue(issubclass(cls, Unsendable))
                self.assertFalse(issubclass(cls, SignedWordsRefused))
                self.assertEqual(cls.kind, kind)

        self.assertIn("re-approval", NO_SIGNED_WORDS)
        self.assertIn("never a generic line", NO_SIGNED_WORDS)

    def test_F1_legacy_and_null_body_refused_with_exact_sentence(self):
        """F1 (D-086 piece 2 / #833 / #873): non-dict, missing rendered_body, or
        rendered_body=None raises LegacySeal with exact refusal message and never falls
        back or crashes; an empty-string rendered_body='' is NOT misclassified as legacy."""
        base = _base_artifact()
        sealed = artifact_hash(base)
        own = _own_content(base)
        expected_msg = f"notice {_NOTICE_A!r}{NO_SIGNED_WORDS}"

        missing_body = _base_artifact()
        del missing_body["rendered_body"]
        null_body = _base_artifact(rendered_body=None)

        legacy_inputs = (
            ("none", None),
            ("empty_list", []),
            ("raw_str", "raw"),
            ("int_scalar", 42),
            ("empty_tuple", ()),
            ("missing_rendered_body", missing_body),
            ("null_rendered_body", null_body),
        )
        for label, bad_artifact in legacy_inputs:
            with self.subTest(case=label):
                self.assertIsNone(signed_words(bad_artifact))
                with self.assertRaises(LegacySeal) as caught:
                    verified_signed_words(_NOTICE_A, bad_artifact, sealed, own)
                self.assertEqual(caught.exception.kind, "legacy")
                self.assertEqual(str(caught.exception), expected_msg)

        # Legacy check must run BEFORE hashing, even if rendering_hash is absent/invalid.
        with self.assertRaises(LegacySeal) as caught:
            verified_signed_words(_NOTICE_A, null_body, None, own)
        self.assertEqual(caught.exception.kind, "legacy")
        self.assertEqual(str(caught.exception), expected_msg)

        # Empty string rendered_body="" is a valid str (not None): must NOT be
        # misclassified as LegacySeal (succeeds when validly sealed; BrokenSeal otherwise).
        empty_body = _base_artifact(rendered_body="")
        empty_hash = artifact_hash(empty_body)
        self.assertEqual(signed_words(empty_body), "")
        self.assertEqual(
            verified_signed_words(
                _NOTICE_A, empty_body, empty_hash, _own_content(empty_body)
            ),
            "",
        )
        with self.assertRaises(BrokenSeal) as caught_broken:
            verified_signed_words(
                _NOTICE_A, empty_body, sealed, _own_content(empty_body)
            )
        self.assertEqual(caught_broken.exception.kind, "seal")

    def test_F2_tampering_any_of_13_hashed_fields_or_hash_byte_raises_broken_seal(self):
        """F2: mutating any 1 of the 13 hashed artifact fields or flipping 1 byte of
        rendering_hash raises BrokenSeal (kind == 'seal')."""
        base = _base_artifact()
        self.assertEqual(len(_HASHED_ARTIFACT_FIELDS), 13)
        self.assertEqual(set(base.keys()), set(_HASHED_ARTIFACT_FIELDS))

        sealed = artifact_hash(base)
        own = _own_content(base)

        mutations = (
            ("recipient_count", 13),
            ("criteria_version", "criteria/v2"),
            ("snapshot_id", "snap-meridian-tampered"),
            (
                "criteria_trace",
                [
                    {
                        "declared": False,
                        "high_need": True,
                        "under_doubt": False,
                        "stale": False,
                        "edge_types": ["resides_in"],
                        "people": 12,
                    }
                ],
            ),
            (
                "sample",
                [
                    "ref-meridian-001",
                    "ref-meridian-002",
                    "ref-meridian-003",
                    "ref-meridian-004",
                    "ref-meridian-999",
                ],
            ),
            ("sample_suppressed", "below_k"),
            ("k_threshold", 6),
            ("template_release", "templates/v2"),
            ("template_id", "routine-advisory"),
            ("template_slots", {"campus": "Meridian Ridge", "place": "South Annex"}),
            ("instruction", "Remain indoors until cleared."),
            ("rendered_body", "Meridian Ridge alert: altered wire body."),
            ("link_rule", LINK_RULE + " (tampered)"),
        )
        self.assertEqual(
            [name for name, _ in mutations],
            list(_HASHED_ARTIFACT_FIELDS),
            "mutation table must cover all 13 hashed artifact fields in order",
        )

        for field_name, new_value in mutations:
            with self.subTest(mutated_field=field_name):
                tampered = _base_artifact(**{field_name: new_value})
                self.assertNotEqual(
                    artifact_hash(tampered),
                    sealed,
                    f"mutating {field_name!r} failed to change artifact_hash",
                )
                # Pass own_content matching the tampered artifact so ForeignSeal cannot
                # mask BrokenSeal on the 4 content fields.
                with self.assertRaises(BrokenSeal) as caught:
                    verified_signed_words(
                        _NOTICE_A, tampered, sealed, _own_content(tampered)
                    )
                self.assertEqual(caught.exception.kind, "seal")
                self.assertIn(_NOTICE_A, str(caught.exception))
                self.assertIn("does not match its sealed rendering_hash", str(caught.exception))

                # Also verify with Notice A's original own_content.
                with self.assertRaises(BrokenSeal) as caught_orig:
                    verified_signed_words(_NOTICE_A, tampered, sealed, own)
                self.assertEqual(caught_orig.exception.kind, "seal")

        # Flipping 1 byte at start, middle, or end of rendering_hash raises BrokenSeal.
        for idx in (0, len(sealed) // 2, len(sealed) - 1):
            with self.subTest(flipped_byte_index=idx):
                flipped = bytearray(sealed)
                flipped[idx] ^= 0x01
                with self.assertRaises(BrokenSeal) as caught:
                    verified_signed_words(_NOTICE_A, base, bytes(flipped), own)
                self.assertEqual(caught.exception.kind, "seal")

        # Empty, truncated, or extended hash also fails with BrokenSeal.
        for bad_hash_label, bad_hash in (
            ("empty", b""),
            ("truncated", sealed[:-1]),
            ("extended", sealed + b"\x00"),
        ):
            with self.subTest(hash_mutation=bad_hash_label):
                with self.assertRaises(BrokenSeal) as caught:
                    verified_signed_words(_NOTICE_A, base, bad_hash, own)
                self.assertEqual(caught.exception.kind, "seal")

    def test_F3_repointed_foreign_approval_belt_refuses_all_four_own_content_fields(self):
        """F3: a validly self-hashed artifact from Notice B presented against Notice A's
        own_content differing in any 1 of the 4 content fields raises ForeignSeal."""
        artifact_b = _base_artifact(
            snapshot_id="snap-meridian-b",
            template_release="templates/v2",
            template_id="elevated-shelter",
            template_slots={"campus": "Meridian Ridge", "place": "West Library"},
            instruction="Shelter in place on interior floors.",
            rendered_body=(
                "Meridian Ridge alert for West Library: "
                "Shelter in place on interior floors."
            ),
        )
        hash_b = artifact_hash(artifact_b)
        # Prove Notice B's artifact is validly self-hashed (passes the hash check).
        self.assertEqual(
            verified_signed_words(_NOTICE_B, artifact_b, hash_b, _own_content(artifact_b)),
            artifact_b["rendered_body"],
        )

        foreign_cases = (
            (
                "template_release",
                [
                    "templates/v1",
                    artifact_b["template_id"],
                    copy.deepcopy(artifact_b["template_slots"]),
                    artifact_b["instruction"],
                ],
            ),
            (
                "template_id",
                [
                    artifact_b["template_release"],
                    "urgent-building-evac",
                    copy.deepcopy(artifact_b["template_slots"]),
                    artifact_b["instruction"],
                ],
            ),
            (
                "template_slots_value",
                [
                    artifact_b["template_release"],
                    artifact_b["template_id"],
                    {"campus": "Meridian Ridge", "place": "North Hall"},
                    artifact_b["instruction"],
                ],
            ),
            (
                "template_slots_extra_key",
                [
                    artifact_b["template_release"],
                    artifact_b["template_id"],
                    {**artifact_b["template_slots"], "wing": "East"},
                    artifact_b["instruction"],
                ],
            ),
            (
                "instruction_text",
                [
                    artifact_b["template_release"],
                    artifact_b["template_id"],
                    copy.deepcopy(artifact_b["template_slots"]),
                    "Move to the South Lawn assembly point.",
                ],
            ),
            (
                "instruction_none_vs_text",
                [
                    artifact_b["template_release"],
                    artifact_b["template_id"],
                    copy.deepcopy(artifact_b["template_slots"]),
                    None,
                ],
            ),
            (
                "positional_swap_release_and_id",
                [
                    artifact_b["template_id"],
                    artifact_b["template_release"],
                    copy.deepcopy(artifact_b["template_slots"]),
                    artifact_b["instruction"],
                ],
            ),
        )
        for label, notice_a_own in foreign_cases:
            with self.subTest(diff=label):
                with self.assertRaises(ForeignSeal) as caught:
                    verified_signed_words(_NOTICE_A, artifact_b, hash_b, notice_a_own)
                self.assertEqual(caught.exception.kind, "belt")
                self.assertIn(_NOTICE_A, str(caught.exception))
                self.assertIn("re-pointed approval", str(caught.exception))

        # Instruction NULL vs empty string on the belt is also distinct.
        null_instr_b = _base_artifact(instruction=None)
        null_hash_b = artifact_hash(null_instr_b)
        with self.assertRaises(ForeignSeal) as caught:
            verified_signed_words(
                _NOTICE_A,
                null_instr_b,
                null_hash_b,
                [
                    null_instr_b["template_release"],
                    null_instr_b["template_id"],
                    copy.deepcopy(null_instr_b["template_slots"]),
                    "",
                ],
            )
        self.assertEqual(caught.exception.kind, "belt")

    def test_F4_malformed_artifact_or_hash_raises_malformed_seal_never_raw_crash(self):
        """F4 (#873): missing hashed key, non-str encode target, unserializable JSON field,
        or non-bytes-convertible rendering_hash raises MalformedSeal (never raw KeyError,
        TypeError, or AttributeError)."""
        base = _base_artifact()
        sealed = artifact_hash(base)
        own = _own_content(base)

        # 1. Missing every hashed key other than rendered_body -> MalformedSeal (not KeyError).
        for missing_key in _HASHED_ARTIFACT_FIELDS:
            if missing_key == "rendered_body":
                continue
            with self.subTest(missing_key=missing_key):
                broken = _base_artifact()
                del broken[missing_key]
                with self.assertRaises(MalformedSeal) as caught:
                    verified_signed_words(_NOTICE_A, broken, sealed, own)
                self.assertEqual(caught.exception.kind, "malformed")
                self.assertIsNone(caught.exception.__cause__)
                self.assertTrue(caught.exception.__suppress_context__)
                self.assertIn(_NOTICE_A, str(caught.exception))

        # 2. Non-str where .encode() is called -> MalformedSeal (not AttributeError).
        non_str_encode_cases = (
            ("criteria_version_int", {"criteria_version": 123}),
            ("criteria_version_none", {"criteria_version": None}),
            ("snapshot_id_int", {"snapshot_id": 456}),
            ("snapshot_id_none", {"snapshot_id": None}),
            ("rendered_body_int", {"rendered_body": 789}),
            ("link_rule_int", {"link_rule": 321}),
            ("link_rule_none", {"link_rule": None}),
        )
        for label, override in non_str_encode_cases:
            with self.subTest(non_str_case=label):
                broken = _base_artifact(**override)
                with self.assertRaises(MalformedSeal) as caught:
                    verified_signed_words(_NOTICE_A, broken, sealed, own)
                self.assertEqual(caught.exception.kind, "malformed")
                self.assertIsNone(caught.exception.__cause__)

        # 3. Unserializable JSON values -> MalformedSeal (not TypeError).
        for field_name in ("criteria_trace", "sample", "template_slots", "instruction"):
            with self.subTest(unserializable_field=field_name):
                broken = _base_artifact(**{field_name: object()})
                with self.assertRaises(MalformedSeal) as caught:
                    verified_signed_words(_NOTICE_A, broken, sealed, own)
                self.assertEqual(caught.exception.kind, "malformed")

        # 4. Non-bytes-convertible rendering_hash -> MalformedSeal (not TypeError).
        for label, bad_hash in (
            ("none_hash", None),
            ("str_hash", "abc"),
            ("object_hash", object()),
        ):
            with self.subTest(bad_hash=label):
                with self.assertRaises(MalformedSeal) as caught:
                    verified_signed_words(_NOTICE_A, base, bad_hash, own)
                self.assertEqual(caught.exception.kind, "malformed")

    def test_F5_jsonb_key_order_invariance_instruction_null_separation_and_urgency_floor(self):
        """F5: JSONB key-order invariance for template_slots and criteria_trace,
        3-way distinction of instruction None vs '' vs 'null', and §5.6 confession floor."""
        base = _base_artifact(
            template_slots={
                "campus": "Meridian Ridge",
                "place": "North Hall",
                "meta": {"zone": "A", "floor": "2"},
            },
            criteria_trace=[
                {
                    "declared": False,
                    "high_need": True,
                    "under_doubt": False,
                    "stale": False,
                    "edge_types": ["resides_in"],
                    "people": 12,
                }
            ],
        )
        sealed = artifact_hash(base)

        # Pin canonical 13-part encoding and exact field order (separators=(",", ":")).
        expected_artifact_digest = commit_fields(
            (
                str(base["recipient_count"]).encode(),
                base["criteria_version"].encode(),
                base["snapshot_id"].encode(),
                json.dumps(
                    base["criteria_trace"], sort_keys=True, separators=(",", ":")
                ).encode(),
                json.dumps(base["sample"], separators=(",", ":")).encode(),
                str(base["sample_suppressed"]).encode(),
                str(base["k_threshold"]).encode(),
                str(base["template_release"]).encode(),
                str(base["template_id"]).encode(),
                json.dumps(
                    base["template_slots"], sort_keys=True, separators=(",", ":")
                ).encode(),
                json.dumps(base["instruction"]).encode(),
                base["rendered_body"].encode(),
                base["link_rule"].encode(),
            )
        )
        self.assertEqual(
            sealed,
            expected_artifact_digest,
            "artifact_hash drifted from canonical 13-field commit_fields encoding",
        )

        reordered = _base_artifact(
            template_slots={
                "meta": {"floor": "2", "zone": "A"},
                "place": "North Hall",
                "campus": "Meridian Ridge",
            },
            criteria_trace=[
                {
                    "people": 12,
                    "edge_types": ["resides_in"],
                    "stale": False,
                    "under_doubt": False,
                    "high_need": True,
                    "declared": False,
                }
            ],
        )
        self.assertEqual(
            artifact_hash(reordered),
            sealed,
            "JSONB key reordering must leave artifact_hash invariant",
        )
        self.assertEqual(
            verified_signed_words(_NOTICE_A, reordered, sealed, _own_content(base)),
            base["rendered_body"],
        )

        # JSON round-trip preserves hash identically.
        round_tripped = json.loads(json.dumps(base))
        self.assertEqual(artifact_hash(round_tripped), sealed)

        # instruction=None vs "" vs "null" produce 3 pairwise-distinct hashes.
        art_none = _base_artifact(instruction=None)
        art_empty = _base_artifact(instruction="")
        art_null_str = _base_artifact(instruction="null")

        h_none = artifact_hash(art_none)
        h_empty = artifact_hash(art_empty)
        h_null_str = artifact_hash(art_null_str)
        self.assertEqual(
            len({h_none, h_empty, h_null_str}),
            3,
            "instruction None, '', and 'null' must hash to three distinct digests",
        )
        for substituted in (art_empty, art_null_str):
            with self.assertRaises(BrokenSeal):
                verified_signed_words(
                    _NOTICE_A, substituted, h_none, _own_content(substituted)
                )

        # §5.6 confession safety floor invariants.
        self.assertEqual(URGENCY_CLASSES, ("routine", "elevated", "urgent", "critical"))
        self.assertEqual(URGENCY_FLOOR, ("urgent", "critical"))
        self.assertTrue(set(URGENCY_FLOOR) < set(URGENCY_CLASSES))
        self.assertNotIn("routine", URGENCY_FLOOR)
        self.assertNotIn("elevated", URGENCY_FLOOR)

        # Pre-transaction constructor guard enforces URGENCY_CLASSES & URGENCY_FLOOR
        # without touching any database connection.
        never_conn = _NeverTouchConn()
        for invalid_urgency in ("high", "p1", "emergency", ""):
            with self.subTest(invalid_urgency=invalid_urgency):
                with self.assertRaises(ValueError):
                    compose_notice(
                        never_conn,
                        tenant_id=_TENANT,
                        card_id="card-meridian-001",
                        audience_idx=0,
                        owner_ref=_APPROVER,
                        entities=[],
                        urgency=invalid_urgency,
                    )

        for below_floor in ("routine", "elevated", None):
            with self.subTest(below_floor_confession=below_floor):
                with self.assertRaises(ValueError) as caught:
                    compose_notice(
                        never_conn,
                        tenant_id=_TENANT,
                        card_id="card-meridian-001",
                        audience_idx=1,
                        owner_ref=_APPROVER,
                        entities=[],
                        urgency=below_floor,
                        harm_correction=True,
                    )
                self.assertIn("FLOOR", str(caught.exception))

        for blank_owner in ("", "   ", "\t\n"):
            with self.subTest(blank_owner=repr(blank_owner)):
                with self.assertRaises(ValueError):
                    compose_notice(
                        never_conn,
                        tenant_id=_TENANT,
                        card_id="card-meridian-001",
                        audience_idx=0,
                        owner_ref=blank_owner,
                        entities=[],
                        urgency="urgent",
                    )

        # Positive pre-DB probes: valid confessions (urgent, critical — floor is not a
        # ceiling) and valid ordinary drafts clear all pre-DB guards and reach transaction().
        stop_conn = _StopAtTransactionConn()
        for label, urgency_val, is_confession in (
            ("confession_urgent", "urgent", True),
            ("confession_critical", "critical", True),
            ("ordinary_unclassified", None, False),
            ("ordinary_routine", "routine", False),
            ("ordinary_elevated", "elevated", False),
        ):
            with self.subTest(valid_compose=label):
                with self.assertRaises(_ReachedTransaction):
                    compose_notice(
                        stop_conn,
                        tenant_id=_TENANT,
                        card_id="card-meridian-001",
                        audience_idx=1 if is_confession else 0,
                        owner_ref=_APPROVER,
                        entities=[],
                        urgency=urgency_val,
                        harm_correction=is_confession,
                    )


class ApprovalTokenAndPolicyContractTest(unittest.TestCase):
    """F6-F7: ApprovalToken Lock 1 forgery refusal, deep immutability, AdditionPolicyToken
    bounds, and commit_fields / commit_policy framing and non-collision."""

    def _make_case_token(self, digest: bytes = b"\x11" * 32) -> ApprovalToken:
        return ApprovalToken(
            _ISSUED,
            tenant_id=_TENANT,
            approval_id=_APPROVAL,
            token_id=_TOKEN,
            kind="case",
            digest=digest,
            policy=None,
        )

    def _make_policy_token(self, policy: dict | None = None) -> ApprovalToken:
        pol = _valid_policy() if policy is None else policy
        return ApprovalToken(
            _ISSUED,
            tenant_id=_TENANT,
            approval_id=_APPROVAL,
            token_id=_TOKEN,
            kind="addition_policy",
            digest=commit_policy(pol),
            policy=pol,
        )

    def test_F6_token_construction_refuses_omitted_and_forged_sentinels(self):
        """F6: omitting _issued or passing any forged sentinel (including adversarial
        __eq__ -> True) refuses token construction."""
        with self.assertRaises(TypeError):
            ApprovalToken(
                tenant_id=_TENANT,
                approval_id=_APPROVAL,
                token_id=_TOKEN,
                kind="case",
                digest=b"\x01" * 32,
                policy=None,
            )

        class _AlwaysEqual:
            def __eq__(self, other):
                return True

            def __ne__(self, other):
                return False

        for forged in (None, object(), "_ISSUED", 0, 1, True, _AlwaysEqual()):
            with self.subTest(forged=repr(forged)):
                with self.assertRaises(ValueError) as caught:
                    ApprovalToken(
                        forged,
                        tenant_id=_TENANT,
                        approval_id=_APPROVAL,
                        token_id=_TOKEN,
                        kind="case",
                        digest=b"\x01" * 32,
                        policy=None,
                    )
                self.assertIn("issued by `load_token`", str(caught.exception))

        # Guard ordering: forged _issued sentinel MUST fail with the capability error
        # BEFORE _assert_digest or _assert_union runs (even with digest=b"").
        for forged in (object(), _AlwaysEqual()):
            with self.subTest(guard_order_forged=type(forged).__name__):
                with self.assertRaises(ValueError) as caught:
                    ApprovalToken(
                        forged,
                        tenant_id=_TENANT,
                        approval_id=_APPROVAL,
                        token_id=_TOKEN,
                        kind="case",
                        digest=b"",
                        policy=None,
                    )
                self.assertIn("issued by `load_token`", str(caught.exception))
                self.assertNotIn("binds nothing", str(caught.exception))

    def test_F6_token_blocks_dataclasses_replace_vars_reconstruction_and_repr_leak(self):
        """F6: dataclasses.replace re-keying fails across Python 3.12 and 3.13+,
        _issued is absent from vars(tok), ApprovalToken(**vars(tok)) fails, and
        repr(tok) never leaks policy contents."""
        case_tok = self._make_case_token()
        secret_marker = "BAND-CONFIDENTIAL-MARKER-99"
        policy_tok = self._make_policy_token(
            _valid_policy(revocation=secret_marker)
        )

        for label, tok in (("case", case_tok), ("addition_policy", policy_tok)):
            with self.subTest(token_kind=label):
                for field_override in (
                    {"digest": b"\xff" * 32},
                    {"tenant_id": "tenant-other"},
                    {"approval_id": "approval-other"},
                ):
                    with self.assertRaises((TypeError, ValueError)) as caught:
                        dataclasses.replace(tok, **field_override)
                    self.assertIn(
                        "must be specified with replace()",
                        str(caught.exception),
                    )

                self.assertNotIn("_issued", vars(tok))
                self.assertFalse(hasattr(tok, "_issued"))

                with self.assertRaises(TypeError):
                    ApprovalToken(**vars(tok))

                with self.assertRaises(dataclasses.FrozenInstanceError):
                    tok.digest = b"\x00" * 32  # type: ignore[misc]

        rendered_repr = repr(policy_tok)
        self.assertNotIn(secret_marker, rendered_repr)
        self.assertNotIn("tolerance_bands", rendered_repr)
        self.assertNotIn("2026-10-15T18:00:00+00:00", rendered_repr)

    def test_F6_policy_is_deeply_immutable_and_isolated_from_caller_dict(self):
        """F6: nested dicts and lists on tok.policy are deep-frozen as MappingProxyType
        and tuple; mutating either tok.policy or the caller's original dict fails/isolates."""
        source = _valid_policy(
            tolerance_bands={
                "members": 20,
                "nested": {"cap": 5},
                "edges": ["resides_in", {"room": "101"}],
            }
        )
        tok = self._make_policy_token(source)

        self.assertIsInstance(tok.policy, MappingProxyType)
        self.assertIsInstance(tok.policy["tolerance_bands"], MappingProxyType)
        self.assertIsInstance(tok.policy["tolerance_bands"]["nested"], MappingProxyType)
        self.assertIsInstance(tok.policy["tolerance_bands"]["edges"], tuple)
        self.assertIsInstance(
            tok.policy["tolerance_bands"]["edges"][1], MappingProxyType
        )

        with self.assertRaises(TypeError):
            tok.policy["expiry"] = "2099-01-01T00:00:00+00:00"  # type: ignore[index]
        with self.assertRaises(TypeError):
            tok.policy["tolerance_bands"]["members"] = 100000  # type: ignore[index]
        with self.assertRaises(TypeError):
            tok.policy["tolerance_bands"]["nested"]["cap"] = 999  # type: ignore[index]
        with self.assertRaises(TypeError):
            tok.policy["tolerance_bands"]["edges"][0] = "forged"  # type: ignore[index]
        with self.assertRaises(TypeError):
            tok.policy["tolerance_bands"]["edges"][1]["room"] = "999"  # type: ignore[index]
        self.assertFalse(hasattr(tok.policy["tolerance_bands"]["edges"], "append"))

        # Mutating caller's original dict/list after construction cannot affect tok.policy.
        source["expiry"] = "2099-01-01T00:00:00+00:00"
        source["tolerance_bands"]["members"] = 99999
        source["tolerance_bands"]["nested"]["cap"] = 888
        source["tolerance_bands"]["edges"].append("injected")
        source["tolerance_bands"]["edges"][1]["room"] = "888"

        self.assertEqual(tok.policy["expiry"], "2026-10-15T18:00:00+00:00")
        self.assertEqual(tok.policy["tolerance_bands"]["members"], 20)
        self.assertEqual(tok.policy["tolerance_bands"]["nested"]["cap"], 5)
        self.assertEqual(len(tok.policy["tolerance_bands"]["edges"]), 2)
        self.assertEqual(tok.policy["tolerance_bands"]["edges"][1]["room"], "101")

        # Direct _deep_freeze contract on mixed nested containers and scalars.
        frozen = _deep_freeze({"a": [1, {"b": (2, [3])}], "c": False})
        self.assertIsInstance(frozen, MappingProxyType)
        self.assertIsInstance(frozen["a"], tuple)
        self.assertIsInstance(frozen["a"][1], MappingProxyType)
        self.assertEqual(frozen["a"][1]["b"], (2, (3,)))
        self.assertIs(frozen["c"], False)

    def test_F7_union_and_addition_policy_bounds_enforcement(self):
        """F7 (§5.6 Lock 1 / 0006 policy_shape): _assert_union and ApprovalToken enforce
        tagged-union invariants, reject empty/hollow policy terms, and accept valid 0/False
        scalar bounds."""
        self.assertEqual(KINDS, ("case", "addition_policy"))
        self.assertEqual(
            ADDITION_POLICY_FIELDS,
            (
                "criteria_version",
                "tolerance_bands",
                "template",
                "expiry",
                "revocation",
                "approver_ref",
            ),
        )

        # 1. Unknown kinds refused.
        for bad_kind in ("override", "", "CASE", "policy", None):
            with self.subTest(unknown_kind=repr(bad_kind)):
                with self.assertRaises(ValueError):
                    _assert_union(bad_kind, None)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    ApprovalToken(
                        _ISSUED,
                        tenant_id=_TENANT,
                        approval_id=_APPROVAL,
                        token_id=_TOKEN,
                        kind=bad_kind,  # type: ignore[arg-type]
                        digest=b"\x01" * 32,
                        policy=None,
                    )

        # 2. Case token carrying any policy is refused; addition_policy with None is refused.
        for case_policy in ({}, _valid_policy()):
            with self.subTest(case_with_policy=type(case_policy).__name__):
                with self.assertRaises(ValueError) as caught:
                    _assert_union("case", case_policy)
                self.assertIn("policy_shape", str(caught.exception))
                with self.assertRaises(ValueError):
                    ApprovalToken(
                        _ISSUED,
                        tenant_id=_TENANT,
                        approval_id=_APPROVAL,
                        token_id=_TOKEN,
                        kind="case",
                        digest=b"\x01" * 32,
                        policy=case_policy,
                    )

        with self.assertRaises(ValueError) as caught:
            _assert_union("addition_policy", None)
        self.assertIn("policy_shape", str(caught.exception))
        with self.assertRaises(ValueError):
            ApprovalToken(
                _ISSUED,
                tenant_id=_TENANT,
                approval_id=_APPROVAL,
                token_id=_TOKEN,
                kind="addition_policy",
                digest=b"\x01" * 32,
                policy=None,
            )

        # 3. Non-dict or empty dict policy refused for addition_policy.
        for bad_policy in ({}, [], (), "policy", 123):
            with self.subTest(bad_policy=repr(bad_policy)):
                with self.assertRaises(ValueError):
                    _assert_union("addition_policy", bad_policy)
                with self.assertRaises(ValueError):
                    ApprovalToken(
                        _ISSUED,
                        tenant_id=_TENANT,
                        approval_id=_APPROVAL,
                        token_id=_TOKEN,
                        kind="addition_policy",
                        digest=b"\x01" * 32,
                        policy=bad_policy,  # type: ignore[arg-type]
                    )

        # 4. Omitting any of the 6 fields or setting any to None/""/()/[]/{} is refused.
        hollow_values = (None, "", (), [], {})
        for field_name in ADDITION_POLICY_FIELDS:
            omitted = _valid_policy()
            del omitted[field_name]
            with self.subTest(omitted_field=field_name):
                with self.assertRaises(ValueError) as caught:
                    _assert_union("addition_policy", omitted)
                self.assertIn(field_name, str(caught.exception))
                with self.assertRaises(ValueError):
                    ApprovalToken(
                        _ISSUED,
                        tenant_id=_TENANT,
                        approval_id=_APPROVAL,
                        token_id=_TOKEN,
                        kind="addition_policy",
                        digest=b"\x01" * 32,
                        policy=omitted,
                    )

            for hollow in hollow_values:
                hollow_policy = _valid_policy(**{field_name: hollow})
                with self.subTest(field=field_name, hollow=repr(hollow)):
                    with self.assertRaises(ValueError) as caught:
                        _assert_union("addition_policy", hollow_policy)
                    self.assertIn(field_name, str(caught.exception))
                    with self.assertRaises(ValueError):
                        ApprovalToken(
                            _ISSUED,
                            tenant_id=_TENANT,
                            approval_id=_APPROVAL,
                            token_id=_TOKEN,
                            kind="addition_policy",
                            digest=b"\x01" * 32,
                            policy=hollow_policy,
                        )

        # 5. Valid 0 and False scalar bounds are accepted and preserved.
        for field_name, bound in (
            ("tolerance_bands", 0),
            ("tolerance_bands", False),
            ("revocation", False),
            ("expiry", 0),
        ):
            with self.subTest(scalar_field=field_name, bound=repr(bound)):
                bounded = _valid_policy(**{field_name: bound})
                _assert_union("addition_policy", bounded)
                tok = self._make_policy_token(bounded)
                self.assertEqual(tok.policy[field_name], bound)
                self.assertIs(type(tok.policy[field_name]), type(bound))

    def test_F7_digest_guard_rejects_empty_and_non_bytes(self):
        """F7: _assert_digest and ApprovalToken refuse empty or non-binary digests."""
        for bad_digest in (b"", bytearray(), "str", None, 123, [1, 2, 3]):
            with self.subTest(bad_digest=repr(bad_digest)):
                with self.assertRaises(ValueError) as caught:
                    _assert_digest(bad_digest)
                self.assertIn("binds nothing", str(caught.exception))
                with self.assertRaises(ValueError):
                    ApprovalToken(
                        _ISSUED,
                        tenant_id=_TENANT,
                        approval_id=_APPROVAL,
                        token_id=_TOKEN,
                        kind="case",
                        digest=bad_digest,  # type: ignore[arg-type]
                        policy=None,
                    )

        for good_digest in (b"\x01", b"\x02" * 32):
            with self.subTest(good_digest_len=len(good_digest)):
                _assert_digest(good_digest)
                tok = self._make_case_token(digest=good_digest)
                self.assertEqual(tok.digest, good_digest)

        # Non-empty bytearray is accepted by _assert_digest directly without cementing
        # mutable bytearray as an ApprovalToken digest.
        _assert_digest(bytearray(b"\x03" * 32))

    def test_F7_commit_fields_encoding_determinism_and_non_collision(self):
        """F7: commit_fields is deterministic, order-sensitive, boundary-non-colliding,
        and pinned to blake2b(32) with 2-byte field count + 8-byte big-endian length prefix."""
        sample_parts = (b"alpha", b"beta", b"gamma")
        digest = commit_fields(sample_parts)

        self.assertIsInstance(digest, bytes)
        self.assertEqual(len(digest), 32)
        self.assertEqual(digest, commit_fields(sample_parts))

        # Exact framing reference check (kills digest-width, count-prefix, length-prefix,
        # endianness, or ordering drift).
        expected = hashlib.blake2b(digest_size=32)
        expected.update(len(sample_parts).to_bytes(2, "big"))
        for part in sample_parts:
            expected.update(len(part).to_bytes(8, "big"))
            expected.update(part)
        self.assertEqual(digest, expected.digest())

        # Field-boundary non-collision.
        self.assertNotEqual(
            commit_fields((b"ab", b"c")),
            commit_fields((b"a", b"bc")),
        )
        self.assertNotEqual(
            commit_fields((b"", b"ab")),
            commit_fields((b"ab", b"")),
        )
        self.assertNotEqual(
            commit_fields((b"a",)),
            commit_fields((b"a", b"")),
        )
        self.assertNotEqual(
            commit_fields(()),
            commit_fields((b"",)),
        )

        # Order sensitivity.
        self.assertNotEqual(
            commit_fields((b"alpha", b"beta", b"gamma")),
            commit_fields((b"beta", b"alpha", b"gamma")),
        )
        self.assertNotEqual(
            commit_fields((b"alpha", b"beta", b"gamma")),
            commit_fields((b"alpha", b"gamma", b"beta")),
        )

    def test_F7_commit_policy_binds_all_six_terms_with_key_order_invariance(self):
        """F7: commit_policy commits over all 6 ADDITION_POLICY_FIELDS deterministically,
        moves when any single term changes, and stays invariant across JSON key ordering."""
        base = _valid_policy()
        base_digest = commit_policy(base)
        self.assertIsInstance(base_digest, bytes)
        self.assertEqual(len(base_digest), 32)
        self.assertEqual(base_digest, commit_policy(base))

        # Pin exact canonical JSON encoding (sort_keys=True, separators=(",", ":"))
        # and exact ADDITION_POLICY_FIELDS slot order.
        expected_policy_digest = commit_fields(
            tuple(
                json.dumps(base[f], sort_keys=True, separators=(",", ":")).encode()
                for f in ADDITION_POLICY_FIELDS
            )
        )
        self.assertEqual(
            base_digest,
            expected_policy_digest,
            "commit_policy drifted from canonical 6-term commit_fields encoding",
        )

        # JSON type separation: scalar 0 vs "0" and False vs "false" must never collide.
        self.assertNotEqual(
            commit_policy(_valid_policy(tolerance_bands=0)),
            commit_policy(_valid_policy(tolerance_bands="0")),
        )
        self.assertNotEqual(
            commit_policy(_valid_policy(revocation=False)),
            commit_policy(_valid_policy(revocation="false")),
        )

        # Mutating any 1 of the 6 terms changes commit_policy.
        term_mutations = (
            ("criteria_version", "criteria/v2"),
            ("tolerance_bands", {"members": 50, "percent": 5, "edges": ["resides_in"]}),
            ("template", "elevated-shelter"),
            ("expiry", "2026-10-16T18:00:00+00:00"),
            ("revocation", "two-person-revoke"),
            ("approver_ref", "officer-patel"),
        )
        self.assertEqual(
            [name for name, _ in term_mutations],
            list(ADDITION_POLICY_FIELDS),
        )
        for term, new_value in term_mutations:
            with self.subTest(mutated_term=term):
                mutated = _valid_policy(**{term: new_value})
                self.assertNotEqual(
                    commit_policy(mutated),
                    base_digest,
                    f"mutating policy term {term!r} failed to change commit_policy",
                )

        # Scalar bound flips (0 vs 1, False vs True) move commit_policy.
        self.assertNotEqual(
            commit_policy(_valid_policy(tolerance_bands=0)),
            commit_policy(_valid_policy(tolerance_bands=1)),
        )
        self.assertNotEqual(
            commit_policy(_valid_policy(revocation=False)),
            commit_policy(_valid_policy(revocation=True)),
        )

        # Dict key order invariance at top level and nested level.
        reordered = {
            "approver_ref": base["approver_ref"],
            "revocation": base["revocation"],
            "expiry": base["expiry"],
            "template": base["template"],
            "tolerance_bands": {
                "edges": ["resides_in"],
                "percent": 5,
                "members": 25,
            },
            "criteria_version": base["criteria_version"],
        }
        self.assertEqual(commit_policy(reordered), base_digest)

        # Adjacent-field boundary non-collision inside commit_policy.
        self.assertNotEqual(
            commit_policy(_valid_policy(template="ab", expiry="c")),
            commit_policy(_valid_policy(template="a", expiry="bc")),
        )


if __name__ == "__main__":
    unittest.main()
