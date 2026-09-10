# `evidence/identity/` — how the door identity was proven, and what the flip replaced

These files are the record of phase 2 of the founder's 2026-09-08 order: the
GitHub App `libration-door` becoming the second identity every landing must
satisfy. They land under ruling 3 of 2026-09-05 (all of the campaign's evidence
lands in the repository) and carry **names, states, numbers and dates only** —
no key, no token, no secret value has ever been in any of them, and the window
that copies them refuses if anything key-shaped appears.

## What is here

- **`proof-run-<utc>.txt`** — the stdout of `prove-on-throwaway.sh`, one file
  per run. The script was designed for the founder's own shell (it needs the
  App's private key on disk); on 2026-09-10 he directed the hand to run it after
  his own three attempts stopped at its pre-flight — those three refusals are
  the three short records here, and `exchange/RULINGS_2026-09-08.md` item 8 says
  what that cost. It creates a private throwaway repository in the same
  organisation carrying the door exactly as on `main` and asks two questions:
  **Q1**, does an APPROVE posted with the App's own token and no judgement satisfy
  `required_approving_review_count: 1` and let the pull request merge; **Q2**,
  does the landed door workflow run and post a review under the App's identity.
  Q2 needs the harness's own credential in the proving shell — after the
  founder's ruling 10 of 2026-09-10 that is his subscription token, never an
  API key; the hand had none and must not take one through its session, so in
  every run here Q2 is **deferred to `platform`**,
  where the flip's pre-flight demands a verdict by the App before the flip. The
  fourth record is the run that answered Q1 **no** with `contents: read`; the
  fifth is the run that answered it **yes** with `contents: write`, the
  permission the founder then chose (item 9). The throwaway is deleted on every
  exit path. The script and its door reports live in the campaign directory
  under `build/identity/`; the scripts door refused the first two versions and
  cleared the later ones across twelve rounds, the twelfth on the flip's cure
  (`build/identity/doors/scripts-door-phase2.md`).
- **`proof-passed.marker`** — written only when Q1 read back `APPROVED` and the
  pull request merged, and Q2 either posted a review by the App or was deferred
  to `platform` as every run here was. `flip-protection.sh`
  refuses without it, and refuses on four live facts besides: the three secret
  names on the repository, an installation of the App on the organisation, the
  workflow on `main`, and at least one review the App has already posted on a
  pull request of this repository — the fact that also proves the installation
  covers it.
- **`protection-before-<utc>.json`** — the branch protection object of `main`
  as the flip read it, saved before the PUT. The PUT body was built from this
  file and restated every field as it was; the only addition was
  `required_pull_request_reviews` with `required_approving_review_count: 1` and
  `dismiss_stale_reviews: true`. Rolling back is `rollback-protection.sh`, which
  reads the parent protection object to say whether the rule exists, because
  the sub-resource GET returns a phantom object when it does not (measured
  2026-09-09).

## The flip, as it ran — two attempts, and the three JSON files here

The flip of 2026-09-10 took two attempts, and both are here because the record
of a refusal is part of the record. At **07:14:38Z** `flip-protection.sh` saved
the live protection object to `protection-before-20260910T071438Z.json` and
built its PUT body from that file; GitHub refused the body with **HTTP 422**
("More than one subschema in oneOf matched"). The reason is a shape, not a
permission: the GET returns the required status checks twice, once as the
deprecated `contexts` list and once as the `checks` list that carries the
`app_id` pin, and the PUT schema takes one form or the other. That refused body
is `protection-put-refused-20260910T071438Z.json` — the only file in this
directory that is a body GitHub did not accept, kept so the shape that was
refused can be read rather than described.

At **07:30:08Z** the script ran again with the status checks restated in the
`checks` form alone, saved a second object,
`protection-before-20260910T073008Z.json`, and that is the object the flip that
succeeded read and built from. The two saved objects are **byte-identical**
(sha256 `7fb0a2e1919aedcc8c487b100d7b3f80292f59c92aa158f25c6da35c685a26ca`), which
is the evidence that the refused PUT changed nothing on `main` between the two
attempts. Neither carries `required_pull_request_reviews`; the rule this landing
merged under did not exist when either was saved.

The body that GitHub *accepted* is not in this directory. The script writes its
PUT body to one fixed name, `protection-put.json`, which the second attempt
overwrote; only the refused body was preserved under a timestamped name by hand.
What the accepted body did is readable live from the protection object of `main`
and is stated in the banner of this landing.

## `harness/` — the records behind "no API key, ever"

The Q2 paragraph above says the harness's credential is the founder's
subscription token and never an API key. This directory is why. On 2026-09-10 he
was asked for an Anthropic key so the door could judge in CI and refused, and
the refusal is itself a ruling — item 10 of `exchange/RULINGS_2026-09-08.md`, in
his words: the door must judge through a harness on a subscription he already
pays for, with no per-token billing. These are the working records that ruling
produced. They are campaign records, not transcripts of the identity proof, and
they land here because the sentence they support is here.

- **`harness/DESIGN.md`** — the design written the same day, after research doors
  read the live documentation of both harnesses' GitHub integrations and a
  measurement door priced the API route. It recommends the Claude Code CLI as the
  judge with the App still posting, and records four other routes it does not
  take here — a Codex second opinion run locally in the ceremony (a later
  landing), Codex in CI on OpenAI's account-auth path, a separate Claude seat,
  and the official Action. Of the seat it says "the strongest independence money
  can buy here", and it is not taken because he ruled on the subscriptions he
  already pays for. It also says plainly what "independent" does not mean here:
  not independent of the founder's account or budget.
- **`harness/manifest-DESIGN.md`** — the design note of the landing immediately
  before this one, which taught the door to list gate captures by status, path,
  bytes and sha256 instead of inlining them. It is here because it is the reason
  this landing could be judged at all: the files in this package and the captures
  beside them exceed the door's diff cap, and a landing over the cap cannot merge
  under the flipped protection.
- **`harness/research/claude-code-github.md`** and
  **`harness/research/codex-github.md`** — two research doors of 2026-09-10, each
  ending `RESEARCH COMPLETE`, fetched pages only, every quote carrying its URL.
  Each carries its own list of what it could not verify: revocation of a
  `setup-token` token (no Anthropic page documents it, so rotation is "mint again
  and let the old one expire"); whether a pull-request-triggered judge is the
  "ordinary, individual usage" the limits page assumes; the per-plan Astra quota
  and the `codex exec` exit-code table on the Codex side, where the help-centre
  articles answered HTTP 403 to every fetch.
- **`harness/research/api-cost.md`** — the cost measurement, ending `MEASUREMENT
  COMPLETE`, and the record of a deviation it found: the brief's premise named
  the campaign's staged model rule, while `main` at the time still pinned another.
- **`harness/research/live-judgement.md`** and
  **`harness/research/live-judgement-report-142.md`** — pull request #142's real
  brief, run through the harness on the founder's own machine on 2026-09-10 with
  no API key in the environment, and the report that run produced. The harness's
  own JSON reported a notional API cost of $5.23 that the subscription did not
  bill; the report's last line is `RECORDS SAFE`. The same run showed two things
  the design then cured or recorded: the repository's own SessionStart hooks ran
  because the working directory was a clone (the judge named them and did not
  obey them), and a judge without tools cannot establish two of §4.7's six checks
  — recorded as an open item, not as a passing check.
- **`harness/research/probe-landed-argv.md`** — the argv the landed `tools/door.py`
  builds, derived from that file and run on a one-word prompt from an empty
  temporary directory; the harness answered from `claude-fable-5-1`.
- **`harness/research/probe-best-after-ci.md`** — **the served-model fact, and its
  hedge.** On the runner, under the one-year setup token, the door's model alias
  `best` served **Opus 5, not Fable**; two minutes later the same alias on the
  founder's keychain login served Fable 5.1. The note's own reading is that the
  headroom explanation ("Fable's weekly share spent") is the less likely one and
  the entitlement explanation — the setup-token path resolving `best` without
  Fable — the more likely one, and it says in its own words: NOT VERIFIED whether
  a setup token can reach Fable at all, because the run "cannot distinguish 'the
  token lacks Fable' from 'Fable was briefly unavailable to that request'". The
  experiment that settles it is one door run with the repository variable
  `DOOR_MODEL=fable`. Under the founder's ruling 7 the alias stayed within the
  rule either way — the most capable model that path could reach, at the
  second-highest effort — and the harness's own meta line in the review made the
  substitution visible, which is what the design promised. This file carries a
  marked redaction: the one GitHub review id it quotes is written with a middle
  dot after its fifth digit, because the tree's fictional-register guard reads a
  ten-digit run as a telephone number; a note under its title says so, and the
  original in the campaign directory carries the id whole.

## What a reader may conclude, and may not

The proof shows the App's approving review satisfies the rule — on the day it
ran, on that throwaway. That the landed door judges and posts as the App was
shown on `platform` itself, by the harness landing's own pull request (#143),
not by any run recorded here. The proof does not show the door's judgement is right; a door is a check, not an oracle. It
does not show that a maker who controls its own source cannot defeat the
mechanism; the campaign's own record says so wherever the App is described.
The landing that carried these files was merged on the App's review under the
flipped protection — the second such landing, after the one that taught the
door to list gate captures instead of reading them, since these files alone
exceed the door's diff cap — which is the end-to-end exercise RUNBOOK step 10
required before ruling 5 could be amended.

Absolute paths and the founder's home directory appear in the record; they were
deliberately not rewritten. A transcript edited after the fact is no longer a
transcript.
