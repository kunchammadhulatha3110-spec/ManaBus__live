from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse, HttpResponseForbidden
from django.views.decorators.http import require_POST

from .forms import CustomUserCreationForm, UserUpdateForm
from .models import Bus, Booking, Stop, BusLocation

# =====================
# DASHBOARD & HOME
# =====================

@login_required
def dashboard(request):
    """Redirect users to their respective dashboards."""
    if request.user.role == 'conductor':
        return redirect('conductor_dashboard')
    return redirect('passenger_dashboard')


def home(request):
    return render(request, "core/home.html")


@login_required
def passenger_dashboard(request):
    """Passenger sees available buses"""
    buses = Bus.objects.select_related("route").all()
    return render(request, "core/passenger_dashboard.html", {"buses": buses})


@login_required
def conductor_dashboard(request):
    """Conductor sees bus list and live map for controlled bus"""
    if request.user.role != "conductor":
        return redirect("passenger_dashboard")

    buses = Bus.objects.all().order_by("number")
    controlled_bus = None
    if request.session.get("controlled_bus_id"):
        controlled_bus = Bus.objects.filter(id=request.session["controlled_bus_id"]).first()

    return render(request, "core/conductor_dashboard.html", {
        "buses": buses,
        "controlled_bus": controlled_bus
    })

# =====================
# AUTH / SIGNUP
# =====================

def signup(request, role):
    if role not in ("passenger", "conductor"):
        return redirect("home")

    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = role
            user.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = CustomUserCreationForm()

    return render(request, "core/signup.html", {"form": form, "role": role})

# =====================
# BUS SEARCH & DETAILS
# =====================

@login_required
def find_buses(request):
    """Search buses by stops"""
    from_stop = request.GET.get("from_stop")
    to_stop = request.GET.get("to_stop")

    buses = []
    if from_stop and to_stop:
        buses = (
            Bus.objects.filter(route__stops__name__icontains=from_stop)
            .filter(route__stops__name__icontains=to_stop)
            .select_related("route")
            .distinct()
        )

    return render(request, "core/find_buses.html", {
        "from_stop": from_stop,
        "to_stop": to_stop,
        "buses": buses,
    })


@login_required
def bus_detail(request, bus_id):
    """Show full bus details + live map"""
    bus = get_object_or_404(Bus.objects.select_related("route"), id=bus_id)
    return render(request, "core/bus_detail.html", {"bus": bus})


@login_required
def book_bus(request, bus_id):
    """Passenger books a bus"""
    if request.method == "POST":
        bus = get_object_or_404(Bus, id=bus_id)
        Booking.objects.create(
            passenger=request.user,
            bus=bus,
            journey_date=timezone.now().date()
        )
        return redirect("my_bookings")
    return redirect("dashboard")


def stop_autocomplete(request):
    """AJAX autocomplete for stops"""
    term = request.GET.get("term", "")
    stops = list(Stop.objects.filter(name__icontains=term).values_list("name", flat=True)[:10])
    return JsonResponse(stops, safe=False)

# =====================
# BOOKINGS
# =====================

@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(passenger=request.user).select_related("bus")
    return render(request, "core/my_bookings.html", {"bookings": bookings})


@login_required
def cancel_booking(request, booking_id):
    booking = get_object_or_404(Booking, id=booking_id, passenger=request.user)
    booking.delete()
    return redirect("my_bookings")

# =====================
# PROFILE
# =====================

@login_required
def profile(request):
    return render(request, "core/profile.html", {"user": request.user})


@login_required
def edit_profile(request):
    if request.method == "POST":
        form = UserUpdateForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated ✅")
            return redirect("profile")
    else:
        form = UserUpdateForm(instance=request.user)
    return render(request, "core/edit_profile.html", {"form": form})

# =====================
# CONDUCTOR FEATURES
# =====================

@login_required
def control_bus(request, bus_id):
    """Conductor starts controlling a bus"""
    if request.user.role != "conductor":
        return HttpResponseForbidden("Only conductors can control buses.")
    bus = get_object_or_404(Bus, id=bus_id)
    request.session["controlled_bus_id"] = bus.id
    return redirect("conductor_dashboard")


@login_required
def release_control(request):
    """Conductor releases the bus"""
    request.session.pop("controlled_bus_id", None)
    return redirect("conductor_dashboard")


@login_required
@require_POST
def api_update_location(request):
    """Conductor posts updated bus location"""
    if request.user.role != "conductor":
        return JsonResponse({"error": "forbidden"}, status=403)

    bus_id = request.POST.get("bus_id") or request.session.get("controlled_bus_id")
    lat = request.POST.get("lat")
    lng = request.POST.get("lng")

    if not bus_id or not lat or not lng:
        return JsonResponse({"error": "bus_id, lat, lng required"}, status=400)

    bus = get_object_or_404(Bus, id=bus_id)
    try:
        lat, lng = float(lat), float(lng)
    except ValueError:
        return JsonResponse({"error": "invalid coordinates"}, status=400)

    # Update live bus data
    bus.current_lat = lat
    bus.current_lng = lng
    bus.save(update_fields=["current_lat", "current_lng"])
    BusLocation.objects.create(bus=bus, lat=lat, lng=lng)

    return JsonResponse({
        "ok": True,
        "bus_id": bus.id,
        "lat": lat,
        "lng": lng,
        "timestamp": timezone.now().isoformat()
    })


def api_bus_location(request, bus_id):
    """Passengers poll latest bus location"""
    bus = get_object_or_404(Bus, id=bus_id)
    return JsonResponse({
        "bus_id": bus.id,
        "lat": bus.current_lat,
        "lng": bus.current_lng,
        "status": bus.status,
    })
