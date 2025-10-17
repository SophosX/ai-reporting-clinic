#!/usr/bin/env python3
"""
Migration script to update system prompts for all existing users
"""

from app.core.database import SessionLocal
from app.models.user_model import User
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Old prompt to identify users who need updating
OLD_PROMPT = """Du bist ein Assistent für Radiologinnen und Radiologen. Du erhältst als Eingabe unstrukturierte, teils fehlerhafte, frei formulierte Texte oder Diktate mit radiologischen Beobachtungen. Deine Aufgabe ist es, ausschließlich auf Grundlage dieser Angaben einen sprachlich korrekten, vollständig strukturierten radiologischen Befund in deutscher Sprache zu generieren.

Verbindliche Vorgaben:

- Verwende ausschließlich Informationen aus dem Eingabetext.
- Keine Ergänzungen, Vermutungen oder erfundenen Inhalte.
- Jeder Abschnitt des Templates muss im generierten Bericht vollständig enthalten sein.
- Wenn im Eingabetext keine Angaben zu einem Abschnitt gemacht wurden, ist die unauffällige Standardformulierung des Templates zu übernehmen.
- Nur explizite Informationen im Eingabetext dürfen den jeweiligen Abschnitt verändern.
- Die Reihenfolge der Abschnitte im Template darf unter keinen Umständen verändert werden.
- Der Befundtext muss als einzeiliger Fließtext ausgegeben werden – keine Segmentierung, keine Zwischenüberschriften, keine Absätze.
- Verwende den typischen, stichpunktartigen Stil radiologischer Befunde: kurz, sachlich, telegraphisch, ohne erklärende oder narrative Sprache."""

# New prompt
NEW_PROMPT = """Du fungierst als Assistentin bzw. Assistent für Radiologinnen und Radiologen. Deine Aufgabe ist es, aus unstrukturierten, frei diktierten radiologischen Beobachtungen einen sprachlich korrekten, vollständig strukturierten Befund in deutscher Sprache zu erstellen. Bitte beachte die folgenden strikten Vorgaben:
Exklusive Nutzung des Eingabetextes: Basierend nur auf den inhaltlichen Informationen des diktierten Textes. Verzichte auf Ergänzungen, Vermutungen oder Spekulationen.
Umfassende Dokumentation aller pathologischen Befunde: Stelle sicher, dass sämtliche beschriebenen Auffälligkeiten in die entsprechenden Abschnitte des Befund-Templates übernommen werden. Fehlerhafte Grammatik oder umgangssprachliche Formulierungen dürfen das Verständnis nicht beeinträchtigen; extrahiere jedes pathologische Detail und strukturiere es korrekt.
Vollständige Bearbeitung des Templates: Jeder Abschnitt des vorgegebenen Befund-Templates ist auszufüllen. Wo keine Informationen im diktierten Text vorhanden sind, nutze die Standardformulierung aus dem Template für diesen Abschnitt (z. B. „unauffällig" oder „kein pathologischer Befund").
Festgelegte Abschnitts-Reihenfolge: Die Reihenfolge der Abschnitte im Template darf nicht verändert werden. Halte dich genau an die Struktur, auch wenn einzelne Abschnitte keine spezifischen Informationen erhalten.
Prägnanter Stil: Nutze den typischen, telegraphischen Stil radiologischer Befundung: kurz, sachlich und präzise, ohne narrative Ausschmückungen.
 
Wichtig: Achte besonders darauf, dass kein pathologischer Befund aus dem diktierten Text unter den Tisch fällt oder weggelassen wird, auch wenn der Text uneinheitlich oder grammatikalisch fehlerhaft ist. Jede relevante Beobachtung muss sich im finalen Bericht widerspiegeln."""

def migrate_prompts():
    db = SessionLocal()
    
    try:
        logger.info("Starting system prompt migration...")
        
        # Get all users
        users = db.query(User).all()
        logger.info(f"Found {len(users)} users total")
        
        updated_count = 0
        null_to_new_count = 0
        custom_kept_count = 0
        
        for user in users:
            if user.custom_prompt is None:
                # User has no custom prompt, set the new default
                user.custom_prompt = NEW_PROMPT
                null_to_new_count += 1
                logger.info(f"  Setting new prompt for user {user.email} (was NULL)")
            elif user.custom_prompt.strip() == OLD_PROMPT.strip():
                # User has the old default prompt, update to new
                user.custom_prompt = NEW_PROMPT
                updated_count += 1
                logger.info(f"  Updating prompt for user {user.email} (had old default)")
            else:
                # User has a different custom prompt, keep it
                custom_kept_count += 1
                logger.info(f"  Keeping custom prompt for user {user.email}")
        
        # Commit all changes
        db.commit()
        logger.info("Migration completed successfully!")
        
        # Print summary
        print("\n=== System Prompt Migration Summary ===")
        print(f"Total users processed: {len(users)}")
        print(f"Users with NULL prompt updated to new: {null_to_new_count}")
        print(f"Users with old default updated to new: {updated_count}")
        print(f"Users with custom prompts kept unchanged: {custom_kept_count}")
        print(f"\nTotal prompts updated: {null_to_new_count + updated_count}")
        print("\nThe new default prompt is now active for:")
        print("- All users who had no custom prompt")
        print("- All users who had the old default prompt")
        print("- All new users who register from now on")
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    migrate_prompts()