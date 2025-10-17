from app.core.database import SessionLocal
from app.models.template_model import UserTemplate
from app.models.user_model import User
import json

db = SessionLocal()

# Get cyueksel user
user = db.query(User).filter(User.email == 'cyueksel').first()
if user:
    print(f'User cyueksel found with ID: {user.id}')
    
    # Get all templates for cyueksel
    templates = db.query(UserTemplate).filter(UserTemplate.user_id == user.id).all()
    print(f'\nFound {len(templates)} templates for cyueksel:')
    
    for template in templates:
        print(f'\n- Template ID: {template.template_id}')
        print(f'  Title: {template.title}')
        print(f'  Is Default Override: {template.is_default_override}')
        print(f'  Default Template ID: {template.default_template_id}')
        print(f'  Text length: {len(template.text)} chars')
else:
    print('User cyueksel not found')

# Count other users
other_users = db.query(User).filter(User.email != 'cyueksel').count()
print(f'\nTotal other users: {other_users}')

# List all users
all_users = db.query(User).all()
print(f'\nAll users:')
for u in all_users:
    template_count = db.query(UserTemplate).filter(UserTemplate.user_id == u.id).count()
    print(f'  - {u.email} (ID: {u.id}): {template_count} templates')

db.close()