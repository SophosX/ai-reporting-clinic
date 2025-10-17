#!/usr/bin/env python3
"""
Speed test for GPT-5 with low reasoning effort
"""

import sys
import os
import time
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.services.openai_service import get_completion

print("=" * 60)
print("   GPT-5 SPEED TEST (reasoning_effort='low')")
print("=" * 60)

# Test input
test_input = """
Thorax: Beidseits regelrecht belüftete Lungen, keine Infiltrate
Herz: Normalgroß, keine Stauungszeichen
Abdomen: Leber und Milz unauffällig
"""

template = """
BEFUND:
[Detaillierter Befund]

BEURTEILUNG:
[Zusammenfassung]
"""

print(f"\n📊 Configuration:")
print(f"   Model: {settings.UNI_API_MODEL}")
print(f"   Provider: {settings.AI_PROVIDER}")

print("\n⏱️  Starting speed test...")
start_time = time.time()

try:
    result = get_completion(test_input, template)
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"\n✅ Report generated in {duration:.2f} seconds")
    print("\n📝 Generated Report:")
    print("-" * 40)
    print(result[:500])
    print("-" * 40)
    
    if duration < 5:
        print(f"\n🚀 Excellent! Response time under 5 seconds!")
    elif duration < 10:
        print(f"\n✨ Good! Response time under 10 seconds")
    else:
        print(f"\n⚠️  Response took {duration:.2f} seconds - might be too slow")
        
except Exception as e:
    print(f"\n❌ Error: {e}")

print("\n" + "=" * 60)