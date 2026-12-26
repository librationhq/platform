"""road/fast_parts.py: how `road/check-fast --part K/N` cuts its work, so that N runners share it and leave nothing out.

check-fast settles what this change needs run; only then are the units made and dealt here. A unit is one module that
reaches no database; one `road/test_*.py`; for a file of SPLIT each of its test classes, `<file> <class>`; and the short
checks together. `python3 <file> <class>` runs the file whole but for the tests of its other classes. Its classes are
read from the file as it runs, `if __name__ == "__main__":` block and all, never from a list; a file whose classes, taken
one by one, do not hold exactly its tests stays one unit, and a file that cannot be read this way fails every part.

The deal is road/suite.py's, by the seconds of tools/suite_weights.tsv and road/fast_weights.tsv. Seconds only balance the
parts: a unit neither file knows is dealt too. Every part cuts all N groups and refuses unless they hold each unit once.
Its receipt, `part_K=K/N DEAL` (DEAL: a digest of all N groups), lets `road/decide.py verdict --parts` see that every part
ran, and that all of them cut the same deal. Standard library only."""
import argparse, hashlib, json, os, re, subprocess, sys

import suite

SHORT = "the short checks"
SPLIT = ("road/test_checks.py", "road/test_what_lands.py", "road/test_what_lands_attack_c.py")
WEIGHTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fast_weights.tsv")
MARK = "ROAD-CLASSES\t"
# A class is listed in one process and run in another: both start with this, so that a set has one order in both and a
# class named by its place in one holds the same tests. A file that is run whole does not need it.
ONE_ORDER = {"PYTHONHASHSEED": "0"}
# Runs the file as `python3 <file>` does, with a unittest.main that lists the test classes it finds and runs none.
LISTER = '''
import os, runpy, sys, unittest
mark, path = sys.argv[1:]

def ids(tests):
    return [i for t in tests for i in ids(t)] if isinstance(tests, unittest.TestSuite) else [tests.id()]

def listed(*args, **options):
    here, loader = sys.modules["__main__"], unittest.TestLoader()
    whole = ids(loader.loadTestsFromModule(here))
    held = {n: ids(loader.loadTestsFromName(n, here)) for n, c in sorted(vars(here).items())
            if isinstance(c, type) and issubclass(c, unittest.TestCase)}
    if loader.errors:
        sys.exit("\\n".join(loader.errors))
    plain = not args and set(options) <= {"verbosity"} and not hasattr(here, "load_tests")
    if plain and sorted(i for each in held.values() for i in each) == sorted(whole):
        print("\\n" + mark + " ".join(n for n in held if held[n]))
    sys.exit(0)

unittest.main, sys.argv, sys.path[0] = listed, [path], os.path.dirname(os.path.abspath(path))
runpy.run_path(os.path.abspath(path), run_name="__main__")
'''


def part(text):
    """--part's own reading: "K/N" -> (K, N)"""
    k, n = map(int, text.split("/")) if re.fullmatch(r"[0-9]+/[0-9]+", text) else (0, 0)
    if not 1 <= k <= n:
        raise argparse.ArgumentTypeError(f"{text!r} is not K/N with 1 <= K <= N")
    return k, n


def classes(tree, name):
    """The units of one road file: `<file> <class>` for each class that holds tests, or the file itself."""
    done = subprocess.run([sys.executable, "-c", LISTER, MARK, name], cwd=tree, env={**os.environ, **ONE_ORDER},
                          capture_output=True, text=True, errors="replace")
    if done.returncode:
        raise RuntimeError(f"{name} cannot be listed: exit {done.returncode}: {(done.stdout + done.stderr).strip()[-600:]}")
    found = [line[len(MARK):].split() for line in done.stdout.splitlines() if line.startswith(MARK)]
    return [f"{name} {c}" for c in found[-1]] if found and found[-1] else [name]


def units(tree, modules, road):
    """Every unit of a run whose modules and road files are settled."""
    return [SHORT, *modules, *(u for name in road for u in (classes(tree, name) if name in SPLIT else [name]))]


def cut(every, k, n):
    """-> (the units of part K of N, the digest of the whole deal)"""
    groups = suite.deal(every, {**suite.read_weights(), **suite.read_weights(WEIGHTS)}, n)
    if len(groups) != n or len(set(every)) != len(every) or sorted(u for g in groups for u in g) != sorted(every):
        raise RuntimeError("the parts are not the whole: a unit is in no part, or in two")
    return groups[k - 1], hashlib.sha256(json.dumps(groups).encode()).hexdigest()[:16]
