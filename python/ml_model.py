"""
Python Combined ML Engine CLI Bridge
Executes analytics, prediction, and optimization in one JSON payload.
Used by PHP api/analytics_bridge.php
"""

import sys
import json
from analytics import analyze_energy_data
from prediction import predict_tomorrow_metrics
from optimizer import run_greedy_optimization

def get_complete_ai_payload():
    historical = [63.3, 65.1, 61.8, 64.0, 62.5, 30.2, 28.5]
    analytics = analyze_energy_data(historical)
    prediction = predict_tomorrow_metrics(historical)
    optimization = run_greedy_optimization()

    return {
        "status": "success",
        "engine": "GreenLab Python AI & Analytics Engine v1.0",
        "analytics": analytics,
        "prediction": prediction,
        "optimization": optimization
    }

if __name__ == '__main__':
    payload = get_complete_ai_payload()
    print(json.dumps(payload, indent=2))
