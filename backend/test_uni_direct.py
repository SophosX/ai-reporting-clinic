#!/usr/bin/env python3
"""
Direct test of University API with raw requests
"""

import requests
import json

# API Configuration
API_KEY = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJBbGV4YW5kZXIgRmVzbCIsImVtYWlsIjoiZmVzbC5hbEBjYW1wdXMubG11LmRlIiwiZXhwIjoxNzYzMjUxMTk5LCJpYXQiOjE3NTUyNjkwODJ9.z4v5fWdcAUlmYx4a7X4ADvIfaH3gsW8l7FaIIJupDIY"
BASE_URL = "https://api.truhn.ai"

# Test different endpoint patterns
endpoints = [
    "",
    "/completions",
    "/chat",
    "/chat/completions",
    "/v1/chat/completions",
    "/generate",
    "/api",
    "/api/chat",
    "/api/generate",
    "/predict",
    "/inference"
]

# Test different model names
models = [
    "gpt-4o-mini",
    "gpt-4o",
    "gpt-4",
    "gpt-3.5-turbo",
    "text-davinci-003",
    "default",
    "medical-gpt",
    "radiology",
    "model"
]

def test_endpoint(endpoint, model):
    """Test a specific endpoint and model combination"""
    url = BASE_URL + endpoint
    
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    # Try different payload formats
    payloads = [
        # OpenAI format
        {
            "model": model,
            "messages": [{"role": "user", "content": "Test"}],
            "max_tokens": 10
        },
        # Simple format
        {
            "prompt": "Test",
            "model": model,
            "max_tokens": 10
        },
        # Alternative format
        {
            "input": "Test",
            "model": model
        },
        # Minimal format
        {
            "text": "Test"
        }
    ]
    
    for i, payload in enumerate(payloads):
        try:
            response = requests.post(url, headers=headers, json=payload, timeout=5)
            if response.status_code != 404:
                print(f"✅ SUCCESS! Endpoint: {url}, Model: {model}, Payload format: {i+1}")
                print(f"   Status: {response.status_code}")
                print(f"   Response: {response.text[:200]}")
                return True
        except Exception as e:
            pass
    
    return False

print("=" * 60)
print("   UNIVERSITY API ENDPOINT DISCOVERY")
print("=" * 60)

# Test all combinations
found = False
for endpoint in endpoints:
    for model in models:
        if test_endpoint(endpoint, model):
            found = True
            print(f"\n🎯 Working configuration found!")
            print(f"   Endpoint: {BASE_URL}{endpoint}")
            print(f"   Model: {model}")
            break
    if found:
        break

if not found:
    print("\n❌ No working endpoint/model combination found")
    print("\nTrying to get API documentation...")
    
    # Try to get API docs
    doc_endpoints = ["/", "/docs", "/api-docs", "/swagger", "/help", "/v1"]
    for endpoint in doc_endpoints:
        try:
            response = requests.get(BASE_URL + endpoint, headers={"Authorization": f"Bearer {API_KEY}"}, timeout=5)
            if response.status_code == 200:
                print(f"\n📄 Found documentation at {BASE_URL}{endpoint}")
                print(response.text[:500])
                break
        except:
            pass