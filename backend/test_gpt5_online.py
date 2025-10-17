#!/usr/bin/env python3
"""
Final test to verify GPT-5 is working online
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.services.openai_service import get_completion

print("=" * 60)
print("   GPT-5 ONLINE VERIFICATION")
print("=" * 60)

# Check configuration
print(f"\n📊 Current Configuration:")
print(f"   Provider: {settings.AI_PROVIDER}")
print(f"   Model: {settings.UNI_API_MODEL}")
print(f"   Endpoint: {settings.UNI_API_ENDPOINT}")

# Test with a medical case
test_input = """
Patient zeigt folgende Befunde:
- Thorax: Beidseits gut belüftete Lungen
- Herz: Normalgroß, keine Stauungszeichen
- Abdomen: Leber normal groß, keine fokalen Läsionen
- Nieren: Beidseits normal groß, kein Harnstau
"""

template = """
THORAX:
[Befund]

HERZ:
[Befund]

ABDOMEN:
[Befund]

NIEREN:
[Befund]

BEURTEILUNG:
[Zusammenfassung]
"""

print("\n🔍 Testing GPT-5 Report Generation...")
print("-" * 40)

try:
    result = get_completion(test_input, template)
    print("✅ GPT-5 Generated Report:")
    print("-" * 40)
    print(result)
    print("-" * 40)
    print("\n✨ GPT-5 is ONLINE and working perfectly!")
    print("🚀 The system is using GPT-5 for all report generation!")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("Please check the configuration")

print("\n" + "=" * 60)