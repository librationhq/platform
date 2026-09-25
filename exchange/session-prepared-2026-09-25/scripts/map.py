import collections, re, sys
rows=[l.rstrip('\n').split('\t') for l in open('rows.tsv')]
G_AMB='C-B0 (group: "Built, not proven (58 ledger rows, and more)")'
G_RED='C-N0 (group: "Not started (91 ledger rows in all: 62 red…"; "Grouped, not exhaustively")'
G_REF='C-PR (group: "Refusals (52). Among them: no…") + P3'
M={
'L-S1':('LOOP; J1a','C'),
'L-S2':('LOOP; P9; P10','CN','account: "Our ledger still records the 26th as the last run; that row is out of date" / row: "The last real-provider record is 2026-08-26"'),
'L-S3':('LOOP','C'),'L-S4':('LOOP','C'),
'L-S4.close':('J2a; '+G_AMB,'G'),
'L-S5':('C-PRX','CN','account: "Not counted here, though the ledger counts it" / row: GREEN'),
'L-S5.verify':('J2a; C-N1','C'),'L-S6':('C-B2','C'),'L-S7':('LOOP; J3a','C'),'L-S7b':('C-PRL','C'),'L-S8':('LOOP; C-B2; P11','C'),
'AC-1':('C-B1','C'),'AC-2':('C-B2','C'),'AC-3':(G_AMB,'G'),'AC-4':('FT-distress; J1a','C'),'AC-5':('C-B2; AM','C'),
'AC-6':('PJ; P10','CN','account: last real run 29 Aug, "31 of 59 still failing" / row: "no graded run since 2026-08-26"'),
'AC-7':('C-B2','C'),'AC-8':('FC1; P2 ("The whole suite passes on main")','G','row clause not carried: "two are waived by the founder and not removed"'),
'AC-9':('J5b; C-N3','C'),'AC-10':('C-N4; FT-interrupted','C'),'AC-11':('C-N5','C'),'AC-12':('C-N3; C-N4','C'),'AC-13':('J1b; FT-appeal; C-N1','C'),'AC-14':('J1b','C'),
'AC-15':('C-N4; C-N6; '+G_AMB,'G'),'AC-16':('FT-privacy; C-N3','C'),
'G-LS-1':('C-N1','C'),'G-LS-2':(G_RED,'G'),
'G-LS-3':('C-B2 ("five of six steps"); '+G_AMB,'CW','counted among the 58 whose definition is "the code exists" / row: mechanism "—", evidence "unsettled: whether step 2 is Phase-1 scope"'),
'G-A1-a':(G_RED,'G'),'G-A1-b':(G_RED,'G'),'G-A2-a':('C-N0 ("one red row\'s binding is built off main"); C-B2','C'),'G-A2-b':('C-B2','C'),'G-A2-c':(G_RED,'G'),
'G-A2-d':(G_AMB,'CW','counted among the 58 "the code exists" / row: mechanism "—", evidence "unsettled: the map records the policy floors … NEITHER BUILT"'),
'G-A3':(G_RED,'G'),'G-A4-a':('C-N2; FT-distress','C'),'G-A4-b':('C-N2','C'),'G-A4-c':(G_RED,'G'),'G-A4-d':(G_RED,'G'),
'G-A6-a':(G_AMB,'G'),'G-A6-b':('PJ ("179 of 824 cases authored")','C'),'G-A6-c':('C-N6','C'),'G-A7-a':('J2b','C'),'G-A7-b':(G_RED,'G'),'G-A7-c':(G_RED,'G'),'G-A7-d':('C-N6','C'),
'G-A8-a':(G_RED,'G'),'G-A8-b':('C-N5','C'),'G-A9-a':('C-N3','C'),'G-A9-b':(G_RED,'G'),'G-A9-c':(G_RED,'G'),'G-A10-a':('C-N4; FT-interrupted','C'),'G-A10-b':('J3c','C'),
'G-A10-c':(G_RED,'G'),'G-A10-d':(G_RED,'G'),'G-A11-a':('C-N5','C'),'G-A11-b':(G_RED,'G'),'G-A12-a':('C-N3','C'),'G-A12-b':('C-N5','C'),
'G-A13-a':('J1b; C-N1','C'),'G-A13-b':('C-N1','C'),'G-A13-c':(G_RED,'G'),'G-A13-d':(G_RED,'G'),'G-A13-e':(G_RED,'G'),'G-A14-a':(G_RED,'G'),'G-A14-b':('C-N6; C-N2','C'),'G-A14-c':(G_RED,'G'),
'G-A15-a':(G_RED,'G'),'G-A15-b':('C-N0 ("One red row is stale (it names a unit that is on main)")','C'),'G-A15-c':(G_RED,'G'),'G-A15-d':('C-N4; J4b','C'),'G-A15-e':('C-N6','C'),'G-A15-f':(G_RED,'G'),
'G-A16-a':('FT-privacy','C'),'G-A16-b':('C-N6','C'),'G-A16-c':('C-N3; FT-privacy','C'),'G-A16-d':(G_RED,'G'),
'G-J1-b':('J3a; J3c (via its successor G-J1-b2)','C'),'G-J4-a':(G_RED,'G'),'G-J4-b':('C-N4','C'),'G-J4-c':('C-N4; J4b','C'),'G-J5-c':('J5c','C'),
'G-I-1g':('C-N6','C'),'G-I-2g':('J3c; AM','C'),'G-I-3g':('C-N6','C'),'G-I-4g':('J3c','C'),'G-I-6g':('C-N6','C'),'G-I-7g':('C-N6','C'),'G-FM-1':('C-N6; C-N4','C'),'G-FM-2':('C-N6; C-N4','C'),
'G-FM-3':('C-N4; '+G_RED,'G'),'G-FM-4':('C-N4; '+G_RED,'G'),
'J-1':('J1a; J1b','C'),'J-2':('J2a; J2b','C'),'J-3':('J3a; J3b; J3c','C'),
'J-4':('J4a; P6; C-B4; C-IP1','CW','account: "Built and reviewed, not on main" / main e04556f5: module bc351064 and DOOR-4553 on main, row evidence names DOOR-4553'),
'J-5':('J5a; J5b; J5c','C'),'J-1.distress':('FT-distress; J1a; P12','C'),'J-1.ambiguity':('FT-ambiguity','C'),'J-all.inaccessible':('C-B2; J2b','C'),
'J-1.interrupted':('FT-interrupted','CW','account column: "the member\'s fallback built, not proven (driven by door 4550)" / row: RED, mechanism "—"'),
'J-2.interrupted':('FT-interrupted; J2b','C'),'J-2.unavailable':('FT-unavailable; J2b','C'),'J-3.stale-approval':('FT-stale; J3a','C'),'J-3.delivery':('FT-delivery; J3c','C'),'J-all.privacy':('FT-privacy; P15','C'),
'J-1.appeals':('FT-appeal','C'),'G-J1-b2':('J3c','C'),'J-1.outsider':('C-N1','C'),
'I-1':('P7','C'),'I-2':('AM ("takes JSON rather than a carrier\'s message")','C'),'I-3':('P7','C'),'I-4':('J3c','C'),'I-5':('P11','C'),'I-6':('P11; '+G_AMB,'G'),
'I-7':('P9; P10','CN','account: "Our ledger still records the 26th … out of date" / row: "Real calls were last recorded on 2026-08-26 (59 run, 12 passed)"'),
'I-8':('F5-2; F5-7','C'),'I-9':('C-B2; C-N0','C'),'I-10':('P14; J2b','C'),'I-11':('J5c; LOOP','C'),'I-12':('P8','C'),'I-13':('C-N7','C'),
'R-S1.body':('C-PR','C'),'R-S1.forged':('C-PR','C'),
'R-S1.oversize':('C-PR','CW','account: "a forged, oversize or malformed report body is refused" / row: "Intake refuses an oversize reporter reference"'),
'R-S1.deflection':('FT-distress','C'),'R-S1.handoff':('FT-distress','C'),'R-S1.handoff-state':(G_AMB,'G'),'R-S1.sms-stop':('C-PR','C'),'R-S1.sms-body':(G_AMB,'G'),
'R-S2.funded-key':('C-PR','C'),'R-S2.spend':('C-PR','C'),'R-S2.malformed':(G_REF,'G'),'R-S2.pin':(G_AMB,'G'),
'R-S3.session':('FT-ambiguity ("only a signed-in seat ratifies or routes it")','C'),'R-S3.state':(G_REF,'G'),'R-S3.blank':(G_REF,'G'),'R-S3.safety':(G_REF,'G'),'R-S3.overlay':(G_REF,'G'),
'R-S4.lease':(G_REF,'G'),'R-S4.packet':('C-PR','C'),
'R-S5.seat':(G_REF,'G'),'R-S5.second':(G_REF,'G'),'R-S5.other-seat':('C-PR; J2b','C'),'R-S5.session':(G_REF,'G'),'R-S5.tenant':(G_REF,'G'),'R-S5.body':(G_REF,'G'),'R-S5.attest-code':(G_REF,'G'),'R-S5.open-escalation':(G_REF,'G'),
'R-S7.approve':(G_REF,'G'),'R-S7.epoch':('C-PR','C'),'R-S7.token':(G_REF,'G'),'R-S7.freeze':('C-PR','C'),'R-S7.reject':(G_REF,'G'),'R-S7.stop':('C-PR','C'),
'R-S7.emergency':('C-PR','CN','account: "an urgent notice is not withheld from an opted-out member (the decision only: nothing reaches anyone)" / row: "an urgent notice reaches an opted-out member and a STOPped endpoint"'),
'R-S7.expired':('FT-stale','C'),'R-S7.rail':(G_REF,'G'),'R-S7.instruction':(G_REF,'G'),'R-S7.webhook':(G_REF,'G'),'R-S7.ceiling':(G_AMB,'G'),'R-S7.page':('C-PR','C'),
'R-S7b.holds':(G_REF,'G'),'R-S7b.discharge':(G_REF,'G'),'R-S7b.reject-draft':(G_REF,'G'),'R-S7b.reopen':(G_REF,'G'),'R-S7b.store':(G_RED,'G'),
'R-S8.tamper':('J5a','C'),'R-S8.truncation':(G_AMB,'G'),
'R-S8.export-gate':('C-PR','CW','wording: account "the export refuses without a session and names nobody" can read as "the export names nobody" / row: the refusal names nobody; the export itself carries reporters\' contacts (FT-privacy, J5c)'),
'R-S8.immutable':(G_AMB,'G'),'R-S8.egress':(G_AMB,'G'),
'R-OP.session':('C-PR','C'),
'R-OP.census':('C-PR','CN','account: "every console route the route census can see is gated … (the census cannot see an OPTIONS- or HEAD-only route or a mounted sub-app, an open finding)" / row: "Every console route the app serves is gated"'),
'R-OP.text':(G_REF,'G'),'R-OP.reason':(G_REF,'G'),'R-OP.names':(G_REF,'G'),'R-OP.quarantine':(G_REF,'G'),'R-OP.escalation':(G_REF,'G'),
'R-ALL.tenancy':('C-PR; C-B3','CN','account: "as far as a source sweep can see (it cannot see SQL assembled at runtime)" / row: "No statement touches a tenant-scoped table without its own tenant predicate"'),
'R-ALL.roles':('C-PR; C-B3','C'),
'R-ALL.person-data':('C-PR','CN','account: "every e-mail address and phone number … (names and postal addresses are not checked)" / row: "The tracked tree carries fictional data only"'),
'R-ALL.shield':('C-PR','C'),
'SC-standing':('C-N1','C'),
'L-S4.machine-done':(G_RED,'G','ruling 115 (machine done stays; the proof must record no human asserted it) is not named in the account'),
'L-S7.zero-audience':(G_RED,'G','ruling 118 (the zero-audience rest) is not named in the account'),'SC-P1.dependency-register':(G_RED,'G'),
'SC-P1.judge-charter':(G_AMB,'CW','counted among the 58 "the code exists" / row: mechanism "—", evidence "unsettled: no judging feature exists in Phases 1–4 by design"'),
'G-J4-d':('J4a; P6','C','substance carried; the row is not in the account\'s "62 red" (main now 64)'),
'G-J3-e':('J3c ("A named human who closes an unreached task…")','C','substance carried; not in the account\'s "62 red"'),
}
for s in ['SC-P2.sso','SC-P2.cmms-live','SC-P2.sis','SC-P2.reach','SC-P2.redaction-eval','SC-P2.criteria-v2','SC-P2.graph-pipeline','SC-P2.hecvat-vpat','SC-P2.threat-model','SC-P4.kill-drill','SC-P4.live-delivery','SC-P5.wedges','SC-P5.perception','SC-P5.multilingual']:
    M[s]=('C-N7','C')
missing=[r[1] for r in rows if r[1] not in M]; extra=[k for k in M if k not in {r[1] for r in rows}]
print('missing',missing,'extra',extra, file=sys.stderr)
def first(txt,n=20):
    w=txt.split(); s=' '.join(w[:n]); return s+(' …' if len(w)>n else '')
cnt=collections.Counter()
out=[]
for r in rows:
    line,rid,cls,cap,mech,wit,floor,ev,state=r
    v=M[rid]; cnt[v[1]]+=1
    note=(' — '+v[2]) if len(v)>2 else ''
    out.append(f"| {rid} | {state} | {first(cap).replace('|','/')} | {v[0]} | {v[1]}{note} |")
open('rows_out.md','w').write('\n'.join(out)+'\n')
print(cnt, sum(cnt.values()), file=sys.stderr)
bystate=collections.Counter((r[8],M[r[1]][1]) for r in rows)
print(sorted(bystate.items()), file=sys.stderr)
