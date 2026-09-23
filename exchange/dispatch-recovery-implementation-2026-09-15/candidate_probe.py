"""Characterize worker process death; no product edits or provider traffic.

Run with a previously unused SPINE_TEST_WORKER and --output-dir. The parent
owns one disposable PostgreSQL container. Children die by SIGKILL at observed
seams; a flushed local file represents the fake provider's independent record.
This is a characterization instrument, not AC-10 qualification or a cure.
"""
from __future__ import annotations
import run_env as env

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import time
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import psycopg

from packages.spine.notify import send as send_mod
from packages.spine.notify import dispatch as dispatch_mod
from packages.spine.tests import db_util
from packages.spine.tests.test_send_worker import SendWorker, T1
from packages.spine.worker import _dispatch
from packages.spine.store.fold import fold_staging


def emit(label, value):
    print(json.dumps({"label": label, "value": value}, default=str), flush=True)


def stop_at(name):
    emit("FAILPOINT", {"name": name, "pid": os.getpid()})
    # The parent kills this exact child after receiving the milestone.
    # A closed pipe is an instrument failure, never permission to continue.
    sys.stdin.readline()
    raise RuntimeError("parent released a kill-only milestone")


class FileProvider:
    def __init__(self, path, *, kill_after_accept=False):
        self.path = path
        self.kill_after_accept = kill_after_accept

    def send(self, *, endpoint, body, client_ref, subject=None):
        # No addresses or message bodies are needed in the evidence. The
        # append survives the sending process; it is not a PostgreSQL write.
        with self.path.open("a") as target:
            target.write(json.dumps({"client_ref": client_ref}) + "\n")
            target.flush()
            os.fsync(target.fileno())
        if self.kill_after_accept:
            stop_at("after_provider_before_record")
        return f"fake-{client_ref}"


class ObservedCursor:
    def __init__(self, cur, scenario):
        self.cur, self.scenario = cur, scenario

    def __enter__(self):
        self.cur.__enter__()
        return self

    def __exit__(self, *args):
        return self.cur.__exit__(*args)

    def __getattr__(self, name):
        return getattr(self.cur, name)

    def __iter__(self):
        return iter(self.cur)

    def execute(self, query, params=None, **kwargs):
        self.cur.execute(query, params, **kwargs)
        if (self.scenario == "inside_materialization"
                and isinstance(query, str)
                and query.startswith("INSERT INTO spine.delivery_projections ")):
            stop_at(self.scenario)
        return self


class ObservedConnection:
    def __init__(self, conn, scenario):
        self.conn, self.scenario = conn, scenario

    def __getattr__(self, name):
        return getattr(self.conn, name)

    def cursor(self, *args, **kwargs):
        return ObservedCursor(self.conn.cursor(*args, **kwargs), self.scenario)


def child(args):
    scenario = args.scenario
    with psycopg.connect(db_util.DSN, autocommit=True) as real_conn:
        real_conn.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))
        conn = ObservedConnection(real_conn, scenario)
        names = {"after_claim": "claim_for_send", "after_fence": "proceed_to_wire",
                 "before_wire": "_drive_queued", "before_activate": "_activate"}
        adapter = FileProvider(args.output_dir / "provider.jsonl",
                               kill_after_accept=scenario == "after_provider_before_record")

        def invoke():
            return send_mod.run_send(conn, tenant_id=T1, outbox_id=args.outbox,
                                     claimant="fictional-process-death-probe", adapter=adapter)

        if scenario in names:
            name = names[scenario]
            module = send_mod
            if scenario == 'after_fence':
                module, name = dispatch_mod, '_proceed_to_wire'
            original = getattr(module, name)

            def seam(*pos, **kw):
                if scenario in ("before_wire", "before_activate"):
                    stop_at(scenario)
                result = original(*pos, **kw)
                stop_at(scenario)
                return result

            with patch.object(module, name, side_effect=seam):
                result = invoke()
        else:
            result = invoke()
        emit("CHILD_COMPLETED", result)


def snapshot(conn, case, output):
    notice, outbox, card = case["notice"], case["outbox"], case["card"]
    state, expiry, payload = conn.execute(
        "SELECT state, lease_expires_at, payload_ref FROM spine.outbox WHERE tenant_id=%s AND outbox_id=%s",
        (T1, outbox)).fetchone()
    nstate, approval, digest = conn.execute(
        "SELECT n.state, n.approval_id, encode(a.rendering_hash,'hex') "
        "FROM spine.notices n JOIN spine.approvals a ON a.tenant_id=n.tenant_id "
        "AND a.approval_id=n.approval_id WHERE n.tenant_id=%s AND n.notice_id=%s",
        (T1, notice)).fetchone()
    deliveries = conn.execute(
        "SELECT delivery_id, state FROM spine.delivery_projections "
        "WHERE tenant_id=%s AND notice_id=%s ORDER BY delivery_id", (T1, notice)).fetchall()
    ids = {str(d) for d, _ in deliveries}
    provider_file = output / "provider.jsonl"
    calls = ([json.loads(line)["client_ref"] for line in provider_file.read_text().splitlines()]
             if provider_file.exists() else [])
    target_calls = [ref for ref in calls if ref in ids]
    staged = conn.execute(
        "SELECT count(*) FROM spine.event_staging WHERE tenant_id=%s AND card_id=%s "
        "AND literal='notice.dispatched'", (T1, card)).fetchone()[0]
    return {"outbox_state": state, "lease_expires_at": expiry,
            "notice_state": nstate, "approval_id": str(approval), "artifact_hash": digest,
            "delivery_states": dict(sorted(Counter(s for _, s in deliveries).items())),
            "deliveries": len(deliveries), "delivery_ids": sorted(ids),
            "preparation": payload.get("dispatch_preparation"), "dispatch_events_staged": staged,
            "provider_calls": len(target_calls),
            "provider_distinct_deliveries": len(set(target_calls))}


def launch_and_kill(args, case):
    cmd = [sys.executable, str(Path(__file__).resolve()), "--child", "--scenario", case["scenario"],
           "--outbox", case["outbox"], "--output-dir", str(args.output_dir), "--candidate"]
    child_output = args.output_dir / f"{case['scenario']}-child.jsonl"
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, bufsize=1)
    milestone = None
    try:
        deadline = time.monotonic() + 45
        with child_output.open("w") as capture:
            while time.monotonic() < deadline:
                ready, _, _ = select.select([proc.stdout], [], [], 0.2)
                if not ready:
                    if proc.poll() is not None:
                        break
                    continue
                line = proc.stdout.readline()
                if not line:
                    break
                capture.write(line)
                capture.flush()
                parsed = json.loads(line)
                if parsed["label"] == "FAILPOINT":
                    milestone = parsed["value"]
                    assert milestone["pid"] == proc.pid
                    assert milestone["name"] == case["scenario"]
                    proc.send_signal(signal.SIGKILL)
                    break
            rc = proc.wait(timeout=10)
            capture.write(proc.stdout.read())
        if case["scenario"] == "control":
            assert milestone is None and rc == 0, (rc, child_output.read_text())
        else:
            assert milestone is not None and rc == -signal.SIGKILL, (rc, child_output.read_text())
        return {"pid": proc.pid, "returncode": rc, "milestone": milestone}
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait(timeout=10)


def parent(args):
    assert db_util.WORKER == 4320, "use a separate, explicit worker identity"
    assert not args.output_dir.exists(), "preserve prior captures"
    args.output_dir.mkdir(parents=True)
    # db_util.start_db removes its named container. Prove it does not belong
    # to another run before allowing the existing fixture to start.
    existing = subprocess.run(["docker", "container", "ls", "--all", "--format", "{{.Names}}"],
                              capture_output=True, text=True, check=True)
    assert db_util.CONTAINER not in existing.stdout.splitlines(), "container already exists"
    sources = ["packages/spine/notify/send.py", "packages/spine/notify/dispatch.py",
               "packages/spine/worker.py", "packages/spine/tests/test_send_worker.py",
               "packages/spine/tests/db_util.py"]
    manifest = {**env.hashes, **{name: hashlib.sha256((env.sources.get(name) or ROOT / name).read_bytes()).hexdigest() for name in sources}}
    manifest[str(Path(__file__).relative_to(env.ROOT))]=env.sha(Path(__file__))
    (args.output_dir / "source-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    for target,path in env.sources.items():
        if path.is_relative_to(env.HERE/'files'):
            destination=args.output_dir/'files'/target
            destination.parent.mkdir(parents=True,exist_ok=True)
            destination.write_bytes(path.read_bytes())
    (args.output_dir/'candidate_probe.py').write_bytes(Path(__file__).read_bytes())
    emit("HARNESS", {"worker": db_util.WORKER, "container": db_util.CONTAINER,
                     "port": db_util.PORT, "base_manifest": env.sha(env.manifest),
                     "database_role": "postgres synthetic fixture", "provider": "local file fake"})
    started = False
    results = []
    try:
        SendWorker.setUpClass()
        started = True
        fixture = SendWorker()
        conn = fixture.conn
        scenarios = ["control", "after_claim", "after_fence", "inside_materialization",
                     "before_wire", "after_provider_before_record", "before_activate"]
        pairs=list(zip(scenarios,["ok", "ref", "amb", "amb2", "gap", "frz", "dep"]))
        if args.followthrough_only:
            pairs=[pair for pair in pairs if pair[0] in ('control','before_wire','before_activate')]
        for scenario, suffix in pairs:
            fixture.setUp()
            card, notice, outbox = fixture._authorized(suffix, people=3)
            case = {"scenario": scenario, "card": card, "notice": notice, "outbox": outbox}
            case["before"] = snapshot(conn, case, args.output_dir)
            case["process"] = launch_and_kill(args, case)
            case["after_process"] = snapshot(conn, case, args.output_dir)
            case["worker_dispatch_result"] = _dispatch(
                conn, tenant_id=T1, adapter=FileProvider(args.output_dir / "provider.jsonl"),
                claimant="fictional-restarted-dispatch-organ")
            case["after_worker_dispatch"] = snapshot(conn, case, args.output_dir)
            # No attempt is allowed to change the named approval or signed artifact.
            for stage in ("after_process", "after_worker_dispatch"):
                for field in ("approval_id", "artifact_hash"):
                    assert case[stage][field] == case["before"][field]
            results.append(case)
            emit("CASE", case)
        # Wait for EVERY remaining preparation claim, not merely the earliest.
        # No UPDATE ages a claim. Prior incomplete observation stays preserved.
        pending_claims=[case['outbox'] for case in results
                        if case['after_process']['outbox_state']=='claimed']
        emit('WAITING_FOR_ALL_ACTUAL_LEASE_EXPIRIES',{'outboxes':pending_claims})
        deadline=time.monotonic()+70
        while time.monotonic()<deadline:
            remaining,expired=(0,True) if not pending_claims else conn.execute(
                "SELECT count(*) FILTER (WHERE state='claimed'), "
                "bool_and(state<>'claimed' OR lease_expires_at<=clock_timestamp()) "
                "FROM spine.outbox WHERE tenant_id=%s AND outbox_id=ANY(%s::uuid[])",
                (T1,pending_claims)).fetchone()
            if expired: break
            time.sleep(.25)
        else: raise RuntimeError('Not all preparation leases expired in observation bound')
        expiry_witness={'remaining_claims':remaining,'all_expired':expired}
        recovered=_dispatch(conn,tenant_id=T1,
            adapter=FileProvider(args.output_dir/'provider.jsonl'),claimant='fictional-after-all-expiry')
        emit('EXPIRED_RECOVERY',{'expiry_witness':expiry_witness,'worker':recovered})
        for case in results:
            case['after_expired_recovery_pass']=snapshot(conn,case,args.output_dir)
            post=case['after_expired_recovery_pass']
            for field in ('approval_id','artifact_hash'):
                assert post[field]==case['before'][field]
            old_ids=case['after_process']['delivery_ids']
            if old_ids: assert post['delivery_ids']==old_ids
            assert post['deliveries']==3 and post['dispatch_events_staged']==1
            assert post['notice_state']==('dispatching' if case['scenario']=='after_provider_before_record' else 'notice_active')
        # This is the actual shared fold and a later regular-worker pass. It
        # proves exact event association, not a TSA or external provider fact.
        folded=fold_staging(conn,tenant_id=T1)
        folded_worker=_dispatch(conn,tenant_id=T1,
            adapter=FileProvider(args.output_dir/'provider.jsonl'),claimant='fictional-after-fold')
        emit('FOLDED_RECOVERY',{'fold':folded,'worker':folded_worker})
        for case in results:
            case['after_fold_and_worker']=snapshot(conn,case,args.output_dir)
            post=case['after_fold_and_worker']
            expected='executed' if case['scenario']=='after_provider_before_record' else 'acknowledged'
            assert post['outbox_state']==expected,(case['scenario'],post)
            assert post['delivery_ids']==case['after_expired_recovery_pass']['delivery_ids']
        payload_calls=[json.loads(line)['client_ref'] for line in (args.output_dir/'provider.jsonl').read_text().splitlines()]
        bound={str(row[0]) for row in conn.execute('SELECT delivery_id FROM spine.delivery_projections WHERE tenant_id=%s',(T1,)).fetchall()}
        assert all(ref in bound for ref in payload_calls), 'A synthetic provider call has no durable delivery identity'
        assert len(payload_calls)==len(set(payload_calls)), 'A delivery was accepted twice in these selected schedules'

        control = results[0]["after_worker_dispatch"]
        assert control["notice_state"] == "notice_active" and control["provider_calls"] == 3
        payload = {"completed_at": datetime.now(timezone.utc).isoformat(), "cases": results,
                   "expiry_witness":expiry_witness,"fold_result":folded,
                   "followthrough_only":args.followthrough_only,
                   "scope": f"one control and {len(results)-1} targeted worker-process kills; SMS fake only; "
                            "real PostgreSQL, privileged fixture; worker dispatch organ only; not AC-10"}
        (args.output_dir / "results.json").write_text(json.dumps(payload, indent=2, default=str) + "\n")
        emit("RESULT", {"control": 1, "sigkill_schedules": len(results)-1, "results": str(args.output_dir / "results.json")})
    finally:
        if started:
            SendWorker.tearDownClass()
        db_util.stop_db()
        remaining = subprocess.run(["docker", "container", "ls", "--all", "--format", "{{.Names}}"],
                                   capture_output=True, text=True, check=True)
        assert db_util.CONTAINER not in remaining.stdout.splitlines(), "owned container remains"
        emit("CLEANUP", {"owned_container_absent": db_util.CONTAINER})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", action="store_true")
    parser.add_argument("--followthrough-only", action="store_true")
    parser.add_argument("--child", action="store_true")
    parser.add_argument("--scenario")
    parser.add_argument("--outbox")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    child(args) if args.child else parent(args)
