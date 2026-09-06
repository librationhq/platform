# A fork for the founder — the §22 seal and the sentence describing it disagree

*Found 2026-09-05 by the maker curing `exchange/THE_HANDOFF.md`, routed rather
than fixed because the file is sealed canon and its hand is the founder's. Driven
independently by the coordinator before being written up.*

## The finding

`3_Engineering.md` §22's bootstrap text says it materializes **"the four files"**.
The extractor that reads the same section finds **five**:

```sh
grep -oE '<!-- EXECUTABLE: \S+ BEGIN -->' 3_Engineering.md \
  | sed 's/<!-- EXECUTABLE: //; s/ BEGIN -->//' | sort
```

returns seven strings, of which two — `(\S+)` and `.+` — are the extractor's own
regular-expression source lines quoted inside the document, not paths. The five
real ones, each proved tracked with `git cat-file -e HEAD:<path>`:

```
.github/workflows/ai-code-gates.yml
.gitignore
evals/run_evals.py
evals/statespec_shards.py
loop.sh
```

**And five of them sit below the sentence.** The sentence is `3_Engineering.md`
line 845, *"That materializes the four files below, byte-for-byte"*, and the five
`BEGIN` markers are at lines 847, 962, 1299, 1486 and 1502 — all below it. So the
reading that would save the sentence, that a fifth block lives elsewhere in the
document, does not hold.

`evals/check_pins.py` hashes exactly these five blocks and compares them to the
founder's sealed manifest, so **the seal covers five and the prose says four**.

## Why it is a fork and not a fix

`3_Engineering.md` is in the read-only set. The sentence and the seal are part of
one sealed act, so correcting the sentence means a re-seal, which is the founder's
hand. No agent may edit it and no agent should work around it silently.

## What follows either way

Nothing in the pending landings depends on the answer. `exchange/THE_HANDOFF.md`
§2.1 now states the measured position — **five of the twelve protected paths carry
a content hash, the other seven are checked for existence only** — and cites the
command rather than the sentence, so the doctrine is correct whichever way the
constitution is amended. It also records that three of those seven existence-only
paths appear nowhere in `3_Engineering.md` at all.

## The options, with a first and a second recommendation

**(A) Amend the sentence to five in a re-seal.** First recommendation. It is the
smallest change, it makes the document agree with the check that enforces it, and
the re-seal is a ceremony this campaign has performed before.

**(B) Leave it and let the doctrine carry the correction.** Second. The handoff
already states the measured five and names the command; a reader who follows it is
not misled. The cost is a known-wrong sentence in the constitution, and the next
hand to notice will re-raise it, which is how the same finding gets adjudicated
twice.

**(C) Establish whether "the four files" ever meant the executable blocks at all.**
Worth one minute before choosing. If the phrase refers to the traveling pair or to
some other set, there is no defect and (A) would introduce one. The coordinator
did not resolve this and is not confident either way; it is a question about what
was meant, and the only reliable source for that is the founder.

**Reasoning bare:** the campaign's own law is that a protected path named where
nothing enforces it protects nothing, and its inverse — a path enforced where
nothing names it — is the same defect facing the other way. Both are present here.
