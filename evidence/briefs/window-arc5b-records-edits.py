# ARC 5b + THE RULINGS window — records edits over five files. Usage: python3 window-arc5b-records-edits.py <dir>
import sys, re
D = sys.argv[1]
RULE = "**Ruling (2026-09-02, the founder, final).**"
# ── 1. FORKS.md ──
q = f"{D}/FORKS.md"; f = open(q, encoding="utf-8").read()
i = f.find("## F-011 ·"); assert i > 0
head, sect = f[:i], f[i:]
n = sect.count("0070/0073"); assert n == 4, f"expected four 0070/0073 spans inside F-011, found {n}"; assert "0070/0073" not in head
TOK = "\x00CREDIT\x00"; sect = sect.replace("0070/0073", TOK)
long = ("~~0070/0073~~ **0071–0073 (the #93 records door, 2026-09-02: 0070 added the\n"
        "column and guards only the state edges; 0071 first refused an endpoint\n"
        "rewrite, 0072 enumerated the whole tuple, 0073 generalized it)**")
sect = sect.replace(TOK, long, 1).replace(TOK, "~~0070/0073~~ **0071–0073**")
assert sect.count("~~0070/0073~~") == 4 and "0070/0073" not in sect.replace("~~0070/0073~~", "")
f = head + sect
def rule(f, num, title, opened, text):
    h_old = f"## {num} · {title} — OPEN — opened {opened}"
    assert f.count(h_old) == 1, f"{num} heading not found once"
    f = f.replace(h_old, f"## {num} · {title} — RULED 2026-09-02 — opened {opened}", 1)
    start = f.find(f"## {num} ·"); nxt = f.find("\n## ", start + 1)
    if nxt < 0:
        return f.rstrip("\n") + "\n\n" + text.rstrip("\n") + "\n"
    body = f[start:nxt].rstrip("\n") + "\n\n" + text.rstrip("\n") + "\n\n"
    return f[:start] + body + f[nxt:].lstrip("\n")
R = {
 "F-007": ("Does a proxy acknowledgment open the resolve track?", "2026-09-01",
   RULE + " **(A) — a proxy acknowledgment opens the resolve track.** The\n"
   "on-behalf close fires `resolve_ack` exactly as the assignee's own ack does; the\n"
   "card moves to `acknowledged`; attribution stays the dispatcher's per 0122's\n"
   "seal — nothing mints the absent person's words. Chosen as the first\n"
   "recommendation, with (B) as the second."),
 "F-008": ("On a campus with no CMMS, does our own store's `close` finish the work?", "2026-09-02",
   RULE + " **(A) — our own close finishes the work, with a typed cause.**\n"
   "`close_work_order` takes a typed cause; when the cause says the work is done\n"
   "it walks `resolve_work_done` exactly as their record's close does; a plain\n"
   "lease release still walks nothing. Chosen as the first recommendation, with\n"
   "(B) as the second."),
 "F-009": ("How does a ride-back reply reach its card?", "2026-09-02",
   RULE + " **(A) — the token link.** A\n"
   "ride-back reply reaches its card by an opaque per-ask token link on the\n"
   "existing `/n/{token}` pattern: a page asks the leaf's ratified question, and\n"
   "a Yes or No seals confirmed or negative against the card the token names.\n"
   "Chosen as the first recommendation, with option (B) as the second. The\n"
   "per-leaf ride-back questions are a governed send class and remain his\n"
   "seating act; arc 4b waits on that act, not on this ruling."),
 "F-010": ("How does a machine-routed card get its issue class for verification?", "2026-09-02",
   RULE + " **(A) — routing seals the leaf.**\n"
   "`route/apply.py::route_card` seals the leaf it routed on into\n"
   "`route.resolved`'s payload; attestation reads it when no ratification exists\n"
   "and records the class as machine-selected; a ratification always wins.\n"
   "Chosen as the first recommendation, with option (B) as the second. Its\n"
   "own cost's residue — cards routed before the leaf is sealed — RULED the\n"
   "same day, after a records door found it unasked: neither a backfill from\n"
   "`ai_runs` nor a human door is built now (a set the loop cannot count from the repo); the\n"
   "routing seal also carries the run's reference so a backfill is provable;\n"
   "attestation's refusal on a leafless card names the gap and the remedy as\n"
   "his; if such a card ever appears, the backfill is the cure, as its own\n"
   "doored arc."),
 "F-011": ("Does a roster withdrawal during a hold withhold the held row?", "2026-09-02",
   RULE + " **(A) — the roster's word wins at the drive.** The\n"
   "drive re-resolves the member's live contact for the row's channel and, when\n"
   "none exists, withholds the row as `endpoint_suppressed`/`no_endpoint` with\n"
   "the mint's own seal; the row's frozen address stays the record of what was\n"
   "minted; the last-inch task opens for a named human. Chosen as the first\n"
   "recommendation, with (B) as the second."),
}
for num in ("F-007", "F-008", "F-009", "F-010", "F-011"):
    title, opened, text = R[num]; f = rule(f, num, title, opened, text)
old_hdr = "**Open forks: 5 (F-007, opened 2026-09-01; F-008, opened 2026-09-02; F-009, opened 2026-09-02; F-010, opened 2026-09-02; F-011, opened 2026-09-02) · Ruled: 6 (2026-07-20 — the lock session; rulings final, F-005 provisional-pending-counsel as its own text states)**"
new_hdr = "**Open forks: 0 · Ruled: 11 (2026-07-20 — the lock session; rulings final, F-005 provisional-pending-counsel as its own text states; 2026-09-02 — F-007 (A), F-008 (A), F-009 (A), F-010 (A), F-011 (A), rulings final)**"
assert f.count(old_hdr) == 1, "FORKS header not found once"; f = f.replace(old_hdr, new_hdr, 1)
assert len(re.findall(r"^## .*— RULED 2026-09-02 —", f, re.M)) == 5 and f.count(RULE) == 5
import re
assert len(re.findall(r"^## .*— OPEN —", f, re.M)) == 0 and len(re.findall(r"^## .*— RULED", f, re.M)) == 11, (len(re.findall(r"^## .*— OPEN —", f, re.M)), len(re.findall(r"^## .*— RULED", f, re.M)))
open(q, "w", encoding="utf-8").write(f)
# ── 2. FORK_INVENTORY.md ──
p = f"{D}/FORK_INVENTORY.md"; t = open(p, encoding="utf-8").read()
assert t.count("~~`walk.py`~~ **`route/apply.py::route_card`**") == 1, "the F-010 sealer amendment (landed with #93) must already be present"
MARK = " — **RULED 2026-09-02: (A)**"
for num, opened in (("F-007", "2026-09-01"), ("F-008", "2026-09-02"), ("F-009", "2026-09-02"), ("F-010", "2026-09-02"), ("F-011", "2026-09-02")):
    k = t.find(f"**{num} (added {opened}, FORKS.md)**"); assert k > 0, f"{num} clause not found"
    nxt_sep = t.find(" · **F-0", k + 10); nl = t.find("\n", k); e = min(x for x in (nxt_sep, nl) if x > 0)
    assert "RULED" not in t[k:e], f"{num} already marked"
    t = t[:e] + MARK + t[e:]
assert t.count(MARK) == 5
open(p, "w", encoding="utf-8").write(t)
# ── 3. the questions file: a ruling beneath each of Q9–Q14 ──
qf = f"{D}/exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md"; s = open(qf, encoding="utf-8").read()
QR = {
 "### Q9 ": RULE + " Align CI to Python 3.14: `python-version` in the sealed workflow changes by his own hand; the loop prepares the one-line diff and the pins check. One oracle, the production one. (The lane declined to recommend; the recommendation was the loop's, and he took it.)",
 "### Q10 ": RULE + " (d-print): the reporter's `note` and `what` are redacted wherever printed or logged; the deriver is not bounded; the free text stays the mission's irreducible content (F-004). (The lane declined to recommend; the recommendation was the loop's, and he took it.) AND, on the SHARPER FORK this section's amendment declared — is a hand allowed to write anything about a secret except the declaration itself? — RULED the same day: NO; derive everything. A hand writes only the declaration; every mapping, table and alphabet about secrets is generated from it, and a witness refuses a typed one. (Asked after a records door found the amendment's question unasked; his first recommendation, taken.)",
 "### Q11 ": RULE + " B: loosen `_EXACT`'s leading anchor as `_STEMS` already lacks a trailing one; accept the false positives; a human reads every hit. (The lane declined to recommend; the recommendation was the loop's, and he took it.)",
 "### Q12 ": RULE + " (ii) + (i): node enters the Python CI shard by his own hand on the sealed workflow, alongside the 3.14 edit, so the check runs; and the house rule — a guard that cannot run fails closed. (The lane declined to recommend; the recommendation was the loop's, and he took it.)",
 "### Q13 ": RULE + " A: the artifact behind every number-bearing record is committed or tagged (the proof-anchor pattern); hashes alone are testimony; the historical figures are never deleted. (The lane declined to recommend; the loop's recommendation, taken.)",
 "### Q14 ": RULE + " Do not widen until the pin the widening would red is re-authored to test the real thing; the `u7.source_and_timestamp` comparator, which passes every input, is fixed regardless as an instrument defect. Whether to widen once the pin is re-authored is DEFERRED by this ruling, not decided. (The lane declined to recommend; the recommendation was the loop's, and he took it.)",
}
for hd, text in QR.items():
    assert s.count(hd) == 1, f"{hd!r} not found once"
    start = s.find(hd); cands = [x for x in (s.find("\n### ", start + 1), s.find("\n## ", start + 1)) if x > 0]
    nxt = min(cands) if cands else len(s)
    sep = s.rfind("\n---\n", start, nxt)
    closer = sep > 0 and s[sep + 5:nxt].strip() == ""     # the --- is the section's closer only if nothing but whitespace follows it before the next heading
    if closer:
        ins = sep + 1; s = s[:ins] + text + "\n\n" + s[ins:]
    else:
        s = s[:nxt].rstrip("\n") + "\n\n" + text + "\n" + s[nxt:]
assert s.count(RULE) == 6
open(qf, "w", encoding="utf-8").write(s)
# ── 4. the record: an addendum section appended at EOF ──
rf = f"{D}/exchange/THE_BLIND_INVESTIGATION_2026-09-01.md"; r = open(rf, encoding="utf-8").read()
assert "## §9" not in r
add = """

## §9 · ADDENDUM 2026-09-02 — THE FOUNDER'S TWENTY-TWO RULINGS (his; recorded the day they were made)

Asked in six rounds — the sixth after a records door found three residues unasked, two of which he then ruled, the third (Q14's widening once the pin is re-authored) not asked and his — and he took the first recommendation on every one; twenty-two counts as six on the forks with F-010's residue, two on the lane and the wire, seven on Q9 to Q14 with Q10's sharper fork, six on D-02 through the seating act, and one on the timing of his own facts. Where each stands: **the forks** — F-007 (A), F-008 (A), F-009 (A), F-010 (A) with its backfill residue ruled (neither a backfill nor a human door now; the routing seal carries the run's reference; the refusal names the gap), F-011 (A) — ruling paragraphs beneath each in `FORKS.md`, open forks none; **the lane** — the front door next, in the order D-03, D-06, D-09, D-04; **the wire** — rehearsed pre-provider against the fake adapter until the Gate-A bundle, his two numbers (D-15's `older_than_seconds`; D-16's ceiling and page target) set once a provider's timeouts are known; **Q9–Q14** — ruling paragraphs beneath each in `exchange/QUESTIONS_FOR_THE_FOUNDER_2026-08-30.md` (Q9 align CI to 3.14 by his hand; Q10 redact at print AND, on its amendment's sharper fork, derive everything a hand would otherwise write about a secret; Q11 loosen the anchor; Q12 node in the shard and a guard that cannot run fails closed; Q13 commit the artifact behind every number; Q14 no widening until the pin is re-authored, the `u7` comparator fixed regardless, and whether to widen after that DEFERRED, not decided and not asked, back to him with the count of what would red when the re-authored pin lands) — every one of the six lanes had declined to recommend, and the recommendations he took were the loop's; **D-02** — self-harm and sexual-violence enter the taxonomy as tripwire categories in a new release, stems drafted for his ratification; **E10.6** — the declaration and revocation writers a future door until the wire; **the console lane** — after the front door and 4b, the two verification words' console sentences (`verification.class_selected`, `verification.confirmed`) drafted now; **HELP-records-a-card** — reply and file a HELP-marked card; **ruling ②'s freeze** — `CRUCIBLE_TIP` stamped in the landing after the §7 correction once its records door says SAFE; **the seating act** — the loop drafts the per-leaf ride-back questions, the sample question, and the reporter's disposition and appeal sentences into `exchange/` for his ratification. **his own facts** — later; he will supply them: the RIDER's tenant id and on-call name, Sitting ③'s date, the vault amendment, the master-mirror re-mirror and Book IV's ⌁ marks, kept on the desk, nothing built on any (the twenty-second). **Still his, not questions:** the D-078 row (two acts behind; the loop re-derives its sha on his word, never copies); his minutes on the sentences sheet (now the ratification of the drafts); Q14's widening once the pin is re-authored. Two records doors refused earlier drafts of this addendum's banner — a headline beyond its evidence, then a count reproducible from nowhere — §6's own classes, cured before it stood. The full program in his order stands in the ⟢ banner of that date at the top of `fix_plan.md`.
"""
open(rf, "w", encoding="utf-8").write(r.rstrip("\n") + "\n\n" + add.lstrip("\n"))
print("records edits applied: FORKS.md (credits; five forks RULED; header 0 open / 11 ruled); inventory (five RULED marks); the questions file (six rulings); the record (§9 addendum)")
