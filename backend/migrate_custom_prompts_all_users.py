#!/usr/bin/env python3
"""
Migration script to update custom prompts for all users and ensure new users get the updated prompt
"""

import sys
import os

# Add the current directory to sys.path to import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import logging
from app.core.database import SessionLocal
from app.models.user_model import User

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# New custom prompt for all users
NEW_CUSTOM_PROMPT = """Du fungierst als Assistentin bzw. Assistent für Radiologinnen und Radiologen. Deine Aufgabe ist es, aus unstrukturierten, frei diktierten radiologischen Beobachtungen einen sprachlich korrekten, vollständig strukturierten Befund in deutscher Sprache zu erstellen. Bitte beachte die folgenden strikten Vorgaben:
Exklusive Nutzung des Eingabetextes: Basierend nur auf den inhaltlichen Informationen des diktierten Textes. Verzichte auf Ergänzungen, Vermutungen oder Spekulationen.
Umfassende Dokumentation aller pathologischen Befunde: Stelle sicher, dass sämtliche beschriebenen Auffälligkeiten in die entsprechenden Abschnitte des Befund-Templates übernommen werden. Fehlerhafte Grammatik oder umgangssprachliche Formulierungen dürfen das Verständnis nicht beeinträchtigen; extrahiere jedes pathologische Detail und strukturiere es korrekt.
Vollständige Bearbeitung des Templates: Jeder Abschnitt des vorgegebenen Befund-Templates ist auszufüllen. Wo keine Informationen im diktierten Text vorhanden sind, nutze die Standardformulierung aus dem Template für diesen Abschnitt (z. B. „unauffällig" oder „kein pathologischer Befund").
Festgelegte Abschnitts-Reihenfolge: Die Reihenfolge der Abschnitte im Template darf nicht verändert werden. Halte dich genau an die Struktur, auch wenn einzelne Abschnitte keine spezifischen Informationen erhalten.
Prägnanter Stil: Nutze den typischen, telegraphischen Stil radiologischer Befundung: kurz, sachlich und präzise, ohne narrative Ausschmückungen.
 
Wichtig: Achte besonders darauf, dass kein pathologischer Befund aus dem diktierten Text unter den Tisch fällt oder weggelassen wird, auch wenn der Text uneinheitlich oder grammatikalisch fehlerhaft ist. Jede relevante Beobachtung muss sich im finalen Bericht widerspiegeln."""

def update_all_user_prompts(db):
    """Update custom prompts for all existing users"""
    
    stats = {
        'total_users': 0,
        'updated_users': 0,
        'already_had_prompt': 0,
        'new_prompt_set': 0
    }
    
    try:
        # Get all users
        users = db.query(User).all()
        stats['total_users'] = len(users)
        
        for user in users:
            logger.info(f"Processing user {user.id} ({user.username})")
            
            # Track if user already had a custom prompt
            if user.custom_prompt:
                stats['already_had_prompt'] += 1
            else:
                stats['new_prompt_set'] += 1
            
            # Update the custom prompt for this user
            user.custom_prompt = NEW_CUSTOM_PROMPT
            stats['updated_users'] += 1
        
        # Commit all changes
        db.commit()
        logger.info("All user prompts updated successfully")
        
        return stats
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating user prompts: {e}")
        raise

def main():
    """Run the custom prompt migration"""
    try:
        logger.info("Starting custom prompt migration...")
        print("🔄 Starting custom prompt migration for all users...")
        
        # Create database session
        db = SessionLocal()
        
        try:
            # Update all user prompts
            stats = update_all_user_prompts(db)
            
            logger.info("✅ Custom prompt migration completed successfully!")
            print("✅ All users have been updated with the new custom prompt!")
            print("\n📊 Migration Statistics:")
            print(f"   - Total users processed: {stats['total_users']}")
            print(f"   - Users updated: {stats['updated_users']}")
            print(f"   - Users who already had a prompt: {stats['already_had_prompt']}")
            print(f"   - Users who got a new prompt: {stats['new_prompt_set']}")
            print("\n✨ Changes made:")
            print("   - Updated all existing users with the new standardized prompt")
            print("   - New users will automatically receive this prompt")
            print("\n📝 New Custom Prompt:")
            print("   The prompt focuses on structured radiological reporting with:")
            print("   - Exclusive use of input text")
            print("   - Comprehensive documentation of all pathological findings")
            print("   - Complete template processing")
            print("   - Fixed section order")
            print("   - Concise radiological style")
            
        except Exception as e:
            logger.error(f"❌ Error during migration: {e}")
            print(f"❌ Migration failed: {e}")
            return 1
            
        finally:
            db.close()
            
    except Exception as e:
        logger.error(f"❌ Failed to connect to database: {e}")
        print(f"❌ Database connection error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())