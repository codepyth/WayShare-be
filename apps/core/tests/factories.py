# Small helpers that build valid rows for tests. Keyword arguments only, like the managers.
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.utils import timezone

from apps.rides.constants import BootSize
from apps.rides.models import Booking, City, PickupPoint, Trip, Vehicle


def make_user(*, email, name="Test User", **extra):
    return get_user_model().objects.create_user(
        email=email, name=name, password="a-long-test-password", **extra,
    )


def make_booking(*, driver, passenger, **extra):
    """A seat booking on a valid London → Manchester trip (199 miles, 3 seats, £14 a seat)."""
    london = City.objects.create(name="London", slug="london")
    manchester = City.objects.create(name="Manchester", slug="manchester")
    vehicle = Vehicle.objects.create(
        owner=driver, make="Ford", model="Focus", colour="Blue",
        registration="LM19XKR", boot_size=BootSize.MEDIUM,
    )
    trip = Trip.objects.create(
        driver=driver, vehicle=vehicle,
        origin_city=london, origin_point=PickupPoint.objects.create(city=london, name="Euston"),
        destination_city=manchester,
        destination_point=PickupPoint.objects.create(city=manchester, name="Piccadilly"),
        departs_at=timezone.now() + timedelta(days=3),
        distance_miles=199, seats_total=3, fare_pence=1400,
    )
    fields = {"seats": 1, "amount_pence": 1400, **extra}
    return Booking.objects.create(trip=trip, user=passenger, **fields)
