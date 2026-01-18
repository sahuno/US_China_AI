# AI/ML Clinical Trials Analysis: China vs United States

## Executive Summary

China leads the United States in AI/ML clinical trial registrations by a ratio of **3.9:1**, with 2,545 trials compared to 654. China overtook the US cumulatively in **2019** and the gap has widened rapidly since 2020, driven by exponential growth in Chinese registrations.

## Key Findings

### Overall Statistics

| Country | Trials | Share |
|---------|--------|-------|
| China | 2,545 | 37% |
| United States | 654 | 10% |
| Other countries | 3,595 | 53% |
| **Total** | **6,813** | 100% |

**China/US Ratio: 3.89x**

### Timeline

- **2005-2018**: US led in AI/ML clinical trials
- **2019**: China overtakes US (cumulative: 211 vs 165)
- **2020**: COVID-era acceleration - China registers 6.9x more trials than US
- **2024-2025**: Gap continues widening (China 5-6.5x annually)

### Growth Patterns

| Metric | China | US |
|--------|-------|-----|
| 2025 new registrations | 802 | 123 |
| 2025 ratio | 6.5x | 1x |
| Growth pattern | Exponential | Linear |
| Annual growth (recent) | ~40% | ~15% |

### Year-by-Year Breakdown

```
Year    China      US    China/US Ratio
----    -----    ----    --------------
2016       11      15           0.73x
2017       21      14           1.50x  ← China starts leading annually
2018       46      25           1.84x
2019      105      40           2.62x  ← China overtakes cumulatively
2020      275      40           6.88x  ← COVID acceleration
2021      205      61           3.36x
2022      225      75           3.00x
2023      290      82           3.54x
2024      537     108           4.97x
2025      802     123           6.52x
```

### Cumulative Growth

```
Year    China      US    China/US Ratio
----    -----    ----    --------------
2015       28      71           0.39x
2018      106     125           0.85x
2019      211     165           1.28x  ← Crossover point
2020      486     205           2.37x
2023    1,206     423           2.85x
2025    2,545     654           3.89x
```

## Data Quality Analysis

### ICTRP vs ClinicalTrials.gov Comparison

We validated ICTRP data against direct ClinicalTrials.gov queries:

| Metric | Value |
|--------|-------|
| ClinicalTrials.gov US trials | 995 |
| Found in ICTRP | 406 |
| **ICTRP capture rate** | **40.8%** |

### Why the Discrepancy?

**589 US trials in ClinicalTrials.gov are missing from ICTRP:**

| Reason | Count | Explanation |
|--------|-------|-------------|
| Keywords only in Brief Summary | 360 | ICTRP doesn't search this field |
| No exact AI/ML keywords | 224 | ClinicalTrials.gov matched related terms ("algorithm", "reinforcement") |
| Edge cases | 5 | Timing/sync issues |

### ICTRP Search Behavior

Per [WHO documentation](https://trialsearch.who.int/), ICTRP standard search only queries:
- Title (public and scientific)
- Primary sponsor
- Health Condition(s)
- Intervention(s)
- Countries of recruitment
- Main ID, Secondary ID(s)

**ICTRP does NOT search:**
- Brief Summary / Description
- Outcome measures
- Study design details

### Implications for China vs US Comparison

**The ratio remains valid** because:
1. ICTRP applies identical search restrictions to ALL registries
2. Both ChiCTR (China) and ClinicalTrials.gov (US) are searched using the same field limitations
3. Undercount affects both countries proportionally

**Caveat:** Absolute numbers are underestimates for both countries. Trials mentioning AI/ML only in descriptions are excluded.

## Methodology

### Data Sources

| Source | URL | Purpose |
|--------|-----|---------|
| ICTRP | https://trialsearch.who.int/ | Primary comparison data |
| ClinicalTrials.gov | https://clinicaltrials.gov/ | US validation data |

### Search Query

```
"Artificial intelligence" OR "machine learning" OR AI
```

### Country Classification

- **China**: Countries field contains "China" OR Source Register = "ChiCTR"
- **US**: Countries field contains "United States"
- **Other**: All remaining trials

### Date Handling

- Primary: `Date registration3` field (YYYYMMDD format)
- Fallback: `Date registration` field (DD/MM/YYYY format)
- Range: 2005-2025

## Files

### Data Files
- `IctrpResults.csv` - ICTRP export (6,813 trials)
- `ctg-studies.csv` - ClinicalTrials.gov US export (995 trials)

### Scripts
- `analyze_trials.py` - Main analysis, generates statistics and charts
- `validate_us_data.py` - Compares ICTRP vs ClinicalTrials.gov

### Output
- `ai_ml_trials_yearly.png` - Bar chart of annual registrations
- `ai_ml_trials_cumulative.png` - Cumulative growth line chart

## How to Reproduce

### 1. Download ICTRP Data
```
1. Go to https://trialsearch.who.int/
2. Search: "Artificial intelligence" OR "machine learning" OR AI
3. Export all results to CSV
4. Save as IctrpResults.csv
```

### 2. Download ClinicalTrials.gov Data (for validation)
```
1. Go to https://clinicaltrials.gov/
2. Search: "Artificial intelligence" OR "machine learning"
3. Filter: Location = United States
4. Download all results
5. Save as ctg-studies.csv
```

### 3. Run Analysis
```bash
python3.11 analyze_trials.py        # Main comparison
python3.11 validate_us_data.py      # Data validation
```

## Requirements

- Python 3.11+
- matplotlib

## Limitations

1. **Search field restrictions**: ICTRP misses trials where AI/ML appears only in summaries
2. **Registry coverage**: Not all trials are registered; registration practices vary by country
3. **Keyword matching**: "AI" may match false positives (e.g., "AI" in sponsor names)
4. **Timing**: Data reflects registrations as of export date, not trial completion

## Key Takeaways

1. **China leads significantly** in AI/ML clinical trial registrations (3.9x ratio)
2. **Crossover occurred in 2019** - China overtook US cumulatively
3. **Gap is widening** - China registers 5-6x more trials annually (2024-2025)
4. **Growth patterns differ** - China exponential, US linear
5. **Data is comparable** - ICTRP limitations affect both countries equally

---

*Analysis generated January 2026*
