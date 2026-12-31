from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import User
from camps.models import Camp


class Command(BaseCommand):
    help = "Add clearly labelled demo camps for local testing."

    def handle(self, *args, **options):
        organiser, created = User.objects.get_or_create(
            email="sample@example.com", defaults={"full_name": "Sample Organiser", "role": "organiser"}
        )
        if created:
            organiser.set_unusable_password()
            organiser.save()
        for days, city, capacity in [(7, "Mysuru", 20), (14, "Bengaluru", 30), (21, "Hubballi", 1)]:
            Camp.objects.update_or_create(
                title=f"SAMPLE screening camp, {city}",
                defaults={
                    "organiser": organiser, "venue": "Sample venue (not a real camp)", "city": city,
                    "district": city, "date": timezone.localdate() + timedelta(days=days),
                    "start_time": "09:00", "end_time": "13:00", "capacity": capacity, "is_sample": True,
                },
            )
        self.stdout.write("Added 3 sample camps.")