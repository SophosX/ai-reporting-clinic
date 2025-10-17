#!/usr/bin/env python3
"""
Script to verify that templates have been correctly updated with fixed encoding
"""

import sys
import os

# Add the current directory to sys.path to import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.template_model import UserTemplate
from app.models.user_model import User

def check_encoding_issues(text):
    """Check if text contains encoding issues"""
    if not text:
        return False
    
    encoding_issues = ['Ã¤', 'Ã¶', 'Ã¼', 'ÃŸ', 'Ã–', 'Ãœ', 'Ã„']
    
    for issue in encoding_issues:
        if issue in text:
            return True
    
    return False

def verify_templates():
    """Verify all templates have correct encoding"""
    db = SessionLocal()
    
    try:
        # Check all templates
        all_templates = db.query(UserTemplate).all()
        
        issues_found = []
        templates_checked = 0
        
        for template in all_templates:
            templates_checked += 1
            
            # Check title
            if check_encoding_issues(template.title):
                issues_found.append({
                    'user_id': template.user_id,
                    'template_id': template.template_id,
                    'title': template.title,
                    'issue': 'title has encoding issues'
                })
            
            # Check text
            if check_encoding_issues(template.text):
                issues_found.append({
                    'user_id': template.user_id,
                    'template_id': template.template_id,
                    'title': template.title,
                    'issue': 'text has encoding issues'
                })
        
        print(f"✅ Checked {templates_checked} templates")
        
        if issues_found:
            print(f"⚠️  Found {len(issues_found)} templates with encoding issues:")
            for issue in issues_found[:10]:  # Show first 10 issues
                print(f"   - User {issue['user_id']}, Template: {issue['template_id']} - {issue['issue']}")
            if len(issues_found) > 10:
                print(f"   ... and {len(issues_found) - 10} more issues")
        else:
            print("✨ All templates have correct encoding!")
        
        # Show sample of corrected templates
        sample_templates = db.query(UserTemplate).filter(
            UserTemplate.template_id.in_(['ct-thorax', 'mrt-knie', 'CTBNNH'])
        ).limit(3).all()
        
        print("\n📋 Sample of corrected templates:")
        for template in sample_templates:
            print(f"\n{template.title}:")
            # Show first 100 characters of text
            preview = template.text[:100] if template.text else ""
            print(f"   {preview}...")
            
    finally:
        db.close()

if __name__ == "__main__":
    verify_templates()