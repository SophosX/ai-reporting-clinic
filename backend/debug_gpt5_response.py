#!/usr/bin/env python3
"""
Debug script to analyze GPT-5 response structure
"""

import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.config import settings
from app.services.openai_service import get_ai_client, get_model_name

print("=" * 60)
print("   GPT-5 RESPONSE DEBUG")
print("=" * 60)

# Get client and model
client = get_ai_client()
model = get_model_name()

print(f"\nModel: {model}")
print(f"Provider: {settings.AI_PROVIDER}")

# Simple test
test_message = "Sag einfach 'Hallo'"

print("\n🔍 Sending test request...")
print(f"Message: {test_message}")

try:
    # Send request with GPT-5 parameters
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": test_message}
        ],
        max_completion_tokens=4000
    )
    
    print("\n📊 Full Response Object:")
    print("-" * 40)
    print(f"Type: {type(response)}")
    print(f"Response: {response}")
    
    print("\n📝 Response Attributes:")
    print("-" * 40)
    for attr in dir(response):
        if not attr.startswith('_'):
            try:
                value = getattr(response, attr)
                if not callable(value):
                    print(f"{attr}: {value}")
            except:
                pass
    
    print("\n🎯 Choices:")
    print("-" * 40)
    if hasattr(response, 'choices') and response.choices:
        for i, choice in enumerate(response.choices):
            print(f"Choice {i}:")
            print(f"  Type: {type(choice)}")
            print(f"  Content: {choice}")
            if hasattr(choice, 'message'):
                print(f"  Message type: {type(choice.message)}")
                print(f"  Message: {choice.message}")
                if hasattr(choice.message, 'content'):
                    print(f"  Message content: '{choice.message.content}'")
                    print(f"  Content length: {len(choice.message.content) if choice.message.content else 0}")
    
    print("\n💡 Extracted Content:")
    print("-" * 40)
    if response.choices and response.choices[0].message:
        content = response.choices[0].message.content
        print(f"Content: '{content}'")
        print(f"Is None: {content is None}")
        print(f"Is empty string: {content == ''}")
        print(f"Length: {len(content) if content else 0}")
    else:
        print("No choices or message found!")
        
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)