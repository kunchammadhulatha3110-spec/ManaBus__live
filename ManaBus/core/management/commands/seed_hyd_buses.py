import pdfplumber
from django.core.management.base import BaseCommand
from core.models import Stop, Route, RouteStop, Bus
import random

class Command(BaseCommand):
    help = "Seed Hyderabad bus routes from PDF"

    def handle(self, *args, **kwargs):
        pdf_path = pdf_path = r"C:\Users\rishi\OneDrive\Desktop\Manabus django\ManaBus\hyderabad-bus-routes-metro.pdf"
  # keep this inside ManaBus folder

        self.stdout.write("📖 Reading PDF...")
        with pdfplumber.open(pdf_path) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() + "\n"

        # cleanup
        lines = [line.strip() for line in text.split("\n") if line.strip()]

        # Example expected format:
        # "127K  Miyapur → Ameerpet → Koti"
        created_routes = 0

        for line in lines:
            if "→" in line and any(char.isdigit() for char in line):
                try:
                    parts = line.split()
                    bus_number = parts[0]  # first part = bus number
                    route_stops = " ".join(parts[1:]).split("→")

                    # Create Route
                    route = Route.objects.create(name=f"Route {bus_number}")

                    # Create Stops + RouteStop (ordered stops)
                    stop_objs = []
                    for order, stop_name in enumerate(route_stops, start=1):
                        stop, _ = Stop.objects.get_or_create(name=stop_name.strip())
                        RouteStop.objects.create(route=route, stop=stop, order=order)
                        stop_objs.append(stop)

                    # Create Bus
                    bus = Bus.objects.create(
                        number=bus_number,
                        route=route,
                        capacity=random.choice([40, 50, 60]),
                        seats_available=random.choice([20, 30, 40]),
                        current_lat=17.385044 + random.uniform(-0.05, 0.05),  # Hyderabad dummy coords
                        current_lng=78.486671 + random.uniform(-0.05, 0.05),
                    )

                    created_routes += 1
                    self.stdout.write(f"✅ Added Bus {bus_number} with {len(stop_objs)} stops")

                except Exception as e:
                    self.stdout.write(self.style.ERROR(f"Skipping line: {line} → {e}"))

        self.stdout.write(self.style.SUCCESS(f"🎉 Done! Seeded {created_routes} Hyderabad bus routes"))
