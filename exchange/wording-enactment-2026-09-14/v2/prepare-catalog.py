"""Propose exact source classifications. Never invents review evidence."""
import runpy,json
from pathlib import Path
h=Path(__file__).resolve().parent
p=runpy.run_path(str(h/'load.py'));g=p['candidate'];base=p['base']
entries=json.loads((h.parent/'COPY_CATALOG.json').read_text())['entries']
for entry in entries:
 entry['source_sha256']=g.source_digest(entry['surface'])
 entry['instances']=g.actual_instances(entry)
 entry['scan_units']=len(entry['instances'])
known={}
for name,fragments,_ in g.TABLE.values():
 for fragment in fragments: known.setdefault(name,set()).update(g._scan_pieces(fragment))
known[g.SHELL].update(g.shell_pieces())
for entry in entries:
 for fragment in entry['fragments']:known[entry['surface']].update(g._scan_pieces(fragment))
for name in g.ruled_surfaces():
 rows=g.human_records(g.source(name))
 unknown=[r for r in rows if r['text'] not in known[name]]
 entries.append({'key':'machine:'+name[:-4].lower(),'surface':name,'fragments':sorted(set(r['text'] for r in unknown)),
   'scan_units':len(unknown),'authority':'reviewed-machine','classification':'code-and-existing-machine-values',
   'maker':'Codex wording-enactment candidate maker','behavioral_basis':'Technical classification proposed for these exact source instances. Most are code/data/metadata tokens, including governed lexicon lookup keys. In Escalations and Quarantine, the three age formats are existing visible machine values: A43_PANEL_SENTENCES.md lines 124-135 expressly places age() machine spans outside its candidate wording. They are not claimed to be invisible or newly founder-ratified. Both feature reviewers must verify each classification against the entire bound source, including every use of a shared value. This grants no authority to introduce or hide user-facing copy. No review has been supplied.',
   'reviews':[],'source_sha256':g.source_digest(name),'instances':unknown})
 print(name,len(rows),'machine instances',len(unknown),'distinct',len(set(r['text'] for r in unknown)))
 print('MULTIWORD MACHINE PROPOSALS',[r['text'] for r in unknown if ' ' in r['text']])
(h/'COPY_CATALOG.json').write_text(json.dumps({'version':2,'entries':entries},indent=2,ensure_ascii=False)+'\n')
legacy=sum(len(g.human_records(g.source(name))) for name in g.ruled_surfaces())-sum(e['scan_units'] for e in entries)
print('LEGACY_SOURCE_UNITS',legacy,'CATALOG',sum(e['scan_units'] for e in entries))
