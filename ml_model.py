import os
import json
import random
from datetime import datetime, timedelta
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error

print("==================================================")
print(" GreenLab Machine Learning & Analytics Engine v1.0")
print("==================================================\n")

# 1. Generate Simulated Historical Data
print("[*] Generating 30 days of simulated lab telemetry data...")
data = []
start_date = datetime(2026, 6, 1)

for day in range(30):
    current_date = start_date + timedelta(days=day)
    is_weekend = 1 if current_date.weekday() >= 5 else 0
    
    for hour in range(24):
        # Base active PCs depending on time of day
        if 8 <= hour <= 18 and not is_weekend:
            active_pcs = random.randint(25, 50)
            idle_pcs = 50 - active_pcs
        elif not is_weekend:
            # Night time waste pattern
            active_pcs = random.randint(0, 5)
            idle_pcs = random.randint(10, 20)
        else:
            # Weekend waste pattern
            active_pcs = random.randint(0, 3)
            idle_pcs = random.randint(5, 15)
            
        sleep_pcs = 50 - active_pcs - idle_pcs
        
        # Calculate Energy for this hour (Before Policy)
        energy_kwh = ((active_pcs * 180) + (idle_pcs * 95) + (sleep_pcs * 10)) / 1000.0
        
        data.append({
            'date': current_date.strftime('%Y-%m-%d'),
            'hour': hour,
            'day_of_week': current_date.weekday(),
            'is_weekend': is_weekend,
            'active_pcs': active_pcs,
            'idle_pcs': idle_pcs,
            'energy_kwh': energy_kwh
        })

df = pd.DataFrame(data)
df.to_csv('lab_telemetry_historical.csv', index=False)
print("[+] Simulated dataset saved to 'lab_telemetry_historical.csv' (720 rows).")

# 2. Train the Random Forest Model
print("\n[*] Training Random Forest Regressor Model...")
X = df[['hour', 'day_of_week', 'is_weekend', 'active_pcs', 'idle_pcs']]
y = df['energy_kwh']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
model.fit(X_train, y_train)

predictions = model.predict(X_test)
rmse = mean_squared_error(y_test, predictions, squared=False)
print(f"[+] Model trained successfully. Root Mean Squared Error (RMSE): {rmse:.4f} kWh")

# 3. Analytics & Next Day Prediction
print("\n[*] Running descriptive analytics and forecasting...")
mean_energy = df['energy_kwh'].mean() * 24
max_energy = df['energy_kwh'].max() * 24
min_energy = df['energy_kwh'].min() * 24

print(f"    - Mean Daily Energy: {mean_energy:.2f} kWh")
print(f"    - Max Peak Daily Energy: {max_energy:.2f} kWh")

# Predict next 24 hours assuming typical weekday
next_24h_X = pd.DataFrame({
    'hour': range(24),
    'day_of_week': [0]*24, # Monday
    'is_weekend': [0]*24,
    'active_pcs': [30 if (8<=h<=18) else 2 for h in range(24)],
    'idle_pcs': [15 if (8<=h<=18) else 10 for h in range(24)]
})

pred_next_24h_before = model.predict(next_24h_X)
total_predicted_kwh_before = pred_next_24h_before.sum()

# Assume Policy Implementation: 0 idle PCs, forced sleep
next_24h_X_after = next_24h_X.copy()
next_24h_X_after['idle_pcs'] = 0 # Policy eliminates idle

pred_next_24h_after = model.predict(next_24h_X_after)
total_predicted_kwh_after = pred_next_24h_after.sum()

savings = total_predicted_kwh_before - total_predicted_kwh_after
savings_pct = (savings / total_predicted_kwh_before) * 100

print(f"\n[+] Forecast (Tomorrow):")
print(f"    - Unoptimized Expected Energy: {total_predicted_kwh_before:.2f} kWh")
print(f"    - Optimized Policy Energy: {total_predicted_kwh_after:.2f} kWh")
print(f"    - Expected Savings: {savings:.2f} kWh ({savings_pct:.2f}%)")

print("\n==================================================")
print(" Execution Completed. Ready for Deployment.")
print("==================================================\n")
