from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent

def load_dataset():
    scored = ROOT / "master_daily_scored.parquet"
    daily = ROOT / "master_daily.parquet"
    anon = ROOT / "data/anonymized_daily_cohort.csv"
    if scored.exists():
        print("Loaded personal dataset: master_daily_scored.parquet")
        return pd.read_parquet(scored).sort_values("date").reset_index(drop=True)
    if daily.exists():
        print("Loaded personal dataset: master_daily.parquet")
        return pd.read_parquet(daily).sort_values("date").reset_index(drop=True)
    print("Loaded public anonymized cohort: data/anonymized_daily_cohort.csv")
    df = pd.read_csv(anon)
    df["date"] = pd.to_datetime(df["year_month"] + "-15")
    return df.sort_values("day_index").reset_index(drop=True)

def main():
    df = load_dataset()
    df["hours_asleep"] = df["minutes_asleep"] / 60.0
    df["next_day_rhr"] = df["daily_rhr_bpm"].shift(-1)

    print(f"\nTotal days in cohort: {len(df)} | Nights with sleep logs: {df['minutes_asleep'].notna().sum()}")
    print(f"Mean sleep duration : {df['hours_asleep'].mean():.2f} hrs")
    print(f"Mean resting HR     : {df['daily_rhr_bpm'].mean():.1f} bpm")
    print(f"Mean overnight HRV  : {df['hrv_rmssd_ms'].mean():.1f} ms")

    df["rem_minutes"] = df["minutes_asleep"] * (df["rem_sleep_percent"] / 100.0)
    df["asleep_capped_480"] = np.minimum(df["minutes_asleep"], 480.0)
    df["asleep_excess_480"] = np.maximum(df["minutes_asleep"] - 480.0, 0.0)
    feats = [
        "asleep_capped_480", "asleep_excess_480", "deep_sleep_minutes", "rem_minutes",
        "hr_below_resting_hr", "restlessness_normalized", "waso_count_all_wake_time", "sleep_efficiency_pct"
    ]
    sub = df.dropna(subset=feats + ["overall_score"]).copy()
    X = np.column_stack([np.ones(len(sub)), sub[feats].to_numpy()])
    y = sub["overall_score"].to_numpy()
    w, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    y_pred = X @ w
    r2 = 1.0 - np.sum((y - y_pred) ** 2) / np.sum((y - np.mean(y)) ** 2)
    mae = np.mean(np.abs(y - y_pred))
    print("\n[Audit 1] Piece-Wise Linear Reverse-Engineering of Google Sleep Score:")
    print(f"  R-squared = {r2:.4f} | MAE = {mae:.2f} pts (n = {len(sub)} nights)")

    bins = [0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 14.0]
    labels = ["<5.5h", "5.5-6.0h", "6.0-6.5h", "6.5-7.0h", "7.0-7.5h", "7.5-8.0h", "8.0-8.5h", ">8.5h"]
    df["dur_bin"] = pd.cut(df["hours_asleep"], bins=bins, labels=labels, right=False)
    stats = df.groupby("dur_bin", observed=False).agg(
        n=("hours_asleep", "count"),
        rhr_mean=("next_day_rhr", "mean"),
        hrv_mean=("hrv_rmssd_ms", "mean"),
    ).reset_index()
    valid = stats[stats["n"] >= 10].dropna().copy()
    z_rhr = (valid["rhr_mean"] - valid["rhr_mean"].mean()) / (valid["rhr_mean"].std() or 1.0)
    z_hrv = (valid["hrv_mean"] - valid["hrv_mean"].mean()) / (valid["hrv_mean"].std() or 1.0)
    valid["recovery_index"] = z_hrv - z_rhr
    best = valid.loc[valid["recovery_index"].idxmax()]
    print(f"\n[Audit 2] Empirical Sleep Sweet Spot: {best['dur_bin']} (n = {int(best['n'])} nights)")
    print(f"  Next-Day RHR = {best['rhr_mean']:.2f} bpm | Overnight HRV = {best['hrv_mean']:.2f} ms")

if __name__ == "__main__":
    main()
