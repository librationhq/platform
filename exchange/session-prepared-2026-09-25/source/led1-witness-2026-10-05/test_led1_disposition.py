"""Independent W1–W6 witnesses. Every executable method is UNRUN at freeze.
Future API/import absence is setup failure, never a meaningful behavioral red.
Only IncumbentPrefix.test_W4_paired_append_loss is proposed for first firing.
"""
import copy
import errno
import importlib
import json
import os
import pathlib
import stat
import tempfile
import unittest
from unittest import mock
from fixture_tools import (HOME, ROOT, FACTS, HEADER, sha, json_bytes, load_fixture,
                           source_reader, fixture_view, incumbent_units, id_ledger,
                           remove_row, obligation, row)

REFUSAL_FIELDS = {"code", "obligation_id", "condition_id", "row_id", "source_id", "detail"}
CODES = set("SCHEMA DUPLICATE UNKNOWN SOURCE_FORBIDDEN SOURCE_MISSING SOURCE_STALE SELECTOR_MISMATCH SELECTOR_TRUNCATED BASELINE_MISMATCH OBLIGATION_MISSING CONDITION_MISSING MAP_EDGE_MISSING MAP_EDGE_UNKNOWN OVERLAP_INVALID ROW_MISSING ROW_CLAIM_MISMATCH IDS_MISMATCH STATE_MISMATCH TIER_MISMATCH OWNER_MISSING HOLD_MISMATCH EVIDENCE_KIND_MISMATCH CLASSIFICATION_UNRESOLVED FLOOR_UNSUPPORTED PROMOTION_UNSUPPORTED RENDER_MISMATCH".split())

class IncumbentPrefix(unittest.TestCase):
    def test_W4_paired_append_loss(self):
        """Expected old-pin AssertionError only after parse and honest positive."""
        units = incumbent_units()
        prefix = list(FACTS["incumbent_ids"])
        appended = prefix + ["G-LED.FictionalAppend"]
        text, ids = id_ledger(appended), "\n".join(appended) + "\n"
        parsed, errors = units["parse"](text)
        self.assertEqual(errors, [], "setup parse failed")
        self.assertEqual([r["id"] for r in parsed], appended)
        self.assertEqual(units["_id_refusals"](text, ids), [], "same-interface honest control")
        lost_text, lost_ids = id_ledger(prefix), "\n".join(prefix) + "\n"
        self.assertEqual(units["parse"](lost_text)[1], [], "loss must remain parse-valid")
        self.assertTrue(units["_id_refusals"](lost_text, lost_ids),
                        "W4_PAIRED_APPEND_LOSS: appended row and ID disappeared together")

    def test_W4_original_prefix_and_enlarged_pin_controls(self):
        u = incumbent_units()
        prefix = FACTS["incumbent_ids"]
        full = prefix + ["G-LED.FictionalAppend"]
        ids = "\n".join(full) + "\n"; text = id_ledger(full)
        self.assertEqual(u["_id_refusals"](text, ids), [])
        vectors = [
            (id_ledger(full[1:]), "\n".join(full[1:]) + "\n"),
            (id_ledger(full), "\n".join([prefix[1], prefix[0]] + full[2:]) + "\n"),
            (text, ids + full[0] + "\n"),
            (remove_row(text, full[0]), ids),
            (text, "\n".join(prefix) + "\n"),
        ]
        for bad_text, bad_ids in vectors:
            with self.subTest(vector=(len(bad_text), len(bad_ids))):
                self.assertTrue(u["_id_refusals"](bad_text, bad_ids))
                self.assertEqual(u["_id_refusals"](text, ids), [])
        enlarged = u["_pin"](ids)
        self.assertTrue(u["_id_refusals"](id_ledger(prefix), "\n".join(prefix) + "\n", pinned=enlarged))
        self.assertEqual(u["_id_refusals"](text, ids, pinned=enlarged), [])
        self.assertEqual(u["_pin"](ids)[1], sha("\n".join(full).encode()))
        self.assertNotEqual(u["_pin"](ids)[1], sha(ids.encode()), "LF convention discrimination")

    def test_W6_exact_parser_shape_controls(self):
        u = incumbent_units(); text = id_ledger(["G-LED.Fictional"])
        self.assertEqual(u["parse"](text)[1], [])
        for corrupt in [text.replace("| state |", "| status |"), text + "\n| rogue |\n",
                        text.replace("Fictional ID preservation", "bad|cell"),
                        text + "<table>\n", text.replace("|---", "|--", 1)]:
            with self.subTest(corrupt=corrupt[:80]):
                self.assertTrue(u["parse"](corrupt)[1])
                self.assertEqual(u["parse"](text)[1], [])

class FutureDisposition(unittest.TestCase):
    def setUp(self):
        # No missing-module skip/expectedFailure: an absent implementation is ERROR.
        self.api = importlib.import_module("tools.ledger_disposition")
        self.parse = incumbent_units()["parse"]

    def validate(self, d, reader=source_reader):
        out = self.api.validate_disposition(
            ledger_text=d["ledger"], ids_text=d["ids"], map_data=d["map"],
            rendered_map_text=d["view"], baseline=d["baseline"],
            source_reader=reader, parse_ledger=self.parse)
        self.assertIsInstance(out, list)
        shaped = []
        for r in out:
            v = r if isinstance(r, dict) else vars(r)
            self.assertEqual(set(v), REFUSAL_FIELDS)
            self.assertIn(v["code"], CODES)
            shaped.append(v)
        order = lambda r: tuple((r[k] or "") for k in
                                ["code", "obligation_id", "condition_id", "row_id", "source_id"])
        self.assertEqual(shaped, sorted(shaped, key=order))
        return shaped

    def positive(self, label="full"):
        d = load_fixture(label)
        self.assertEqual(self.validate(d), [], "honest same-interface setup")
        return d

    def paired(self, mutate, codes, key=None, label="full"):
        good = self.positive(label); bad = copy.deepcopy(good); mutate(bad)
        bad["view"] = fixture_view(bad["map"])
        refusals = self.validate(bad)
        self.assertTrue(any(r["code"] in codes and
                            (key is None or key in [r["obligation_id"], r["condition_id"], r["row_id"]])
                            for r in refusals), (codes, key, refusals))
        self.assertEqual(self.validate(good), [], "exact same-fixture restoration")
        return refusals

    def test_W1_independent_inventory_and_full_positive(self):
        d = self.positive()
        self.assertEqual([o["id"] for o in d["map"]["obligations"]], FACTS["historical_keys"])
        self.assertEqual([r["id"] for r in d["map"]["rows"]],
                         FACTS["incumbent_ids"] + FACTS["proposed_append_ids"])
        self.assertEqual(len(set(FACTS["historical_keys"])), 331)
        self.assertEqual(sha("\n".join(FACTS["historical_keys"]).encode()), FACTS["ordered_key_sha256"])
        self.positive("minimal")

    def test_W1_joint_obligation_row_ID_loss(self):
        def lose(d):
            key = "X:EL-1"; rid = obligation(d, key)["row_ids"][0]
            d["map"]["obligations"] = [o for o in d["map"]["obligations"] if o["id"] != key]
            d["map"]["rows"] = [r for r in d["map"]["rows"] if r["id"] != rid]
            d["ledger"] = remove_row(d["ledger"], rid)
            d["ids"] = "\n".join(i for i in d["ids"].splitlines() if i != rid) + "\n"
        self.paired(lose, {"OBLIGATION_MISSING", "ROW_MISSING", "MAP_EDGE_MISSING"}, "X:EL-1")

    def test_W1_each_expansion_condition_and_debt_edge(self):
        for key, conditions in FACTS["expansion_condition_ids"].items():
            for condition in conditions:
                with self.subTest(condition=condition):
                    def lose(d):
                        obligation(d, key)["conditions"] = [
                            c for c in obligation(d, key)["conditions"] if c["id"] != condition]
                    self.paired(lose, {"CONDITION_MISSING", "MAP_EDGE_MISSING", "SCHEMA"}, condition)
        for debt in FACTS["separate_debts"]:
            with self.subTest(debt=debt):
                self.paired(lambda d: d["map"]["rows"].remove(row(d, debt)),
                            {"ROW_MISSING", "MAP_EDGE_MISSING"}, debt)

    def test_F1_canonical_grammar_membership_and_uniqueness(self):
        good = self.positive(); calls = []
        schema_vectors = [
            ("unknown top-level field",lambda d: d["map"].update(fictional_unknown=True)),
            ("bool schema version",lambda d: d["map"].update(schema_version=True)),
            ("bool baseline version",lambda d: d["map"].update(baseline_version=True)),
            ("bool selector line",lambda d: d["map"]["obligations"][0]["selectors"][0].update(start_line=True)),
            ("scalar owners",lambda d: d["map"]["obligations"][0].update(owners="FICTIONAL-OWNER")),
            ("bool row reason",lambda d: row(d,"R-S7.token").update(reason=False)),
        ]
        for label,mutate in schema_vectors:
            with self.subTest(schema=label):
                bad=copy.deepcopy(good);mutate(bad)
                bad["view"]=fixture_view(bad["map"])
                def schema_reader(source):
                    calls.append(source);return source_reader(source)
                calls.clear()
                refused=self.validate(bad,schema_reader)
                self.assertTrue(any(r["code"]=="SCHEMA" for r in refused),(label,refused))
                self.assertEqual(calls,[],"closed schema must refuse before source reading")
                self.assertEqual(self.validate(good,schema_reader),[],
                                 "exact same-fixture schema restoration")
        for invalid in FACTS["grammar_invalid"] + ["AB:A1/c04", "X:LA-3/c999"]:
            with self.subTest(invalid=invalid):
                bad = copy.deepcopy(good)
                c = obligation(bad, "X:LA-3")["conditions"][0]; c["id"] = invalid
                bad["view"] = fixture_view(bad["map"])
                def reader(s):
                    calls.append(s); return source_reader(s)
                calls.clear(); got = self.validate(bad, reader)
                self.assertTrue(any(r["code"] in {"SCHEMA","UNKNOWN","BASELINE_MISMATCH","CONDITION_MISSING"} for r in got))
                if invalid in FACTS["grammar_invalid"]:
                    self.assertEqual(calls, [], "invalid grammar refuses before source reading")
                self.assertEqual(self.validate(good), [])
        self.paired(lambda d: obligation(d,"X:LA-3")["conditions"].append(
            copy.deepcopy(obligation(d,"X:LA-3")["conditions"][0])), {"DUPLICATE","SCHEMA"})

    def test_W2_narrow_claims_keep_separate_wire_producer_export(self):
        d = self.positive()
        # Unsupported disposition prose alone cannot change the checked explanation.
        self.paired(lambda x: row(x,"R-S7.token").update(
            reason="Fictional unsupported complete wire producer and export completion."),
                    {"STATE_MISMATCH"},"R-S7.token")
        for key in FACTS["narrow_green"]:
            self.assertEqual(row(d,key)["proposed_state"], "GREEN")
            def expand(x):
                x["ledger"] = x["ledger"].replace(
                    "Fictional row " + key + "; limited to its independently retained fixture conditions.",
                    "Fictional expanded complete wire producer and export claim.")
            self.paired(expand, {"ROW_CLAIM_MISMATCH"}, key)
        for key in FACTS["qualified_amber"]:
            def promote(x):
                row(x,key)["proposed_state"]="GREEN"
                row(x,key)["reason_code"]="EARNED_PROMOTION"
                row(x,key)["progression_id"]="ARBITRARY"
                x["ledger"]=x["ledger"].replace("| AMBER |","| GREEN |",1)
            self.paired(promote, {"PROMOTION_UNSUPPORTED","STATE_MISMATCH"}, key)

    def test_W2_checked_later_promotion_and_wrong_records(self):
        self.positive("promotion")
        # Candidate history must match the externally supplied approved baseline.
        self.paired(lambda d: d["map"]["change_log"].clear(),
                    {"BASELINE_MISMATCH","PROMOTION_UNSUPPORTED"},label="promotion")
        def claim_unapproved_history(d):
            candidate = copy.deepcopy(d["baseline"])
            candidate["change_log"].clear()
            d["map"]["change_log"].clear()
            d["map"]["baseline_sha256"] = sha(json_bytes(candidate))
            # Keep d["baseline"] unchanged: a claimed digest cannot approve a replacement.
        self.paired(claim_unapproved_history,
                    {"BASELINE_MISMATCH","PROMOTION_UNSUPPORTED"},label="promotion")
        for field,value in [
            ("id","ARBITRARY"),("row_id","G-A3"),("baseline_version",1),
            ("base_commit","0"*40),("capability_sha256","0"*64),
            ("condition_ids",[]),("qualification_record_ids",[]),
            ("admission_record_ids",[]),("floor_record_ids",[]),
            ("hold_resolution_record_ids",[]),("accepting_door_record_ids",[])]:
            with self.subTest(field=field):
                def mutate(d):
                    d["baseline"]["progression_policy"]["records"][0][field]=value
                self.paired(mutate, {"BASELINE_MISMATCH","PROMOTION_UNSUPPORTED","FLOOR_UNSUPPORTED","HOLD_MISMATCH"},label="promotion")
        for field,value in [("status","REFUSED"),("status","QUALIFIED_ONLY"),
                            ("nonbuilder_door_identity","FICTIONAL-MAKER"),
                            ("kind","authority")]:
            with self.subTest(field=field,value=value):
                def mutate(d):
                    d["baseline"]["progression_policy"]["accepted_record_manifest"][0][field]=value
                self.paired(mutate, {"BASELINE_MISMATCH","PROMOTION_UNSUPPORTED","CLASSIFICATION_UNRESOLVED"},label="promotion")

    def test_W3_tiers_owners_buildable_and_reserved_acts(self):
        self.positive()
        for name in FACTS["buildable_red"]+["G-LS-3"]:
            def plant(d):
                row(d,name)["proposed_state"]="WAITS-FOUNDER"
                row(d,name)["reason_code"]="GENUINE_RESERVED_ACT"
            with self.subTest(name=name):self.paired(plant,{"STATE_MISMATCH"},name)
        for key in ["X:EL-1","X:LA-2","X:WS-1"]:
            with self.subTest(key=key):
                self.paired(lambda d: obligation(d,key).update(tier="ACT"),{"TIER_MISMATCH"},key)
                self.paired(lambda d: obligation(d,key).update(owners=[]),{"OWNER_MISSING","SCHEMA"},key)
        for key in ["AB:B7a","AB:B8","X:WS-1","X:NP-1"]:
            def resolve(d):
                h=obligation(d,key)["holds"][0];h.update(status="RESOLVED_BY_NAMED_AUTHORITY",resolution_id="SELECTED_POLICY_ONLY")
            with self.subTest(key=key):self.paired(resolve,{"HOLD_MISMATCH"},key)
        # Obsolete policy label is a schema refusal, not an operative hold enum.
        self.paired(lambda d: obligation(d,"AB:B7a")["holds"][0].update(status="PENDING_POLICY"),{"SCHEMA"})
        self.assertEqual(row(load_fixture(),"G-A3")["proposed_state"],"RED")

    def test_W5_evidence_admission_floor_and_source_distinctions(self):
        def authority(d):
            row(d,"R-S7.token")["evidence"][0].update(kind="AUTHORITY",classification="AUTHORITY_ONLY")
        self.paired(authority,{"EVIDENCE_KIND_MISMATCH","CLASSIFICATION_UNRESOLVED"},"R-S7.token")
        self.paired(lambda d: row(d,"R-S7.token")["evidence"][0].update(classification="UNCLASSIFIED"),
                    {"CLASSIFICATION_UNRESOLVED"},"R-S7.token")
        self.paired(lambda d: row(d,"G-A3").update(floor={"status":"MEASURED","record_id":None,"value":"fabricated","basis_condition_ids":[]}),
                    {"FLOOR_UNSUPPORTED"},"G-A3")
        self.paired(lambda d: d["map"]["source_snapshots"][0].update(sha256="0"*64),{"SOURCE_STALE","BASELINE_MISMATCH"})
        self.paired(lambda d: obligation(d,"X:LA-3")["selectors"][0].update(end_line=1),
                    {"SELECTOR_MISMATCH","SELECTOR_TRUNCATED","SCHEMA"})
        self.paired(lambda d: d["map"].update(baseline_sha256="0"*64),{"BASELINE_MISMATCH"})

    def test_F2_independent_minimal_full_and_literal_goldens(self):
        for label in ["minimal","full","promotion"]:
            d=load_fixture(label); self.assertEqual(self.api.render_map(d["map"]),d["view"])
        self.assertEqual(fixture_view({"x":["a|b"]}),
                         (HOME/"fixtures/format-tiny.md").read_text())
        for i,case in enumerate(json.loads((HOME/"fixtures/format-cases.json").read_text())):
            self.assertEqual(fixture_view(case),(HOME/("fixtures/format-"+str(i)+".md")).read_text())
        # Tiny/general trees check independently frozen format derivation only.
        # Real renderer comparisons below use the complete schema-valid map.
        for text in ["é\\u202e\\n\\\" | " + chr(96) + " <>&amp;", "null", "a~/"]:
            mapped=copy.deepcopy(load_fixture("minimal")["map"])
            mapped["rows"][0]["reason"]=text
            self.assertEqual(self.api.render_map(mapped),fixture_view(mapped))
        # Format-only values are not semantic positives of validate_disposition.
        d=self.positive("minimal");gold=d["view"]
        for changed in [gold.replace("object","array",1),gold.replace("\n","\r\n"),
                        gold.rstrip("\n"),gold+"\n","\ufeff"+gold,gold+"extra prose\n"]:
            with self.subTest(view=changed[:40]):
                bad=copy.deepcopy(d);bad["view"]=changed
                self.assertTrue(any(r["code"]=="RENDER_MISMATCH" for r in self.validate(bad)))
                self.assertEqual(self.validate(d),[])

    def test_W6_fixed_loader_missing_unreadable_malformed_inputs(self):
        """ApprovedInputManifest object shape must be accepted before this future run."""
        d=self.positive("minimal")
        paths={"map":"exchange/LEDGER_SOURCE_MAP_2026-10-01.json",
               "view":"exchange/LEDGER_SOURCE_MAP_2026-10-01.md",
               "baseline":"exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json"}
        blobs={"map":json_bytes(d["map"]),"view":d["view"].encode(),"baseline":json_bytes(d["baseline"])}
        with tempfile.TemporaryDirectory(prefix="led1-fictional-loader-") as tmp:
            # Resolve only this newly and exclusively created constructor root.
            root=pathlib.Path(tmp).resolve(strict=True)
            for parent in [root, *root.parents]:
                info=parent.lstat()
                if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
                    raise RuntimeError("SETUP: temporary root traversal is not a real directory")
            info=root.lstat()
            if info.st_uid!=os.geteuid() or stat.S_IMODE(info.st_mode)!=0o700:
                raise RuntimeError("SETUP: temporary fixture root is not exclusively owned")
            (root/"exchange").mkdir(mode=0o700)
            approved={"schema_version":1,"artifacts":{key:{"path":paths[key],"sha256":sha(value),"bytes":len(value)}
                       for key,value in blobs.items()},"sources":{"FIXTURE":{"path":"fixtures/fictional-authority.txt","sha256":sha(source_reader("FIXTURE"))}}}
            (root/"fixtures").mkdir(mode=0o700)
            for parent in [root/"exchange",root/"fixtures"]:
                info=parent.lstat()
                if (stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode)
                        or info.st_uid!=os.geteuid()):
                    raise RuntimeError("SETUP: fixture artifact parent is not owned")
            (root/"fixtures/fictional-authority.txt").write_bytes(source_reader("FIXTURE"))
            for key,b in blobs.items():(root/paths[key]).write_bytes(b)
            inputs,errors=self.api.load_disposition_inputs(root,approved_inputs=approved)
            self.assertEqual(errors,[]);self.assertIsNotNone(inputs)
            malformed=copy.deepcopy(approved)
            malformed["sources"]["FIXTURE"]["path"]="."
            # Validation order only: malformed paths must refuse before named reads.
            with mock.patch.object(self.api,"_read_fixed",wraps=self.api._read_fixed) as fixed_reader:
                value,refused=self.api.load_disposition_inputs(root,approved_inputs=malformed)
                self.assertIsNone(value)
                shaped=[r if isinstance(r,dict) else vars(r) for r in refused]
                for refusal in shaped:
                    self.assertEqual(set(refusal),REFUSAL_FIELDS)
                self.assertTrue(any(r["code"]=="SCHEMA" for r in shaped),
                                "empty relative source path must be a shaped schema refusal")
                fixed_reader.assert_not_called()
            value,errors=self.api.load_disposition_inputs(root,approved_inputs=approved)
            self.assertIsNotNone(value);self.assertEqual(errors,[])
            for key,corrupt in [("view",None),("view",b"\xff"),("map",b'{"x":1,"x":2}'),
                                ("map",b'{"x":NaN}'),("map",b"\xef\xbb\xbf{}")]:
                with self.subTest(key=key,corrupt=corrupt):
                    q=root/paths[key]
                    if corrupt is None:q.unlink()
                    else:
                        q.write_bytes(corrupt)
                        # Authenticate exact adverse bytes, so digest mismatch cannot
                        # masquerade as decoder/schema discrimination.
                        approved["artifacts"][key].update(sha256=sha(corrupt),bytes=len(corrupt))
                    value,refused=self.api.load_disposition_inputs(root,approved_inputs=approved)
                    self.assertIsNone(value)
                    codes=[r["code"] if isinstance(r,dict) else r.code for r in refused]
                    self.assertIn("SOURCE_MISSING" if corrupt is None else "SCHEMA",codes)
                    q.write_bytes(blobs[key])
                    approved["artifacts"][key].update(sha256=sha(blobs[key]),bytes=len(blobs[key]))
                    self.assertEqual(self.api.load_disposition_inputs(root,approved_inputs=approved)[1],[])
            view=root/paths["view"]
            original=view.lstat()
            if (stat.S_ISLNK(original.st_mode) or not stat.S_ISREG(original.st_mode)
                    or original.st_uid!=os.geteuid() or original.st_nlink!=1
                    or view.read_bytes()!=blobs["view"]):
                raise RuntimeError("SETUP: unreadable control requires the exact owned view")
            original_mode=stat.S_IMODE(original.st_mode)
            try:
                os.chmod(view,0,follow_symlinks=False)
                denied=view.lstat()
                if (denied.st_dev,denied.st_ino)!=(original.st_dev,original.st_ino) or stat.S_IMODE(denied.st_mode)!=0:
                    raise RuntimeError("SETUP: unreadable control identity or mode changed")
                try:
                    fd=os.open(view,os.O_RDONLY|os.O_NOFOLLOW)
                except PermissionError as error:
                    if error.errno not in {errno.EACCES,errno.EPERM}:
                        raise RuntimeError("SETUP: unexpected unreadable prerequisite error") from error
                except OSError as error:
                    raise RuntimeError("SETUP: unreadable prerequisite was not permission denial") from error
                else:
                    os.close(fd)
                    raise RuntimeError("SETUP: current credentials can read mode-zero view")
                value,refused=self.api.load_disposition_inputs(root,approved_inputs=approved)
                self.assertIsNone(value)
                shaped=[r if isinstance(r,dict) else vars(r) for r in refused]
                for refusal in shaped:
                    self.assertEqual(set(refusal),REFUSAL_FIELDS)
                self.assertTrue(any(r["code"]=="SCHEMA" and r["source_id"]=="view" for r in shaped),
                                "unreadable view must refuse with its logical source ID")
            finally:
                current=view.lstat()
                if (current.st_dev,current.st_ino)!=(original.st_dev,original.st_ino):
                    raise RuntimeError("SETUP: cannot restore a substituted view")
                os.chmod(view,original_mode,follow_symlinks=False)
                restored=view.lstat()
                self.assertEqual(stat.S_IMODE(restored.st_mode),original_mode)
                self.assertEqual(view.read_bytes(),blobs["view"])
                self.assertEqual(sha(view.read_bytes()),approved["artifacts"]["view"]["sha256"])
                value,errors=self.api.load_disposition_inputs(root,approved_inputs=approved)
                self.assertIsNotNone(value);self.assertEqual(errors,[])

class FutureNormalCall(unittest.TestCase):
    def test_W6_real_normal_callable_comparator_reach(self):
        """Whole incumbent module import is a separate qualified future boundary.
        Patch only fixture supply and incumbent check, retaining its result terms.
        The real validator/renderer handles unchanged JSON with changed Markdown.
        This isolated normal-call test does not qualify Tree, symbols or full guard.
        """
        inc=importlib.import_module("packages.spine.tests.test_capability_ledger")
        api=importlib.import_module("tools.ledger_disposition")
        d=load_fixture("minimal")
        witness=inc.CapabilityLedger(methodName="test_the_LEDGER_tells_the_truth")
        witness.tree=object()
        # Proposed fixture-return object follows DispositionInputs' four contract fields.
        from types import SimpleNamespace
        supplied=SimpleNamespace(map_data=d["map"],rendered_map_text=d["view"],
                                 baseline=d["baseline"],source_reader=source_reader)
        with mock.patch.object(inc,"check",return_value=[]) as old_check, \
             mock.patch.object(inc,"_id_refusals",return_value=[]) as old_ids, \
             mock.patch.object(api,"load_disposition_inputs",return_value=(supplied,[])) as loader, \
             mock.patch.object(api,"validate_disposition",wraps=api.validate_disposition) as spy:
            self.assertEqual(witness._refusals(d["ledger"],d["ids"]),[])
            old_check.assert_called_once_with(d["ledger"],witness.tree)
            old_ids.assert_called_once_with(d["ledger"],d["ids"])
            loader.assert_called_once()
            self.assertEqual(spy.call_count,1)
            kwargs=spy.call_args.kwargs
            self.assertEqual(kwargs["rendered_map_text"],d["view"])
            self.assertEqual(kwargs["map_data"],d["map"])
            self.assertIs(kwargs["parse_ledger"],inc.parse)
            supplied.rendered_map_text=d["view"].replace("object","array",1)
            result=witness._refusals(d["ledger"],d["ids"])
            self.assertTrue(any("RENDER_MISMATCH" in str(r) for r in result),
                            "NORMAL_COMPARATOR_OMITTED: unchanged JSON and changed Markdown")
            supplied.rendered_map_text=d["view"]
            self.assertEqual(witness._refusals(d["ledger"],d["ids"]),[])
            old_check.return_value=["INCUMBENT_CHECK_SENTINEL"]
            old_ids.return_value=["INCUMBENT_ID_SENTINEL"]
            result=witness._refusals(d["ledger"],d["ids"])
            self.assertIn("INCUMBENT_CHECK_SENTINEL",result)
            self.assertIn("INCUMBENT_ID_SENTINEL",result)

    def test_W6_original_honest_LIES_PLANTED_and_truth(self):
        """Runs real untouched incumbent three-method suite only after runtime grant."""
        inc=importlib.import_module("packages.spine.tests.test_capability_ledger")
        names=["test_the_SELF_CHECK_the_honest_fixture_is_clean",
               "test_the_SELF_CHECK_every_planted_lie_is_refused_by_name",
               "test_the_LEDGER_tells_the_truth"]
        result=unittest.TestResult()
        unittest.TestSuite(inc.CapabilityLedger(name) for name in names).run(result)
        self.assertEqual(result.testsRun,3)
        self.assertEqual(result.errors,[])
        self.assertEqual(result.failures,[])
        self.assertEqual(result.skipped,[])
