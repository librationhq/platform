# Private carried record — root6210

Original: /Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6210/CLAIM-PATH-TRACE-PRECISION.md
Bytes: 1201
SHA256: c3e373d93eb2a94d05fa6a799c91d55bb1e2851ce2dfcd5ac196ab9ebbb47179
Carried verbatim; header only. Source evidence, no execution or acceptance grant.

# Exact persistent-replacement timing clarification for6217

Root6210 adopts the independently reported precise static trace: substitute the canonical CLAIM pathname after the final held-descriptor fstat in borrowed_claim (6207 line198) and before the final fixed(claim)/parent checks (205–207), for example during same-buffer parsing/receipt validation. This preserves the already measured descriptor metadata even if rename changes ctime. The different regular file persists before the final pathname checks; no ABA or mutation after the final guard is required. The subsequent malformed-DATA failure retention at main308 rechecks original A bytes while a differing regular B remains current, so the missing current-path identity comparison can permit STOP.

Use this precise seam in the causal control, alongside the coherent unchanged positive and other custody controls. This clarifies CLAIM-PATH-CUSTODY-AMENDMENT.md rather than adding a fourth source leaf, a new authority, an execution claim or a clock reset. The initial before-read pathname-to-descriptor join and the final after-read/pathname join both remain required. Root supports the source finding; no runtime reproduction occurred.
