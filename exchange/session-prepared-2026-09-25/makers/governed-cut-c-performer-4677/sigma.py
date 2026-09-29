*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

"""Maker 4677 scratch: apply one named σ hunk to WT's handoff.py (exact, unique replacement)."""
import sys
from pathlib import Path

P = Path("~/Work/.libration-platform-worktrees/gh-cut-c-performer-4677/packages/spine/triage/handoff.py")
SIGMAS = {
    # A9 / C-W29: drop pass 4's phase filter.
    "w29": ("    \" AND h.phase IN ('queued','awaiting_human')\"\n", ""),
    # C-W13 (iv): drop the psycopg isolation_level check.
    "w13": ("    if conn.isolation_level not in (None, psycopg.IsolationLevel.READ_COMMITTED):\n"
            "        _fail(\"connection_contract\", \"This act requires READ COMMITTED.\")\n", ""),
    # C-W10: drop ON CONFLICT … DO NOTHING from discovery.
    "w10": ("\" ON CONFLICT (tenant_id,card_id) DO NOTHING RETURNING episode_id\"",
            "\" RETURNING episode_id\""),
}
old, new = SIGMAS[sys.argv[1]]
text = P.read_text()
assert text.count(old) == 1, (sys.argv[1], text.count(old))
P.write_text(text.replace(old, new))
print("applied", sys.argv[1])
