"""Strip SQL comments WITHOUT being fooled by what merely looks like one.

Born from a real regression (0008's fourth door). Two laws in this repo
scan migration text for shapes — L6's weakening tripwire and the claim
order's ARRAY literal — and both first stripped comments with

    re.sub(r"--[^\n]*|/\\*.*?\\*/", "", sql, flags=re.S)

which does not know a comment from a string. A single migration line

    INSERT INTO … VALUES ('0009', 'pending -- computed by the harness');
    ALTER TABLE spine.reports ALTER COLUMN provenance DROP NOT NULL;

hides the DROP NOT NULL from the tripwire — the `--` lives inside a
STRING LITERAL, so PostgreSQL executes the rest of the line while the
regex deletes it. The commit that introduced that strip defended it with
"a comment weakens nothing", which is true of comments and false of the
regex that thought it had found one. Under v1.20 that made a weakening
unreviewable, which is the campaign-P0 shape.

So this is a scanner, not a pattern: it tracks quoted strings ('' escape
included), dollar-quoted bodies ($$…$$ and $tag$…$tag$ — 0001's function
bodies are written that way), line comments, and nested block comments,
which PostgreSQL allows and a non-greedy regex gets wrong.
"""
from __future__ import annotations

import re

_DOLLAR = re.compile(r"\$[A-Za-z_0-9]*\$")


def strip_comments(sql: str) -> str:
    out: list[str] = []
    i, n = 0, len(sql)
    while i < n:
        c = sql[i]
        if c == "'":
            j = i + 1
            while j < n:
                if sql[j] == "'":
                    if j + 1 < n and sql[j + 1] == "'":
                        j += 2
                        continue
                    break
                j += 1
            out.append(sql[i:min(j + 1, n)])
            i = j + 1
        elif c == "$" and (m := _DOLLAR.match(sql, i)):
            tag = m.group(0)
            end = sql.find(tag, i + len(tag))
            end = n if end == -1 else end + len(tag)
            out.append(sql[i:end])
            i = end
        elif sql.startswith("--", i):
            j = sql.find("\n", i)
            i = n if j == -1 else j
        elif sql.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if sql.startswith("/*", j):
                    depth += 1
                    j += 2
                elif sql.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            i = j
        else:
            out.append(c)
            i += 1
    return "".join(out)
