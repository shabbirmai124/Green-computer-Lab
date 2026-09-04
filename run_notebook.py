#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════════╗
║  GreenLab Energy Optimization — Complete ML Pipeline               ║
║  CSE 407 Midterm Project · East West University                    ║
║  Generates 12 professional plots + trains 3 ML models              ║
╚══════════════════════════════════════════════════════════════════════╝
"""

import os
import sys
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
from matplotlib import cm
from scipy import stats

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings('ignore')

# ─── COLOR PALETTE ────────────────────────────────────────────────────
GREEN   = '#2ecc71'
RED     = '#e74c3c'
BLUE    = '#3498db'
ORANGE  = '#f39c12'
PURPLE  = '#9b59b6'
TEAL    = '#1abc9c'
PINK    = '#e84393'
NAVY    = '#2c3e50'
GOLD    = '#f1c40f'
CYAN    = '#00cec9'

PALETTE = [GREEN, RED, BLUE, ORANGE, PURPLE, TEAL, PINK, NAVY, GOLD, CYAN]

# ─── PATHS ────────────────────────────────────────────────────────────
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH   = os.path.join(SCRIPT_DIR, 'lab_telemetry_historical.csv')
PLOT_DIR   = os.path.join(SCRIPT_DIR, 'ml_plots')
os.makedirs(PLOT_DIR, exist_ok=True)

# ─── GLOBAL STYLE ─────────────────────────────────────────────────────
try:
    plt.style.use('seaborn-v0_8-darkgrid')
except Exception:
    try:
        plt.style.use('seaborn-darkgrid')
    except Exception:
        plt.style.use('ggplot')

plt.rcParams.update({
    'figure.facecolor':   'white',
    'axes.facecolor':     '#f8f9fa',
    'axes.edgecolor':     '#dee2e6',
    'axes.labelcolor':    '#2c3e50',
    'text.color':         '#2c3e50',
    'xtick.color':        '#495057',
    'ytick.color':        '#495057',
    'font.size':          11,
    'axes.titlesize':     14,
    'axes.labelsize':     12,
    'figure.titlesize':   16,
    'legend.fontsize':    10,
    'figure.dpi':         150,
    'savefig.dpi':        200,
    'savefig.bbox':       'tight',
    'savefig.pad_inches': 0.3,
})


def banner(msg):
    w = 66
    print(f"\n{'═'*w}")
    print(f"  {msg}")
    print(f"{'═'*w}")


def section(msg):
    print(f"\n{'─'*50}")
    print(f"  ► {msg}")
    print(f"{'─'*50}")


# ══════════════════════════════════════════════════════════════════════
#  1. LOAD DATA
# ══════════════════════════════════════════════════════════════════════
banner("LOADING DATASET")
df = pd.read_csv(CSV_PATH)
df['date'] = pd.to_datetime(df['date'])
df['energy_saved_kWh'] = df['energy_kWh'] - df['energy_opt_kWh']
df['cost_saved_bdt']   = df['cost_bdt']   - df['cost_opt_bdt']
df['co2_saved_kg']     = df['co2_kg']     - df['co2_opt_kg']
df['total_pcs']        = df['active_pcs'] + df['idle_pcs'] + df['sleep_pcs'] + df['shutdown_pcs']
df['utilization_rate'] = df['active_pcs'] / df['total_pcs'].replace(0, 1)
df['waste_ratio']      = (df['idle_pcs'] + df['sleep_pcs']) / df['total_pcs'].replace(0, 1)

DAY_NAMES = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

print(f"  Shape            : {df.shape}")
print(f"  Date range       : {df['date'].min().date()} → {df['date'].max().date()}")
print(f"  Columns          : {list(df.columns)}")
print(f"\n{df.describe().round(3).to_string()}")

# ══════════════════════════════════════════════════════════════════════
#  2. EXPLORATORY DATA ANALYSIS — STATISTICS
# ══════════════════════════════════════════════════════════════════════
section("KEY STATISTICS")

total_energy     = df['energy_kWh'].sum()
total_opt_energy = df['energy_opt_kWh'].sum()
total_saved      = df['energy_saved_kWh'].sum()
total_cost       = df['cost_bdt'].sum()
total_opt_cost   = df['cost_opt_bdt'].sum()
total_cost_saved = df['cost_saved_bdt'].sum()
total_co2        = df['co2_kg'].sum()
total_opt_co2    = df['co2_opt_kg'].sum()
total_co2_saved  = df['co2_saved_kg'].sum()

print(f"  Total Energy (Before)  : {total_energy:>10.2f} kWh")
print(f"  Total Energy (After)   : {total_opt_energy:>10.2f} kWh")
print(f"  Energy Saved           : {total_saved:>10.2f} kWh  ({total_saved/total_energy*100:.1f}%)")
print(f"  Total Cost (Before)    : {total_cost:>10.2f} BDT")
print(f"  Total Cost (After)     : {total_opt_cost:>10.2f} BDT")
print(f"  Cost Saved             : {total_cost_saved:>10.2f} BDT  ({total_cost_saved/total_cost*100:.1f}%)")
print(f"  Total CO₂ (Before)     : {total_co2:>10.2f} kg")
print(f"  Total CO₂ (After)      : {total_opt_co2:>10.2f} kg")
print(f"  CO₂ Saved              : {total_co2_saved:>10.2f} kg  ({total_co2_saved/total_co2*100:.1f}%)")

# ══════════════════════════════════════════════════════════════════════
#  3. MACHINE LEARNING — FEATURE ENGINEERING & TRAINING
# ══════════════════════════════════════════════════════════════════════
section("MACHINE LEARNING PIPELINE")

features = ['hour', 'day_of_week', 'is_weekend', 'is_friday',
            'active_pcs', 'idle_pcs', 'sleep_pcs', 'shutdown_pcs']
target = 'energy_kWh'

X = df[features].copy()
y = df[target].copy()

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

print(f"  Features         : {features}")
print(f"  Target           : {target}")
print(f"  Train size       : {len(X_train)}")
print(f"  Test  size       : {len(X_test)}")

# --- Train 3 models ---
models = {
    'Random Forest':      RandomForestRegressor(n_estimators=200, max_depth=12, random_state=42, n_jobs=-1),
    'Gradient Boosting':  GradientBoostingRegressor(n_estimators=200, max_depth=5, learning_rate=0.1, random_state=42),
    'Linear Regression':  LinearRegression(),
}

results = {}
predictions = {}

for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    rmse = np.sqrt(mean_squared_error(y_test, y_pred))
    mae  = mean_absolute_error(y_test, y_pred)
    r2   = r2_score(y_test, y_pred)
    results[name] = {'RMSE': rmse, 'MAE': mae, 'R²': r2, 'model': model}
    predictions[name] = y_pred
    print(f"\n  ┌─ {name}")
    print(f"  │  RMSE  = {rmse:.4f}")
    print(f"  │  MAE   = {mae:.4f}")
    print(f"  └  R²    = {r2:.4f}")

best_model_name = max(results, key=lambda k: results[k]['R²'])
best_model      = results[best_model_name]['model']
best_preds      = predictions[best_model_name]
best_r2         = results[best_model_name]['R²']

print(f"\n  ★ Best Model: {best_model_name} (R² = {best_r2:.4f})")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 1: Daily Energy Comparison (Before vs After)
# ══════════════════════════════════════════════════════════════════════
section("PLOT 1 — Daily Energy Comparison")

daily = df.groupby('date').agg({'energy_kWh': 'sum', 'energy_opt_kWh': 'sum'}).reset_index()

fig, ax = plt.subplots(figsize=(14, 6))
ax.fill_between(daily['date'], daily['energy_kWh'], alpha=0.35, color=RED, label='_nolegend_')
ax.fill_between(daily['date'], daily['energy_opt_kWh'], alpha=0.35, color=GREEN, label='_nolegend_')
ax.plot(daily['date'], daily['energy_kWh'], color=RED, linewidth=2.5, marker='o', markersize=5, label='Before Policy (Baseline)')
ax.plot(daily['date'], daily['energy_opt_kWh'], color=GREEN, linewidth=2.5, marker='s', markersize=5, label='After Policy (Optimized)')

# Shade savings region
ax.fill_between(daily['date'], daily['energy_opt_kWh'], daily['energy_kWh'],
                alpha=0.15, color=ORANGE, hatch='//', label='Energy Saved')

avg_saved = (daily['energy_kWh'] - daily['energy_opt_kWh']).mean()
ax.annotate(f'Avg Daily Saving: {avg_saved:.1f} kWh', xy=(0.98, 0.95),
            xycoords='axes fraction', ha='right', va='top',
            fontsize=12, fontweight='bold', color=NAVY,
            bbox=dict(boxstyle='round,pad=0.5', facecolor=GOLD, alpha=0.8))

ax.set_title('⚡ Daily Energy Consumption: Before vs After Green Policy', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Date', fontsize=12)
ax.set_ylabel('Energy (kWh)', fontsize=12)
ax.legend(loc='upper left', framealpha=0.9, edgecolor='gray')
ax.grid(True, alpha=0.3)
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '1_daily_energy_comparison.png'))
plt.close()
print("  ✓ Saved 1_daily_energy_comparison.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 2: Hourly Energy Profile (Gradient Bar Chart)
# ══════════════════════════════════════════════════════════════════════
section("PLOT 2 — Hourly Energy Profile")

hourly = df.groupby('hour')['energy_kWh'].mean()

fig, ax = plt.subplots(figsize=(13, 6))
norm = plt.Normalize(hourly.min(), hourly.max())
cmap = cm.get_cmap('RdYlGn_r')
colors_h = [cmap(norm(v)) for v in hourly.values]

bars = ax.bar(hourly.index, hourly.values, color=colors_h, edgecolor='white', linewidth=0.8, width=0.85)

# Add value labels on top
for bar, val in zip(bars, hourly.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.08,
            f'{val:.1f}', ha='center', va='bottom', fontsize=8, fontweight='bold', color=NAVY)

# Highlight peak hours
peak_hour = hourly.idxmax()
ax.annotate(f'Peak: {hourly.max():.1f} kWh\n(Hour {peak_hour}:00)',
            xy=(peak_hour, hourly.max()), xytext=(peak_hour+2, hourly.max()+0.5),
            arrowprops=dict(arrowstyle='->', color=RED, lw=2),
            fontsize=11, fontweight='bold', color=RED,
            bbox=dict(boxstyle='round,pad=0.4', facecolor='#ffe6e6', edgecolor=RED))

sm = cm.ScalarMappable(cmap=cmap, norm=norm)
sm.set_array([])
cbar = plt.colorbar(sm, ax=ax, pad=0.02, shrink=0.8)
cbar.set_label('Energy Intensity (kWh)', fontsize=10)

ax.set_title('🕐 Average Hourly Energy Profile — Lab Usage Pattern', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Hour of Day', fontsize=12)
ax.set_ylabel('Avg Energy (kWh)', fontsize=12)
ax.set_xticks(range(24))
ax.set_xticklabels([f'{h}:00' for h in range(24)], rotation=45, ha='right', fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '2_hourly_energy_profile.png'))
plt.close()
print("  ✓ Saved 2_hourly_energy_profile.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 3: Correlation Heatmap
# ══════════════════════════════════════════════════════════════════════
section("PLOT 3 — Correlation Heatmap")

corr_cols = ['hour', 'day_of_week', 'is_weekend', 'active_pcs', 'idle_pcs',
             'sleep_pcs', 'shutdown_pcs', 'energy_kWh', 'cost_bdt', 'co2_kg',
             'energy_opt_kWh', 'energy_saved_kWh']
corr = df[corr_cols].corr()

fig, ax = plt.subplots(figsize=(13, 10))
cmap_hm = LinearSegmentedColormap.from_list('custom_coolwarm',
    ['#3498db', '#ecf0f1', '#e74c3c'], N=256)

im = ax.imshow(corr.values, cmap=cmap_hm, aspect='auto', vmin=-1, vmax=1)

# Annotate
for i in range(len(corr)):
    for j in range(len(corr)):
        val = corr.values[i, j]
        color = 'white' if abs(val) > 0.6 else NAVY
        ax.text(j, i, f'{val:.2f}', ha='center', va='center', fontsize=7.5, color=color, fontweight='bold')

ax.set_xticks(range(len(corr_cols)))
ax.set_yticks(range(len(corr_cols)))
nice_labels = [c.replace('_', ' ').title() for c in corr_cols]
ax.set_xticklabels(nice_labels, rotation=45, ha='right', fontsize=9)
ax.set_yticklabels(nice_labels, fontsize=9)

cbar = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cbar.set_label('Correlation Coefficient', fontsize=11)

ax.set_title('🔗 Feature Correlation Matrix — GreenLab Telemetry', fontsize=15, fontweight='bold', pad=15)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '3_correlation_heatmap.png'))
plt.close()
print("  ✓ Saved 3_correlation_heatmap.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 4: Energy by Day of Week — Boxplot
# ══════════════════════════════════════════════════════════════════════
section("PLOT 4 — Energy by Day of Week")

fig, ax = plt.subplots(figsize=(12, 6))

day_data = [df[df['day_of_week'] == d]['energy_kWh'].values for d in range(7)]
bp = ax.boxplot(day_data, patch_artist=True, widths=0.65,
                boxprops=dict(linewidth=1.5),
                whiskerprops=dict(linewidth=1.5, color=NAVY),
                capprops=dict(linewidth=1.5, color=NAVY),
                medianprops=dict(linewidth=2.5, color=GOLD),
                flierprops=dict(marker='D', markerfacecolor=RED, markersize=5, alpha=0.6))

box_colors = [BLUE, TEAL, GREEN, ORANGE, PURPLE, PINK, RED]
for patch, color in zip(bp['boxes'], box_colors):
    patch.set_facecolor(color)
    patch.set_alpha(0.7)
    patch.set_edgecolor(NAVY)

# Add mean markers
means = [np.mean(d) for d in day_data]
ax.scatter(range(1, 8), means, color=NAVY, marker='D', s=60, zorder=5, label='Mean')

ax.set_xticklabels(DAY_NAMES, fontsize=10, fontweight='bold')
ax.set_title('📅 Energy Distribution by Day of Week', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Day of Week', fontsize=12)
ax.set_ylabel('Energy (kWh)', fontsize=12)
ax.legend(loc='upper right', framealpha=0.9)
ax.grid(True, axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '4_energy_by_day_boxplot.png'))
plt.close()
print("  ✓ Saved 4_energy_by_day_boxplot.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 5: Actual vs Predicted Scatter
# ══════════════════════════════════════════════════════════════════════
section("PLOT 5 — Actual vs Predicted")

fig, ax = plt.subplots(figsize=(9, 9))

scatter = ax.scatter(y_test, best_preds, c=np.abs(y_test - best_preds),
                     cmap='RdYlGn_r', s=70, alpha=0.75, edgecolors='white', linewidth=0.5)

# Perfect prediction line
lims = [min(y_test.min(), best_preds.min()) - 0.5,
        max(y_test.max(), best_preds.max()) + 0.5]
ax.plot(lims, lims, '--', color=RED, linewidth=2, alpha=0.8, label='Perfect Prediction')

# Regression line
z = np.polyfit(y_test, best_preds, 1)
p = np.poly1d(z)
x_line = np.linspace(lims[0], lims[1], 100)
ax.plot(x_line, p(x_line), '-', color=BLUE, linewidth=2, alpha=0.7, label=f'Fit Line (slope={z[0]:.3f})')

# Metrics annotation
rmse_best = results[best_model_name]['RMSE']
mae_best  = results[best_model_name]['MAE']
ax.annotate(f'{best_model_name}\nR² = {best_r2:.4f}\nRMSE = {rmse_best:.4f}\nMAE = {mae_best:.4f}',
            xy=(0.05, 0.95), xycoords='axes fraction', ha='left', va='top',
            fontsize=12, fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.6', facecolor=GREEN, alpha=0.25, edgecolor=GREEN))

cbar = plt.colorbar(scatter, ax=ax, shrink=0.8, pad=0.02)
cbar.set_label('Absolute Error (kWh)', fontsize=10)

ax.set_xlim(lims)
ax.set_ylim(lims)
ax.set_title('🎯 Actual vs Predicted Energy Consumption', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Actual Energy (kWh)', fontsize=12)
ax.set_ylabel('Predicted Energy (kWh)', fontsize=12)
ax.legend(loc='lower right', framealpha=0.9, edgecolor='gray')
ax.set_aspect('equal')
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '5_actual_vs_predicted.png'))
plt.close()
print("  ✓ Saved 5_actual_vs_predicted.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 6: Feature Importance (Random Forest)
# ══════════════════════════════════════════════════════════════════════
section("PLOT 6 — Feature Importance")

rf_model = results['Random Forest']['model']
importances = rf_model.feature_importances_
sorted_idx  = np.argsort(importances)

fig, ax = plt.subplots(figsize=(10, 7))

nice_feat = [f.replace('_', ' ').title() for f in np.array(features)[sorted_idx]]
imp_sorted = importances[sorted_idx]

norm_imp = plt.Normalize(imp_sorted.min(), imp_sorted.max())
colors_imp = [cm.get_cmap('viridis')(norm_imp(v)) for v in imp_sorted]

bars = ax.barh(range(len(sorted_idx)), imp_sorted, color=colors_imp,
               edgecolor='white', linewidth=0.8, height=0.7)

for bar, val in zip(bars, imp_sorted):
    ax.text(val + 0.005, bar.get_y() + bar.get_height()/2,
            f'{val:.3f}  ({val*100:.1f}%)', va='center', fontsize=10, fontweight='bold', color=NAVY)

ax.set_yticks(range(len(sorted_idx)))
ax.set_yticklabels(nice_feat, fontsize=11)
ax.set_title('🌲 Random Forest — Feature Importance Ranking', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Importance Score', fontsize=12)
ax.axvline(x=np.mean(importances), color=RED, linestyle='--', linewidth=1.5, alpha=0.7, label=f'Mean = {np.mean(importances):.3f}')
ax.legend(loc='lower right', framealpha=0.9)
ax.grid(True, axis='x', alpha=0.3)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '6_feature_importance.png'))
plt.close()
print("  ✓ Saved 6_feature_importance.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 7: Model Comparison — RMSE
# ══════════════════════════════════════════════════════════════════════
section("PLOT 7 — Model Comparison")

fig, axes = plt.subplots(1, 3, figsize=(15, 5.5))

model_names = list(results.keys())
rmse_vals   = [results[m]['RMSE'] for m in model_names]
mae_vals    = [results[m]['MAE']  for m in model_names]
r2_vals     = [results[m]['R²']   for m in model_names]

model_colors = [GREEN, BLUE, ORANGE]

# RMSE
bars1 = axes[0].bar(model_names, rmse_vals, color=model_colors, edgecolor='white', linewidth=1.5, width=0.6)
for bar, val in zip(bars1, rmse_vals):
    axes[0].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                 f'{val:.4f}', ha='center', va='bottom', fontsize=11, fontweight='bold', color=NAVY)
axes[0].set_title('RMSE (Lower = Better)', fontsize=13, fontweight='bold')
axes[0].set_ylabel('RMSE', fontsize=11)
min_idx = np.argmin(rmse_vals)
bars1[min_idx].set_edgecolor(GOLD)
bars1[min_idx].set_linewidth(3)

# MAE
bars2 = axes[1].bar(model_names, mae_vals, color=model_colors, edgecolor='white', linewidth=1.5, width=0.6)
for bar, val in zip(bars2, mae_vals):
    axes[1].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.01,
                 f'{val:.4f}', ha='center', va='bottom', fontsize=11, fontweight='bold', color=NAVY)
axes[1].set_title('MAE (Lower = Better)', fontsize=13, fontweight='bold')
axes[1].set_ylabel('MAE', fontsize=11)
min_idx = np.argmin(mae_vals)
bars2[min_idx].set_edgecolor(GOLD)
bars2[min_idx].set_linewidth(3)

# R²
bars3 = axes[2].bar(model_names, r2_vals, color=model_colors, edgecolor='white', linewidth=1.5, width=0.6)
for bar, val in zip(bars3, r2_vals):
    axes[2].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.002,
                 f'{val:.4f}', ha='center', va='bottom', fontsize=11, fontweight='bold', color=NAVY)
axes[2].set_title('R² Score (Higher = Better)', fontsize=13, fontweight='bold')
axes[2].set_ylabel('R²', fontsize=11)
max_idx = np.argmax(r2_vals)
bars3[max_idx].set_edgecolor(GOLD)
bars3[max_idx].set_linewidth(3)

for ax in axes:
    ax.grid(True, axis='y', alpha=0.3)
    ax.tick_params(axis='x', rotation=15)

fig.suptitle('🏆 Model Performance Comparison — 3 Metrics', fontsize=16, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '7_model_comparison_rmse.png'))
plt.close()
print("  ✓ Saved 7_model_comparison_rmse.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 8: Environmental Impact — Before/After Pie Charts
# ══════════════════════════════════════════════════════════════════════
section("PLOT 8 — Environmental Impact")

fig, axes = plt.subplots(1, 3, figsize=(16, 5.5))

categories = ['Energy (kWh)', 'Cost (BDT)', 'CO₂ (kg)']
before_vals = [total_energy, total_cost, total_co2]
after_vals  = [total_opt_energy, total_opt_cost, total_opt_co2]
saved_vals  = [total_saved, total_cost_saved, total_co2_saved]
pie_colors_list  = [[GREEN, RED], [BLUE, ORANGE], [TEAL, PINK]]

for ax, cat, bv, av, sv, cols in zip(axes, categories, before_vals, after_vals, saved_vals, pie_colors_list):
    sizes = [av, sv]
    labels = [f'Optimized\n{av:.0f}', f'Saved\n{sv:.0f}']
    explode = (0, 0.08)

    wedges, texts, autotexts = ax.pie(
        sizes, labels=labels, autopct='%1.1f%%', startangle=90,
        colors=cols, explode=explode, shadow=True,
        textprops={'fontsize': 10, 'fontweight': 'bold'},
        wedgeprops={'edgecolor': 'white', 'linewidth': 2}
    )
    for at in autotexts:
        at.set_fontsize(11)
        at.set_fontweight('bold')
        at.set_color('white')

    ax.set_title(f'{cat}\n(Total: {bv:.0f})', fontsize=13, fontweight='bold', pad=10)

fig.suptitle('🌍 Environmental Impact — Before vs After Green Policy', fontsize=16, fontweight='bold', y=1.03)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '8_environmental_impact.png'))
plt.close()
print("  ✓ Saved 8_environmental_impact.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 9: PC Usage Heatmap (Hour × Day of Week)
# ══════════════════════════════════════════════════════════════════════
section("PLOT 9 — PC Usage Heatmap")

pivot = df.pivot_table(values='active_pcs', index='hour', columns='day_of_week', aggfunc='mean')

fig, ax = plt.subplots(figsize=(12, 8))

cmap_heat = LinearSegmentedColormap.from_list('greenlab',
    ['#1a1a2e', '#16213e', '#0f3460', '#e94560', '#f39c12', '#f1c40f'], N=256)

im = ax.imshow(pivot.values, cmap=cmap_heat, aspect='auto', interpolation='nearest')

for i in range(pivot.shape[0]):
    for j in range(pivot.shape[1]):
        val = pivot.values[i, j]
        color = 'white' if val < 25 else '#1a1a2e'
        ax.text(j, i, f'{val:.0f}', ha='center', va='center', fontsize=8, fontweight='bold', color=color)

ax.set_xticks(range(7))
ax.set_xticklabels(DAY_NAMES, fontsize=10, fontweight='bold')
ax.set_yticks(range(24))
ax.set_yticklabels([f'{h:02d}:00' for h in range(24)], fontsize=9)

cbar = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
cbar.set_label('Average Active PCs', fontsize=11)

ax.set_title('🖥️ Active PC Usage Heatmap — Hour × Day of Week', fontsize=15, fontweight='bold', pad=15)
ax.set_xlabel('Day of Week', fontsize=12)
ax.set_ylabel('Hour of Day', fontsize=12)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '9_pc_usage_heatmap.png'))
plt.close()
print("  ✓ Saved 9_pc_usage_heatmap.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 10: Residual Distribution
# ══════════════════════════════════════════════════════════════════════
section("PLOT 10 — Residual Analysis")

residuals = y_test.values - best_preds

fig, axes = plt.subplots(1, 2, figsize=(14, 5.5))

# Histogram
n, bins, patches = axes[0].hist(residuals, bins=30, edgecolor='white', linewidth=0.8, alpha=0.85, density=True)

# Color gradient for histogram
norm_r = plt.Normalize(bins.min(), bins.max())
for b, p in zip(bins, patches):
    p.set_facecolor(cm.get_cmap('coolwarm')(norm_r(b)))

# Fit normal distribution
mu, std = stats.norm.fit(residuals)
x_fit = np.linspace(residuals.min()-0.5, residuals.max()+0.5, 200)
pdf = stats.norm.pdf(x_fit, mu, std)
axes[0].plot(x_fit, pdf, color=NAVY, linewidth=2.5, label=f'Normal Fit\nμ={mu:.3f}, σ={std:.3f}')

axes[0].axvline(0, color=RED, linestyle='--', linewidth=2, alpha=0.7, label='Zero Error')
axes[0].set_title('Residual Distribution', fontsize=13, fontweight='bold')
axes[0].set_xlabel('Residual (Actual − Predicted)', fontsize=11)
axes[0].set_ylabel('Density', fontsize=11)
axes[0].legend(framealpha=0.9)

# Residual vs Predicted
scatter_r = axes[1].scatter(best_preds, residuals, c=np.abs(residuals),
                            cmap='RdYlGn_r', s=50, alpha=0.7, edgecolors='white', linewidth=0.3)
axes[1].axhline(0, color=RED, linestyle='--', linewidth=2, alpha=0.7)
axes[1].axhline(np.mean(residuals) + 2*np.std(residuals), color=ORANGE, linestyle=':', linewidth=1.5, alpha=0.6)
axes[1].axhline(np.mean(residuals) - 2*np.std(residuals), color=ORANGE, linestyle=':', linewidth=1.5, alpha=0.6)

axes[1].set_title('Residuals vs Predicted', fontsize=13, fontweight='bold')
axes[1].set_xlabel('Predicted Energy (kWh)', fontsize=11)
axes[1].set_ylabel('Residual', fontsize=11)

cbar = plt.colorbar(scatter_r, ax=axes[1], shrink=0.8, pad=0.02)
cbar.set_label('|Residual|', fontsize=10)

fig.suptitle(f'📊 Residual Analysis — {best_model_name}', fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '10_residual_plot.png'))
plt.close()
print("  ✓ Saved 10_residual_plot.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 11: Waste Pattern Analysis
# ══════════════════════════════════════════════════════════════════════
section("PLOT 11 — Waste Pattern Analysis")

df['period'] = pd.cut(df['hour'], bins=[-1, 5, 8, 17, 21, 24],
                      labels=['Night (0-5)', 'Morning (6-8)', 'Working (9-17)',
                              'Evening (18-21)', 'Late Night (22-23)'])

waste = df.groupby('period', observed=False).agg({
    'energy_kWh':       'mean',
    'energy_opt_kWh':   'mean',
    'energy_saved_kWh': 'mean',
    'idle_pcs':         'mean',
    'sleep_pcs':        'mean',
}).reset_index()

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

x = np.arange(len(waste))
width = 0.32

b1 = ax1.bar(x - width/2, waste['energy_kWh'], width, color=RED, alpha=0.85,
             label='Before Policy', edgecolor='white', linewidth=0.8)
b2 = ax1.bar(x + width/2, waste['energy_opt_kWh'], width, color=GREEN, alpha=0.85,
             label='After Policy', edgecolor='white', linewidth=0.8)

for bar, val in zip(b1, waste['energy_kWh']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
             f'{val:.2f}', ha='center', va='bottom', fontsize=8, fontweight='bold')
for bar, val in zip(b2, waste['energy_opt_kWh']):
    ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
             f'{val:.2f}', ha='center', va='bottom', fontsize=8, fontweight='bold')

ax1.set_xticks(x)
ax1.set_xticklabels(waste['period'], fontsize=9, rotation=15)
ax1.set_title('Avg Energy by Time Period', fontsize=13, fontweight='bold')
ax1.set_ylabel('Avg Energy (kWh)', fontsize=11)
ax1.legend(framealpha=0.9)
ax1.grid(True, axis='y', alpha=0.3)

# Stacked bar for idle + sleep PCs (waste contributors)
b3 = ax2.bar(x, waste['idle_pcs'], width=0.5, color=ORANGE, alpha=0.85,
             label='Idle PCs', edgecolor='white', linewidth=0.8)
b4 = ax2.bar(x, waste['sleep_pcs'], width=0.5, bottom=waste['idle_pcs'],
             color=PURPLE, alpha=0.85, label='Sleep PCs', edgecolor='white', linewidth=0.8)

for bar, val_i, val_s in zip(b4, waste['idle_pcs'], waste['sleep_pcs']):
    total = val_i + val_s
    ax2.text(bar.get_x() + bar.get_width()/2, val_i + val_s + 0.2,
             f'{total:.0f}', ha='center', va='bottom', fontsize=9, fontweight='bold', color=NAVY)

ax2.set_xticks(x)
ax2.set_xticklabels(waste['period'], fontsize=9, rotation=15)
ax2.set_title('Avg Wasted PCs by Period', fontsize=13, fontweight='bold')
ax2.set_ylabel('Number of PCs', fontsize=11)
ax2.legend(framealpha=0.9)
ax2.grid(True, axis='y', alpha=0.3)

fig.suptitle('🔌 Energy Waste Pattern Analysis by Time Period', fontsize=15, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '11_waste_pattern_analysis.png'))
plt.close()
print("  ✓ Saved 11_waste_pattern_analysis.png")

# ══════════════════════════════════════════════════════════════════════
#  PLOT 12: Cumulative Savings Over 30 Days
# ══════════════════════════════════════════════════════════════════════
section("PLOT 12 — Cumulative Savings")

daily_savings = df.groupby('date').agg({
    'energy_saved_kWh': 'sum',
    'cost_saved_bdt':   'sum',
    'co2_saved_kg':     'sum',
}).reset_index()

daily_savings['cum_energy'] = daily_savings['energy_saved_kWh'].cumsum()
daily_savings['cum_cost']   = daily_savings['cost_saved_bdt'].cumsum()
daily_savings['cum_co2']    = daily_savings['co2_saved_kg'].cumsum()

fig, ax1 = plt.subplots(figsize=(14, 6))

# Energy savings (primary axis)
ln1 = ax1.fill_between(daily_savings['date'], daily_savings['cum_energy'],
                       alpha=0.3, color=GREEN)
l1, = ax1.plot(daily_savings['date'], daily_savings['cum_energy'],
               color=GREEN, linewidth=2.5, marker='o', markersize=5, label='Cumulative Energy Saved (kWh)')
ax1.set_ylabel('Cumulative Energy Saved (kWh)', fontsize=12, color=GREEN)
ax1.tick_params(axis='y', labelcolor=GREEN)

# Cost savings (secondary axis)
ax2 = ax1.twinx()
l2, = ax2.plot(daily_savings['date'], daily_savings['cum_cost'],
               color=BLUE, linewidth=2.5, marker='s', markersize=5, label='Cumulative Cost Saved (BDT)')
ax2.set_ylabel('Cumulative Cost Saved (BDT)', fontsize=12, color=BLUE)
ax2.tick_params(axis='y', labelcolor=BLUE)

# CO₂ (third visual via annotation)
final_energy = daily_savings['cum_energy'].iloc[-1]
final_cost   = daily_savings['cum_cost'].iloc[-1]
final_co2    = daily_savings['cum_co2'].iloc[-1]

ax1.annotate(
    f'🌍 30-Day Totals\n'
    f'Energy: {final_energy:.0f} kWh\n'
    f'Cost: ৳{final_cost:.0f} BDT\n'
    f'CO₂: {final_co2:.1f} kg',
    xy=(0.02, 0.98), xycoords='axes fraction', ha='left', va='top',
    fontsize=12, fontweight='bold',
    bbox=dict(boxstyle='round,pad=0.6', facecolor=GOLD, alpha=0.85, edgecolor=ORANGE)
)

# Combined legend
lines = [l1, l2]
labels = [l.get_label() for l in lines]
ax1.legend(lines, labels, loc='lower right', framealpha=0.9, edgecolor='gray')

ax1.set_title('📈 Cumulative Savings Over 30 Days — Energy & Cost', fontsize=15, fontweight='bold', pad=15)
ax1.set_xlabel('Date', fontsize=12)
ax1.grid(True, alpha=0.3)
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig(os.path.join(PLOT_DIR, '12_cumulative_savings.png'))
plt.close()
print("  ✓ Saved 12_cumulative_savings.png")

# ══════════════════════════════════════════════════════════════════════
#  FINAL SUMMARY
# ══════════════════════════════════════════════════════════════════════
banner("PIPELINE COMPLETE")

print(f"""
  📊 Dataset        : {CSV_PATH}
  📁 Plots saved to : {PLOT_DIR}
  📈 Total plots    : 12

  ┌───────────────────────────────────────────────────────────┐
  │  MODEL PERFORMANCE SUMMARY                                │
  ├───────────────────────┬────────┬────────┬────────────────┤
  │  Model                │  RMSE  │  MAE   │  R² Score      │
  ├───────────────────────┼────────┼────────┼────────────────┤""")

for name in model_names:
    r = results[name]
    star = ' ★' if name == best_model_name else '  '
    print(f"  │{star} {name:<20}│ {r['RMSE']:.4f} │ {r['MAE']:.4f} │ {r['R²']:.4f}         │")

print(f"""  └───────────────────────┴────────┴────────┴────────────────┘

  ┌───────────────────────────────────────────────────────────┐
  │  ENVIRONMENTAL IMPACT (30 Days)                           │
  ├───────────────────────┬─────────────┬─────────────────────┤
  │  Metric               │  Saved      │  Reduction %        │
  ├───────────────────────┼─────────────┼─────────────────────┤
  │  Energy               │ {total_saved:>8.1f} kWh │ {total_saved/total_energy*100:>6.1f}%              │
  │  Cost                 │ ৳{total_cost_saved:>7.0f} BDT │ {total_cost_saved/total_cost*100:>6.1f}%              │
  │  CO₂ Emissions        │ {total_co2_saved:>8.1f} kg  │ {total_co2_saved/total_co2*100:>6.1f}%              │
  └───────────────────────┴─────────────┴─────────────────────┘
""")

# List all generated plots
print("  Generated Plots:")
for f in sorted(os.listdir(PLOT_DIR)):
    if f.endswith('.png'):
        fpath = os.path.join(PLOT_DIR, f)
        size_kb = os.path.getsize(fpath) / 1024
        print(f"    ✓ {f} ({size_kb:.0f} KB)")

print(f"\n{'═'*66}")
print(f"  ✅ ALL DONE — GreenLab ML Pipeline executed successfully!")
print(f"{'═'*66}\n")
