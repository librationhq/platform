# RET1/U4 local backend component probe

## Verdict

Neither exact already-present image qualifies the selected PostgreSQL18 + PLPython/CPython3.14 backend. The pgvector image lacks the two named PLPython artifacts at pg_config's actual locations. The Alpine image has them, but its available linker cannot resolve libpython3.14.so.1.0. No extension, embedded interpreter, database, source function or witness was initialized/executed. This is component evidence, not a behavioral red or product acceptance.

F investigator after its separate Python source freeze; requested GPT-6.1 Sol High, served telemetry unavailable. Inherited T3/person-privacy and word-loss. Whole authenticated probe brief4750/08179d882a9c33d011ed120b9d674c82ca7f2c123d2ad8c59b5eeb40ba78384c and whole prior metadata report9622/2ddd922c3c65f53a441da99bfaf272e3d7bd7f935fb458646c675201d6b87999 read; accepted final backend contract22340/3c4b09d03b8b2aa599b16e49f63daa8a9d28d251bcda129898415885e94a37fb retained from complete earlier source reading. Completion/report clock receipt2026-10-03 07:44:35UTC; measured durations below use monotonic clock around each actual Docker child, not estimated wall-clock dates.

## Actual invocations

Exactly one disposable probe per immutable image. Host command was Python stdlib subprocess.run(argv,capture_output=True), sequentially. The exact argument vectors are below; the last argument is fixed shell source, never evaluated supplied command text. No container environment override, host mount, volume, port, credential or downloaded tag was supplied. Docker used the declared local Unix socket, network-none, read-only, pull-never, no logging, all capabilities dropped, no new privileges, numeric unprivileged UID/GID and /bin/sh entrypoint. Neither image's database entrypoint nor PostgreSQL server ran.

### Probe 1

```json
[
  "/usr/local/bin/docker",
  "--host",
  "unix:///var/run/docker.sock",
  "run",
  "--name",
  "ret1-u4-pgvector-components-20261003",
  "--rm",
  "--pull=never",
  "--network=none",
  "--read-only",
  "--log-driver=none",
  "--cap-drop=ALL",
  "--security-opt=no-new-privileges",
  "--user=65534:65534",
  "--entrypoint",
  "/bin/sh",
  "sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a",
  "-c",
  "observe() {\n  printf '\\nCOMMAND'; printf ' %s' \"$@\"; printf '\\n'\n  \"$@\"\n  status=$?\n  printf 'NATIVE_COMMAND_EXIT=%s\\n' \"$status\"\n}\nobserve postgres --version\nobserve pg_config --version\nobserve pg_config --configure\nprintf '\\nCOMMAND pg_config --pkglibdir\\n'\nlibdir=$(pg_config --pkglibdir)\nstatus=$?\nprintf '%s\\nNATIVE_COMMAND_EXIT=%s\\n' \"$libdir\" \"$status\"\nif [ \"$status\" = 0 ]; then\n  case \"$libdir\" in\n    /*) library=\"$libdir/plpython3.so\"\n        if [ -f \"$library\" ]; then\n          printf 'PLPYTHON_LIBRARY=PRESENT %s\\n' \"$library\"\n          if command -v sha256sum >/dev/null 2>&1; then observe sha256sum \"$library\"; elif command -v shasum >/dev/null 2>&1; then observe shasum -a 256 \"$library\"; else printf 'HASH_UTILITY=ABSENT\\n'; fi\n          if command -v ldd >/dev/null 2>&1; then observe ldd \"$library\"; else printf 'LDD=ABSENT\\n'; fi\n        else printf 'PLPYTHON_LIBRARY=ABSENT %s\\n' \"$library\"; fi ;;\n    *) printf 'LIBRARY_PATH=UNUSABLE\\n' ;;\n  esac\nfi\nprintf '\\nCOMMAND pg_config --sharedir\\n'\nsharedir=$(pg_config --sharedir)\nstatus=$?\nprintf '%s\\nNATIVE_COMMAND_EXIT=%s\\n' \"$sharedir\" \"$status\"\nif [ \"$status\" = 0 ]; then\n  case \"$sharedir\" in\n    /*) control=\"$sharedir/extension/plpython3u.control\"\n        if [ -f \"$control\" ]; then\n          printf 'PLPYTHON_CONTROL=PRESENT %s\\n' \"$control\"\n          if command -v sha256sum >/dev/null 2>&1; then observe sha256sum \"$control\"; elif command -v shasum >/dev/null 2>&1; then observe shasum -a 256 \"$control\"; else printf 'HASH_UTILITY=ABSENT\\n'; fi\n        else printf 'PLPYTHON_CONTROL=ABSENT %s\\n' \"$control\"; fi ;;\n    *) printf 'SHARE_PATH=UNUSABLE\\n' ;;\n  esac\nfi\nif command -v python3 >/dev/null 2>&1; then observe python3 --version; else printf 'PYTHON3_COMMAND=ABSENT\\n'; fi\nif command -v python3.14 >/dev/null 2>&1; then observe python3.14 --version; else printf 'PYTHON314_COMMAND=ABSENT\\n'; fi\n"
]
```

Native Docker exit **0**; elapsed **2.3666659999871626seconds**. Command returned through the requested `--rm` path. No extra container inventory or independent deletion verification was run. No collision/refusal occurred.

The complete public-image component stdout is retained below; each NATIVE_COMMAND_EXIT is the real command status, distinct from the shell/Docker exit.

```text

COMMAND postgres --version
postgres (PostgreSQL) 18.6 (Debian 18.6-1.pgdg12+2)
NATIVE_COMMAND_EXIT=0

COMMAND pg_config --version
PostgreSQL 18.6 (Debian 18.6-1.pgdg12+2)
NATIVE_COMMAND_EXIT=0

COMMAND pg_config --configure
 '--build=aarch64-linux-gnu' '--prefix=/usr' '--includedir=${prefix}/include' '--mandir=${prefix}/share/man' '--infodir=${prefix}/share/info' '--sysconfdir=/etc' '--localstatedir=/var' '--disable-option-checking' '--disable-silent-rules' '--libdir=${prefix}/lib/aarch64-linux-gnu' '--runstatedir=/run' '--disable-maintainer-mode' '--disable-dependency-tracking' '--with-tcl' '--with-perl' '--with-python' '--with-pam' '--with-openssl' '--with-libxml' '--with-libxslt' '--mandir=/usr/share/postgresql/18/man' '--docdir=/usr/share/doc/postgresql-doc-18' '--sysconfdir=/etc/postgresql-common' '--datarootdir=/usr/share/' '--datadir=/usr/share/postgresql/18' '--bindir=/usr/lib/postgresql/18/bin' '--libdir=/usr/lib/aarch64-linux-gnu/' '--libexecdir=/usr/lib/postgresql/' '--includedir=/usr/include/postgresql/' '--with-extra-version= (Debian 18.6-1.pgdg12+2)' '--enable-nls' '--enable-thread-safety' '--enable-debug' '--disable-rpath' '--with-uuid=e2fs' '--with-gnu-ld' '--with-gssapi' '--with-ldap' '--with-pgport=5432' '--with-system-tzdata=/usr/share/zoneinfo' 'AWK=mawk' 'MKDIR_P=/bin/mkdir -p' 'PROVE=/usr/bin/prove' 'PYTHON=/usr/bin/python3' 'TAR=/bin/tar' 'XSLTPROC=xsltproc --nonet' 'CFLAGS=-g -O2 -fstack-protector-strong -Wformat -Werror=format-security' 'LDFLAGS=-Wl,-z,relro -Wl,-z,now' '--enable-tap-tests' '--with-icu' '--with-llvm' 'LLVM_CONFIG=/usr/bin/llvm-config-19' 'CLANG=/usr/bin/clang-19' '--with-lz4' '--with-zstd' '--with-libcurl' '--with-libnuma' 'LIBNUMA_CFLAGS= ' 'LIBNUMA_LIBS=-lnuma' '--with-liburing' '--with-systemd' '--with-selinux' '--enable-dtrace' 'build_alias=aarch64-linux-gnu' 'CPPFLAGS=-Wdate-time -D_FORTIFY_SOURCE=2' 'CXXFLAGS=-g -O2 -fstack-protector-strong -Wformat -Werror=format-security'
NATIVE_COMMAND_EXIT=0

COMMAND pg_config --pkglibdir
/usr/lib/postgresql/18/lib
NATIVE_COMMAND_EXIT=0
PLPYTHON_LIBRARY=ABSENT /usr/lib/postgresql/18/lib/plpython3.so

COMMAND pg_config --sharedir
/usr/share/postgresql/18
NATIVE_COMMAND_EXIT=0
PLPYTHON_CONTROL=ABSENT /usr/share/postgresql/18/extension/plpython3u.control
PYTHON3_COMMAND=ABSENT
PYTHON314_COMMAND=ABSENT
```

Native stderr was empty (0bytes). Both Python command-name predicates were absent in the image PATH; this is not an image-wide interpreter survey. The build declares --with-python/PYTHON=/usr/bin/python3, which cannot substitute for the observed absent runtime files/commands.

### Probe 2

```json
[
  "/usr/local/bin/docker",
  "--host",
  "unix:///var/run/docker.sock",
  "run",
  "--name",
  "ret1-u4-postgres-alpine-components-20261003",
  "--rm",
  "--pull=never",
  "--network=none",
  "--read-only",
  "--log-driver=none",
  "--cap-drop=ALL",
  "--security-opt=no-new-privileges",
  "--user=65534:65534",
  "--entrypoint",
  "/bin/sh",
  "sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2",
  "-c",
  "observe() {\n  printf '\\nCOMMAND'; printf ' %s' \"$@\"; printf '\\n'\n  \"$@\"\n  status=$?\n  printf 'NATIVE_COMMAND_EXIT=%s\\n' \"$status\"\n}\nobserve postgres --version\nobserve pg_config --version\nobserve pg_config --configure\nprintf '\\nCOMMAND pg_config --pkglibdir\\n'\nlibdir=$(pg_config --pkglibdir)\nstatus=$?\nprintf '%s\\nNATIVE_COMMAND_EXIT=%s\\n' \"$libdir\" \"$status\"\nif [ \"$status\" = 0 ]; then\n  case \"$libdir\" in\n    /*) library=\"$libdir/plpython3.so\"\n        if [ -f \"$library\" ]; then\n          printf 'PLPYTHON_LIBRARY=PRESENT %s\\n' \"$library\"\n          if command -v sha256sum >/dev/null 2>&1; then observe sha256sum \"$library\"; elif command -v shasum >/dev/null 2>&1; then observe shasum -a 256 \"$library\"; else printf 'HASH_UTILITY=ABSENT\\n'; fi\n          if command -v ldd >/dev/null 2>&1; then observe ldd \"$library\"; else printf 'LDD=ABSENT\\n'; fi\n        else printf 'PLPYTHON_LIBRARY=ABSENT %s\\n' \"$library\"; fi ;;\n    *) printf 'LIBRARY_PATH=UNUSABLE\\n' ;;\n  esac\nfi\nprintf '\\nCOMMAND pg_config --sharedir\\n'\nsharedir=$(pg_config --sharedir)\nstatus=$?\nprintf '%s\\nNATIVE_COMMAND_EXIT=%s\\n' \"$sharedir\" \"$status\"\nif [ \"$status\" = 0 ]; then\n  case \"$sharedir\" in\n    /*) control=\"$sharedir/extension/plpython3u.control\"\n        if [ -f \"$control\" ]; then\n          printf 'PLPYTHON_CONTROL=PRESENT %s\\n' \"$control\"\n          if command -v sha256sum >/dev/null 2>&1; then observe sha256sum \"$control\"; elif command -v shasum >/dev/null 2>&1; then observe shasum -a 256 \"$control\"; else printf 'HASH_UTILITY=ABSENT\\n'; fi\n        else printf 'PLPYTHON_CONTROL=ABSENT %s\\n' \"$control\"; fi ;;\n    *) printf 'SHARE_PATH=UNUSABLE\\n' ;;\n  esac\nfi\nif command -v python3 >/dev/null 2>&1; then observe python3 --version; else printf 'PYTHON3_COMMAND=ABSENT\\n'; fi\nif command -v python3.14 >/dev/null 2>&1; then observe python3.14 --version; else printf 'PYTHON314_COMMAND=ABSENT\\n'; fi\n"
]
```

Native Docker exit **0**; elapsed **0.21932237490545958seconds**. Command returned through the requested `--rm` path. No extra container inventory or independent deletion verification was run. No collision/refusal occurred.

The complete public-image component stdout is retained below; each NATIVE_COMMAND_EXIT is the real command status, distinct from the shell/Docker exit.

```text

COMMAND postgres --version
postgres (PostgreSQL) 18.6
NATIVE_COMMAND_EXIT=0

COMMAND pg_config --version
PostgreSQL 18.6
NATIVE_COMMAND_EXIT=0

COMMAND pg_config --configure
 '--enable-option-checking=fatal' '--build=aarch64-linux-musl' '--enable-integer-datetimes' '--enable-tap-tests' '--disable-rpath' '--with-uuid=e2fs' '--with-pgport=5432' '--with-system-tzdata=/usr/share/zoneinfo' '--prefix=/usr/local' '--with-includes=/usr/local/include' '--with-libraries=/usr/local/lib' '--with-gssapi' '--with-icu' '--with-ldap' '--with-libcurl' '--with-liburing' '--with-libxml' '--with-libxslt' '--with-llvm' '--with-lz4' '--with-openssl' '--with-perl' '--with-python' '--with-tcl' '--with-zstd' 'build_alias=aarch64-linux-musl' 'LLVM_CONFIG=/usr/lib/llvm21/bin/llvm-config' 'CLANG=clang-21'
NATIVE_COMMAND_EXIT=0

COMMAND pg_config --pkglibdir
/usr/local/lib/postgresql
NATIVE_COMMAND_EXIT=0
PLPYTHON_LIBRARY=PRESENT /usr/local/lib/postgresql/plpython3.so

COMMAND sha256sum /usr/local/lib/postgresql/plpython3.so
57f2a76146f5591335cb13acf2e350c86d2e7028ac415d866e17f97b7f06f3c1  /usr/local/lib/postgresql/plpython3.so
NATIVE_COMMAND_EXIT=0

COMMAND ldd /usr/local/lib/postgresql/plpython3.so
	/lib/ld-musl-aarch64.so.1 (0xffffa9210000)
	libc.musl-aarch64.so.1 => /lib/ld-musl-aarch64.so.1 (0xffffa9210000)
NATIVE_COMMAND_EXIT=127

COMMAND pg_config --sharedir
/usr/local/share/postgresql
NATIVE_COMMAND_EXIT=0
PLPYTHON_CONTROL=PRESENT /usr/local/share/postgresql/extension/plpython3u.control

COMMAND sha256sum /usr/local/share/postgresql/extension/plpython3u.control
efdfc8503fb9e88e0ecf3c8352ea2fd187ef698e10d67f152b37c7855b9a6114  /usr/local/share/postgresql/extension/plpython3u.control
NATIVE_COMMAND_EXIT=0
PYTHON3_COMMAND=ABSENT
PYTHON314_COMMAND=ABSENT
```

Native stderr19930bytes contains216lines: the missing-library diagnostic below plus215 symbol-not-found lines. The native ldd command exited127; the observer continued to remaining metadata and the shell/Docker exited0. Outer success does not mean linker or backend success.

```text
Error loading shared library libpython3.14.so.1.0: No such file or directory (needed by /usr/local/lib/postgresql/plpython3.so)
```

The observed ldd linkage lines name /lib/ld-musl-aarch64.so.1 and libc.musl-aarch64.so.1. A standalone PLPython DSO also refers to PostgreSQL symbols supplied only by a PostgreSQL host; its215 unresolved-symbol diagnostics are not215 independent server defects. The specifically missing libpython dependency prevents a positive linkage qualification. Neither Python executable name is present in PATH; no alternate interpreter/library directory was searched.

## Exact component conclusions

| Image | PostgreSQL version | PLPython artifact result | Embedded-Python result |
|---|---|---|---|
| sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a |18.6, Debian18.6-1.pgdg12+2 |plpython3.so and plpython3u.control absent at reported directories |python3/python3.14 command names absent; embedded runtime unqualified |
| sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2 |18.6 |both files present and sha256sum succeeded; library57f2a76146f5591335cb13acf2e350c86d2e7028ac415d866e17f97b7f06f3c1, control efdfc8503fb9e88e0ecf3c8352ea2fd187ef698e10d67f152b37c7855b9a6114 |ldd cannot resolve libpython3.14.so.1.0; executable names absent; actual CPython patch/build/stdlib unqualified |

The exact fixed-image facts update the prior UNKNOWN component inventory. They do not establish extension initialization, server behavior, owner/ACL/import legality, no-echo/JSONB/canonical behavior or compatibility with the producer interpreter/driver. Both metadata processes completed; no DB server, SQL, product source, fixture/test, held consumer, install, provider, paid run, deployment or Git action occurred. No automatic approval guard refusal or native Docker permission error occurred in these two authorized escalated probes.

## Complete local receipt custody

Raw native streams and exact argv remain only in the newly owned local probe home; they are not the held raw37 files or an alternate archive. The ordinary record contains only the allowed component metadata and narrow diagnostic above. No local account path was found in the delivered component streams. Exact receipt identities:

- Probe1 stdout: 2325bytes, SHA256e07d4b2c49f2f669655d39eed2db976591793f6f770cb88c728c77fdc9ff8aed.
- Probe1 stderr: 0bytes, SHA256e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855.
- Probe2 stdout: 1761bytes, SHA256ee277cda23c01238fb0f8d4ffc7c3e984dd24c99bc77345bee66c3f2396f69b5.
- Probe2 stderr: 19930bytes, SHA25688f0b38c187f9c596bd4dcbc97a5e889c039ac80793fd21fbed7608b490ed6c8.
- Local probe.sh: 1880bytes, SHA256ce42acf1a549f3cf2aca9e5608b4662127f14d49f081adfc23ad43cfdaf6a7e2.
- Local RECEIPTS.json: 5576bytes, SHA256e80f8d1a3e7d3a2a316760b6a386dec33d1c554ab1823a531f8588395892500c.

## Minimum remaining backend work

A separately authorized backend construction must supply an immutable, complete PostgreSQL18/PLPython/actual CPython3.14 library+stdlib artifact pairing (or a separately admitted equivalent already-present artifact). These observed images cannot be selected as ready. If using Alpine's partial artifact, supplying only a command named python3.14 is insufficient: the actual linked libpython, handler/control/library compatibility and immutable Python json/encoder/decoder closure must be bound. If using pgvector's image, missing PLPython components must also be supplied in that new qualified artifact. Nothing was installed, downloaded, rebuilt or selected here.

Then the accepted finite backend qualification remains owed: actual producer/embedded interpreter/driver pairing, private functions/install/roles/RLS/effective inherited/default ACLs, canonical/JSONB/no-echo/SQLSTATE/transaction and erasure/recovery controls, followed by independently qualified witness execution. No weaker formatter or different policy is proposed; no extra broad inventory is needed to interpret these two observations. B/root review this evidence, not F's own product acceptance. Q39-Q41 and every source/runtime/raw37 hold survive. STOP after this report.
