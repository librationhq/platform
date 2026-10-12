*Saved verbatim by the orchestrating hand from worker 4919's second SubagentHandback message (the re-check at 8f45b8306; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:30 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR FD1-o re-check: cure 7c, ruling 123 (worker 4919)

Cure 7c changes no bound bytes and leaves my answer NO on both halves; the verdict is SAFE.

**Subject.** Tip `8f45b830628d2745efa539b6de89121b6a0ecc11` adds three commits over `cd3921f6d` (`d840e84f0`, `b97e7e0f2`, `8f45b8306`). Only the checker changed: +89/−49 (`git diff --stat`). The branch against `a2eed0dfb` is **+1342/−155 over 16 paths** (`--shortstat`), not +1391.

**1. The pins and the web blobs are unchanged.**
- The two pins in the checker are identical to cure 7:
  - `_INDEX_SHA256 = "945636a1…e4fc"` (:257)
  - `_MAIN_SHA256 = "8f20baed…4c14"` (:262)
- These five web files have the same blob at both tips:
  - `index.html` `2bfb69ff`
  - `main.tsx` `77970fb9`
  - `vite.config.ts` `74fc8729`
  - `SafetyLine.tsx` `165b5eaf`
  - `router.tsx` `255fa4f7`
- `git diff --stat 0bd5164df 8f45b8306 -- web` printed nothing.
- A `git archive` export of the tip runs green: "Ran 4 tests … OK", rc=0 (taken with `${pipestatus[1]}`).

**2. The new limits sentences are true to the bytes.**
- "React plugin and a dev proxy, no HTML plugin" matches `vite.config.ts:6–11`.
- "hashed module script and a stylesheet link in `<head>`" matches `dist/index.html:7–8`. That file was rebuilt at 07:25 and has the same two lines as the 06:53 build.
- "runs once parsing ends" holds: the injected tag is `type="module"` with no `async`.
- "only the mode rule below reads it" holds: the `os.walk` over `web/` picks up `vite.config.ts` by its `.ts` suffix.
- The newline sentence states my A5 correctly.
- On provenance: the maker's report (`M-FD1-7c…:86`) says the 06:53 `dist` was its own round-2 build. I accept that as the maker's word; I cannot attest it.

**3. Does the delta change my ruling-123 answer? No, on both halves.**
- **No unreviewed bytes bound.** The delta binds no new bytes: both shas and every web blob are unchanged.
- **No weakening.**
  - **The teeth.** The tel:911 check now runs inside a span that starts at `<header id="standing-safety">`. Five checks are added: the start-tag count, the root exists, no comment before the root, the header is closed, and it closes before the root. Every one is a byte search over `index.html` alone. They are constant while the pin holds and only add refusals on a re-pin.
  - **The mode rule** used to read the non-test `.ts/.tsx/.js/.jsx` files under `web/src`. It now reads every `.ts .tsx .js .jsx .mts .cts .mjs .cjs` file under `web/`, tests included. Only the top-level `node_modules`, `dist` and `.cache` are skipped, so everything it read before is still read.
  - Nothing is removed. The added `import os` is used only by the walk.

**4. The two register lines, redrafted for the tip.**
- "**Bound bytes and review of record (tip `8f45b8306`, branch +1342/−155 over 16 paths):** `web/index.html` sha256 `945636a10c8c7889d7dae1734f5142a3c51edf0a97b224e31864583be180e4fc` (1,742 bytes, blob `2bfb69ff`, from `a224c9e10`). Lines 1–17 and 38–40 were reviewed by the Codex product door over Codex `17aecbdb` (r1, plus the r2 href delta checked by inverse replacement). Lines 18–37 were reviewed by DOOR-FD1-a (4851) at :36–37 and :45, SAFE at :181. `web/src/main.tsx` sha256 `8f20baeda094060fb4b62a0b1274cf4b8f2485f993f8066ccf659486ac314c14` (647 bytes, blob `77970fb9`, unchanged since `d4d2a3e88`), cleared by DOOR-FD1-d at :45 and :79."
- "**Price and revert:** every later edit of either file is red at the hashes in `test_member_surface_floor.py` (`_INDEX_SHA256` :257, `_MAIN_SHA256` :262, asserted at the end of `_assert_the_always_line`). Such an edit lands only as a ruling-64 re-pin: an ordinary door on the new bytes, plus a second door under ruling 123. Revert: `git revert` of `be16fd47a..8f45b8306`, which restores cure 6's skeleton model over the same bytes."

## BLOCKING

**None.**

## Advisory

- **A1. The limits section's "Not caught" list still names "a config file", which is now partly untrue.**
  - The `.ts/.mjs` vite configs are read for the two tokens. What still passes is `.env*` files, a config's `mode` or `define`, and other spellings.
  - Cure (words only): replace "a config file" with "a config's `mode` or `define`, or `.env*` files".

## Could not verify

- I did not build. I did not run the sabotages behind the new teeth (doors 4917 and 4918 hold those). I did not check which hand built `dist`.
- Footprint: I wrote only in my scratch directory `…/scratchpad/4919/`, and it holds no `__pycache__`. The worktree's `git status --porcelain` shows 0 lines, and HEAD is `8f45b8306`.

SAFE
