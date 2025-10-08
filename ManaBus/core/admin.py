from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model
from .models import Stop, Route, RouteStop, Bus, BusLocation, Service, Booking, Ticket

# ✅ Always get the actual custom user model
User = get_user_model()


# -------------------
# Custom User Admin
# -------------------
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')

    fieldsets = (
        (None, {'fields': ('username', 'email', 'password', 'role')}),
        ('Permissions', {
            'fields': ('is_staff', 'is_active', 'is_superuser', 'groups', 'user_permissions')
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'username', 'email', 'role',
                'password1', 'password2',
                'is_staff', 'is_active'
            )}
        ),
    )

    search_fields = ('username', 'email')
    ordering = ('username',)


admin.site.register(User, CustomUserAdmin)


# -------------------
# Stops
# -------------------
@admin.register(Stop)
class StopAdmin(admin.ModelAdmin):
    list_display = ("name", "lat", "lng")
    search_fields = ("name",)


# -------------------
# Routes + Stops Inline
# -------------------
class RouteStopInline(admin.TabularInline):
    model = RouteStop
    extra = 1
    autocomplete_fields = ("stop",)


@admin.register(Route)
class RouteAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    inlines = [RouteStopInline]


# -------------------
# Bus + Location Inline
# -------------------
class BusLocationInline(admin.TabularInline):
    model = BusLocation
    extra = 0
    readonly_fields = ("lat", "lng", "timestamp")


@admin.register(Bus)
class BusAdmin(admin.ModelAdmin):
    list_display = ("number", "route", "status", "capacity", "seats_available")
    list_filter = ("status", "route")
    search_fields = ("number",)
    inlines = [BusLocationInline]


# -------------------
# Service
# -------------------
@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("bus", "route", "departure_datetime", "arrival_datetime", "seats_total")
    list_filter = ("route", "departure_datetime")
    search_fields = ("bus__number", "route__name")


# -------------------
# Booking + Tickets Inline
# -------------------
class TicketInline(admin.TabularInline):
    model = Ticket
    extra = 0


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ("id", "passenger", "bus", "journey_date", "status", "created_at")
    list_filter = ("status", "journey_date")
    search_fields = ("passenger__username", "bus__number")
    inlines = [TicketInline]


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("seat_number", "booking", "issued_at")
    search_fields = ("seat_number", "booking__id")
