"""
DiabetCare Database Migration Script
Run this to create all necessary migrations for DiabetCare
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'nutrition_backend.settings')
sys.path.append('/path/to/backend')
django.setup()

from django.core.management import execute_from_command_line

def create_migrations():
    """Create all necessary migrations for DiabetCare"""
    
    print("🩺 Creating DiabetCare Database Migrations...")
    print("=" * 50)
    
    # Create initial migration
    print("📊 Creating initial migration...")
    execute_from_command_line(['manage.py', 'makemigrations'])
    
    # Create analyzer app migrations
    print("🔍 Creating analyzer migrations...")
    execute_from_command_line(['manage.py', 'makemigrations', 'analyzer'])
    
    # Apply migrations
    print("⚡ Applying migrations...")
    execute_from_command_line(['manage.py', 'migrate'])
    
    print("✅ DiabetCare database ready!")
    print("=" * 50)
    print()
    print("Next steps:")
    print("1. Create superuser: python manage.py createsuperuser")
    print("2. Start server: python manage.py runserver")
    print("3. Access admin: http://localhost:8000/admin/")
    print()

if __name__ == "__main__":
    create_migrations()