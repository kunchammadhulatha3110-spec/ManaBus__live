from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView
from django.contrib.auth import views as auth_views

urlpatterns = [
    # 🌐 Home & Dashboard
    path('', views.home, name="home"),
    path('dashboard/', views.dashboard, name='dashboard'),

    # 🔑 Login (role-specific)
    path(
        'login/passenger/',
        auth_views.LoginView.as_view(
            template_name='core/login.html',
            extra_context={'role': 'passenger'}
        ),
        name='login_passenger'
    ),
    path(
        'login/conductor/',
        auth_views.LoginView.as_view(
            template_name='core/login.html',
            extra_context={'role': 'conductor'}
        ),
        name='login_conductor'
    ),

    # 📝 Signup (role-specific)
    path('signup/passenger/', views.signup, {'role': 'passenger'}, name='signup_passenger'),
    path('signup/conductor/', views.signup, {'role': 'conductor'}, name='signup_conductor'),

    # 🚪 Logout
    path("logout/", LogoutView.as_view(next_page="home"), name="logout"),

    # 📊 Dashboards
    path('passenger/', views.passenger_dashboard, name='passenger_dashboard'),
    path('conductor/', views.conductor_dashboard, name='conductor_dashboard'),

    # 🚌 Bus search & detail
    path("find-buses/", views.find_buses, name="find_buses"),
    path("bus/<int:bus_id>/", views.bus_detail, name="bus_detail"),

    # 🎟 Bookings
    path("my-bookings/", views.my_bookings, name="my_bookings"),
    path("book/<int:bus_id>/", views.book_bus, name="book_bus"),
    path("cancel-booking/<int:booking_id>/", views.cancel_booking, name="cancel_booking"),

    # 👤 Profile
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),

    # 🔍 Autocomplete for stops
    path("stops-autocomplete/", views.stop_autocomplete, name="stop_autocomplete"),

    # 🚏 Conductor controls
    path("conductor/control/<int:bus_id>/", views.control_bus, name="control_bus"),
    path("conductor/release/", views.release_control, name="release_control"),

    # 🌍 API endpoints for live location
    path("api/conductor/update-location/", views.api_update_location, name="api_update_location"),
    path("api/bus/<int:bus_id>/location/", views.api_bus_location, name="api_bus_location"),
]
