# ACX 2026 Book Review Contest GPT-5.5 Ratings

Static GitHub Pages site for a GPT-5.5 subagent prediction leaderboard for the ACX 2026 book review contest.

The site includes:

- Ranked predictions for all 162 reviews
- Scores from 1 to 10
- Confidence labels
- Strengths, weaknesses, and one-sentence vote predictions
- Search, tag filtering, score bands, and sortable views

## Rebuild

From this repository:

```bash
python3 scripts/build_site_data.py
```

By default the script reads generated contest data from `../acx_winner`. Set `ACX_SOURCE_DIR` to override that source directory.
