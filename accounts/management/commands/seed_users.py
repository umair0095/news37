from datetime import date
from typing import Any

from django.core.management.base import BaseCommand

from accounts.models import User

TEST_PASSWORD = "News37-Test-Pass!"

TEST_USERS = [
    ("testuser1", "testuser1@example.com", date(1995, 3, 14)),
    ("testuser2", "testuser2@example.com", date(1998, 7, 2)),
    ("testuser3", "testuser3@example.com", date(2001, 11, 23)),
    ("testuser4", "testuser4@example.com", date(1989, 1, 30)),
    ("testuser5", "testuser5@example.com", date(2004, 6, 9)),
]


class Command(BaseCommand):
    help = "Create (or reset) the five test accounts. Safe to run more than once."

    def handle(self, *args: Any, **options: Any) -> None:
        for username, email, date_of_birth in TEST_USERS:
            user, created = User.objects.update_or_create(
                username=username,
                defaults={"email": email, "date_of_birth": date_of_birth},
            )
            user.set_password(TEST_PASSWORD)
            user.save()
            action = "Created" if created else "Reset"
            self.stdout.write(f"{action} {username}")
        self.stdout.write(self.style.SUCCESS(f"{len(TEST_USERS)} test users ready."))
