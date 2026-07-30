# Counsel brief — three questions from Libration (prepared 2026-07-28)

**From:** the founder, Libration (solo founder; pre-launch; no live
customers, no real person-data — everything below concerns a system in
build whose legal posture is being set BEFORE first deployment).
**Context in one paragraph:** Libration is building a campus continuity
platform for universities: people report campus problems (a broken
elevator, a water outage), an AI-assisted pipeline structures the report,
deterministic rules compute who is affected, **named humans approve every
outbound notification**, and a tamper-evident audit log proves what was
sent, to whom, and what was known when. Every decision of consequence has
a named human owner; the system's governing covenant and engineering
constitution are written documents we can share under NDA. Nothing is
live; these questions shape contracts and architecture now so they are
never retrofitted under pressure.

---

## Question 1 — The conditioned lawful-disclosure channel (our "F-005")

Our covenant promises reporters that their identity is structurally
shielded (visible only to a designated shield officer, never to the
implicated chain of command). We have provisionally ruled that this
promise operates **subject to lawful process**: a valid subpoena, court
order, or legal obligation can compel disclosure through a single
conditioned channel, with (a) the reporter notified unless notice is
itself lawfully barred, (b) the disclosure recorded permanently in the
audit log, and (c) the protection snapping back to full strength the
moment the compulsion ends.

**We need:** (i) the correct legal framing of that carve-out for
US-based universities (public and private — FERPA institutions;
state-actor considerations for publics); (ii) whether the
notify-the-reporter default creates exposure (e.g., under sealed
process/gag provisions) and the right conditional language; (iii)
whether any state whistleblower or anti-retaliation regimes impose
stronger duties than our design assumes; (iv) draft-ready contract
language for the campus agreement that states the channel honestly.

## Question 2 — Data-retention clock values

Our schema enforces per-class retention clocks from the first migration
(content is cryptographically shredded on expiry; audit hashes remain).
Engineering seed values, set pending counsel, include: report content —
institution's schedule · reporter identity — life of the case + schedule
· device/location/EXIF intake metadata — days-scale · declared
accessibility dependencies — until revoked or membership ends · AI run
records — bounded audit schedule · identity-proofing evidence —
verify-and-discard (never stored past the session; outcome retained
days-scale). Deletion pauses under legal hold or active-litigation
discovery and resumes after.

**We need:** ratified values (or ranges) per class for US higher-ed
customers, checked against FERPA record obligations, state retention
statutes for public institutions, Clery-adjacent record duties, and
litigation-hold best practice — plus confirmation that
crypto-shredding-with-hash-retention satisfies "destruction" where a
statute requires it.

## Question 3 — The physical-actuation gate

We have permanently reserved (defined, never activated) a future
capability class in which the platform could directly actuate campus
physical systems (e.g., commanding a door unlock during an emergency
egress). Activation is barred until ALL of: the founder's personal
approval · an independently ratified safety case · counsel review · an
external technical witness seated and attesting · the campus's own named
authority owning the physical act.

**We need:** the liability framing if that gate ever opens (duty of
care, product-liability posture, the campus-authority indemnity shape),
and whether the "campus's named authority owns the physical act"
requirement is the right legal anchor or should be strengthened.

---

**Timing:** Question 1 gates a governance ceremony we want to complete
promptly; Questions 2–3 shape build-phase schema and contracts. A call
plus written answers is ideal. Reference documents (covenant, data
governance, architecture excerpts) available under NDA on request.

---

*Added 2026-07-30 (D-074):*

**4. The ceremony ask (30 minutes, one-time).** Under our governance design,
the platform's checkpoint-signing key is minted at a witnessed ceremony —
two-person control for a solo company. We ask you to serve as the named human
witness for that single ceremony (target: before build week 12): you observe
the key generation, confirm the recorded transcript matches what you saw, and
sign a one-page attestation. Professional witnessing, not technical work.

**5. Name and IP housekeeping (standard).** (a) A trademark/name clearance
check on "Libration" before the first pilot signs — our own record calls the
name a one-way door at that point; (b) confirmation the company entity owns,
on paper, the repositories, the domain, and everything authored to date
(founder + AI output) — a standard assignment if anything is loose.
