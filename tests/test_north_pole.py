# test_north_pole.py
#
# Test suite for (b) part of the project:
# "It gets GPS coordinates of your device automatically and it shows your
# distance to the Geographic North Pole."
#
# All tests are written with TDD in mind.

import pytest
from src.services.north_pole_service import NorthPoleService
from src.config import Config

Config.load()

service = NorthPoleService()


def test_distance_is_zero_at_north_pole():
    """
    TC_B_01_sub1 – If the user is exactly at the North Pole (90, 0),
    the distance must be exactly zero.
    """
    result = service.get_distance_north_pole(90.0, 0.0)
    assert result["distance"] == 0


def test_distance_is_positive_at_equator():
    """
    TC_B_01_sub2 – A point on the equator must have a strictly positive
    distance to the North Pole.
    """
    result = service.get_distance_north_pole(0.0, 0.0)
    assert result["distance"] > 0


def test_distance_symmetric_for_longitudes():
    """
    TC_B_02_sub1 – Points with the same latitude but opposite longitudes
    (e.g. 80, 10 and 80, -10) must have the same distance to the
    North Pole, because all meridians meet at the pole.
    """
    d1 = service.get_distance_north_pole(80.0, 10.0)
    d2 = service.get_distance_north_pole(80.0, -10.0)
    assert d1["distance"] == pytest.approx(d2["distance"])


def test_distance_decreases_as_latitude_increases():
    """
    TC_B_02_sub3 – As latitude increases (moving towards the North Pole),
    the distance to the pole must monotonically decrease.
    """
    d_equator = service.get_distance_north_pole(0.0, 0.0)
    d_mid = service.get_distance_north_pole(45.0, 0.0)
    d_near_pole = service.get_distance_north_pole(80.0, 0.0)

    assert d_equator["distance"] > d_mid["distance"] > d_near_pole["distance"]


def test_invalid_latitude_raises_value_error():
    """
    TC_B_03_sub1 – Latitude values outside the valid range [-90, 90]
    must raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_distance_north_pole(120.0, 0.0)

    with pytest.raises(ValueError):
        service.get_distance_north_pole(-100.0, 0.0)


def test_invalid_longitude_raises_value_error():
    """
    TC_B_03_sub2 – Longitude values outside the valid range [-180, 180]
    must raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_distance_north_pole(10.0, 300.0)

    with pytest.raises(ValueError):
        service.get_distance_north_pole(10.0, -250.0)


def test_non_numeric_input_raises_value_error():
    """
    TC_B_03_sub3 – Non-numeric latitude or longitude values must raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_distance_north_pole("abc", 10.0)

    with pytest.raises(ValueError):
        service.get_distance_north_pole(10.0, None)


def test_high_precision_coordinates_return_positive_distance():
    """
    TC_B_04_sub1 – High-precision GPS coordinates should still produce
    a valid, positive distance value.
    """
    result = service.get_distance_north_pole(39.9250541234, 32.8348145678)
    assert result["distance"] > 0


def test_southern_hemisphere_distance_is_positive():
    """
    TC_B_01_sub3 – Points in the Southern Hemisphere (negative latitude)
    must still yield a positive distance to the North Pole.
    """
    result = service.get_distance_north_pole(-30.0, 10.0)
    assert result["distance"] > 0


def test_deterministic_output_for_same_input():
    """
    TC_B_04_sub2 – For the same input coordinates, multiple calls must
    produce exactly the same distance (deterministic behavior).
    """
    lat, lon = 45.0, 20.0
    d1 = service.get_distance_north_pole(lat, lon)
    d2 = service.get_distance_north_pole(lat, lon)
    d3 = service.get_distance_north_pole(lat, lon)

    assert d1["distance"] == d2["distance"] == d3["distance"]


def test_distance_at_south_pole_is_maximal():
    """
    TC_B_01_sub4 – The distance from the South Pole (-90, 0) to the North Pole
    should be maximal and strictly larger than the distance from the equator.
    """
    d_equator = service.get_distance_north_pole(0.0, 0.0)
    d_south_pole = service.get_distance_north_pole(-90.0, 0.0)

    assert d_south_pole["distance"] > d_equator["distance"]
    assert d_south_pole["distance"] >= 0


def test_boundary_longitude_plus_minus_180_have_same_distance():
    """
    TC_B_02_sub2 – Points with longitudes +180 and -180 at the same latitude
    must have the same distance to the North Pole.
    """
    d_pos = service.get_distance_north_pole(10.0, 180.0)
    d_neg = service.get_distance_north_pole(10.0, -180.0)

    assert d_pos["distance"] == pytest.approx(d_neg["distance"])


def test_near_north_pole_distance_is_very_small():
    """
    TC_B_01_sub5 – A point extremely close to the North Pole (e.g. 89.9999, 0)
    should have a very small distance (e.g. less than 1 km).
    This checks numerical stability near the pole.
    """
    result = service.get_distance_north_pole(89.9999, 0.0)
    assert result["distance"] >= 0
    assert result["distance"] < 1.0


def test_distances_are_never_negative():
    """
    TC_B_01_sub6 – For a variety of valid coordinates, the distance must
    never be negative.
    """
    samples = [
        (0.0, 0.0),
        (45.0, 0.0),
        (-30.0, 10.0),
        (80.0, -170.0),
    ]

    for lat, lon in samples:
        d = service.get_distance_north_pole(lat, lon)
        assert d["distance"] >= 0


def test_int_and_float_inputs_produce_same_result():
    """
    TC_B_04_sub3 – Using integers or floats for the same coordinates
    must yield exactly the same distance.
    """
    d_int = service.get_distance_north_pole(45, 10)
    d_float = service.get_distance_north_pole(45.0, 10.0)

    assert d_int["distance"] == d_float["distance"]
