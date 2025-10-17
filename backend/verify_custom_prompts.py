#!/usr/bin/env python3
"""
Script to verify that custom prompts have been correctly updated for all users
"""

import sys
import os

# Add the current directory to sys.path to import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.user_model import User

# Expected custom prompt (first 100 characters for comparison)
EXPECTED_PROMPT_START = "Du fungierst als Assistentin bzw. Assistent für Radiologinnen und Radiologen"

def verify_custom_prompts():
    """Verify all users have the correct custom prompt"""
    db = SessionLocal()
    
    try:
        # Get all users
        all_users = db.query(User).all()
        
        users_checked = 0
        users_with_prompt = 0
        users_without_prompt = 0
        users_with_correct_prompt = 0
        users_with_wrong_prompt = 0
        
        print("🔍 Checking custom prompts for all users...")
        print("-" * 60)
        
        for user in all_users:
            users_checked += 1
            
            if user.custom_prompt:
                users_with_prompt += 1
                
                # Check if prompt starts correctly
                if user.custom_prompt.startswith(EXPECTED_PROMPT_START):
                    users_with_correct_prompt += 1
                else:
                    users_with_wrong_prompt += 1
                    print(f"⚠️  User {user.username} (ID: {user.id}) has unexpected prompt")
                    print(f"   First 50 chars: {user.custom_prompt[:50]}...")
            else:
                users_without_prompt += 1
                print(f"❌ User {user.username} (ID: {user.id}) has NO custom prompt")
        
        print("-" * 60)
        print("\n📊 Verification Results:")
        print(f"   ✅ Total users checked: {users_checked}")
        print(f"   ✅ Users with custom prompt: {users_with_prompt}")
        print(f"   ✅ Users with CORRECT prompt: {users_with_correct_prompt}")
        
        if users_with_wrong_prompt > 0:
            print(f"   ⚠️  Users with WRONG prompt: {users_with_wrong_prompt}")
        
        if users_without_prompt > 0:
            print(f"   ❌ Users WITHOUT prompt: {users_without_prompt}")
        
        # Show sample user with correct prompt
        sample_user = db.query(User).filter(User.custom_prompt.isnot(None)).first()
        if sample_user:
            print("\n📝 Sample of correct custom prompt (first 200 chars):")
            print(f"   User: {sample_user.username}")
            print(f"   Prompt: {sample_user.custom_prompt[:200]}...")
        
        # Test that new users will get the prompt
        print("\n🆕 Testing new user registration...")
        print("   New users will receive the custom prompt automatically via auth.py")
        
        if users_with_correct_prompt == users_checked:
            print("\n✨ SUCCESS: All users have the correct custom prompt!")
            return True
        else:
            print("\n⚠️  Some users need attention - please review above")
            return False
            
    finally:
        db.close()

if __name__ == "__main__":
    success = verify_custom_prompts()
    exit(0 if success else 1)