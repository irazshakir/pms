#!/usr/bin/env python3
"""
Bootstrap Admin group and create the first admin user.

Usage (from project root):
    python scripts/create_admin.py
"""
import os
import sys

import django

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group


def main():
    User = get_user_model()
    admin_group, _ = Group.objects.get_or_create(name="Admin")
    Group.objects.get_or_create(name="Student")

    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip()
    password = input("Admin password: ").strip()

    if User.objects.filter(username=username).exists():
        user = User.objects.get(username=username)
        print(f"User '{username}' already exists. Adding to Admin group.")
    else:
        user = User.objects.create_user(username=username, email=email, password=password)
        print(f"Created admin user '{username}'.")

    user.groups.add(admin_group)
    user.is_staff = True
    user.save()
    print("Done.")


if __name__ == "__main__":
    main()
