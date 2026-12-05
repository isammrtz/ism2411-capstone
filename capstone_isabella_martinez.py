# AI USE: Generator - ChatGPT selected questions, wrote analysis/code/charts, and drafted interpretations/report/video notes; not limited to syntax.
"""
ISM2411 Capstone - Small-Business Loan Portfolio Analysis
Author: Isabella Martinez
Date: December 5, 2026
Business Questions:
1. How does observed default frequency vary across credit-score bands?
2. Which industries generate the most and least recorded portfolio profit?
3. Do higher rates among lower-score borrowers coincide with higher recorded profit per dollar lent?
AI Disclosure: ChatGPT selected questions, developed cleaning and analysis code,
created charts, interpreted results, and drafted the report and presentation script.
This assistance exceeds the syntax-only use described on the assignment webpage.
Data are fictional course data; findings are descriptive, not lending advice.
"""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import seaborn as sns

# 1. LOAD
# Resolve paths relative to this script so it works from any working directory.
BASE = Path(__file__).resolve().parent
for folder in ['data', 'charts', 'results']:
    (BASE / folder).mkdir(exist_ok=True)
df = pd.read_csv(BASE / 'data/capstone_finance.csv')
print('Raw shape:', df.shape)
print(df.head())
df.info()
print(df.isna().sum())
print(df.describe(include='all'))
# Inspection plan: inconsistent names; mixed date formats, blanks and junk;
# currency strings; meaningful negative profit; industry misspellings/case;
# missing region and credit score; duplicate rows; employees=9999 sentinel.

# 2. CLEAN
raw_n = len(df)
# Consistent field names prevent spaces and capitalization from breaking column references.
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
# Remove exact duplicate source records before any replacement or imputation.
# One row represents one loan; counting it twice inflates exposure and defaults.
duplicates = int(df.duplicated().sum())
df = df.drop_duplicates().copy()
assert df.loan_id.notna().all() and df.loan_id.is_unique
# Convert formatted dollars to numeric values so sums use arithmetic, not text.
for col in ['loan_amount', 'profit']:
    df[col] = pd.to_numeric(df[col].astype('string').str.replace('$', '', regex=False).str.replace(',', '', regex=False), errors='coerce')
# Keep negative profit: it records actual losses on defaults, not an error.
# Accept known date formats explicitly so mixed formats are not silently lost.
raw_dates = df.application_date.astype('string').str.strip()
parsed = pd.Series(pd.NaT, index=df.index, dtype='datetime64[ns]')
for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%B %d %Y']:
    parsed = parsed.fillna(pd.to_datetime(raw_dates, format=fmt, errors='coerce'))
df['application_date'] = parsed
# Retain undated loans: none of our questions needs a date. Flag missingness.
df['application_date_missing'] = df.application_date.isna()
# Normalize case/spacing first, then fix the two observed misspellings.
df['industry'] = df.industry.str.strip().str.title().replace({'Resturants':'Restaurants', 'Constrction':'Construction'})
# Unknown is more honest than inventing a region for an unidentified loan.
df['region'] = df.region.astype('string').str.strip().str.title().fillna('Unknown')
# Normalize status text so comparisons count every Default consistently.
df['loan_status'] = df.loan_status.str.strip().str.title()
# Ensure score, rate, term and size comparisons use numeric fields.
for col in ['interest_rate', 'term_months', 'credit_score', 'employees']:
    df[col] = pd.to_numeric(df[col], errors='coerce')
# Describe() exposes 9999 as a placeholder. Mark only that field missing;
# discarding an otherwise valid loan would needlessly lose its profit/default.
sentinel_count = int(df.employees.eq(9999).sum())
df.loc[df.employees.eq(9999) | df.employees.lt(0), 'employees'] = float('nan')
# Invalid scores become missing; do not impute scores, which would misclassify risk.
df.loc[~df.credit_score.between(300, 850), 'credit_score'] = float('nan')
# Fail clearly rather than silently calculating totals from missing financial amounts.
assert df[['loan_amount', 'profit']].notna().all().all()
assert df.loan_amount.gt(0).all()
assert df.interest_rate.between(0, 100).all()
assert df.term_months.gt(0).all()
assert set(df.loan_status) <= {'Current', 'Paid Off', 'Late', 'Default'}
assert df.industry.nunique() == 8
qa = {'raw_rows':raw_n, 'exact_duplicates_removed':duplicates, 'clean_rows':len(df),
      'missing_or_invalid_dates_retained':int(df.application_date.isna().sum()),
      'unknown_regions':int(df.region.eq('Unknown').sum()),
      'missing_scores_excluded_from_score_analyses':int(df.credit_score.isna().sum()),
      'employee_sentinels_set_missing':sentinel_count,
      'negative_profit_rows_retained':int(df.profit.lt(0).sum())}
(BASE/'results/cleaning_audit.json').write_text(json.dumps(qa, indent=2))
print('Cleaning audit:', qa)

# 3. DERIVED COLUMNS
df['is_default'] = df.loan_status.eq('Default')
# Left-closed bands: 600 belongs to 600-649, 650 to 650-699, etc.
labels = ['Below 600', '600-649', '650-699', '700-749', '750+']
df['credit_band'] = pd.cut(df.credit_score, [300,600,650,700,750,851], labels=labels, right=False)

# 4. DESCRIPTIVE SUMMARY
print(df.describe())
print(df.groupby('region', observed=True).profit.sum())
summary = {'loans':len(df), 'principal':float(df.loan_amount.sum()),
           'profit':float(df.profit.sum()), 'defaults':int(df.is_default.sum()),
           'observed_default_rate':float(df.is_default.mean())}
(BASE/'results/portfolio_summary.json').write_text(json.dumps(summary, indent=2))
sns.set_theme(style='whitegrid', context='notebook')
plt.rcParams.update({'axes.spines.top':False, 'axes.spines.right':False, 'font.size':10})

def save_chart(fig, filename):
    fig.tight_layout()
    fig.savefig(BASE/'charts'/filename, dpi=180, bbox_inches='tight')
    plt.close(fig)

# 5. BUSINESS QUESTION 1
# How does observed default frequency vary across credit-score bands?
bands = df.dropna(subset=['credit_band']).groupby('credit_band', observed=True).agg(
    loans=('loan_id','size'), defaults=('is_default','sum'),
    default_rate=('is_default','mean'), mean_interest_rate=('interest_rate','mean'),
    principal=('loan_amount','sum'), profit=('profit','sum'))
bands['profit_to_principal'] = bands.profit / bands.principal
bands.to_csv(BASE/'results/credit_band_summary.csv')
fig, ax = plt.subplots(figsize=(8,3.5))
ax.bar(bands.index.astype(str), bands.default_rate, color='#147D92')
for i, row in enumerate(bands.itertuples()):
    ax.text(i, row.default_rate+.006, f'{row.default_rate:.1%}\nn={row.loans:,}', ha='center', fontsize=9)
ax.set(title='Observed defaults decline as credit scores rise', xlabel='Owner credit score', ylabel='Loans currently in default (%)')
ax.yaxis.set_major_formatter(PercentFormatter(1))
ax.set_ylim(0, bands.default_rate.max()*1.35)
save_chart(fig, 'q1_default_by_credit_score.png')
# Finding: defaults are 27.3% below 600 versus 3.3% at 750+; missing scores are excluded,
# and this snapshot measure is not a lifetime default probability.
print('\nQuestion 1 and 3:', bands.to_string())

# 6. BUSINESS QUESTION 2
# Which industries generate the most and least recorded portfolio profit?
industries = df.groupby('industry', observed=True).agg(loans=('loan_id','size'),
    principal=('loan_amount','sum'), profit=('profit','sum'), default_rate=('is_default','mean'))
industries['profit_to_principal'] = industries.profit/industries.principal
industries = industries.sort_values('profit')
industries.to_csv(BASE/'results/industry_summary.csv')
fig, ax = plt.subplots(figsize=(8,3.6))
ax.barh(industries.index, industries.profit/1e6, color=['#C05B52' if v<0 else '#147D92' for v in industries.profit])
for i, value in enumerate(industries.profit / 1e6):
    ax.text(value + (.05 if value >= 0 else -.05), i, f'{value:+.2f}',
            va='center', ha='left' if value >= 0 else 'right', fontsize=9)
ax.set_xlim((industries.profit.min()/1e6)*1.22, (industries.profit.max()/1e6)*1.32)
ax.axvline(0, color='#333333', linewidth=.8)
ax.set(title='Recorded portfolio profit varies by industry', xlabel='Recorded profit to date (USD millions)', ylabel='Borrower industry')
save_chart(fig, 'q2_profit_by_industry.png')
# Finding: Technology earns $1.97m while Restaurants lose $4.61m; total profit reflects exposure and losses;
# consult profit/principal in the saved table before comparing capital efficiency.
print('\nQuestion 2:', industries.to_string())

# 7. BUSINESS QUESTION 3
# Do higher rates among lower-score borrowers coincide with higher recorded profit per dollar lent?
fig, axes = plt.subplots(1,2,figsize=(9,3.6))
axes[0].bar(bands.index.astype(str), bands.mean_interest_rate, color='#147D92')
axes[0].set(title='Average annual loan interest rate', xlabel='Owner credit score', ylabel='Interest rate (%)')
axes[1].bar(bands.index.astype(str), bands.profit_to_principal*100, color=['#C05B52' if v<0 else '#147D92' for v in bands.profit_to_principal])
axes[1].axhline(0,color='#333333',linewidth=.8)
axes[1].set(title='Recorded profit / original principal', xlabel='Owner credit score', ylabel='Recorded profit / principal (%)')
for i, value in enumerate(bands.mean_interest_rate):
    axes[0].text(i, value+.25, f'{value:.2f}', ha='center', fontsize=8)
axes[0].set_ylim(0, bands.mean_interest_rate.max()*1.16)
for i, value in enumerate(bands.profit_to_principal*100):
    axes[1].text(i, value + (.15 if value >= 0 else -.15), f'{value:+.2f}',
                 va='bottom' if value >= 0 else 'top', ha='center', fontsize=8)
axes[1].set_ylim(bands.profit_to_principal.min()*120, bands.profit_to_principal.max()*145)
for ax in axes:
    ax.tick_params(axis='x', labelrotation=35)
fig.suptitle('Higher interest rates do not guarantee better recorded outcomes', fontsize=12)
save_chart(fig, 'q3_rates_and_recorded_profit.png')
# Finding: below-600 borrowers average 14.38% interest but -5.43% profit/principal; rates are annual, while profit/principal is cumulative
# recorded profit to date, NOT an annualized yield. The chart does not estimate
# causal effects, lifetime return, net interest margin, or risk-adjusted return.

# 8. SAVE CLEAN DATA
df.to_csv(BASE/'data/clean_data.csv', index=False)
print('\nCapstone complete. Clean data and three charts saved.')
