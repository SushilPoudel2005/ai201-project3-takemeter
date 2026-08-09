# Planning — TakeMeter (Project 3)

**Author:** Sushil Poudel
**Task:** Fine-tune a text classifier that sorts r/nba discourse into *how* a take is made, not *what* it says.

---

## 1. Community

**Community:** [r/nba](https://www.reddit.com/r/nba/) — the largest general NBA discussion subreddit (~15M members). I'm collecting **comments** (not link posts), because comments are where the actual discourse happens: game threads, post-game threads, and daily discussion threads produce thousands of short-to-medium text opinions every day.

**Why it's a good fit for classification:** NBA discourse is famously varied in *rigor*. In the same thread you'll find someone quoting a player's true shooting percentage across three seasons, someone flatly declaring "LeBron is washed," and someone just yelling "THAT SHOT WAS INSANE." These aren't differences of topic — they're differences of *how* an opinion is constructed. That variation is exactly what makes the boundary learnable and interesting: the labels cut across a real axis (evidence vs. assertion vs. emotion) that regulars intuitively recognize but that is hard to pin down. It's also trivial to collect 200+ public comments.

**What I'm classifying:** the *epistemic style* of a comment — how much the comment reasons vs. asserts vs. emotes — **not** whether the take is correct, popular, or well-written.

---

## 2. Labels (3 labels)

I use **3 mutually exclusive labels**. The core question for each comment: *what is the comment mostly doing?*

### `analysis`
> A comment that makes a **structured argument backed by specific, verifiable evidence** — statistics, historical comparison, tactical/scheme observation, or a cause-and-effect claim you could check. The point is the reasoning, not the conclusion.

**Examples:**
1. "People forget Jokic is averaging a triple-double in the clutch this year — 8.2 assists in the 4th quarter of games within 5 is why Denver's half-court offense doesn't collapse late."
2. "The Celtics switch everything 1-5, which is why teams with a dominant post scorer give them trouble — you can hunt the mismatch and they can't send a double without opening a corner three."

### `hot_take`
> A comment that states a **bold, confident opinion with little or no supporting evidence** — it asserts a judgment (a ranking, a prediction, a "he's overrated/washed" claim) rather than arguing for it. The claim may even be true; what matters is that the comment *declares* instead of *reasons*.

**Examples:**
1. "Luka is a top 3 player in the league right now, it's not even close."
2. "Book will never win anything as the number one option, mark my words."

### `reaction`
> A comment that is an **immediate emotional response to a specific moment or event** — hype, disbelief, frustration, celebration. Little to no argument or judgment; the comment is expressing a *feeling in the moment*.

**Examples:**
1. "NOOO not again, I can't watch this team blow another 4th quarter lead 😭"
2. "WHAT A SHOT. I'm shaking. Greatest game I've ever seen live."

### Why these distinctions matter to r/nba
Regulars constantly police this axis themselves — "source?", "that's just a hot take," "ratio'd for no analysis." A tool that separates *reasoning* from *assertion* from *emotion* maps directly onto how the community already talks about the quality of a take. It is deliberately **orthogonal to topic and correctness**: an analysis comment can be wrong, a hot take can be right, a reaction can be about a great or terrible play.

---

## 3. Hard edge cases & decision rules

The whole taxonomy lives or dies on the boundaries. Rules I'll apply **consistently** during annotation:

### Edge case A — hot_take vs. analysis (the "decorative stat")
**Post:** *"LeBron is overrated — his playoff win rate against top-seeded opponents is below .500."*
Could be `analysis` (cites a stat) or `hot_take` (accusatory, one cherry-picked number).
**Rule:** If the evidence is specific, verifiable, **and does actual reasoning work** — it would support the claim even after you strip the opinion framing — label `analysis`. If the number is decorative, cherry-picked, or just enough to *sound* credible without genuinely arguing, label `hot_take`. A single stat wrapped around an insult is **hot_take**. A stat that is the actual load-bearing part of the argument is **analysis**.

### Edge case B — reaction vs. hot_take (the "emotional judgment")
**Post:** *"This ref crew is TRASH, worst officiating I've ever seen, absolute disgrace."*
Could be `reaction` (emotional venting) or `hot_take` (a judgment/claim).
**Rule:** If the comment is primarily venting a feeling about **a specific moment happening now**, label `reaction`. If it's a **generalized judgment** meant to hold beyond this moment ("this crew is trash" as a standing claim), lean `hot_take`. Tiebreaker: does it read like it was typed *while watching*, or like a stated position? In-the-moment → reaction.

### Edge case C — analysis vs. reaction (the "excited explainer")
**Post:** *"OMG that play — Jokic reads the double and hits the weakside cutter every single time, defenses literally cannot solve it!!!"*
Has emotional framing (reaction) but also a tactical observation (analysis).
**Rule:** Strip the emotional wrapper. If a **substantive, verifiable claim survives** underneath, label `analysis`. If removing the hype leaves nothing but the feeling, label `reaction`. Here a real tactical claim survives → `analysis`.

### General tie-breaker order
When genuinely torn, ask *"what is the comment mostly doing?"* and prefer the label describing its **dominant function**: evidence/reasoning → analysis; asserted judgment → hot_take; expressed feeling → reaction.

### 3 real hard cases from annotation (Milestone 3)
Real comments collected from r/nba that gave me genuine pause:

1. **"Most players of the caliber like Monta Ellis were all like Mr. Basketball or Parade All-Americans in high school, so it's pretty easy to get an inflated ego I'd imagine."**
   → `analysis` vs `hot_take`. It offers an *explanatory argument* (HS-star background → inflated ego), which leans analysis, but the "I'd imagine" makes it speculation, not verifiable evidence. **Decided `analysis`** because the reasoning does real work and survives if you strip the hedge — but flagged as borderline.

2. **"This gets spammed all the time but just isn't true. The clips of players saying ridiculous things get the most traction, it's just selection bias."**
   → `analysis` vs `hot_take`. Starts like a bald contrarian claim ("just isn't true" = hot_take), but it's backed by an actual *mechanism* (selection bias). **Decided `analysis`** — the mechanism is the load-bearing part, matching Edge case A (evidence does argumentative work).

3. **"Today I learned Steph Curry lives rent free in Monta's head and he dwells on what could've been. But copes by saying he made money."**
   → `reaction` vs `hot_take`. It asserts a claim about Monta's psychology (hot_take-ish) but is dominated by meme framing ("rent free," "copes"). **Decided `reaction`** per Edge case B tiebreaker — its dominant function is emoting/mocking in the moment, not defending a position.

---

## 4. Data collection plan

- **Source:** public r/nba **comments** from a mix of threads: post-game threads (→ many `reaction`), game threads (→ `reaction` + `hot_take`), and daily/discussion + "player debate" threads (→ `analysis` + `hot_take`). Mixing thread types is deliberate so all three labels are naturally represented.
- **Tooling (revised):** I originally planned to pull comments via Reddit's public JSON endpoints. Those are now hard-blocked (403), and Reddit gates API-app creation behind its Responsible Builder Policy — so I switched to a **browser-console scraper** (`docs/browser_scraper.md`) that reads rendered comments from my own logged-in session, no API app required. A PRAW-based `scripts/scrape_reddit.py` is kept as an alternative for anyone who *can* register an app. Either way, comments are collected raw and **every label is human-reviewed** by hand against Section 2/3.
- **Target:** **≥ 240 collected**, aiming for **~200+ labeled** after dropping unusable rows (deleted, non-English, pure emoji, off-topic, links only).
- **Balance target:** roughly **1/3 per label**, hard floor **≥ 20% each**, hard ceiling **≤ 50%** (well under the 70% rule). Because `reaction` is easiest to over-collect from post-game threads, I'll cap it and top up `analysis` from debate threads if it lags.
- **If a label is underrepresented after the first pass:** targeted second pass — pull from threads that skew toward the missing label (debate/discussion threads for `analysis`, blowout/buzzer-beater post-game threads for `reaction`) until the floor is met.
- **Storage:** one single CSV `data/nba_takes_labeled.csv` with columns `text, label, notes` (notes for difficult cases). Not pre-split — the Colab notebook does the 70/15/15 split.

---

## 5. Evaluation metrics

Accuracy alone is not enough because (a) even a ~1/3-balanced set lets a lazy majority-class model look deceptively okay, and (b) I specifically care whether the model learns the **hard boundary** (analysis vs. hot_take), which accuracy hides.

I will report, for **both** the fine-tuned model and the Groq zero-shot baseline:
- **Overall accuracy** — headline number, and vs. the ~33% random floor.
- **Per-class precision / recall / F1** — the real signal. I most care about `analysis` recall (does the model actually recognize reasoning, or does it dump borderline analysis into hot_take?) and `hot_take` precision (is it over-predicting the "default" label?).
- **Macro-F1** — single fair summary across classes that isn't inflated by the largest class.
- **Confusion matrix** — to see the *direction* of errors. My prior: the model will confuse `analysis → hot_take` most, since both are opinions and the only difference is evidence quality.

---

## 6. Definition of success

- **Minimum bar (beat the baseline meaningfully):** fine-tuned **overall accuracy ≥ 10 points above** the Groq zero-shot baseline, and macro-F1 clearly higher. If fine-tuning doesn't beat a zero-shot LLM, it wasn't worth it.
- **"Good" target:** **overall accuracy ≥ 0.75** and **every class F1 ≥ 0.65**, with no class collapsing to ~0.
- **Deployment-useful bar:** I'd trust this in a real "take quality" community tool if `analysis` **precision ≥ 0.80** — i.e., when it flags a comment as genuine analysis, it's usually right, so it wouldn't wrongly elevate low-effort takes. High recall matters less than not crying wolf.
- **Honesty check:** if I see **>0.95 accuracy on this subjective task**, I treat it as a red flag (leakage or labels too easy), not a win — I'll re-check the train/test split and my label consistency.

---

## 7. AI Tool Plan

**a) Label stress-testing.** ✅ **Done** — see [docs/label_stress_test.md](docs/label_stress_test.md). Gave an LLM my Section 2/3 definitions, had it generate 10 boundary comments and classify each with my rules. Rules held on 9/10; no definition change needed, but I added an annotation reminder to judge a stat by its *function*, not its presence.

**b) Annotation assistance.** I may use an LLM to **pre-label** a batch after collection, then **review and correct every single row** by hand against my definitions — pre-labeling is a speed-up, not a substitute for judgment. Any pre-labeled rows are flagged in the `notes` column and this workflow is disclosed in the README's AI-usage section. The zero-shot *baseline* (Groq) is separate and never touches training labels.

**c) Failure analysis.** After evaluation, I'll paste the fine-tuned model's **wrong predictions** into an LLM and ask it to surface *systematic* patterns (e.g., short comments, sarcasm, a specific confused label pair). I'll then re-read the raw examples myself to confirm or discard each proposed pattern before it goes in the report — the LLM proposes, I verify.

---

## 8. Milestone tracker

- [x] M1 — community + labels chosen
- [x] M2 — planning.md (this doc) + AI-plan step (a) label stress-test done
- [ ] M3 — collect + annotate ≥200 (tooling ready; blocked on Reddit access — see README status)
- [ ] M4 — Groq zero-shot baseline on locked test set (prompt ready in docs/colab_snippets.md)
- [ ] M5 — fine-tune distilbert-base-uncased, evaluate (label map + hyperparam plan ready)
- [ ] M6 — evaluation report + README + demo video (README scaffolded, design sections done)

*Update this doc before starting any stretch feature.*
