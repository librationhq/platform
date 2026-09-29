import pathlib, sys
p = pathlib.Path(sys.argv[1])
lines = p.read_text().splitlines(keepends=True)
start = next(i for i, l in enumerate(lines) if l.startswith("    # W1, row-read probe"))
end = next(i for i, l in enumerate(lines) if l.startswith("    # W2: the callback's exception escapes"))
new = [
    "    # W1, row-read probe: S1 counted but never written (the count lies).\n",
    "    'd1x': (1, '''            cur.execute(\"UPDATE spine.emergency_handoffs SET origin_at=%s,origin_basis='callback_stage',\"\n"
    "                        \"first_due_at=%s::timestamptz+interval '60 seconds' WHERE tenant_id=%s AND episode_id=%s\",\n"
    "                        (earlier, earlier, t, ep))\n''', '            pass\\n'),\n",
]
p.write_text(''.join(lines[:start] + new + lines[end:]))
