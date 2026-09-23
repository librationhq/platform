#!/usr/bin/env python3
"""Re-seat VISION_SHA256 and CONTRACT_SHA256 from the FINAL bytes, and append the post-act
digests to D-078 (the append-only circularity ledger). Run AFTER every edit is final and
BEFORE committing. Idempotent: running it twice appends nothing new if nothing changed."""
from __future__ import annotations
import hashlib, pathlib, re, sys, datetime
ROOT = pathlib.Path.cwd()
def sha(p): return hashlib.sha256((ROOT / p).read_bytes()).hexdigest()
def die(m): print("REFUSED:", m); sys.exit(2)

pins = ROOT / "evals/check_pins.py"
t = pins.read_text(encoding="utf-8")
vis, con = sha("1_Vision.md"), sha("CAMPAIGN_CONTRACT.md")
old_vis = re.search(r'^VISION_SHA256 = "([0-9a-f]{64})"$', t, re.M)
old_con = re.search(r'^CONTRACT_SHA256 = "([0-9a-f]{64})"$', t, re.M)
if not (old_vis and old_con): die("pin constants not found where expected in evals/check_pins.py")
if old_vis.group(1) == vis and old_con.group(1) == con:
    print("pins already equal the final bytes; nothing to do"); sys.exit(0)
t = t.replace(old_vis.group(0), f'VISION_SHA256 = "{vis}"').replace(old_con.group(0), f'CONTRACT_SHA256 = "{con}"')
pins.write_text(t, encoding="utf-8")
sp = ROOT / "tools/session.py"
s = sp.read_text(encoding="utf-8")
m = re.search(r'^VISION_SHA_PREFIX = "([0-9a-f]{16})"$', s, re.M)
if not m: die("VISION_SHA_PREFIX not found in tools/session.py")
sp.write_text(s.replace(m.group(0), f'VISION_SHA_PREFIX = "{vis[:16]}"'), encoding="utf-8")
post_pins = sha("evals/check_pins.py")
today = datetime.date.today().isoformat()
block = f"""
**APPENDED {today} — the 2026-09-24 enactment's post-act pins (the same circularity
ledger, third entry).** The founder's own commit of {today} enacts Amendment 2 of the
contract (the software buildout sequence, answer 30 of 2026-09-14, ruling 66 of
2026-09-24) and the fourth amendment of the covenant (the co-keeper's seat, answer 36,
ruling 87). The lines above stand unedited; these are the new values:
- `CAMPAIGN_CONTRACT.md` (amended — Amendment 2): sha256 `{con}` (prior: `{old_con.group(1)[:8]}…`, v1.21 above) — pinned as CONTRACT_SHA256.
- `1_Vision.md` (amended — the fourth amendment): sha256 `{vis}` (prior: `{old_vis.group(1)[:8]}…`) — pinned as VISION_SHA256.
- `evals/check_pins.py` (the enforcement root, post-act): sha256 `{post_pins}`.
"""
dec = ROOT / "DECISIONS.md"
d = dec.read_text(encoding="utf-8")
if "the 2026-09-24 enactment's post-act pins" in d: die("DECISIONS.md already carries this enactment's post-act block; edit it by hand if the pins changed again")
i = d.find("\n---\n\n## D-079 ")
if i < 0: i = d.find("\n## D-079 ")
if i < 0: die("could not find the D-079 heading to append before")
dec.write_text(d[:i] + block + d[i:], encoding="utf-8")
print("re-seated VISION_SHA256 and CONTRACT_SHA256 (evals/check_pins.py) and VISION_SHA_PREFIX (tools/session.py); appended the post-act block inside D-078 in DECISIONS.md")
print("VISION_SHA256  ", vis); print("CONTRACT_SHA256", con); print("check_pins.py  ", post_pins)
