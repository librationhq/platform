#!/bin/bash
D=/private/tmp/claude-501/-Users-<user>-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4690
date
for s in m1 d1 m2 d2 m3 d3 m4 m4p d4 m5 d5 d5x; do
  python3 $D/sigma.py $s
done
date
