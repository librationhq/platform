# Current-episode binding proposal — 2026-09-14

Separate from the campus action candidate. No schema or posture source edits have been made. This is a concrete design for review under the existing authority; it is not an enactment, migration, or complete implementation verdict.

## Available evidence and unavailable evidence

0068 makes switch `version` advance and stamps `updated_at = now()` on every update. 0083's BEFORE guard permits real state transitions only and gives the campus row its exact actor/reason. The AFTER trigger creates exactly one immutable episode on a landed flip, reading that row for the campus and local actor/reason settings for the global scope. No episode contains the corresponding switch version and neither switch holds its episode ID. An immutable episode's `at` is transaction start, not a causal link. 0093 assigns insertion sequences to future rows, but its legacy rewrite does not recover old insertion order. The current schema therefore supplies complete current campus attribution, but no complete global current-episode identity.

## First-best complete direction

Keep the existing immutable history and transition semantics. Extend the same AFTER transition mechanism that inserts the actual episode to capture its `RETURNING episode_id` and atomically maintain one current pointer per scope, including the switch version observed by that trigger. A small sidecar pointer table avoids a second UPDATE of the switch (which would currently and correctly trigger the no-act refusal/version bump). It needs:

- one unique scope identity, distinguishing the singleton global scope from each tenant UUID;
- the actual episode ID, the matching switch version, and matching scope/tenant identity;
- a reference to the immutable episode plus checks/reader validation for its scope, tenant, and action;
- explicit tenant isolation and global publication consistent with the already reviewed public global episode boundary; the new table's schema census and grants must be separately reviewed;
- ownership by the schema transition, with no application convenience endpoint that writes pointers independently.

The schema transition either inserts the episode and updates its current pointer together, or neither survives. Keep `at` untouched. A same-statement read joins the switch to its pointer and pointed episode, accepts attribution only if version/scope/tenant/action match, and keeps the exact fence predicate and global precedence. A later lift points to its actual unfrozen episode while the standing open posture displays no live thrower. A later real freeze establishes a new exact current pointer. This preserves all existing human authority and never lifts/rethrows a switch for migration convenience.

Backfill may claim exact identity only from independently trustworthy evidence. Under the current recorded schema alone, a matching legacy row does not establish universal causality: direct episode insertion is a disclosed existing authority ceiling. Use an explicit unknown legacy pointer where proof is absent. A currently frozen campus can still display its directly bound current row actor/reason with a truthful distinction from exact episode identity. An unknown frozen global attribution must be displayed as unavailable until an actual subsequent flip establishes the pointer, without manufacturing a human, reason, time, or prior act. A release requiring every old freeze to have an identified episode is not achievable merely by sorting existing rows; it needs a separately authorized source of causal evidence or an explicitly accepted unavailable state.

Acceptance package: old-transaction-start later flip in both scopes; same-transaction freeze/lift/rethrow; restored pre-0093 tied rows and arbitrary sequence backfill; current absent/invalid/mismatched pointer; failed pointer update rolling back the flip and episode; non-flip refusing without pointer movement; tenant/global isolation and global precedence; concurrent ordinary posture reads returning one coherent snapshot; preservation of episode immutability and raw reason/time; fresh and legacy upgrade paths. All supported SQL writers must inherit the AFTER-trigger binding. No claim extends to an arbitrary privileged actor changing or bypassing the schema.

## Smaller bounded correction with explicit unavailable attribution

A smaller reader change can use the current campus row directly for campus attribution, and filter global candidates by the current global row's `updated_at` while preserving 0093's `at DESC, episode_seq DESC` ordering within that set. Read the fence, current switch inputs, heartbeat, and attribution in one SQL statement snapshot. Existence of multiple candidate global episodes must not silently become certainty through the tie-break. If no trustworthy unique current global binding can be established, return an explicit attribution-unavailable state and render exactly that limit. This improves truthful representation immediately but does not provide complete episode identity or a durable navigation receipt. It requires a small response/consumer wording decision because existing `None` copy says “no episode recorded,” which is false for an ambiguous record.

A timestamp filter alone, with no unavailable representation and no snapshot correction, is not the complete cure. The main freeze binding candidate intentionally includes neither a hidden reader fix nor schema expansion. Its exact per-request episode result is sound under its scoped writer protocol; its nested existing posture retains this separate known dependency.
