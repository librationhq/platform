# RET-1 owned backend R3 → R4: the host-transport construct, and nothing else

Maker 4934, 2026-10-11. `exchange/`-only, fictional data only, source plus one transport witness; no ledger row moves. R4 has **no door yet**: this file is what the door reads.

| | Bytes | sha256 |
|---|---:|---|
| R3 (accepted, unchanged): C:`exchange/session-prepared-2026-09-25/source/ret1-u4-fixture-2026-10-03/ret1_owned_backend.py` | 33,934 | `98f793dca1bca587a26d41a018fdcff3c964d4c1b55e344b4199236aa566c229` |
| R4: `exchange/ret1-install-2026-10-11/ret1_owned_backend_r4.py` | 37,613 | `3f04cc413e8b6d2d06d4280ed3790af8c47deb3fc4a7b6730d03a382e6bb961f` |

`diff R3 R4`: 52 lines added, 1 removed, in three hunks.

## One sentence per hunk

1. **@@ -361,7 +361,14 @@ — the network.** The one changed line drops `--internal` from `network create` and keeps the labelled bridge, which is owned by this one instance; the `--publish 127.0.0.1:<port>:5432` at R3:369 is untouched. The seven comment lines say why and carry the `ponytail:` ceiling: the container now keeps bridge egress, and the comment names the upgrade path if a ruling ever requires denying it.
2. **@@ -380,6 +387,16 @@ — the two checks before any migration.** After `pg_isready` succeeds and before `BASELINE_1`, R4 reads `container inspect --format '{{json .NetworkSettings.Ports}}'`. Unless that is exactly `{"5432/tcp":[{"HostIp":"127.0.0.1","HostPort":"<5501+worker>"}]}`, it raises `BackendFailure('RET1_BACKEND_PORTS_UNPUBLISHED')`. It then makes the host connection (hunk 3). Both run under the new `installation_phase` `HOST_TRANSPORT`, so a failure is attributed to that phase in the failure history.
3. **@@ -410,6 +427,40 @@ — the host connection.** The new method `_host_identity` makes one authenticated host-TCP connection. It runs a fresh `/opt/homebrew/bin/python3 -I -S -B` child that authenticates the R5 runner by sha256 and uses the runner's own `load_driver`, so the driver loads exactly as the preinstall will load it (105 pinned files, binary implementation guard). It connects with the runner's exact connect arguments (R5 runner :378), runs the runner's identity query (:379), and applies the runner's acceptance rule (:380–383): `session_user`, `current_user`, port and database must be exact, and a Docker bridge server address is kept as it was observed. It runs under the preinstall's registered 120 s child bound, so no new timer is introduced, and its stdout and stderr are captured like every other native command.

## What R4 keeps from R3, unchanged

Everything else, byte for byte. That covers the config schema and both admission gates, which still demand `SOURCE_READY_FOR_NATIVE_QUALIFICATION` (:67–92). It also covers the image pin and its identity check, `--pull never`, the baseline binding (f05c1bc6, 128 files, 973,880 B, 129 SQL files), the successor pin `9ac2ae95…`, the preinstall and supplier pins, the nine-module closure, the 105+2 driver pin, the port formula `5501+worker`, the exclusive label and name discipline, foreign-resource refusal, the read-only and cap-drop container flags, `initdb` on `--network none`, readiness through `docker exec`, the capture and custody protocol, reconcile and stop, and the R2-successor ordering. The surrounding text matches too (`difflib` over the two files): R3 lines 1–363 are R4 lines 1–363, R3 365–382 sit at +7, 383–411 at +17 and 412–513 at +51, and R3:364 is the one replaced line.

## What R4 does not settle (for the door)

- **Egress.** Dropping `--internal` gives the server container ordinary bridge egress (`plpython3u` is untrusted). INV-M §2 found that denial never held for host Python, and INV-G's search found no ruling that requires it. I did not repeat that search. The gap record says it "neither authorizes deleting --internal nor asserts that changing that flag is sufficient"; that judgment belongs to the door.
- **The fixture password.** It is the same fictional literal R3 already feeds `initdb` on stdin and that the R5 runner already uses, now appearing a second time in the probe child. Nothing new is introduced.
- **Time-of-check.** The probe re-reads the driver files through the runner's loader, which retains the bytes before executing anything. This is the same protection the preinstall has.

## The diff, verbatim (`diff -u R3 R4`)

```diff
--- /Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/source/ret1-u4-fixture-2026-10-03/ret1_owned_backend.py	2026-10-03 16:56:43
+++ /Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934/exchange/ret1-install-2026-10-11/ret1_owned_backend_r4.py	2026-10-11 10:32:53
@@ -361,7 +361,14 @@
             self._run('start','-a','-i',init,input=b'test\n',timeout=120)
             exit_state=self._run('container','inspect',init,'--format','{{.State.ExitCode}} {{.State.Running}}').stdout.decode().strip()
             if exit_state!='0 false':raise BackendFailure('RET1_BACKEND_INITIALIZATION_FAILED')
-            n=self._run('network','create','--internal','--label',label,self.network,creation=('network',self.network)).stdout.decode().strip()
+            # R4: a labelled, non-internal bridge for this one instance. An
+            # --internal network gets no effective port publication, so the host
+            # preinstall could never connect (gap record 2026-10-05).
+            # ponytail: the container keeps bridge egress; no ruling found requires
+            # denying it (INV-M section 2). Upgrade path if one does: keep --internal
+            # and add a host-reachable relay, or a masquerade-off bridge option
+            # (com.docker.network.bridge.enable_ip_masquerade=false, unmeasured).
+            n=self._run('network','create','--label',label,self.network,creation=('network',self.network)).stdout.decode().strip()
             if not re.fullmatch('[0-9a-f]{64}',n):raise BackendFailure('RET1_BACKEND_NETWORK_ID')
             self._label('network',n)
             # This deliberate loopback-only host transport needs different review
@@ -380,6 +387,16 @@
                     raise BackendFailure('RET1_BACKEND_READY_LATE')
                 if r.returncode==0:break
                 time.sleep(min(1,max(0,deadline-time.monotonic())))
+            # R4: the effective publication, not the requested HostConfig, is the
+            # host path: exactly 5432/tcp -> 127.0.0.1:<port>, or stop before any
+            # migration. Then one authenticated host-driver connection.
+            self.installation_phase='HOST_TRANSPORT'
+            raw=self._run('container','inspect',cid,'--format','{{json .NetworkSettings.Ports}}',phase='HOST_PORTS').stdout
+            try:ports=json.loads(raw,object_pairs_hook=_object)
+            except (ValueError,BackendReadiness):ports=None
+            if ports!={'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':str(self.port)}]}:
+                raise BackendFailure('RET1_BACKEND_PORTS_UNPUBLISHED')
+            self.host_identity=self._host_identity()
             for index,(phase,data) in enumerate(self.sql[:-1]):
                 self.installation_phase='BASELINE_'+str(index+1)
                 self._run('exec','-i',cid,'/usr/local/bin/psql','-X','-U','postgres','-d','postgres',
@@ -410,6 +427,40 @@
         # index when writable. No native/factory diagnostic escapes this handler.
         raise BackendFailure(primary_code)
 
+    def _host_identity(self):
+        # The runner's own authenticated driver loader, credentials shape and
+        # identity query (legacy_seed_runner_r5.py main, CONNECT), in a fresh
+        # isolated child under the preinstall's registered bound. No seed,
+        # allocator or project import; no SQL but the one identity SELECT.
+        bootstrap = """import hashlib,json,pathlib,sys
+p=pathlib.Path(sys.argv[1])
+if not p.is_absolute() or any(x.is_symlink() for x in (p,*p.parents)) or not p.is_file() or p.resolve(strict=True)!=p:raise SystemExit('RET1_TRANSPORT_RUNNER_PATH')
+b=p.read_bytes()
+if hashlib.sha256(b).hexdigest()!=sys.argv[2]:raise SystemExit('RET1_TRANSPORT_RUNNER_DRIFT')
+n={'__name__':'_ret1_transport_probe_private','__file__':str(p),'__package__':''}
+exec(compile(b,str(p),'exec',dont_inherit=True),n)
+r=json.loads(sys.stdin.buffer.read(),object_pairs_hook=n['pairs'])
+h=pathlib.Path(r['home']);h.mkdir(mode=0o700)
+psycopg=n['load_driver'](r['preinstall'],h,{})
+c=psycopg.connect(host='127.0.0.1',port=r['port'],dbname='postgres',user='postgres',password='test',autocommit=True,connect_timeout=5,sslmode='disable',gssencmode='disable',passfile='/dev/null')
+try:i=c.execute('SELECT session_user,current_user,inet_server_addr()::text,inet_server_port(),current_database()').fetchone()
+finally:c.close()
+print(json.dumps(list(i)))
+"""
+        ref=self.preinstall['runner']
+        argv=('/opt/homebrew/bin/python3','-I','-S','-B','-c',bootstrap,ref['path'],ref['sha256'])
+        env={'PATH':'/usr/bin:/bin','LANG':'C','LC_ALL':'C','PSYCOPG_IMPL':'binary'}
+        request=json.dumps({'port':self.port,'home':str(self.output/'transport'),'preinstall':self.preinstall},allow_nan=False,sort_keys=True).encode()+b'\n'
+        r=self._run(input=request,timeout=self.preinstall['timeout_seconds'],
+                    child_argv=argv,child_env=env,phase='HOST_TRANSPORT')
+        try:identity=json.loads(r.stdout)
+        except ValueError:identity=None
+        # The runner's own acceptance: role, port and database are exact; a
+        # Docker bridge server address is retained, never rewritten to loopback.
+        if type(identity) is not list or len(identity)!=5 or identity[0:2]!=['postgres','postgres'] or type(identity[2]) is not str or identity[3:]!=[5432,'postgres']:
+            raise BackendFailure('RET1_BACKEND_HOST_IDENTITY')
+        return identity
+
     def _preinstall(self):
         # The child authenticates its retained runner buffer before execution.
         # It has no site/PYTHONPATH/candidate path or original-module cache from
```
