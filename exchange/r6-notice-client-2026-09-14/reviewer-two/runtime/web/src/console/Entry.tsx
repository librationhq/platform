import type { ReactNode } from 'react'

// §5.6's EVIDENCE ENTRY — "the console's most load-bearing component" — and
// the honesty grammar the whole case-room is built on. Two lines: `.said`
// (the claim) and `.prov` (mono, provenance and tier). Three variants, and
// the differences are LAW, not style (DESIGN.md §5.6, DON'T 4).
//
// **PRESUMED ≠ CONFIRMED, AND THE THREE SIGNALS LIVE HERE SO NO CALLER CAN
// DROP ONE.** A model inference — or a delivery the wire only got as far as
// `gateway_accepted` — is rendered so it cannot be mistaken for a confirmed
// fact: the claim LEANS (`.presumed` → italic), it sits on an UNFINISHED line
// (`.presumed` → dotted bottom border), and its provenance carries the word
// **presumed** and the sentence **no human has confirmed it** in amber. A
// presumed claim rendered in the confirmed style is the gravest surface
// defect this console can have (§5.6's law), so the amber word and the
// sentence are minted by THIS component on every presumed entry — a caller
// supplies only the specific `tier` in between. The third signal a caller
// cannot forget because it is not theirs to write.
//
// `CaseRoom.test.tsx` sabotages each of the three, and each drop fails a
// witness.

export type EntryVariant = 'confirmed' | 'presumed' | 'withheld'

export function Entry({ variant, said, tier }: {
  variant: EntryVariant
  /** The claim, in the human voice (Switzer). */
  said: ReactNode
  /** The SPECIFIC provenance/tier for this entry, in the machine voice. For a
   *  presumed entry it sits BETWEEN the two mandatory amber signals; for a
   *  confirmed entry it is the whole provenance; for a withheld one it is the
   *  reason it is withheld. */
  tier: ReactNode
}) {
  return (
    <div className={`entry ${variant}`}>
      <span className="said">{said}</span>
      <span className="prov">
        {variant === 'presumed' ? (
          // THE THREE SIGNALS. Signal one is the `presumed` class above
          // (italic + dotted, §5.6 L161-163); signals two and three are these
          // two amber marks, and they are not optional — a `gateway_accepted`
          // delivery that reached this component may never claim a read.
          <>
            <b>presumed</b> · {tier} · <b>no human has confirmed it</b>
          </>
        ) : variant === 'withheld' ? (
          // §5.6 L164: a withheld thing SAYS it is withheld, and why — never
          // an absence, never a blank.
          <>withheld · {tier}</>
        ) : (
          // confirmed — plain, the one variant that may state the good fact
          // without a hedge, because the wire proved it.
          <>{tier}</>
        )}
      </span>
    </div>
  )
}
