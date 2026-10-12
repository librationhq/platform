*Saved verbatim by the orchestrating hand from worker 4912's fourth SubagentHandback message (the prose round; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:36 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

The prose round is committed as `683fe6269ddef857511c48f017d3bb5819784e8e` on `claude/fd1-web-4912`, built on `8f45b8306`. It changes comments only, and `ast.dump` of the checker equals `8f45b8306`'s (`True`).

**Commit:** numstat `17 6 packages/spine/tests/test_member_surface_floor.py`; file sha256 now `4bc06a6c9dddbcb2`.

**Proof:**
- `git diff` showed no changed line outside comments before the commit.
- Checker on 3.14.3: exit 0, `Ran 4 tests in 0.021s` / `OK`.
- Checker on 3.12.14: exit 0, `Ran 4 tests in 0.018s` / `OK`.
- `git status --porcelain --ignored` shows only `web/.cache/`, `web/dist/` and `web/tsconfig.tsbuildinfo`; there are 0 tracked changes.
- Nothing pushed.

**The four wordings:**
1. **4917 A1.** "A file outside `web/` reached by an alias" now reads "a file outside `web/` (reached by a relative import or an alias; door 4917, Zc10)". It is changed in the limits section and in the mode rule's `ponytail:`.
2. **4917 A2.** The teeth's `ponytail:` gains a line: a bogus comment (`<?…>`, `<!x…>`) also passes the teeth (T1b, T2b), and FD-PE and FD-PM refuse both. The "false reds, never passes" sentence is now scoped to spellings of the id or the close tag.
3. **4918 A1.** Both the limits section and the `ponytail:` now name two unread routes:
   - a source under the pruned `web/dist` or `web/.cache` reached by a relative import (ND), which needs a tracked file there;
   - a symlinked folder under `web/`, which `os.walk` does not follow (SL).
   I measured `git ls-files web/dist web/.cache | wc -l` at 0 myself.
4. **4919 A1.** "a config file" now reads "`.env*` files, or a config's `mode` or `define`", in both places.

**Kept:** every existing sentence, changed only where it was false.

**Not done:** I did not re-drive Zc10, T1b, T2b, ND or SL; the wording cites the doors' measurements. The commit message has no `Landing-Basis` line.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7 revert --no-edit 683fe6269ddef857511c48f017d3bb5819784e8e`

**Branch sha pushed:** none. The local head is `683fe6269ddef857511c48f017d3bb5819784e8e`.
