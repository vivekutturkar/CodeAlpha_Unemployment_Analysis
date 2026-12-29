"""
UNEMPLOYMENT ANALYSIS WITH PYTHON
A complete exploratory data analysis project.

How to use:
1. Put your unemployment CSV file in the "dataset" folder.
2. Run: python unemployment_analysis.py
3. View generated charts, cleaned data, and report in "output".

The script is designed for the commonly used Kaggle "Unemployment in India"
dataset and attempts to recognize common alternative column names.
"""

from pathlib import Path
import re
import sys
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore", category=FutureWarning)

# ----------------------------
# 1. PROJECT CONFIGURATION
# ----------------------------
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "dataset"
OUTPUT_DIR = BASE_DIR / "output"
COVID_CUTOFF = pd.Timestamp("2020-03-25")

OUTPUT_DIR.mkdir(exist_ok=True)
sns.set_theme(style="whitegrid", palette="deep")


def normalize_name(value):
    """Normalize column names for flexible matching."""
    return re.sub(r"[^a-z0-9]+", "", str(value).strip().lower())


def find_column(columns, aliases, required=True):
    """Find a dataset column using normalized aliases and safe fuzzy matching."""
    normalized = {normalize_name(col): col for col in columns}

    for alias in aliases:
        key = normalize_name(alias)
        if key in normalized:
            return normalized[key]

    # Conservative contains matching for common variants
    for alias in aliases:
        key = normalize_name(alias)
        if len(key) >= 6:
            for norm_col, original_col in normalized.items():
                if key in norm_col or norm_col in key:
                    return original_col

    if required:
        raise ValueError(
            "Could not identify a required column. "
            f"Expected one of: {aliases}. Available columns: {list(columns)}"
        )
    return None


def load_dataset():
    """Load the first CSV found in dataset/, or report a helpful error."""
    csv_files = sorted(DATA_DIR.glob("*.csv"))
    if not csv_files:
        raise FileNotFoundError(
            f"No CSV file found in: {DATA_DIR}\n"
            "Copy your unemployment dataset CSV into the dataset folder."
        )

    if len(csv_files) > 1:
        print("Multiple CSV files found. Using:", csv_files[0].name)

    path = csv_files[0]
    print(f"\nLoading dataset: {path.name}")

    # utf-8-sig handles CSV files that contain a byte-order mark.
    try:
        data = pd.read_csv(path, encoding="utf-8-sig")
    except UnicodeDecodeError:
        data = pd.read_csv(path, encoding="latin-1")

    return data, path


def prepare_data(raw):
    """Clean columns, parse dates, and convert numeric fields."""
    df = raw.copy()
    df.columns = [str(c).replace("\ufeff", "").strip() for c in df.columns]

    date_col = find_column(
        df.columns, ["Date", "Observation Date", "Month"]
    )
    region_col = find_column(
        df.columns, ["Region", "State", "Location", "Area Name"]
    )
    unemployment_col = find_column(
        df.columns,
        [
            "Estimated Unemployment Rate (%)",
            "Unemployment Rate (%)",
            "Unemployment Rate",
            "Unemployment",
        ],
    )
    employed_col = find_column(
        df.columns,
        ["Estimated Employed", "Employed", "Employment", "Number Employed"],
        required=False,
    )
    participation_col = find_column(
        df.columns,
        [
            "Estimated Labour Participation Rate (%)",
            "Estimated Labor Participation Rate (%)",
            "Labour Participation Rate (%)",
            "Labor Participation Rate (%)",
            "Labour Participation Rate",
        ],
        required=False,
    )
    area_col = find_column(
        df.columns, ["Area", "Sector", "Rural Urban"], required=False
    )
    frequency_col = find_column(
        df.columns, ["Frequency", "Periodicity"], required=False
    )

    rename_map = {
        date_col: "Date",
        region_col: "Region",
        unemployment_col: "Unemployment_Rate",
    }
    if employed_col:
        rename_map[employed_col] = "Employed"
    if participation_col:
        rename_map[participation_col] = "Labour_Participation_Rate"
    if area_col:
        rename_map[area_col] = "Area"
    if frequency_col:
        rename_map[frequency_col] = "Frequency"

    df = df.rename(columns=rename_map)

    # Clean text fields.
    for col in ["Region", "Area", "Frequency"]:
        if col in df.columns:
            df[col] = df[col].astype("string").str.strip()

    # Parse dates. The common Kaggle dataset uses DD-MM-YYYY.
    df["Date"] = pd.to_datetime(
        df["Date"].astype("string").str.strip(),
        dayfirst=True,
        errors="coerce",
    )

    numeric_cols = [
        "Unemployment_Rate",
        "Employed",
        "Labour_Participation_Rate",
    ]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(
                df[col].astype("string").str.replace(",", "", regex=False),
                errors="coerce",
            )

    before_rows = len(df)
    df = df.drop_duplicates()
    duplicate_rows_removed = before_rows - len(df)

    missing_before = df.isna().sum()

    # A valid date, region and unemployment rate are essential for this project.
    df = df.dropna(subset=["Date", "Region", "Unemployment_Rate"])
    df = df[df["Unemployment_Rate"].between(0, 100)]
    df = df.sort_values(["Date", "Region"]).reset_index(drop=True)

    if df.empty:
        raise ValueError(
            "No usable rows remain after cleaning. Check date format and "
            "unemployment-rate values in your CSV."
        )

    df["Year"] = df["Date"].dt.year
    df["Month_Number"] = df["Date"].dt.month
    df["Month_Name"] = df["Date"].dt.strftime("%b")
    df["Period"] = np.where(
        df["Date"] < COVID_CUTOFF,
        "Before COVID-19 cutoff",
        "From COVID-19 cutoff onward",
    )

    cleaning_info = {
        "duplicate_rows_removed": duplicate_rows_removed,
        "missing_values_before_required_row_removal": missing_before,
        "rows_after_cleaning": len(df),
    }
    return df, cleaning_info


def save_plot(filename):
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Saved chart: output/{filename}")


def create_visualizations(df):
    """Create all project charts."""
    # Overall trend: average unemployment by month.
    monthly = (
        df.groupby(pd.Grouper(key="Date", freq="MS"))["Unemployment_Rate"]
        .mean()
        .dropna()
    )

    plt.figure(figsize=(12, 6))
    plt.plot(monthly.index, monthly.values, marker="o", linewidth=2)
    plt.axvline(
        COVID_CUTOFF,
        color="red",
        linestyle="--",
        label="COVID-19 lockdown reference (25 Mar 2020)",
    )
    plt.title("Monthly Average Unemployment Rate")
    plt.xlabel("Month")
    plt.ylabel("Unemployment rate (%)")
    plt.legend()
    plt.xticks(rotation=45)
    save_plot("01_overall_unemployment_trend.png")

    # State/region comparison.
    region_avg = (
        df.groupby("Region")["Unemployment_Rate"]
        .mean()
        .sort_values(ascending=False)
    )
    plt.figure(figsize=(11, max(6, len(region_avg) * 0.32)))
    sns.barplot(x=region_avg.values, y=region_avg.index)
    plt.title("Average Unemployment Rate by Region")
    plt.xlabel("Average unemployment rate (%)")
    plt.ylabel("Region")
    save_plot("02_region_comparison.png")

    # COVID comparison, with counts and averages.
    covid_summary = (
        df.groupby("Period")["Unemployment_Rate"]
        .agg(["mean", "median", "count"])
        .reindex(["Before COVID-19 cutoff", "From COVID-19 cutoff onward"])
    )
    plt.figure(figsize=(9, 5))
    sns.barplot(
        x=covid_summary.index,
        y=covid_summary["mean"].values,
    )
    plt.title("Average Unemployment: Before vs From COVID-19 Cutoff")
    plt.xlabel("")
    plt.ylabel("Average unemployment rate (%)")
    plt.xticks(rotation=10)
    save_plot("03_covid_comparison.png")

    # Seasonal pattern: average for each calendar month across available years.
    month_order = list(range(1, 13))
    seasonal = (
        df.groupby("Month_Number")["Unemployment_Rate"]
        .mean()
        .reindex(month_order)
        .dropna()
    )
    month_labels = [pd.Timestamp(2000, m, 1).strftime("%b") for m in seasonal.index]
    plt.figure(figsize=(11, 5))
    sns.lineplot(x=month_labels, y=seasonal.values, marker="o", linewidth=2)
    plt.title("Average Unemployment Rate by Calendar Month")
    plt.xlabel("Month")
    plt.ylabel("Average unemployment rate (%)")
    save_plot("04_monthly_seasonal_pattern.png")

    # Year-wise monthly pattern, useful to check if apparent seasonality repeats.
    year_month = (
        df.groupby(["Year", "Month_Number"])["Unemployment_Rate"]
        .mean()
        .reset_index()
    )

    pivot = year_month.pivot(
        index="Year", columns="Month_Number", values="Unemployment_Rate"
    )

    pivot = pivot.reindex(columns=month_order)

    # Convert missing values safely to NumPy NaN.
    pivot = pivot.astype("float64")

    # Replace missing values with NaN for safe heatmap rendering.
    pivot = pivot.replace([np.inf, -np.inf], np.nan)

    pivot.columns = [
        pd.Timestamp(2000, int(m), 1).strftime("%b")
        for m in pivot.columns
    ]

    plt.figure(figsize=(12, max(4, len(pivot) * 0.65)))

    sns.heatmap(
        pivot,
        annot=True,
        fmt=".1f",
        cmap="YlOrRd",
        mask=pivot.isna()
    )

    plt.title("Unemployment Rate by Year and Month")
    plt.xlabel("Month")
    plt.ylabel("Year")
    save_plot("05_year_month_heatmap.png")

    # Rural/urban or other area comparison, if available.
    if "Area" in df.columns and df["Area"].notna().any():
        area_avg = df.groupby("Area")["Unemployment_Rate"].mean().sort_values(
            ascending=False
        )
        plt.figure(figsize=(8, 5))
        sns.barplot(x=area_avg.index, y=area_avg.values)
        plt.title("Average Unemployment Rate by Area")
        plt.xlabel("Area")
        plt.ylabel("Average unemployment rate (%)")
        plt.xticks(rotation=15)
        save_plot("06_area_comparison.png")

    # Correlation heatmap, if at least two numeric indicators exist.
    correlation_cols = [
        c for c in
        ["Unemployment_Rate", "Employed", "Labour_Participation_Rate"]
        if c in df.columns and df[c].notna().sum() > 1
    ]
    if len(correlation_cols) >= 2:
        corr = df[correlation_cols].corr(numeric_only=True)
        plt.figure(figsize=(7, 5))
        sns.heatmap(corr, annot=True, cmap="coolwarm", center=0, fmt=".2f")
        plt.title("Correlation Between Employment Indicators")
        save_plot("07_correlation_heatmap.png")

    return monthly, region_avg, covid_summary, seasonal


def write_report(df, cleaning_info, region_avg, seasonal):
    """Write a text report with key statistics and cautious interpretations."""
    overall_mean = df["Unemployment_Rate"].mean()
    overall_median = df["Unemployment_Rate"].median()
    highest_row = df.loc[df["Unemployment_Rate"].idxmax()]
    lowest_row = df.loc[df["Unemployment_Rate"].idxmin()]

    before = df.loc[df["Date"] < COVID_CUTOFF, "Unemployment_Rate"]
    after = df.loc[df["Date"] >= COVID_CUTOFF, "Unemployment_Rate"]

    lines = [
        "UNEMPLOYMENT ANALYSIS WITH PYTHON - SUMMARY REPORT",
        "=" * 58,
        "",
        f"Rows analyzed: {len(df):,}",
        f"Date range: {df['Date'].min().date()} to {df['Date'].max().date()}",
        f"Regions represented: {df['Region'].nunique()}",
        f"Duplicate rows removed: {cleaning_info['duplicate_rows_removed']}",
        "",
        "OVERALL STATISTICS",
        "-" * 58,
        f"Mean unemployment rate: {overall_mean:.2f}%",
        f"Median unemployment rate: {overall_median:.2f}%",
        f"Highest observation: {highest_row['Unemployment_Rate']:.2f}% "
        f"({highest_row['Region']}, {highest_row['Date'].date()})",
        f"Lowest observation: {lowest_row['Unemployment_Rate']:.2f}% "
        f"({lowest_row['Region']}, {lowest_row['Date'].date()})",
        "",
        "COVID-19 PERIOD COMPARISON",
        "-" * 58,
        f"Reference cutoff: {COVID_CUTOFF.date()}",
        f"Mean before cutoff: {before.mean():.2f}% (n={before.count()})"
        if not before.empty else "Mean before cutoff: unavailable",
        f"Mean from cutoff onward: {after.mean():.2f}% (n={after.count()})"
        if not after.empty else "Mean from cutoff onward: unavailable",
    ]

    if not before.empty and not after.empty:
        difference = after.mean() - before.mean()
        lines.append(
            f"Difference (after minus before): {difference:+.2f} percentage points"
        )
        lines.append(
            "Interpretation: this is a descriptive comparison, not proof that "
            "COVID-19 alone caused the difference."
        )

    lines += [
        "",
        "HIGHEST-AVERAGE UNEMPLOYMENT REGIONS",
        "-" * 58,
    ]
    for region, value in region_avg.head(5).items():
        lines.append(f"{region}: {value:.2f}%")

    lines += [
        "",
        "MONTHLY PATTERN (AVERAGE ACROSS AVAILABLE YEARS)",
        "-" * 58,
    ]
    for month, value in seasonal.items():
        month_name = pd.Timestamp(2000, int(month), 1).strftime("%B")
        lines.append(f"{month_name}: {value:.2f}%")

    lines += [
        "",
        "POLICY AREAS TO CONSIDER",
        "-" * 58,
        "1. Target skill development and job matching in regions with persistently",
        "   high unemployment.",
        "2. Strengthen support for small businesses and workers during economic",
        "   shocks.",
        "3. Expand rural livelihood options and off-season employment.",
        "4. Improve access to vocational training, apprenticeships and career",
        "   guidance for young people.",
        "5. Track labour-force participation alongside unemployment; a falling",
        "   unemployment rate does not always mean more people found jobs.",
        "",
        "LIMITATIONS",
        "-" * 58,
        "- The COVID-19 cutoff is a simple before/after split.",
        "- The dataset's coverage and survey methodology affect interpretation.",
        "- Monthly averages across years suggest possible seasonality but do not",
        "  establish a recurring seasonal effect by themselves.",
        "- These descriptive results do not establish causation.",
    ]

    (OUTPUT_DIR / "analysis_summary.txt").write_text(
        "\n".join(lines), encoding="utf-8"
    )


def main():
    try:
        raw, source_path = load_dataset()
        print("\nOriginal dataset shape:", raw.shape)
        print("Original columns:", raw.columns.tolist())

        df, cleaning_info = prepare_data(raw)

        print("\nCleaned dataset shape:", df.shape)
        print("\nMissing values after cleaning:")
        print(df.isna().sum())

        # Save cleaned data.
        df.to_csv(OUTPUT_DIR / "cleaned_unemployment_data.csv", index=False)

        # Save a data-quality report.
        missing_report = cleaning_info["missing_values_before_required_row_removal"]
        missing_report.to_csv(OUTPUT_DIR / "missing_values_report.csv", header=["missing_count"])

        _, region_avg, covid_summary, seasonal = create_visualizations(df)
        write_report(df, cleaning_info, region_avg, seasonal)

        print("\nCOVID-19 comparison:")
        print(covid_summary)
        print("\nTop 5 regions by average unemployment:")
        print(region_avg.head(5))
        print("\nMonthly average pattern:")
        print(seasonal)

        print("\nSUCCESS: Analysis completed.")
        print(f"Source dataset: {source_path.name}")
        print(f"Check your results in: {OUTPUT_DIR}")

    except Exception as error:
        print("\nPROJECT ERROR")
        print("-" * 50)
        print(error)
        print("\nTroubleshooting:")
        print("1. Confirm that your CSV is inside the dataset folder.")
        print("2. Confirm that it includes Date, Region/State, and an unemployment-rate column.")
        print("3. Check the column names printed above if the script cannot recognize them.")
        sys.exit(1)


if __name__ == "__main__":
    main()
