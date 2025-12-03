# tests/test_api.py
"""
API Endpoint Tests

This test suite validates all REST API endpoints:
- /api/get-country
- /api/distance-to-north-pole
- /api/distance-to-moon-core

All tests use Flask test client to test API endpoints directly.
"""

import pytest
from src.app import create_app
from src.config import Config


@pytest.fixture
def client():
    """Create a test client for the Flask application."""
    Config.load()
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


# ------------------------
# Helper Functions
# ------------------------

def assert_validation_error(response, expected_status=400, error_keyword=None):
    """
    Helper function to assert validation error responses.
    
    Args:
        response: Flask test client response
        expected_status: Expected HTTP status code (default: 400)
        error_keyword: Optional keyword that should be in error message
    """
    assert response.status_code == expected_status
    assert response.content_type == 'application/json'
    data = response.get_json()
    assert 'error' in data
    assert isinstance(data['error'], str)
    if error_keyword:
        assert error_keyword.lower() in data['error'].lower()


def assert_success_response(response, expected_key, expected_type=None):
    """
    Helper function to assert successful API responses.
    
    Args:
        response: Flask test client response
        expected_key: Key that should be in response data
        expected_type: Optional type that the value should be
    """
    assert response.status_code == 200
    assert response.content_type == 'application/json'
    data = response.get_json()
    assert expected_key in data
    if expected_type:
        assert isinstance(data[expected_key], expected_type)


# ------------------------
# GET /api/get-country Tests
# ------------------------

def test_get_country_valid_coordinates(client):
    """
    TC_API_01_sub1 – Get Country with Valid Coordinates
    Purpose: Validate that valid coordinates return correct country.
    Input: Latitude: 39.93, Longitude: 32.85 (Turkey)
    Expected Output: 200 OK with {"country": "Turkey"}
    """
    response = client.get('/api/get-country?lat=39.93&lon=32.85')
    assert response.status_code == 200
    data = response.get_json()
    assert 'country' in data
    assert data['country'] == "Turkey"


def test_get_country_missing_parameters(client):
    """
    TC_API_01_sub2 – Get Country with Missing Parameters
    Purpose: Validate that missing parameters return 400 error.
    Input: No lat or lon parameters
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/get-country')
    assert_validation_error(response)


def test_get_country_invalid_latitude(client):
    """
    TC_API_01_sub3 – Get Country with Invalid Latitude
    Purpose: Validate that invalid latitude returns 400 error.
    Input: Latitude: 120, Longitude: 0
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/get-country?lat=120&lon=0')
    assert_validation_error(response, error_keyword='latitude')


def test_get_country_invalid_longitude(client):
    """
    TC_API_01_sub4 – Get Country with Invalid Longitude
    Purpose: Validate that invalid longitude returns 400 error.
    Input: Latitude: 0, Longitude: 200
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/get-country?lat=0&lon=200')
    assert_validation_error(response, error_keyword='longitude')


def test_get_country_non_numeric_parameters(client):
    """
    TC_API_01_sub5 – Get Country with Non-Numeric Parameters
    Purpose: Validate that non-numeric parameters return 400 error.
    Input: Latitude: "abc", Longitude: "xyz"
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/get-country?lat=abc&lon=xyz')
    assert_validation_error(response)


def test_get_country_ocean_coordinates(client):
    """
    TC_API_01_sub6 – Get Country with Ocean Coordinates
    Purpose: Validate that ocean coordinates return appropriate response.
    Input: Latitude: 0, Longitude: -30 (Atlantic Ocean)
    Expected Output: 200 OK with error message in response
    """
    response = client.get('/api/get-country?lat=0&lon=-30')
    assert response.status_code == 200
    data = response.get_json()
    # Ocean coordinates may return error in country field or separate error field
    assert 'error' in data or 'country' in data


# ------------------------
# GET /api/distance-to-north-pole Tests
# ------------------------

def test_distance_north_pole_valid_coordinates(client):
    """
    TC_API_02_sub1 – Distance to North Pole with Valid Coordinates
    Purpose: Validate that valid coordinates return correct distance.
    Input: Latitude: 0, Longitude: 0 (Equator)
    Expected Output: 200 OK with {"distance_km": <positive_number>}
    """
    response = client.get('/api/distance-to-north-pole?lat=0&lon=0')
    assert_success_response(response, 'distance_km', (int, float))
    data = response.get_json()
    assert data['distance_km'] > 0


def test_distance_north_pole_at_north_pole(client):
    """
    TC_API_02_sub2 – Distance to North Pole at North Pole
    Purpose: Validate that distance at North Pole is zero.
    Input: Latitude: 90, Longitude: 0
    Expected Output: 200 OK with {"distance_km": 0}
    """
    response = client.get('/api/distance-to-north-pole?lat=90&lon=0')
    assert response.status_code == 200
    data = response.get_json()
    assert 'distance_km' in data
    assert data['distance_km'] == 0


def test_distance_north_pole_missing_parameters(client):
    """
    TC_API_02_sub3 – Distance to North Pole with Missing Parameters
    Purpose: Validate that missing parameters return 400 error.
    Input: No lat or lon parameters
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/distance-to-north-pole')
    assert_validation_error(response)


def test_distance_north_pole_invalid_latitude(client):
    """
    TC_API_02_sub4 – Distance to North Pole with Invalid Latitude
    Purpose: Validate that invalid latitude returns 400 error.
    Input: Latitude: 120, Longitude: 0
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/distance-to-north-pole?lat=120&lon=0')
    assert_validation_error(response, error_keyword='latitude')


def test_distance_north_pole_invalid_longitude(client):
    """
    TC_API_02_sub5 – Distance to North Pole with Invalid Longitude
    Purpose: Validate that invalid longitude returns 400 error.
    Input: Latitude: 0, Longitude: 200
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/distance-to-north-pole?lat=0&lon=200')
    assert_validation_error(response, error_keyword='longitude')


def test_distance_north_pole_symmetric_longitudes(client):
    """
    TC_API_02_sub6 – Distance to North Pole with Symmetric Longitudes
    Purpose: Validate that same latitude with opposite longitudes return same distance.
    Input: (80, 10) and (80, -10)
    Expected Output: Same distance_km for both
    """
    response1 = client.get('/api/distance-to-north-pole?lat=80&lon=10')
    response2 = client.get('/api/distance-to-north-pole?lat=80&lon=-10')
    
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    data1 = response1.get_json()
    data2 = response2.get_json()
    
    assert abs(data1['distance_km'] - data2['distance_km']) < 0.01


def test_distance_north_pole_non_numeric_parameters(client):
    """
    TC_API_02_sub7 – Distance to North Pole with Non-Numeric Parameters
    Purpose: Validate that non-numeric parameters return 400 error.
    Input: Latitude: "abc", Longitude: "xyz"
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/distance-to-north-pole?lat=abc&lon=xyz')
    assert_validation_error(response)


# ------------------------
# GET /api/distance-to-moon-core Tests
# ------------------------

def test_distance_moon_core_valid_coordinates(client):
    """
    TC_API_03_sub1 – Distance to Moon Core with Valid Coordinates
    Purpose: Validate that valid coordinates return correct distance.
    Input: Latitude: 0, Longitude: 0
    Expected Output: 200 OK with {"distance_km": <positive_number>}
    """
    response = client.get('/api/distance-to-moon-core?lat=0&lon=0')
    assert_success_response(response, 'distance_km', (int, float))
    data = response.get_json()
    assert data['distance_km'] > 0
    # Moon distance calculation uses Moon's celestial coordinates
    # The actual distance varies based on Moon's position, but should be positive
    assert data['distance_km'] > 1000  # At least 1000 km (Moon core radius is 1737 km)
    assert data['distance_km'] < 1000000  # Should not exceed 1 million km


def test_distance_moon_core_missing_parameters(client):
    """
    TC_API_03_sub2 – Distance to Moon Core with Missing Parameters
    Purpose: Validate that missing parameters return 400 error.
    Input: No lat or lon parameters
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/distance-to-moon-core')
    assert_validation_error(response)


def test_distance_moon_core_invalid_latitude(client):
    """
    TC_API_03_sub3 – Distance to Moon Core with Invalid Latitude
    Purpose: Validate that invalid latitude returns 400 error.
    Input: Latitude: 120, Longitude: 0
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/distance-to-moon-core?lat=120&lon=0')
    assert_validation_error(response, error_keyword='latitude')


def test_distance_moon_core_invalid_longitude(client):
    """
    TC_API_03_sub4 – Distance to Moon Core with Invalid Longitude
    Purpose: Validate that invalid longitude returns 400 error.
    Input: Latitude: 0, Longitude: 200
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/distance-to-moon-core?lat=0&lon=200')
    assert_validation_error(response, error_keyword='longitude')


def test_distance_moon_core_non_numeric_parameters(client):
    """
    TC_API_03_sub5 – Distance to Moon Core with Non-Numeric Parameters
    Purpose: Validate that non-numeric parameters return 400 error.
    Input: Latitude: "abc", Longitude: "xyz"
    Expected Output: 400 Bad Request with error message
    """
    response = client.get('/api/distance-to-moon-core?lat=abc&lon=xyz')
    assert_validation_error(response)


def test_distance_moon_core_different_locations(client):
    """
    TC_API_03_sub6 – Distance to Moon Core with Different Locations
    Purpose: Validate that different locations return different distances.
    Input: (40, 30) and (-30, -70)
    Expected Output: Different distance_km values
    """
    response1 = client.get('/api/distance-to-moon-core?lat=40&lon=30')
    response2 = client.get('/api/distance-to-moon-core?lat=-30&lon=-70')
    
    assert response1.status_code == 200
    assert response2.status_code == 200
    
    data1 = response1.get_json()
    data2 = response2.get_json()
    
    # Distances should be different (Moon position changes, but even with same position,
    # different Earth locations should yield different distances)
    assert data1['distance_km'] != data2['distance_km']


# ------------------------
# API Response Format Tests
# ------------------------

def test_api_response_content_type(client):
    """
    TC_API_04_sub1 – API Response Content Type
    Purpose: Validate that all API responses have correct content type.
    Input: Valid request to any endpoint
    Expected Output: Content-Type: application/json
    """
    response = client.get('/api/distance-to-north-pole?lat=0&lon=0')
    assert response.status_code == 200
    assert response.content_type == 'application/json'


def test_api_error_response_format(client):
    """
    TC_API_04_sub2 – API Error Response Format
    Purpose: Validate that error responses have correct format.
    Input: Invalid request (missing parameters)
    Expected Output: JSON with "error" field
    """
    response = client.get('/api/distance-to-north-pole')
    assert_validation_error(response)


def test_api_success_response_format_north_pole(client):
    """
    TC_API_04_sub3 – API Success Response Format (North Pole)
    Purpose: Validate that success responses have correct format.
    Input: Valid request to /api/distance-to-north-pole
    Expected Output: JSON with "distance_km" field
    """
    response = client.get('/api/distance-to-north-pole?lat=0&lon=0')
    assert_success_response(response, 'distance_km', (int, float))


def test_api_success_response_format_moon(client):
    """
    TC_API_04_sub4 – API Success Response Format (Moon)
    Purpose: Validate that success responses have correct format.
    Input: Valid request to /api/distance-to-moon-core
    Expected Output: JSON with "distance_km" field
    """
    response = client.get('/api/distance-to-moon-core?lat=0&lon=0')
    assert_success_response(response, 'distance_km', (int, float))


def test_api_success_response_format_country(client):
    """
    TC_API_04_sub5 – API Success Response Format (Country)
    Purpose: Validate that success responses have correct format.
    Input: Valid request to /api/get-country
    Expected Output: JSON with "country" field
    """
    response = client.get('/api/get-country?lat=39.93&lon=32.85')
    assert response.status_code == 200
    data = response.get_json()
    assert 'country' in data or 'error' in data
    if 'country' in data:
        assert isinstance(data['country'], str)


# ------------------------
# Edge Cases and Boundary Tests
# ------------------------

def test_api_boundary_latitude_90(client):
    """
    TC_API_05_sub1 – Boundary Test: Latitude at +90
    Purpose: Validate behavior at maximum latitude.
    Input: Latitude: 90, Longitude: 0
    Expected Output: Valid response (may be North Pole or error for country)
    """
    response = client.get('/api/distance-to-north-pole?lat=90&lon=0')
    assert response.status_code == 200
    data = response.get_json()
    assert 'distance_km' in data
    assert data['distance_km'] == 0


def test_api_boundary_latitude_minus_90(client):
    """
    TC_API_05_sub2 – Boundary Test: Latitude at -90
    Purpose: Validate behavior at minimum latitude.
    Input: Latitude: -90, Longitude: 0
    Expected Output: Valid response
    """
    response = client.get('/api/distance-to-north-pole?lat=-90&lon=0')
    assert response.status_code == 200
    data = response.get_json()
    assert 'distance_km' in data
    assert data['distance_km'] > 0


def test_api_boundary_longitude_180(client):
    """
    TC_API_05_sub3 – Boundary Test: Longitude at +180
    Purpose: Validate behavior at maximum longitude.
    Input: Latitude: 0, Longitude: 180
    Expected Output: Valid response
    """
    response = client.get('/api/distance-to-north-pole?lat=0&lon=180')
    assert response.status_code == 200
    data = response.get_json()
    assert 'distance_km' in data


def test_api_boundary_longitude_minus_180(client):
    """
    TC_API_05_sub4 – Boundary Test: Longitude at -180
    Purpose: Validate behavior at minimum longitude.
    Input: Latitude: 0, Longitude: -180
    Expected Output: Valid response
    """
    response = client.get('/api/distance-to-north-pole?lat=0&lon=-180')
    assert response.status_code == 200
    data = response.get_json()
    assert 'distance_km' in data


def test_api_high_precision_coordinates(client):
    """
    TC_API_05_sub5 – High Precision Coordinates
    Purpose: Validate that high precision coordinates are handled correctly.
    Input: Latitude: 39.9250541234, Longitude: 32.8348145678
    Expected Output: Valid response
    """
    response = client.get('/api/distance-to-north-pole?lat=39.9250541234&lon=32.8348145678')
    assert response.status_code == 200
    data = response.get_json()
    assert 'distance_km' in data
    assert isinstance(data['distance_km'], (int, float))
    assert data['distance_km'] >= 0

