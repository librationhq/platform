*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# Door 4658 scratch: render the two movement-record messages at a given rev
# (joined, as a failure prints them) and compare old against new.
import ast
import subprocess
import sys

WT = "~/Work/.libration-platform-worktrees/gh-tenant-census-4657"
PATH = "packages/spine/tests/test_tenant_coherence.py"


def msgs(rev, gov_val, trig_n):
    src = subprocess.run(["git", "-C", WT, "show", f"{rev}:{PATH}"],
                         capture_output=True, text=True, check=True).stdout
    out = {}
    for node in ast.walk(ast.parse(src)):
        if (isinstance(node, ast.Call)
                and getattr(node.func, "attr", None) == "assertEqual"
                and len(node.args) == 3
                and isinstance(node.args[1], ast.Constant)
                and isinstance(node.args[1].value, int)):
            first = ast.unparse(node.args[0])
            if first in ("governed", "len(triggers)"):
                code = compile(ast.Expression(node.args[2]), "<m>", "eval")
                out[first] = (node.args[1].value, eval(
                    code, {"governed": gov_val, "triggers": [0] * trig_n,
                           "len": len}))
    return out


old = msgs("fa196756", 50, 440)
new = msgs("HEAD", 50, 440)
for k in ("governed", "len(triggers)"):
    (ov, om), (nv, nm) = old[k], new[k]
    head = om[:om.index("(") + 1]
    old_tail = om[om.index("(") + 1:]
    print(f"== {k}: pinned {ov} -> {nv}")
    print("   same head up to '(':", nm.startswith(head), repr(head))
    print("   old tail after '(' is a byte-exact suffix of new:",
          nm.endswith(old_tail))
    entry = nm[len(head):len(nm) - len(old_tail)]
    print("   NEW ENTRY (between '(' and the old tail):")
    print("   " + entry)
    print("   entry ends with 'Before: ':", entry.endswith("Before: "))
    print("   first 160 chars of full new message:", nm[:160])
