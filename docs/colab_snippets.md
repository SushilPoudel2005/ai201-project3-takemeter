# Colab notebook snippets — paste these into the starter notebook

Your job in the notebook is to fill in three things: the **label map** (Section 1),
the **Groq classification prompt** (Section 5), and to note any **hyperparameter**
change (Section 3). Everything below is ready to paste.

---

## Section 1 — Label map

The notebook needs a string→int mapping. Use:

```python
label_map = {
    "analysis": 0,
    "hot_take": 1,
    "reaction": 2,
}
id2label = {v: k for k, v in label_map.items()}
```

Upload `data/nba_takes_labeled.csv` when prompted. Confirm the CSV has columns
`text` and `label`, and that `label` values are exactly `analysis`, `hot_take`,
`reaction` (run `scripts/check_dataset.py` locally first to be sure).

---

## Section 5 — Groq zero-shot baseline prompt

Use this as the prompt sent per test example. It embeds the SAME definitions from
`planning.md` and forces a single-word output so the notebook's parser stays clean.

```python
SYSTEM_PROMPT = """You are classifying comments from the r/nba subreddit by their EPISTEMIC STYLE — how the comment is made, not what it says or whether it's correct.

Assign exactly ONE of these three labels:

analysis — a structured argument backed by SPECIFIC, VERIFIABLE evidence (stats, historical comparison, tactical/scheme observation, checkable cause-and-effect). The reasoning is the point. A stat that does real argumentative work = analysis.

hot_take — a BOLD, CONFIDENT opinion asserted with little or no evidence (a ranking, a prediction, "he's overrated/washed"). It declares a judgment instead of arguing for it. A single decorative or cherry-picked stat wrapped around an insult is still hot_take.

reaction — an IMMEDIATE EMOTIONAL response to a moment (hype, disbelief, frustration, celebration). Little to no argument or judgment; it expresses a feeling in the moment.

Decision rules:
- If you strip the emotional wrapper and a verifiable claim survives -> analysis.
- A judgment meant to hold beyond the moment -> hot_take; venting about the moment now -> reaction.
- When torn, pick the label describing what the comment is MOSTLY doing.

Respond with ONLY the label: analysis, hot_take, or reaction. No punctuation, no explanation."""

def build_user_prompt(comment_text):
    return f'Classify this r/nba comment.\n\nComment: "{comment_text}"\n\nLabel:'
```

Groq call (matches the notebook's model + Colab secret pattern):

```python
from groq import Groq
from google.colab import userdata

client = Groq(api_key=userdata.get("GROQ_API_KEY"))

def groq_classify(comment_text):
    resp = client.chat.completions.create(
        model="meta-llama/llama-4-scout-17b-16e-instruct",
        temperature=0,
        max_tokens=5,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(comment_text)},
        ],
    )
    raw = resp.choices[0].message.content.strip().lower()
    # robust parse: map any stray output back to a known label
    for lab in ("analysis", "hot_take", "reaction"):
        if lab in raw or lab.replace("_", " ") in raw:
            return lab
    return "hot_take"  # safe fallback to the "middle" label; notebook flags unparseable
```

> Set `temperature=0` for reproducibility. If >10% of responses are unparseable,
> the fallback line above absorbs them, but you should tighten the prompt instead —
> the assignment wants a clean parse rate.

---

## Section 3 — Hyperparameter note (for the README)

Default notebook settings: **3 epochs, lr 2e-5, batch size 16**.

Recommended decision to document: with only ~200 examples, watch the validation
loss. If it keeps dropping, the defaults are fine. If val loss turns up after epoch
2–3 (overfitting on a small set), **bump to 4–5 epochs only if you also add
`weight_decay=0.01` and early-stop on best val macro-F1**, or keep 3 epochs. Write
down whichever you chose and WHY (e.g., "kept 3 epochs; val loss was still
decreasing at epoch 3 and 4 epochs gave no macro-F1 gain on validation").

---

## After running: download and commit

From the Colab Files panel, download and commit to the repo:
- `evaluation_results.json`  ->  `outputs/evaluation_results.json`
- `confusion_matrix.png`     ->  `outputs/confusion_matrix.png`

Then tell me and I'll write the full evaluation report into the README from those numbers.
