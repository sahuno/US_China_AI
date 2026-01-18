#!/usr/bin/env python3.11
"""
AI/ML Clinical Trials Analysis: China vs US Comparison

This script analyzes clinical trial data from the WHO International Clinical
Trials Registry Platform (ICTRP) to compare AI/ML trial registrations between
China and the United States over time.

Data source: https://trialsearch.who.int/
Search query: "Artificial intelligence" OR "machine learning" OR AI

Output:
- Console statistics (yearly breakdown, cumulative totals)
- ai_ml_trials_yearly.png (bar chart of annual registrations)
- ai_ml_trials_cumulative.png (cumulative growth chart)

Usage:
    python3.11 analyze_trials.py

Requirements:
    - Python 3.11+
    - matplotlib
    - IctrpResults.csv in the same directory
"""

import csv
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker


# Configuration
SCRIPT_DIR = Path(__file__).parent
INPUT_FILE = SCRIPT_DIR / "IctrpResults.csv"
OUTPUT_YEARLY = SCRIPT_DIR / "ai_ml_trials_yearly.png"
OUTPUT_CUMULATIVE = SCRIPT_DIR / "ai_ml_trials_cumulative.png"

# JSON output for website
WEBSITE_DATA_DIR = SCRIPT_DIR / "website" / "public" / "data"
OUTPUT_YEARLY_JSON = WEBSITE_DATA_DIR / "yearly-data.json"
OUTPUT_CUMULATIVE_JSON = WEBSITE_DATA_DIR / "cumulative-data.json"
OUTPUT_METADATA_JSON = WEBSITE_DATA_DIR / "metadata.json"

# Year range for analysis
MIN_YEAR = 2005
MAX_YEAR = 2025


def parse_date(date_str: str) -> datetime | None:
    """
    Parse date from various formats in the ICTRP CSV.

    Supported formats:
    - YYYYMMDD (from Date registration3 field)
    - DD/MM/YYYY (from Date registration field)

    Args:
        date_str: Date string to parse

    Returns:
        datetime object or None if parsing fails
    """
    if not date_str or date_str.strip() == '':
        return None

    date_str = date_str.strip()

    # Try format: YYYYMMDD (from Date registration3)
    if re.match(r'^\d{8}$', date_str):
        try:
            return datetime.strptime(date_str, '%Y%m%d')
        except ValueError:
            pass

    # Try format: DD/MM/YYYY
    if re.match(r'^\d{1,2}/\d{1,2}/\d{4}$', date_str):
        try:
            return datetime.strptime(date_str, '%d/%m/%Y')
        except ValueError:
            pass

    return None


def categorize_country(countries_str: str, register: str) -> set[str]:
    """
    Categorize a trial as China, US, or Other based on countries and registry.

    A trial can belong to multiple categories if it's multinational.

    Args:
        countries_str: Comma-separated list of countries
        register: Source registry name (e.g., 'ChiCTR', 'ClinicalTrials.gov')

    Returns:
        Set of categories ('China', 'US', 'Other')
    """
    categories = set()

    if not countries_str:
        countries_str = ''

    countries_lower = countries_str.lower()

    # Check for China (including Chinese registry as indicator)
    if 'china' in countries_lower or register == 'ChiCTR':
        categories.add('China')

    # Check for US
    if 'united states' in countries_lower or 'usa' in countries_lower:
        categories.add('US')

    if not categories:
        categories.add('Other')

    return categories


def load_and_analyze_data(filepath: Path) -> tuple[dict, dict, int, int]:
    """
    Load ICTRP CSV and analyze trial counts by country and year.

    Args:
        filepath: Path to IctrpResults.csv

    Returns:
        Tuple of (yearly_counts, total_counts, num_trials, num_unparsed)
    """
    yearly_counts = defaultdict(lambda: {'China': 0, 'US': 0, 'Other': 0})
    total_counts = {'China': 0, 'US': 0, 'Other': 0}
    seen_trials = set()
    unparsed = 0

    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            trial_id = row.get('TrialID', '').strip()

            # Skip duplicate trials
            if trial_id in seen_trials:
                continue
            seen_trials.add(trial_id)

            # Parse registration date (try Date registration3 first, then Date registration)
            date = parse_date(row.get('Date registration3', ''))
            if not date:
                date = parse_date(row.get('Date registration', ''))

            if not date:
                unparsed += 1
                continue

            year = date.year

            # Filter to valid year range
            if year < MIN_YEAR or year > MAX_YEAR:
                continue

            # Categorize by country
            countries = row.get('Countries', '')
            register = row.get('Source Register', '')
            categories = categorize_country(countries, register)

            for cat in categories:
                yearly_counts[year][cat] += 1
                total_counts[cat] += 1

    return yearly_counts, total_counts, len(seen_trials), unparsed


def print_summary(yearly_counts: dict, total_counts: dict, num_trials: int, unparsed: int):
    """Print formatted summary statistics to console."""

    print("=" * 60)
    print("AI/ML Clinical Trials: China vs US Comparison")
    print("=" * 60)
    print(f"\nTotal trials analyzed: {num_trials:,}")
    print(f"Trials with unparseable dates: {unparsed}")
    print()

    print("OVERALL TOTALS:")
    print(f"  China: {total_counts['China']:,} trials")
    print(f"  US:    {total_counts['US']:,} trials")
    print(f"  Other: {total_counts['Other']:,} trials")
    print()

    if total_counts['US'] > 0:
        ratio = total_counts['China'] / total_counts['US']
        print(f"  China/US ratio: {ratio:.2f}x")
    print()

    # Year-by-year breakdown
    print("YEAR-BY-YEAR BREAKDOWN:")
    print("-" * 50)
    print(f"{'Year':<6} {'China':>8} {'US':>8} {'Other':>8} {'China/US':>10}")
    print("-" * 50)

    years = sorted(yearly_counts.keys())
    for year in years:
        china = yearly_counts[year]['China']
        us = yearly_counts[year]['US']
        other = yearly_counts[year]['Other']
        ratio_str = f"{china/us:.2f}x" if us > 0 else "N/A"
        print(f"{year:<6} {china:>8} {us:>8} {other:>8} {ratio_str:>10}")
    print("-" * 50)

    # Cumulative totals
    print("\nCUMULATIVE TOTALS OVER TIME:")
    print("-" * 50)
    print(f"{'Year':<6} {'China':>10} {'US':>10} {'China/US':>12}")
    print("-" * 50)

    cum_china = 0
    cum_us = 0
    for year in years:
        cum_china += yearly_counts[year]['China']
        cum_us += yearly_counts[year]['US']
        ratio_str = f"{cum_china/cum_us:.2f}x" if cum_us > 0 else "N/A"
        print(f"{year:<6} {cum_china:>10,} {cum_us:>10,} {ratio_str:>12}")
    print("-" * 50)


def create_charts(yearly_counts: dict, years: list[int]):
    """
    Create and save visualization charts.

    Args:
        yearly_counts: Dictionary of {year: {country: count}}
        years: Sorted list of years
    """
    china_yearly = [yearly_counts[y]['China'] for y in years]
    us_yearly = [yearly_counts[y]['US'] for y in years]

    # Calculate cumulative totals
    china_cumulative = []
    us_cumulative = []
    cum_c, cum_u = 0, 0
    for y in years:
        cum_c += yearly_counts[y]['China']
        cum_u += yearly_counts[y]['US']
        china_cumulative.append(cum_c)
        us_cumulative.append(cum_u)

    # Chart 1: Yearly new registrations (bar chart)
    fig, ax = plt.subplots(figsize=(12, 6))

    x = range(len(years))
    width = 0.35

    bars1 = ax.bar([i - width/2 for i in x], china_yearly, width,
                   label='China', color='#E63946', alpha=0.8)
    bars2 = ax.bar([i + width/2 for i in x], us_yearly, width,
                   label='United States', color='#1D3557', alpha=0.8)

    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Number of New Trial Registrations', fontsize=12)
    ax.set_title('AI/ML Clinical Trials: New Registrations per Year\nChina vs United States',
                 fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(years, rotation=45)
    ax.legend()
    ax.grid(axis='y', alpha=0.3)

    # Add value labels on bars
    for bar in bars1:
        height = bar.get_height()
        if height > 0:
            ax.annotate(f'{int(height)}',
                       xy=(bar.get_x() + bar.get_width() / 2, height),
                       xytext=(0, 3), textcoords="offset points",
                       ha='center', va='bottom', fontsize=8)

    for bar in bars2:
        height = bar.get_height()
        if height > 0:
            ax.annotate(f'{int(height)}',
                       xy=(bar.get_x() + bar.get_width() / 2, height),
                       xytext=(0, 3), textcoords="offset points",
                       ha='center', va='bottom', fontsize=8)

    plt.tight_layout()
    plt.savefig(OUTPUT_YEARLY, dpi=150)
    plt.close()

    # Chart 2: Cumulative registrations (line chart)
    fig, ax = plt.subplots(figsize=(12, 6))

    ax.plot(years, china_cumulative, 'o-', linewidth=2.5, markersize=6,
            color='#E63946', label='China')
    ax.plot(years, us_cumulative, 's-', linewidth=2.5, markersize=6,
            color='#1D3557', label='United States')

    ax.fill_between(years, china_cumulative, alpha=0.2, color='#E63946')
    ax.fill_between(years, us_cumulative, alpha=0.2, color='#1D3557')

    ax.set_xlabel('Year', fontsize=12)
    ax.set_ylabel('Cumulative Number of Trials', fontsize=12)
    ax.set_title('AI/ML Clinical Trials: Cumulative Registrations\nChina vs United States',
                 fontsize=14, fontweight='bold')
    ax.legend(loc='upper left')
    ax.grid(alpha=0.3)

    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, p: format(int(x), ',')))

    plt.tight_layout()
    plt.savefig(OUTPUT_CUMULATIVE, dpi=150)
    plt.close()


def export_to_json(yearly_counts: dict, total_counts: dict, years: list[int]):
    """
    Export data to JSON files for the Next.js website.

    Creates three JSON files:
    - yearly-data.json: Annual trial counts by country
    - cumulative-data.json: Cumulative totals over time
    - metadata.json: Overall statistics and key findings

    Args:
        yearly_counts: Dictionary of {year: {country: count}}
        total_counts: Dictionary of {country: total_count}
        years: Sorted list of years
    """
    # Create output directory if it doesn't exist
    WEBSITE_DATA_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Export yearly data
    yearly_data = []
    for year in years:
        china = yearly_counts[year]['China']
        us = yearly_counts[year]['US']
        other = yearly_counts[year]['Other']
        ratio = round(china / us, 2) if us > 0 else 0

        yearly_data.append({
            'year': year,
            'china': china,
            'us': us,
            'other': other,
            'ratio': ratio
        })

    with open(OUTPUT_YEARLY_JSON, 'w') as f:
        json.dump(yearly_data, f, indent=2)

    # 2. Export cumulative data
    cumulative_data = []
    cum_china, cum_us, cum_other = 0, 0, 0

    for year in years:
        cum_china += yearly_counts[year]['China']
        cum_us += yearly_counts[year]['US']
        cum_other += yearly_counts[year]['Other']
        ratio = round(cum_china / cum_us, 2) if cum_us > 0 else 0

        cumulative_data.append({
            'year': year,
            'china': cum_china,
            'us': cum_us,
            'other': cum_other,
            'ratio': ratio
        })

    with open(OUTPUT_CUMULATIVE_JSON, 'w') as f:
        json.dump(cumulative_data, f, indent=2)

    # 3. Export metadata
    overall_ratio = round(total_counts['China'] / total_counts['US'], 2) if total_counts['US'] > 0 else 0

    # Find crossover year (when China cumulative first exceeded US cumulative)
    crossover_year = None
    cum_china, cum_us = 0, 0
    for year in years:
        cum_china += yearly_counts[year]['China']
        cum_us += yearly_counts[year]['US']
        if cum_china > cum_us and crossover_year is None:
            crossover_year = year

    # Find year with highest China registrations
    max_china_year = max(years, key=lambda y: yearly_counts[y]['China'])
    max_china_count = yearly_counts[max_china_year]['China']

    # Find year with highest US registrations
    max_us_year = max(years, key=lambda y: yearly_counts[y]['US'])
    max_us_count = yearly_counts[max_us_year]['US']

    metadata = {
        'totalCounts': {
            'china': total_counts['China'],
            'us': total_counts['US'],
            'other': total_counts['Other']
        },
        'overallRatio': overall_ratio,
        'crossoverYear': crossover_year,
        'keyFindings': {
            'maxChinaYear': max_china_year,
            'maxChinaCount': max_china_count,
            'maxUSYear': max_us_year,
            'maxUSCount': max_us_count,
            'currentRatio': cumulative_data[-1]['ratio'] if cumulative_data else 0
        },
        'dataSource': 'WHO International Clinical Trials Registry Platform (ICTRP)',
        'searchQuery': '"Artificial intelligence" OR "machine learning" OR AI',
        'yearRange': {
            'start': MIN_YEAR,
            'end': MAX_YEAR
        },
        'lastUpdated': datetime.now().strftime('%Y-%m-%d')
    }

    with open(OUTPUT_METADATA_JSON, 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"\nJSON data exported to {WEBSITE_DATA_DIR}:")
    print(f"  - {OUTPUT_YEARLY_JSON.name}")
    print(f"  - {OUTPUT_CUMULATIVE_JSON.name}")
    print(f"  - {OUTPUT_METADATA_JSON.name}")


def main():
    """Main entry point."""

    if not INPUT_FILE.exists():
        print(f"Error: Input file not found: {INPUT_FILE}")
        print("Please download ICTRP data from https://trialsearch.who.int/")
        return 1

    # Load and analyze data
    yearly_counts, total_counts, num_trials, unparsed = load_and_analyze_data(INPUT_FILE)

    # Print summary
    print_summary(yearly_counts, total_counts, num_trials, unparsed)

    # Create charts
    years = sorted(yearly_counts.keys())
    create_charts(yearly_counts, years)

    print("\nCharts saved to:")
    print(f"  - {OUTPUT_YEARLY}")
    print(f"  - {OUTPUT_CUMULATIVE}")

    # Export JSON data for website
    export_to_json(yearly_counts, total_counts, years)

    return 0


if __name__ == '__main__':
    exit(main())
