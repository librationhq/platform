

def held_model():
    # Literal expected protocol written before the held implementation.
    events, binding = model()
    binding.update(scenario="held", nonce="1" * 32)
    events[0].update(scenario="held", nonce="1" * 32)
    prefix = payload(events[:3])
    ready = {"schema": 1, "attempt": binding["attempt"], "nonce": "1" * 32,
             "source_sha256": binding["source_sha256"], "scenario": "held",
             "phase": "child-acknowledged-unreleased", "namespace": binding["namespace"],
             "supervisor": {"pid": 1, "start_ticks": 10},
             "leader": {"pid": 2, "start_ticks": 20},
             "prefix_bytes": len(prefix), "prefix_sha256": hashlib.sha256(prefix).hexdigest(),
             "prefix_records": 3}
    ready_raw = (json.dumps(ready, sort_keys=True) + "\n").encode()
    release = {**ready, "phase": "release-held-child",
               "ready_sha256": hashlib.sha256(ready_raw).hexdigest()}
    common = {k: events[0][k] for k in ("attempt", "source_sha256")}
    rows = events[:3] + [{**common, "kind": "ready", "marker": ready},
                        {**common, "kind": "release", "marker": release}] + events[3:]
    return [{**row, "seq": i} for i, row in enumerate(rows)], binding, prefix, ready, ready_raw, release


class NamespaceCureTest(unittest.TestCase):
    def test_three_original_start_identity_types_refuse_after_rehashing(self):
        for field, value in [("pid", True), ("pid", 1.0), ("start_ticks", 10.0)]:
            with self.subTest(field=field, value=value):
                rows, binding = model()
                rows[0]["supervisor"] = {**rows[0]["supervisor"], field: value}
                raw = payload(rows)
                with self.assertRaises(ValueError): ns.validate_records(raw, receipt(raw), binding)

    def test_independent_held_model_requires_original_markers(self):
        rows, binding, prefix, ready, ready_raw, release = held_model()
        ns.validate_ready(ready, binding, ready["leader"], prefix)
        ns.validate_release(release, ready, ready_raw)
        raw = payload(rows)
        self.assertFalse(ns.validate_records(raw, receipt(raw), binding)["runtime_qualified"])
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "events.jsonl").write_bytes(raw)
            (root / "receipt.json").write_text(json.dumps(receipt(raw)))
            (root / "ready.json").write_bytes(ready_raw)
            (root / "release.json").write_text(json.dumps(release, sort_keys=True) + "\n")
            self.assertTrue(ns.validate_directory(root, binding)["bounded_record_consistent"])
            (root / "ready.json").unlink()
            with self.assertRaises((ValueError, OSError)): ns.validate_directory(root, binding)

    def test_ready_and_release_exact_schema_types_and_bindings(self):
        rows, binding, prefix, ready, ready_raw, release = held_model()
        changes = [("schema", True), ("attempt", "foreign"), ("nonce", "2" * 32),
                   ("source_sha256", "d" * 64), ("scenario", "direct"),
                   ("phase", "blocked-in-kernel"), ("namespace", "pid:[55]"),
                   ("supervisor", {"pid": True, "start_ticks": 10}),
                   ("leader", {"pid": 2, "start_ticks": 20.0}),
                   ("prefix_bytes", float(len(prefix))), ("prefix_records", 3.0),
                   ("prefix_sha256", "e" * 64), ("extra", 0)]
        for field, value in changes:
            with self.subTest(field=field):
                with self.assertRaises(ValueError):
                    ns.validate_ready({**ready, field: value}, binding, ready["leader"], prefix)
                with self.assertRaises(ValueError):
                    ns.validate_release({**release, field: value}, ready, ready_raw)
        for bad in [{k: v for k, v in release.items() if k != "nonce"},
                    {**release, "ready_sha256": "a" * 64},
                    {**release, "phase": "child-acknowledged-unreleased"}]:
            with self.assertRaises(ValueError): ns.validate_release(bad, ready, ready_raw)
        for raw in [b'{"nonce":1,"nonce":2}', b'{"nonce":']:
            with self.assertRaises(ValueError): ns.strict_json(raw)

    def test_held_lifecycle_and_prefix_corruptions_refuse_after_rehashing(self):
        original, binding, _, _, _, _ = held_model()
        mutations = {"missing-ready": original[:3] + original[4:],
                     "missing-release": original[:4] + original[5:],
                     "release-first": original[:3] + [original[4], original[3]] + original[5:],
                     "duplicate-ready": original[:4] + [original[3]] + original[4:],
                     "early-reap": original[:3] + [original[5]] + original[3:5] + original[6:]}
        for name, rows in mutations.items():
            with self.subTest(name=name):
                rows = [{**row, "seq": i} for i, row in enumerate(rows)]
                raw = payload(rows)
                with self.assertRaises(ValueError): ns.validate_records(raw, receipt(raw), binding)
        for field, value in [("nonce", "3" * 32), ("prefix_records", 2), ("schema", True),
                             ("source_sha256", "b" * 64), ("prefix_bytes", 1)]:
            with self.subTest(field=field):
                rows, binding, _, _, _, _ = held_model()
                rows[3]["marker"] = {**rows[3]["marker"], field: value}
                raw = payload(rows)
                with self.assertRaises(ValueError): ns.validate_records(raw, receipt(raw), binding)

    def test_publication_is_no_replace_and_owned_path_is_identity_bound(self):
        with tempfile.TemporaryDirectory() as name:
            target = Path(name) / "ready.json"
            ns.publish_once(target, b"fictional-ready\n")
            data, owned = ns.read_owned(target)
            self.assertEqual(data, b"fictional-ready\n")
            with self.assertRaises((ValueError, OSError)): ns.publish_once(target, b"other\n")
            ns.check_path(target, owned)
            target.rename(target.with_name("preserved.json"))
            with self.assertRaises((ValueError, OSError)): ns.check_path(target, owned)
            target.write_bytes(data)
            with self.assertRaises(ValueError): ns.check_path(target, owned)
            target.unlink(); target.symlink_to(target.with_name("preserved.json"))
            with self.assertRaises((ValueError, OSError)): ns.read_owned(target)

    def test_acknowledgement_and_deadline_controls_are_not_fake_readiness(self):
        ns.accept_ack(b"READY\n", True)
        for data, live in [(b"", True), (b"READY", True), (b"READY\nX", True),
                           (b"READY\n", False), (b"READY\n", 1)]:
            with self.subTest(data=data, live=live):
                with self.assertRaises(ValueError): ns.accept_ack(data, live)
        self.assertGreater(ns.remaining(5.0, 4.0), 0)
        for now in [5.0, 6.0]:
            with self.assertRaises(ValueError): ns.remaining(5.0, now)
