import json, sys
from evals import statespec_shards as s
shards = s.partition(s.discover(), 6)
print(json.dumps({"root": str(s.ROOT), "modules": sum(map(len, shards)),
                  "where": {m: i + 1 for i, sh in enumerate(shards) for m in sh if m.startswith("test_governed_handoff")},
                  "sizes": [len(x) for x in shards]}))
json.dump(shards, open(sys.argv[1], "w"))
