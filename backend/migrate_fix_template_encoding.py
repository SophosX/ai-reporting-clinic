#!/usr/bin/env python3
"""
Migration script to fix encoding issues in templates and update all user templates
This will update both default templates and all user overrides
"""

import sys
import os
import json

# Add the current directory to sys.path to import app modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import logging
from app.core.database import SessionLocal
from app.models.template_model import UserTemplate
from app.models.user_model import User

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def fix_encoding(text):
    """Fix common UTF-8 encoding issues"""
    if not text:
        return text
    
    # Replace common encoding errors
    replacements = {
        'Ã¤': 'ä',
        'Ã¶': 'ö',
        'Ã¼': 'ü',
        'ÃŸ': 'ß',
        'Ã–': 'Ö',
        'Ãœ': 'Ü',
        'Ã„': 'Ä',
        'Â³': '³',  # for mm³
        'Â²': '²',  # for mm²
    }
    
    result = text
    for old, new in replacements.items():
        result = result.replace(old, new)
    
    return result

# Updated templates with fixed encoding
UPDATED_TEMPLATES = {
    "roentgen-thorax": {
        "title": "Röntgen Thorax",
        "text": """Keine pneumonischen Infiltrate. Keine Pleuraergüsse. Kein Pneumothorax. Normalgroße Herzsilhouette. Keine Zeichen der pulmonalvenösen Stauung. Mittelständiges schlankes Mediastinum mit regelrechter Hiluskonfiguration. Mitabgebildeter Weichteilmantel unauffällig. Unauffällige Darstellung des miterfassten Achsenskeletts."""
    },
    "ct-thorax": {
        "title": "CT Thorax",
        "text": """Beidseits regelrecht belüftete Lungenflügel, keine relevanten Belüftungsstörungen. Keine pneumonischen Infiltrate. Kein Pleuraerguss. Kein Pneumothorax. Keine malignomsuspekten intrapulmonalen Rundherde. Normgroßes Herz. Kein Perikarderguss. Regelrechte Darstellung der großen intrathorakalen Gefäße. Keine thorakale Lymphadenopathie. Unauffällige Darstellung der miterfassten Oberbauchorgane. Unauffällige Darstellung des miterfassten Achsenskeletts sowie der miterfassten Weichteile."""
    },
    "ct-abdomen": {
        "title": "CT Abdomen",
        "text": """Regelrechte Darstellung der Leber ohne Nachweis fokaler Parenchymläsionen. Regelrechte Kontrastierung der venösen und portalvenösen Gefäße. Arterieller Normalversorgungstyp. Keine intra- oder extrahepatische Cholestase. Unauffällige Gallenblase. Regelrechte Darstellung der Milz, des Pancreas sowie der Nebennieren. Regelrechte Darstellung der Nieren, kein Harnstau. Harnblase unauffällig. Regelrechte Kontrastierung der Darmwände von Dünn- und Dickdarm. Keine Passagestörung. Regelrechte Darstellung der Organe im kleinen Becken. Keine freie intraabdominale Flüssigkeit. Keine freie Luft. Keine abdominelle Lymphadenopathie. Soweit in der aktuellen Phase abgrenzbar regelrechte Kontrastierung der abgebildeten Gefäßabschnitte. Unauffällige Darstellung der miterfassten Oberbauchorgane. Unauffällige Darstellung des miterfassten Achsenskeletts sowie der miterfassten Weichteile."""
    },
    "mrt-schulter": {
        "title": "MRT Schulter",
        "text": """Regelrechte Artikulation des Glenohumeralgelenks. Normal konfigurierter Oberarmkopf. Regelrecht konfigurierte Pfanne. Glatte Gelenkflächen bei normal breiter Kortikalis. Regelrecht weiter Gelenkspalt. Homogenes, fettäquivalentes Knochenmarksignal. Labrum glenoidale allseits intakt. Normale Konfiguration des Akromioklavikulargelenks. Keine Gelenkhypertrophie. Subakromiales Fettgewebe erhalten. Regelrechte Darstellung der Rotatorenmanschette. M. supraspinatus mit normaler Lage, Breite, Signalgebung und normalem Muskel-Sehnen-Übergang. Intakte Bizepssehne mit regelrechtem Verlauf im Canalis bicipitis. Unauffällige Darstellung der das Schultergelenk deckenden Muskulatur. Unauffällige Darstellung der mitabgebildeten Lungenabschnitte. Unauffällige Darstellung der mitabgebildeten Weichteile."""
    },
    "mrt-knie": {
        "title": "MRT Knie",
        "text": """Regelrechte Artikulation des Kniegelenks. Kein Gelenkerguss. Regelrechte Kontur und Signalintentsität des Gelenkknorpels sowie der Menisci. Regelrechte Darstellung des vorderen und hinteren Kreuzbandes sowie des medialen und lateralen Kollateralbandes. Ebenfalls unauffällige Darstellung der Patellarsehne und der Retinacula patellae. Nach Kontrastmittelapplikation zeigt sich keine auffällige Kontrastmittelanreicherung als Hinweis auf eine entzündliche Veränderung. Altersentsprechende Epiphysenfugen. Regelrechte Signalintensität der abgebildeten Knochenmarksräume und der mitabgebildeten Weichteile, insbesondere kein Nachweis einer frischen knöchernen Verletzung."""
    },
    "CTBABKURZ": {
        "title": "Normalbefund Abdomen Kurz",
        "text": """Unauffällige Darstellung der parenchymatösen Oberbauchorgane. Keine Cholestase. Unauffällige Darstellung des Darms, keine Zeichen einer Passagestörung.
Keine freie intraabdominale Flüssigkeit, keine freie Luft. Keine abdominelle Lymphadenopathie."""
    },
    "CTBASBEST": {
        "title": "Normalbefund Asbest",
        "text": """Atemartefakte.
Tracheobronchialsystem frei durchgängig. Regelrechte Belüftung beider Lungenflügel. Keine pneumonischen Infiltrate. Kein Pleuraerguss. Kein Pneumothorax. Keine malignomsuspekten intrapulmonalen Rundherde. Keine Pleuraplaques.

Normgroßes Herz ohne Dekompensationszeichen. Kein Perikarderguss.
Thorax symmetrisch, Mediastinum mittelständig und nicht verbreitert. Schilddrüse unauffällig.
Keine thorakale Lymphadenopathie.

Partiell miterfasste Oberbauchorgane in nativer Low-Dose-Technik unauffällig.
Gering degenerative Wirbelsäulenveränderungen, keine Fraktur."""
    },
    "CTBCCT": {
        "title": "Normalbefund CCT",
        "text": """Regelrechte kortikomedulläre Differenzierung sowie Abgrenzbarkeit der Stammganglien. Mittelständiger Interhemisphärenspalt. Basale Zisternen abgrenzbar. Regelrechte Darstellung der inneren und äußeren Liquorräume.

Regelrechte Darstellung der abgebildeten pneumatisierten Räume. Knöcherne Strukturen unauffällig."""
    },
    "CTBHALS": {
        "title": "Normalbefund Hals CT",
        "text": """Regelrechte, symmetrische Darstellung der Halsweichteile ohne Nachweis einer umschriebenen Raumforderung. Keine zervikale Lymphadenopathie.
Normal große Schilddrüse. Regelrechte Kontrastierung der Halsgefäße.
Freie Belüftung der partiell miterfassten Nasennebenhöhlen."""
    },
    "CTBLAE": {
        "title": "Normalbefund LAE",
        "text": """Thorax:
Regelrechte Kontrastierung der Lungenarterien ohne Nachweis eines Embolus. Keine Rechtsherzbelastungszeichen. Ebenso regelrechte Kontrastierung der Aorta thorakalis und ihrer supraaortalen Gefäßabgänge ohne Nachweis eines Aneurysma oder einer Gefäßdissektion.
Normale Herzgröße ohne Dekompensationszeichen, kein Perikarderguss.
Regelrechte Belüftung beider Lungenflügel ohne Infiltrate. Keine Pleuraergüsse.
Kein Pneumothorax. Keine intrapulmonalen Rundherde. Keine thorakale Lymphadenopathie.

Unauffällige Darstellung der mitabgebildeten Oberbauchorgane.
Gering degenerative Wirbelsäulenveränderungen, keine Fraktur.

CT-Phlebographie:
Regelrechte Kontrastierung der Becken- und tiefen Oberschenkelvenen ohne Nachweis einer Thrombose. Unauffällige mitabgebildete Beckenorgane. Keine freie Flüssigkeit, keine freie Luft.

Sigmadivertikulose und Sigma elongatum. Degenerative Veränderungen der LWS."""
    },
    "CTBNNH": {
        "title": "Normalbefund Nasennebenhöhlen CT",
        "text": """Nasennebenhöhlen regelrecht geformt, normal pneumatisiert und nicht verlegt. Knöcherne Begrenzung allseits glatt und scharf abgrenzbar. Keine Schleimhautschwellung, keine Flüssigkeitsspiegel, somit kein Anhalt für eine Sinusitis. Unauffällige Nasenhaupthöhle mit mittelständigem Septum. Keine röntgendichten Fremdkörper."""
    },
    "CTBSTEIN": {
        "title": "Normalbefund Steinsuche",
        "text": """Kein Nachweis eines röntgendichten Konkrements in den ableitenden Harnwegen beidseits. Kein Harnstau. Soweit in Low-Dose-Technik beurteilbar unauffällige Darstellung beider Nieren sowie der übrigen miterfassten parenchymatösen Oberbauchorgane.
Regelrechte Darstellung des Darmes ohne Hinweis auf eine Passagestörung.
Keine freie abdominelle Flüssigkeit und Luft.
Unauffällige knöcherne Strukturen."""
    },
    "CTBT": {
        "title": "Normalbefund Thorax",
        "text": """Beidseits regelrecht belüftete Lungenflügel, keine relevanten Belüftungsstörungen. Keine pneumonischen Infiltrate. Kein Pleuraerguss. Kein Pneumothorax.
Keine malignomsuspekten intrapulmonalen Rundherde.
Normgroßes Herz. Kein Perikarderguss.
Regelrechte Darstellung der großen intrathorakalen Gefäße.
Keine thorakale Lymphadenopathie.
Unauffällige Darstellung der miterfassten Oberbauchorgane."""
    },
    "CTBTAVI": {
        "title": "CT TAVI Befund ohne Messung",
        "text": """Kalzium-Scoring:
Nachweis von geringen/moderaten/hochgradigen Koronarkarzifikationen mit einem Agatston-Score von xxx,xx (Volumen xxx,xx mm³). Vitientypische Aortenklappentaschenverkalkungen mit einem modifizierten Agatston-Score von xxx,xx (Volumen xxx,xx mm³).

Herz und Gefäße:
Biatrial betonte Kardiomegalie ohne Zeichen der kardialen Dekompensation. Kein Perikarderguss. Vitientypische Aortenklappentaschenkalzifikationen. Koronarsklerose. Moderate kalzifizierte Plaques des Aortenbogens sowie der supraaortalen Gefäßabgänge. Abgangsnahe kalzifizierte Plaques des Truncus coeliacus, der A. mesenterica superior und der Nierenarterien beidseits. Moderate bis ausgeprägte, kalzifizierende Vasosklerose der infrarenalen Aorta abdominalis. Moderate kalzifizierende Vasosklerose der A. iliaca communis beidseits sowie der A. iliaca interna beidseits und der A. femoralis communis beidseits. Elongation der Beckengefäße.

Thorax:
Frei durchgängiges Tracheobronchialsystem. Regelrechte Belüftung beider Lungenflügel. Keine pneumonischen Infiltrate. Kein Pleuraerguss. Kein Pneumothorax. Keine malignomsuspekten intrapulmonalen Rundherde.
Keine pathologisch vergrößerten Lymphknoten intrathorakal oder beidseits axillär.

Abdomen:
Soweit in der arteriellen Kontrastmittelphase beurteilbar weitgehend unauffällige Darstellung der parenchymatösen Oberbauchorgane. Keine freie Luft oder Flüssigkeit. Unauffällige Darstellung der Organe im kleinen Becken.

Skelett:
Gering ausgeprägte, degenerative Wirbelsäulenveränderungen. Keine frische Fraktur. Keine malignomsuspekten ossären Läsionen.

Beurteilung:
Vitientypische Aortenklappenverkalkungen. Freier, transfemoraler, arterieller Zugangsweg vor TAVI."""
    },
    "ct-hals-thorax-abdomen": {
        "title": "CT Hals, Thorax, Abdomen",
        "text": """Hals:
Falls Metall angegeben: Partiell eingeschränkte Beurteilbarkeit bei Aufhärtungsartefakten durch Zahnersatzmaterial.


Regelrechte, symmetrische Darstellung der Halsweichteile ohne Nachweis einer umschriebenen Raumforderung. Keine zervikale Lymphadenopathie.
Normal große Schilddrüse. Regelrechte Kontrastierung der Halsgefäße.
Freie Belüftung der partiell miterfassten Nasennebenhöhlen.

Thorax:
Beidseits regelrecht belüftete Lungenflügel, keine relevanten Belüftungsstörungen. Keine pneumonischen Infiltrate. Kein Pleuraerguss. Kein Pneumothorax.
Keine malignomsuspekten intrapulmonalen Rundherde.
Normgroßes Herz. Kein Perikarderguss.
Regelrechte Darstellung der großen intrathorakalen Gefäße.
Keine thorakale Lymphadenopathie.

Abdomen:
Regelrechte Darstellung der Leber ohne Nachweis fokaler Parenchymläsionen. Regelrechte Kontrastierung der venösen und portalvenösen Gefäße. Arterieller Normalversorgungstyp. Keine intra- oder extrahepatische Cholestase. Unauffällige Gallenblase.
Regelrechte Darstellung der Milz, des Pancreas sowie der Nebennieren.
Regelrechte Darstellung der Nieren, kein Harnstau. Harnblase unauffällig.
Regelrechte Kontrastierung der Darmwände von Dünn- und Dickdarm. Keine Passagestörung.
Regelrechte Darstellung der Organe im kleinen Becken.
Keine freie intraabdominale Flüssigkeit. Keine freie Luft. Keine abdominelle Lymphadenopathie.
Soweit in der aktuellen Phase abgrenzbar regelrechte Kontrastierung der abgebildeten Gefäßabschnitte.

Skelett:
Altersentsprechend unauffällige Darstellung des Achsenskeletts. Keine malignomsuspekten ossären Läsionen. Keine Frakturen."""
    },
    "ct-felsenbein": {
        "title": "CT Felsenbein",
        "text": """Regelrecht pneumatisierte Felsenbeine beidseits.Unauffällige Anlage und Darstellung der Schnecke sowie der Gehörknöchelchen beidseits. Normal pneumatisiertes Cavum tympani mit allseits glatten Konturen und unauffällig abgrenzbaren Gehörknöchelchen. Frei durchgängige, glatt begrenzte äußere Gehörgänge beidseits. 
Gute knöcherne Deckung der Bogengänge. Keine Bogengangdehiszenz. 
Kein Nachweis eines raumfordernden Prozesses. Regelhafte Pneumatisation der Mastoidzellen. Unauffällige mitabgebildete Nasennebenhöhlen. 
 """
    }
}

def update_templates_for_all_users(db):
    """Update templates for all users with the fixed encoding"""
    
    # Counter for statistics
    stats = {
        'updated_default': 0,
        'updated_overrides': 0,
        'updated_custom': 0,
        'total_users': 0
    }
    
    try:
        # Update default templates first
        for template_id, template_data in UPDATED_TEMPLATES.items():
            # Update default template (user_id=1)
            default_template = db.query(UserTemplate).filter(
                UserTemplate.template_id == template_id,
                UserTemplate.user_id == 1,
                UserTemplate.is_default_override == False
            ).first()
            
            if default_template:
                logger.info(f"Updating default template: {template_id}")
                default_template.title = template_data["title"]
                default_template.text = template_data["text"]
                stats['updated_default'] += 1
        
        # Get all users
        users = db.query(User).all()
        stats['total_users'] = len(users)
        
        # Update templates for each user
        for user in users:
            if user.id == 1:  # Skip default user (already updated)
                continue
                
            logger.info(f"Processing templates for user {user.id} ({user.username})")
            
            # Update overrides for standard templates
            for template_id, template_data in UPDATED_TEMPLATES.items():
                # Check if user has an override for this template
                override = db.query(UserTemplate).filter(
                    UserTemplate.user_id == user.id,
                    UserTemplate.default_template_id == template_id,
                    UserTemplate.is_default_override == True
                ).first()
                
                if override:
                    # Update the override with fixed encoding
                    logger.info(f"  Updating override for template {template_id}")
                    override.title = template_data["title"]
                    override.text = template_data["text"]
                    stats['updated_overrides'] += 1
            
            # Fix encoding for custom templates
            custom_templates = db.query(UserTemplate).filter(
                UserTemplate.user_id == user.id,
                UserTemplate.is_default_override == False
            ).all()
            
            for template in custom_templates:
                original_text = template.text
                original_title = template.title
                
                fixed_text = fix_encoding(template.text)
                fixed_title = fix_encoding(template.title)
                
                if fixed_text != original_text or fixed_title != original_title:
                    logger.info(f"  Fixing encoding for custom template {template.template_id}")
                    template.text = fixed_text
                    template.title = fixed_title
                    stats['updated_custom'] += 1
        
        # Commit all changes
        db.commit()
        
        return stats
        
    except Exception as e:
        db.rollback()
        logger.error(f"Error updating templates: {e}")
        raise

def main():
    """Run the template encoding fix migration"""
    try:
        logger.info("Starting template encoding fix migration...")
        print("🔄 Starting template encoding fix migration...")
        
        # Create database session
        db = SessionLocal()
        
        try:
            # Run the template update
            stats = update_templates_for_all_users(db)
            
            logger.info("✅ Template encoding fix migration completed successfully!")
            print("✅ All templates have been updated with fixed encoding!")
            print("\n📊 Migration Statistics:")
            print(f"   - Default templates updated: {stats['updated_default']}")
            print(f"   - User overrides updated: {stats['updated_overrides']}")
            print(f"   - Custom templates fixed: {stats['updated_custom']}")
            print(f"   - Total users processed: {stats['total_users']}")
            print("\n✨ Changes made:")
            print("   - Fixed UTF-8 encoding issues (ä, ö, ü, ß)")
            print("   - Updated all user templates with corrected text")
            print("   - Preserved template structure and formatting")
            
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