# redditbot

Scans Reddit posts from Kerala communities to identify validated business opportunities — posts where people express unmet needs, ask where to find products or services, or describe problems worth solving profitably from day one.

## How it works

1. Scans `r/Kerala`, `r/Kochi`, `r/Trivandrum`, `r/Kozhikode`, `r/Calicut`, `r/Thrissur`, and `r/india` (Kerala-filtered)
2. Pre-filters posts with demand signal phrases ("where can I find", "does anyone sell", "I wish there was", etc.)
3. Sends filtered posts to Claude (Haiku) for business opportunity analysis
4. Scores each opportunity combining AI confidence + Reddit engagement
5. Displays a ranked table and saves a JSON report

## Setup

### 1. Get Reddit API credentials

Go to https://www.reddit.com/prefs/apps → Create App → type: **script**

### 2. Get Anthropic API key

Go to https://console.anthropic.com

### 3. Configure

```bash
cp .env.example .env
# Edit .env with your credentials
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Run

```bash
python main.py
```

## Options

```
--limit N          Posts per subreddit per feed (default: 50)
--min-score N      Minimum score to display (default: 40, range 0-100)
--output FILE      Custom JSON output path
--subreddits r1 r2 Override default subreddit list
--no-cache         Re-analyze posts already in the database
```

## Examples

```bash
# Quick scan with fewer posts
python main.py --limit 10 --min-score 30

# Only scan specific subreddits
python main.py --subreddits Kerala Kochi --limit 25

# Save results to a specific file
python main.py --output results/today.json
```

## Output

- **Terminal**: Rich table of top opportunities ranked by score
- **JSON file**: `opportunities_YYYYMMDD_HHMMSS.json` with full analysis
- **SQLite**: `redditbot.db` stores all scanned posts for deduplication across runs

## Opportunity Score (0–100)

| Factor | Weight |
|--------|--------|
| Claude AI confidence | 45% |
| Reddit upvotes (log scale) | up to 25 pts |
| Comment count (log scale) | up to 20 pts |
| Signal phrase density | up to 10 pts |
