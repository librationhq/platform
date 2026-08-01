"""U2's binding to the RATIFIED taxonomy release (§5.1).

§5.1's U2 row: "Issue type from the fixed taxonomy + `unknown` member",
gated "`unknown` or low confidence → triage_review".

**THE VOCABULARY IS DATA, AND THIS IS THE ONLY MODULE THAT READS IT.**
`contracts.py` carries `leaf` as a bare string and says why in its own
docstring: 0005 seeds 36 routing leaves + a non-routing `unknown` under
`issue-taxonomy/v0`, and a type that hardcoded them would be a second
source of truth for a vocabulary the release already owns. Then
`pipeline.py` hardcoded `leaf == "unknown"` anyway — the very second
source, one file over, deciding whether a card reaches a person. The
routing question is now ASKED OF THE RELEASE, so a release that marks a
different leaf non-routing moves the card with no code change. That is
the difference between reading data and quoting it.

**WHY `routing` IS THE RIGHT COLUMN TO ASK**, from the ratified source
rather than from the single `unknown` row that happens to carry it
today: taxonomy law 3 is "Owner is downstream — no team/vendor/contract
name in the enum; **the graph routes the class**". A leaf marked
non-routing is therefore one the graph cannot route to anybody, and
§5.1's own gate for that case is an operator. The atomic seams name
"`unknown` non-routing" as part of what ratifies together.

**WHY THE CHECK RUNS BEFORE THE SEAL.** `spine.ai_runs` is immutable at
rest (0007 R4). A leaf the release has never heard of, sealed under a
`step_completed` literal, is a permanent record of a classification
nothing can interpret. Law 8 is explicit that the only way a leaf is
ever re-read across a vocabulary change is its release — "changes are
releases: new version, migration map… **historical cards keep their
version**" — so the release rides U2's `input_refs`, and an off-release
leaf ABSTAINS as `invalid_output`, into the operator's inbox, which is
what §5.1 already prescribes for every other off-contract answer.

**THE RELEASE IS AN INPUT, NOT AN ANCESTOR.** It rides `input_refs` and
is deliberately kept out of `source_refs`: that column is X-2's shield
ancestry, resolved at READ time from every ancestor's CURRENT level, and
a release id has no shield level to resolve. The two lists were
identical until now only because nothing had ever distinguished them.

**AND THERE IS NO DEFAULT RELEASE.** Tenant release pinning lands with
tenant activation and does not exist yet. A module-level fallback would
seal a release id nobody chose into an unerasable row — the same P1 a
door already found in `model_for`'s silent `("fake-model", "v0")`. The
caller passes it or the call raises.
"""
from __future__ import annotations


def load_release(conn, release_id: str) -> dict[str, bool]:
    """leaf → does-it-route, for ONE ratified release. Raises if unknown.

    Returns the whole release rather than answering one leaf at a time:
    the pipeline asks it twice per card (is this leaf real; does it
    route), and a per-question round trip would put the taxonomy on the
    hot path of every step.
    """
    with conn.cursor() as cur:
        cur.execute("SELECT leaf, routing FROM spine.taxonomy_leaves "
                    "WHERE release_id = %s", (release_id,))
        leaves = {leaf: routes for leaf, routes in cur.fetchall()}
    if not leaves:
        # NOT an empty dict. An unknown release must not read as "no leaf
        # is valid" — that abstains every card in the system while
        # looking exactly like a quiet day.
        raise ValueError(
            f"no ratified taxonomy release {release_id!r} — releases are "
            "seeded by migration and ratified by the founder (D-058)")
    return leaves


def routes_to_a_team(leaves: dict[str, bool], leaf: str) -> bool:
    """Does the RELEASE say this class can be routed without a person?

    Defaults to False for a leaf the release does not carry: an
    unroutable classification reaching an operator is the fail-safe
    direction, and §5.0's rule for genuine ambiguity is that elevation
    fails safe.
    """
    return leaves.get(leaf, False)
