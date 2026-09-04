"""
=============================================================================
GreenLab ML Engine v2.0  —  Green Computer Lab Power Usage Analysis System
Author : CSE 407 Midterm Project Group
Dataset: Real-world Inspired University Lab Energy Data (30-day telemetry)
Model  : Random Forest Regressor (Scikit-Learn)
=============================================================================
"""

import os
import json
import random
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')   # headless backend for server environments
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler
from sklearn.inspection import permutation_importance

# ─── 0. Config ────────────────────────────────────────────────────────────────
RANDOM_SEED   = 42
N_PCS         = 50
WATT_ACTIVE   = 180.0
WATT_IDLE     = 95.0
WATT_SLEEP    = 10.0
WATT_SHUTDOWN = 0.0
RATE_BDT      = 12.00      # Electricity rate (BDT / kWh)
EMISSION_FACTOR = 0.55     # kg CO2 per kWh (Bangladesh Grid)
PLOT_DIR      = "ml_plots"
os.makedirs(PLOT_DIR, exist_ok=True)

random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

# ─── 1. Generate 30-Day Real-World Inspired Dataset ───────────────────────────
print("=" * 65)
print("  GreenLab ML Engine v2.0")
print("  Green Computer Lab Power Usage Analysis System")
print("=" * 65)
print("\n[STEP 1] Generating 30-day lab telemetry dataset...")

rows = []
start = datetime(2026, 6, 1)

for day in range(30):
    dt = start + timedelta(days=day)
    is_weekend = int(dt.weekday() >= 5)
    is_friday  = int(dt.weekday() == 4)

    for hour in range(24):
        # ── Realistic usage profile ──────────────────────────────────────────
        if not is_weekend:
            if 8 <= hour <= 11:        # Morning peak class hours
                active = random.randint(38, 50)
            elif 12 <= hour <= 13:     # Lunch break dip
                active = random.randint(15, 30)
            elif 14 <= hour <= 17:     # Afternoon peak
                active = random.randint(35, 50)
            elif 18 <= hour <= 20:     # Evening session
                active = random.randint(10, 25)
            elif 21 <= hour <= 23:     # Night — waste zone
                active = random.randint(0, 5)
            else:                      # 00-07 — overnight waste
                active = random.randint(0, 3)
        elif is_friday:
            active = random.randint(5, 20) if 8 <= hour <= 12 else random.randint(0, 5)
        else:                          # Saturday/Sunday waste
            active = random.randint(0, 5)

        idle = min(N_PCS - active, max(0, random.randint(3, 18)))
        sleep = min(N_PCS - active - idle, max(0, random.randint(0, 8)))
        shutdown = N_PCS - active - idle - sleep

        # ── Energy calculation (Equation 1) ──────────────────────────────────
        energy_kWh = (active*WATT_ACTIVE + idle*WATT_IDLE + sleep*WATT_SLEEP) / 1000.0
        cost_bdt   = energy_kWh * RATE_BDT
        co2_kg     = energy_kWh * EMISSION_FACTOR

        # ── Optimised (policy applied) ───────────────────────────────────────
        idle_opt   = 0          # Policy eliminates idle → force sleep
        sleep_opt  = idle + sleep
        shutdown_opt = N_PCS - active - sleep_opt
        energy_opt = (active*WATT_ACTIVE + sleep_opt*WATT_SLEEP) / 1000.0
        cost_opt   = energy_opt * RATE_BDT
        co2_opt    = energy_opt * EMISSION_FACTOR

        rows.append({
            "date"        : dt.strftime("%Y-%m-%d"),
            "hour"        : hour,
            "day_of_week" : dt.weekday(),
            "is_weekend"  : is_weekend,
            "is_friday"   : is_friday,
            "active_pcs"  : active,
            "idle_pcs"    : idle,
            "sleep_pcs"   : sleep,
            "shutdown_pcs": shutdown,
            "energy_kWh"  : round(energy_kWh, 4),
            "cost_bdt"    : round(cost_bdt, 2),
            "co2_kg"      : round(co2_kg, 4),
            "energy_opt_kWh" : round(energy_opt, 4),
            "cost_opt_bdt"   : round(cost_opt, 2),
            "co2_opt_kg"     : round(co2_opt, 4),
        })

df = pd.DataFrame(rows)
df.to_csv("lab_telemetry_historical.csv", index=False)
print(f"  [+] Dataset created: {len(df)} hourly rows (720 data points)")
print(f"  [+] Columns: {list(df.columns)}")

# ─── 2. Descriptive Statistics ───────────────────────────────────────────────
print("\n[STEP 2] Descriptive Statistics:")
daily = df.groupby("date").agg(
    total_energy_kWh=("energy_kWh","sum"),
    total_energy_opt=("energy_opt_kWh","sum"),
    avg_active=("active_pcs","mean"),
    avg_idle=("idle_pcs","mean"),
    total_cost_bdt=("cost_bdt","sum"),
    total_co2_kg=("co2_kg","sum"),
    total_cost_opt=("cost_opt_bdt","sum"),
    total_co2_opt=("co2_opt_kg","sum")
).reset_index()

print(f"  Mean Daily Energy (Unoptimised) : {daily['total_energy_kWh'].mean():.2f} kWh")
print(f"  Mean Daily Energy (Optimised)   : {daily['total_energy_opt'].mean():.2f} kWh")
print(f"  Max Daily Energy                : {daily['total_energy_kWh'].max():.2f} kWh")
print(f"  Min Daily Energy                : {daily['total_energy_kWh'].min():.2f} kWh")
print(f"  Std Dev                         : {daily['total_energy_kWh'].std():.2f} kWh")
total_kwh      = daily["total_energy_kWh"].sum()
total_kwh_opt  = daily["total_energy_opt"].sum()
total_saving_kwh = total_kwh - total_kwh_opt
saving_pct     = (total_saving_kwh / total_kwh) * 100
total_cost_save = daily["total_cost_bdt"].sum() - daily["total_cost_opt"].sum()
total_co2_save  = daily["total_co2_kg"].sum() - daily["total_co2_opt"].sum()
print(f"\n  30-Day Total Energy (Unopt.)    : {total_kwh:.2f} kWh")
print(f"  30-Day Total Energy (Opt.)      : {total_kwh_opt:.2f} kWh")
print(f"  30-Day Energy Saved             : {total_saving_kwh:.2f} kWh ({saving_pct:.2f}%)")
print(f"  30-Day Cost Saved               : {total_cost_save:.2f} BDT")
print(f"  30-Day CO2 Prevented            : {total_co2_save:.2f} kg")

# ─── 3. Waste Pattern Analysis ───────────────────────────────────────────────
print("\n[STEP 3] Waste Pattern Detection:")
overnight_waste = df[(df["hour"] >= 21) | (df["hour"] <= 7)]
overnight_kwh   = overnight_waste["energy_kWh"].sum()
weekend_waste   = df[df["is_weekend"] == 1]
weekend_kwh     = weekend_waste["energy_kWh"].sum()
print(f"  Overnight Waste (9PM–7AM):  {overnight_kwh:.2f} kWh / 30 days")
print(f"  Weekend Waste:              {weekend_kwh:.2f} kWh / 30 days")

# ─── 4. Machine Learning Model Training ──────────────────────────────────────
print("\n[STEP 4] Training Random Forest Regression Model...")
features = ["hour", "day_of_week", "is_weekend", "is_friday",
            "active_pcs", "idle_pcs", "sleep_pcs"]
target   = "energy_kWh"
X = df[features]
y = df[target]
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=RANDOM_SEED)

rf_model = RandomForestRegressor(n_estimators=200, max_depth=12, random_state=RANDOM_SEED, n_jobs=-1)
rf_model.fit(X_train, y_train)
y_pred   = rf_model.predict(X_test)
rmse_rf  = np.sqrt(mean_squared_error(y_test, y_pred))
mae_rf   = mean_absolute_error(y_test, y_pred)
r2_rf    = r2_score(y_test, y_pred)
cv_score = cross_val_score(rf_model, X, y, cv=5, scoring="r2").mean()

print(f"  Random Forest — RMSE: {rmse_rf:.4f} | MAE: {mae_rf:.4f} | R²: {r2_rf:.4f} | CV-R²: {cv_score:.4f}")

# Compare with Linear Regression
lr_model = LinearRegression()
lr_model.fit(X_train, y_train)
y_pred_lr = lr_model.predict(X_test)
rmse_lr   = np.sqrt(mean_squared_error(y_test, y_pred_lr))
r2_lr     = r2_score(y_test, y_pred_lr)
print(f"  Linear Regression  — RMSE: {rmse_lr:.4f} | R²: {r2_lr:.4f}")

# ─── 5. Tomorrow Energy Forecast ─────────────────────────────────────────────
print("\n[STEP 5] Next-Day Energy Forecast (Monday):")
next_day = pd.DataFrame([{
    "hour"       : h,
    "day_of_week": 0,
    "is_weekend" : 0,
    "is_friday"  : 0,
    "active_pcs" : 40 if 8<=h<=17 else (15 if 18<=h<=20 else 2),
    "idle_pcs"   : 8  if 8<=h<=17 else (5  if 18<=h<=20 else 12),
    "sleep_pcs"  : 2  if 8<=h<=17 else 3,
} for h in range(24)])

pred_before = rf_model.predict(next_day).sum()
next_day_opt = next_day.copy(); next_day_opt["idle_pcs"] = 0
pred_after  = rf_model.predict(next_day_opt).sum()
pred_saving = pred_before - pred_after
pred_save_pct = (pred_saving / pred_before) * 100

print(f"  Predicted Unoptimised: {pred_before:.2f} kWh  |  Cost: {pred_before*RATE_BDT:.2f} BDT  |  CO2: {pred_before*EMISSION_FACTOR:.2f} kg")
print(f"  Predicted Optimised  : {pred_after:.2f} kWh  |  Cost: {pred_after*RATE_BDT:.2f} BDT  |  CO2: {pred_after*EMISSION_FACTOR:.2f} kg")
print(f"  Saving               : {pred_saving:.2f} kWh  ({pred_save_pct:.2f}%)")

# ─── 6. Export Results JSON for PHP ──────────────────────────────────────────
output = {
    "engine"     : "GreenLab Python ML Engine v2.0",
    "generated"  : datetime.now().isoformat(),
    "analytics"  : {
        "mean_energy_kwh"   : round(daily["total_energy_kWh"].mean(), 2),
        "median_energy_kwh" : round(daily["total_energy_kWh"].median(), 2),
        "max_energy_kwh"    : round(daily["total_energy_kWh"].max(), 2),
        "min_energy_kwh"    : round(daily["total_energy_kWh"].min(), 2),
        "variance_energy"   : round(daily["total_energy_kWh"].var(), 2),
        "std_dev_energy"    : round(daily["total_energy_kWh"].std(), 2),
        "overnight_waste_kwh": round(overnight_kwh, 2),
        "weekend_waste_kwh" : round(weekend_kwh, 2),
        "model_rmse"        : round(rmse_rf, 4),
        "model_r2"          : round(r2_rf, 4),
        "waste_patterns"    : [
            {"pattern":"Overnight Idle (9PM–7AM)","detected_time":"21:00–07:00","waste_kwh": round(overnight_kwh/30,2),"severity":"High"},
            {"pattern":"Weekend Lab Inactivity",  "detected_time":"Saturday & Sunday","waste_kwh": round(weekend_kwh/30,2),"severity":"Medium"},
        ]
    },
    "prediction" : {
        "model_used"                     : "Random Forest Regressor (200 trees, depth=12)",
        "model_r2_score"                 : round(r2_rf, 4),
        "model_rmse"                     : round(rmse_rf, 4),
        "predicted_tomorrow_energy_before_kwh" : round(pred_before, 2),
        "predicted_tomorrow_energy_after_kwh"  : round(pred_after, 2),
        "predicted_tomorrow_cost_before_bdt"   : round(pred_before*RATE_BDT, 2),
        "predicted_tomorrow_cost_after_bdt"    : round(pred_after*RATE_BDT, 2),
        "predicted_tomorrow_co2_before_kg"     : round(pred_before*EMISSION_FACTOR, 2),
        "predicted_tomorrow_co2_after_kg"      : round(pred_after*EMISSION_FACTOR, 2),
        "expected_savings_percent"             : round(pred_save_pct, 2),
        "expected_cost_savings_bdt"            : round(pred_saving*RATE_BDT, 2),
    },
    "summary_30d": {
        "total_kwh_before"   : round(total_kwh, 2),
        "total_kwh_after"    : round(total_kwh_opt, 2),
        "total_kwh_saved"    : round(total_saving_kwh, 2),
        "saving_pct"         : round(saving_pct, 2),
        "cost_saved_bdt"     : round(total_cost_save, 2),
        "co2_prevented_kg"   : round(total_co2_save, 2),
    }
}

with open("api/ml_output.json", "w") as f:
    json.dump(output, f, indent=2)
print("\n  [+] Results exported to api/ml_output.json")

# ─── 7. Plots ────────────────────────────────────────────────────────────────
print("\n[STEP 6] Generating plots...")
plt.style.use("dark_background")
GREY = "#a3a3a3"; WHITE = "#f5f5f5"; BG = "#111111"

# Plot 1 — Daily Energy Before vs After
fig, ax = plt.subplots(figsize=(12, 5), facecolor=BG)
ax.set_facecolor("#0a0a0a")
dates_ticks = list(range(len(daily)))
ax.fill_between(dates_ticks, daily["total_energy_kWh"], alpha=0.3, color="#475569")
ax.plot(dates_ticks, daily["total_energy_kWh"], color=GREY, linewidth=1.5, label="Unoptimised", linestyle="--")
ax.fill_between(dates_ticks, daily["total_energy_opt"], alpha=0.35, color=WHITE)
ax.plot(dates_ticks, daily["total_energy_opt"],  color=WHITE, linewidth=2.0, label="Optimised (Policy)")
ax.set_xlabel("Day", color=GREY, fontsize=10)
ax.set_ylabel("Total Energy (kWh)", color=GREY, fontsize=10)
ax.set_title("30-Day Lab Energy: Before vs After Policy", color=WHITE, fontsize=13, fontweight="bold", pad=14)
ax.tick_params(colors=GREY)
ax.legend(facecolor="#1a1a1a", edgecolor="#333", labelcolor=WHITE, fontsize=9)
ax.spines[["top","right"]].set_visible(False)
ax.spines[["left","bottom"]].set_color("#333")
plt.tight_layout()
plt.savefig(f"{PLOT_DIR}/1_daily_energy_comparison.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(); print("  [+] Plot 1 saved: daily energy comparison")

# Plot 2 — Hourly Average Profile
hourly_avg = df.groupby("hour").agg(avg_before=("energy_kWh","mean"), avg_after=("energy_opt_kWh","mean")).reset_index()
fig, ax = plt.subplots(figsize=(12, 5), facecolor=BG)
ax.set_facecolor("#0a0a0a")
ax.bar(hourly_avg["hour"], hourly_avg["avg_before"], color="#475569", alpha=0.7, label="Unoptimised", width=0.4, align="edge")
ax.bar(hourly_avg["hour"]+0.4, hourly_avg["avg_after"], color=WHITE, alpha=0.85, label="Optimised", width=0.4, align="edge")
ax.set_xlabel("Hour of Day", color=GREY, fontsize=10)
ax.set_ylabel("Avg Energy (kWh)", color=GREY, fontsize=10)
ax.set_title("Average Hourly Energy Profile (Unopt. vs Opt.)", color=WHITE, fontsize=13, fontweight="bold", pad=14)
ax.set_xticks(range(24))
ax.tick_params(colors=GREY)
ax.legend(facecolor="#1a1a1a", edgecolor="#333", labelcolor=WHITE, fontsize=9)
ax.spines[["top","right"]].set_visible(False)
ax.spines[["left","bottom"]].set_color("#333")
plt.tight_layout()
plt.savefig(f"{PLOT_DIR}/2_hourly_profile.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(); print("  [+] Plot 2 saved: hourly profile")

# Plot 3 — Feature Importance
importances = rf_model.feature_importances_
fi_df = pd.DataFrame({"Feature":features,"Importance":importances}).sort_values("Importance", ascending=True)
fig, ax = plt.subplots(figsize=(8, 5), facecolor=BG)
ax.set_facecolor("#0a0a0a")
bars = ax.barh(fi_df["Feature"], fi_df["Importance"], color=WHITE, alpha=0.85)
ax.set_xlabel("Feature Importance", color=GREY, fontsize=10)
ax.set_title("Random Forest — Feature Importance", color=WHITE, fontsize=13, fontweight="bold", pad=14)
ax.tick_params(colors=GREY)
ax.spines[["top","right"]].set_visible(False)
ax.spines[["left","bottom"]].set_color("#333")
plt.tight_layout()
plt.savefig(f"{PLOT_DIR}/3_feature_importance.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(); print("  [+] Plot 3 saved: feature importance")

# Plot 4 — Scatter Actual vs Predicted
fig, ax = plt.subplots(figsize=(7, 6), facecolor=BG)
ax.set_facecolor("#0a0a0a")
ax.scatter(y_test, y_pred, color=WHITE, alpha=0.4, s=15, label="Predicted vs Actual")
mn, mx = y_test.min(), y_test.max()
ax.plot([mn,mx],[mn,mx], color=GREY, linewidth=1.5, linestyle="--", label="Perfect Fit")
ax.set_xlabel("Actual Energy (kWh)", color=GREY, fontsize=10)
ax.set_ylabel("Predicted Energy (kWh)", color=GREY, fontsize=10)
ax.set_title(f"RF Model: Actual vs Predicted  (R² = {r2_rf:.4f})", color=WHITE, fontsize=12, fontweight="bold")
ax.legend(facecolor="#1a1a1a", edgecolor="#333", labelcolor=WHITE, fontsize=9)
ax.tick_params(colors=GREY)
ax.spines[["top","right"]].set_visible(False)
ax.spines[["left","bottom"]].set_color("#333")
plt.tight_layout()
plt.savefig(f"{PLOT_DIR}/4_actual_vs_predicted.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(); print("  [+] Plot 4 saved: actual vs predicted scatter")

# Plot 5 — Model Comparison Bar
fig, ax = plt.subplots(figsize=(7, 4), facecolor=BG)
ax.set_facecolor("#0a0a0a")
models_names = ["Random Forest", "Linear Regression"]
rmse_vals    = [rmse_rf, rmse_lr]
bars = ax.bar(models_names, rmse_vals, color=[WHITE, GREY], alpha=0.85, width=0.4)
ax.set_ylabel("RMSE (kWh)", color=GREY, fontsize=10)
ax.set_title("Model Comparison — RMSE (lower is better)", color=WHITE, fontsize=12, fontweight="bold")
for bar, v in zip(bars, rmse_vals):
    ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.002, f"{v:.4f}", ha="center", va="bottom", color=WHITE, fontsize=10)
ax.tick_params(colors=GREY)
ax.spines[["top","right"]].set_visible(False)
ax.spines[["left","bottom"]].set_color("#333")
plt.tight_layout()
plt.savefig(f"{PLOT_DIR}/5_model_comparison.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(); print("  [+] Plot 5 saved: model comparison")

# Plot 6 — CO2 Pie Chart
fig, ax = plt.subplots(figsize=(6, 6), facecolor=BG)
ax.set_facecolor("#0a0a0a")
co2_before = daily["total_co2_kg"].sum()
co2_after  = daily["total_co2_opt"].sum()
ax.pie([co2_after, co2_before-co2_after],
       labels=["Remaining CO₂","CO₂ Prevented"],
       colors=[GREY, WHITE], autopct="%1.1f%%", startangle=90,
       textprops={"color":WHITE, "fontsize":10},
       wedgeprops={"edgecolor":"#0a0a0a","linewidth":2})
ax.set_title(f"30-Day Carbon Footprint Reduction\n({round(saving_pct,1)}% CO₂ Prevented)", color=WHITE, fontsize=12, fontweight="bold", pad=14)
plt.tight_layout()
plt.savefig(f"{PLOT_DIR}/6_co2_pie.png", dpi=150, bbox_inches="tight", facecolor=BG)
plt.close(); print("  [+] Plot 6 saved: CO2 pie chart")

print("\n" + "=" * 65)
print("  ML ENGINE COMPLETE — All plots saved to ./ml_plots/")
print("=" * 65)
