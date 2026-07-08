import os
import django

# Set Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital.settings')
django.setup()

# pyrefly: ignore [missing-import]
from django.contrib.auth import get_user_model

def create_admin():
    User = get_user_model()
    
    # Retrieve administrative values from environment variables or use default credentials
    username = os.environ.get('ADMIN_USERNAME', 'admin')
    email = os.environ.get('ADMIN_EMAIL', 'admin@carepulse.com')
    password = os.environ.get('ADMIN_PASSWORD', 'admin123')
    
    if not User.objects.filter(username=username).exists():
        print(f"Superuser '{username}' not found. Initializing automatic creation...")
        User.objects.create_superuser(username=username, email=email, password=password)
        print(f"Superuser '{username}' successfully created!")
    else:
        print(f"Superuser '{username}' already exists. Skipping database seeding.")

if __name__ == '__main__':
    create_admin()
