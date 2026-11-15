*Saved verbatim from the report of door 9017 on F-3; nothing below this line is added or removed.*

# F-3 bypass door — source-only follow-up on register v3 and isolated apply

2026-11-12 IST. This adds to `INTERIM.md`; it does not rewrite that earlier snapshot or issue a final one-word verdict. No Docker, test, build, product edit, commit, push or board action was performed here.

## Register cure

I read `MAKER-ADDENDUM-REGISTER.md`, `source-sha256-v3.json` and the complete current REG-1 entry 55. All ten v3 source digests independently match the current candidate bytes. The register digest is `c06b63911892a27f4bd6d6f5bc3596367cc024c9432cb54ab4bb968795cb547a`; the other nine match v2. The entry now names an `unattended` landing basis, both pending ordinary and bypass report paths, the fact that no SAFE or green gate has yet issued, and a reversal path that removes code and witnesses together while retiring a landed table only through a new forward migration. **Earlier finding B1's missing-field claim is cured at the source level.** Final review must still check that the actual reports, basis commit and generated carry record match those named paths. The disclosed synthetic-flag bypass, no-consumer scope and provisional migration number remain as before.

## Isolated db-apply wrapper review

I read `units/9002/evidence/run_apply_isolated.py` and checked every actual Docker/container call in the pinned `db/apply_harness.py`. The wrapper hashes all ten paths before import, checks Docker daemon availability, refuses an existing exact `spine-scratch-pg-9006-f3` name, imports the pinned file by its path under a non-`__main__` module name, verifies the original `CONTAINER` value, then changes **only** that module global before `main()`. The import has no top-level harness call; `main()` is under its `__main__` guard.

The harness's `psql()` Docker exec, readiness exec, direct exec at its later probe, initial `docker rm -f -v`, `docker run --name`, and final `docker rm -f -v` all take `CONTAINER`. Docker info, image inspect and image pulls use no container name. I found no hard-coded second scratch name and no altered assertion or omitted probe. The migration list still derives from the harness file's own directory, so importing through the wrapper does not change which SQL it applies. This is a **static coverage reading**, not an observed apply result.

**Residual ownership race:** the wrapper's absent-name check and the harness's unconditional initial `docker rm -f -v` are separate Docker calls. A different process that claims this same exact unique name between them could be removed. No such competing process was observed or tested here. The unique 9006/F-3 name and preflight check substantially narrow the risk, but the wrapper does not make that check atomic. If the owner needs an absolute no-delete guarantee against that race, remove or replace the harness's initial unconditional removal in the isolated execution path before running it; that would need its own source/coverage review. I make no claim that this race has happened.

The maker reports `test_operator_roles` 7/7 green separately on Python 3.12 and 3.14 after two recorded environment failures before test bodies. I have not independently inspected or adopted the terminal logs in this follow-up; the other eleven targeted modules and isolated apply were pending at the maker addendum's timestamp. Final bypass judgment remains withheld pending their evidence and final source bytes.
