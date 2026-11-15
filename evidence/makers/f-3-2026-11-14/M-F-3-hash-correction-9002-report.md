*Saved verbatim from the report of maker 9002 on F-3; nothing below this line is added or removed.*

# Correction to F-3 maker report

Recorded 2026-11-11T18:42:03.832910Z. This is a correction to `MAKER-REPORT.md`, which remains preserved as written.

The migration row in its exact changed-path SHA-256 table was transcribed incompletely: it has 50 hexadecimal characters. The SHA-256 of the current bytes of `platform-f-9002/db/migrations/0135_the_campus_seats_its_roles.sql` is `ae4640eb60312d17d629765cfb270627c09b3a3d7bb4cfe2e603173d4b4feafb`. The other nine rows were checked against current bytes and match the maker report. `source-sha256.json` was generated from the bytes of all ten paths, validates each digest is 64 hexadecimal characters, and is the binding manifest for review. No product source or test was changed for this correction.

At this record's exact UTC time, F-1's START at `2026-11-11T13:08:20.113381Z` was 5:33:43.719529 old. Root reported three units outside main; that count is attributed to root and was not re-derived here. No F-3 runtime tests, commit, push, pull request, or landing occurred in this correction.
