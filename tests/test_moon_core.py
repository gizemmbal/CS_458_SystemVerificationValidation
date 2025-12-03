# test_moon_core.py
#
# Test suite for (c) part of the project:
# "You enter your coordinates (or GPS is used) and it shows your distance
# to the Moon’s core, taking the Moon’s changing position into account."
#
# This file is designed for TDD.

import pytest
from datetime import datetime
from src.services.moon_service import MoonService
from src.config import Config


Config.load()

service = MoonService()


def test_basic_valid_case_with_mocked_moon_position(monkeypatch):
    """
    TC_C_01_sub1 – Basic valid case using a mocked Moon position provider.
    A fixed Moon vector should result in a positive and reasonable distance.
    """
    from src.services.moon_service import MoonService

    service = MoonService()

    def fake_provider(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 384000  # test için sabit bir mesafe
        }

    # MoonService içindeki provider'ı patch et
    monkeypatch.setattr(MoonService, "moon_position_provider", fake_provider)

    result = service.get_distance_moon(0.0, 0.0)

    assert result["distance"] > 300000
    assert result["distance"] < 500000


def test_distance_changes_with_time(monkeypatch):
    """
    TC_C_02_sub1 – Same user coordinates but different Moon states should yield
    different distances if the Moon position changes over time.
    """
    from src.services.moon_service import MoonService

    service = MoonService()

    # Fake Moon position providers
    def fake_moon_position_t1(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 300000.0
        }

    def fake_moon_position_t2(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 350000.0
        }

    # Patch provider for time 1
    monkeypatch.setattr(MoonService, "moon_position_provider", fake_moon_position_t1)
    d1 = service.get_distance_moon(40.0, 30.0)

    # Patch provider for time 2
    monkeypatch.setattr(MoonService, "moon_position_provider", fake_moon_position_t2)
    d2 = service.get_distance_moon(40.0, 30.0)

    assert d1["distance"] != d2["distance"]


def test_distance_differs_for_different_locations(monkeypatch):
    """
    TC_C_03_sub1 – With the same Moon position, two Earth locations should
    have different distances to the Moon.
    """
    from src.services.moon_service import MoonService

    service = MoonService()

    # Fake Moon position: fixed 384000 km from Earth
    def fake_moon_position(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 384000.0
        }

    # Patch the provider
    monkeypatch.setattr(MoonService, "moon_position_provider", fake_moon_position)

    # Two different Earth locations
    d1 = service.get_distance_moon(40.0, 30.0)
    d2 = service.get_distance_moon(-30.0, -70.0)

    assert d1["distance"] != d2["distance"]


def test_deterministic_output_for_same_input(monkeypatch):
    """
    TC_C_03_sub2 – The function must be deterministic: same input → same output.
    """
    from src.services.moon_service import MoonService

    service = MoonService()

    # Fake Moon provider: always returns same moon position
    def fake_moon_position(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 384000.0
        }

    # Patch provider
    monkeypatch.setattr(MoonService, "moon_position_provider", fake_moon_position)

    # Same inputs
    d1 = service.get_distance_moon(10.0, 20.0)
    d2 = service.get_distance_moon(10.0, 20.0)
    d3 = service.get_distance_moon(10.0, 20.0)

    assert d1["distance"] == d2["distance"] == d3["distance"]


def test_invalid_latitude_raises_value_error():
    """
    TC_C_04_sub1 – Latitude outside [-90, 90] must raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_distance_moon(120.0, 10.0)


def test_invalid_longitude_raises_value_error():
    """
    TC_C_04_sub2 – Longitude outside [-180, 180] must raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_distance_moon(10.0, 400.0)


def test_non_numeric_input_raises_value_error():
    """
    TC_C_04_sub3 – Non-numeric latitude or longitude must raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_distance_moon("abc", None)


def test_high_precision_coordinates(monkeypatch):
    """
    TC_C_03_sub3 – High precision coordinates should produce similar results
    to rounded coordinates when using a fixed Moon position.
    """
    from src.services.moon_service import MoonService

    service = MoonService()

    # Sabit Ay konumu (fake provider)
    def fake_moon_position(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 384000.0
        }

    # MoonService içindeki provider'ı patch et
    monkeypatch.setattr(MoonService, "moon_position_provider", fake_moon_position)

    d_hp = service.get_distance_moon(39.9250541234, 32.8348145678)
    d_round = service.get_distance_moon(39.93, 32.83)

    assert abs(d_hp["distance"] - d_round["distance"]) < 500  # 500 km tolerans


def test_moon_service_error(monkeypatch):
    """
    TC_C_04_sub4 – If Moon position provider fails, the function must
    return an error message instead of crashing.
    """
    from src.services.moon_service import MoonService

    def failing_provider(self):
        raise Exception("Simulated Moon position error")

    monkeypatch.setattr(MoonService, "moon_position_provider", failing_provider)

    result = service.get_distance_moon(0.0, 0.0)
    assert result['error'] == "Failed to calculate Moon distance."


def test_known_vector_distance_correctness(monkeypatch):
    """
    TC_C_05_sub1 – If Moon position vector is known, the distance computed
    must match the geometric expectation (approximate).
    """
    # Moon is R km away directly "in front of" Earth along lat=0, lon=0
    R = 384000.0   # Earth → Moon distance (km)

    def fake_provider(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": R
        }

    # Patch MoonService provider
    monkeypatch.setattr(MoonService, "moon_position_provider", fake_provider)

    # Earth location at (0,0)
    result = service.get_distance_moon(0.0, 0.0)

    # Expected ~ R - Earth's radius
    EARTH_RADIUS = 6371
    expected = R - EARTH_RADIUS

    assert result["distance"] == pytest.approx(expected, rel=0.05)


def test_distance_is_never_negative(monkeypatch):
    """
    TC_C_05_sub2 – Distance must never be negative for any valid input.
    """
    from src.services.moon_service import MoonService

    service = MoonService()

    def fake_moon_provider(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 384000.0
        }

    monkeypatch.setattr(MoonService, "moon_position_provider", fake_moon_provider)

    samples = [
        (0.0, 0.0),
        (45.0, 10.0),
        (-30.0, -70.0),
        (80.0, 160.0),
    ]

    for lat, lon in samples:
        result = service.get_distance_moon(lat, lon)
        assert "distance" in result
        assert result["distance"] >= 0


def test_small_location_change_results_in_small_distance_change(monkeypatch):
    """
    TC_C_03_sub4 – Very close Earth positions should not produce extreme
    changes in Moon distance.
    """
    from src.services.moon_service import MoonService

    service = MoonService()

    def fake_provider(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 384000.0
        }

    monkeypatch.setattr(MoonService, "moon_position_provider", fake_provider)

    d1 = service.get_distance_moon(39.93, 32.85)
    d2 = service.get_distance_moon(39.9301, 32.8501)

    assert abs(d1["distance"] - d2["distance"]) < 1000


def test_extreme_earth_points_produce_different_distances(monkeypatch):
    """
    TC_C_03_sub5 – North Pole and Equator should yield different distances
    to the Moon for the same Moon position.
    """
    from src.services.moon_service import MoonService

    service = MoonService()

    def fake_provider(self):
        return {
            "lat": 0.0,
            "lon": 0.0,
            "core_radius_km": 384000.0
        }

    monkeypatch.setattr(MoonService, "moon_position_provider", fake_provider)

    d_pole = service.get_distance_moon(90.0, 0.0)["distance"]
    d_equator = service.get_distance_moon(0.0, 0.0)["distance"]

    assert d_pole != d_equator
