from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from events.models import Category, Event, Registration

User = get_user_model()


class Command(BaseCommand):
    help = "Create sample categories, users, events and registrations"

    def handle(self, *args, **options):
        # Categories
        cats = {}
        for name, slug in [
            ("Web Development", "webdev"),
            ("Data Science", "datascience"),
            ("Mobile", "mobile"),
        ]:
            cats[slug], _ = Category.objects.get_or_create(name=name, defaults={"slug": slug})

        # Users (organizers + attendees)
        def make_user(email, first):
            user, created = User.objects.get_or_create(
                email=email, defaults={"first_name": first}
            )
            if created:
                user.set_password("Test1234!")
                user.save()
            return user

        org1 = make_user("organizer1@eventhub.com", "Olivia")
        org2 = make_user("organizer2@eventhub.com", "Oscar")
        attendees = [
            make_user(f"attendee{i}@eventhub.com", f"Attendee{i}") for i in range(1, 6)
        ]

        now = timezone.now()
        events_data = [
            # title, organizer, category, price, capacity, active, days ahead
            ("Django Masterclass", org1, "webdev", "99.00", 3, True, 10),
            ("React Workshop", org1, "webdev", "40.00", 2, True, 15),
            ("Intro to Data Science", org2, "datascience", "49.99", 100, True, 20),
            ("Machine Learning Summit", org2, "datascience", "120.00", 50, True, 30),
            ("Flutter Mobile Bootcamp", org1, "mobile", "75.00", 2, True, 25),
            ("Old Retro Conference", org2, "mobile", "30.00", 80, False, -60),
        ]
        events = {}
        for title, org, slug, price, cap, active, days in events_data:
            events[title], _ = Event.objects.get_or_create(
                title=title,
                defaults={
                    "description": f"{title} - sample event.",
                    "organizer": org,
                    "category": cats[slug],
                    "location": "Bangkok",
                    "start_date": now + timedelta(days=days),
                    "price": Decimal(price),
                    "max_capacity": cap,
                    "is_active": active,
                },
            )

        # Registrations (some events go over capacity on purpose)
        plan = {
            "Django Masterclass": 2,
            "React Workshop": 3,            # over capacity (2)
            "Intro to Data Science": 4,
            "Flutter Mobile Bootcamp": 3,   # over capacity (2)
        }
        for title, count in plan.items():
            for user in attendees[:count]:
                Registration.objects.get_or_create(event=events[title], attendee=user)

        self.stdout.write(self.style.SUCCESS("Sample data created."))
