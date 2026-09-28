*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import subprocess,types,sys,unittest
r='~/.codex/worktrees/records-part14/Libration AI Platform';p='packages/spine/tests/test_console_panel_sentences.py'
b=subprocess.check_output(['git','-C',r,'show','ae19132e9342c684167a677b56b9b5387204d11e:'+p])
m=types.ModuleType('exact_ae19132_guard');m.__file__=r+'/'+p;sys.modules[m.__name__]=m
exec(compile(b,'git:ae19132:'+p,'exec'),m.__dict__)
result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(m))
raise SystemExit(0 if result.wasSuccessful() else 1)
