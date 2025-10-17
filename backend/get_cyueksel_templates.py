from app.core.database import SessionLocal
from app.models.template_model import UserTemplate
from app.models.user_model import User
import json

db = SessionLocal()

# Get cyueksel user by email
user = db.query(User).filter(User.email == 'cyueksel@ukaachen.de').first()
if user:
    print(f'User cyueksel@ukaachen.de found with ID: {user.id}')
    
    # Get all templates for cyueksel
    templates = db.query(UserTemplate).filter(UserTemplate.user_id == user.id).all()
    print(f'\nFound {len(templates)} templates for cyueksel@ukaachen.de:')
    
    # Save templates to JSON for migration
    templates_data = []
    for template in templates:
        template_data = {
            'template_id': template.template_id,
            'title': template.title,
            'text': template.text,
            'is_default_override': template.is_default_override,
            'default_template_id': template.default_template_id
        }
        templates_data.append(template_data)
        
        print(f'\n- Template ID: {template.template_id}')
        print(f'  Title: {template.title}')
        print(f'  Is Default Override: {template.is_default_override}')
        print(f'  Default Template ID: {template.default_template_id}')
        print(f'  Text preview: {template.text[:200]}...' if len(template.text) > 200 else f'  Text: {template.text}')
    
    # Save to JSON file
    with open('cyueksel_templates.json', 'w', encoding='utf-8') as f:
        json.dump(templates_data, f, ensure_ascii=False, indent=2)
    
    print(f'\nTemplates saved to cyueksel_templates.json')
else:
    print('User cyueksel@ukaachen.de not found')

db.close()