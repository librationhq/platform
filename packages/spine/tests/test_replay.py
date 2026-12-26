# G-14 piece 6 · RECORDED-TRANSCRIPT REPLAY (Q-8's CI half). RED-FIRST.
#
# A replay harness is the easiest thing in this repo to make dishonest,
# and every dishonest version reads as a kindness: skip what is missing,
# replay what is stale, test a copy instead of the thing. The two
# witnesses that matter are the ones that FAIL those kindnesses —
# `..._MISSING_recording_FAILS` and `..._STALE_recording_FAILS` — because
# a harness with either hole reports green for a golden set it never ran.
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.pipeline import run_pipeline  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402
from packages.spine.tests.test_prompts import superseded_turn  # noqa: E402
from packages.spine.understand import prompts as P  # noqa: E402
from packages.spine.understand.prompts import (  # noqa: E402
    graph_release_in_force, prompts_for)
from packages.spine.understand.replay import (  # noqa: E402
    RecordingMissing, RecordingStale, load_transcript,
    _replay_client, prompt_fingerprint, replay_pipeline,
    verify_transcript)

T = db_util.TENANT

PROMPT = "classify this report"


def _transcript(**over):
    base = {"u1": {"prompt_sha256": prompt_fingerprint(PROMPT),
                   "response": {"rationale": "because", "confidence": 0.8,
                                "campus_relevant": True,
                                "emergency_like": False,
                                "person_implicating": False}}}
    base.update(over)
    return base


class ReplayTest(unittest.TestCase):
    def test_a_recorded_step_replays_its_answer(self):
        seen = []
        call = _replay_client(_transcript())
        out = call("u1", PROMPT, lambda: seen.append(1))
        self.assertTrue(out["campus_relevant"])
        self.assertEqual(seen, [1],
                         "replay must report progress like the real "
                         "contract does — without it the runner judges "
                         "every replayed step `first_progress`")

    def test_a_MISSING_recording_FAILS_it_never_skips(self):
        """AC-8: a gate command that is not found is a FAILURE. A golden
        set with a missing transcript is the same thing one layer in."""
        call = _replay_client(_transcript())
        with self.assertRaises(RecordingMissing):
            call("u2", PROMPT, lambda: None)

    def test_a_STALE_recording_FAILS_rather_than_answering_yesterday(self):
        """THE ONE. §5.1 seals `prompt_hash` into `ai_runs` because the
        prompt is part of what was asked. Replaying an old answer to a
        new question is worse than untested — it LOOKS tested."""
        call = _replay_client(_transcript())
        with self.assertRaises(RecordingStale):
            call("u1", "a completely different prompt", lambda: None)

    def test_the_fingerprint_is_the_SAME_digest_the_store_seals(self):
        """A transcript keyed by a digest the store does not use could
        drift from the sealed record without either side noticing."""
        from packages.spine.understand.runs import prompt_hash
        self.assertEqual(prompt_fingerprint(PROMPT), prompt_hash(PROMPT).hex())

    def test_an_empty_or_malformed_transcript_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "t.json"
            p.write_text("{}")
            with self.assertRaises(ValueError):
                load_transcript(p)
            p.write_text("[]")
            with self.assertRaises(ValueError):
                load_transcript(p)

    def test_a_round_trip_transcript_loads(self):
        with tempfile.TemporaryDirectory() as d:
            p = pathlib.Path(d) / "t.json"
            p.write_text(json.dumps(_transcript()))
            self.assertIn("u1", load_transcript(p))


#: **PROMPT SUCCESSION — the dated event, seated in the harness rather
#: than written into the fixture.** The golden transcript was recorded on
#: 2026-08-15 against the nine texts of `A40-PROMPT-RAT 2026-08-15`. On
#: 2026-08-20 the founder AMENDED two of them (`A46-RAT 2026-08-20`,
#: council 6 rulings 1–2): U6's drafting law and U4's band boundary. Two
#: prompts therefore have new bytes and new fingerprints — and the
#: fixture's recorded digests are what the wire got THEN.
#:
#: **THE ONE MOVE THAT IS FORBIDDEN IS EDITING THE RECORDING TO MATCH.**
#: A transcript whose digests were rewritten to today's prompts would be
#: a record of an answer given to a question that was never asked, and
#: `..._STALE_recording_FAILS` exists precisely to stop that. So the
#: replay is made honest in the other direction: for the amended steps it
#: builds the prompt the run ACTUALLY SAW, from the superseded turns kept
#: whole in `PROMPTS_RATIFICATION.md`'s §6 amendment record. Every other
#: step is built from the texts in force, unchanged.
#:
#: **AND IT IS SELF-VERIFYING.** If a superseded block ever drifted by one
#: byte, the rebuilt fingerprint would stop matching the recorded digest
#: and `RecordingStale` would fire naming the step — which is exactly the
#: right failure. The day the golden case is RE-RECORDED against a live
#: model on today's texts, this map goes empty and the succession lives
#: only in the sheet.
AMENDED_SINCE_THE_RECORDING = ("u4", "u6")


def _the_generation_this_transcript_was_recorded_against(step, prompt):
    """One prompt, as the 2026-08-15 run saw it (see the note above)."""
    if step not in AMENDED_SINCE_THE_RECORDING:
        return prompt
    was, now = superseded_turn(step), P.STEP_TURNS[step]
    if now not in prompt.user:          # a slot-filled turn would not match
        raise AssertionError(
            f"{step}: the built prompt does not carry its own turn "
            "verbatim — the succession substitution cannot be made safely")
    return prompt._replace(user=prompt.user.replace(now, was))


class GoldenSetTest(unittest.TestCase):
    """The golden set, driven through the REAL `run_pipeline`.

    This is the half that makes replay worth having. A harness that
    replayed through a reimplementation of the pipeline would prove the
    reimplementation works — so the transcript feeds the actual runner,
    against the actual store, and the claims are read back out of
    `spine.ai_runs` rather than from the return value.
    """

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T,))
        cls.case = json.loads(
            (pathlib.Path(__file__).parent / "golden/aspen_elevator.json")
            .read_text())

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        db_util.stop_db()

    def setUp(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id) VALUES (%s) "
                        "RETURNING card_id", (T,))
            self.card = str(cur.fetchone()[0])
            # **THE GOLDEN CASE IS A REPORT, AND NOW IT IS ONE.** The prompts
            # are no longer strings pasted into the fixture: they are built
            # by the production builder from HIS ratified texts
            # (`A40-PROMPT-RAT 2026-08-15`) around this row, so the four
            # values below are exactly the four the ratified REPORT block
            # names — the same ones his sheet's worked example carries.
            cur.execute(
                "INSERT INTO spine.reports (tenant_id, card_id, "
                "source_channel, verification_tier, content_text, "
                "received_at, provenance, intake_priority) VALUES "
                "(%s, %s, 'member_web', 'authenticated_member', %s, "
                "'2026-08-14T02:14:00Z', '{}', 'normal')",
                (T, self.card, self.case["report"]))

    def _prompts(self) -> dict:
        """The golden's prompts, BUILT — never quoted.

        **F-12: the placeholder digests are gone.** They pinned strings a
        machine wrote (*"U-step u1 · campus continuity · report: …"*), so
        the golden set proved the replay harness worked and proved nothing
        whatever about what a model would be asked. These are the founder's
        nine texts, assembled by `prompts_for`, and the committed digests
        below are the digests of THOSE — so a drift in his words, in the
        builder, in the taxonomy release, or in the campus slice all red
        this case rather than replaying an answer to a question nobody is
        asking any more.

        **THE CEILING, NAMED: this is the DICT source, so every prompt is
        built at an EMPTY card so far.** `verify_transcript` iterates
        `prompts.items()` — a preflight cannot know a card-so-far that does
        not exist until its round runs — so the golden pins the standing
        instruction, the eight step turns, both filled slots and the REPORT
        block, and does NOT pin the card-so-far rendering. That rendering is
        witnessed against the real callable seam in `test_prompts.py` and
        driven end-to-end in `test_pii.py`.
        """
        graph_release = graph_release_in_force(self.conn)
        built = {step: prompts_for(self.conn, self.card, step, {},
                                   taxonomy_release="issue-taxonomy/v0",
                                   graph_release=graph_release)
                 for step in STEPS}
        return {step: _the_generation_this_transcript_was_recorded_against(
            step, prompt) for step, prompt in built.items()}

    def _run(self, transcript=None, prompts=None):
        # `replay_pipeline` — the entry point that CANNOT skip the
        # preflight. Calling `verify_transcript` by hand here made the
        # guarantee a property of this helper, not of the module.
        return replay_pipeline(
            self.conn,
            transcript=transcript or self.case["transcript"],
            prompts=prompts or self._prompts(),
            tenant_id=T, card_id=self.card,
            input_refs=["report:golden"],
            taxonomy_release="issue-taxonomy/v0",
            model_for=lambda step: ("claude-haiku-4-5", "20251001"))

    def test_the_golden_case_reaches_its_expected_claims(self):
        out = self._run()
        self.assertEqual(out["route"], self.case["expect"]["route"])
        self.assertEqual(out["claims"]["u2"].leaf,
                         self.case["expect"]["u2_leaf"])
        self.assertEqual(out["claims"]["u4"].urgency,
                         self.case["expect"]["u4_urgency"])
        self.assertEqual(out["degraded"], [], "a replayed run degrades "
                                              "nothing — there is no wire")

    def test_the_golden_run_seals_the_PROMPT_it_actually_replayed(self):
        """Closes the loop. The transcript is keyed by prompt digest and
        `ai_runs` seals `prompt_hash`; if those two ever disagreed, the
        sealed record would answer §6.6 with a prompt nobody sent."""
        self._run()
        rows = dict(self._q(
            "SELECT step, encode(prompt_hash, 'hex') FROM spine.ai_runs "
            "WHERE card_id = %s", self.card))
        for step, entry in self.case["transcript"].items():
            self.assertEqual(rows[step], entry["prompt_sha256"], step)

    def test_a_CHANGED_PROMPT_fails_the_golden_case_loudly(self):
        """The committed digests are the point: edit a prompt and the
        case fails rather than replaying yesterday's answer."""
        prompts = self._prompts()
        prompts["u2"] = prompts["u2"]._replace(
            user=prompts["u2"].user + " (reworded)")
        with self.assertRaises(RecordingStale):
            self._run(prompts=prompts)

    def test_a_SHAPELESS_transcript_entry_is_caught_by_the_preflight(self):
        """Digest-correct but no `response`: the preflight waved it
        through, `call` raised `KeyError`, and the runner converted that
        into a claim about the MODEL."""
        sha = self.case["transcript"]["u3"]["prompt_sha256"]
        # KEY-PRESENCE IS NOT ENOUGH, and the first fix only tested
        # that. `"response": null` — and a string, a list, a number —
        # sailed through, and the pipeline then sealed `invalid_output`:
        # a positive claim that THE MODEL emitted non-conforming output.
        # Worse than the `transport_error` it cured, twice over, because
        # `invalid_output` is excluded BY NAME from §5.1a(iv)'s outage
        # set, so a broken transcript silently reordered triage too.
        for broken in ({"prompt_sha256": sha},
                       {"prompt_sha256": sha, "response": None},
                       {"prompt_sha256": sha, "response": "garbage"},
                       {"prompt_sha256": sha, "response": []},
                       {"prompt_sha256": sha, "response": 12345}):
            with self.subTest(response=broken.get("response", "<absent>")):
                self.setUp()
                bad = dict(self.case["transcript"])
                bad["u3"] = broken
                with self.assertRaises(RecordingMissing):
                    self._run(transcript=bad)
                self.assertEqual(
                    self._q("SELECT count(*) FROM spine.ai_runs "
                            "WHERE card_id = %s", self.card)[0][0], 0,
                    "the preflight must fail BEFORE a single step is "
                    "sealed")

    def test_a_MISSING_step_fails_the_golden_case_BEFORE_it_runs(self):
        """The preflight's own witness. Sabotaging the preflight while
        aiming at `replay_client`'s per-call check escaped — the third
        time in this slice that a sabotage pointed at the wrong guard.
        Two checks, two witnesses."""
        transcript = {k: v for k, v in self.case["transcript"].items()
                      if k != "u5"}
        with self.assertRaises(RecordingMissing):
            self._run(transcript=transcript)
        self.assertEqual(
            self._q("SELECT count(*) FROM spine.ai_runs WHERE card_id = %s",
                    self.card)[0][0], 0,
            "the preflight must fail BEFORE a single step is sealed")

    def _q(self, sql, *params):
        with self.conn.cursor() as cur:
            cur.execute(sql, params)
            return cur.fetchall()


if __name__ == "__main__":
    unittest.main()
