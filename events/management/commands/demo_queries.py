from django.core.management.base import BaseCommand
from django.db import connection
from django.test.utils import CaptureQueriesContext

from events.models import Event


class Command(BaseCommand):
    help = "Demonstrate N+1 fix and the Q / F expression queries"

    def handle(self, *args, **options):
        # ---------- 1. N+1 problem (BEFORE) ----------
        self.stdout.write(self.style.WARNING("\n=== 1A. BEFORE optimization (N+1) ==="))
        with CaptureQueriesContext(connection) as before:
            for e in Event.objects.filter(is_active=True):
                _ = e.category.name
                _ = e.organizer.email
                _ = [a.email for a in e.attendees.all()]
        self.stdout.write(f"SQL queries executed: {len(before)}")

        # ---------- 1. N+1 fixed (AFTER) ----------
        self.stdout.write(self.style.SUCCESS("\n=== 1B. AFTER optimization (select_related + prefetch_related) ==="))
        with CaptureQueriesContext(connection) as after:
            for e in Event.objects.active_with_details():
                _ = e.category.name
                _ = e.organizer.email
                _ = [a.email for a in e.attendees.all()]
        self.stdout.write(f"SQL queries executed: {len(after)}")
        self.stdout.write(f"Queries saved: {len(before) - len(after)}")

        # ---------- 2. Q objects ----------
        self.stdout.write(self.style.SUCCESS("\n=== 2. Q object: price < 50 OR category slug = 'webdev' ==="))
        for e in Event.objects.cheap_or_webdev().select_related("category"):
            self.stdout.write(f"- {e.title} | ${e.price} | {e.category.slug}")

        # ---------- 3. F expression ----------
        self.stdout.write(self.style.SUCCESS("\n=== 3. F expression: registered attendees > max_capacity ==="))
        for e in Event.objects.over_capacity():
            self.stdout.write(f"- {e.title} | registered={e.registered_count} | max_capacity={e.max_capacity}")

        # ---------- SQL of the Q query ----------
        self.stdout.write(self.style.SUCCESS("\n=== SQL generated for the Q query ==="))
        self.stdout.write(str(Event.objects.cheap_or_webdev().query))
