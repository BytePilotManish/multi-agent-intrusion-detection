"""
Test script to verify confidence fix
"""
import requests
import json

# Test the alerts endpoint
try:
    response = requests.get("http://localhost:8000/api/alerts", timeout=5)
    if response.status_code == 200:
        alerts = response.json()
        print(f"\n=== TESTING CONFIDENCE FIX ===")
        print(f"Total alerts: {len(alerts)}")
        
        if len(alerts) > 0:
            print(f"\nFirst 5 alerts:")
            for i, alert in enumerate(alerts[:5], 1):
                ip = alert.get('ip', 'unknown')
                score = alert.get('threat_score', alert.get('severity', 0))
                conf = alert.get('model_confidence', 0)
                conf_pct = conf * 100 if conf else 0
                print(f"  {i}. IP: {ip}, Score: {score:.2f}, Confidence: {conf_pct:.1f}%")
            
            # Check if any have non-zero confidence
            non_zero = [a for a in alerts[:10] if a.get('model_confidence', 0) > 0]
            if non_zero:
                print(f"\n✅ SUCCESS: {len(non_zero)} alerts have confidence > 0%")
            else:
                print(f"\n❌ ISSUE: All alerts still show 0% confidence")
                print("   The API server needs to be restarted!")
        else:
            print("No alerts found")
    else:
        print(f"Error: HTTP {response.status_code}")
except Exception as e:
    print(f"Error connecting to API: {e}")
    print("Make sure the API server is running on http://localhost:8000")

