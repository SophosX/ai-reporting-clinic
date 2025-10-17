#!/usr/bin/env python3
"""
Migration script to:
1. Update default templates with new formatting
2. Add cyueksel's custom templates as default templates
3. Distribute all templates to existing users
"""

from app.core.database import SessionLocal
from app.models.template_model import UserTemplate
from app.models.user_model import User
from app.data.templates import radiologyTemplates, import_default_templates
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def migrate_templates():
    db = SessionLocal()
    
    try:
        logger.info("Starting template migration...")
        
        # Step 1: Import/update default templates (now includes cyueksel's templates)
        logger.info("Importing updated default templates...")
        import_default_templates(db)
        
        # Step 2: Get all users except the default user (user_id=1)
        users = db.query(User).filter(User.id != 1).all()
        logger.info(f"Found {len(users)} users to update")
        
        # Step 3: For each user, check if they have the new templates
        new_template_ids = ["ct-hals-thorax-abdomen", "ct-felsenbein"]
        
        for user in users:
            logger.info(f"Processing user: {user.email} (ID: {user.id})")
            
            # Check if user already has these templates
            for template_id in new_template_ids:
                # Check with the user-specific template_id format
                user_template_id = f"user-{user.id}-{template_id}"
                existing = db.query(UserTemplate).filter(
                    UserTemplate.user_id == user.id,
                    UserTemplate.template_id == user_template_id
                ).first()
                
                if not existing:
                    # Get the default template
                    default_template = db.query(UserTemplate).filter(
                        UserTemplate.user_id == 1,
                        UserTemplate.template_id == template_id,
                        UserTemplate.is_default_override == False
                    ).first()
                    
                    if default_template:
                        # Create a copy for this user
                        logger.info(f"  Adding template {template_id} to user {user.email}")
                        new_template = UserTemplate(
                            user_id=user.id,
                            title=default_template.title,
                            template_id=user_template_id,
                            text=default_template.text,
                            is_default_override=False
                        )
                        db.add(new_template)
                    else:
                        logger.warning(f"  Default template {template_id} not found")
                else:
                    logger.info(f"  User already has template {template_id}")
        
        # Step 4: Update existing default template overrides with new formatting
        logger.info("Updating existing template overrides with new formatting...")
        
        # Templates that were updated
        updated_templates = ["CTBABDOMEN", "CTBASBEST", "CTBHALS"]
        
        for template_id in updated_templates:
            # Get the updated default template
            default_template = db.query(UserTemplate).filter(
                UserTemplate.user_id == 1,
                UserTemplate.template_id == template_id,
                UserTemplate.is_default_override == False
            ).first()
            
            if default_template:
                # Find all user overrides for this template that are NOT deleted
                overrides = db.query(UserTemplate).filter(
                    UserTemplate.default_template_id == template_id,
                    UserTemplate.is_default_override == True,
                    UserTemplate.title != "[DELETED]"
                ).all()
                
                for override in overrides:
                    logger.info(f"  Updating override for template {template_id} (user: {override.user_id})")
                    override.text = default_template.text
        
        # Commit all changes
        db.commit()
        logger.info("Migration completed successfully!")
        
        # Print summary
        print("\n=== Migration Summary ===")
        print("1. Updated default templates with new formatting")
        print("2. Added 2 new templates from cyueksel:")
        print("   - CT Hals, Thorax, Abdomen")
        print("   - CT Felsenbein")
        print("3. Distributed new templates to all existing users")
        print("4. Updated existing template overrides with new formatting")
        print("\nNew users will automatically get all 17 templates when they register.")
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    migrate_templates()