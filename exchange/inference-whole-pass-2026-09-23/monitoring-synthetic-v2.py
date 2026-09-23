"""Finite stdlib-only adapter mechanics; never imports a product module."""
import hashlib
import json
from pathlib import Path
import signal
import sys
import threading
import types

ADAPTER = Path(__file__).parent / 'monitoring-worker-v2/selective_monitor.py'
ADAPTER_SHA = '911220bcb86ed73b1d5c20dc5da61332a87c6c13da80d290f1ddd76978c9910f'
assert sys.version_info[:3] == (3, 12, 14)
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
signal.alarm(15)
source = ADAPTER.read_bytes()
assert hashlib.sha256(source).hexdigest() == ADAPTER_SHA
module = types.ModuleType('synthetic_selected_adapter')
module.__file__ = str(ADAPTER)
exec(compile(source, str(ADAPTER), 'exec'), module.__dict__)
results = []


def exercise(mode, new_thread=False):
    bodies = []
    observations = []
    blocked = []
    failures = []
    record = {}
    stop = SystemExit('synthetic guard')

    def forbidden():
        bodies.append('synthetic-body-entered')

    def target(fail=False):
        receipt = 'synthetic-existing-receipt'
        if fail:
            raise ValueError('synthetic unwind')
        return receipt

    def guard(frame, event, value):
        if event == 'call' and frame.f_code is forbidden.__code__:
            raise stop

    def diagnostic(frame, event, value):
        if frame.f_code is target.__code__:
            observations.append((event, value, frame.f_locals.get('receipt')))

    def fixture(frame, event, value):
        if mode == 'nested' and event == 'call' and frame.f_code is target.__code__:
            try:
                forbidden()
            except BaseException as exc:
                blocked.append(exc is stop)

    def fault(frame, event, value):
        pass

    monitor = module.SelectiveMonitor(record=record,
        outer_codes={forbidden.__code__: 'synthetic.forbidden'}, outer_guard=guard,
        diagnostic_codes={target.__code__: 'synthetic.target'}, diagnostic=diagnostic,
        fixture_codes={target.__code__: 'synthetic.target'}, fixture_forbidden={},
        fault_code=fault.__code__)

    def action():
        try:
            if mode == 'ordinary':
                for _ in range(2):
                    try:
                        forbidden()
                    except BaseException as exc:
                        blocked.append(exc is stop)
            else:
                with monitor.observe(fixture, fault):
                    assert target() == 'synthetic-existing-receipt'
                    if mode == 'returns':
                        try:
                            target(True)
                        except ValueError:
                            pass
        except BaseException as exc:
            failures.append(type(exc).__name__)

    thread = None
    try:
        if new_thread:
            thread = threading.Thread(target=action)
            thread.start()
            thread.join(3)
            assert not thread.is_alive()
        else:
            action()
    finally:
        closed_clean = monitor.close()
    cleanup = record['monitoring']['cleanup']
    assert cleanup['owned_tools_free'] and cleanup['global_masks_zero'] and cleanup['local_masks_zero']
    assert all(x is None for x in (sys.getprofile(), threading.getprofile(), sys.gettrace(), threading.gettrace()))
    results.append(dict(mode=mode, new_thread=new_thread, bodies=bodies,
        blocked_same_exception=blocked, observations=observations,
        failures=failures, monitor=record['monitoring'], close_qualified=closed_clean))


def original_profile_nested():
    bodies = []
    blocked = []
    def forbidden():
        bodies.append('synthetic-body-entered')
    def target():
        return 1
    def callback(frame, event, value):
        if event != 'call':
            return
        if frame.f_code is forbidden.__code__:
            raise SystemExit('synthetic legacy guard')
        if frame.f_code is target.__code__:
            try:
                forbidden()
            except BaseException:
                blocked.append(True)
    assert sys.getprofile() is None
    try:
        sys.setprofile(callback)
        assert target() == 1
    finally:
        sys.setprofile(None)
    return dict(bodies=bodies, blocked=blocked)


for mode in ('nested', 'ordinary', 'returns'):
    for new_thread in (False, True):
        exercise(mode, new_thread)
legacy = original_profile_nested()
signal.alarm(0)
print(json.dumps(dict(adapter_sha256=ADAPTER_SHA, cases=results,
    original_profile_nested=legacy, product_modules_executed=False), indent=2))
