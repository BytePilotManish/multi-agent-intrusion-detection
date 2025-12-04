#!/usr/bin/env python3
"""Comprehensive system check for IDS"""

import requests
import json
import sys
from datetime import datetime

def test_backend_apis():
    """Test all backend API endpoints"""
    print("=" * 60)
    print("1. BACKEND API TESTS")
    print("=" * 60)
    
    base_url = "http://localhost:8000"
    results = {"passed": 0, "failed": 0}
    
    # Test 1: Attacks Today
    try:
        r = requests.get(f"{base_url}/api/stats/attacks-today", timeout=5)
        if r.status_code == 200:
            data = r.json()
            count = data.get("count", 0)
            print(f"[OK] Attacks Today API: {count} attacks")
            results["passed"] += 1
        else:
            print(f"[FAIL] Attacks Today API: Status {r.status_code}")
            results["failed"] += 1
    except Exception as e:
        print(f"[FAIL] Attacks Today API: {str(e)}")
        results["failed"] += 1
    
    # Test 2: Agent Status
    try:
        r = requests.get(f"{base_url}/api/agents/status", timeout=5)
        if r.status_code == 200:
            agents = r.json()
            print(f"[OK] Agent Status API: {len(agents)} agents")
            if agents and "last_update" in agents[0]:
                print(f"  -> last_update field: Present")
                print(f"  -> Sample last_update: {agents[0].get('last_update', 'N/A')}")
            else:
                print(f"  -> last_update field: Missing")
            results["passed"] += 1
        else:
            print(f"[FAIL] Agent Status API: Status {r.status_code}")
            results["failed"] += 1
    except Exception as e:
        print(f"[FAIL] Agent Status API: {str(e)}")
        results["failed"] += 1
    
    # Test 3: Alerts
    try:
        r = requests.get(f"{base_url}/api/alerts?limit=5", timeout=5)
        if r.status_code == 200:
            alerts = r.json()
            print(f"[OK] Alerts API: {len(alerts)} alerts")
            if alerts:
                alert = alerts[0]
                confidence = alert.get("anomaly_confidence") or alert.get("model_confidence") or 0
                severity = alert.get("severity", "N/A")
                action = alert.get("action", "N/A")
                print(f"  -> Sample confidence: {confidence * 100:.1f}%")
                print(f"  -> Sample severity: {severity}")
                print(f"  -> Sample action: {action}")
            results["passed"] += 1
        else:
            print(f"[FAIL] Alerts API: Status {r.status_code}")
            results["failed"] += 1
    except Exception as e:
        print(f"[FAIL] Alerts API: {str(e)}")
        results["failed"] += 1
    
    # Test 4: Latest Threats
    try:
        r = requests.get(f"{base_url}/api/threats/latest?limit=5", timeout=5)
        if r.status_code == 200:
            threats = r.json()
            print(f"[OK] Latest Threats API: {len(threats)} threats")
            results["passed"] += 1
        else:
            print(f"[FAIL] Latest Threats API: Status {r.status_code}")
            results["failed"] += 1
    except Exception as e:
        print(f"[FAIL] Latest Threats API: {str(e)}")
        results["failed"] += 1
    
    # Test 5: Login
    try:
        r = requests.post(
            f"{base_url}/api/auth/login",
            json={"username": "admin", "password": "admin"},
            timeout=5
        )
        if r.status_code == 200:
            data = r.json()
            print(f"[OK] Login API: Success (token present: {bool(data.get('token'))})")
            results["passed"] += 1
        else:
            print(f"[FAIL] Login API: Status {r.status_code}")
            results["failed"] += 1
    except Exception as e:
        print(f"[FAIL] Login API: {str(e)}")
        results["failed"] += 1
    
    return results

def test_database():
    """Test database functionality"""
    print("\n" + "=" * 60)
    print("2. DATABASE TESTS")
    print("=" * 60)
    
    try:
        from database import IDSDatabase
        db = IDSDatabase()
        
        threat_count = db.get_threat_count()
        alert_count = db.get_alert_count()
        attacks_today = db.get_attacks_today_count()
        
        print(f"[OK] Database connection: OK")
        print(f"  -> Total threats: {threat_count}")
        print(f"  -> Total alerts: {alert_count}")
        print(f"  -> Attacks today: {attacks_today}")
        
        # Test user authentication
        user = db.get_user_by_username("admin")
        if user:
            print(f"[OK] Default admin user: Present")
        else:
            print(f"[FAIL] Default admin user: Missing")
        
        return {"passed": 1, "failed": 0}
    except Exception as e:
        print(f"[FAIL] Database test: {str(e)}")
        return {"passed": 0, "failed": 1}

def test_frontend():
    """Test frontend accessibility"""
    print("\n" + "=" * 60)
    print("3. FRONTEND TESTS")
    print("=" * 60)
    
    try:
        r = requests.get("http://localhost:5173", timeout=5)
        if r.status_code == 200:
            print(f"[OK] Frontend server: Running on port 5173")
            return {"passed": 1, "failed": 0}
        else:
            print(f"[FAIL] Frontend server: Status {r.status_code}")
            return {"passed": 0, "failed": 1}
    except Exception as e:
        print(f"[FAIL] Frontend server: {str(e)}")
        return {"passed": 0, "failed": 1}

def main():
    """Run all tests"""
    print("\n" + "=" * 60)
    print("COMPREHENSIVE IDS SYSTEM CHECK")
    print("=" * 60)
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    api_results = test_backend_apis()
    db_results = test_database()
    frontend_results = test_frontend()
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    total_passed = api_results["passed"] + db_results["passed"] + frontend_results["passed"]
    total_failed = api_results["failed"] + db_results["failed"] + frontend_results["failed"]
    total_tests = total_passed + total_failed
    
    print(f"Total Tests: {total_tests}")
    print(f"Passed: {total_passed}")
    print(f"Failed: {total_failed}")
    print(f"Success Rate: {(total_passed/total_tests*100):.1f}%")
    
    if total_failed == 0:
        print("\n[OK] ALL TESTS PASSED - System is fully operational!")
        return 0
    else:
        print("\n[FAIL] SOME TESTS FAILED - Please review the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())

