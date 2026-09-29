#!/usr/bin/env python3
"""Save an agent's LAST hand-back, byte for byte, from its transcript. Usage: extract-handback.py <transcript.jsonl> <out.md> <who>
Prints only counts and the first and last line — never the transcript."""
import json, sys
src, dst, who = sys.argv[1:4]
found = []
def walk(o):
    if isinstance(o, dict):
        if o.get("type") == "tool_use" and "andback" in str(o.get("name", "")):
            for k, v in (o.get("input") or {}).items():
                if isinstance(v, str) and len(v) > 1500:
                    found.append(v)
        for v in o.values(): walk(v)
    elif isinstance(o, list):
        for v in o: walk(v)
for line in open(src, encoding="utf-8"):
    line = line.strip()
    if line:
        try: walk(json.loads(line))
        except Exception: pass
assert found, "no hand-back call found"
text = found[-1].rstrip("\n")
head = (f"*Saved by the orchestrator from {who}'s own hand-back call in its transcript, byte for byte (the harness's "
        "standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is "
        "changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. "
        f"This is hand-back {len(found)} of {len(found)} in that transcript.*\n\n")
open(dst, "w", encoding="utf-8").write(head + text + "\n")
L = text.splitlines()
print(f"{who}: hand-backs in transcript {len(found)} | saved the last: {len(L)} lines, {len(text.encode())} bytes | first: {L[0][:70]} | last: {L[-1][:20]}")
