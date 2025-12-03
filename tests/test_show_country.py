# test_show_country.py
#
# Test suite for (a) part of the project:
# "You enter your coordinates of your location and it shows your country."
#
# All tests are written with TDD in mind.

import pytest
from src.services.geo_service import GeoService
from src.config import Config




Config.load()

service = GeoService()


def test_country_for_valid_turkey_coordinates():
    """
    TC_A_01_sub1 – Valid land coordinates (Turkey):
    Given valid coordinates for a location in Turkey,
    the function should return the correct country name.
    """
    result = service.get_country_from_coordinates(39.93, 32.85)
    assert result['country'] == "Turkey"


def test_country_for_valid_france_coordinates():
    """
    TC_A_01_sub2 – Valid land coordinates (France):
    The function should return the correct country for a different country.
    """
    result = service.get_country_from_coordinates(48.85, 2.35)
    assert result['country'] == "France"


def test_no_country_for_ocean_coordinates():
    """
    TC_A_02_sub1 – Ocean coordinates should not map to a country
    and must return an error indicating no country found.
    """
    result = service.get_country_from_coordinates(0.0, -30.0)
    assert result['error'] == "No country found for the given coordinates."


def test_boundary_latitude_ninety_degrees():
    """
    TC_A_02_sub2 – Boundary: latitude at +90 degrees (North Pole)
    should not crash and must return an error / no country.
    """
    result = service.get_country_from_coordinates(90.0, 0.0)
    assert result['error'] == "No country found for the given coordinates."


def test_boundary_longitude_plus_minus_180():
    """
    TC_A_02_sub3 – Boundary: longitude at +180 and -180 should return
    the same result for the same latitude.
    """
    pos = service.get_country_from_coordinates(0.0, 180.0)
    neg = service.get_country_from_coordinates(0.0, -180.0)
    assert pos == neg


def test_invalid_latitude_raises_value_error():
    """
    TC_A_03_sub1 – Latitude outside valid range should raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_country_from_coordinates(120.0, 32.8)


def test_invalid_longitude_raises_value_error():
    """
    TC_A_03_sub2 – Longitude outside valid range should raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_country_from_coordinates(39.9, 300.0)


def test_non_numeric_input_raises_value_error():
    """
    TC_A_03_sub3 – Non-numeric inputs (string/None) should raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_country_from_coordinates("abc", None)


def test_geocoding_service_error_raises_runtime_error(monkeypatch):
    """
    TC_A_04_sub1 – If the geocoding service fails internally,
    a RuntimeError should be raised by the public API.
    """
    from src.services.geo_service import GeoService

    def failing_reverse_geocode(self, lat, lon):
        raise Exception("Simulated error")

    monkeypatch.setattr(GeoService, "_fetch_google_country", failing_reverse_geocode)

    with pytest.raises(RuntimeError):
        service.get_country_from_coordinates(39.93, 32.85)


def test_geocoding_service_no_result_returns_no_country(monkeypatch):
    """
    TC_A_04_sub2 – No geocoding result (None) should result in an
    error message indicating that no country was found.
    """
    from src.services.geo_service import GeoService

    def no_result_fetch(self, lat, lon):
        return None   # NO RESULT

    monkeypatch.setattr(GeoService, "_fetch_google_country", no_result_fetch)

    result = service.get_country_from_coordinates(10.0, 10.0)
    assert result['error'] == "No country found for the given coordinates."


def test_deterministic_output_for_same_input():
    """
    TC_A_01_sub6 – Same input must always produce the same output
    (deterministic behavior).
    """
    lat, lon = 39.93, 32.85
    r1 = service.get_country_from_coordinates(lat, lon)
    r2 = service.get_country_from_coordinates(lat, lon)
    r3 = service.get_country_from_coordinates(lat, lon)
    assert r1 == r2 == r3


def test_high_precision_coordinates_return_same_country_as_rounded():
    """
    TC_A_01_sub3 – High-precision GPS coordinates should map
    to the same country as rounded equivalents.
    """
    high_precision = service.get_country_from_coordinates(
        39.9250541234, 32.8348145678
    )
    rounded = service.get_country_from_coordinates(39.93, 32.83)

    assert high_precision['country'] == rounded['country'] == "Turkey"


def test_country_name_is_normalized(monkeypatch):
    """
    TC_A_04_sub3 – Country names coming from the geocoding service
    should be normalized (e.g., 'Türkiye' → 'Turkey').
    """
    from src.services.geo_service import GeoService

    # Fake Google API dönüşü → 'Türkiye'
    def fake_google_fetch(self, lat, lon):
        return "Türkiye"

    # GeoService._fetch_google_country'yı patch ediyoruz
    monkeypatch.setattr(GeoService, "_fetch_google_country", fake_google_fetch)

    result = service.get_country_from_coordinates(39.93, 32.85)
    assert result['country'] == "Turkey"


def test_empty_input_raises_value_error():
    """
    TC_A_03_sub4 – Empty or missing inputs must raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_country_from_coordinates(None, None)

    with pytest.raises(ValueError):
        service.get_country_from_coordinates("", "")


def test_micro_decimal_should_not_change_country():
    """
    TC_A_01_sub4 – Very small decimal differences should not
    change the resulting country.
    """
    base = service.get_country_from_coordinates(39.93, 32.85)
    micro = service.get_country_from_coordinates(39.930000001, 32.850000001)
    assert base == micro


def test_negative_zero_coordinates_equivalent_to_zero():
    """
    TC_A_01_sub5 – Negative zero latitude/longitude should behave
    the same as positive zero.
    """
    r1 = service.get_country_from_coordinates(-0.0, -0.0)
    r2 = service.get_country_from_coordinates(0.0, 0.0)
    assert r1 == r2


def test_string_numeric_input_raises_value_error():
    """
    TC_A_03_sub5 – String numeric values should raise ValueError
    to enforce strict numeric types.
    """
    with pytest.raises(ValueError):
        service.get_country_from_coordinates("39.93", "32.85")


def test_google_timeout_raises_runtime_error(monkeypatch):
    """
    TC_A_04_sub4 – Timeout from Google API (requests.get) should
    result in a RuntimeError.
    """
    import requests

    def slow_request(url, timeout):
        raise requests.exceptions.Timeout()

    monkeypatch.setattr(requests, "get", slow_request)

    with pytest.raises(RuntimeError):
        service.get_country_from_coordinates(39.93, 32.85)


def test_malformed_google_response_returns_no_country(monkeypatch):
    """
    TC_A_04_sub5 – Malformed Google API response should lead to
    an error indicating that no country was found.
    """
    import requests

    class FakeResponse:
        def json(self):
            return {"unexpected": "data"}

    monkeypatch.setattr(requests, "get", lambda url, timeout: FakeResponse())

    result = service.get_country_from_coordinates(39.93, 32.85)
    assert result["error"] == "No country found for the given coordinates."


def test_google_zero_results_returns_no_country(monkeypatch):
    """
    TC_A_04_sub6 – Google ZERO_RESULTS status should be treated
    as 'no country found'.
    """
    import requests

    class FakeResponse:
        def json(self):
            return {"status": "ZERO_RESULTS", "results": []}

    monkeypatch.setattr(requests, "get", lambda url, timeout: FakeResponse())

    result = service.get_country_from_coordinates(40.0, -150.0)
    assert result["error"] == "No country found for the given coordinates."


def test_invalid_characters_in_coordinates():
    """
    TC_A_03_sub6 – Invalid characters in coordinates
    (e.g. '39°N') must raise ValueError.
    """
    with pytest.raises(ValueError):
        service.get_country_from_coordinates("39°N", "32°E")


def test_poles_return_no_country():
    """
    TC_A_02_sub4 – Coordinates at the poles must return NO_COUNTRY
    for the North Pole and 'Antarctica' for the South Pole.
    """
    north = service.get_country_from_coordinates(90, 0)
    south = service.get_country_from_coordinates(-90, 0)

    assert north["error"] == "No country found for the given coordinates."
    assert south["country"] == "Antarctica"


def test_local_to_english_country_mapping(monkeypatch):
    """
    TC_A_04_sub7 – Country names in local language should map correctly
    using LOCAL_TO_ENG (e.g., 'Türkiye' → 'Turkey').
    """
    from src.services.geo_service import GeoService

    def fake_google(self, lat, lon):
        return "Türkiye"

    monkeypatch.setattr(GeoService, "_fetch_google_country", fake_google)

    result = service.get_country_from_coordinates(39.93, 32.85)
    assert result["country"] == "Turkey"
