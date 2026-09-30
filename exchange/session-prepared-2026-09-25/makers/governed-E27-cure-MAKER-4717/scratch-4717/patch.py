"""MAKER 4717 — the E-27 cure's hunks and their sabotages, as exact text edits.

Usage: python3 patch.py <tree> <name> [<name> ...]
  cure            apply the six hunks to the base (commit 2's content)
  rev_<h>         on the cured tree, restore hunk <h> (a, a+, a++, c, d, b) to the base text
  sigma_W3        on the cured tree, hunk (c)'s pair placed before eh_current_epoch
  sigma_W3r       on the cured tree, only hunk (c)'s re-read placed before eh_current_epoch (extra)
  sigma_W3b       on the cured tree, hunk (c)'s tenant-row lock deleted (its re-read kept)
  sigma_W5        on the cured tree, hunk (b)'s `_rows` line deleted
Every edit must match exactly once, or nothing is written.
"""
import sys
from pathlib import Path

M = 'db/migrations/0127_governed_emergency_handoff.sql'
H = 'packages/spine/triage/handoff.py'

A_E = (" e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=NEW.episode_id);"
       "initial:=e;\n")
A_NEXT = " IF TG_OP='INSERT' AND moment<e.last_observed_at THEN PERFORM spine.eh_refuse('eh_clock_uncertain'); END IF;\n"
A_ADD = (" -- E-27 (PR-142 (3)): the clock is read again under the card and episode locks; a\n"
         " -- reading taken before a lock wait is older than what the lock's holder committed.\n"
         " moment:=clock_timestamp();\n")

AP_E = (" e:=(SELECT x FROM spine.emergency_handoffs x WHERE x.tenant_id=NEW.tenant_id AND x.episode_id=a.episode_id);"
        "initial:=e;\n")
AP_NEXT = " IF TG_OP='INSERT' THEN\n"
AP_ADD = (" -- E-27: read again under the card and episode locks (as in eh_attempt_guard).\n"
          " moment:=clock_timestamp();\n")

APP_BASE = "  epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);PERFORM spine.eh_budget(NEW.tenant_id,moment);\n"
APP_CURE = ("  epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);\n"
            "  -- E-27 B1 (PR-150): the campus's tenant row is locked, then the clock read again, so the\n"
            "  -- budget counts its window and the lease is stamped from a reading taken after every wait.\n"
            "  PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;moment:=clock_timestamp();\n"
            "  PERFORM spine.eh_budget(NEW.tenant_id,moment);\n")

C_O = " o:=(SELECT x FROM spine.emergency_handoff_outbox x WHERE x.tenant_id=NEW.tenant_id AND x.attempt_id=NEW.attempt_id);\n"
C_COMMENT = (" -- E-27 (PR-150 A1): the tenant row the budget locks is locked first, then the clock is read\n"
             " -- again, after the epoch's card, head and episode locks and the outbox lock.\n")
C_LOCK = " PERFORM 1 FROM spine.tenants WHERE tenant_id=NEW.tenant_id FOR UPDATE;\n"
C_READ = " moment:=clock_timestamp();\n"
C_EPOCH = " epoch:=spine.eh_current_epoch(NEW.tenant_id,a.episode_id);\n"
C_NEXT = " IF o.state IS DISTINCT FROM 'claimed' OR o.lease_expires_at<=moment"

D_HEAD = "  PERFORM 1 FROM spine.emergency_handoff_heads WHERE tenant_id=NEW.tenant_id FOR UPDATE;\n"
D_NEXT = "  src:=spine.eh_predecessor(NEW.tenant_id,NEW.card_id);\n"
D_ADD = ("  -- E-27: a discovery that waited on the card or the head is stamped after the wait.\n"
         "  moment:=clock_timestamp();\n")

B_PRE = "        _pre(cur, tenant_id)\n"
B_UPD = '        cur.execute("UPDATE spine.emergency_handoff_attempts SET uncertainty_cause=%s"\n'
B_READ = ("        # E-27: the siblings' order — ROWS(ep), the card before the attempt row, never after;\n"
          "        # an attempt's episode never changes (eh_attempt_immutable), so it is read unlocked.\n"
          '        ep = cur.execute("SELECT episode_id FROM spine.emergency_handoff_attempts WHERE tenant_id=%s"\n'
          '                         " AND attempt_id=%s", (tenant_id, attempt_id)).fetchone()[0]\n')
B_ROWS = "        _rows(cur, tenant_id, ep)\n"

HUNKS = {  # name: (file, base text, cured text)
    'a': (M, A_E + A_NEXT, A_E + A_ADD + A_NEXT),
    'a+': (M, AP_E + AP_NEXT, AP_E + AP_ADD + AP_NEXT),
    'a++': (M, APP_BASE, APP_CURE),
    'c': (M, C_O + C_NEXT, C_O + C_COMMENT + C_LOCK + C_READ + C_NEXT),
    'd': (M, D_HEAD + D_NEXT, D_HEAD + D_ADD + D_NEXT),
    'b': (H, B_PRE + B_UPD, B_PRE + B_READ + B_ROWS + B_UPD),
}
EDITS = {
    'cure': [HUNKS[h] for h in ('d', 'a', 'a++', 'a+', 'c', 'b')],
    'sigma_W3': [(M, C_EPOCH + " PERFORM 1 FROM spine.emergency_handoff_outbox WHERE", C_COMMENT + C_LOCK + C_READ + C_EPOCH
                  + " PERFORM 1 FROM spine.emergency_handoff_outbox WHERE"),
                 (M, C_O + C_COMMENT + C_LOCK + C_READ + C_NEXT, C_O + C_NEXT)],
    'sigma_W3r': [(M, C_EPOCH + " PERFORM 1 FROM spine.emergency_handoff_outbox WHERE", C_READ + C_EPOCH
                   + " PERFORM 1 FROM spine.emergency_handoff_outbox WHERE"),
                  (M, C_LOCK + C_READ + C_NEXT, C_LOCK + C_NEXT)],
    'sigma_W3b': [(M, C_COMMENT + C_LOCK + C_READ + C_NEXT, C_COMMENT + C_READ + C_NEXT)],
    'sigma_W5': [(H, B_READ + B_ROWS + B_UPD, B_READ + B_UPD)],
}
for h, (f, base, cured) in HUNKS.items():
    EDITS['rev_' + h] = [(f, cured, base)]


def main(tree, names):
    root = Path(tree)
    texts = {}
    for name in names:
        for f, old, new in EDITS[name]:
            s = texts.get(f) or (root / f).read_text()
            n = s.count(old)
            if n != 1:
                sys.exit(f'{name}: {f}: expected 1 match, found {n}; nothing written')
            texts[f] = s.replace(old, new)
    for f, s in texts.items():
        (root / f).write_text(s)
    print('applied', ' '.join(names), 'to', ' '.join(sorted(texts)))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
