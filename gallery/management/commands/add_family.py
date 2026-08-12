"""
Quick helper to create the 4 family accounts.
Run:  python manage.py add_family
It will interactively ask you for each person's username/password.
"""
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
import getpass


class Command(BaseCommand):
    help = "Create family member accounts interactively"

    def handle(self, *args, **options):
        self.stdout.write("Let's create accounts for your family.")
        self.stdout.write("Suggested usernames: mom, dad, brother, me\n")
        while True:
            username = input("Username (blank to stop): ").strip()
            if not username:
                break
            if User.objects.filter(username=username).exists():
                self.stdout.write(self.style.WARNING(f"'{username}' already exists, skipping."))
                continue
            first_name = input("Display name (e.g. Mom): ").strip()
            password = getpass.getpass("Password: ")
            User.objects.create_user(username=username, password=password, first_name=first_name)
            self.stdout.write(self.style.SUCCESS(f"Created account for {first_name or username}\n"))
        self.stdout.write(self.style.SUCCESS("Done! Everyone can now log in at /login/"))
