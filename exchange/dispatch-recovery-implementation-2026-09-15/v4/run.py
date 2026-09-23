"""Finite owned PG regression witnesses; no oracle or external adapter."""
import json
import sys
import time
import unittest
from pathlib import Path

import run_env as env
from packages.spine.tests import test_dispatch_recovery as subject
from packages.spine.tests import test_dispatch_record_isolation as own

output = Path(sys.argv[sys.argv.index('--output') + 1]).resolve()
assert output.parent == env.HERE and not output.exists()
output.mkdir()
new = [
    'test_activation_rechecks_sending_after_real_notice_lock_wait',
    'test_regular_continuation_rechecks_sending_after_real_notice_lock_wait',
    'test_legacy_refusal_does_not_block_independent_receipt_and_debt',
    'test_legacy_refusal_keeps_later_queued_neighbor_releasing',
    'test_release_keeps_unrelated_valueerror_and_actual_database_fault_visible',
    'test_activation_requires_owned_read_committed_transaction',
    'test_activation_keeps_fk_share_compatible_and_active_later_send_meaning',
]
if '--witnesses' in sys.argv:
    new = new[:3]
if '--legacy-neighbors' in sys.argv:
    new = [new[2], new[3]]
selected = [subject.DispatchRecovery(name) for name in new]
if '--compat' in sys.argv:
    from packages.spine.tests import test_send_worker, test_stop_during_hold
    for name in [
        'test_completed_dispatch_continues_under_later_freeze_idempotently',
        'test_sending_is_not_completed_or_reset_by_continuation',
        'test_ack_requires_exact_fold_and_late_callback_still_lands',
        'test_sealed_queued_sending_and_ambiguous_work_are_not_acknowledged',
        'test_actual_quarantine_cannot_acknowledge_or_remint',
        'test_same_context_sibling_event_cannot_acknowledge_this_outbox',
        'test_legacy_or_malformed_binding_is_not_zero_effect_or_new_authority',
    ]:
        selected.append(subject.DispatchRecovery(name))
    for name in [
        'test_a_notice_with_NO_signed_words_REFUSES_never_a_generic_line',
        'test_a_TAMPERED_artifact_fails_the_hash_AT_THE_WIRE',
        'test_the_WIRE_carries_the_SIGNED_body_plus_each_PERSONAL_link',
    ]:
        selected.append(test_send_worker.SendWorker(name))
    for name in [
        'test_a_STOP_recorded_DURING_the_hold_STOPS_the_send_at_RELEASE',
        'test_an_EMERGENCY_still_REACHES_a_STOPped_endpoint_at_the_drive',
        'test_a_HARM_CORRECTION_is_WITHHELD_and_the_LAST_INCH_opens',
    ]:
        selected.append(test_stop_during_hold.StopDuringHold(name))
if '--baseline' in sys.argv:
    selected=list(unittest.defaultTestLoader.loadTestsFromTestCase(own.StoredApprovalRecovery))
else:
    selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(own.ArtifactInputs))
    selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(own.StoredApprovalRecovery))
    selected.extend(unittest.defaultTestLoader.loadTestsFromTestCase(own.DatabaseUUIDSpelling))
if '--single-record' in sys.argv:
    selected=[own.StoredApprovalRecovery('test_z_missing_link_rule_is_record_local_not_a_worker_abort')]
if '--parser-copy' in sys.argv:
    selected=[own.StoredApprovalRecovery('test_other_record_shapes_preserve_later_work_and_exact_refusals'),
              own.StoredApprovalRecovery('test_urn_snapshot_does_not_abort_unrelated_queued_and_receipt_recovery'),
              own.DatabaseUUIDSpelling('test_database_spellings_preserve_hashes_and_restore_idle_after_refusal')]
hashes = dict(env.hashes)
for module in tuple(sys.modules.values()):
    filename = getattr(module, '__file__', None)
    if filename:
        path = Path(filename).resolve()
        if path.is_relative_to(env.ROOT) and path.suffix == '.py':
            hashes[str(path.relative_to(env.ROOT))] = env.sha(path)
(output / 'inputs.json').write_text(json.dumps(hashes, indent=2) + '\n')
(output / 'runtime-sources.json').write_text(json.dumps({n:{'path':str(p.relative_to(env.ROOT)),'sha256':env.sha(p)} for n,p in env.sources.items()},indent=2)+'\n')
(output / 'historical-inputs.json').write_text(json.dumps(env.resolved_inputs, indent=2) + '\n')
for logical in ('packages/spine/notify/send.py', 'packages/spine/notify/compose.py', 'packages/spine/tests/test_dispatch_record_isolation.py', 'packages/spine/tests/test_dispatch_recovery.py'):
    target = output / 'files' / logical
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(env.sources[logical].read_bytes())
started = time.monotonic()
result = None
try:
    print(json.dumps({'image': env.IMAGE, 'python': sys.version, 'selected': [t.id() for t in selected]}), flush=True)
    with (output / 'tests.txt').open('w') as stream:
        result = unittest.TextTestRunner(stream=stream, verbosity=2).run(unittest.TestSuite(selected))
finally:
    env.remove()
    absent = not env.present()
    changes = [name for name, digest in hashes.items() if env.sha(env.ROOT / name) != digest]
    record = {
        'run': result.testsRun if result else 0,
        'success': result.wasSuccessful() if result else False,
        'selected': [t.id() for t in selected],
        'failures': [(t.id(), detail) for t, detail in result.failures] if result else [],
        'errors': [(t.id(), detail) for t, detail in result.errors] if result else [],
        'skips': result.skipped if result else [],
        'seconds': time.monotonic() - started,
        'observations': subject.observations, 'own_observations': own.observations,
        'input_count': len(hashes), 'input_changes': changes,
        'owned_worker_absent': absent, 'cleanup': env.events,
        'image': env.IMAGE, 'python': sys.version,
        'scope': 'Fictional historical 128 migration sequence; no successor numbering, provider, full AC2/AC10, or gate qualification',
    }
    (output / 'results.json').write_text(json.dumps(record, indent=2) + '\n')
    print(json.dumps({k: record[k] for k in ('run', 'success', 'seconds', 'input_count', 'input_changes', 'owned_worker_absent')}), flush=True)
    assert absent and not changes
raise SystemExit(0 if result and result.wasSuccessful() else 1)
