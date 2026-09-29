"""Door 4655 runner: chdir into a worktree root, then run `python -m unittest <args>`
exactly as it would run from that root. Prints the cwd and worker first."""
import os, sys, runpy
root = sys.argv[1]
os.chdir(root)  # raises before anything runs if the path is wrong
sys.path.insert(0, root)
print(f"cwd={os.getcwd()} SPINE_TEST_WORKER={os.environ.get('SPINE_TEST_WORKER')}", flush=True)
sys.argv = ["python -m unittest"] + sys.argv[2:]
runpy.run_module("unittest", run_name="__main__", alter_sys=True)
