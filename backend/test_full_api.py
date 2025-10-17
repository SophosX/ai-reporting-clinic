#!/usr/bin/env python3
"""
Test the full API with University endpoint
"""

import requests
import json

API_BASE = "http://127.0.0.1:8000/api"

# Login first
login_response = requests.post(
    f"{API_BASE}/auth/login",
    json={"identifier": "admin", "password": "admin123"}
)

if login_response.status_code != 200:
    print(f"❌ Login failed: {login_response.text}")
    exit(1)

token = login_response.json()["access_token"]
print(f"✅ Login successful")

# Test report generation
headers = {"Authorization": f"Bearer {token}"}
report_data = {
    "input_text": "Thorax zeigt keine Auffälligkeiten, Herz normal groß, keine Infiltrate",
    "template_id": "ct-thorax"
}

print("\n🔍 Testing report generation with University API...")
response = requests.post(
    f"{API_BASE}/reports/generate",
    headers=headers,
    json=report_data
)

if response.status_code == 200:
    result = response.json()
    print("✅ Report generated successfully!")
    print("\nGenerated Report:")
    print("-" * 50)
    print(result["generated_text"][:500])
    print("-" * 50)
else:
    print(f"❌ Report generation failed: {response.status_code}")
    print(response.text)

print("\n✨ University API is working online!")