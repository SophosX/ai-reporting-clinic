#!/usr/bin/env python3
"""
Test script for University API endpoint integration
This script tests the connection to https://api.truhn.ai
"""

import sys
import os
import json

# Add the current directory to sys.path to import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.services.openai_service import get_ai_client, get_model_name, get_completion

def test_uni_api_configuration():
    """Test if University API is properly configured"""
    print("🔍 Testing University API Configuration...")
    print("-" * 60)
    
    # Check current provider
    print(f"Current AI Provider: {settings.AI_PROVIDER}")
    
    if settings.AI_PROVIDER != "uni":
        print("⚠️  AI_PROVIDER is not set to 'uni'")
        print("   To use University API, set AI_PROVIDER=uni in .env file")
        return False
    
    # Check API key
    if not settings.UNI_API_KEY or settings.UNI_API_KEY == "your-university-api-key-here":
        print("❌ UNI_API_KEY is not configured!")
        print("   Please set UNI_API_KEY in .env file")
        return False
    else:
        # Mask the API key for security
        masked_key = settings.UNI_API_KEY[:10] + "..." + settings.UNI_API_KEY[-4:] if len(settings.UNI_API_KEY) > 14 else "***"
        print(f"✅ UNI_API_KEY is configured: {masked_key}")
    
    # Check endpoint
    print(f"✅ UNI_API_ENDPOINT: {settings.UNI_API_ENDPOINT}")
    print(f"✅ UNI_API_MODEL: {settings.UNI_API_MODEL}")
    
    return True

def test_uni_api_connection():
    """Test actual connection to University API"""
    print("\n🔗 Testing University API Connection...")
    print("-" * 60)
    
    try:
        # Get the AI client
        client = get_ai_client()
        model = get_model_name()
        
        print(f"Using model: {model}")
        print("Sending test request to University API...")
        
        # Simple test prompt
        test_prompt = "Bitte antworte nur mit 'API funktioniert'."
        
        # Use different parameters for gpt-5
        if model == "gpt-5":
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "Du bist ein Test-Assistent."},
                    {"role": "user", "content": test_prompt}
                ],
                reasoning_effort="low",  # Minimize thinking time
                max_completion_tokens=500
            )
        else:
            response = client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "Du bist ein Test-Assistent."},
                    {"role": "user", "content": test_prompt}
                ],
                temperature=0,
                max_tokens=50
            )
        
        result = response.choices[0].message.content
        print(f"✅ API Response: {result}")
        print("\n✨ University API is working correctly!")
        return True
        
    except Exception as e:
        print(f"❌ Error connecting to University API: {e}")
        print("\nPossible issues:")
        print("1. API key might be invalid")
        print("2. API endpoint might be unreachable")
        print("3. Model name might be incorrect")
        return False

def test_medical_report_generation():
    """Test medical report generation with University API"""
    print("\n📝 Testing Medical Report Generation...")
    print("-" * 60)
    
    if settings.AI_PROVIDER != "uni":
        print("Skipping - AI_PROVIDER is not set to 'uni'")
        return
    
    try:
        # Sample radiological input
        test_input = "Thorax unauffällig, keine Infiltrate, Herz normal groß"
        template = "Lunge: [BEFUND]\nHerz: [BEFUND]\nBeurteilung: [BEURTEILUNG]"
        
        print("Input text:", test_input)
        print("Template:", template)
        print("\nGenerating report...")
        
        result = get_completion(test_input, template)
        
        print("\n✅ Generated Report:")
        print("-" * 40)
        print(result)
        print("-" * 40)
        print("\n✨ Report generation successful!")
        
    except Exception as e:
        print(f"❌ Error generating report: {e}")

def main():
    """Run all tests"""
    print("=" * 60)
    print("   UNIVERSITY API INTEGRATION TEST")
    print("=" * 60)
    
    # Test configuration
    config_ok = test_uni_api_configuration()
    
    if config_ok:
        # Test connection
        connection_ok = test_uni_api_connection()
        
        if connection_ok:
            # Test report generation
            test_medical_report_generation()
    else:
        print("\n⚠️  Please configure the University API first:")
        print("\n1. Edit the file: /var/www/ai_reporting/backend/.env")
        print("2. Set: AI_PROVIDER=uni")
        print("3. Set: UNI_API_KEY=your-actual-api-key-from-university")
        print("4. Save the file and run this test again")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()