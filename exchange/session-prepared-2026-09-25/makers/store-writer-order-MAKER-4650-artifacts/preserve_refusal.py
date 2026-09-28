*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
p=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/packages/spine/notify/compose.py')
s=p.read_text();a='''        if (locked.card_id, locked.audience_idx, locked.harm_correction,
                locked.state, locked.approval_id) != (
                card_id, audience_idx, harm_correction, state, prior_approval_id):
            raise ValueError(f"notice {notice_id!r} changed under this approval")''';b='''        if (locked.card_id, locked.audience_idx, locked.harm_correction) != (
                card_id, audience_idx, harm_correction):
            raise ValueError(f"notice {notice_id!r} changed identity under this approval")
        if locked.state != state:
            # Preserve the existing ceremony-race refusal at this earlier
            # locked check; no approval has been inserted yet.
            raise ValueError(f"notice {notice_id!r} moved out of draft while this "
                             "approval was being recorded")
        if locked.approval_id != prior_approval_id:
            raise ValueError(f"notice {notice_id!r} changed approval under this ceremony")''';assert a in s;s=s.replace(a,b,1).replace('# PR-38 corrects that historical notice-first order: every writer','# PR-38 corrects that historical notice-first order: these writers');p.write_text(s)
