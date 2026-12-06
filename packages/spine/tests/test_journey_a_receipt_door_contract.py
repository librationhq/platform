"""Zero-DB contract witness for Journey A's receipt door and intake models.

Complements live-PG Journey A E2E coverage (skipped by `road/check-fast`) by
pinning the pure in-process contracts of `packages/spine/api/receipt_door.py`
and `packages/spine/api/app.py` (`AppealIn`, `ReportIn`) under `road/check-fast`:

- F1: Strict canonical 43-char base64url token decoding (padding, standard
  `+`/`/` alphabet, wrong lengths, non-ASCII, and trailing-bit sibling chars).
- F2: Cross-tenant and cross-domain isolation, plus refusal of receipt keys
  and `SPINE_RECEIPT_KEY_ACCEPTED` on non-receipt domains.
- F3: Dedicated receipt key rotation (#601), immediate revocation when dropped,
  blank/whitespace/invisible fallback to `SPINE_SESSION_SECRET` with scoped
  WARNING logging only when present-and-blank, and `os.fsencode` handling of
  non-UTF-8 surrogate env values mixed with visible ASCII.
- F4: Total card-state mapping over `statespec.model.Base` and `Resolve`,
  merged-card opacity (`merged` -> `"unknown"`), and `Status.card_id` secrecy.
- F5: Multi-contest list rendering (#624) ordered ahead of `returned`, and
  `Status.folds` suppression of `DRAFTS["not_campus"]` (#1048) while preserving
  `SEATED["not_campus"]`.
- F6: Byte-exact parity of `SEATED` sentences with
  `exchange/SEATED_SENTENCES_2026-09-24.md` §3, `NOT_SEATED` draft marks,
  action-less `<form>` (never embedding a receipt in HTML), XSS escaping across
  `place`/`role`/contests/appeals, and `render_appeal()`/`deflection_page()`.
- F7: `AppealIn` and `ReportIn` trust boundaries (`extra="forbid"`, mixed
  anchor rejection, NUL/unpaired-surrogate rejection, client-supplied
  `source_channel`/`verification_tier` rejection, and appeal identity rules).

Scope limits: exercises pure cryptographic, rendering, state-map, and Pydantic
model contracts only; does not exercise PostgreSQL queries, RLS, HTTP routing,
staging writes, or browser/AT rendering (covered by DB-backed Journey A tests).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import html
import os
import pathlib
import re
import string
import unittest
import uuid
from unittest import mock

from pydantic import ValidationError

from packages.spine import ride_back
from packages.spine.api import app as api_app
from packages.spine.api import receipt_door as door
from packages.spine.api.app import AppealIn, ReportIn
from packages.spine.statespec import model

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
SEATED_REGISTER = REPO_ROOT / "exchange" / "SEATED_SENTENCES_2026-09-24.md"

# Fictional UUIDs and keys only (no long digit runs, no real credentials).
CAMPUS_A = "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"
CAMPUS_B = "b2c3d4e5-f6a7-4b8c-9d0e-1f2a3b4c5d6e"
REPORT_ID = "c3d4e5f6-a7b8-4c9d-8e0f-1a2b3c4d5e6f"
APPEAL_ID = "d4e5f6a7-b8c9-4d0e-9f1a-2b3c4d5e6f7a"
CARD_ID = "e5f6a7b8-c9d0-4e1f-8a2b-3c4d5e6f7a8b"

SESSION_S0 = "fictional-session-secret-zero"
SESSION_S1 = "fictional-session-secret-one"
SESSION_S2 = "fictional-session-secret-two"
KEY_K1 = "fictional-receipt-key-one"
KEY_K2 = "fictional-receipt-key-two"
KEY_K3 = "fictional-receipt-key-three"

RENDER_DOMAIN = b"libration.render\x00"
DEFLECTION_RENDER_DOMAIN = b"libration.deflection-render\x00"
B64URL_ALPHABET = (
    string.ascii_uppercase + string.ascii_lowercase + string.digits + "-_"
)
RECEIPT_LOGGER = "packages.spine.api.receipt_door"
_ENV_KEYS = (
    "SPINE_SESSION_SECRET",
    "SPINE_RECEIPT_KEY",
    "SPINE_RECEIPT_KEY_ACCEPTED",
)


def _receipt_env(
    *,
    session_secret: str = SESSION_S0,
    receipt_key: str | None = None,
    accepted_key: str | None = None,
):
    """Return a patch.dict context with explicit fictional receipt env vars."""
    env = {k: v for k, v in os.environ.items() if k not in _ENV_KEYS}
    env["SPINE_SESSION_SECRET"] = session_secret
    if receipt_key is not None:
        env["SPINE_RECEIPT_KEY"] = receipt_key
    if accepted_key is not None:
        env["SPINE_RECEIPT_KEY_ACCEPTED"] = accepted_key
    return mock.patch.dict(os.environ, env, clear=True)


def _forge_token(
    tenant_id: str,
    item_id: str,
    *,
    domain: bytes,
    key_bytes: bytes,
) -> str:
    """Forge a canonical 43-char token directly with explicit raw key bytes."""
    raw_id = uuid.UUID(item_id).bytes
    mac = hmac.new(
        key_bytes,
        domain + uuid.UUID(tenant_id).bytes + raw_id,
        hashlib.sha256,
    ).digest()[:16]
    return base64.urlsafe_b64encode(raw_id + mac).rstrip(b"=").decode("ascii")


def _find_token_with_char(
    char: str,
    *,
    tenant_id: str = CAMPUS_A,
    domain: bytes = door._DOMAIN,
) -> tuple[str, str]:
    """Deterministically find a fictional report UUID whose token contains `char`."""
    base_int = uuid.UUID(REPORT_ID).int
    for offset in range(1, 512):
        candidate_id = str(uuid.UUID(int=(base_int + offset) & ((1 << 128) - 1)))
        tok = door.token(tenant_id, candidate_id, domain=domain)
        if char in tok:
            return candidate_id, tok
    raise AssertionError(f"failed to find a token containing {char!r}")


def _parse_seated_section_3(text: str) -> dict[str, str]:
    """Extract §3's disposition -> sentence table from the seated register."""
    match = re.search(
        r"^## 3\..*?(?=^## 4\.|\Z)", text, flags=re.MULTILINE | re.DOTALL
    )
    if match is None:
        raise AssertionError("§3 missing from seated sentences register")
    rows: dict[str, str] = {}
    for line in match.group(0).splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 2 or cells[0] in ("disposition", "---"):
            continue
        rows[cells[0]] = cells[1]
    return rows


class ReceiptDoorTokenContractTest(unittest.TestCase):
    """F1 and F2: strict base64url decoding and tenant/domain isolation."""

    def test_f1_strict_base64url_rejects_padding_lengths_non_ascii_and_std_alphabet(
        self,
    ):
        with _receipt_env(session_secret=SESSION_S0, receipt_key=KEY_K1):
            tok = door.token(CAMPUS_A, REPORT_ID)
            self.assertEqual(len(tok), 43)
            self.assertTrue(all(ch in B64URL_ALPHABET for ch in tok))
            self.assertEqual(door.read(tok, CAMPUS_A), REPORT_ID)

            # 44-char padded token is refused.
            self.assertIsNone(door.read(tok + "=", CAMPUS_A))

            # Wrong lengths are refused.
            for bad in ("", tok[:-1], tok + "A", "A" * 42, "A" * 44):
                self.assertIsNone(door.read(bad, CAMPUS_A), f"accepted {bad!r}")

            # Non-ASCII characters at valid length are refused without raising.
            for bad in ("é" + tok[1:], tok[:-1] + "é", tok[:20] + "π" + tok[21:]):
                self.assertEqual(len(bad), 43)
                self.assertIsNone(door.read(bad, CAMPUS_A), f"accepted {bad!r}")

            # Standard base64 '+' and '/' equivalents of valid '-' / '_' tokens
            # decode to the identical 32 bytes under lenient urlsafe_b64decode
            # (and full standard base64 translation) but must be rejected.
            for url_ch, std_ch in (("-", "+"), ("_", "/")):
                cid, url_tok = _find_token_with_char(url_ch)
                self.assertEqual(door.read(url_tok, CAMPUS_A), cid)
                expected_raw = base64.b64decode(
                    url_tok + "=", altchars=b"-_", validate=True
                )
                std_tok = url_tok.replace(url_ch, std_ch)
                full_std_tok = url_tok.replace("-", "+").replace("_", "/")
                self.assertNotEqual(std_tok, url_tok)
                self.assertEqual(
                    base64.urlsafe_b64decode(std_tok + "="), expected_raw
                )
                self.assertEqual(
                    base64.b64decode(full_std_tok + "=", validate=True),
                    expected_raw,
                )
                for rejected in (std_tok, full_std_tok):
                    self.assertIsNone(
                        door.read(rejected, CAMPUS_A),
                        f"standard base64 char {std_ch!r} was accepted",
                    )

            # Flipping a character in the report id, first half of the MAC, or
            # trailing half of the MAC (index 40) breaks verification (guards
            # against MAC truncation).
            for pos in (10, 25, 40):
                flipped_ch = "B" if tok[pos] != "B" else "C"
                tampered = tok[:pos] + flipped_ch + tok[pos + 1 :]
                self.assertIsNone(
                    door.read(tampered, CAMPUS_A),
                    f"tampered token at index {pos} was accepted",
                )

    def test_f1_strict_base64url_rejects_trailing_bit_siblings(self):
        with _receipt_env(session_secret=SESSION_S0, receipt_key=KEY_K1):
            for domain, item_id in (
                (door._DOMAIN, REPORT_ID),
                (door.APPEAL_DOMAIN, APPEAL_ID),
            ):
                tok = door.token(CAMPUS_A, item_id, domain=domain)
                self.assertEqual(door.read(tok, CAMPUS_A, domain=domain), item_id)
                idx = B64URL_ALPHABET.index(tok[-1])
                self.assertEqual(
                    idx % 4,
                    0,
                    "canonical 32-byte base64url must have zero trailing bits",
                )
                canonical_raw = base64.b64decode(
                    tok + "=", altchars=b"-_", validate=True
                )
                self.assertEqual(len(canonical_raw), 32)
                for offset in (1, 2, 3):
                    sibling = tok[:-1] + B64URL_ALPHABET[idx + offset]
                    self.assertEqual(len(sibling), 43)
                    self.assertNotEqual(sibling, tok)
                    sibling_raw = base64.b64decode(
                        sibling + "=", altchars=b"-_", validate=True
                    )
                    self.assertEqual(
                        sibling_raw,
                        canonical_raw,
                        "sibling must decode to identical 32 bytes",
                    )
                    self.assertIsNone(
                        door.read(sibling, CAMPUS_A, domain=domain),
                        f"trailing-bit sibling offset={offset} opened receipt",
                    )

    def test_f2_cross_tenant_and_cross_domain_token_isolation(self):
        with _receipt_env(session_secret=SESSION_S0, receipt_key=KEY_K1):
            report_tok = door.token(CAMPUS_A, REPORT_ID)
            appeal_tok = door.token(
                CAMPUS_A, APPEAL_ID, domain=door.APPEAL_DOMAIN
            )

            # Report receipt opens only its own tenant and report domain.
            self.assertEqual(door.read(report_tok, CAMPUS_A), REPORT_ID)
            self.assertIsNone(
                door.read(report_tok, CAMPUS_A, domain=door.APPEAL_DOMAIN)
            )
            self.assertIsNone(door.read(report_tok, CAMPUS_B))
            self.assertIsNone(
                door.read(report_tok, CAMPUS_A, domain=RENDER_DOMAIN)
            )
            self.assertIsNone(
                door.read(report_tok, CAMPUS_A, domain=DEFLECTION_RENDER_DOMAIN)
            )

            # Appeal receipt opens only its own tenant and appeal domain.
            self.assertEqual(
                door.read(appeal_tok, CAMPUS_A, domain=door.APPEAL_DOMAIN),
                APPEAL_ID,
            )
            self.assertIsNone(door.read(appeal_tok, CAMPUS_A))
            self.assertIsNone(
                door.read(appeal_tok, CAMPUS_B, domain=door.APPEAL_DOMAIN)
            )
            self.assertIsNone(
                door.read(appeal_tok, CAMPUS_A, domain=DEFLECTION_RENDER_DOMAIN)
            )

    def test_f2_non_receipt_domain_refuses_receipt_keys_and_accepted_key(self):
        self.assertEqual(DEFLECTION_RENDER_DOMAIN, api_app._RENDER_DOMAIN)
        for non_receipt_domain in (RENDER_DOMAIN, DEFLECTION_RENDER_DOMAIN):
            with self.subTest(domain=non_receipt_domain):
                with _receipt_env(
                    session_secret=SESSION_S1,
                    receipt_key=KEY_K2,
                    accepted_key=KEY_K1,
                ):
                    render_tok = door.token(
                        CAMPUS_A, REPORT_ID, domain=non_receipt_domain
                    )
                    self.assertEqual(
                        door.read(
                            render_tok, CAMPUS_A, domain=non_receipt_domain
                        ),
                        REPORT_ID,
                    )

                    # Retired receipt key (SPINE_RECEIPT_KEY_ACCEPTED) cannot
                    # forge a non-receipt seal.
                    forged_with_accepted = _forge_token(
                        CAMPUS_A,
                        REPORT_ID,
                        domain=non_receipt_domain,
                        key_bytes=KEY_K1.encode("utf-8"),
                    )
                    self.assertIsNone(
                        door.read(
                            forged_with_accepted,
                            CAMPUS_A,
                            domain=non_receipt_domain,
                        )
                    )

                    # Current receipt key (SPINE_RECEIPT_KEY) cannot forge a
                    # non-receipt seal either.
                    forged_with_current = _forge_token(
                        CAMPUS_A,
                        REPORT_ID,
                        domain=non_receipt_domain,
                        key_bytes=KEY_K2.encode("utf-8"),
                    )
                    self.assertIsNone(
                        door.read(
                            forged_with_current,
                            CAMPUS_A,
                            domain=non_receipt_domain,
                        )
                    )

                    # Confirm the same accepted key DOES open receipt domains.
                    accepted_receipt = _forge_token(
                        CAMPUS_A,
                        REPORT_ID,
                        domain=door._DOMAIN,
                        key_bytes=KEY_K1.encode("utf-8"),
                    )
                    self.assertEqual(
                        door.read(accepted_receipt, CAMPUS_A), REPORT_ID
                    )

                # Changing SPINE_RECEIPT_KEY leaves non-receipt token valid,
                # while rotating SPINE_SESSION_SECRET invalidates it even when
                # the old session secret sits in SPINE_RECEIPT_KEY_ACCEPTED.
                with _receipt_env(
                    session_secret=SESSION_S1,
                    receipt_key=KEY_K3,
                    accepted_key=None,
                ):
                    self.assertEqual(
                        door.read(
                            render_tok, CAMPUS_A, domain=non_receipt_domain
                        ),
                        REPORT_ID,
                    )
                with _receipt_env(
                    session_secret=SESSION_S2,
                    receipt_key=KEY_K3,
                    accepted_key=SESSION_S1,
                ):
                    self.assertIsNone(
                        door.read(
                            render_tok, CAMPUS_A, domain=non_receipt_domain
                        )
                    )


class ReceiptDoorKeyRotationContractTest(unittest.TestCase):
    """F3: #601 key rotation, blank-key fallback/logging, and fsencode keys."""

    def test_f3_key_rotation_accepts_prior_key_and_revokes_dropped_key(self):
        for domain, item_id in (
            (door._DOMAIN, REPORT_ID),
            (door.APPEAL_DOMAIN, APPEAL_ID),
        ):
            with self.subTest(domain=domain):
                # Phase 0: pre-rotation, signed under SPINE_SESSION_SECRET.
                with _receipt_env(session_secret=SESSION_S0):
                    tok_s0 = door.token(CAMPUS_A, item_id, domain=domain)
                    self.assertEqual(
                        door.read(tok_s0, CAMPUS_A, domain=domain), item_id
                    )

                # Part A (session rotation before SPINE_RECEIPT_KEY is set):
                # SPINE_RECEIPT_KEY_ACCEPTED verifies prior session-signed
                # tokens while newly minted tokens are signed with the new
                # SPINE_SESSION_SECRET (never with the accepted key).
                with _receipt_env(
                    session_secret=SESSION_S1,
                    receipt_key=None,
                    accepted_key=SESSION_S0,
                ):
                    self.assertEqual(
                        door.read(tok_s0, CAMPUS_A, domain=domain), item_id
                    )
                    tok_s1 = door.token(CAMPUS_A, item_id, domain=domain)
                    self.assertEqual(
                        door.read(tok_s1, CAMPUS_A, domain=domain), item_id
                    )
                with _receipt_env(
                    session_secret=SESSION_S1,
                    receipt_key=None,
                    accepted_key=None,
                ):
                    self.assertEqual(
                        door.read(tok_s1, CAMPUS_A, domain=domain), item_id
                    )
                    self.assertIsNone(
                        door.read(tok_s0, CAMPUS_A, domain=domain)
                    )
                with _receipt_env(
                    session_secret=SESSION_S0,
                    receipt_key=None,
                    accepted_key=None,
                ):
                    self.assertIsNone(
                        door.read(tok_s1, CAMPUS_A, domain=domain)
                    )

                # Phase 1: cut over to SPINE_RECEIPT_KEY=K1, accepting S0.
                # The active SPINE_SESSION_SECRET (S1) must NOT verify receipt
                # tokens once SPINE_RECEIPT_KEY is configured.
                forged_s1 = _forge_token(
                    CAMPUS_A,
                    item_id,
                    domain=domain,
                    key_bytes=SESSION_S1.encode("utf-8"),
                )
                forged_s2 = _forge_token(
                    CAMPUS_A,
                    item_id,
                    domain=domain,
                    key_bytes=SESSION_S2.encode("utf-8"),
                )
                with _receipt_env(
                    session_secret=SESSION_S1,
                    receipt_key=KEY_K1,
                    accepted_key=SESSION_S0,
                ):
                    self.assertEqual(
                        door.read(tok_s0, CAMPUS_A, domain=domain), item_id
                    )
                    self.assertIsNone(
                        door.read(forged_s1, CAMPUS_A, domain=domain)
                    )
                    tok_k1 = door.token(CAMPUS_A, item_id, domain=domain)
                    self.assertEqual(
                        door.read(tok_k1, CAMPUS_A, domain=domain), item_id
                    )

                # Verify tok_k1 was signed with K1 (not S1, not S0).
                with _receipt_env(
                    session_secret=SESSION_S2,
                    receipt_key=KEY_K1,
                    accepted_key=None,
                ):
                    self.assertEqual(
                        door.read(tok_k1, CAMPUS_A, domain=domain), item_id
                    )
                with _receipt_env(session_secret=SESSION_S1):
                    self.assertIsNone(
                        door.read(tok_k1, CAMPUS_A, domain=domain)
                    )
                with _receipt_env(
                    session_secret=SESSION_S2, receipt_key=SESSION_S0
                ):
                    self.assertIsNone(
                        door.read(tok_k1, CAMPUS_A, domain=domain)
                    )

                # Phase 2: rotate K1 -> K2; K1 stays accepted, S0 is revoked,
                # and active SPINE_SESSION_SECRET (S2) cannot forge receipts.
                with _receipt_env(
                    session_secret=SESSION_S2,
                    receipt_key=KEY_K2,
                    accepted_key=KEY_K1,
                ):
                    self.assertIsNone(
                        door.read(tok_s0, CAMPUS_A, domain=domain)
                    )
                    self.assertIsNone(
                        door.read(forged_s2, CAMPUS_A, domain=domain)
                    )
                    self.assertEqual(
                        door.read(tok_k1, CAMPUS_A, domain=domain), item_id
                    )
                    tok_k2 = door.token(CAMPUS_A, item_id, domain=domain)
                    self.assertEqual(
                        door.read(tok_k2, CAMPUS_A, domain=domain), item_id
                    )

                # Phase 3: drop retired K1 from both env vars -> immediate reject;
                # active SPINE_SESSION_SECRET (S2) still cannot forge receipts.
                with _receipt_env(
                    session_secret=SESSION_S2,
                    receipt_key=KEY_K2,
                    accepted_key=None,
                ):
                    self.assertIsNone(
                        door.read(tok_k1, CAMPUS_A, domain=domain)
                    )
                    self.assertIsNone(
                        door.read(forged_s2, CAMPUS_A, domain=domain)
                    )
                    self.assertEqual(
                        door.read(tok_k2, CAMPUS_A, domain=domain), item_id
                    )

                # Blank/whitespace/invisible SPINE_RECEIPT_KEY_ACCEPTED is
                # ignored (cannot accept tokens forged with blank bytes).
                for blank in ("", "   ", "\u200b"):
                    forged_blank = _forge_token(
                        CAMPUS_A,
                        item_id,
                        domain=domain,
                        key_bytes=blank.encode("utf-8"),
                    )
                    with _receipt_env(
                        session_secret=SESSION_S2,
                        receipt_key=KEY_K2,
                        accepted_key=blank,
                    ):
                        self.assertIsNone(
                            door.read(forged_blank, CAMPUS_A, domain=domain)
                        )

    def test_f3_blank_receipt_key_falls_back_and_warns_only_when_present_and_blank(
        self,
    ):
        # Absent SPINE_RECEIPT_KEY: falls back silently (no WARNING).
        with _receipt_env(session_secret=SESSION_S0):
            with self.assertNoLogs(RECEIPT_LOGGER, level="WARNING"):
                expected_report = door.token(CAMPUS_A, REPORT_ID)
                expected_appeal = door.token(
                    CAMPUS_A, APPEAL_ID, domain=door.APPEAL_DOMAIN
                )

        # Non-blank SPINE_RECEIPT_KEY: signs with receipt key silently.
        with _receipt_env(session_secret=SESSION_S0, receipt_key=KEY_K1):
            with self.assertNoLogs(RECEIPT_LOGGER, level="WARNING"):
                keyed_tok = door.token(CAMPUS_A, REPORT_ID)
            self.assertNotEqual(keyed_tok, expected_report)

        # Present-and-blank SPINE_RECEIPT_KEY (empty, whitespace, invisible,
        # lone surrogate): falls back to SPINE_SESSION_SECRET and logs WARNING.
        for blank in ("", "   ", "\t\n", "\u200b", "\u200d", "\ufeff", "\udc80"):
            with self.subTest(blank=repr(blank)):
                with _receipt_env(
                    session_secret=SESSION_S0, receipt_key=blank
                ):
                    with self.assertLogs(
                        RECEIPT_LOGGER, level="WARNING"
                    ) as cm:
                        got_report = door.token(CAMPUS_A, REPORT_ID)
                    self.assertEqual(got_report, expected_report)
                    joined = "\n".join(cm.output)
                    self.assertIn("SPINE_RECEIPT_KEY", joined)
                    self.assertNotIn(SESSION_S0, joined)

                    with self.assertLogs(RECEIPT_LOGGER, level="WARNING"):
                        got_appeal = door.token(
                            CAMPUS_A, APPEAL_ID, domain=door.APPEAL_DOMAIN
                        )
                    self.assertEqual(got_appeal, expected_appeal)
                    # read() also falls back to SPINE_SESSION_SECRET under a
                    # blank receipt key, and refuses tokens signed with the
                    # raw blank bytes.
                    self.assertEqual(door.read(got_report, CAMPUS_A), REPORT_ID)
                    self.assertEqual(
                        door.read(
                            got_appeal, CAMPUS_A, domain=door.APPEAL_DOMAIN
                        ),
                        APPEAL_ID,
                    )
                    forged_raw_blank = _forge_token(
                        CAMPUS_A,
                        REPORT_ID,
                        domain=door._DOMAIN,
                        key_bytes=os.fsencode(blank),
                    )
                    self.assertIsNone(door.read(forged_raw_blank, CAMPUS_A))

                    # Non-receipt domains do not emit the receipt-key warning.
                    with self.assertNoLogs(RECEIPT_LOGGER, level="WARNING"):
                        door.token(CAMPUS_A, REPORT_ID, domain=RENDER_DOMAIN)
                        door.token(
                            CAMPUS_A, REPORT_ID, domain=DEFLECTION_RENDER_DOMAIN
                        )

                # Confirm the fallback token opens when receipt key is absent.
                with _receipt_env(session_secret=SESSION_S0):
                    self.assertEqual(door.read(got_report, CAMPUS_A), REPORT_ID)

        # Non-blank keys are used byte-for-byte (leading/trailing whitespace
        # and newlines are preserved, never stripped).
        padded_key = " fictional-key \n"
        trimmed_key = "fictional-key"
        with _receipt_env(session_secret=SESSION_S0, receipt_key=padded_key):
            with self.assertNoLogs(RECEIPT_LOGGER, level="WARNING"):
                padded_tok = door.token(CAMPUS_A, REPORT_ID)
            self.assertEqual(door.read(padded_tok, CAMPUS_A), REPORT_ID)
            self.assertEqual(
                padded_tok,
                _forge_token(
                    CAMPUS_A,
                    REPORT_ID,
                    domain=door._DOMAIN,
                    key_bytes=padded_key.encode("utf-8"),
                ),
            )
        with _receipt_env(session_secret=SESSION_S0, receipt_key=trimmed_key):
            trimmed_tok = door.token(CAMPUS_A, REPORT_ID)
            self.assertNotEqual(padded_tok, trimmed_tok)
            self.assertIsNone(door.read(padded_tok, CAMPUS_A))

    def test_f3_non_utf8_surrogate_env_key_uses_fsencode_without_error(self):
        surrogate_key = "fictional-key-\udc80"
        expected_raw = b"fictional-key-\x80"
        self.assertEqual(os.fsencode(surrogate_key), expected_raw)

        with _receipt_env(
            session_secret=SESSION_S0, receipt_key=surrogate_key
        ):
            with self.assertNoLogs(RECEIPT_LOGGER, level="WARNING"):
                tok = door.token(CAMPUS_A, REPORT_ID)
            self.assertEqual(door.read(tok, CAMPUS_A), REPORT_ID)
            # Token MAC must match exact os.fsencode bytes (not replacement/
            # ignored/backslash-escaped UTF-8 fallback bytes).
            self.assertEqual(
                tok,
                _forge_token(
                    CAMPUS_A,
                    REPORT_ID,
                    domain=door._DOMAIN,
                    key_bytes=expected_raw,
                ),
            )

        # Prior surrogate key works in SPINE_RECEIPT_KEY_ACCEPTED during rotation.
        with _receipt_env(
            session_secret=SESSION_S1,
            receipt_key=KEY_K2,
            accepted_key=surrogate_key,
        ):
            self.assertEqual(door.read(tok, CAMPUS_A), REPORT_ID)


class ReceiptDoorStateAndRenderingContractTest(unittest.TestCase):
    """F4, F5, and F6: state totality, multi-contest/folds, seated parity, XSS."""

    def test_f4_base_and_resolve_maps_are_total_and_merged_is_opaque(self):
        self.assertEqual(set(door.BASE_KEY), {b.value for b in model.Base})
        self.assertEqual(
            set(door.RESOLVE_KEY), {r.value for r in model.Resolve}
        )

        # Every non-None BASE_KEY target and every RESOLVE_KEY target is in DRAFTS.
        for base_val, mapped in door.BASE_KEY.items():
            if mapped is not None:
                self.assertIn(
                    mapped,
                    door.DRAFTS,
                    f"BASE_KEY[{base_val!r}] -> {mapped!r} missing from DRAFTS",
                )
        for resolve_val, mapped in door.RESOLVE_KEY.items():
            self.assertIsNotNone(
                mapped, f"RESOLVE_KEY[{resolve_val!r}] must not be None"
            )
            self.assertIn(
                mapped,
                door.DRAFTS,
                f"RESOLVE_KEY[{resolve_val!r}] -> {mapped!r} missing from DRAFTS",
            )

        # Total resolution over the full Base x Resolve product.
        for base in model.Base:
            for resolve in model.Resolve:
                key = door.BASE_KEY[base.value] or door.RESOLVE_KEY[resolve.value]
                self.assertIn(key, door.DRAFTS)

        # D-6: verified_resolved maps to "done" until proof finalizes
        # (resolved_pending_proof delegates to RESOLVE_KEY -> "done", never
        # "closed_verified").
        self.assertEqual(
            door.RESOLVE_KEY[model.Resolve.VERIFIED_RESOLVED.value], "done"
        )
        self.assertIsNone(
            door.BASE_KEY[model.Base.RESOLVED_PENDING_PROOF.value]
        )

        # Merged cards map to "unknown" and never reveal another report exists.
        self.assertEqual(door.BASE_KEY[model.Base.MERGED.value], "unknown")
        self.assertNotIn("unknown", door.SEATED)
        merged_words = door.DRAFTS["unknown"].lower()
        for forbidden in ("merge", "join", "duplicate", "another"):
            self.assertNotIn(forbidden, merged_words)

    def test_f4_card_id_never_leaks_into_rendered_html(self):
        for key in sorted(set(door.DRAFTS) | {"returned"}):
            for st in (
                door.Status(key, CARD_ID, None, None),
                door.Status(key, CARD_ID, "West Hall", "Facilities Desk"),
                door.Status(
                    key,
                    CARD_ID,
                    "West Hall",
                    "Facilities Desk",
                    contests=("You said this was wrong.",),
                    folds=(key == "not_campus"),
                ),
            ):
                page = door.render(st)
                self.assertNotIn(
                    CARD_ID,
                    page,
                    f"Status.card_id leaked into rendered HTML for {st!r}",
                )

    def test_f5_multi_contest_rendering_and_order_before_returned(self):
        c1 = "You said this was wrong. A named human holds that."
        c2 = "You said this was wrong. Answered: the decision stood."
        c3 = "You said this was wrong. Answered: record expired."

        # Zero contests: no list markup or contest labels.
        zero_html = door.render(door.Status("returned", CARD_ID, None, None))
        self.assertNotIn("<ul aria-labelledby=contests>", zero_html)
        self.assertNotIn(door.CONTEST_LIST, zero_html)
        self.assertNotIn("Contest 1:", zero_html)

        # One contest: single <p>, no list markup, precedes REENTERED_TRIAGE.
        one_html = door.render(
            door.Status("returned", CARD_ID, None, None, contests=(c1,))
        )
        self.assertIn(f"<p>{c1} <small>{door.NOT_SEATED}</small></p>", one_html)
        self.assertNotIn("<ul aria-labelledby=contests>", one_html)
        self.assertNotIn(door.CONTEST_LIST, one_html)
        self.assertNotIn("Contest 1:", one_html)
        self.assertLess(
            one_html.index(c1), one_html.index(door.REENTERED_TRIAGE)
        )

        # Two or more contests: ordered <ul aria-labelledby=contests> with
        # Contest {n}: items preceding REENTERED_TRIAGE.
        for contests in ((c1, c2), (c1, c2, c3)):
            multi_html = door.render(
                door.Status("returned", CARD_ID, None, None, contests=contests)
            )
            self.assertIn(
                f"<p><span id=contests>{door.CONTEST_LIST}</span> "
                f"<small>{door.NOT_SEATED}</small></p>"
                "<ul aria-labelledby=contests>",
                multi_html,
            )
            prev_pos = multi_html.index("<ul aria-labelledby=contests>")
            returned_pos = multi_html.index(door.REENTERED_TRIAGE)
            self.assertLess(prev_pos, returned_pos)
            for n, text in enumerate(contests, 1):
                item = (
                    f"<li><p>Contest {n}: {text} "
                    f"<small>{door.NOT_SEATED}</small></p></li>"
                )
                self.assertIn(item, multi_html)
                pos = multi_html.index(item)
                self.assertGreater(pos, prev_pos)
                self.assertLess(pos, returned_pos)
                prev_pos = pos

    def test_f5_not_campus_folds_suppresses_draft_pointer_and_preserves_seated(
        self,
    ):
        unfolded = door.render(
            door.Status("not_campus", CARD_ID, None, None, folds=False)
        )
        self.assertIn(f"<p>{door.SEATED['not_campus']}</p>", unfolded)
        self.assertIn(
            f"<p>{door.DRAFTS['not_campus']} "
            f"<small>{door.NOT_SEATED}</small></p>",
            unfolded,
        )

        c1 = "You said this was wrong. A named human holds that."
        for contests in ((), (c1,)):
            folded = door.render(
                door.Status(
                    "not_campus",
                    CARD_ID,
                    None,
                    None,
                    contests=contests,
                    folds=True,
                )
            )
            self.assertIn(f"<p>{door.SEATED['not_campus']}</p>", folded)
            self.assertNotIn(door.DRAFTS["not_campus"], folded)
            if contests:
                self.assertLess(
                    folded.index(c1), folded.index(door.SEATED["not_campus"])
                )

    def test_f6_seated_parity_draft_marks_and_no_receipt_in_form_action(self):
        register_rows = _parse_seated_section_3(
            SEATED_REGISTER.read_text(encoding="utf-8")
        )
        expected_full = {
            "received": register_rows["received (queued)"],
            "routed": register_rows["routed"],
            "done": register_rows["work recorded done"],
            "closed_verified": register_rows["verified (the fix held)"],
            "closed_unverified": register_rows["closed unverified"],
        }
        self.assertEqual(
            set(door.SEATED), set(expected_full) | {"not_campus"}
        )
        for key, expected_sentence in expected_full.items():
            self.assertEqual(
                door.SEATED[key],
                expected_sentence,
                f"SEATED[{key!r}] drifted from SEATED_SENTENCES_2026-09-24.md",
            )
        # `not_campus` carries the founder's first sentence byte-for-byte.
        not_campus_row = register_rows["not something the campus can act on"]
        first_sentence = not_campus_row.split(". ", 1)[0] + "."
        self.assertEqual(door.SEATED["not_campus"], first_sentence)

        # Draft mark exact wording.
        self.assertEqual(door.NOT_SEATED, "DRAFT — not seated")

        # Seated rendering omits NOT_SEATED on the seated paragraph and does
        # NOT duplicate the draft paragraph; D12 link notice is present.
        routed_seated = door.render(
            door.Status("routed", CARD_ID, "West Hall", "Facilities Desk")
        )
        expected_routed = (
            "<p>Your report about West Hall has been given to "
            "Facilities Desk.</p>"
        )
        d12_draft = (
            f"<p>{door.ANYONE_WITH_THE_LINK} "
            f"<small>{door.NOT_SEATED}</small></p>"
        )
        self.assertIn(expected_routed, routed_seated)
        self.assertNotIn(door.DRAFTS["routed"], routed_seated)
        self.assertIn(d12_draft, routed_seated)
        self.assertIn(ride_back.SAFETY, routed_seated)
        self.assertIn(ride_back.DRAFT_MARK, routed_seated)

        # Unfilled and partial-slot cases fall back cleanly to the drafted
        # sentence without leaking unfilled template placeholders.
        routed_draft_p = (
            f"<p>{door.DRAFTS['routed']} <small>{door.NOT_SEATED}</small></p>"
        )
        for place, role in (
            (None, None),
            ("West Hall", None),
            (None, "Facilities Desk"),
        ):
            with self.subTest(place=place, role=role):
                partial = door.render(
                    door.Status("routed", CARD_ID, place, role)
                )
                self.assertIn(routed_draft_p, partial)
                self.assertIn(d12_draft, partial)
                self.assertNotIn("{place}", partial)
                self.assertNotIn("{owner role}", partial)
                if place is not None:
                    self.assertNotIn(place, partial)
                if role is not None:
                    self.assertNotIn(role, partial)

        # Open states carry D11; closed/terminal states omit D11, and
        # `returned` carries its own sentence without a separate drafted D11.
        d11_draft = (
            f"<p>{door.NO_NEED_TO_REPORT_AGAIN} "
            f"<small>{door.NOT_SEATED}</small></p>"
        )
        for key in ("received", "unrouted", "routed", "reopened"):
            page = door.render(door.Status(key, CARD_ID, None, None))
            self.assertIn(d11_draft, page)
        for key in (
            "done",
            "closed_verified",
            "closed_unverified",
            "not_campus",
            "unknown",
        ):
            page = door.render(door.Status(key, CARD_ID, None, None))
            self.assertNotIn(door.NO_NEED_TO_REPORT_AGAIN, page)
        returned_page = door.render(door.Status("returned", CARD_ID, None, None))
        self.assertNotIn(d11_draft, returned_page)

        # Contest <form> has no action attribute (receipt never embedded).
        forms = re.findall(r"<form\b[^>]*>", routed_seated, flags=re.IGNORECASE)
        self.assertEqual(forms, ["<form method=post>"])
        self.assertNotIn("action=", forms[0].lower())

    def test_f6_xss_escaping_in_place_role_contests_and_appeal(self):
        xss_place = '<script>alert("place")</script>'
        xss_role = '"><img src=x onerror=alert(1)>'
        xss_c1 = "<script>alert('c1')</script>"
        xss_c2 = '<svg onload="alert(2)">'

        # Single-contest + routed (place & role slots).
        one_page = door.render(
            door.Status(
                "routed", CARD_ID, xss_place, xss_role, contests=(xss_c1,)
            )
        )
        for raw in (xss_place, xss_role, xss_c1):
            self.assertNotIn(raw, one_page)
            self.assertIn(html.escape(raw), one_page)
        self.assertNotIn("<script>", one_page.lower())
        self.assertNotIn("<img ", one_page.lower())

        # Multi-contest list escaping.
        multi_page = door.render(
            door.Status(
                "returned", CARD_ID, None, None, contests=(xss_c1, xss_c2)
            )
        )
        for raw in (xss_c1, xss_c2):
            self.assertNotIn(raw, multi_page)
            self.assertIn(html.escape(raw), multi_page)
        self.assertNotIn("<script>", multi_page.lower())
        self.assertNotIn("<svg ", multi_page.lower())

        # Appeal page escaping.
        appeal_page = door.render_appeal(xss_c1)
        self.assertNotIn(xss_c1, appeal_page)
        self.assertIn(html.escape(xss_c1), appeal_page)

    def test_f6_appeal_deflection_refused_and_unavailable_pages(self):
        appeal_text = "You said this was wrong. A named human holds that."
        appeal_page = door.render_appeal(appeal_text)
        self.assertIn(ride_back.SAFETY, appeal_page)
        self.assertIn(f"<h1>{door.TITLE}</h1>", appeal_page)
        self.assertIn(
            f"<p>{appeal_text} <small>{door.NOT_SEATED}</small></p>",
            appeal_page,
        )
        self.assertIn(
            f"<p>{door.ANYONE_WITH_THE_APPEAL_LINK} "
            f"<small>{door.NOT_SEATED}</small></p>",
            appeal_page,
        )
        self.assertNotIn(door.ANYONE_WITH_THE_LINK, appeal_page)
        self.assertNotIn("<form", appeal_page.lower())
        self.assertNotIn(door.CONTEST_LABEL, appeal_page)
        self.assertNotIn(door.CONTEST_BUTTON, appeal_page)
        self.assertIn(ride_back.DRAFT_MARK, appeal_page)

        # Deflection page when queued=True vs queued=False.
        queued_page = door.deflection_page(queued=True)
        self.assertIn(ride_back.SAFETY, queued_page)
        self.assertIn(f"<h1>{door.DEFLECTION_HEADING}</h1>", queued_page)
        for line in door.DEFLECTION_SAYS:
            self.assertIn(
                f"<p>{html.escape(line)} <small>{door.NOT_SEATED}</small></p>",
                queued_page,
            )
        self.assertIn(
            f"<p>{door.CONTEST_QUEUED} <small>{door.NOT_SEATED}</small></p>",
            queued_page,
        )
        self.assertNotIn(door.CONTEST_RECEIVED, queued_page)
        self.assertNotIn("<form", queued_page.lower())
        self.assertIn(ride_back.DRAFT_MARK, queued_page)

        engaged_page = door.deflection_page(queued=False)
        self.assertIn(ride_back.SAFETY, engaged_page)
        self.assertIn(
            f"<p>{door.CONTEST_RECEIVED} <small>{door.NOT_SEATED}</small></p>",
            engaged_page,
        )
        self.assertNotIn(door.CONTEST_QUEUED, engaged_page)

        # Refused and unavailable pages carry safety line, mark, and no form.
        refused = door.refused_page()
        self.assertIn(ride_back.SAFETY, refused)
        self.assertIn(door.REFUSED, refused)
        self.assertIn(ride_back.DRAFT_MARK, refused)
        self.assertNotIn("<form", refused.lower())

        unavailable = door.unavailable_page()
        self.assertIn(ride_back.SAFETY, unavailable)
        self.assertIn(door.UNAVAILABLE, unavailable)
        self.assertIn(ride_back.DRAFT_MARK, unavailable)
        self.assertNotIn("<form", unavailable.lower())


class ReceiptDoorInputTrustBoundaryTest(unittest.TestCase):
    """F7: AppealIn and ReportIn Pydantic trust boundaries."""

    def test_f7_appeal_in_forbids_extras_mixed_anchors_and_unstorable_text(
        self,
    ):
        self.assertEqual(AppealIn.model_config.get("extra"), "forbid")

        # Valid anchored and unanchored forms.
        self.assertEqual(AppealIn(receipt="fictional-receipt").receipt, "fictional-receipt")
        self.assertEqual(
            AppealIn(where="West Hall", when="this morning").where,
            "West Hall",
        )
        self.assertIsNone(AppealIn().receipt)

        # Extra fields are refused.
        with self.assertRaises(ValidationError) as ctx:
            AppealIn(receipt="fictional-receipt", forged_actor="operator")
        self.assertTrue(
            any(err["type"] == "extra_forbidden" for err in ctx.exception.errors())
        )

        # Mixed anchored + unanchored combinations are refused, including
        # empty-string receipt (truthiness regression guard: `receipt is not None`).
        for bad_kwargs in (
            {"receipt": "fictional-receipt", "where": "West Hall"},
            {"receipt": "fictional-receipt", "when": "yesterday"},
            {
                "receipt": "fictional-receipt",
                "where": "West Hall",
                "when": "yesterday",
            },
            {"receipt": "", "where": "West Hall"},
            {"receipt": "", "when": "yesterday"},
        ):
            with self.subTest(bad_kwargs=bad_kwargs):
                with self.assertRaises(ValidationError):
                    AppealIn(**bad_kwargs)

        # Length caps (`max_length` and `min_length`) are enforced.
        self.assertEqual(len(AppealIn(receipt="a" * 512).receipt), 512)
        self.assertEqual(len(AppealIn(where="a" * 500, when="a" * 200).where), 500)
        for field, bad_len_val in (
            ("receipt", "a" * 513),
            ("where", ""),
            ("where", "a" * 501),
            ("when", ""),
            ("when", "a" * 201),
        ):
            with self.subTest(field=field, length=len(bad_len_val)):
                with self.assertRaises(ValidationError):
                    AppealIn(**{field: bad_len_val})

        # NUL bytes and unpaired surrogates are refused in every text field.
        for field in ("receipt", "where", "when"):
            for bad_val in ("abc\x00def", "abc\ud800def", "abc\udcffdef"):
                with self.subTest(field=field, bad_val=repr(bad_val)):
                    with self.assertRaises(ValidationError):
                        AppealIn(**{field: bad_val})

    def test_f7_report_in_forbids_extras_and_enforces_provenance_and_identity(
        self,
    ):
        self.assertEqual(ReportIn.model_config.get("extra"), "forbid")

        # Valid plain web report (anonymous and self-identified).
        plain = ReportIn(content_text="Broken stair light in West Hall.")
        self.assertIsNone(plain.reporter_ref)
        identified = ReportIn(
            reporter_ref="wren@example.edu",
            content_text="Broken stair light in West Hall.",
        )
        self.assertEqual(identified.reporter_ref, "wren@example.edu")

        # Client-supplied source_channel, verification_tier, provenance, or
        # any unknown extra field is refused.
        for extra_field, extra_val in (
            ("source_channel", "operator_console"),
            ("verification_tier", "operator"),
            ("provenance", {"source": "forged"}),
            ("unexpected_flag", True),
        ):
            with self.subTest(extra_field=extra_field):
                with self.assertRaises(ValidationError) as ctx:
                    ReportIn(
                        content_text="Broken stair light in West Hall.",
                        **{extra_field: extra_val},
                    )
                self.assertTrue(
                    any(
                        err["type"] == "extra_forbidden"
                        for err in ctx.exception.errors()
                    )
                )

        # NUL and unpaired surrogates are refused in content_text / reporter_ref.
        for bad_val in ("text\x00nul", "text\ud800surrogate", "text\udcfflow"):
            with self.subTest(bad_val=repr(bad_val)):
                with self.assertRaises(ValidationError):
                    ReportIn(content_text=bad_val)
                with self.assertRaises(ValidationError):
                    ReportIn(
                        reporter_ref=bad_val,
                        content_text="Valid report text.",
                    )

        # Length caps (`max_length` and `min_length`) are enforced.
        self.assertEqual(
            len(
                ReportIn(
                    reporter_ref="a" * 320, content_text="b" * 20000
                ).content_text
            ),
            20000,
        )
        for bad_kwargs in (
            {"content_text": ""},
            {"content_text": "a" * 20001},
            {"reporter_ref": "a" * 321, "content_text": "Valid report text."},
        ):
            with self.subTest(bad_kwargs_keys=sorted(bad_kwargs)):
                with self.assertRaises(ValidationError):
                    ReportIn(**bad_kwargs)

        # Anchored appeal names nobody (including empty-string receipt);
        # unanchored appeal requires visible identity.
        self.assertIsNotNone(
            ReportIn(
                content_text="Handling was wrong.",
                appeal=AppealIn(receipt="fictional-receipt"),
            ).appeal
        )
        for anchored_receipt in ("fictional-receipt", ""):
            with self.subTest(anchored_receipt=repr(anchored_receipt)):
                with self.assertRaises(ValidationError):
                    ReportIn(
                        reporter_ref="wren@example.edu",
                        content_text="Handling was wrong.",
                        appeal=AppealIn(receipt=anchored_receipt),
                    )

        self.assertIsNotNone(
            ReportIn(
                reporter_ref="wren@example.edu",
                content_text="Unaddressed hazard in West Hall.",
                appeal=AppealIn(where="West Hall"),
            ).appeal
        )
        for missing_id in (None, "", "   ", "\u200b"):
            with self.subTest(missing_id=repr(missing_id)):
                with self.assertRaises(ValidationError):
                    ReportIn(
                        reporter_ref=missing_id,
                        content_text="Unaddressed hazard in West Hall.",
                        appeal=AppealIn(where="West Hall"),
                    )


if __name__ == "__main__":
    unittest.main()
