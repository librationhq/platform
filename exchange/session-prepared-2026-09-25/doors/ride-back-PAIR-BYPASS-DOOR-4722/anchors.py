"""Re-measure test_migrations' two anchors with its own strip_comments and
regexes, over the migration corpus of a given commit (read by git show)."""
import re, subprocess, sys
sys.path.insert(0, sys.argv[1])
from packages.spine.tests.test_migrations import strip_comments
WT = sys.argv[1]
for rev in sys.argv[2:]:
    names = subprocess.run(["git", "-C", WT, "ls-tree", "--name-only", rev,
                            "db/migrations/"], capture_output=True,
                           text=True).stdout.split()
    migs = sorted(n for n in names if re.match(r"db/migrations/[0-9].*\.sql$", n))
    per = {}
    tot_a = tot_r = 0
    for n in migs:
        s = strip_comments(subprocess.run(["git", "-C", WT, "show", f"{rev}:{n}"],
                           capture_output=True, text=True).stdout)
        a = len(re.findall(r"ENABLE\s+ALWAYS\s+TRIGGER", s, re.IGNORECASE))
        r = len(re.findall(r"ENABLE\s+ROW\s+LEVEL\s+SECURITY", s, re.IGNORECASE))
        tot_a += a; tot_r += r
        per[n] = (a, r)
    print(rev, "migrations", len(migs), "ALWAYS", tot_a, "RLS", tot_r,
          "last", migs[-1], per[migs[-1]])
