# One native-library probe — actual execution handback

F execution maker; D is different evidence checker and root accountable. Requested GPT-6.1 Sol High; no served-model telemetry. T2 reversible fictional isolated infrastructure. Exactly one frozen probe invocation completed, with no retry or repair. This is native-library evidence, not F’s acceptance of its own instrument/backend/product.

## Actual outcome

Outer native exit0. UTC start2026-10-03T10:48:42.990344+00:00; end2026-10-03T10:48:46.275711+00:00; monotonic duration3.2850028339307755seconds. All nine actual Docker commands exited0 with complete streams and SAVED capture outcomes; no timeout, spawn, capture or cleanup failure. RESULT records probe_native_pass=true, complete_pass=true, failures=[], custody=REMOVED, product_or_fixture_acceptance=false. Those are the instrument’s fields, independently reviewable below; they do not approve broader behavior.

Native initdb, server startup, SQL, shutdown, server-log capture and primary shell status each returned0. Native exit inspection showed `0 false`; exact full-ID removal returned0 and final exact anchored name listing was empty. Root’s prior actual complete Config.Volumes={"/var/lib/postgresql":{}} observation binds the inherited volume set; the probe’s explicit tmpfs covers it. No named or anonymous data volume was requested. No extra resource/global inventory is claimed.

Warnings were retained, not converted to empty stderr:

- Outer231-byte stderr contains `probe.py:139: SyntaxWarning: 'return' in a 'finally' block` and the `return 2` source line. Outer exit remained0; no capture-failure branch was taken or repaired.
- Attached stderr contains `sh: locale: not found` and `WARNING: no usable system locales were found`. Actual init used localeC and completed0. This does not establish support for other locales.
- The malformed UUID notice is expected evidence, below. Server log also records the logical replication launcher’s exit1 during deliberate fast shutdown; pg_ctl shutdown and the server/container exited0. No unrelated worker failure is silently erased.

## Exact dispatch/source/launch binding

Complete dispatch6042/69d87a40b4c5c96a3fa075335c9b6c922d309ea605198866cbc08973dd87cd27 and D’s complete9835/20186d826ed5eff6db31e874e1ad1c61c24e8e35de861dba85573061b6470908 source door were read. Root separately satisfied its A1 volume condition; no source change followed.

Frozen source home is P/source/ret1-u4-native-probe-2026-10-03/, preserved at d8495017ff54364507104094dbd800d2d2bed9c8. Before firing, all four actual regular nonsymlink files matched:

| File | Bytes | SHA256 |
|---|---:|---|
| probe.py | 9920 | f4634fb02721c1ea72c52d2decaed840c2ffe9abaa7e93c39ff824898223700a |
| probe.sql | 5035 | 2373d7e0f06fa86506a55110f6397853ef1dc08da4826329fb89cb2c88285b1d |
| README.md | 4309 | 29b7310146eaf6962ab33eddfaec6390cc0bd9f6b99864c80a4f7088d31c69a0 |
| MANIFEST.json | 1271 | 926a3bac7e41dc9bc17e6ecd0eabd13fee19301a888efff83a9ccdb28f87b121 |

Embedded shell1804/fc71e12d78bae795248cdb00ae7b25855477047eb9555641a28189c942231ba8. Existing image remained sha256:be00fbbf7442f37197c6ae60ac62ba55782987850b884fc4190c2af98be030bd; native inspection returned arm64/linux/70:70 and entrypoint[/usr/local/bin/postgres]. Image ID is not its config digest.

Actual outer argv is retained verbatim in local INVOCATION.json. Its prefix is `/usr/bin/env -i PATH=/usr/bin:/bin LANG=C LC_ALL=C /opt/homebrew/bin/python3 -I -S -B -c`; the literal final argument checks actual probe.py type/size/hash, retains those bytes and executes compile(the_same_bytes, exact_path, 'exec') with __file__=exact_path and __name__='__main__'. No path loader reopened Python after checking. Probe independently authenticated SQL and passed those same bytes to attached stdin. The outer capture used subprocess.run once with closed PATH/LANG/LC_ALL and retained its real exit/streams.

Every Docker argv begins the literal `/usr/local/bin/docker --config <task>/docker-config --host unix:///var/run/docker.sock`; child environment is exactly PATH=/usr/bin:/bin, LANG=C, LC_ALL=C, DOCKER_CONFIG=<that new config>. HOME/proxy/user-site/default client configuration is absent. `<task>` is the exact local capture home below, not a substituted runtime path. Command2’s verbatim argv contains the unchanged literal shell plus pull-never/network-none/read-only/cap-drop-all/no-new-privileges/user70:70/workdir/, explicit /bin/sh and three UID/GID70 tmpfs mounts at /var/lib/postgresql, /var/run/postgresql and /tmp. No bind mount or port publication was used.

PS114–116’s exact bounds were followed: ordinary Docker30seconds, attached process120, pg_ctl start20/stop15 inside it, failure-log15 and rm15. The failure-log branch was not reached. No bound changed, fallback/pull/install/build occurred, or additional process was armed.

## Native observed facts

PostgreSQL returned `PostgreSQL 18.6 on aarch64-unknown-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit`, server_version_num180006. listen_addresses was empty; unix_socket_directories=/var/run/postgresql. Server log shows only its Unix socket /var/run/postgresql/.s.PGSQL.5432, readiness and complete fast shutdown. Native ownership guards passed; embedded os.getuid/getgid returned70/70.

CREATE EXTENSION succeeded for pgcrypto1.4 and plpython3u1.0. Actual pgcrypto SHA256 of the fixed fictional input was `0ee42b53ab74885803527e3837f6c66b7e0ee5bb407e7956e32fa1e63e0d0f1e`.

Embedded Python returned `3.14.8 (main, Oct  1 2026, 11:52:26) [GCC 15.2.0]`, version_info[3,14,8,final,0], executable/usr/bin/python3, prefix/base_prefix/usr. Flags were no_site0, isolated0, safe_pathtrue, utf8_mode0, no_user_site1, dont_write_bytecode1. They are actual embedded-server values and do not inherit or claim the outer interpreter’s isolation. Actual sys.path: /usr/lib/python314.zip, /usr/lib/python3.14, /usr/lib/python3.14/lib-dynload, /usr/lib/python3.14/site-packages.

Actual loaded files, hashed within the same backend process that exercised imports:

| File | Bytes | SHA256 |
|---|---:|---|
| /usr/lib/python3.14/json/__init__.py | 14132 | 2dd10f1bf4c9ea5478e589216805e7f279d0e4bce134a19efa297404fb87407d |
| /usr/lib/python3.14/json/encoder.py | 16990 | d68a4d04d2cfd95897498307f29349058b42c3f48ea6aa6739714a09200a7d01 |
| /usr/lib/python3.14/json/decoder.py | 12877 | dc98d3e677612ea7311303f06a144cec6b91ebadc7ec037d1777501647578a07 |
| /usr/lib/python3.14/json/scanner.py | 2434 | 572958017eae8842eeddd0e3d18d3c56cc0a197348224915e1d87ce937841764 |
| /usr/lib/python3.14/uuid.py | 38315 | 83529261c33ec06057420d8142fa9f8d35a50232bc011ff33d9f442d056cbd9e |
| /usr/lib/libpython3.14.so.1.0 | 5353616 | 33f5ee89a4d4092360a48449aec62ac9974ffb054a21c1a35d703b7e2574bd11 |
| /usr/local/lib/postgresql/plpython3.so | 158040 | 57f2a76146f5591335cb13acf2e350c86d2e7028ac415d866e17f97b7f06f3c1 |
| /usr/local/lib/postgresql/pgcrypto.so | 165496 | 9f74bded10c3c35a0f7fe2c8b86f9660cad2ad1721316202d644e300d1f444a8 |

Each returned real_path equals its displayed path. uuid38315/83529261… equals the authenticated source pin. optional_uuid.present=false, identity=null: absence of optional _uuid coexists with successful real uuid import/parser; no missing-module installation is invented.

Canonical JSON was exactly `{"a":1,"b":[null,true,"é"],"n":1.0}`. Four fixed fictional inputs—canonical dashed, uppercase braced, compact32hex and urn—returned actual PostgreSQL uuid[]:

`{00000000-0000-4000-8000-000000000001,abcdefab-cdef-4abc-8def-abcdefabcdef,abcdefab-cdef-4abc-8def-abcdefabcdef,abcdefab-cdef-4abc-8def-abcdefabcdef}`.

The explicit typed-array equality assertion completed DO. The malformed fixed `not-a-uuid` case then emitted native SQLSTATE38000 and exact message `ValueError: badly formed hexadecimal UUID string`; preceding positive array controls and actual source call to uuid.UUID distinguish it from an unrelated caught exception. No getnode/uuid1/uuid6 or host-identity/network helper was called. These are minimal real JSON/UUID paths, not whole canonicalization or product behavior.

## Actual command and capture inventory

All timestamps below are UTC on2026-10-03. All rows have actual returncode0, outcomeEXITED, streams_complete=true, capture_outcomeSAVED, capture_failures=[]. Verbatim argv/intents/result/streams remain local. E below is the empty stream SHA256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

| Seq | Actual operation | UTC start → end | Duration seconds | Bound | stdout bytes/SHA | stderr bytes/SHA |
|---:|---|---|---:|---:|---|---|
| 00 | exact-name absence | 10:48:43.026367 → 10:48:44.940004 | 1.9133985000662506 | 30 | 0/E | 0/E |
| 01 | immutable image inspect | 10:48:44.941142 → 10:48:45.002777 | 0.06125700008124113 | 30 | 126/e41c8f0722d5944ad9cab3123ce9096d44507c978abc98d32b0168e8141dba57 | 0/E |
| 02 | exclusive container create | 10:48:45.003418 → 10:48:45.065838 | 0.06230012502055615 | 30 | 65/f1e900ca42d6d4dbcf65a9778a423e66806a0a18f174cacfca4f7a93d7658f6d | 0/E |
| 03 | ownership label check | 10:48:45.066936 → 10:48:45.095074 | 0.028000708087347448 | 30 | 37/da7e2af1ea0c1492a6ec32ec5f9d9467d387f27cedf1c47f1903d1eb82b33e5c | 0/E |
| 04 | attached init/start/SQL/shutdown | 10:48:45.095668 → 10:48:46.173176 | 1.0774561669677496 | 120 | 11353/6f91b8f006c55b0f886717cdf3894f1af70d11ba3d346ba2904ea44169d6a03a | 242/511477d10374efa421c0ce7a980ab9733eebe44a2fe3e678b0890994b398dd95 |
| 05 | native container exit inspect | 10:48:46.174621 → 10:48:46.196036 | 0.021262291935272515 | 30 | 8/cd0ac96c2b53f260477ac8bab8e1fc21ea0c3b31d0d956292faa6ab570bcdb62 | 0/E |
| 06 | fresh cleanup label check | 10:48:46.196755 → 10:48:46.217491 | 0.020625583012588322 | 30 | 37/da7e2af1ea0c1492a6ec32ec5f9d9467d387f27cedf1c47f1903d1eb82b33e5c | 0/E |
| 07 | owned full-ID removal | 10:48:46.218267 → 10:48:46.247685 | 0.029246625024825335 | 15 | 65/f1e900ca42d6d4dbcf65a9778a423e66806a0a18f174cacfca4f7a93d7658f6d | 0/E |
| 08 | exact-name post-removal absence | 10:48:46.248535 → 10:48:46.268963 | 0.020265874918550253 | 30 | 0/E | 0/E |

Each sequence has four retained files `<seq>.intent.json`, `.result.json`, `.stdout`, `.stderr`. All36 were read; complete record/stream SHA/byte joins match RESULT. Initial broad display was truncated; complete command2–4 receipts/streams were recovered in a bounded subsequent read, without re-execution or raw-file changes. The displayed psql table whitespace was compacted only for reading; retained raw bytes/hashes stayed exact.

| Seq | Intent bytes/SHA256 | Result bytes/SHA256 |
|---:|---|---|
| 00 | 858/3645bb89cc055cd693de92f87472ab38522f3cf01482c9268f45715f7666724c | 881/0f222d382054f9b335b37c58a3f4de918ac29da41d85b5ab7722a907027558e2 |
| 01 | 913/97dce53ce3d8a9fa21f068e0d3a83c765168a285882e4fd5261c9bdc9f20c7be | 945/7c2ec4f5c8205963a332e698466b936e47a5a6eb5e07378ee5246ecbf7765749 |
| 02 | 3409/d911e95e70ebc00df4e08cb8fc3983341657ab0937ae9bf79d27aa3086a66b82 | 3391/9d6030a4df2bea9082c20b5da0cd714713b85e9ff76bd4ca2713497cbea16c85 |
| 03 | 931/394bd23a4a8d05940ccab04b8c3a3ca9d408005fe8f775b394958b79efbef274 | 900/9fe19518a82ca1686e01a82f1177d9d60822f3002235a2e36428fc23135e8c2e |
| 04 | 851/7d88750014b94338b65f103309d3cde6a41d148cde1118867f53e501d4122830 | 825/3d0ff852fc0680b77097056f9201eca3127011a6360828ce3a6cec9c0f880270 |
| 05 | 913/ff00f1648960ceac0ac339fc525c1eac1a0f991c4ed76ec80353942b81b3aee6 | 881/5091de4fcabe33711c67ec96d772982b85fbbcd1abd7db5607e46e55a09b7868 |
| 06 | 931/e445f15dad4494f4a20d3009e6546f5b5ae99d8b7f16cfa3ab95e03bcc1d9b5b | 900/1e11299e50ed5f1a16885d4a06c2e7f3e0025f46acd34f58dda9c8f9ac78260d |
| 07 | 854/767614a618b0c12496ab19313b6fe082244a32529e9461311f229941e5e82612 | 825/dd1594aa5c6d3eae2d8c3e85689aa8ce6e2d6261255c4fe121a648c2b37cef2a |
| 08 | 921/206284c83f3b902b227e0fb59855a52ddb176105e96661c82714d409902af4b2 | 883/b9d353a1ba046819d71b44ca5bc14c404b0b9775b14faeec36996d2897dcf252 |

Local capture roots (not copied/archived into the record):
- `/private/tmp/libration-ret1-u4-native-probe-20261003/`:36 command artifacts plus RESULT.json12155/defa8b470daa0eaddb82927a8dd0d91ff36c60fe19e4dbe210fb46b109fa4eb0.
- `/private/tmp/libration-ret1-u4-native-probe-outer-20261003/`: four outer records below.

| Outer file | Bytes | SHA256 |
|---|---:|---|
| INVOCATION.json | 1217 | fbcdb40f50be41bf0c7bc201b0d574d158faa09f624996b8aa37fe03657e475f |
| RESULT.json | 405 | f1dec3dc9d082a5f5e00b3e64e9d70e86fbc1a1e3125f73ffd2337aca50249a9 |
| stdout | 0 | e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855 |
| stderr | 231 | e8e2f3b2f67e8e37d8487341da76ce307f43ea03bc069164defa3c82f15cbcdb |

The41 known evidence files are complete retained local artifacts. No client-state file content/inventory was read, hashed, copied or archived.

## Actual custody and cleanup

Initial exact anchored name lookup exited0 with empty stdout. Exclusive create returned full ID `2f6a26b805d6716a84e3b5b7b8dfa9e77f9593c8246f1aef520b8ead36b8f55f`; it was retained before fallible reporting. Both pre-start and fresh cleanup label checks returned the exact UUID7f5962a1-3b59-4a98-af1c-be7cd675aeba. Actual shell shutdown/log/primary status were all0; server log ends “database system is shut down”. Container inspect returned `0 false`. rm-f that exact ID exited0, and final anchored full-ID listing exited0 with empty stdout. Custody is REMOVED with no unresolved resource or cleanup failure in this actual run. This result proves the observed owned removal; it is not evidence that every unexercised failure/reconciliation path works.

## Scope and stop

No retry, source repair, image rebuild/pull/install, baseline128/legacy seed/R2 SQL/product Python/host driver/lifecycle/overflow witness, provider/paid/account/private/held/sealed/main/gate/CI/deploy or Q39–42 action occurred. No approval-guard refusal. The four-cure backend and full fixture remain frozen/unaccepted in their separate scopes. No native SCRAM host transport, actual five product-function grants/authority, tenant isolation, all canonicalization/error cases, performance floor, clone or landing is established. D/root independently judge the genuine native evidence next. STOP after this single ordinary handback.
