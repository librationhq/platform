*Saved verbatim by the orchestrating hand from worker 4919's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:01 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR FD1-o: second door under ruling 123 over FD-1 cure 7 (worker 4919)

**Subject.** `claude/fd1-web-4912` @ `cd3921f6d`. The cure-7 delta over `0bd5164df` is one path: `test_member_surface_floor.py`, +81/−176 (`git diff --stat`). The branch against `a2eed0dfb` measures **+1302/−155 over 16 paths** (`--shortstat`). The maker's "+1275/−155" is the figure at `3869bdd17`, not at the tip. **Charge:** ruling 123 (`exchange/RULINGS_2026-09-30.md:15–17`), "does this bind unreviewed bytes or weaken the instrument?"

## Mandate

**1. Which bytes are bound, and were they reviewed? Both files: reviewed.**
- Blob `2bfb69ff` is 1,742 bytes and its sha256 is `945636a1…e4fc`, which equals `_INDEX_SHA256` (checker:244).
- `git log a2eed0dfb..cd3921f6d -- web/index.html` lists two commits: `d4d2a3e88` (blob `bf209773`) and `a224c9e10`, which introduced `2bfb69ff`. It is not main's blob (main has `fcbec629`). The same blob sits at `f2c1efb4`, `30fc3379` and `0bd5164df`.
- I diffed the page in Codex's worktree (`/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform`) at commit `17aecbdb` (866 bytes, sha256 `6c87f476…`) against the bound page. The only hunk is `18c18,37`.
- **L1–17 and L38–40** (head, header, script tag) were reviewed by the Codex product door. At `CODEX-FD1-PRODUCT-AND-CAPTURE-INDEPENDENT-VERDICT-2026-10-02.md:11` (in the `claude-continuation-20260923` worktree) it says: "`web/index.html:9–17` places the telephone/help anchors and draft status outside React's root". Its :5 says: "I independently reviewed all six complete product files". DOOR-FD1-a:36 says: "The standing header (lines 9-17) sits outside `#root`, with `tel:911` and `tel:555-0199`." DOOR-FD1-d tabulates this at :77.
- **L18–37** (the fallback) was reviewed by DOOR-FD1-a. At :37 it says "`#root` (lines 18-37) holds a `<main>` (lines 23-36) before the module script at line 38". At :45 it quotes the fallback's full text, at :169 (A8) it reads the comment, BLOCKING is `**None.**` at :151 and the verdict is SAFE at :181. These were reads of the bytes, not "the page the model passed".
- **`main.tsx`** is blob `77970fb9`, 647 bytes, sha256 `8f20baed…`, equal to `_MAIN_SHA256` (:249). It has not changed since `d4d2a3e88`. DOOR-FD1-d clears it at :45 and :79. I also read all 17 lines myself.

**2. The bound page, read whole by me.**
- **Head:** title "Report a campus issue · Libration (dev)" (:6). Nothing else.
- **Header** `#standing-safety` (:9–17), a direct child of `<body>`:
  - `role="note"` with "Emergency guidance";
  - three links: `tel:911`, `tel:555-0199` shown as "555-0199 (demo)", and `/emergency-help`;
  - the text "This page never waits on AI for an emergency.";
  - "DRAFT, not locked";
  - an empty `role="status"` live span.
- **`#root`** (:18–37):
  - an HTML comment (:19–22);
  - a `<main>` with the h1 "If someone may be in danger";
  - links to `tel:911`, `tel:555-0199 (demo)` and Campus Facilities `tel:555-0100 (demo)`;
  - "DRAFT — not seated".
- **Script:** one tag, `<script type="module" src="/src/main.tsx">` (:38).
- **Numbers:** 911 is the real emergency number, as the product requires. 555-0199 and 555-0100 are in the fictional `555-01xx` range and each is labelled "(demo)".
- **Nothing that should not be served:** no credential, no real number, no external URL, no person-data. The comment holds no path. Its only issue is that it is an internal note (A3).

**3. Does the binding weaken the instrument? No.**
- At `0bd5164df`, all 14 removed assertions run over `raw = INDEX.read_text()` (:331) and `page = _Served(raw)` (:332).
- `grep` finds `_Served`, `_SKELETON` and `_VOID` nowhere else (:234, :242, :262, :287, :293, :345).
- The removed model therefore read no other file. Its verdict depended only on `index.html`'s bytes.
- For any input that leaves those bytes at `945636a1…`, every removed assertion evaluates the same constant page and returns the same result. The model refused nothing the pin admits.
- The new `modes` rule (:347–348, :370–372) refuses more.
- `_assert_the_always_line` (:273–379) has no early return, so the hash at :373 is reached whenever earlier checks pass. A failure earlier is red anyway.
- For inputs that do edit `index.html`, any byte changes the sha256, so the pin is red on every such input. It is also stricter on newlines: `read_bytes()` sees CRLF, where `read_text()` did not.
- I ran the module on a `git archive` export of the tip: "Ran 4 tests … OK", rc=0, captured with `${pipestatus[1]}`.

**4. Does it bind the right thing? Yes for content; the limits say where it stops.**
- The build is `tsc -b && vite build` (package.json:8). `vite.config.ts:6–11` has only `react()` and a dev proxy: no `build` options, no HTML plugin, no `define`.
- A `dist/index.html` was already in the worktree (06:53; tip committed 06:50; whoever built it, not me). Diffed against the bound page, it differs only by:
  - a hashed module script and a stylesheet `<link>` injected into `<head>` (lines 7–8);
  - the body `<script>` removed.
- The served `<script>` names vite's bundle, not `/src/main.tsx`. Everything else carries over, comment included. The server reads that file (`app.py:1649`).
- So the source pin is an honest proxy for every byte a member sees and for which entry vite builds. It is not a proxy for where the script sits.
- The limits section says the build output is outside both pins: "`dist/index.html` is vite's, not this file" (:108–110). It does not say the build moves the script into `<head>` (A1), and it names no unpinned config file (A2).

**5. The price and the record.**
- The file states the price: "every edit of either file, a lawful one too, is red by name and is re-pinned only by a checker change reviewed under ruling 64" (:86–87, :242–243). The failure messages say so too (:375, :378–379).
- Two lines the CHECKER_CHANGES entry needs:
  - "**Bound bytes and review of record:** `web/index.html` sha256 `945636a10c8c7889d7dae1734f5142a3c51edf0a97b224e31864583be180e4fc` (1,742 bytes, blob `2bfb69ff`, from `a224c9e10`): L1–17 and L38–40 by the Codex product door over Codex `17aecbdb` (r1, plus the r2 href delta checked by inverse replacement); L18–37 by DOOR-FD1-a (4851) :36–37, :45, SAFE :181; tabulated in DOOR-FD1-d :77–78. `web/src/main.tsx` sha256 `8f20baeda094060fb4b62a0b1274cf4b8f2485f993f8066ccf659486ac314c14` (647 bytes, blob `77970fb9`, unchanged since `d4d2a3e88`): DOOR-FD1-d :45, :79."
  - "**Price and revert:** every later edit of either file is red at `test_member_surface_floor.py:373–379` and lands only as a ruling-64 re-pin: an ordinary door on the new bytes and a second door under ruling 123. Revert: `git revert` of `be16fd47a..cd3921f6d`, which restores cure 6's skeleton model over the same bytes."

**6. The ruling-123 answer: NO.**
- Cure 7 binds no unreviewed bytes. Every line of the 1,742-byte page has a door of record that read it: the product door for L1–17 and L38–40, DOOR-FD1-a for L18–37. I re-read the whole page here. `main.tsx` is DOOR-FD1-d's.
- It does not weaken the instrument. All 14 removed assertions read only `index.html`, so on any input that keeps those bytes they are constant, and on any input that changes them the pin is red.
- One rule was added (`modes`). Nothing was dropped that a non-`index.html` input could reach.

## BLOCKING

**None.**

## Advisory

- **A1. The header comment says "no script runs before the header" as a fact about the served page, but it only holds in the source.**
  - The comment reads: "`<script type="module" src="/src/main.tsx">`, last in `<body>`, so no script runs before the header" (:92–94).
  - The built page moves the script into `<head>` (dist lines 7–8). It still runs after the header only because module scripts are deferred.
  - Cure: after :94 add "In `dist/index.html` vite replaces this tag with a hashed module script and a stylesheet link in `<head>`; it runs after parsing because it is a module, not because of where it sits."
- **A2. `web/vite.config.ts` is neither pinned nor read.**
  - A `transformIndexHtml` plugin or a `build.rollupOptions.input` could change the served page without touching `index.html`. This gap predates cure 7 (cure 6 never read the config either).
  - Cure: add `web/vite.config.ts` to the "Outside both pins" sentence (:108).
- **A3. An internal comment is now pinned.** The `ponytail:` comment at index.html:19–22 is law-bound and ships to visitors (DOOR-FD1-a A8, :169).
  - Cure: drop it at the next lawful page edit. It does not justify a re-pin on its own.
- **A4. The S2c ceiling at :284–288 has a one-line cure.**
  - Add `self.assertLess(i, raw.index(b'<div id="root"'), …)` after :293. It refuses the moved-header class (door 4906's B1) at the tooth itself, on any future re-pin.
- **A5. The pin is newline-sensitive.**
  - There is no `.gitattributes` (`check-attr` printed nothing). A checkout with `core.autocrlf=true` would read red: a false red, never a pass. CI runs `ubuntu-latest` (ai-code-gates.yml:42). The same is true of `_MAIN_SHA256` since cure 6.
  - Cure: name it in the limits section.
- **A6. Use the tip's numbers in the record.** The maker's +1275/−155 is `3869bdd17`'s. The record should carry the tip's +1302/−155.

## Could not verify

- I built nothing. The `dist/index.html` I read was built by another hand (06:53); its source is consistent with the tip but unattested. DOOR-FD1-a (:39) and DOOR-FD1-b (A6) measured the same build output at the same page blob.
- I ran no sabotages; doors 4917 and 4918 hold those. I did no real-browser run and no Windows checkout.
- Of the Codex product door I read only :3, :5 and :11. I did not re-derive DOOR-FD1-d's r1/r2 manifest chain. I verified only that Codex `17aecbdb`'s page hashes to `6c87f476…` and differs from the bound page in L18–37 alone.
- Footprint: I wrote only in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4919/`. No `__pycache__` was created there. The subject worktree's `git status --porcelain` shows 0 lines.

SAFE
