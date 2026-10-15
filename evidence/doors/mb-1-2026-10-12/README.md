# `evidence/doors/mb-1-2026-10-12/`: the doors on MB-1, carried under rule 38

*Written by maker 5092 on 2026-10-14, for MB-1's landing package, beside a stand-in of main after STAGING-1. The landing carries the door reports its texts quote or whose verdicts they state (rule 38, `exchange/STANDING_AUTHORITY.md:158`).*

**What these files are.** Five door reports on MB-1, the receipt's door, and two reports of this package's banner door, door 5126: its round-1 refusal and the report the window copies at run time. Maker 5080 built MB-1 on branch `claude/mb1-recut-5080`: round 1 at `98d3f142b`, round 2 at `db89321a7`, which is the tip that lands. Each report is a **check**, made by an agent that built none of what it judged.
- Six files are byte-equal (`cmp` exit 0, checked by the window as it copies) to the files of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/` and its `journeys/` directory in its session checkout (branch `claude/libration-phase-1-784211`).
- One file, `DOOR-MB1-b-5088.redacted.md`, is a labelled copy. Its first line names the original and its sha256, and says what it replaces: the one span in the original that the person-data guard refuses, an email address the guard's register does not admit. Nothing else differs.
- Nothing in the byte-equal files is changed. Each file's own first line says how it was saved.

| file here | door | what it judged | last line | sha256 (16 hex) |
|---|---|---|---|---|
| `DOOR-MB1-a-5087.md` | ordinary door 5087, round 1 | `claude/mb1-recut-5080` at `98d3f142b` | SAFE | `8decc157c99763fe` |
| `DOOR-MB1-a-r2-5087.md` | ordinary door 5087, round 2 | `98d3f142b..db89321a7`; for ruling 123, journey 1's bytes at `3daaecf5…` | SAFE | `cd1bc5fa6a08d0ce` |
| `DOOR-MB1-b-5088.redacted.md` | door 5088, rulings 123 and 64(b), round 1 (labelled copy) | `claude/mb1-recut-5080` at `98d3f142b` | REFUSED | `0bd08f852be3d2cd` |
| `DOOR-MB1-b-r2-5088.md` | door 5088, rulings 123 and 64(b), round 2 | `98d3f142b..db89321a7` | SAFE | `ff86250b9b87fb1c` |
| `DOOR-MB1-banner-5113.md` | banner door 5113 | this landing's earlier package, staged on `659efeedd` with 41 paths, the rulings file among them | REFUSED | `38d7cabb6f2d258b` |
| `DOOR-MB1-banner-5126.md` | banner door 5126, round 1 | this package as its round 5 left it | REFUSED | `94c8b05d064a0c2f` |
| the banner door's report, named in the banner | banner door 5126, the round the banner names | this package as the round the banner names left it | SAFE | measured by the window when it copies it |

The window refuses unless the banner door's report ends `SAFE`, and unless every other file here is at the sha256 above.

**What a reader may conclude, and what not.**
- **The signatures the landing rests on are door 5087's round 2 and door 5088's round 2, both on `db89321a7`.** Door 5088's round 2 answers ruling 123 NO: the instrument is not weakened.
- **These are checks on the branch tip, not on the landing commit.** The landing merges `db89321a7` onto main. The branch's paths other than the register, the map and the stranger-source contract carry the tip's blobs. The register is main's whole and then the branch's 203 lines; the map is regenerated; the contract takes each digest from the side that moved it. No code door read those three on this base, nor the ledger's evidence-cell addition, the READMEs or the labelled copy's first line. The banner door read the resolver, and the join, the map's hunks and the contract's merge as made on a stand-in of this base, and read the ledger change, the READMEs and the labelled copies' first lines as they land; the window asserts the register, the map, the contract and the ledger on this base when it runs.
- **Three refusals are carried as history.** Door 5088 refused round 1 and signed round 2 after their cure. Door 5113 refused the earlier landing package; the landing message says how this landing answers each. Door 5126 refused this package's round-5 texts and read the cure in its round 2; the landing message names the advisories it left and why.
- **Each report lists what it could not verify, and that stands as written.**
- **Three carried files name this machine's account in a path:** `DOOR-MB1-a-5087.md` once, and two maker reports in `evidence/makers/mb-1-2026-10-12/`. The class is already on main under `evidence/`. The window does not check the banner door's report for it.
- A door's verdict covers what it read. It is never a verdict on the landing commit. The gate and CI judge that.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s `pii.py`) returned `[]` for each file here and for this README, with or without the `_COMMIT_TRAILER` exemption, and the window runs it again over each file as it copies: on the raw text for this README and for the banner door's report, and on the text net of the one trailer address for the rest.
