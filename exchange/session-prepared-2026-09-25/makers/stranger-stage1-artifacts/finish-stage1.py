*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');E=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/stranger-stage1-artifacts')
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();s=s.replace("    def populated_capture(self, suffix='artifacts'):","    def populated_capture(self, suffix='artifacts', source=None, verifier=None):")
s=s.replace("        fake = self.root / 'verifier.py'\n        fake.write_text(\"print('GREEN: head pinned and reached')\\n\")", "        fake = verifier or self.root / 'verifier.py'\n        if verifier is None:\n            fake.write_text(\"print('GREEN: head pinned and reached')\\n\")")
s=s.replace("cap = capture.Capture(store, {'fictional_source': 'one'}, fake, sys.executable)", "cap = capture.Capture(store, source or {'fictional_source': 'one'}, fake, sys.executable)")
s=s.replace("\n\nif __name__ == '__main__':",'\n'+(E/'final-tests.txt').read_text()+"\n\nif __name__ == '__main__':");p.write_text(s)
p=W/'tools/stranger.py';s=p.read_text().replace('SPINE_WORKER','SPINE_TEST_WORKER');s=s.replace("    with (output / 'stdout.txt').open('xb')", "    process = None\n    with (output / 'stdout.txt').open('xb')")
old="""        except (OSError, ValueError, KeyError, TypeError, IndexError, capture.Refused) as exc:
            report['error'] = type(exc).__name__ + ': ' + str(exc)
    write_json(output / 'supervisor.json', report)"""
new="""        except BaseException as exc:
            report['error'] = type(exc).__name__ + ': ' + str(exc)
        finally:
            if process is not None and process.poll() is None:
                # Only the process group this invocation created. Docker and
                # escaped descendants remain explicitly unmeasured.
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                report['child_exit'] = process.wait()
    write_json(output / 'supervisor.json', report)"""
assert old in s;s=s.replace(old,new);p.write_text(s)
p=W/'tools/stranger_sources.json';c=json.loads(p.read_text());c['files']={f:hashlib.sha256((W/f).read_bytes()).hexdigest() for f in c['files']};p.write_text(json.dumps(c,indent=2)+'\n')
p=W/'tools/STRANGER_STAGE1.md';assert not p.exists();p.write_text('''# Named replay instrument, Stage 1

This is a development replay and artifact collector, not the M5 stranger ceremony.
It does not acquire fresh source, install dependencies, build, run the full oracle,
reserve Docker resources, clean up databases, reproduce all ledger claims, or
establish examination readiness. Those Stage 2 obligations remain outstanding.
No source ledger states or AMBER limitations change.

After an external owner reserves an execution window and a db_util worker, the
internal development invocation is:

```
PYTHONDONTWRITEBYTECODE=1 python3 tools/stranger.py replay --output /tmp/new-replay --reserved-worker 4651
```

Do not run it alongside an oracle or another owner of that worker. The actual
fixture environment variable is SPINE_TEST_WORKER. The replay sets it in its child;
it reserves nothing. Output must not already exist. Each run receives a fresh ID,
and partial output is retained. Exit zero means only that the six named tests and
their retained export evidence completed; resource_cleanup stays unmeasured and
ceremony_complete stays false. A timeout kills only the known child process group;
escaped sessions, Docker containers and volumes require the external owner's
closure process. No generic sweep or host cleanup is attempted.

The standard unittest loader runs the five whole story methods and the existing
ledger test from the fixed REQUIRED list. A normal TextTestResult records public
callbacks. Skips, expected failures, failed/skipped subtests, fixture errors, late
cleanup failures, missing IDs or unfinished output cannot fill a required success.
The source contract binds the named test/support/verifier bytes; it is reviewed
source, not independent authenticity or a complete product-tree provenance claim.
After a reviewed fixture or instrument change, regenerate only its file hashes
and have the new contract reviewed with the change. Unlisted product bytes and
fresh-acquisition provenance remain Stage 2 responsibilities.

Capture is explicit and inactive outside this child: no environment opt-in, module
hook, global patch or partial oracle collection. The six fixture files retain ten
original successful response bodies before mutation and fourteen original CLI
invocations: six expected successes, eight expected refusals, twelve head-pinned
and two intentionally unpinned negatives. Those numbers describe required coverage,
not a report that real journeys have run. Negative controls remain negative-only.
Raw route bytes and reserialized/tampered inputs are distinct artifacts. Borrowed
LivingLoop helpers identify the actual journey TestCase, not their source filename.

For each response, extra capture-only fixture DB head reads bracket the request;
the retained body must reach that head. Original CLI argv stays unchanged. J5's
control head derives from its earlier DB-pinned verified tail. Only exact matching
bytes, public CA, head, source and ordinary mode may reuse an existing success.
Otherwise at most five extra separate-process pinned checks verify secondary raw
originals. ESS controls retain the shim bytes and are explicitly emulation. The
existing shim requires a shell-safe OpenSSL executable path. Binary digests and
Python runtime identity are retained; broader toolchain parity belongs to Stage 2.

Only public CA material is copied. No cookie, private key, whole TSA directory or
full environment is retained. The local authority is fictional, not real-world
independent trust; its short certificate validity can limit later CLI replay.
Event files and content-addressed blobs are exclusive and checked again by the
supervisor. Their hashes detect missing/changed evidence; they are not a signature
against a party able to rewrite the instrument and the entire output together.

The five story outcomes are bounded rehearsal evidence. All other 163 named ledger
selectors at the reviewed baseline remain unmeasured, and the ledger test proves
structure, not their execution. This output is not the 212-row ceremony transcript.

Safe source/synthetic checks for a lease without database authority:

```
PYTHONDONTWRITECODE=1 python3 -m unittest packages.spine.tests.test_stranger
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_suite_integrity
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_tenancy_guard.CensusDetectionTest
```

The WHOLE tenancy-guard module starts a database and is not a static check. The
synthetic instrument suite uses temporary fictional modules, in-memory response
objects and harmless child commands; it does not run the real six-fixture replay.
Ordinary and distinct bypass review plus register/revert/digest and required gates
remain necessary before an instrument landing. A maker's focused checks are not
those independent doors.
'''.replace('PYTHONDONTWRITECODE','PYTHONDONTWRITEBYTECODE'))
print('additional synthetic cases, exact worker variable, source contract and limits doc written')
