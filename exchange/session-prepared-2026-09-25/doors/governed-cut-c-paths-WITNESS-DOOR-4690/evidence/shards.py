import json, sys
sys.path.insert(0, 'evals')
import statespec_shards as s
mods = s.discover()
shards = s.partition(mods, 6)
where = {m: i + 1 for i, sh in enumerate(shards) for m in sh}
print(json.dumps({'root': str(s.ROOT), 'modules': len(mods), 'sizes': [len(x) for x in shards],
                  'races': where.get('test_governed_handoff_races'), 'handoff': where.get('test_governed_handoff'),
                  'shards': shards}))
