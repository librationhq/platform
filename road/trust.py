#!/usr/bin/env python3
"""road/trust.py: trust per class of the path map, computed from main's own first-parent history. Nothing is stored.

    trust.py [--rev <commit>]      prints one JSON object: for PRODUCT and TEST the state and the count behind it

THE SWITCH. The map's `[trust] widening` is OFF as the road lands (missing, or anything but a plain `true`, is
off). Off: every class reads EVERY, whatever its count, and no change is ever attacked after its merge; the
counts below are still computed and printed (`counted`: what the state would be with the switch on), and the
answer says the switch is off. What follows describes the ladder with the switch ON.

Trust starts CLOSED: only landings after the map's `[trust] since` commit count, and every class starts at EVERY.
A LANDING is one first-parent commit after `since` (so the merge queue must squash: one commit per change).
A class is touched by a landing that changes a path of the class.
A DEFECT SIGNAL is a landing that
  - is a git revert (its subject begins `Revert "`): the classes it touches narrow (a revert touches the paths
    of the landing it undoes); or
  - carries a trailer `Defect-in: #<pull request>` or `Defect-in: <commit>`: the classes the EARLIER landing
    touched narrow. A reference that names no landing after `since`, or a landing that touched neither class,
    narrows both.
State of a class: EVERY (a change that needs attack is attacked before it merges) or AFTER (it may merge without
the reviewer; the attack is owed after the merge). A class is AFTER once `widen_after` landings have touched it
with no signal against it; one signal returns it to EVERY until `narrow_for` further landings have touched it.
A signal against a class that has never yet been AFTER starts the `widen_after` count again (an early defect
must not shorten the first wait). Nothing is drawn: no change's author can influence its own state.
Only PRODUCT and TEST have a state: walls, floor tests, their probes and unknown paths are attacked before every
merge, always.
Standard library only; runs on Python 3.12."""
import argparse, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tier  # noqa: E402  (the map and the classifier)

# The founder's walled paths are left out of the history walk: no wall class has a trust state.
WALL_SPEC = ["--", ".", ":(exclude)sheets", ":(exclude)exchange/founder-lane", ":(exclude)exchange/sealed-lane",
             ":(exclude,glob)**/*DOSSIER*", ":(exclude)crucible/ANSWERS*", ":(exclude,glob)**/.env*"]
_FORMAT = "%H%x00%s%x00%(trailers:key=Defect-in,valueonly=true,separator=%x1f)%x00"
_HEX40 = re.compile(r"[0-9a-f]{40}\Z")
_PR = re.compile(r"\(#(\d+)\)\Z")


def read_history(rev, repo, since):
    """One `git log` call -> the landings after `since` up to `rev`, oldest first: commit, subject, pr (from `(#n)`
    ending the subject, or None), defect_in (the trailer values), paths. `since=None` reads from the first commit:
    that is for a replay of old history only; the programs always pass the map's commit."""
    span = rev if since is None else f"{since}..{rev}"
    out = subprocess.run(["git", "-C", repo, "log", "--first-parent", "--no-renames", "--name-status", "-z",
                          "--format=" + _FORMAT, "--end-of-options", span, *WALL_SPEC], capture_output=True, check=True).stdout
    tok = [os.fsdecode(t) for t in out.split(b"\0")]
    landings, i = [], 0
    while i < len(tok) and tok[i].lstrip("\n"):
        commit, subject, trailers = tok[i].lstrip("\n"), tok[i + 1], tok[i + 2]
        if not _HEX40.match(commit) or tok[i + 3] != "":
            raise ValueError(f"history: unreadable record at token {i}")
        i += 4
        paths = []
        while i + 1 < len(tok) and re.fullmatch(r"\n?[A-Z]", tok[i]):
            paths.append(tok[i + 1]); i += 2
        pr = _PR.search(subject)
        landings.append({"commit": commit, "subject": subject, "pr": int(pr.group(1)) if pr else None,
                         "defect_in": [v.strip() for v in trailers.split("\x1f") if v.strip()], "paths": paths})
    return landings[::-1]


def classes_of(landing, m):
    if "classes" not in landing:
        landing["classes"] = {tier.classify(p, m)[0] for p in landing["paths"]} & set(tier.LADDER_CLASSES)
    return landing["classes"]


def narrowed_by(landing, earlier, m):
    """The classes this landing's defect signals narrow. `earlier`: the landings before it, oldest first."""
    hit = set()
    if landing["subject"].startswith('Revert "'):
        hit |= classes_of(landing, m)
    for ref in landing["defect_in"]:
        found = None
        if re.fullmatch(r"#\d+", ref):
            found = [l for l in earlier if l["pr"] == int(ref[1:])]
        elif re.fullmatch(r"[0-9a-f]{7,40}", ref):
            found = [l for l in earlier if l["commit"].startswith(ref)]
        hit |= (classes_of(found[-1], m) if found else set()) or set(tier.LADDER_CLASSES)
    return hit


def walk(landings, m):
    """Yield (landing, state BEFORE it, the classes it narrows) for each landing, then (None, final state, set()).
    A state is {class: {"state", "clean", "threshold", "counted"}}; `clean` counts landings in the class since the
    last signal; `counted` is what the counts alone say (EVERY or AFTER); `state` is `counted` when the map's
    switch `widening` is on and EVERY when it is off."""
    t = m["trust"]
    on = t.get("widening") is True
    clean = {c: 0 for c in tier.LADDER_CLASSES}
    threshold = {c: t["widen_after"] for c in tier.LADDER_CLASSES}
    ever = {c: False for c in tier.LADDER_CLASSES}  # has the class been AFTER at least once

    def state():
        counted = {c: "AFTER" if clean[c] >= threshold[c] else "EVERY" for c in tier.LADDER_CLASSES}
        return {c: {"state": counted[c] if on else "EVERY", "clean": clean[c], "threshold": threshold[c],
                    "counted": counted[c]} for c in tier.LADDER_CLASSES}
    for i, landing in enumerate(landings):
        hit = narrowed_by(landing, landings[:i], m)
        yield landing, state(), hit
        for c in tier.LADDER_CLASSES:
            if c in hit:
                clean[c], threshold[c] = 0, t["narrow_for"] if ever[c] else t["widen_after"]
            elif c in classes_of(landing, m):
                clean[c] += 1
                ever[c] = ever[c] or clean[c] >= threshold[c]
    yield None, state(), set()


def final(landings, m):
    return list(walk(landings, m))[-1][1]


def cli(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rev", default="HEAD")
    a = ap.parse_args(argv)
    try:
        m = tier.load_map()
        landings = read_history(a.rev, ".", m["trust"]["since"])
        on = m["trust"].get("widening") is True
        print(json.dumps({"rev": a.rev, "landings": len(landings), "trust": m["trust"], "classes": final(landings, m),
                          "line": "the widening of trust is switched ON (road/path_map.toml, [trust] widening)" if on else
                                  "the widening of trust is switched OFF (road/path_map.toml, [trust] widening): every "
                                  "class is attacked before the merge, whatever its count"}, indent=1))
        return 0
    except Exception as e:
        print(f"trust.py: could not compute: {type(e).__name__}: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(cli())
