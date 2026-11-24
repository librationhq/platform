# The design rounds of 22 November 2026: reference, not product

Kept so that the founder's choices of 24 November 2026 have their sources on GitHub and not on one machine.

- `member/`: round #507, the member's pages. Three variants, the brief, the three judges' reports and the choosing sheet.
  **Chosen: variant 1, "The page is a letter", with the sheet's six grafts** (recorded on issue #507).
- `console/`: round #638, the console's missing screens. Three variants, the brief, the judges' reports and the choosing sheet.
  **Chosen: variant 1, "The room", with the sheet's eight grafts** (recorded on issue #638).
- `probe/`: the page used to prove a real browser engine drove the variants.

What this folder is not: nothing here is served, shipped or tested as product. The lanes that build the chosen variants bring
into the product only what they build, by ordinary changes. Sentences shown as `[his sentence: ...]` are the founder's to write.

What was changed when this copy was made, and nothing else:
- screenshots are left out (images; each variant's `states.html` regenerates them in a browser);
- absolute machine paths in notes and tools are replaced by `[scratch]` or `[home]`;
- the member round's deliberately failing floor fixture (`member/check/fixture-fail`) is left out, because it carries a
  telephone number and an address outside the fictional register on purpose, and the repository's fictional-data test
  rightly refuses them on any branch; the tool's passing fixture is kept;
- one invented address in console variant 3 is moved into the fictional register's domain, and one screenshot's file name
  that the same test reads as an address is written out in words.
