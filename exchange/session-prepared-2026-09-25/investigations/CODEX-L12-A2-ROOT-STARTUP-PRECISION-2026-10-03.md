# Root startup diagnostic precision — A2 preparation
T0/off cliff. In root's message to F, sentence punctuation added a full stop after the quoted native Git warning. F's frozen16527-byte preparation handback08e720be54ee5b44de0afcc80e698780f31754be422c055007c4b894b22e2181 reproduces that root-reported punctuation. The actual native stderr observed by root ended with `using /tmp instead` followed by LF, with no period. Full observed line:

```
git: warning: confstr() failed with code 5: couldn't get path of DARWIN_USER_TEMP_DIR; using /tmp instead
```

Native Git version exit0 and the nonempty warning remain the observed facts. This report corrects root's transmission, preserves the original handback and does not relabel reported text as a raw native capture. No source/input/projection/argv or future outcome changes. No rerun is required to correct this textual boundary; actual firing will retain its own native streams.
