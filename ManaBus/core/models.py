from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings


# -------------------
# Custom User
# -------------------
class User(AbstractUser):
    ROLE_CHOICES = (
        ('passenger', 'Passenger'),
        ('conductor', 'Conductor'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='passenger')

    def __str__(self):
        return f"{self.username} ({self.role})"


# -------------------
# Stops & Routes
# -------------------
class Stop(models.Model):
    name = models.CharField(max_length=120)
    lat = models.FloatField()
    lng = models.FloatField()

    def __str__(self):
        return self.name


class Route(models.Model):
    name = models.CharField(max_length=150)
    stops = models.ManyToManyField(Stop, through='RouteStop', related_name='routes')

    def __str__(self):
        return self.name


class RouteStop(models.Model):
    route = models.ForeignKey(Route, on_delete=models.CASCADE)
    stop = models.ForeignKey(Stop, on_delete=models.CASCADE)
    order = models.PositiveIntegerField()  # position in the route

    class Meta:
        unique_together = ('route', 'order')
        ordering = ['order']

    def __str__(self):
        return f"{self.route.name} - {self.order} - {self.stop.name}"


# -------------------
# Buses & Locations
# -------------------
class Bus(models.Model):
    number = models.CharField(max_length=20)
    route = models.ForeignKey(Route, on_delete=models.CASCADE, null=True, blank=True)
    current_lat = models.FloatField(null=True, blank=True)
    current_lng = models.FloatField(null=True, blank=True)
    status = models.CharField(max_length=50, default="On Time")
    capacity = models.IntegerField(default=40)
    seats_available = models.IntegerField(default=40)

    def book_seat(self):
        if self.seats_available > 0:
            self.seats_available -= 1
            self.save()
            return True
        return False

    def __str__(self):
        return self.number


class BusLocation(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE, related_name='locations')
    lat = models.FloatField()
    lng = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']


# -------------------
# Services (scheduled runs of a bus)
# -------------------
class Service(models.Model):
    bus = models.ForeignKey(Bus, on_delete=models.SET_NULL, null=True, blank=True)
    route = models.ForeignKey(Route, on_delete=models.CASCADE, related_name="services")
    departure_datetime = models.DateTimeField()
    arrival_datetime = models.DateTimeField(null=True, blank=True)
    seats_total = models.IntegerField(default=40)

    def __str__(self):
        return f"{self.route.name} @ {self.departure_datetime}"


# -------------------
# Bookings & Tickets
# -------------------
class Booking(models.Model):
    passenger = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    bus = models.ForeignKey(Bus, on_delete=models.CASCADE)
    journey_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=30, default='Active')

    def __str__(self):
        return f"Booking {self.id} - {self.passenger}"


class Ticket(models.Model):
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name="tickets")
    seat_number = models.CharField(max_length=10)
    issued_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Ticket {self.seat_number} - Booking {self.booking.id}"
