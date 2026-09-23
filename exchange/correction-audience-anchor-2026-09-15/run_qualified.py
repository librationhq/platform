"""Owned fictional PG4308; preserve evidence and clean only this owner."""
import hashlib
import json
import socket
import subprocess
import sys
import unittest
from candidate_overlay import HERE, ROOT, install

assert not (HERE / 'qualified-pg-result.json').exists()
sources = install()
from packages.spine.tests import db_util
name = db_util.CONTAINER
assert (name, db_util.PORT) == ('spine-intake-test-pg-4308', 9809)
label = 'correction-anchor-qualified-20260915-4308'
def names():
    return subprocess.check_output(['docker', 'ps', '-a', '--format', '{{.Names}}'], text=True).splitlines()
assert name not in names(), 'Assigned worker occupied; nothing removed'
with socket.socket() as sock: sock.bind(('127.0.0.1', 9809))
image = subprocess.check_output(['docker', 'image', 'inspect', db_util.IMAGE, '--format', '{{.Id}}'], text=True).strip()
assert image == 'sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a'
def remove():
    result = subprocess.run(['docker', 'inspect', '--format', '{{index .Config.Labels "libration.candidate"}}', name], capture_output=True, text=True)
    if result.returncode: return
    assert result.stdout.strip() == label, 'Cleanup refused: wrong owner'
    subprocess.run(['docker', 'rm', '-f', '-v', name], check=True, capture_output=True)
original = db_util._run
def bounded(*cmd, **kwargs):
    if cmd[:4] == ('docker', 'rm', '-f', '-v'):
        assert cmd[4] == name
        remove()
        return subprocess.CompletedProcess(cmd, 0, b'', b'')
    if cmd[:3] == ('docker', 'run', '-d'):
        cmd = list(cmd)
        cmd[3:3] = ['--pull=never', '--memory=1g', '--cpus=2', '--pids-limit=256', '--label', 'libration.candidate=' + label]
        cmd[cmd.index('-p') + 1] = '127.0.0.1:9809:5432'
    return original(*cmd, **kwargs)
db_util._run = bounded
from packages.spine.tests import test_correction_origin as own
from packages.spine.tests import test_confession as compatibility
suite = unittest.defaultTestLoader.loadTestsFromModule(own)
assert suite.countTestCases() == 28
selected = [
 'test_the_confession_names_exactly_the_harmed',
 'test_the_confession_borrows_the_harming_notices_release',
 'test_confessing_against_unsigned_guidance_is_refused',
 'test_the_confession_approval_binds_EXACTLY_the_confession_snapshot',
 'test_the_approver_and_reason_are_the_correction_humans_sealed',
 'test_the_urgency_FLOOR_admits_critical_and_refuses_below_it',
 'test_an_ordinary_approval_binds_ITS_OWN_lineage_not_the_confessions',
 'test_two_sibling_confessions_DISPATCH_INDEPENDENTLY',
 'test_the_harmed_and_the_human_come_FROM_THE_SEALED_EVENT',
 'test_ONE_SEALED_CORRECTION_IS_CONFESSED_ONCE',
 'test_the_double_arm_guard_is_SERIALISED_BY_A_SESSION_LEASE',
 'test_the_confession_flies_on_the_CALLERS_expiry_not_D6s_default',
 'test_a_HARM_CORRECTION_does_NOT_transmit_through_a_STOP',
 'test_the_SUPPRESSED_confession_OPENS_the_restore_reach_task',
 'test_the_FREEZE_rides_the_APPROVAL_of_a_DIRECTLY_composed_confession',
 'test_a_confession_that_records_NO_correction_reads_NONE_not_a_GUESS',
 'test_reassess_REFUSES_a_confession_notice',
]
suite.addTests(compatibility.Confession(name) for name in selected)
assert suite.countTestCases() == 45
from packages.spine.tests import test_c1c_uuid_identity as identity
suite.addTests(unittest.defaultTestLoader.loadTestsFromModule(identity))
from packages.spine.tests import test_notice_action_review as notice_compatibility
notice_selected = [
 'test_both_preparations_are_read_only_and_final_attribution_is_exact',
 'test_full_actor_changes_and_rotation_refuse_old_reviews',
 'test_session_expiry_after_notice_lock_in_get_prepare_and_final',
 'test_actor_disabled_or_renamed_while_waiting_and_valid_wait_control',
 'test_session_expiry_after_approval_parent_fk_lock',
 'test_event_failure_rolls_back_both_http_business_acts',
]
suite.addTests(notice_compatibility.NoticeActionReview(name) for name in notice_selected)
assert suite.countTestCases() == 53
try:
    print('Candidate over exact 38-source base; Python', sys.version, 'image', image, 'owned localhost4308/9809', flush=True)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
finally:
    remove()
    assert name not in names()
    print('Owned worker4308 absent after label-checked container/volume cleanup.', flush=True)
bindings = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sources.values()}
for module in list(sys.modules.values()):
    value = getattr(module, '__file__', None)
    if not value: continue
    path = __import__('pathlib').Path(value).resolve()
    if path.is_relative_to(ROOT / 'packages/spine') and path.suffix == '.py':
        bindings[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
for path in db_util.MIGRATIONS:
    bindings[str(path.relative_to(ROOT))] = hashlib.sha256(path.read_bytes()).hexdigest()
for name in ['baseline_probes.py', 'run_qualified.py', 'overlay.py', 'candidate_overlay.py']:
    bindings[str((HERE/name).relative_to(ROOT))] = hashlib.sha256((HERE/name).read_bytes()).hexdigest()
(HERE / 'qualified-pg-result.json').write_text(json.dumps({'methods': result.testsRun, 'errors': len(result.errors),
    'failures': len(result.failures), 'image': image, 'python': sys.version, 'cleanup': 'owned worker4308 absent',
    'source_bindings': bindings}, indent=2) + '\n')
raise SystemExit(0 if result.wasSuccessful() else 1)
