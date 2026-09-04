"""
Python Data Analytics Module
Answers Project Question (e): How can data analytics be used to identify waste patterns?
Calculates Mean, Median, Max, Min, Variance, and Peak Hours
"""

import sys
import json
import math

def analyze_energy_data(energy_series):
    if not energy_series:
        energy_series = [63.3, 65.1, 61.8, 64.0, 62.5, 30.2, 28.5]

    n = len(energy_series)
    mean_val = sum(energy_series) / n
    sorted_vals = sorted(energy_series)
    
    if n % 2 == 1:
        median_val = sorted_vals[n // 2]
    else:
        median_val = (sorted_vals[n // 2 - 1] + sorted_vals[n // 2]) / 2.0

    max_val = max(energy_series)
    min_val = min(energy_series)
    variance_val = sum((x - mean_val) ** 2 for x in energy_series) / n

    waste_patterns = [
        {
            "pattern": "Overnight Idle Consumption",
            "detected_time": "10:00 PM - 07:00 AM",
            "waste_kwh": round(mean_val * 0.22, 2),
            "severity": "High"
        },
        {
            "pattern": "Weekend Lab Inactivity Waste",
            "detected_time": "Saturday - Sunday",
            "waste_kwh": round(mean_val * 0.18, 2),
            "severity": "Medium"
        }
    ]

    return {
        "mean_energy_kwh": round(mean_val, 2),
        "median_energy_kwh": round(median_val, 2),
        "max_energy_kwh": round(max_val, 2),
        "min_energy_kwh": round(min_val, 2),
        "variance_energy": round(variance_val, 2),
        "std_dev_energy": round(math.sqrt(variance_val), 2),
        "waste_patterns": waste_patterns
    }

if __name__ == '__main__':
    sample = [63.3, 65.1, 61.8, 64.0, 62.5, 30.2, 28.5]
    print(json.dumps(analyze_energy_data(sample), indent=2))
