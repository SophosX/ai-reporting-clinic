#!/usr/bin/env python3
"""
Test script to simulate exactly what happens in the browser diff visualization
"""
import sys
sys.path.insert(0, '/var/www/ai_reporting/backend')

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.report_model import Report
from app.core.config import settings

def normalize_whitespace(text):
    """Exactly what the frontend does"""
    return ' '.join(text.split())

def simulate_diff_words(text1, text2):
    """
    Simulate the JavaScript diff.diffWords function
    Returns: list of (word, status) tuples where status is 'added', 'removed', or 'unchanged'
    """
    words1 = normalize_whitespace(text1).split()
    words2 = normalize_whitespace(text2).split()

    # Simple implementation - in reality diff.diffWords is more sophisticated
    # but this shows the basic behavior
    result = []
    i, j = 0, 0

    while i < len(words1) or j < len(words2):
        if i < len(words1) and j < len(words2):
            if words1[i] == words2[j]:
                result.append((words1[i], 'unchanged'))
                i += 1
                j += 1
            else:
                # Look ahead to see if this is an addition or removal
                if i + 1 < len(words1) and words1[i + 1] == words2[j]:
                    result.append((words1[i], 'removed'))
                    i += 1
                elif j + 1 < len(words2) and words1[i] == words2[j + 1]:
                    result.append((words2[j], 'added'))
                    j += 1
                else:
                    result.append((words1[i], 'removed'))
                    result.append((words2[j], 'added'))
                    i += 1
                    j += 1
        elif i < len(words1):
            result.append((words1[i], 'removed'))
            i += 1
        else:
            result.append((words2[j], 'added'))
            j += 1

    return result

def print_diff_visualization(diff_result):
    """Print colored diff like in the browser"""
    added_count = sum(1 for _, status in diff_result if status == 'added')
    removed_count = sum(1 for _, status in diff_result if status == 'removed')
    unchanged_count = sum(1 for _, status in diff_result if status == 'unchanged')

    print(f"\n📊 Statistics:")
    print(f"   Added (green): {added_count} words")
    print(f"   Removed (red): {removed_count} words")
    print(f"   Unchanged (gray): {unchanged_count} words")

    if added_count == 0 and removed_count == 0:
        print("\n✅ NO DIFFERENCES - All text shown in gray (unchanged)")
        return True
    else:
        print("\n⚠️  DIFFERENCES DETECTED")
        print("\nFirst 20 words of diff:")
        for i, (word, status) in enumerate(diff_result[:20]):
            if status == 'added':
                print(f"   [GREEN] {word}")
            elif status == 'removed':
                print(f"   [RED strikethrough] {word}")
            else:
                print(f"   [GRAY] {word}")
        return False

# Connect to database
engine = create_engine(settings.SQLALCHEMY_DATABASE_URI)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

# Test with our known reports
test_reports = [194, 197, 193]  # One identical, two different

print("="*80)
print("FINAL BROWSER DIFF SIMULATION TEST")
print("="*80)

for report_id in test_reports:
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report or not report.template_text:
        continue

    print(f"\n{'='*80}")
    print(f"Report ID {report_id}")
    print('='*80)

    diff_result = simulate_diff_words(report.template_text, report.report_text)
    is_identical = print_diff_visualization(diff_result)

    # Verdict
    if report_id == 194:
        if is_identical:
            print("\n✅✅ CORRECT: Report 194 shows no false differences!")
        else:
            print("\n❌❌ BUG: Report 194 should be identical but shows differences!")
    else:
        if not is_identical:
            print(f"\n✅ CORRECT: Report {report_id} has real differences")
        else:
            print(f"\n❌ UNEXPECTED: Report {report_id} shows as identical")

db.close()

print("\n" + "="*80)
print("TEST COMPLETE")
print("="*80)
