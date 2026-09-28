*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
p=W/'packages/spine/tests/test_stranger.py';s=p.read_text();old='''                    if pinned:
                        argv += ['--head', '1:' + '00'*32]
                    if mode == 'ESS-emulation':
                        argv += ['--openssl', str(shim), '--explain']
''';new='''                    if mode == 'ESS-emulation':
                        argv += ['--openssl', str(shim), '--explain']
                    if pinned:
                        argv += ['--head', '1:' + '00'*32]
''';assert old in s;s=s.replace(old,new);p.write_text(s)
p=W/'packages/spine/tests/stranger_capture.py';s=p.read_text();old='''        additional = 0
        for key, original in self.responses.items():''';new='''        self.store.audit()
        if digest(self.verifier.read_bytes()) != self.verifier_sha:
            raise Refused('verifier changed before additional verification')
        additional = 0
        for key, original in self.responses.items():''';assert old in s;s=s.replace(old,new)
# Every additional result links exact byte/trust/source identities, not just its head.
old="'original': original, 'mode': 'ordinary'})";new="'original': original, 'mode': 'ordinary',\n                             'input_path': argv[2], 'ca_path': argv[4]})";assert old in s;s=s.replace(old,new)
old="""                    _option(data['argv'], '--head') != original['head']):""";new="""                    data['argv'] != [provenance['toolchain']['executable'], provenance['verifier_path'],
                                     data['input_path'], '--ca', data['ca_path'], '--head', original['head']] or
                    not data['input_path'].endswith('/' + original['body']['$blob']) or
                    not data['ca_path'].endswith('/' + original['ca']['$blob'])):""";assert old in s;s=s.replace(old,new);p.write_text(s)
p=W/'tools/stranger.py';s=p.read_text();old="""    source = check_source()
    capture.audit_exports(events, read_blob, source)
""";new="""    source = check_source()
    provenance = [e['data'] for e in events if e['kind'] == 'provenance']
    if (len(provenance) != 1 or provenance[0]['verifier_sha256'] !=
            source['files']['verifier/verify_libration_export.py']):
        raise capture.Refused('child verifier is not the bound published source')
    capture.audit_exports(events, read_blob, source)
""";assert old in s;s=s.replace(old,new)
s=s.replace("except (OSError, ValueError, KeyError, capture.Refused) as exc:","except (OSError, ValueError, KeyError, TypeError, IndexError, capture.Refused) as exc:")
p.write_text(s)
p=W/'tools/stranger_sources.json';c=json.loads(p.read_text());c['files']={f:hashlib.sha256((W/f).read_bytes()).hexdigest() for f in c['files']};p.write_text(json.dumps(c,indent=2)+'\n')
