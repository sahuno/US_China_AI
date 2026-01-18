# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains a data analysis comparing AI/ML clinical trial registrations between China and the United States using WHO International Clinical Trials Registry Platform (ICTRP) data. The analysis reveals that China leads the US in AI/ML clinical trial registrations by a ratio of 3.9:1 (2,545 vs 654 trials), with China overtaking the US cumulatively in 2019.

## Running the Analysis

### Prerequisites
- Python 3.11+ (specified in shebang)
- matplotlib library

### Data Files
The analysis requires compressed CSV data files:
- `IctrpResults.zip` - Contains ICTRP export data (IctrpResults.csv with ~6,813 trials)
- Archive contains: `IctrpResults.csv` (20.3 MB)

### Execute Analysis
```bash
python3.11 analyze_trials.py
```

This generates:
- Console output with yearly/cumulative statistics
- `ai_ml_trials_yearly.png` - Bar chart of annual registrations
- `ai_ml_trials_cumulative.png` - Cumulative growth line chart

## Code Architecture

### Main Script: `analyze_trials.py`

The script follows a functional pipeline design:

1. **Data Loading & Parsing** (`load_and_analyze_data`)
   - Reads ICTRP CSV export using Python's csv.DictReader
   - Handles duplicate trials via trial ID deduplication
   - Primary date source: `Date registration3` field (YYYYMMDD)
   - Fallback date source: `Date registration` field (DD/MM/YYYY)
   - Year range filtering: 2005-2025

2. **Country Categorization** (`categorize_country`)
   - China: `Countries` field contains "China" OR `Source Register` == "ChiCTR"
   - US: `Countries` field contains "United States" or "USA"
   - Other: All remaining trials
   - Supports multinational trials (can belong to multiple categories)

3. **Date Parsing** (`parse_date`)
   - Handles two date formats:
     - YYYYMMDD (from Date registration3)
     - DD/MM/YYYY (from Date registration field)
   - Returns datetime object or None if unparseable

4. **Output Generation**
   - `print_summary`: Console statistics in formatted tables
   - `create_charts`: Two matplotlib visualizations
     - Grouped bar chart (yearly new registrations)
     - Line chart with fill (cumulative totals)

### Data Structures

**Yearly counts dictionary:**
```python
defaultdict(lambda: {'China': 0, 'US': 0, 'Other': 0})
# Key: year (int), Value: dict of country counts
```

**Total counts:**
```python
{'China': int, 'US': int, 'Other': int}
```

## Key Data Quality Considerations

### ICTRP Search Limitations
ICTRP standard search only queries specific fields (title, sponsor, health condition, intervention, countries, IDs) and **does NOT search**:
- Brief Summary/Description
- Outcome measures
- Study design details

This means trials mentioning AI/ML only in descriptions are excluded. However, this limitation applies equally to all registries, making the China vs US comparison valid.

### Validation Against ClinicalTrials.gov
- ICTRP captures ~40.8% of US trials from ClinicalTrials.gov (406/995)
- 589 US trials missing due to keyword placement in non-searched fields
- Absolute numbers are underestimates for both countries, but ratio remains valid

## Data Refresh Process

To update the analysis with new ICTRP data:

1. Download ICTRP Data:
   - Go to https://trialsearch.who.int/
   - Search: `"Artificial intelligence" OR "machine learning" OR AI`
   - Export all results to CSV
   - Replace the CSV inside `IctrpResults.zip` or place as `IctrpResults.csv`

2. Re-run analysis:
   ```bash
   python3.11 analyze_trials.py
   ```

## Important Constants

- `MIN_YEAR = 2005` - Start of analysis period
- `MAX_YEAR = 2025` - End of analysis period
- Chart DPI: 150
- Figure size: (12, 6) for both charts
- China color: #E63946 (red)
- US color: #1D3557 (blue)

## Expected Output Format

Console output includes:
- Total trials analyzed and unparseable date count
- Overall totals for China/US/Other with China/US ratio
- Year-by-year breakdown table with annual ratios
- Cumulative totals over time with running ratios

Charts are saved with:
- 150 DPI resolution
- Value labels on bar chart elements
- Formatted axis labels (comma-separated thousands)
- Tight layout to prevent label cutoff