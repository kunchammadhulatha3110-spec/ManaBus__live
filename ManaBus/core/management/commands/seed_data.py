from django.core.management.base import BaseCommand
from core.models import Stop, Route, RouteStop, Bus, BusLocation
import random

class Command(BaseCommand):
    help = "Seed demo data for Hyderabad bus app"

    def handle(self, *args, **kwargs):
        # Clear old data
        Stop.objects.all().delete()
        Route.objects.all().delete()
        Bus.objects.all().delete()
        BusLocation.objects.all().delete()

        # Stops (dummy Hyderabad locations)
        stops = [
            ("Miyapur", 17.4933, 78.3996),
            ("JNTU", 17.4932, 78.3919),
            ("KPHB", 17.4848, 78.3925),
            ("Ameerpet", 17.4375, 78.4483),
            ("LB Nagar", 17.3560, 78.5280),
        ]
        stop_objs = [Stop.objects.create(name=n, lat=lat, lng=lng) for n, lat, lng in stops]

        # Route
        route = Route.objects.create(name="Miyapur → LB Nagar")
        for i, stop in enumerate(stop_objs):
            RouteStop.objects.create(route=route, stop=stop, order=i)

        # Bus
        bus = Bus.objects.create(number="101", route=route, capacity=40, seats_available=40)

        # Dummy moving locations
        path = [
            (17.4933, 78.3996),
            (17.4848, 78.3925),
            (17.4375, 78.4483),
            (17.3560, 78.5280),
        ]
        for lat, lng in path:
            BusLocation.objects.create(bus=bus, lat=lat, lng=lng)

        self.stdout.write(self.style.SUCCESS("✅ Demo data seeded!"))
