# Run a module (or a .py path) exactly as if launched from the worktree root,
# without a shell `cd`: chdir fails loudly (FileNotFoundError) and nothing runs.
import os, runpy, sys
os.chdir(sys.argv[1])
print('cwd=' + os.getcwd(), file=sys.stderr, flush=True)
target, rest = sys.argv[2], sys.argv[3:]
if target.endswith('.py'):
    sys.argv = [target] + rest
    sys.path[0] = os.path.dirname(os.path.abspath(target))
    runpy.run_path(target, run_name='__main__')
else:
    sys.argv = [target] + rest
    sys.path[0] = os.getcwd()
    runpy.run_module(target, run_name='__main__', alter_sys=True)
