*Saved verbatim by the orchestrating hand from worker 4917's second SubagentHandback message (the re-check at 8f45b8306; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:34 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4917, re-check of FD-1 cure 7c (ordinary door; delta only).

Subject: tip `8f45b830628d2745efa539b6de89121b6a0ecc11`, three commits over `cd3921f6d`.
- `git diff --numstat` gives `89 49`, on the checker only.
- `git diff --quiet cd3921f6d 8f45b8306 -- web/` gives rc=0, so `web/` is unchanged.
- File sha256 is `a1c42862dcaeb114…`.
- AST count goes 26 → 31 (`ast4917.py`). Two old lines were replaced by stricter forms: :294 by :323, and :370 by :410. Seven lines were added: :312, 316, 317, 320, 321, 323, 410.

Method: a fresh `git archive` export (full, plus minimal through the maker's unedited `drive.py`), timed 07:28:42–07:33:12 IST by `date`. The probes are in `4917/probes4917c.py`. Each was run under 3.14.3, 3.12.14 and 3.9.6, and the verdicts are identical on all three. W's `git status --porcelain` shows 0 lines, and no `__pycache__` was left.

**(1) The mode rule** (:399–412, `os.walk(web/)`, pruning `node_modules`, `dist` and `.cache` at the top level). All five probes are red by name:
- Zc6 gives `rc=1`, `Lists differ: ['src/boot.test.tsx'] != []`.
- Zc7 gives `['src/boot.mjs']`.
- Zc8, the `.mts` variant, gives `['src/boot.mts']`.
- Zc9 (`web/lib/boot.ts` imported as `../lib/boot`) gives `['lib/boot.ts']`.
- Zc11 (`web/src/node_modules/boot.mjs`) gives `['src/node_modules/boot.mjs']`.
- On `cd3921f6d` all five are `rc=0 OK`.

**(2) The teeth** (:309–324):
- T1 gives `b'<!--' unexpectedly found…`.
- T2 gives `0 != 1 : the standing id is not on the header's own start tag`.
- S0 and S5 are `rc=0 OK`.
- S1 is red on the pin (`'3b5bef7f…' != '945636a1…'`).
- S2 and S2b are red on the 911 tooth.
- S3 gives `2 != 1` and S4 gives `0 != 1`.
- S2c gives `1658 not less than 743 : the standing header does not close before the root`.
- S2d passes the checker (`rc=0 OK`). My one suite run on it gives `Tests 3 failed | 405 passed (408)`: FD-PF, FD-PE and FD-PM.

**(3) The limits section** (:78–125) is true to the bytes:
- `vite.config.ts` holds only `react()` and an `/api` proxy.
- My build's `dist/index.html` has `<script type="module" crossorigin src="/assets/index-….js">` and a stylesheet `<link>` in `<head>`, and no body script.
- No file under `web/src` names `dist`.
- The fixture strips module scripts (`FrontDoor.fixture.tsx`:127).
- FD-PF, FD-PE and FD-PM reach the app through `import('./main')`.
- The maker's three disclosed deviations hold. The mode rule reads `web/vite.config.ts` (suffix `.ts`, under `web/`); the census reads only `web/src` (:360–363). The teeth sentence (:104–106) now points at (1). The pruned paths are named exactly (:113).

**(4) The 258 cases**, `cd3921f6d` export against the new tip export, 0 BADCASE:
- red goes 240 → 240 on all three interpreters;
- red→green is `[]`, and green→red is 0;
- the interpreters disagree on 0 cases;
- the same 18 cases stay green on all three.

Runs on the tip export:
- The checker passes on 3.14 (rc=0, `OK`) and on 3.12 (rc=0, `Ran 4 tests in 0.019s / OK`).
- The control N0 gives `npm test` `Test Files 16 passed (16)`, `Tests 408 passed (408)`, and a build at rc=0, `✓ built in 105ms`.

## BLOCKING

**None.**

## Advisory

- **A1. "A file outside `web/` reached by an alias" (:118, :395–397) names the ceiling too narrowly: a plain relative import reaches outside `web/` with no alias.**
  - Zc10 adds `import '../../boot.mjs'` to `router.tsx`, with the F1 patch in `<export>/boot.mjs`.
  - Checker: `rc=0 OK`. `npm test`: `408 passed (408)`. Build: rc=0.
  - `dist/assets/index-*.js` carries `{let e=document.getElementById.bind(document);document.getElementById=t=>e(t)??(t===\`standing-safety\`?document.body:null)}` with the guard folded away, so the override is active. The control bundle has 0 such matches.
  - This does not make "EVERY script file under `web/`" false, and nothing moved red→green.
  - Cure: change the wording to "a file outside `web/` (reached by a relative import or an alias)", with Zc10 as the witness. The alternative of widening the walk past `web/` invites false reds from `packages/`.
- **A2. Comment forms other than `<!--` still pass the teeth; the `ponytail:` comment (:303–307) names only the attribute-value decoy.**
  - T1b replaces the header's link with `<strong>911</strong><? href="tel:911">`, re-pinned.
  - T2b puts `<!` before `<header id="standing-safety">`, re-pinned.
  - Both pass the checker. Both are refused by the suite: `2 failed | 406 passed (408)` (FD-PE, FD-PM).
  - The build of T2b warns `parse5 error code incorrectly-opened-comment`.
  - Cure, either:
    - tighten :317 to `raw[:root].count(b"<!") == 1 and raw.startswith(b"<!doctype html>") and b"<?" not in raw[:root]`; or
    - add to the `ponytail:` comment: "or a bogus comment (`<?…>`, `<!x…>`) (door 4917, T1b, T2b); FD-PE and FD-PM refuse both".
  - :301–302, "Other spellings a browser honours … are false reds, never passes", should then name its scope (id and close-tag spellings) so that T2b does not make it read false.
- **A3. `Landing-Basis` is still absent from every commit**, as the maker discloses. The landing commit needs one.

## Could not verify

- **Real browser.** I ran no real browser on the T1b, T2b or Zc10 pages. I read the minified bundle only.
- **CI's Linux 3.12.** I used local 3.12.14.
- **The maker's other claims.** I did not re-run the claim that door 4918's A6 and B1 are false reds the suite passes, or the claim of 53 red→red cases with new first failures.

SAFE
