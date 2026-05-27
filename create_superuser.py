import os
import django
from django.contrib.auth import get_user_model

def create_admin():
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'staffhub_project.settings')
    django.setup()

    User = get_user_model()
    
    # Read admin credentials from environment or use secure defaults
    username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'admin')
    email = os.environ.get('DJANGO_SUPERUSER_EMAIL', 'admin@example.com')
    password = os.environ.get('DJANGO_SUPERUSER_PASSWORD', 'admin123')

    if not User.objects.filter(username=username).exists():
        print(f"Creating superuser '{username}'...")
        User.objects.create_superuser(username=username, email=email, password=password)
        print("Superuser created successfully!")
    else:
        print(f"Superuser '{username}' already exists.")

if __name__ == '__main__':
    create_admin()
