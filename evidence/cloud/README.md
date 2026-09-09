# `evidence/cloud/` — can the loop run off this laptop, and what would it need?

## What these files are

Four inventories, measured on 2026-09-08 on the founder's machine against the
repository at `3bf4f8a`, answering the founder's question of that day: *"I want
`platform` to be a full, complete, self-contained repository — such that an agent
working on it can run in the CLOUD and not on this laptop. Is this possible? Does
the current architecture already do it? Why, or why not?"* He asked for three
things to be kept apart, and each file keeps one apart:

| file | the question it answers | the frame every number carries |
|---|---|---|
| `RUN-inventory.md` | what a cloud agent needs to **run** the loop — every dependency, where it comes from today, and what a container must supply | the measuring machine's Docker daemon, image, ports and versions, stated at the top so no figure floats |
| `KNOW-inventory.md` | what it needs to **know** the state — which files carry the campaign's state, and whether a cold clone can orient | driven against a clone at a path the state file does not name |
| `ALLOWED-inventory.md` | what it needs to be **allowed** to act — the laws, the sealed set, ruling 5, and what a delegated or unattended session may and may not do | read from the canon at that sha, cited by name |
| `VAULT-inventory.md` | the vault, the sealed set, the secrets and the never-open material: what travels, what must not, and what is permanently a founder's act | names only; nothing hold-close reproduced |

They were written to the campaign's working directory outside version control
and landed here with phase 3 of the founder's 2026-09-08 order, under ruling 3
(*"all of it lands"*). `exchange/VAULT_TIERS_2026-09-09.md` is the ruling built
on them.

## How to read one

Every figure is followed by the command that produced it. Re-run the command
rather than believe the figure: the machine, the sha and the date are stated in
each file's opening section, and a number measured then is a claim now. Where a
file says COULD NOT VERIFY, nothing was verified — absent from the documentation
is not proven absent, and the files say so in those words.

## What a reader may conclude — and may not

- **May:** the executable loop is vault-independent (no code path reads
  `~/Work/Libration Docs`); the full gate needs zero secrets; an agent's real
  infrastructure need is a Docker daemon; what a cloud agent permanently lacks is
  every founder act and ceremony, and no build step.
- **May not:** that the tension named in `VAULT-inventory.md` §8 is resolved —
  it is named, not resolved, and the resolution was the founder's (recorded in
  `exchange/VAULT_TIERS_2026-09-09.md`). Nor that these measurements hold at a
  later sha without re-running them.

## Provenance

All four were typed by the coordinating hand from its own measurements — the
commands are in the files — not by a door. No door has audited them as a set;
the records door on the landing that carried them checked them for credentials
and person-data (none: the only addresses anywhere in `evidence/cloud/` would be
fictional-register ones, and there are none), not for the truth of every figure.
Eleven occurrences of the measuring machine's home path appear across the four,
disclosed as the frame each measurement was taken in.
