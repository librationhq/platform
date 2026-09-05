# NEXT FREE — the campaign's spent resources

**Worker ids (`SPINE_TEST_WORKER`).** Every agent that touches the database needs
its own. An unset variable means worker 0 means the bare container name, and
`start_db()` opens with `docker rm -f -v` on it — two agents sharing an id
destroy each other's database mid-run.

**Spent, by the briefs under `briefs/`:** 257 · 259 · 260 · 263 · 264 · 265.
**The next free id is 266.**

264 and 265 are already written into `briefs/arc-f010a-dispatch-prompt.md` and
`briefs/door-f010a-prompt.md` — the maker and door of the *next* docket item. A
cold agent reading an earlier draft of the boot package was told 264 was free
and pointed out that its first dispatch would therefore have collided with its
own brief. Re-derive rather than trust this file:

```bash
grep -rho 'SPINE_TEST_WORKER[= ]*[0-9]*' /Users/deepankerseth/Work/libration-campaign/briefs/ \
  | grep -o '[0-9]\{3\}' | sort -un | tail -1
```

**Update this file whenever you spend one**, in the same edit that writes the
brief. The campaign's own law is that a count carries its definition and its
driver; this one now has both.
