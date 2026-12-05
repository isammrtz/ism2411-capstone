# ISM2411 Capstone - Small-Business Loan Portfolio
[![Capstone video](https://img.youtube.com/vi/7-mBLWhFpD0/0.jpg)](https://youtu.be/7-mBLWhFpD0)

Video: https://youtu.be/7-mBLWhFpD0

## How to run
1. Install Python 3.10 or later and open a terminal in this project folder.
2. Install packages: `python -m pip install -r requirements.txt`.
3. Run `python capstone_isabella_martinez.py`.
4. Find the saved charts in `charts/`, cleaned data in `data/`, and numerical summaries and audit in `results/`.

Author: Isabella Martinez. Data: fictional instructor-provided finance dataset.

## Business questions
1. How does observed default frequency vary across credit-score bands?
2. Which industries generate the most and least recorded portfolio profit?
3. Do higher rates among lower-score borrowers coincide with higher recorded profit per dollar lent?

The PDF report contains all three charts, numerical findings, recommendations, and limitations. `VIDEO_SCRIPT.md` provides recording notes. The `VIDEO_PRESENTATION_ORDER/` folder contains numbered screen materials and a matching script; begin with `00_Open_These_In_Order.txt`.

## Cleaning decisions
Remove exact duplicates first. Standardize names and industry misspellings. Parse currency and preserve negative profit. Parse three explicit date formats and retain undated loans because these analyses do not require dates. Label missing region Unknown. Leave missing scores unfilled and exclude them only from score-based comparisons. Set employee placeholder 9999 to missing. Retain all other valid fields in those loans. See `results/cleaning_audit.json` for counts.

Default rate means the share of loans currently labeled Default, not lifetime default probability. Recorded profit/principal is cumulative profit to date divided by original principal, not annualized investment return. No causal conclusions are claimed.

## Source
Assignment: https://markumreed.github.io/ism2411/pages/week16_capstone.html
Dataset: https://markumreed.github.io/ism2411/assets/downloads/capstone/capstone_finance.csv
Downloaded December 5, 2026. The raw CSV is preserved unchanged.

## AI disclosure
ChatGPT selected business questions, wrote the cleaning and analysis code, produced charts, interpreted results, and drafted the report and video script. This exceeds the syntax-only AI assistance permitted on the linked assignment page. This is an AI-assisted draft and must not be represented as independently authored or compliant with that restriction. Review the applicable course requirements before submission.
