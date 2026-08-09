# Browser-console scraper (no Reddit API needed)

Reddit now blocks unauthenticated scraping (403) **and** gates API-app creation
behind its Responsible Builder Policy. This method sidesteps both: you run a small
snippet in your **own logged-in browser** on a thread page, and it copies every
visible comment to your clipboard as CSV rows. Reddit sees a normal browser
session — nothing to install, no app to register.

## Workflow (repeat per thread until you have ~250 comments)

1. Open a r/nba thread in Chrome or Firefox. Pick a **mix** so all 3 labels appear:
   - **Post-game threads** → lots of `reaction` (+ some `hot_take`)
   - **Game threads** → `reaction` + `hot_take`
   - **Daily discussion / player-debate / "[Serious]" threads** → `analysis` + `hot_take`
2. **Scroll down** to load comments (Reddit lazy-loads them). Click a few "load more
   comments" if you want more from one thread. The snippet only grabs what's rendered.
3. Open DevTools console: **F12** (or Cmd+Opt+J on Mac) → **Console** tab.
   - First time only: if Chrome blocks paste, type `allow pasting` and Enter.
4. Paste the snippet below, press Enter. It copies CSV rows to your clipboard and
   logs how many it grabbed.
5. Paste into your spreadsheet / `data/nba_takes_raw.csv`. Repeat on the next thread.
   Only paste the header row (`text,label,notes,thread_type,permalink`) once.

> Tip: pass the thread type as an argument so the `thread_type` column is filled:
> `grabComments("postgame")` / `grabComments("game")` / `grabComments("discussion")`.
> Default is `other`.

## The snippet

```javascript
function grabComments(threadType = "other") {
  const rows = [], seen = new Set();
  const push = (t) => {
    t = (t || "").replace(/\s+/g, " ").trim();
    if (t.length < 20 || t.length > 700) return;
    if (/^\[deleted\]|\[removed\]$/i.test(t)) return;
    const key = t.toLowerCase();
    if (seen.has(key)) return;
    seen.add(key);
    rows.push(t);
  };

  // New Reddit (shreddit)
  document.querySelectorAll("shreddit-comment").forEach((el) => {
    const body = el.querySelector(
      '[slot="comment"], [id$="-comment-rtjson-content"], .md'
    );
    if (body) push(body.innerText);
  });
  // Old Reddit fallback
  if (!rows.length) {
    document
      .querySelectorAll(".commentarea .usertext-body .md")
      .forEach((b) => push(b.innerText));
  }

  const esc = (s) => '"' + s.replace(/"/g, '""') + '"';
  const url = location.href.split("?")[0];
  const csv = rows
    .map((t) => [esc(t), "", "", threadType, esc(url)].join(","))
    .join("\n");
  const out = "text,label,notes,thread_type,permalink\n" + csv;

  copy(out); // copies to clipboard (DevTools built-in)
  console.log(
    `Grabbed ${rows.length} comments (thread_type=${threadType}). CSV on clipboard — paste into your file.`
  );
  return rows.length;
}

grabComments("other"); // <-- change to "postgame" / "game" / "discussion"
```

## After collecting

- Save one combined file as `data/nba_takes_raw.csv` (header row only once).
- Delete junk rows, then hand-label the `label` column: `analysis | hot_take | reaction`.
- Validate: `python scripts/check_dataset.py data/nba_takes_labeled.csv`

## If the DOM selectors ever miss

Reddit changes its markup occasionally. If `grabComments()` returns 0 on New
Reddit, switch the tab to **old.reddit.com** (same thread URL, replace `www` with
`old`) and run it again — the old-Reddit fallback selector is stable.
```
