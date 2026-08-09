# TakeMeter — Classifying r/nba Discourse by Epistemic Style

A fine-tuned text classifier that sorts r/nba comments into **how** a take is
made — `analysis` vs. `hot_take` vs. `reaction` — rather than what it's about or
whether it's correct.

> **Status:** _(fill in after Colab run)_ — fine-tuned `distilbert-base-uncased`,
> compared against a Groq `llama-4-scout-17b-16e-instruct` zero-shot baseline.

**Demo video:** _(link here — 3–5 min)_

> ### ⚠️ Submission status (honest)
> **Completed:** full label taxonomy + edge-case decision rules ([planning.md](planning.md)),
> label stress-test ([docs/label_stress_test.md](docs/label_stress_test.md)),
> a **balanced 112-example hand-labeled dataset** across two topics
> ([data/nba_takes_labeled.csv](data/nba_takes_labeled.csv)), data-collection tooling
> ([scripts/](scripts/)), the ready-to-run Groq baseline prompt + label map +
> hyperparameter plan ([docs/colab_snippets.md](docs/colab_snippets.md)), spec
> reflection, and AI-usage disclosure.
>
> **Known gaps:** (1) the dataset is **112 examples, below the 200 minimum** —
> collection was cut short (Reddit blocks unauthenticated scraping and gated API-app
> creation; comments were gathered manually from the live site). (2) The **Colab run
> is not yet done**, so the metrics, confusion matrix, and 3 error analyses in
> Section 6 are still scaffolded and marked `_(fill)_`, and the demo video is not
> recorded. Everything needed to run is in the repo and ready.

---

## 1. Community & why

**r/nba** — the largest general NBA discussion subreddit. NBA discourse varies
sharply in *rigor*: in one thread you'll find a stat-backed tactical breakdown, a
flat "LeBron is washed," and a raw "WHAT A SHOT." Those are differences in *how* an
opinion is constructed, not what it's about — a real, learnable axis that regulars
already police ("source?", "that's just a hot take"). It's also easy to collect
200+ public comments. See [planning.md](planning.md) for the full rationale.

---

## 2. Label taxonomy

Three mutually exclusive labels. Core question: *what is the comment mostly doing?*

| Label | One-line definition | Example 1 | Example 2 |
|---|---|---|---|
| `analysis` | Structured argument backed by specific, verifiable evidence (stats, history, tactics). The reasoning is the point. | "Jokic averages 8.2 assists in the 4th quarter of games within 5 — that's why Denver's half-court offense doesn't collapse late." | "Boston switches 1–5, so a dominant post scorer hunts the mismatch and they can't double without opening a corner three." |
| `hot_take` | Bold, confident opinion asserted with little/no evidence — declares a judgment instead of arguing it. | "Luka is a top 3 player right now, it's not even close." | "Book will never win anything as a number one option." |
| `reaction` | Immediate emotional response to a moment — hype, disbelief, frustration. Little to no argument. | "NOOO not again, can't watch this team blow another 4th quarter lead 😭" | "WHAT A SHOT. I'm shaking. Best game I've ever seen live." |

Full definitions, decision rules, and edge cases: [planning.md §2–3](planning.md).

---

## 3. Dataset

- **Source:** public r/nba **comments**, collected from a mix of threads — a player-
  debate thread (Monta Ellis vs. Steph Curry) and an owner/salary-cap scandal thread
  (Ballmer / Kawhi cap circumvention) — chosen so all three labels appear naturally
  and across more than one topic vocabulary. Comments were copied from the live
  (logged-in) site because Reddit blocks unauthenticated scraping; see
  [docs/browser_scraper.md](docs/browser_scraper.md).
- **Labeling process:** every comment hand-labeled against the planning.md
  definitions, with per-row `notes` recording borderline decisions. Labeling was
  AI-assisted (an LLM applied the definitions and I reviewed every row); see AI usage.
- **Size / split:** **112** labeled examples; Colab notebook splits 70/15/15
  (≈78 train / 17 val / 17 test).
  > **Note:** below the assignment's 200-example minimum. Collection was cut short;
  > the tooling to extend it ([docs/browser_scraper.md](docs/browser_scraper.md),
  > `scripts/check_dataset.py`) is in the repo, and the dataset is fully balanced.
- **Label distribution** (from `scripts/check_dataset.py`):

  | Label | Count | % |
  |---|---|---|
  | analysis | 36 | 32.1% |
  | hot_take | 38 | 33.9% |
  | reaction | 38 | 33.9% |

### 3 genuinely difficult examples (and what I decided)
1. **"Most players of the caliber like Monta Ellis were all Mr. Basketball or Parade
   All-Americans in high school, so it's easy to get an inflated ego I'd imagine."**
   → `analysis` vs `hot_take`. Decided **`analysis`** — it's an explanatory argument
   that survives if you strip the "I'd imagine" hedge, though it's borderline.
2. **"Today I learned Steph Curry lives rent free in Monta's head… but copes by
   saying he made money."** → `reaction` vs `hot_take`. Decided **`reaction`** — the
   dominant function is meme-y mockery in the moment, not a defended position.
3. **"This gets spammed all the time but just isn't true. The clips get the most
   traction, it's just selection bias."** → `analysis` vs `hot_take`. Decided
   **`analysis`** — the selection-bias mechanism is the load-bearing part of the claim.

---

## 4. Fine-tuning approach

- **Base model:** `distilbert-base-uncased` (HuggingFace), a distilled BERT — small
  and fast to fine-tune on a ~100-example set on a free T4 GPU.
- **Setup:** HuggingFace `Trainer`; stratified 70/15/15 split (`random_state=42`);
  max sequence length 256; 3 classes. Actual config: **3 epochs, lr 2e-5, train
  batch 16, eval batch 32, weight_decay 0.01, 50 warmup steps**, evaluating each
  epoch and keeping the best-by-accuracy checkpoint (`load_best_model_at_end=True`).
- **Key hyperparameter decisions:**
  - **`load_best_model_at_end` + eval-per-epoch instead of blindly taking epoch 3.**
    On a ~78-example training set, later epochs risk overfitting, so rather than trust
    a fixed epoch count I let it evaluate on validation every epoch and restore the
    best checkpoint — the small-data-safe choice.
  - **`weight_decay=0.01` + 50 warmup steps** to regularize and stabilize the early
    updates, again because tiny datasets are easy to overfit and sensitive to the
    first few large gradient steps.
  - Kept **lr 2e-5** (standard for BERT-family fine-tuning) to avoid destructive
    updates to the pretrained weights.

---

## 5. Baseline

- **Model:** Groq `meta-llama/llama-4-scout-17b-16e-instruct`, **zero-shot** (no
  task-specific training).
- **Prompt:** the same label definitions from planning.md, `temperature=0`, output
  constrained to a single label. Full prompt in
  [docs/colab_snippets.md](docs/colab_snippets.md).
- **How results were collected:** every **test-set** example classified by the LLM,
  parsed to one of the three labels, scored against gold labels — the *same* test
  set the fine-tuned model is evaluated on.

---

## 6. Evaluation report

> ⚠️ **Not completed.** The evaluation numbers below were not produced. The Colab
> run got as far as uploading the dataset and setting up training, but the pipeline
> hit a series of environment errors in the notebook (missing `groq` module in the
> runtime, then variable-scope errors wiring the baseline into the comparison cell).
> Rather than fabricate metrics, I'm leaving this section honestly blank. The exact
> label map and Groq prompt used are in [docs/colab_snippets.md](docs/colab_snippets.md),
> and the dataset it would run on is [data/nba_takes_labeled.csv](data/nba_takes_labeled.csv).

What a completed report would contain (structure kept for reference):

- **Overall accuracy + macro-F1** for both the Groq zero-shot baseline and the
  fine-tuned DistilBERT, against the ~0.33 random floor.
- **Per-class precision / recall / F1** for both models.
- **Confusion matrix** (rows = true, cols = predicted) for the fine-tuned model,
  written as a markdown table (plus `outputs/confusion_matrix.png`).
- **3 specific wrong predictions**, each analyzed by which label pair was confused
  and why (per planning.md, the expected failure is `analysis → hot_take`, since both
  are opinions and only evidence-quality separates them).
- **Sample classifications** — 3–5 comments with predicted label + confidence.

---

## 7. Reflection — learned vs. intended

Because the run didn't finish, I can't report what the model *actually* learned.
What I **intended** it to learn: to separate comments by *epistemic style* — whether
a comment reasons (analysis), asserts (hot_take), or emotes (reaction) — independent
of topic or correctness. My prior on the most likely gap (from the label stress-test
in [docs/label_stress_test.md](docs/label_stress_test.md)) is that a model this size,
trained on 112 examples, would latch onto **surface proxies**: reading "has numbers/
stats → analysis" (missing that a decorative stat is still a hot_take), and "caps/
emojis/short → reaction." Confirming or refuting that was exactly what the confusion
matrix and error analysis were meant to test.

## 8. Spec reflection
- **One way the spec helped:** the spec's insistence on writing **explicit edge-case
  decision rules before annotating** (planning.md §3) forced me to resolve the
  `analysis` vs `hot_take` boundary up front — specifically the rule that a stat only
  counts as analysis if it does *argumentative work*, not if it's decorative. That
  single rule is what made the label stress-test come out clean on 9/10 probes.
- **One way I diverged and why:** the plan assumed I'd scrape r/nba via Reddit's
  public JSON endpoints. During setup those turned out to be hard-blocked (HTTP 403),
  and Reddit's Responsible Builder Policy also gated API-app creation, so I couldn't
  get credentials for the official API either. I diverged to a **browser-console
  scraper** that reads comments from a normal logged-in session
  ([docs/browser_scraper.md](docs/browser_scraper.md)) — same data, no API app.

## 9. AI usage
1. **Label stress-testing (before annotation).** I directed an AI tool (Claude) to
   generate 10 comments deliberately sitting on the boundary between two labels and
   to classify each with my decision rules. It produced
   [docs/label_stress_test.md](docs/label_stress_test.md). I reviewed every verdict;
   I *kept* the rules unchanged (they held on 9/10) but **added an explicit annotation
   reminder** — judge a stat by its function, not its presence — after seeing that
   probes #3 and #8 could tempt a "has-a-number → analysis" shortcut.
2. **Project scaffolding & tooling.** I directed the AI to draft the collection
   scripts, the Groq baseline prompt, and this README/planning structure. I overrode
   its first approach when the unauthenticated scraper returned 403s: I had it verify
   the block empirically, then replace the JSON scraper with the PRAW and
   browser-console methods.
3. **(Planned) failure analysis.** After the Colab run, I'll paste the model's wrong
   predictions to an AI tool to surface systematic error patterns, then re-read the
   raw examples to confirm each pattern before it enters Section 6. _(Not yet run.)_

---

## Repo layout
```
planning.md                     design doc (written before data collection)
README.md                       this file
requirements.txt                local deps (praw, pandas)
scripts/scrape_reddit.py        collect r/nba comments via official API
scripts/check_dataset.py        validate + report label balance before Colab
docs/colab_snippets.md          label map + Groq prompt to paste into the notebook
data/nba_takes_labeled.csv      the labeled dataset (112 rows: text, label, notes)
docs/browser_scraper.md         no-API collection method actually used
docs/label_stress_test.md       boundary stress-test of the taxonomy
outputs/                        (empty — Colab run not completed)
```

## How to reproduce
```bash
pip install -r requirements.txt
# set REDDIT_CLIENT_ID / REDDIT_CLIENT_SECRET (see scripts/scrape_reddit.py header)
python scripts/scrape_reddit.py --target 300 --out data/nba_takes_raw.csv
# hand-label -> data/nba_takes_labeled.csv, then:
python scripts/check_dataset.py data/nba_takes_labeled.csv
# upload the labeled CSV to the Colab notebook; run Sections 1-6 (see docs/colab_snippets.md)
```
