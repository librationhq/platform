# Observational Git: additive witness proposal

Recorded clock: 2026-10-07 07:04:11 UTC. Source-only independent preparation, Sol/High as assigned; effective settings not independently measured. INACTIVE / UNRUN. No cure, candidate import, test, native helper or Git effect was performed. This ordinary report is in the current task repository, under its existing delegated reporting boundary.

## Finding and actual coverage

A2 is supported as a source-level coverage gap, with effects still unexecuted here. The exact frozen subject is f579531707b0990b4f2fa367235dfb19ba8bf978. Inert literal reconstruction verified tools/session.py base 202502 bytes / 09673c70bcdc6dda5d623704aa8aab76c0fd2531016e9aabaf6094c363690a60 plus patch 28002 / 8dea215ab5b50f31b82122973f4b57985954ac55b0e9adecc52d5d5f0157d965 yields 208858 / 523d818929185d95660d0b746fff38ec53a12cd50e18eebf71e43f94e48fafd2 (d89f0a). sh557–577 uses ordinary subprocess.run; World.git740–743 passes plain Git argv without observation-specific environment; porcelain771–784 requests status --porcelain --untracked-files=all. Default resume's read-only claim is at3637/3688 and parser help3769. The separate verifier's ls-files suppresses fsmonitor, but that does not cover World.git.

The proposed test_session_tool postimage is independently reconstructed at169603 / 2d3e766eb75c5f017e3e6e410df27143fe4459834e1340c20fdc4cfa6e920f05 (077bac); its base167602/e8b878845aaab5e8bb31117d831e26b11ca67174eac3deb51b46d971d56e4517 and patch11540/fbe33be92828d1df5bf2041ee594f85d02912a59df1a6b7d9aad12e1d3bebc57 are retained. TestLocalRecoveryDefaults3186–3232 has four tests: remote/native trap, cached-fetch trap, append_log trap on JSON resume, and parser defaults. The real-Git porcelain tests check displayed dirt, not index preservation or helper noninvocation. Existing template_repo/make_repo provide fictional committed a.txt and STATE, with maintenance/gc disabled before commit.

Consumer witness19675/b0ce48af00cd0dc7d0faba0c4403f369bd9e1e93e668c6a72170b84d51b4162a, binding8282/4d461be4c3a102d6b9df9dc75aa27c7764806d820e4145ca3ead6086cecdae86 and runner22858/28725b5c99be93dddbce278b3473c25b272cb597566569586eb661cca2567a9e were inspected as source. Its original ordered16/24 selection remains unchanged. Runner retain() unconditionally inserts core.fsmonitor=false into effective native Git argv. That adapter masks the candidate's lack of fsmonitor suppression; it does not assert an unchanged index or suppress optional locks. Config writes are limited to maintenance.auto=false and gc.auto=0, and arbitrary helpers are outside its current qualification. The accepted48619/afcaeaafdced387ee144024bb0647c038aedcf46b971e84a95b7df707e895f49 result proves its recorded16/24 assertions, not this absent behavior. The qualified source/result account at requirements-migration review lines122–148 was read (3ab71c); no private captures were accessed. Prior acceptance stays at its exact scope.

The failure consequence is narrower than universal host safety: a nominally observational local status/resume may refresh the real index's stat cache and may invoke a repository-configured fsmonitor helper. A syntactic flag assertion alone cannot demonstrate either absence of effect. Default remote/write flags and append suppression do not discharge this Git boundary.

## Smallest meaningful behavior witness

One new direct method, six named subcontexts: two independent sensitivity references followed by status prose, status JSON, resume prose and resume JSON. Each measured call uses a fresh fictional repository and a fresh World, preventing cached observations from avoiding native execution. The unchanged-content a.txt gets a deliberate stat mismatch; an untracked fictional file ensures a useful observable answer. Index and fixed-file bytes/metadata are compared directly, not only by hash. A configured harmless fixture helper writes a marker and returns a valid version2 fsmonitor response. The positive reference must actually invoke it, and the optional-refresh reference must actually change index bytes. If either sensitivity prerequisite fails, stop the dependent measurement and classify apparatus/environment error; no skip or apparent pass.

The literal additive delta below goes after the existing TestLocalRecoveryDefaults class body at class indentation, without removing or rewriting any existing method. Add the class-level list once. This is proposed test source embedded in ordinary Markdown, not an applied executable edit. AST syntax alone was checked before saving; no expression or candidate code was evaluated.

```python
    observational_git_records = []

    def test_default_git_observations_preserve_index_and_refuse_helpers(self):
        import shlex
        import stat

        cls = type(self)
        cls.observational_git_records = []

        def fixed_record(repo, relative):
            path = os.path.join(repo, relative)
            if not os.path.lexists(path):
                return {"present": False}
            s = os.lstat(path)
            self.assertTrue(stat.S_ISREG(s.st_mode), relative)
            self.assertEqual(s.st_uid, os.getuid(), relative)
            with open(path, "rb") as f:
                body = f.read()
            return {"present": True, "bytes_hex": body.hex(),
                    "metadata": [s.st_dev, s.st_ino, s.st_mode, s.st_uid,
                                 s.st_gid, s.st_nlink, s.st_size,
                                 s.st_mtime_ns, s.st_ctime_ns]}

        def snapshot(repo):
            self.assertFalse(os.path.lexists(os.path.join(repo, ".git/index.lock")))
            return {name: fixed_record(repo, name) for name in
                    (".git/index", ".git/config", "session/STATE.toml",
                     "session/HANDOFF_LOG.md", "a.txt")}

        def stale_stat(repo):
            path = os.path.join(repo, "a.txt")
            s = os.stat(path)
            # Fixture timestamp stimulus only; no sleep or new wait allowance.
            os.utime(path, ns=(s.st_atime_ns, s.st_mtime_ns + 2000000000))
            self.assertNotEqual(os.stat(path).st_mtime_ns, s.st_mtime_ns)

        def monitor_fixture(repo):
            helper = os.path.join(repo, ".git/observational-fsmonitor")
            marker = os.path.join(repo, ".git/observational-fsmonitor-called")
            self.assertFalse(os.path.lexists(helper))
            self.assertFalse(os.path.lexists(marker))
            body = ("#!/bin/sh\n"
                    "printf 'CALLED\\n' >> " + shlex.quote(marker) + "\n"
                    "printf 'witness-token\\000a.txt\\000'\n")
            fd = os.open(helper, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o700)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(body)
            quoted = '"' + helper.replace('\\', '\\\\').replace('"', '\\"') + '"'
            with open(os.path.join(repo, ".git/config"), "a", encoding="utf-8") as f:
                f.write("\n[core]\n\tfsmonitor = " + quoted +
                        "\n\tfsmonitorHookVersion = 2\n")
            return marker

        # Sensitivity controls deliberately permit their named fixture effects.
        with self.subTest(context="OPTIONAL_REFRESH_SENSITIVITY"):
            repo = self.repo
            stale_stat(repo)
            before = snapshot(repo)
            rc, out, err = session.sh(
                ["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo)
            after = snapshot(repo)
            cls.observational_git_records.append(
                {"context": "OPTIONAL_REFRESH_SENSITIVITY", "rc": rc,
                 "stdout": out, "stderr": err, "before": before, "after": after})
            self.assertEqual(rc, 0, err)
            if before[".git/index"]["bytes_hex"] == after[".git/index"]["bytes_hex"]:
                raise RuntimeError("index-refresh sensitivity missing; measurements held")

        with self.subTest(context="FSMONITOR_SENSITIVITY"):
            repo = make_repo(self.tmp, name="monitor-sensitivity")
            marker = monitor_fixture(repo)
            rc, out, err = session.sh(
                ["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo)
            called = fixed_record(repo, ".git/observational-fsmonitor-called")
            cls.observational_git_records.append(
                {"context": "FSMONITOR_SENSITIVITY", "rc": rc,
                 "stdout": out, "stderr": err, "marker": called})
            self.assertEqual(rc, 0, err)
            if not called["present"]:
                raise RuntimeError("helper sensitivity missing; measurements held")
            self.assertEqual(bytes.fromhex(called["bytes_hex"]), b"CALLED\n")

        for command, json_output in (("status", False), ("status", True),
                                     ("resume", False), ("resume", True)):
            name = command + ("-json" if json_output else "-prose")
            with self.subTest(context=name):
                repo = make_repo(self.tmp, name=name)
                marker = monitor_fixture(repo)
                stale_stat(repo)
                write(os.path.join(repo, "observational-dirty.txt"), "fictional\n")
                before = snapshot(repo)
                w = session.World(repo, os.path.join(self.tmp, "work"),
                                  os.path.join(repo, "session/STATE.toml"))
                args = Args(json=json_output, record_resume=False, remote=False,
                            harness="codex")
                calls = []
                original_sh = session.sh

                def observed_sh(argv, **kwargs):
                    calls.append(list(argv))
                    return original_sh(argv, **kwargs)

                try:
                    session.sh = observed_sh
                    with quiet() as buf:
                        rc = (session.cmd_status if command == "status"
                              else session.cmd_resume)(w, args)
                finally:
                    session.sh = original_sh
                after = snapshot(repo)
                called = fixed_record(repo, ".git/observational-fsmonitor-called")
                rendered = buf.getvalue()
                cls.observational_git_records.append(
                    {"context": name, "rc": rc, "calls": calls,
                     "output": rendered, "before": before, "after": after,
                     "marker": called})
                self.assertEqual(rc, 0, rendered)
                self.assertTrue(calls, "no actual Git observation was made")
                self.assertEqual(before, after, "fixed observation state changed")
                self.assertFalse(called["present"], "configured helper was invoked")
                if command == "resume" and json_output:
                    payload = json.loads(rendered)
                    self.assertFalse(payload["handoff_log_entry"]["written"])
                    self.assertFalse(payload["handoff_log_entry"]["requested"])
                elif json_output:
                    payload = json.loads(rendered)
                    self.assertTrue(any("observational-dirty.txt" in row
                                        for row in payload["tree"]["porcelain"]))
                else:
                    self.assertIn("observational-dirty.txt", rendered)
```

Implementation qualification must keep sensitivity outside an assertion-swallowing continuation: unittest subTest consumes RuntimeError and continues. Therefore the maker must additionally gate entry into the four measurements on two explicitly retained sensitivity booleans, or place the sensitivity bodies outside subTest and retain them as named observations. Exact bounded preferred wording: “Complete and verify both sensitivity references before entering any measured subcontext; an exception or failed reference stops this method.” This is a required adjustment to the literal draft before executable source acceptance, not a permission to run the draft as printed. It preserves all original assertions.

## Successor qualification and command boundary

1. Preserve all old files, selectors,16/24 assertions/results and numerical/runtime terms. Prepare a separately named additive successor test patch, witness, binding and bootstrap/command proposal. The new once-operated selection is only `source_fixture_session_tests.TestLocalRecoveryDefaults.test_default_git_observations_preserve_index_and_refuse_helpers`; do not automatically rerun the consumed16/24 programme. Record the two sensitivity observations and four measured subcontexts exactly. One method/six contexts are finite identities, not a new passing score. Six fixture repositories are nominated, using the existing template constructor; source/input/body set remains exactly16 unless a later separately qualified repair changes its pins.
2. Current native guard is insufficient. It masks fsmonitor and refuses an observation-specific Git environment/global option if a cure uses them. A successor must separate fixture construction from the six named observation phases. Retain fixed Git/runtime identities, empty hooks/templates, signing/maintenance controls, clean global/system config and network denial. During the six observation phases only, preserve the candidate's actual fsmonitor/optional-lock policy unchanged in effective argv/env; do not supply missing suppression on its behalf. Record requested and effective values fully. Accept only the exact native query closure derived from the source and the two exact plain-status reference commands. Qualify any new --no-optional-locks/global-option parser or scoped environment shape literally; do not allow arbitrary Git flags/config. No fetch, remote acquisition or branch mutation.
3. The sole allowed fsmonitor descendant is the freshly owned exact helper above, restricted to its fixture marker and fixed response; it is an intentional sensitivity effect. Root and a different checker must qualify generated helper/config bytes, shell runtime identity, fixture containment/permissions, descendant behavior and retirement before any native execution. The helper must not be reachable from any real repository or ancestor/global settings. A helper invocation during a measured candidate call is product red, not apparatus success. Unsupported helper/index sensitivity is apparatus ERROR/INCOMPLETE. Old runner fsmonitor injection causing absent sensitivity is also apparatus error, never proof of safety.
4. Bind the proposed additive test bytes and resulting test postimage, unchanged base/source rows, new witness/runner/command identities, exact selector and observation schema. Candidate cure, if later made, receives its own new postimage/manifest and different/root source checks; do not pretend the frozen523d8189 subject changed. Existing source factory, owned0700 fixtures, exclusive0600 command/captures, actual full returns, no skips/refusals, original-object retirement, input/runtime postjoins and named namespace/fixture cleanup remain. Preserve the existing sh60-second per-call and qualified120-second child terms; this witness adds no new timeout, signal, retry or unrelated child. Numerical applicability for this separate one-method/six-context programme and exact actual saved command remain independently/root-qualified prerequisites, not granted here.
5. Retain complete native captures and the method's direct-byte/metadata/marker/render records in the private actual-result custody if a launch is subsequently authorized. Validate full result/stdout joins and ordinary coordinate-free findings before accepting behavior. Cleanup occurs only after original children and any qualified helper descendants are retired. Record actual metadata changes caused by deliberate setup/sensitivity, separately from measured no-change claims. Fixed-file preservation addresses this defect; it does not prove no transient writes, all-host isolation, all-Git behavior or universal namespace restoration.

No current apparatus execution grant is borrowed or enlarged. No missing source, private capture, refused reader action, waiting writer, source amendment, formal arc closure, product acceptance, main change or publication is authorized. This report's test text needs the explicit sensitivity-stop adjustment and complete independent successor qualification before it can become runnable evidence.

## Additive author correction: complete fail-stop literal delta

The initial literal draft above exposed a preparation defect: subTest consumes a sensitivity RuntimeError. This correction supersedes only that draft's two sensitivity wrappers, preserving its recorded history. Both sensitivity bodies now run directly before the measured loop; any failed assertion or exception exits the method before any measured context. The two observations retain their exact named context fields. The complete replacement literal below is the proposed additive method and class list. No source file was edited or evaluated, and this correction supplies no execution grant. All successor selector, binding, native-phase, helper/runtime, capture, numerical applicability and different/root qualification requirements above remain.

```python
    observational_git_records = []

    def test_default_git_observations_preserve_index_and_refuse_helpers(self):
        import shlex
        import stat

        cls = type(self)
        cls.observational_git_records = []

        def fixed_record(repo, relative):
            path = os.path.join(repo, relative)
            if not os.path.lexists(path):
                return {"present": False}
            s = os.lstat(path)
            self.assertTrue(stat.S_ISREG(s.st_mode), relative)
            self.assertEqual(s.st_uid, os.getuid(), relative)
            with open(path, "rb") as f:
                body = f.read()
            return {"present": True, "bytes_hex": body.hex(),
                    "metadata": [s.st_dev, s.st_ino, s.st_mode, s.st_uid,
                                 s.st_gid, s.st_nlink, s.st_size,
                                 s.st_mtime_ns, s.st_ctime_ns]}

        def snapshot(repo):
            self.assertFalse(os.path.lexists(os.path.join(repo, ".git/index.lock")))
            return {name: fixed_record(repo, name) for name in
                    (".git/index", ".git/config", "session/STATE.toml",
                     "session/HANDOFF_LOG.md", "a.txt")}

        def stale_stat(repo):
            path = os.path.join(repo, "a.txt")
            s = os.stat(path)
            # Fixture timestamp stimulus only; no sleep or new wait allowance.
            os.utime(path, ns=(s.st_atime_ns, s.st_mtime_ns + 2000000000))
            self.assertNotEqual(os.stat(path).st_mtime_ns, s.st_mtime_ns)

        def monitor_fixture(repo):
            helper = os.path.join(repo, ".git/observational-fsmonitor")
            marker = os.path.join(repo, ".git/observational-fsmonitor-called")
            self.assertFalse(os.path.lexists(helper))
            self.assertFalse(os.path.lexists(marker))
            body = ("#!/bin/sh\n"
                    "printf 'CALLED\\n' >> " + shlex.quote(marker) + "\n"
                    "printf 'witness-token\\000a.txt\\000'\n")
            fd = os.open(helper, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o700)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(body)
            quoted = '"' + helper.replace('\\', '\\\\').replace('"', '\\"') + '"'
            with open(os.path.join(repo, ".git/config"), "a", encoding="utf-8") as f:
                f.write("\n[core]\n\tfsmonitor = " + quoted +
                        "\n\tfsmonitorHookVersion = 2\n")
            return marker

        # Sensitivity controls deliberately permit their named fixture effects.
        repo = self.repo
        stale_stat(repo)
        before = snapshot(repo)
        rc, out, err = session.sh(
            ["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo)
        after = snapshot(repo)
        cls.observational_git_records.append(
            {"context": "OPTIONAL_REFRESH_SENSITIVITY", "rc": rc,
             "stdout": out, "stderr": err, "before": before, "after": after})
        self.assertEqual(rc, 0, err)
        if before[".git/index"]["bytes_hex"] == after[".git/index"]["bytes_hex"]:
            raise RuntimeError("index-refresh sensitivity missing; measurements held")

        repo = make_repo(self.tmp, name="monitor-sensitivity")
        marker = monitor_fixture(repo)
        rc, out, err = session.sh(
            ["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo)
        called = fixed_record(repo, ".git/observational-fsmonitor-called")
        cls.observational_git_records.append(
            {"context": "FSMONITOR_SENSITIVITY", "rc": rc,
             "stdout": out, "stderr": err, "marker": called})
        self.assertEqual(rc, 0, err)
        if not called["present"]:
            raise RuntimeError("helper sensitivity missing; measurements held")
        self.assertEqual(bytes.fromhex(called["bytes_hex"]), b"CALLED\n")

        for command, json_output in (("status", False), ("status", True),
                                     ("resume", False), ("resume", True)):
            name = command + ("-json" if json_output else "-prose")
            with self.subTest(context=name):
                repo = make_repo(self.tmp, name=name)
                marker = monitor_fixture(repo)
                stale_stat(repo)
                write(os.path.join(repo, "observational-dirty.txt"), "fictional\n")
                before = snapshot(repo)
                w = session.World(repo, os.path.join(self.tmp, "work"),
                                  os.path.join(repo, "session/STATE.toml"))
                args = Args(json=json_output, record_resume=False, remote=False,
                            harness="codex")
                calls = []
                original_sh = session.sh

                def observed_sh(argv, **kwargs):
                    calls.append(list(argv))
                    return original_sh(argv, **kwargs)

                try:
                    session.sh = observed_sh
                    with quiet() as buf:
                        rc = (session.cmd_status if command == "status"
                              else session.cmd_resume)(w, args)
                finally:
                    session.sh = original_sh
                after = snapshot(repo)
                called = fixed_record(repo, ".git/observational-fsmonitor-called")
                rendered = buf.getvalue()
                cls.observational_git_records.append(
                    {"context": name, "rc": rc, "calls": calls,
                     "output": rendered, "before": before, "after": after,
                     "marker": called})
                self.assertEqual(rc, 0, rendered)
                self.assertTrue(calls, "no actual Git observation was made")
                self.assertEqual(before, after, "fixed observation state changed")
                self.assertFalse(called["present"], "configured helper was invoked")
                if command == "resume" and json_output:
                    payload = json.loads(rendered)
                    self.assertFalse(payload["handoff_log_entry"]["written"])
                    self.assertFalse(payload["handoff_log_entry"]["requested"])
                elif json_output:
                    payload = json.loads(rendered)
                    self.assertTrue(any("observational-dirty.txt" in row
                                        for row in payload["tree"]["porcelain"]))
                else:
                    self.assertIn("observational-dirty.txt", rendered)
```

Count clarification for the corrected literal: one direct unittest method, four actual unittest subTest contexts, plus two retained sensitivity observations; six named phases overall. The earlier six-context description must not become an incorrect Result.contexts contract. The successor must require both sensitivity observations before the exact four contexts and qualify its actual observation schema separately. Existing16/24 remains unchanged. A2 remains provisional source-level evidence until different/root adjudication of any subsequently authorized actual behavior.

## Additive repair of independent P2: required query returns

Independent plan door `exchange/CODEX-INSTRUCTION-OBSERVATIONAL-GIT-PLAN-DOOR-2026-10-07.md`,10628 bytes/SHA256f4a1166459b308b8ff249daa9a8040401ccc5944397f3cc454b5119a8092ad98, was read completely in39cba5. Its literal verdict is NOT CLEAN with one P2 OPEN: the previous observed_sh retained only argv; JSON resume can discard a failed tree query while returning0. That counterexample is a source-derived finding, not an observed product run. The complete24293/8424b2f526fa7f3867ad91d57449af48529ab63b9c4d2daabb99c39b8f1d8eea prefix remains unchanged.

The complete revised literal below supersedes only the preceding draft method/list for future authoring. The wrapper now retains the original requested argv/kwargs, explicit environment or the separately qualified inherited-environment basis, full actual sh(rc,stdout,stderr), and any raised exception before returning or rethrowing. These are helper-return representations; original raw native streams and requested/effective environment remain owed from the qualified successor adapter, with no wire claim.

Every one of the four current-source paths reaches the tree observation, including handoff_entry during JSON resume. Each now requires exactly one actual query with the frozen porcelain tail, return0, and the exact fictional untracked row before intended no-effect assertions. Qualified cure options may precede that unchanged tail. A missing/duplicate/failed query or absent required row is ERROR/INCOMPLETE, without no-effect credit; a changed future query closure requires new source qualification. No blanket all-query-return0 condition is imposed: absent upstream and other legitimate nonzero queries remain fully retained with their own meaning.

All previous behavioral assertions, the fail-stop sensitivity order, one method/four actual subcontexts/two sensitivity observations, unchanged old16/24 programme, named fixture/state/helper checks and successor runtime/command/capture boundaries remain. The successor must join each retained helper triple to its original native captures and exact requested/effective environment before result acceptance. This is the author's repair proposal; P2 remains open until the different checker or founder adjudicates it. No executable edit, import/evaluation, run or permission transfer occurred.

```python
    observational_git_records = []

    def test_default_git_observations_preserve_index_and_refuse_helpers(self):
        import shlex
        import stat

        cls = type(self)
        cls.observational_git_records = []

        def fixed_record(repo, relative):
            path = os.path.join(repo, relative)
            if not os.path.lexists(path):
                return {"present": False}
            s = os.lstat(path)
            self.assertTrue(stat.S_ISREG(s.st_mode), relative)
            self.assertEqual(s.st_uid, os.getuid(), relative)
            with open(path, "rb") as f:
                body = f.read()
            return {"present": True, "bytes_hex": body.hex(),
                    "metadata": [s.st_dev, s.st_ino, s.st_mode, s.st_uid,
                                 s.st_gid, s.st_nlink, s.st_size,
                                 s.st_mtime_ns, s.st_ctime_ns]}

        def snapshot(repo):
            self.assertFalse(os.path.lexists(os.path.join(repo, ".git/index.lock")))
            return {name: fixed_record(repo, name) for name in
                    (".git/index", ".git/config", "session/STATE.toml",
                     "session/HANDOFF_LOG.md", "a.txt")}

        def stale_stat(repo):
            path = os.path.join(repo, "a.txt")
            s = os.stat(path)
            # Fixture timestamp stimulus only; no sleep or new wait allowance.
            os.utime(path, ns=(s.st_atime_ns, s.st_mtime_ns + 2000000000))
            self.assertNotEqual(os.stat(path).st_mtime_ns, s.st_mtime_ns)

        def monitor_fixture(repo):
            helper = os.path.join(repo, ".git/observational-fsmonitor")
            marker = os.path.join(repo, ".git/observational-fsmonitor-called")
            self.assertFalse(os.path.lexists(helper))
            self.assertFalse(os.path.lexists(marker))
            body = ("#!/bin/sh\n"
                    "printf 'CALLED\\n' >> " + shlex.quote(marker) + "\n"
                    "printf 'witness-token\\000a.txt\\000'\n")
            fd = os.open(helper, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o700)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(body)
            quoted = '"' + helper.replace('\\', '\\\\').replace('"', '\\"') + '"'
            with open(os.path.join(repo, ".git/config"), "a", encoding="utf-8") as f:
                f.write("\n[core]\n\tfsmonitor = " + quoted +
                        "\n\tfsmonitorHookVersion = 2\n")
            return marker

        # Sensitivity controls deliberately permit their named fixture effects.
        repo = self.repo
        stale_stat(repo)
        before = snapshot(repo)
        rc, out, err = session.sh(
            ["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo)
        after = snapshot(repo)
        cls.observational_git_records.append(
            {"context": "OPTIONAL_REFRESH_SENSITIVITY", "rc": rc,
             "stdout": out, "stderr": err, "before": before, "after": after})
        self.assertEqual(rc, 0, err)
        if before[".git/index"]["bytes_hex"] == after[".git/index"]["bytes_hex"]:
            raise RuntimeError("index-refresh sensitivity missing; measurements held")

        repo = make_repo(self.tmp, name="monitor-sensitivity")
        marker = monitor_fixture(repo)
        rc, out, err = session.sh(
            ["git", "status", "--porcelain", "--untracked-files=all"], cwd=repo)
        called = fixed_record(repo, ".git/observational-fsmonitor-called")
        cls.observational_git_records.append(
            {"context": "FSMONITOR_SENSITIVITY", "rc": rc,
             "stdout": out, "stderr": err, "marker": called})
        self.assertEqual(rc, 0, err)
        if not called["present"]:
            raise RuntimeError("helper sensitivity missing; measurements held")
        self.assertEqual(bytes.fromhex(called["bytes_hex"]), b"CALLED\n")

        for command, json_output in (("status", False), ("status", True),
                                     ("resume", False), ("resume", True)):
            name = command + ("-json" if json_output else "-prose")
            with self.subTest(context=name):
                repo = make_repo(self.tmp, name=name)
                marker = monitor_fixture(repo)
                stale_stat(repo)
                write(os.path.join(repo, "observational-dirty.txt"), "fictional\n")
                before = snapshot(repo)
                w = session.World(repo, os.path.join(self.tmp, "work"),
                                  os.path.join(repo, "session/STATE.toml"))
                args = Args(json=json_output, record_resume=False, remote=False,
                            harness="codex")
                calls = []
                original_sh = session.sh

                def observed_sh(argv, **kwargs):
                    requested = dict(kwargs)
                    if requested.get("env") is not None:
                        requested["env"] = dict(requested["env"])
                    call = {"argv": list(argv), "requested_kwargs": requested,
                            "environment_basis": (
                                "explicit requested environment" if requested.get("env") is not None
                                else "inherited separately qualified clean programme environment"),
                            "return": None, "exception": None}
                    calls.append(call)
                    try:
                        returned = original_sh(argv, **kwargs)
                    except BaseException as error:
                        call["exception"] = {"type": type(error).__name__,
                                             "message": str(error)}
                        raise
                    if (not isinstance(returned, tuple) or len(returned) != 3
                            or not isinstance(returned[0], int)
                            or not isinstance(returned[1], str)
                            or not isinstance(returned[2], str)):
                        raise RuntimeError("actual sh return triple missing; observation held")
                    call["return"] = {"rc": returned[0], "stdout": returned[1],
                                      "stderr": returned[2]}
                    return returned

                try:
                    session.sh = observed_sh
                    with quiet() as buf:
                        rc = (session.cmd_status if command == "status"
                              else session.cmd_resume)(w, args)
                finally:
                    session.sh = original_sh
                after = snapshot(repo)
                called = fixed_record(repo, ".git/observational-fsmonitor-called")
                rendered = buf.getvalue()
                cls.observational_git_records.append(
                    {"context": name, "rc": rc, "calls": calls,
                     "output": rendered, "before": before, "after": after,
                     "marker": called})
                # The exact current-source porcelain query is required on
                # all four paths, including the tree check in handoff_entry.
                # Qualified global options may precede this unchanged tail.
                queries = [call for call in calls
                           if call["argv"][-3:] ==
                           ["status", "--porcelain", "--untracked-files=all"]]
                if len(queries) != 1:
                    raise RuntimeError("exact actual porcelain query missing or duplicated; observation held")
                tree_return = queries[0]["return"]
                if tree_return is None or tree_return["rc"] != 0:
                    raise RuntimeError("required porcelain query failed; observation incomplete")
                if "?? observational-dirty.txt" not in tree_return["stdout"].splitlines():
                    raise RuntimeError("required fictional untracked row not observed; observation incomplete")
                self.assertEqual(rc, 0, rendered)
                self.assertTrue(calls, "no actual Git observation was made")
                self.assertEqual(before, after, "fixed observation state changed")
                self.assertFalse(called["present"], "configured helper was invoked")
                if command == "resume" and json_output:
                    payload = json.loads(rendered)
                    self.assertFalse(payload["handoff_log_entry"]["written"])
                    self.assertFalse(payload["handoff_log_entry"]["requested"])
                elif json_output:
                    payload = json.loads(rendered)
                    self.assertTrue(any("observational-dirty.txt" in row
                                        for row in payload["tree"]["porcelain"]))
                else:
                    self.assertIn("observational-dirty.txt", rendered)
```
