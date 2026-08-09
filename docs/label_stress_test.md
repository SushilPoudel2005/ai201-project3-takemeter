# Label stress-test (AI Tool Plan step a)

**Goal:** before annotating real data, generate comments that sit *on the boundary*
between two labels and check whether the Section 2/3 decision rules classify them
cleanly. If a case can't be resolved with the rules, the rules get tightened.

These 10 comments are **synthetic, boundary-designed probes** — they are NOT part of
the training dataset. Their only job is to pressure-test the definitions.

Labels: `analysis` · `hot_take` · `reaction`.

| # | Probe comment | Tension | Decision | Rule applied |
|---|---|---|---|---|
| 1 | "Steph is the greatest shooter ever, no debate." | hot_take vs analysis | **hot_take** | Bold judgment, zero evidence — declares, doesn't argue. |
| 2 | "Steph is the best shooter ever — 43% from three on 12 attempts a game is volume + efficiency no one else has matched." | analysis vs hot_take | **analysis** | The stat does load-bearing work; claim survives if you strip the superlative framing. |
| 3 | "LeBron is washed, his playoff FG% dropped to .466." | hot_take vs analysis | **hot_take** | One decorative stat wrapped around an insult; number is cherry-picked, not an argument (Edge case A). |
| 4 | "These refs are an absolute JOKE tonight, unwatchable." | reaction vs hot_take | **reaction** | Venting a feeling about the moment now; reads like it was typed while watching (Edge case B). |
| 5 | "This ref crew is the worst in the league and always has been." | hot_take vs reaction | **hot_take** | Generalized standing judgment meant to hold beyond tonight (Edge case B). |
| 6 | "OMG Jokic just splits the double and hits the cutter AGAIN — defenses literally cannot solve this action!!!" | reaction vs analysis | **analysis** | Strip the hype and a real tactical claim survives (Edge case C). |
| 7 | "I'm SO done with this team omg 😭😭 every single year the same thing." | reaction vs hot_take | **reaction** | Pure emotional venting; "same thing" is a feeling, not a stated position or evidence. |
| 8 | "Wemby is a top-5 defender already and it's only year two." | hot_take vs analysis | **hot_take** | A confident ranking asserted with no evidence — declaration, not argument. |
| 9 | "Wemby anchors a top-3 defense while contesting 9 shots at the rim a game at 68% — that's not normal for a sophomore." | analysis vs hot_take | **analysis** | Specific verifiable stats form the argument, not decoration. |
| 10 | "Can't believe they traded him, worst front office in sports." | reaction vs hot_take | **reaction** (lean) | Dominated by in-the-moment disbelief; "worst front office" is emotional hyperbole, not a defended claim. Borderline → tiebreaker "what is it mostly doing?" = emoting. |

## Findings
- **The rules held on 9/10.** The decorative-stat rule (Edge case A) cleanly split
  #2/#3 and #8/#9 — the presence of a number is *not* enough; it has to do
  argumentative work. This is the boundary the fine-tuned model is most likely to
  get wrong (it may learn "has digits → analysis").
- **#10 was the genuinely hard one** — an emotional judgment. The tiebreaker
  ("what is it *mostly* doing?") resolves it to `reaction`, but I flagged it as the
  kind of case to watch during real annotation and to keep consistent.
- **No definition change needed**, but I added an explicit reminder to myself: judge
  the *function* of a stat, not its mere presence — the single most consistent way
  to keep `analysis` vs `hot_take` clean.
