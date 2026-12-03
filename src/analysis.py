from pathlib import Path
import argparse
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INPUT = ROOT / "dataset" / "marketing_data.csv"
OUTPUT_DIR = ROOT / "outputs"
REPORT_DIR = ROOT / "reports"

NUMERIC_COLUMNS = [
    "Spend", "Impressions", "Clicks", "Conversions", "Revenue", "Customers"
]

def load_data(path: Path) -> pd.DataFrame:
    """Load campaign data and parse the campaign date."""
    df = pd.read_csv(path)
    required = {
        "Campaign_ID", "Date", "Channel", "Campaign_Name", "Spend",
        "Impressions", "Clicks", "Conversions", "Revenue", "Customers"
    }
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    for col in NUMERIC_COLUMNS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    return df

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """Remove duplicate campaign IDs and handle missing/invalid values."""
    clean = df.copy()
    clean = clean.drop_duplicates(subset=["Campaign_ID"], keep="first")
    clean["Campaign_Name"] = clean["Campaign_Name"].fillna("Unknown Campaign")
    clean["Channel"] = clean["Channel"].fillna("Unknown Channel")
    clean = clean.dropna(subset=["Date"])

    # A missing revenue value is not automatically zero in real business data.
    # For this practice dataset, fill it with zero and document this assumption.
    clean["Revenue"] = clean["Revenue"].fillna(0)

    for col in ["Spend", "Impressions", "Clicks", "Conversions", "Customers"]:
        clean[col] = clean[col].fillna(0)

    # Enforce non-negative measures and logical event relationships.
    for col in NUMERIC_COLUMNS:
        clean[col] = clean[col].clip(lower=0)
    clean["Clicks"] = np.minimum(clean["Clicks"], clean["Impressions"])
    clean["Conversions"] = np.minimum(clean["Conversions"], clean["Clicks"])
    clean["Customers"] = np.minimum(clean["Customers"], clean["Conversions"])

    clean["Impressions"] = clean["Impressions"].round().astype(int)
    clean["Clicks"] = clean["Clicks"].round().astype(int)
    clean["Conversions"] = clean["Conversions"].round().astype(int)
    clean["Customers"] = clean["Customers"].round().astype(int)
    return clean

def add_kpis(df: pd.DataFrame) -> pd.DataFrame:
    """Add campaign-level marketing KPIs. ROI is expressed as a percentage."""
    result = df.copy()
    result["ROI"] = np.where(
        result["Spend"] > 0,
        ((result["Revenue"] - result["Spend"]) / result["Spend"]) * 100,
        np.nan
    )
    result["CTR"] = np.where(
        result["Impressions"] > 0,
        result["Clicks"] / result["Impressions"] * 100,
        np.nan
    )
    result["CPC"] = np.where(result["Clicks"] > 0, result["Spend"] / result["Clicks"], np.nan)
    result["CPA"] = np.where(
        result["Conversions"] > 0,
        result["Spend"] / result["Conversions"],
        np.nan
    )
    result["Conversion_Rate"] = np.where(
        result["Clicks"] > 0,
        result["Conversions"] / result["Clicks"] * 100,
        np.nan
    )
    result["ROAS"] = np.where(result["Spend"] > 0, result["Revenue"] / result["Spend"], np.nan)
    return result

def channel_summary(df: pd.DataFrame) -> pd.DataFrame:
    grouped = df.groupby("Channel", dropna=False).agg(
        Campaigns=("Campaign_ID", "nunique"),
        Spend=("Spend", "sum"),
        Revenue=("Revenue", "sum"),
        Impressions=("Impressions", "sum"),
        Clicks=("Clicks", "sum"),
        Conversions=("Conversions", "sum"),
        Customers=("Customers", "sum")
    ).reset_index()
    grouped["ROI"] = np.where(
        grouped["Spend"] > 0,
        (grouped["Revenue"] - grouped["Spend"]) / grouped["Spend"] * 100,
        np.nan
    )
    grouped["ROAS"] = np.where(grouped["Spend"] > 0, grouped["Revenue"] / grouped["Spend"], np.nan)
    grouped["CTR"] = np.where(grouped["Impressions"] > 0, grouped["Clicks"] / grouped["Impressions"] * 100, np.nan)
    grouped["CPC"] = np.where(grouped["Clicks"] > 0, grouped["Spend"] / grouped["Clicks"], np.nan)
    grouped["CPA"] = np.where(grouped["Conversions"] > 0, grouped["Spend"] / grouped["Conversions"], np.nan)
    grouped["Conversion_Rate"] = np.where(grouped["Clicks"] > 0, grouped["Conversions"] / grouped["Clicks"] * 100, np.nan)
    return grouped.sort_values("ROI", ascending=False)

def budget_recommendation(summary: pd.DataFrame, total_budget: float | None = None) -> pd.DataFrame:
    """
    Illustrative allocation: distribute budget in proportion to positive channel ROI.
    This is a screening model, not a causal or statistically validated optimizer.
    """
    result = summary[["Channel", "Spend", "Revenue", "ROI", "ROAS"]].copy()
    budget = float(total_budget if total_budget is not None else result["Spend"].sum())
    positive_roi = result["ROI"].clip(lower=0).fillna(0)
    if positive_roi.sum() == 0:
        result["Suggested_Budget"] = budget / max(len(result), 1)
    else:
        result["Suggested_Budget"] = budget * positive_roi / positive_roi.sum()
    result["Budget_Change"] = result["Suggested_Budget"] - result["Spend"]
    result["Suggested_Budget_Share_Pct"] = result["Suggested_Budget"] / budget * 100 if budget else 0
    return result.sort_values("Suggested_Budget", ascending=False)

def create_charts(df: pd.DataFrame, summary: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    plt.figure(figsize=(10, 6))
    revenue_plot = summary.sort_values("Revenue", ascending=False)
    plt.bar(revenue_plot["Channel"], revenue_plot["Revenue"])
    plt.title("Revenue by Marketing Channel")
    plt.xlabel("")
    plt.ylabel("Revenue (INR)")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "revenue_by_channel.png", dpi=160)
    plt.close()

    plt.figure(figsize=(10, 6))
    roi_plot = summary.sort_values("ROI", ascending=False)
    plt.bar(roi_plot["Channel"], roi_plot["ROI"])
    plt.title("ROI by Marketing Channel")
    plt.xlabel("")
    plt.ylabel("ROI (%)")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "roi_by_channel.png", dpi=160)
    plt.close()

    monthly = df.assign(Month=df["Date"].dt.to_period("M").dt.to_timestamp()).groupby("Month").agg(
        Spend=("Spend", "sum"), Revenue=("Revenue", "sum")
    ).reset_index()
    monthly.plot(x="Month", y=["Spend", "Revenue"], figsize=(11, 5), marker="o")
    plt.title("Monthly Marketing Spend vs Revenue")
    plt.ylabel("Amount (INR)")
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "monthly_spend_revenue.png", dpi=160)
    plt.close()

def main():
    parser = argparse.ArgumentParser(description="Marketing Spend ROI & Budget Reallocation Analysis")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Path to marketing CSV")
    parser.add_argument("--budget", type=float, default=None, help="Optional total budget to allocate")
    args = parser.parse_args()

    raw = load_data(args.input)
    clean = clean_data(raw)
    kpis = add_kpis(clean)
    summary = channel_summary(kpis)
    allocation = budget_recommendation(summary, args.budget)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    clean.to_csv(OUTPUT_DIR / "cleaned_marketing_data.csv", index=False)
    kpis.to_csv(OUTPUT_DIR / "campaign_kpis.csv", index=False)
    summary.to_csv(OUTPUT_DIR / "channel_performance.csv", index=False)
    allocation.to_csv(OUTPUT_DIR / "budget_recommendation.csv", index=False)
    create_charts(kpis, summary)

    total_spend = clean["Spend"].sum()
    total_revenue = clean["Revenue"].sum()
    overall_roi = ((total_revenue - total_spend) / total_spend * 100) if total_spend else np.nan

    print("\\n=== DATA QUALITY ===")
    print(f"Raw rows: {len(raw):,}")
    print(f"Clean rows: {len(clean):,}")
    print(f"Removed duplicate campaign IDs: {len(raw) - len(clean):,}")
    print("\\n=== OVERALL PERFORMANCE ===")
    print(f"Total spend: INR {total_spend:,.2f}")
    print(f"Total revenue: INR {total_revenue:,.2f}")
    print(f"Overall ROI: {overall_roi:,.2f}%")
    print("\\n=== CHANNEL PERFORMANCE ===")
    print(summary.round(2).to_string(index=False))
    print("\\n=== ILLUSTRATIVE BUDGET ALLOCATION ===")
    print(allocation.round(2).to_string(index=False))
    print(f"\\nOutputs saved in: {OUTPUT_DIR}")

if __name__ == "__main__":
    main()
