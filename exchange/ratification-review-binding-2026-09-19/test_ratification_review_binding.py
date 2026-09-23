"""Unexecuted stdlib contracts for the whole review-binding helper.

Fictional keys and identities only. No key store, DB, HTTP, mocks or product
substitutions. Deliberately signed malformed inputs challenge strict parsing;
having a fixture signing key is not an authority or attacker capability claim.
"""
import base64
from dataclasses import replace
import hashlib
import hmac
import json
import unittest
from uuid import UUID, uuid4

import ratification_review_binding as binding


KEY = b"fictional-ratification-review-key"
OTHER_KEY = b"fictional-rotated-review-key"
TENANT = UUID("00000000-0000-4000-8000-000000000001")
CARD = UUID("00000000-0000-4000-8000-000000000002")
OPERATOR = UUID("00000000-0000-4000-8000-000000000003")
ACTOR = "  fictional-operator  "
REASON = "  Fictional explanation\nkept verbatim: café.  "


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode("ascii")


def encode(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def unpack(token):
    encoded, tag = token.split(".")
    return json.loads(base64.urlsafe_b64decode(encoded + "=" * (-len(encoded) % 4))), tag


def signed(body, *, raw=None, key=KEY):
    # Independently spell the wire domain; do not call the subject's signer.
    raw = canonical(body) if raw is None else raw
    tag = hmac.new(key, b"libration/ratification/operation-envelope/v1\0" + raw,
                   hashlib.sha256).hexdigest()
    return encode(raw) + "." + tag


class ReviewBindingContracts(unittest.TestCase):
    def setUp(self):
        self.context = binding.Context(TENANT, CARD, OPERATOR, ACTOR)
        self.proposal = binding.Proposal("access.entrance", "fictional-hall", "routine", True, REASON)
        self.payload = dict(issue_class="access.entrance", entities=["fictional-hall"],
            urgency="routine", safety_adjacent=True, ratification_reason=REASON)
        self.state = dict(card={"base": "triaged", "resolve": "none", "version": 7},
            sources={"report": "fictional-source/v2"},
            authority={"issuer": "fictional-authority", "version": 11, "shield": "fictional-shield/v3"},
            predecessor={"covered": True, "prior_operation": None})
        self.token = self.prepare()

    def prepare(self, **changes):
        args = dict(context=self.context, proposal=self.proposal, review_state=self.state,
            expected_literal="claim.ratified", expected_payload=self.payload, review_key=KEY)
        args.update(changes)
        return binding.prepare_review(**args)

    def authenticate(self, token=None, **changes):
        args = dict(context=self.context, proposal=self.proposal, review_key=KEY)
        args.update(changes)
        return binding.authenticate_operation(self.token if token is None else token, **args)

    def fresh(self, token=None, **changes):
        args = dict(context=self.context, proposal=self.proposal, review_state=self.state,
            expected_literal="claim.ratified", expected_payload=self.payload, review_key=KEY)
        args.update(changes)
        return binding.verify_current_review(self.token if token is None else token, **args)

    def record(self, token=None, **changes):
        selected = self.token if token is None else token
        op = UUID(unpack(selected)[0]["operation_id"])
        args = dict(context=self.context, proposal=self.proposal, staging_id=op,
            tenant_id=TENANT, card_id=CARD, literal="claim.ratified", actor_type="human",
            actor_ref=ACTOR, payload=self.payload, review_key=KEY)
        args.update(changes)
        return binding.verify_record(selected, **args)

    def refuses(self, call):
        with self.assertRaises(binding.BindingRefused) as caught:
            call()
        self.assertEqual(str(caught.exception), "Ratification binding refused.")
        self.assertNotIn(REASON, str(caught.exception))

    def test_issued_bundle_has_only_decodable_metadata_and_opaque_commitments(self):
        body, tag = unpack(self.token)
        self.assertEqual(set(body), {"format", "operation_id", "tenant_id", "card_id", "action",
            "operator_id", "actor_ref", "literal", "proposal_commitment", "review_commitment", "record_commitment"})
        self.assertEqual((body["actor_ref"], body["action"], body["literal"]),
                         (ACTOR, "operator_ratify", "claim.ratified"))
        self.assertNotIn(REASON, json.dumps(body, ensure_ascii=False))
        self.assertNotIn("fictional-hall", json.dumps(body))
        self.assertNotIn("fictional-shield", json.dumps(body))
        first = self.authenticate()
        self.assertEqual(first.operation_id.version, 4)
        self.assertEqual(self.fresh(), first)
        self.assertEqual(self.record(), first)
        self.assertEqual(first.actor_ref, ACTOR)
        self.assertNotIn(REASON, repr(self.proposal))
        self.assertNotIn(ACTOR, repr(first))
        self.assertEqual(self.token, signed(body))

    def test_four_domains_bind_exact_inputs_and_distinct_operations(self):
        body, _ = unpack(self.token)
        scope = {key: body[key] for key in ("operation_id", "tenant_id", "card_id", "action", "operator_id")}
        proposed = dict(issue_class=self.proposal.issue_class, entity_ref=self.proposal.entity_ref,
            urgency=self.proposal.urgency, safety_adjacent=True, reason=REASON)
        record = dict(staging_id=body["operation_id"], tenant_id=str(TENANT), card_id=str(CARD),
            literal="claim.ratified", actor={"type": "human", "ref": ACTOR}, payload=self.payload)
        inputs = {"proposal": dict(**scope, proposal=proposed), "record": record,
            "review": dict(**scope, actor_ref=ACTOR, literal="claim.ratified",
                proposal_commitment=body["proposal_commitment"], record_commitment=body["record_commitment"], state=self.state)}
        for kind, value in inputs.items():
            digest = hmac.new(KEY, f"libration/ratification/{kind}/v1\0".encode(), hashlib.sha256)
            digest.update(canonical(value))
            self.assertEqual(body[kind+"_commitment"], digest.hexdigest())
        second, _ = unpack(self.prepare())
        self.assertNotEqual(body["operation_id"], second["operation_id"])
        for key in ("proposal_commitment", "review_commitment", "record_commitment"):
            self.assertNotEqual(body[key], second[key])
        self.assertEqual(len({body[key] for key in ("proposal_commitment", "review_commitment", "record_commitment")}), 3)

    def test_unsigned_field_tampering_and_wrong_key_are_uniformly_refused(self):
        body, tag = unpack(self.token)
        for key, value in body.items():
            with self.subTest(field=key):
                changed = {**body, key: value + "x"}
                self.refuses(lambda: self.authenticate(encode(canonical(changed))+"."+tag))
        flipped = self.token[:-1] + ("0" if self.token[-1] != "0" else "1")
        for token in (flipped, self.token+".", "", b"token"):
            self.refuses(lambda: self.authenticate(token))
        self.refuses(lambda: binding.authenticate_operation(None, context=self.context,
            proposal=self.proposal, review_key=KEY))
        for operation in (self.authenticate, self.fresh, self.record):
            self.refuses(lambda: operation(review_key=OTHER_KEY))
        for key in (b"", "fictional", bytearray(KEY), None):
            self.refuses(lambda: self.prepare(review_key=key))

    def test_wrong_tenant_card_operator_or_source_identity_cannot_match(self):
        for field in ("tenant_id", "card_id", "operator_id"):
            changed = replace(self.context, **{field: uuid4()})
            self.refuses(lambda: self.authenticate(context=changed))
            self.refuses(lambda: self.fresh(context=changed))
        for field in ("staging_id", "tenant_id", "card_id"):
            self.refuses(lambda: self.record(**{field: uuid4()}))
        self.refuses(lambda: self.record(actor_type="system_job"))
        self.refuses(lambda: self.record(actor_ref=ACTOR.strip()))
        # Identical content in a later deliberately issued operation is distinct.
        second = self.prepare()
        self.refuses(lambda: self.record(staging_id=UUID(unpack(second)[0]["operation_id"])))

    def test_changed_current_handle_allows_original_receipt_but_stales_fresh_act(self):
        renamed = replace(self.context, actor_ref="fictional-current-handle")
        old = self.authenticate(context=renamed)
        self.assertEqual(old.actor_ref, ACTOR)
        self.assertEqual(self.record(context=renamed), old)
        self.refuses(lambda: self.fresh(context=renamed))
        self.refuses(lambda: self.record(context=renamed, actor_ref=renamed.actor_ref))

    def test_verbatim_proposal_changes_and_typed_fields_are_not_normalized(self):
        for field, value in (("issue_class", "access.lift"), ("entity_ref", "fictional-other"),
                ("urgency", "critical"), ("safety_adjacent", False), ("reason", REASON.strip()),
                ("reason", REASON.replace("é", "e\u0301"))):
            changed = replace(self.proposal, **{field: value})
            self.refuses(lambda: self.authenticate(proposal=changed))
        for field, value in (("issue_class", 3), ("entity_ref", None), ("urgency", []),
                ("safety_adjacent", 1), ("safety_adjacent", "true"), ("reason", b"reason")):
            self.refuses(lambda: replace(self.proposal, **{field: value}))
        for field in ("tenant_id", "card_id", "operator_id"):
            self.refuses(lambda: replace(self.context, **{field: str(getattr(self.context, field))}))
        self.refuses(lambda: replace(self.context, actor_ref=3))
        self.refuses(lambda: self.prepare(expected_payload={**self.payload, "ratification_reason": REASON.strip()}))

    def test_every_current_state_section_stales_without_changing_card_base(self):
        for section in ("card", "sources", "authority", "predecessor"):
            state = {**self.state, section: {**self.state[section], "changed_version": "fictional-next"}}
            self.refuses(lambda: self.fresh(review_state=state))
            # A receipt authenticates the original operation, not today's state.
            self.assertEqual(self.record(), self.authenticate())
        reordered = {key: dict(reversed(list(value.items()))) for key, value in reversed(list(self.state.items()))}
        self.assertEqual(self.fresh(review_state=reordered), self.authenticate())

    def test_first_pending_and_published_supersession_shapes_remain_distinct(self):
        for prior in (None, 17):
            payload = {**self.payload, "supersedes_seq": prior}
            token = self.prepare(expected_literal="claim.reratified", expected_payload=payload)
            actual = self.authenticate(token)
            self.assertEqual(self.fresh(token, expected_literal="claim.reratified", expected_payload=payload), actual)
            self.assertEqual(self.record(token, literal="claim.reratified", payload=payload), actual)
            other = {**payload, "supersedes_seq": 18 if prior is None else None}
            self.refuses(lambda: self.record(token, literal="claim.reratified", payload=other))
        self.refuses(lambda: self.prepare(expected_payload={**self.payload, "supersedes_seq": None}))
        self.refuses(lambda: self.prepare(expected_literal="claim.reratified"))
        for invalid in (True, False, 0, -1, 17.0, "17"):
            self.refuses(lambda: self.prepare(expected_literal="claim.reratified",
                expected_payload={**self.payload, "supersedes_seq": invalid}))

    def test_complete_actual_record_is_required_and_transport_actor_is_not_body(self):
        changes = [dict(self.payload, issue_class="access.lift"),
            dict(self.payload, entities=["fictional-other"]), dict(self.payload, urgency="urgent"),
            dict(self.payload, safety_adjacent=False), dict(self.payload, ratification_reason=REASON+"!"),
            dict(self.payload, extra="fictional-extra"), dict(self.payload, _actor={"type":"human","ref":ACTOR}),
            {key: value for key, value in self.payload.items() if key != "ratification_reason"},
            dict(self.payload, entities=tuple(self.payload["entities"])), dict(self.payload, safety_adjacent=1)]
        for payload in changes:
            self.refuses(lambda: self.record(payload=payload))
        self.refuses(lambda: self.record(literal="claim.reratified", payload={**self.payload,"supersedes_seq":None}))
        self.assertEqual(self.record(payload=dict(reversed(list(self.payload.items())))), self.authenticate())

    def test_signed_noncanonical_and_structurally_invalid_envelopes_refuse(self):
        body, tag = unpack(self.token)
        raw = canonical(body)
        duplicate = raw[:-1] + b',"format":"ratification-operation/v1"}'
        for alternate in (json.dumps(body, indent=2).encode(), duplicate, b'\xef\xbb\xbf'+raw,
                          raw.replace(b'"actor_ref"', b'"actor_\\u0072ef"')):
            self.refuses(lambda: self.authenticate(signed(body, raw=alternate)))
        encoded = self.token.split(".")[0]
        self.refuses(lambda: self.authenticate(encoded+"=."+tag))
        for change in ({"format":"ratification-operation/v2"}, {"action":"other"},
                {"operator_id":"00000000-0000-4000-8000-00000000000A"},
                {"operation_id":UUID(body["operation_id"]).hex}, {"literal":"route.resolved"},
                {"actor_ref":None}, {"proposal_commitment":"A"*64}, {"record_commitment":False},
                {"review_commitment":"0"*63}, {"extra":"not-admitted"}):
            self.refuses(lambda: self.authenticate(signed({**body, **change})))
        for field in body:
            self.refuses(lambda: self.authenticate(signed({key:value for key,value in body.items() if key!=field})))

    def test_nonfinite_ambiguous_or_cyclic_review_state_refuses_without_coercion(self):
        for value in (float("nan"), float("inf"), -float("inf"), (1,2), {1:"integer-key"}, b"bytes", object()):
            self.refuses(lambda: self.prepare(review_state={**self.state,"sources":value}))
        cycle = [];cycle.append(cycle)
        self.refuses(lambda: self.prepare(review_state={**self.state,"sources":cycle}))
        self.refuses(lambda: self.prepare(review_state={"card":self.state["card"]}))
        self.refuses(lambda: self.prepare(review_state={**self.state,"unversioned_extra":None}))
        for value, changed in ((1, 1.0), (1.0, True), (True, 1), (None, "null"), ("1", 1)):
            state = {**self.state,"sources":{"version":value}}
            token = self.prepare(review_state=state)
            other = {**self.state,"sources":{"version":changed}}
            self.refuses(lambda: self.fresh(token, review_state=other))

    def test_bounded_wire_and_deep_nesting_refuse_without_partial_binding(self):
        # 4096 is the explicit transport bound; check both unauthenticated input
        # and issuance without adding a review-state/body policy to the helper.
        for envelope in ("A"*4097, "A"*100000+"."+"0"*64):
            self.refuses(lambda: self.authenticate(envelope))
        for actor in ("x"*4097, "\u2603"*1000):
            self.refuses(lambda: self.prepare(context=replace(self.context, actor_ref=actor)))
        nested = b"["*1300 + b"0" + b"]"*1300
        token = signed({}, raw=nested)
        self.assertLessEqual(len(token), 4096)
        self.refuses(lambda: self.authenticate(token))
        # The widest escaping among existing printable ASCII handle bytes
        # remains comfortably admitted; no handle normalization occurs.
        escaped = replace(self.context, actor_ref="\\"*64)
        token = self.prepare(context=escaped)
        self.assertLess(len(token), 2048)
        self.assertEqual(self.authenticate(token, context=escaped).actor_ref, escaped.actor_ref)

    def test_business_authority_expiry_and_storage_are_not_invented_by_binding(self):
        # Shape binding deliberately does not decide business validity/authority.
        # These values cannot be issued by a real route without its validators.
        proposal = binding.Proposal("", "", "unqualified-value", False, "")
        payload = dict(issue_class="", entities=[""], urgency="unqualified-value",
                       safety_adjacent=False, ratification_reason="")
        token = self.prepare(proposal=proposal, expected_payload=payload)
        self.assertEqual(self.authenticate(token, proposal=proposal).actor_ref, ACTOR)
        body, _ = unpack(token)
        self.assertTrue(set(body).isdisjoint({"expires_at","issued_at","key_id","permission","confirmed","committed"}))
        # Rotation refusal is not a guarantee that an old key is retained.
        self.refuses(lambda: self.authenticate(token, proposal=proposal, review_key=OTHER_KEY))
        self.assertEqual(self.authenticate(token, proposal=proposal, review_key=KEY).operation_id,
                         UUID(body["operation_id"]))


def load_tests(loader, tests, pattern):
    return loader.loadTestsFromTestCase(ReviewBindingContracts)
